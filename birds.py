"""Shazam for birds: a mic by your window names every bird that sings, all day.

It records 9-second clips from your microphone, runs each one through BirdNET
(the Cornell Lab of Ornithology / Chemnitz University bird sound model, which
knows 6,000+ species), keeps detections above MIN_CONFIDENCE, logs them to
birds.csv and pings your phone the first time a species shows up each day.

Runs offline once installed. A Raspberry Pi with a USB mic works.
  python birds.py              listen to the default mic
  python birds.py --file x.wav analyse a recording instead
  python birds.py --report     today's species list from birds.csv
"""
import csv
import os
import sys
import tempfile
from collections import Counter
from datetime import date, datetime
from pathlib import Path

from dotenv import load_dotenv

from notify import notify

HERE = Path(__file__).parent
LOG = HERE / "birds.csv"
SR = 48000
CLIP_SECONDS = 9


def analyse(path, lat, lon, min_conf, when=None):
    """Return [{common_name, scientific_name, confidence, start_time, end_time}] for one recording."""
    from birdnetlib import Recording
    from birdnetlib.analyzer import Analyzer

    global _ANALYZER
    try:
        _ANALYZER
    except NameError:
        _ANALYZER = Analyzer()  # loads the model once (~1 s)
    rec = Recording(_ANALYZER, str(path), lat=lat, lon=lon, date=when or datetime.now(), min_conf=min_conf)
    rec.analyze()
    return rec.detections


def log_detections(dets, when=None, log=LOG):
    when = when or datetime.now()
    new_file = not Path(log).exists()
    with open(log, "a", newline="") as fh:
        w = csv.writer(fh)
        if new_file:
            w.writerow(["time", "common_name", "scientific_name", "confidence"])
        for d in dets:
            w.writerow([when.isoformat(timespec="seconds"), d["common_name"], d["scientific_name"],
                        f"{d['confidence']:.2f}"])


def species_today(log=LOG, day=None):
    day = (day or date.today()).isoformat()
    if not Path(log).exists():
        return Counter()
    with open(log) as fh:
        return Counter(r["common_name"] for r in csv.DictReader(fh) if r["time"].startswith(day))


def first_of_day(dets, already):
    """Species in this clip that have not been heard yet today."""
    seen, out = set(already), []
    for d in sorted(dets, key=lambda d: -d["confidence"]):
        if d["common_name"] not in seen:
            seen.add(d["common_name"])
            out.append(d)
    return out


def handle(dets):
    already = species_today()
    new = first_of_day(dets, already)
    log_detections(dets)
    for d in dets:
        print(f"{datetime.now():%H:%M:%S}  {d['common_name']:<28} {d['confidence']:.0%}")
    for d in new:
        notify("New bird today", f"{d['common_name']} ({d['scientific_name']}), {d['confidence']:.0%} sure",
               f"https://www.allaboutbirds.org/guide/{d['common_name'].replace(' ', '_')}")


def listen(lat, lon, min_conf, device=None):
    import sounddevice as sd
    import soundfile as sf

    print("listening... (Ctrl+C to stop)")
    tmp = Path(tempfile.gettempdir()) / "bird_clip.wav"
    while True:
        audio = sd.rec(int(CLIP_SECONDS * SR), samplerate=SR, channels=1, dtype="float32", device=device)
        sd.wait()
        sf.write(tmp, audio, SR)
        handle(analyse(tmp, lat, lon, min_conf))


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", help="analyse an audio file instead of the mic")
    ap.add_argument("--device", help="microphone name or index (python -m sounddevice lists them)")
    ap.add_argument("--report", action="store_true", help="print today's species")
    a = ap.parse_args()
    load_dotenv(HERE / ".env")
    lat = float(os.getenv("HOME_LAT", "45.9636"))
    lon = float(os.getenv("HOME_LON", "-66.6431"))
    conf = float(os.getenv("MIN_CONFIDENCE", "0.6"))
    if a.report:
        today = species_today()
        print(f"{len(today)} species today")
        for name, n in today.most_common():
            print(f"  {name:<28} {n} clips")
        sys.exit()
    if a.file:
        handle(analyse(a.file, lat, lon, conf))
    else:
        listen(lat, lon, conf, a.device)
