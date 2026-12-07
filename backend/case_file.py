"""Case File: trace fraud to the dealer, stored in a single-file Relate graph (data/tracenetx.rl).

    python backend/case_file.py ACC_4521     # print one case
    python backend/case_file.py --build      # rebuild the store from the CSVs (drops saved notes)
"""
import html
import json
import os
import sys
import threading
from contextlib import contextmanager
from datetime import datetime, timezone

import pandas as pd
import relate
from fastapi import APIRouter, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse

from roles import assign_roles

HERE = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(HERE, "..", "data", "tracenetx.rl")
_LOCK = threading.Lock()  # Relate allows one writer per store


@contextmanager
def graph(write=False, path=STORE):
    if not write and not os.path.exists(path):
        raise FileNotFoundError("Case store missing. Run: python backend/case_file.py --build")
    with _LOCK:
        db = relate.connect(path, read_only=not write)
        try:
            yield db
            if write:
                db.commit()
        finally:
            db.close()


def rows(db, query, **params):
    return [dict(r) for r in db.execute(query, params).fetchall()]


def build(path=STORE):
    tx = pd.read_csv(os.path.join(HERE, "transactions.csv"))
    complaints = pd.read_csv(os.path.join(HERE, "complaints.csv"), dtype={"reported_phone": str})
    roles = assign_roles(tx)
    stamp = lambda s: pd.to_datetime(s).dt.strftime("%Y-%m-%d %H:%M:%S")
    tx["timestamp"], complaints["timestamp"] = stamp(tx["timestamp"]), stamp(complaints["timestamp"])
    if "transfer_type" not in tx.columns:
        tx["transfer_type"] = "DIGITAL"

    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        os.remove(path)
    ips = {(r[a], r[i]) for _, r in tx.iterrows()
           for a, i in (("sender_id", "sender_ip"), ("receiver_id", "receiver_ip")) if pd.notna(r.get(i))}
    with graph(write=True, path=path) as db:
        db.execute("UNWIND $rows AS x CREATE (:Account {id: x.id, role: x.role})",
                   {"rows": [{"id": a, "role": r} for a, r in sorted(roles.items())]})
        db.execute("""UNWIND $rows AS x MATCH (s:Account {id: x.s}), (r:Account {id: x.r})
                      CREATE (s)-[:TRANSFER {amount: x.amount, at: x.at, channel: x.channel}]->(r)""",
                   {"rows": [{"s": t.sender_id, "r": t.receiver_id, "amount": float(t.amount),
                              "at": t.timestamp, "channel": t.transfer_type} for t in tx.itertuples()]})
        db.execute("""UNWIND $rows AS x MATCH (a:Account {id: x.account})
                      MERGE (v:Victim {id: x.victim})
                      CREATE (v)-[:FILED]->(:Complaint {id: x.id, loss: x.loss, at: x.at, type: x.type})-[:NAMES]->(a)""",
                   {"rows": [{"id": c.complaint_id, "victim": c.victim_id, "account": c.reported_account,
                              "loss": float(c.amount_lost), "at": c.timestamp, "type": c.fraud_type}
                             for c in complaints.itertuples()]})
        db.execute("""UNWIND $rows AS x MATCH (a:Account {id: x.account})
                      MERGE (i:IP {address: x.ip}) MERGE (a)-[:USED]->(i)""",
                   {"rows": [{"account": a, "ip": i} for a, i in sorted(ips)]})


CHAINS = """
MATCH p = (a:Account {id: $id})-[:TRANSFER*1..6]->(d:Account {role: 'DEALER'})
WHERE all(k IN range(0, size(relationships(p)) - 2)
          WHERE relationships(p)[k].at <= relationships(p)[k + 1].at)
RETURN [n IN nodes(p) | n.id] AS accounts,
       [t IN relationships(p) | t.amount] AS amounts,
       [t IN relationships(p) | t.at] AS times,
       [t IN relationships(p) | t.channel] AS channels
"""


