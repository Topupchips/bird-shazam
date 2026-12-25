# Bird Shazam

Put a mic by your window and it names every bird that sings, all day, and pings you when a new species shows up.

It uses [BirdNET](https://birdnet.cornell.edu/), the bird sound model from the Cornell Lab of
Ornithology and Chemnitz University of Technology, which recognises 6,000+ species. Everything
runs on your own machine, no internet needed after install.

```
09:14:02  Black-capped Chickadee       91%
09:14:11  Blue Jay                     74%
09:20:47  Dark-eyed Junco              82%
```

## Run it

```bash
git clone https://github.com/Topupchips/bird-shazam
cd bird-shazam
pip install -r requirements.txt
cp .env.example .env        # your location filters guesses to birds that live near you
python birds.py             # listen to the default mic
python birds.py --file backyard.wav   # or analyse a recording
python birds.py --report    # today's species list
```

`python -m sounddevice` lists your mics if you want a specific one (`--device`).

## How it works

1. Records 9 second clips from the mic.
2. BirdNET splits them into 3 second windows and scores every species, using your location and the
   week of the year so it does not guess a penguin in New Brunswick.
3. Detections above `MIN_CONFIDENCE` go into `birds.csv`.
4. The first time a species is heard each day you get a push (ntfy) or SMS (Twilio), with a link to its All About Birds page.

## Tips

* A cheap USB mic or a lavalier taped near a window works. Keep it out of the wind.
* Dawn (the first two hours after sunrise) is when you will catch the most.
* A Raspberry Pi 4 or 5 runs this fine around the clock.

BirdNET models are licensed CC BY-NC-SA 4.0, so non-commercial use. Made by [@anshgotenks](https://www.instagram.com/anshgotenks).
