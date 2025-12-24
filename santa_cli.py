#!/usr/bin/env python3
import math
import sys
import time
from typing import Optional, Tuple

import requests

SANTA_INFO_URL = "https://santa-api.appspot.com/info?client=web&language=en&fingerprint=&routeOffset=0&streamOffset=0"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "SantaCLI/1.0 (https://github.com/nicholas)"

# ANSI colors
RED = "\033[31m"
GREEN = "\033[32m"
CYAN = "\033[36m"
WHITE = "\033[37m"
BOLD = "\033[1m"
RESET = "\033[0m"

SLEIGH_SPEED_KMH = 1800  # Cute, magical speed
MAGIC_FACTOR = 0.92      # A little North Pole efficiency

SANTA_ASCII = f"""
{RED}{BOLD}           _{RESET}
{RED}{BOLD}          / \\{RESET}   {WHITE}* ❄ *{RESET}
{RED}{BOLD}   _     / _ \\{RESET}  {WHITE}❄   *{RESET}
{RED}{BOLD}  |_|---|_/ \\_|{RESET}  {GREEN}Ho Ho Ho!{RESET}
{RED}{BOLD}   / \\   /_/\\\\{RESET}   {WHITE}* ❄ *{RESET}
{RED}{BOLD}  /___\\  |__|{RESET}
{CYAN}{BOLD}  ~~~ ~~~ ~~~ ~~~ ~~~ ~~~{RESET}
"""


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def parse_latlon(s: str) -> Optional[Tuple[float, float]]:
    try:
        parts = [p.strip() for p in s.split(",")]
        if len(parts) != 2:
            return None
        return float(parts[0]), float(parts[1])
    except Exception:
        return None


def geocode_location(query: str) -> Optional[Tuple[float, float, str]]:
    headers = {"User-Agent": USER_AGENT}
    params = {"q": query, "format": "json", "limit": 1}
    try:
        resp = requests.get(NOMINATIM_URL, params=params, headers=headers, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if not data:
            return None
        item = data[0]
        display = item.get("display_name", query)
        return float(item["lat"]), float(item["lon"]), display
    except Exception:
        return None


def fetch_santa_info() -> Tuple[float, float, int]:
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(SANTA_INFO_URL, headers=headers, timeout=10)
    resp.raise_for_status()
    info = resp.json()
    loc_str = info.get("location")
    now_ms = int(info.get("now")) if info.get("now") else int(time.time() * 1000)
    if not loc_str:
        raise RuntimeError("Santa location missing from API response")
    parsed = parse_latlon(loc_str)
    if parsed is None:
        raise RuntimeError("Santa location format invalid")
    lat, lon = parsed
    return lat, lon, now_ms


def format_eta(hours: float) -> str:
    total_minutes = max(1, int(hours * 60))
    h = total_minutes // 60
    m = total_minutes % 60
    if h <= 0:
        return f"{m} min"
    return f"{h} hr {m} min"


def main():
    print(SANTA_ASCII)
    print(f"{BOLD}{GREEN}Welcome to the Santa Tracker CLI!{RESET}")
    print(f"{WHITE}Tell me where you are (city, address, or 'lat,lon'):{RESET}")

    try:
        query = input(f"{CYAN}> {RESET}").strip()
    except KeyboardInterrupt:
        print("\nGoodbye!")
        return

    user_coords = parse_latlon(query)
    display_name = None
    if user_coords is None:
        result = geocode_location(query)
        if result is None:
            print(f"{RED}Sorry, couldn't find that place. Try 'lat,lon' like '51.5074,-0.1278'.{RESET}")
            return
        user_lat, user_lon, display_name = result
    else:
        user_lat, user_lon = user_coords
        display_name = query

    try:
        santa_lat, santa_lon, now_ms = fetch_santa_info()
    except Exception as e:
        print(f"{RED}Failed to reach Santa HQ: {e}{RESET}")
        return

    distance_km = haversine_km(user_lat, user_lon, santa_lat, santa_lon)
    effective_speed = SLEIGH_SPEED_KMH * MAGIC_FACTOR
    eta_hours = distance_km / effective_speed

    snow = "❄ " * 10
    print(f"\n{WHITE}{snow}{RESET}")
    print(f"{BOLD}{GREEN}Your location:{RESET} {WHITE}{display_name}{RESET}")
    print(f"{BOLD}{CYAN}Santa's current position:{RESET} {WHITE}{santa_lat:.4f}, {santa_lon:.4f}{RESET}")
    print(f"{BOLD}{GREEN}Distance to you:{RESET} {WHITE}{distance_km:,.1f} km{RESET}")
    print(f"{BOLD}{CYAN}Estimated arrival time:{RESET} {WHITE}{format_eta(eta_hours)}{RESET}")
    print(f"{WHITE}{snow}{RESET}\n")

    tips = (
        f"{GREEN}Tip:{RESET} For best results, enter a city or 'lat,lon'.\n"
        f"{CYAN}Note:{RESET} ETA uses a magical sleigh speed of {SLEIGH_SPEED_KMH} km/h."
    )
    print(tips)


if __name__ == "__main__":
    main()
