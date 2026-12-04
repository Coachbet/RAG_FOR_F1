from pitwall.domain.anonymise import Anonymiser


def test_driver_codes_are_removed():
    a = Anonymiser(roster={"Lewis Hamilton": "44", "Lando Norris": "4"})
    out, _ = a.anonymise({"text": "Car 44 (HAM) was passed by NOR."}, "44")
    assert out["text"] == "Driver A (Driver A) was passed by Driver B."
    assert a.residual_names("HAM braked late") == ["HAM"]


def test_reserve_driver_named_only_in_the_text():
    a = Anonymiser(roster={"Arvid Lindblad": "36"})
    text = "The driver of Car 36 (Arvid Lindblad) impeded the driver of Car 89 (Patricio O’Ward). OWA was fast."
    out, _ = a.anonymise({"text": text}, "36")
    assert "Ward" not in out["text"] and "OWA" not in out["text"]


def test_reserve_driver_written_without_driver_of():
    a = Anonymiser(roster={"Arvid Lindblad": "36"})
    text = "Car 89 (Patricio O’Ward) was on a fast lap. OWA had to lift."
    out, _ = a.anonymise({"text": text}, "36")
    assert "Ward" not in out["text"] and "OWA" not in out["text"]


def test_team_in_brackets_is_not_taken_for_a_driver():
    a = Anonymiser(roster={"Arvid Lindblad": "36"})
    out, _ = a.anonymise({"text": "Car 14 (Aston Martin) was released."}, "14")
    assert out["text"] == "Driver A ([team]) was released."
