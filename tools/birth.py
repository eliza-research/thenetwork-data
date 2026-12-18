"""Construct fictional, minute-precision births for a tropical Sun and rising sign.

This is a characterization device. There is no empirical personality inference.
See README.md for the coordinate conventions, references and accuracy check.
"""
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
from math import atan2, cos, degrees, radians, sin, tan
from zoneinfo import ZoneInfo


AS_OF = date(2026, 10, 12)
SIGNS = "Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
# Approximate city centers. Coordinates are shared by all births in that city.
CITIES = [
    ("New York, NY", "America/New_York", 40.71, -74.01),
    ("San Francisco, CA", "America/Los_Angeles", 37.77, -122.42),
    ("Seattle, WA", "America/Los_Angeles", 47.61, -122.33),
    ("Los Angeles, CA", "America/Los_Angeles", 34.05, -118.24),
    ("Chicago, IL", "America/Chicago", 41.88, -87.63),
    ("Boston, MA", "America/New_York", 42.36, -71.06),
    ("Denver, CO", "America/Denver", 39.74, -104.99),
    ("Austin, TX", "America/Chicago", 30.27, -97.74),
    ("Phoenix, AZ", "America/Phoenix", 33.45, -112.07),
    ("Atlanta, GA", "America/New_York", 33.75, -84.39),
    ("Miami, FL", "America/New_York", 25.76, -80.19),
    ("Philadelphia, PA", "America/New_York", 39.95, -75.17),
    ("Portland, OR", "America/Los_Angeles", 45.52, -122.68),
    ("Baltimore, MD", "America/New_York", 39.29, -76.61),
    ("Oakland, CA", "America/Los_Angeles", 37.80, -122.27),
    ("Newark, NJ", "America/New_York", 40.74, -74.17),
]


def choose(member_id, field, values):
    """A change to one draw cannot shift the draws for any other field."""
    seed = f"thenetwork-20261005-v2/{member_id}/{field}".encode()
    return values[int.from_bytes(sha256(seed).digest(), "big") % len(values)]


def age_on_snapshot(birthday):
    return AS_OF.year - birthday.year - ((AS_OF.month, AS_OF.day) < (birthday.month, birthday.day))


def positions(unix_seconds, lat, lon):
    # Days after J2000.0 at 12:00 UTC on 1 Jan 2000. UTC approximates UT1.
    d = unix_seconds / 86400 - 10957.5
    g = radians((357.529 + 0.98560028 * d) % 360)
    sun = (280.459 + 0.98564736 * d + 1.915 * sin(g) + 0.020 * sin(2 * g)) % 360
    obliquity = radians(23.439 - 0.00000036 * d)
    lst = radians((280.46061837 + 360.98564736629 * d + lon) % 360)
    # Eastern intersection of ecliptic and horizon at these nonpolar latitudes.
    asc = degrees(atan2(cos(lst), -sin(lst) * cos(obliquity) - tan(radians(lat)) * sin(obliquity))) % 360
    return sun, asc


def inside(deg, sign, margin=1):
    return SIGNS[int(deg // 30)] == sign and margin <= deg % 30 <= 30 - margin


def birth(member, age, sun_sign, rising_sign):
    key = member["id"]
    hometown = CITIES[0 if member["homeCity"] == "nyc" else 1]
    city, tz, lat, lon = choose(key, "birthplace", [hometown] * 10 + CITIES)
    zone = ZoneInfo(tz)
    last = AS_OF.replace(year=AS_OF.year - age)
    first = last.replace(year=last.year - 1) + timedelta(days=1)
    candidates = []
    for i in range((last - first).days + 1):
        day = datetime.combine(first + timedelta(days=i), datetime.min.time(), tzinfo=zone)
        if not inside(positions(day.timestamp() + 43200, lat, lon)[0], sun_sign, 2):
            continue
        if day.utcoffset() != (day + timedelta(days=1)).utcoffset():
            continue  # No ambiguous or nonexistent times on clock-change days.
        candidates.append(day)
    day = choose(key, "birthday", candidates)
    midnight = day.timestamp()
    minutes = [m for m in range(1440) if inside(positions(midnight + 60 * m, lat, lon)[1], rising_sign)]
    local = day + timedelta(minutes=choose(key, "minute", minutes))
    sun, asc = positions(local.timestamp(), lat, lon)
    return {
        "date": local.date().isoformat(), "localTime": local.strftime("%H:%M"), "timeZone": tz,
        "city": city, "latitude": lat, "longitude": lon,
        "utc": local.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sunSign": sun_sign, "risingSign": rising_sign,
        "sunLongitude": round(sun, 4), "ascendantLongitude": round(asc, 4),
    }


def verify(record, age, swiss=None):
    instant = datetime.fromisoformat(record["utc"].replace("Z", "+00:00"))
    local = instant.astimezone(ZoneInfo(record["timeZone"]))
    assert local.strftime("%Y-%m-%d %H:%M") == record["date"] + " " + record["localTime"]
    assert age_on_snapshot(local.date()) == age
    lat, lon = record["latitude"], record["longitude"]
    sun, asc = positions(local.timestamp(), lat, lon)
    assert inside(sun, record["sunSign"]) and inside(asc, record["risingSign"])
    assert record["sunLongitude"] == round(sun, 4) and record["ascendantLongitude"] == round(asc, 4)
    if swiss is not None:
        jd = swiss.julday(instant.year, instant.month, instant.day, instant.hour + instant.minute / 60)
        ref_sun = swiss.calc_ut(jd, swiss.SUN, swiss.FLG_MOSEPH)[0][0]
        ref_asc = swiss.houses(jd, lat, lon, b"P")[1][0]
        assert inside(ref_sun, record["sunSign"], 0) and inside(ref_asc, record["risingSign"], 0)
        errors = abs(ref_sun - sun), abs(ref_asc - asc)
        assert max(errors) < 0.1, (local, errors)
        return errors
