# Santa Tracker CLI

A cute, themed command-line app that asks where you are and tells you how far away Santa is and how long he will take to get to you.

## Features
- Uses the official Santa Tracker API to get Santa's current position
- Geocodes your location (city/address or `lat,lon`)
- Calculates great-circle distance and a magical ETA
- Festive ASCII art and colorful output

## Quick Start

### Create & activate virtual environment (optional)
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies
```bash
pip install -r requirements.txt
```

### Run
```bash
python santa_cli.py
```
Enter a city, address, or coordinates like `51.5074,-0.1278` when prompted.

## Notes
- Geocoding uses OpenStreetMap Nominatim and requires a network connection.
- ETA is a fun estimate using a configurable sleigh speed; real Santa may be faster!

## Configuration
You can tweak the speed and magic factor inside `santa_cli.py`:
- `SLEIGH_SPEED_KMH = 1800`
- `MAGIC_FACTOR = 0.92`