def case(account_id, path=STORE):
    """Everything connected to one account, or None if it is not in the graph."""
    with graph(path=path) as db:
        acct = rows(db, "MATCH (a:Account {id: $id}) RETURN a.id AS id, a.role AS role", id=account_id)
        if not acct:
            return None
        complaints = rows(db, """MATCH (v:Victim)-[:FILED]->(c:Complaint)-[:NAMES]->(:Account {id: $id})
            RETURN c.id AS id, v.id AS victim, c.type AS type, c.loss AS loss, c.at AS at ORDER BY c.at""",
                          id=account_id)
        chains = rows(db, CHAINS, id=account_id)
        # strongest first: the largest amount that can have travelled the whole chain
        chains.sort(key=lambda c: (-min(c["amounts"]), len(c["accounts"]), c["accounts"]))
        dealers = sorted({c["accounts"][-1] for c in chains})
        on_chain = sorted({a for c in chains for a in c["accounts"]} | {account_id})
        linked = rows(db, """MATCH (v:Victim)-[:FILED]->(c:Complaint)-[:NAMES]->(a:Account)
            WHERE a.id <> $id AND EXISTS {
                MATCH (a)-[:TRANSFER*1..6]->(d:Account) WHERE d.id IN $dealers }
            RETURN a.id AS account, count(DISTINCT v) AS victims, sum(c.loss) AS loss
            ORDER BY loss DESC, account""", id=account_id, dealers=dealers)
        shared_ips = rows(db, """MATCH (:Account {id: $id})-[:USED]->(i:IP)<-[:USED]-(o:Account)
            WHERE o.id <> $id RETURN i.address AS ip, o.id AS account ORDER BY ip, account""", id=account_id)
        notes = rows(db, """MATCH (n:Note)-[:ABOUT]->(a:Account) WHERE a.id IN $ids
            RETURN a.id AS account, n.text AS text, n.at AS at ORDER BY n.at DESC""", ids=on_chain)
    return {"account": acct[0]["id"], "role": acct[0]["role"], "complaints": complaints, "dealers": dealers,
            "chains": chains[:5], "chain_count": len(chains), "linked_complaints": linked,
            "shared_ips": shared_ips, "notes": notes}


def add_note(account_id, text, path=STORE):
    text = text.strip()[:500]
    if not text or case(account_id, path) is None:
        return False
    with graph(write=True, path=path) as db:
        db.execute("MATCH (a:Account {id: $id}) CREATE (:Note {text: $text, at: $at})-[:ABOUT]->(a)",
                   {"id": account_id, "text": text,
                    "at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")})
    return True


def render(c):
    e = lambda v: html.escape(str(v))
    money = lambda v: f"&#8377;{v:,.0f}"
    link = lambda a: f'<a href="/case/{e(a)}">{e(a)}</a>'
    items = lambda xs, empty: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>" if xs else f"<p>{empty}</p>"
    chains = []
    for ch in c["chains"]:
        hops = link(ch["accounts"][0])
        for to, amt, at, kind in zip(ch["accounts"][1:], ch["amounts"], ch["times"], ch["channels"]):
            hops += f' <small>&mdash; {money(amt)} {e(kind)}, {e(at)} &rarr;</small> {link(to)}'
        chains.append(hops)
    return f"""<!doctype html><meta charset="utf-8"><title>Case File {e(c['account'])}</title>
<style>body{{background:#0d1117;color:#e6edf3;font:15px/1.6 system-ui;max-width:900px;margin:32px auto;padding:0 16px}}
a{{color:#58a6ff}}h2{{color:#d4a017;font-size:17px;margin-top:28px}}small{{color:#8b949e}}li{{margin:6px 0}}
input{{width:70%;padding:8px}}button{{padding:8px 14px}}</style>
<h1>Case File: {e(c['account'])} <small>{e(c['role'])}</small></h1>
<p>Dealer reached: <b>{', '.join(map(link, c['dealers'])) or 'none'}</b> &middot; {c['chain_count']} time-ordered chains</p>
<h2>Complaints naming this account</h2>
{items([f"{e(x['id'])}: {e(x['victim'])}, {e(x['type'])}, {money(x['loss'])}, {e(x['at'])}" for x in c['complaints']], "None.")}
<h2>Strongest money trails to the dealer</h2>{items(chains, "No time-ordered trail found.")}
<h2>Other complaint-named accounts feeding the same dealer</h2>
{items([f"{link(x['account'])}: {x['victims']} victim(s), {money(x['loss'])}" for x in c['linked_complaints']], "None.")}
<h2>Shared IP addresses</h2>
{items([f"{e(x['ip'])} also used by {link(x['account'])}" for x in c['shared_ips']], "None.")}
<h2>Investigator memory (notes on any account in these trails)</h2>
{items([f"{link(x['account'])}: {e(x['text'])} <small>{e(x['at'])}</small>" for x in c['notes']], "No notes yet.")}
<form method="post" action="/case/{e(c['account'])}/note">
<input name="text" maxlength="500" required placeholder="Add a note about {e(c['account'])}"> <button>Save note</button></form>
<p><small>Synthetic demo data. A trail shows time-ordered transfers, not proof that the same money moved.</small></p>"""


router = APIRouter(tags=["case-file"])


def _case_or_error(account_id):
    try:
        found = case(account_id)
    except FileNotFoundError as err:
        raise HTTPException(503, str(err))
    if found is None:
        raise HTTPException(404, "Account not in the case graph")
    return found


@router.get("/case/{account_id}", response_class=HTMLResponse)
def case_page(account_id: str):
    return render(_case_or_error(account_id))


@router.get("/case/{account_id}/json")
def case_json(account_id: str):
    return _case_or_error(account_id)


@router.post("/case/{account_id}/note")
def case_note(account_id: str, text: str = Form(...)):
    _case_or_error(account_id)
    add_note(account_id, text)
    return RedirectResponse(f"/case/{account_id}", status_code=303)


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "ACC_4521"
    if arg == "--build":
        build()
        print("Built", os.path.normpath(STORE))
    else:
        print(json.dumps(case(arg), indent=2))
