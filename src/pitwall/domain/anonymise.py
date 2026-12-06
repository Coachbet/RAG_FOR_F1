"""Anonymisation of stewards' decisions: drivers become "Driver A", "Driver B"... (no personal data kept).

Per decision, the driver concerned by the decision is always "Driver A"; the other cars get the next letters in
order of appearance. Names come from a roster built from the "No / Driver" field of every downloaded decision
(so it covers reserve and rookie drivers too), and car numbers are replaced wherever they appear.
Team names are replaced by "[team]" (a team identifies its two drivers), including partial names written another
way than in the "Competitor" field ("AMG Petronas" for "Mercedes-AMG PETRONAS F1 Team"): every distinctive word
of a team name is replaced, in its original, Title and UPPER case.
The stewards' names (signature block of every decision) are removed: they are real people, and they identify the
race, so a model could learn the panel instead of the incident.
"""
from __future__ import annotations

import re
import string
import unicodedata
from dataclasses import dataclass, field

_CAR_LIST = r"(?:No\.?\s*|number\s*|#)?(\d{1,2})\b((?:\s*(?:,|and|&|/)\s*(?:No\.?\s*|#)?\d{1,2}\b)*)"
_DRIVER_OF = re.compile(r"\b(?:the\s+)?driver\s+of\s+Car\s*" + r"(?:No\.?\s*|number\s*|#)?(\d{1,2})\b", re.I)
_CARS = re.compile(r"\b(Cars?)\s*" + _CAR_LIST, re.I)
_NUM = re.compile(r"\d{1,2}")

# Short team names that appear in reasons; the full competitor names come from the decisions themselves.
TEAM_NAMES = ["Red Bull Racing", "Racing Bulls", "Red Bull", "Ferrari", "Mercedes", "McLaren", "Aston Martin",
              "Williams", "Alpine", "Haas", "Kick Sauber", "Sauber", "Audi", "Cadillac", "Visa Cash App RB"]


# Words of team names that are also ordinary words of a decision ("Red flag", "Racing incident"): never replaced.
GENERIC_TEAM_WORDS = {"f1", "formula", "one", "team", "racing", "the", "and", "red", "app", "rb", "hp", "of"}


def team_words(teams: list[str]) -> list[str]:
    """Distinctive words of the team names: "Mercedes-AMG PETRONAS F1 Team" -> AMG, Mercedes, PETRONAS..."""
    words = set()
    for team in teams:
        for w in re.split(r"[\s\-/]+", team or ""):
            w = w.strip(".,()")
            if len(w) >= 3 and not w.isdigit() and w.lower() not in GENERIC_TEAM_WORDS:
                words |= {w, w.title(), w.upper()}
    return sorted(words, key=len, reverse=True)


def fold(text: str) -> str:
    """Remove accents: "Hülkenberg" -> "Hulkenberg", "Pérez" -> "Perez"."""
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def parse_driver_field(value: str) -> tuple[str, str]:
    """"10 - Pierre Gasly" -> ("10", "Pierre Gasly")."""
    m = re.match(r"\s*(\d{1,2})\s*[-–:]?\s*(.*)", value or "")
    return (m.group(1), " ".join(m.group(2).split())) if m else ("", " ".join((value or "").split()))


def driver_code(full: str) -> str:
    """Three-letter timing code: "Lewis Hamilton" -> "HAM" (first letters of the surname)."""
    parts = [p for p in re.sub("['\u2019]", "", fold(full)).split() if p.rstrip(".").lower() not in {"jr", "junior"}]
    return parts[-1][:3].upper() if len(parts) >= 2 and len(parts[-1]) >= 3 else ""


# A driver missing from the roster (reserve in practice), named in the text: "Car 89 (Patricio O'Ward)".
_NAMED = re.compile(r"\bCar\s*(\d{1,2})\s*\(([A-Z][\w'\u2019-]+(?:\s+[A-Z][\w'\u2019-]+)+)\)")


