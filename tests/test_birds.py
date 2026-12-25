import sys, pathlib
from datetime import datetime, date
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import birds

D = [
    {"common_name": "Black-capped Chickadee", "scientific_name": "Poecile atricapillus", "confidence": 0.91},
    {"common_name": "Blue Jay", "scientific_name": "Cyanocitta cristata", "confidence": 0.74},
    {"common_name": "Black-capped Chickadee", "scientific_name": "Poecile atricapillus", "confidence": 0.66},
]

def test_log_and_count(tmp_path):
    log = tmp_path / "b.csv"
    birds.log_detections(D, when=datetime(2026, 12, 25, 9, 0), log=log)
    c = birds.species_today(log=log, day=date(2026, 12, 25))
    assert c["Black-capped Chickadee"] == 2 and c["Blue Jay"] == 1

def test_first_of_day_dedupes():
    new = birds.first_of_day(D, already={"Blue Jay"})
    assert [d["common_name"] for d in new] == ["Black-capped Chickadee"]
