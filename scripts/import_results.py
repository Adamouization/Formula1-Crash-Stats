"""Build the offline archive from the pinned F1DB release (CC BY 4.0)."""
import csv
import hashlib
import io
import json
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

VERSION = "v2026.23.0"
DIGEST = "4507ecb6ccdaba59a65432bcf2645bee9473a5d7ee04e70295c420a57a353780"
OUTPUT = Path(__file__).resolve().parents[1] / "app" / "data"
CRASH = {
    "Accident", "Accident damage", "Accident on formation lap", "Fatal accident",
    "Collision", "Collision damage", "Fatal collision",
}
STATUSES = ("DNF", "NC", "DSQ", "DNS", "DNQ", "DNPQ", "DNP", "EX")


def category(reason):
    if reason in CRASH:
        return "crashes"
    if reason.lower() in {"spin", "spun off"}:
        return "spins"
    return "other"


def build(archive):
    def rows(name):
        with archive.open(f"f1db-{name}.csv") as source:
            yield from csv.DictReader(io.TextIOWrapper(source, encoding="utf-8"))

    drivers = {d["id"]: d["name"] for d in rows("drivers")}
    races = {r["id"]: r for r in rows("races")}
    seen = set()
    totals = defaultdict(Counter)
    details = defaultdict(list)
    for row in rows("races-race-results"):
        race = races[row["raceId"]]
        year = int(row["year"])
        if (race["year"], race["round"]) != (row["year"], row["round"]):
            raise ValueError(f"Race mismatch: {row}")
        stats = totals[year]
        if race["id"] not in seen:
            seen.add(race["id"])
            stats["races"] += 1
        status = row["positionText"]
        if status.isdigit():
            stats["classified"] += 1
        elif status in STATUSES:
            stats[status.lower()] += 1
        else:
            raise ValueError(f"Unknown result: {status}")
        if status == "DNF":
            reason = row["reasonRetired"]
            group = category(reason)
            stats[group] += 1
            details[year].append([
                int(race["round"]), race["grandPrixId"].replace("-", " ").title(),
                drivers[row["driverId"]], reason or "Unspecified", group,
            ])
    if seen != races.keys() or sorted(totals) != list(range(1950, 2027)):
        raise ValueError("Incomplete calendar")
    seasons = []
    for year, stats in sorted(totals.items()):
        keys = ["races", "classified", "dnf", "crashes", "spins", "other"]
        keys.extend(s.lower() for s in STATUSES[1:])
        seasons.append({"year": year, **{k: stats[k] for k in keys}})
    return {"version": VERSION, "seasons": seasons}, details


def main(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected F1DB checksum")
    with zipfile.ZipFile(path) as archive:
        summary, details = build(archive)
    OUTPUT.mkdir(exist_ok=True)
    for name, data in (("summary", summary), ("details", details)):
        (OUTPUT / f"{name}.json").write_text(
            json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
