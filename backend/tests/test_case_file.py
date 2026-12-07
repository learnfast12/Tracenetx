import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import case_file  # noqa: E402


def test_case_trails_and_note_memory(tmp_path):
    store = str(tmp_path / "t.rl")
    case_file.build(store)
    c = case_file.case("ACC_4521", store)
    assert c["chains"] and c["complaints"]
    for chain in c["chains"]:
        assert chain["accounts"][0] == "ACC_4521" and chain["accounts"][-1] in c["dealers"]
        assert chain["times"] == sorted(chain["times"])
    assert case_file.case("NOPE", store) is None
    hop = c["chains"][0]["accounts"][1]
    assert case_file.add_note(hop, "check KYC", store)
    # remembered after reopening, and recalled from a different account's case
    assert any(n["text"] == "check KYC" for n in case_file.case("ACC_4521", store)["notes"])
    page = case_file.render(case_file.case("ACC_4521", store))
    assert "check KYC" in page
