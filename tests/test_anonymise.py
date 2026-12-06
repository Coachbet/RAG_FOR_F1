from pitwall.domain.anonymise import Anonymiser, fold, parse_driver_field

ROSTER = {"Alex Martin": "10", "Sam Rivera": "27", "Nico Hülkenberg": "44"}
TEAMS = ["Example Racing F1 Team"]


def test_parse_driver_field():
    assert parse_driver_field("10 - Alex Martin") == ("10", "Alex Martin")
    assert parse_driver_field("  4 – Lando X ") == ("4", "Lando X")


def test_primary_driver_is_driver_a_and_numbers_are_consistent():
    anon = Anonymiser(ROSTER, TEAMS)
    texts = {
        "fact": "Car 27 allegedly causing a collision with Car 10 at Turn 5.",
        "reason": "The Stewards heard from the driver of Car 27 (Sam Rivera) and the team representative of "
                  "Example Racing F1 Team. Martin said Cars 27 and 10 touched. Car 44 was not involved, "
                  "nor was Hulkenberg.",
    }
    out, mapping = anon.anonymise(texts, primary_car="27")
    assert mapping["27"] == "A" and mapping["10"] == "B" and mapping["44"] == "C"
    assert out["fact"] == "Driver A allegedly causing a collision with Driver B at Turn 5."
    assert "Driver A (Driver A)" in out["reason"]
    assert "Driver B said Drivers A and B touched" in out["reason"]
    assert "[team]" in out["reason"] and "Example Racing" not in out["reason"]
    assert "nor was Driver C" in out["reason"]                     # accent-folded surname is caught too
    for t in out.values():
        assert anon.residual_names(t) == []


def test_steward_names_are_removed():
    anon = Anonymiser(ROSTER, TEAMS, stewards=["Paula Steward Marco Referee"])
    out, _ = anon.anonymise({"reason": "Driver A spun. Paula Steward Marco Referee",
                             "other": "Seen by Referee at the time."}, primary_car="10")
    assert out["reason"] == "Driver A spun." and "Referee" not in out["other"]
    assert anon.residual_names(out["reason"] + out["other"]) == []
    assert anon.residual_names("Marco Referee said") != []


def test_fold():
    assert fold("Hülkenberg Pérez") == "Hulkenberg Perez"


def test_team_written_differently_from_the_competitor_field():
    anon = Anonymiser(ROSTER, ["Mercedes-AMG PETRONAS F1 Team", "Red Bull Racing"])
    texts = {"reason": "The team manager of AMG Petronas explained the call. Mercedes-AMG agreed. "
                       "Under the Red flag, Red Bull stayed out. It was a Racing incident at the start."}
    out, _ = anon.anonymise(texts, primary_car="10")
    r = out["reason"]
    assert "AMG" not in r and "Petronas" not in r and "Mercedes" not in r and "Bull" not in r
    assert "The team manager of [team] explained" in r and "[team] agreed" in r
    assert "Under the Red flag" in r and "Racing incident" in r            # ordinary words are kept
    assert anon.residual_names(r) == []


def test_residual_check_sees_team_names():
    anon = Anonymiser(ROSTER, ["Mercedes-AMG PETRONAS F1 Team"])
    assert "team:petronas" in anon.residual_names("help from petronas engineers")
    assert anon.residual_names("Driver A spun at Turn 4.") == []