@dataclass
class Anonymiser:
    roster: dict[str, str] = field(default_factory=dict)   # driver full name -> car number
    teams: list[str] = field(default_factory=list)          # full competitor names
    stewards: list[str] = field(default_factory=list)       # signature lines, e.g. "First Last First Last"

    def _steward_patterns(self) -> list[re.Pattern]:
        """Each signature line, then each capitalised word of 4+ letters in it (names split over two lines)."""
        words = {w for line in self.stewards for w in line.split() if len(w) >= 4 and w[:1].isupper()}
        phrases = sorted(set(self.stewards) | words, key=len, reverse=True)
        return [re.compile(rf"(?<![\w-]){re.escape(p)}(?![\w-])") for p in phrases if p]

    def _name_patterns(self) -> list[tuple[re.Pattern, str]]:
        """(pattern, car number) for full names, then surnames, then first names, longest first."""
        variants: dict[str, str] = {}
        for full, car in self.roster.items():
            parts = full.split()
            for v in {full, fold(full)}:
                variants.setdefault(v, car)
            if len(parts) >= 2:
                for v in {parts[-1], fold(parts[-1]), " ".join(parts[1:]), fold(" ".join(parts[1:]))}:
                    if len(v) > 2:
                        variants.setdefault(v, car)
                for v in {parts[0], fold(parts[0])}:
                    if len(v) > 2:
                        variants.setdefault(v, car)
            if driver_code(full):
                variants.setdefault(driver_code(full), car)
        ordered = sorted(variants.items(), key=lambda kv: -len(kv[0]))
        return [(re.compile(rf"(?<![\w-]){re.escape(n)}(?![\w-])"), car) for n, car in ordered]

    def anonymise(self, texts: dict[str, str], primary_car: str) -> tuple[dict[str, str], dict[str, str]]:
        """Anonymise several fields of ONE decision with a shared mapping. Returns (texts, car -> letter)."""
        letters: dict[str, str] = {}

        def letter(car: str) -> str:
            car = str(int(car))
            if car not in letters:
                letters[car] = string.ascii_uppercase[len(letters) % 26]
            return letters[car]

        if primary_car:
            letter(primary_car)
        for t in texts.values():                     # fix the letters in order of appearance, field by field
            for m in _CARS.finditer(t or ""):
                for n in _NUM.findall(m.group(0)):
                    letter(n)

        named = {" ".join(m.group(2).split()): m.group(1) for t in texts.values() for m in _NAMED.finditer(t or "")
                 if not any(team in m.group(2) for team in [*self.teams, *TEAM_NAMES] if team)}
        names = Anonymiser({**named, **self.roster})._name_patterns()
        teams = sorted(set(self.teams) | set(TEAM_NAMES), key=len, reverse=True)
        team_word_pats = [re.compile(rf"(?<!\w){re.escape(w)}(?!\w)") for w in team_words(teams)]
        steward_pats = self._steward_patterns()
        out = {}
        for key, t in texts.items():
            t = t or ""
            for pat, car in names:
                t = pat.sub(lambda _m, c=car: f"Driver {letter(c)}", t)
            t = _DRIVER_OF.sub(lambda m: f"Driver {letter(m.group(1))}", t)
            t = _CARS.sub(lambda m: self._cars(m, letter), t)
            for team in teams:
                if team:
                    t = re.sub(rf"(?<!\w){re.escape(team)}(?!\w)", "[team]", t)
            for pat in team_word_pats:
                t = pat.sub("[team]", t)
            for pat in steward_pats:
                t = pat.sub("", t)
            t = re.sub(r"\s{2,}", " ", t).strip()
            out[key] = re.sub(r"\[team\](?:[\s\-/]+\[team\])+", "[team]", t)
        return out, letters

    @staticmethod
    def _cars(m: re.Match, letter) -> str:
        nums = _NUM.findall(m.group(0))
        word = "Drivers" if len(nums) > 1 or m.group(1).lower() == "cars" else "Driver"
        ls = [letter(n) for n in nums]
        return f"{word} {ls[0]}" if len(ls) == 1 else f"{word} {', '.join(ls[:-1])} and {ls[-1]}"

    def residual_names(self, text: str) -> list[str]:
        """Driver, steward or team names still present: always empty after anonymise().

        Team words are searched in any case here (stricter than the replacement), so a team written in an
        unexpected way shows up in the data report instead of passing silently.
        """
        found = [p.pattern for p in self._steward_patterns() if p.search(text)]
        teams = set(self.teams) | set(TEAM_NAMES)
        found += [f"team:{w}" for w in {w.lower() for w in team_words(list(teams))}
                  if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", text, re.I)]
        for full in self.roster:
            for v in {full, full.split()[-1], fold(full), fold(full.split()[-1]), driver_code(full)}:
                if len(v) > 2 and re.search(rf"(?<![\w-]){re.escape(v)}(?![\w-])", text):
                    found.append(v)
        return sorted(set(found))
