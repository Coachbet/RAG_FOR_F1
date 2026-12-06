from collections import Counter

from pitwall.application.prepare_data import (
    build_rosters,
    fact_or_title_subject,
    grouped_stratified_split,
    merge_duplicate_texts,
    prepare,
    with_subject,
)
from pitwall.domain.models import StewardDecision

NAMES = {"10": "Alex Martin", "27": "Sam Rivera", "5": "Kim Lee", "8": "Jo Park"}
OUTCOMES = [("No further action.", "no_further_action"), ("Reprimand (Driving)", "reprimand"),
            ("10 second time penalty and 2 penalty points", "time_penalty"),
            ("Drive-through penalty", "heavier_sanction")]


def _decisions(n_events: int = 10) -> list[StewardDecision]:
    out = []
    for e in range(n_events):
        for j, (decision, _) in enumerate(OUTCOMES):
            car, other = ["10", "27", "5", "8"][j], ["27", "10", "8", "5"][j]
            out.append(StewardDecision(
                doc_id=f"dec-2025-gp{e}-d{j}", url=f"u{e}{j}", season=2025, event=f"GP {e}", doc_number=str(j),
                title=f"Offence - Car {car} - causing a collision", kind="offence", date="2025-07-06",
                car=car, driver=f"{car} - {NAMES[car]}", competitor="Example Racing F1 Team",
                session="Race", time=f"15:{j:02d}",
                fact=(f"Causing a collision with Car {other} at Turn {e * 4 + j + 1}." if j % 2 else
                      f"Car {car} allegedly causing a collision with Car {other} at Turn {e * 4 + j + 1}."),
                infringement="Breach of Appendix L Chapter IV Article 2 d)", decision=decision,
                reason=f"{NAMES[car]} moved left into Car {other} on the approach to Turn {e * 4 + j + 1}. "
                       f"The Stewards determined that Car {car} was predominantly to blame. Seen by Marco Referee.",
                stewards=("Paula Steward Marco Referee",)))
        out.append(StewardDecision(doc_id=f"dec-2025-gp{e}-d9", url="x", season=2025, event=f"GP {e}",
                                   car="10", driver="10 - Alex Martin", title="Infringement - Car 10 - pit lane "
                                   "speeding", fact="Pit lane speeding", decision="5 second time penalty"))
    return out


def test_with_subject_removes_the_wording_difference():
    assert with_subject("Causing a collision with Driver B") == "Driver A causing a collision with Driver B"
    assert with_subject("Driver A allegedly impeding Driver B") == "Driver A allegedly impeding Driver B"


def test_rosters():
    assert build_rosters(_decisions(1))[2025]["Alex Martin"] == "10"


def test_prepare_filters_anonymises_labels_and_splits():
    data = prepare(_decisions(), overrides={"dec-2025-gp0-d0": "drop"})
    r = data.report
    assert r["dropped_not_on_track"] == 10 and r["dropped_by_override"] == 1
    assert r["examples"] == 39 and r["fields_with_residual_names"] == 0
    for ex in data.examples:
        assert ex["text"].startswith("Driver A causing a collision with Driver B")
        assert "Martin" not in ex["text"] and "blame" not in ex["text"] and "Referee" not in ex["text"]
        assert ex["split"] in ("train", "val", "test")
    assert Counter(ex["label"] for ex in data.examples)["time_penalty"] == 10
    test_ids = {ex["id"] for ex in data.examples if ex["split"] == "test"}
    assert test_ids and not test_ids & {d.doc_id for d in data.documents}      # test decisions not in the RAG
    assert len(data.documents) == r["examples"] - len(test_ids)
    doc = data.documents[0]
    assert doc.category == "decision" and "Driver A" in doc.title and "Car 10" not in doc.title
    assert any(s.title == "Decision" for s in doc.sections)                    # precedents keep their outcome
    assert all("Referee" not in s.text for d in data.documents for s in d.sections)
    assert r["steward_signature_lines"] == 1


def test_split_never_cuts_a_group_and_is_stratified():
    rows = [{"id": i, "label": "a" if i % 4 else "b", "group": f"g{i // 2}"} for i in range(200)]
    grouped_stratified_split(rows, seed=1)
    by_group = {}
    for r in rows:
        by_group.setdefault(r["group"], set()).add(r["split"])
    assert all(len(s) == 1 for s in by_group.values())
    counts = Counter(r["split"] for r in rows)
    assert 125 <= counts["train"] <= 155 and 20 <= counts["test"] <= 40
    assert {r["split"] for r in rows if r["label"] == "b"} == {"train", "val", "test"}


def test_decision_without_fact_uses_the_title_subject():
    assert fact_or_title_subject("", "Infringement - Driver A - False Start") == ("False Start", True)
    assert fact_or_title_subject("Driver A impeding Driver B", "x - y") == ("Driver A impeding Driver B", False)
    assert fact_or_title_subject("", "Decision - Driver A") == ("", False)
    d = StewardDecision(doc_id="dec-2025-hungarian-grand-prix-d34", url="u", season=2025, event="Hungarian GP",
                        title="Infringement - Car 27 - False Start", kind="infringement", car="27",
                        driver="27 - Sam Rivera", session="Race", time="15:03", fact="",
                        decision="5 second time penalty.",
                        reason="The Stewards reviewed in-car video evidence. Car 27 moved before the lights went out.")
    data = prepare([d])
    assert data.report["fact_taken_from_title"] == 1
    assert data.examples[0]["text"].startswith("Driver A false Start.") or \
        data.examples[0]["text"].startswith("Driver A false start.")
    assert "Driver A moved before the lights went out." in data.examples[0]["text"]


def test_identical_texts_share_a_split_and_label_conflicts_are_reported():
    rows = [{"id": f"x{i}", "text": "Driver A crossed the pit exit white line.", "label": "reprimand" if i else
             "time_penalty", "group": f"race{i}"} for i in range(3)]
    rows += [{"id": f"y{i}", "text": f"Driver A incident number {i}.", "label": "reprimand", "group": f"other{i}"}
             for i in range(30)]
    rep = merge_duplicate_texts(rows)
    assert rep["duplicate_texts"] == 1 and rep["examples_with_a_duplicate_text"] == 3
    assert rep["duplicate_texts_with_different_labels"] == 1
    assert "x0=time_penalty" in rep["different_label_examples"]
    grouped_stratified_split(rows, seed=3)
    assert len({r["split"] for r in rows if r["id"].startswith("x")}) == 1
