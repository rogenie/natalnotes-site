#!/usr/bin/env python3
"""Prints next week's data block for the Weekly Moon Wheel, straight from sky.py's ephemeris.

    python3 wheel_week.py 2027-01-07           # print the 7-day block starting Jan 7, 2027
    python3 wheel_week.py 2027-01-07 --write   # also save it to docs/wheel/week.js

Sidereal (Lahiri), US Eastern dates. Planet signs are where each planet spends most of the week.
"""
import datetime as dt
import re
import sys
from pathlib import Path

import sky as S

FILE = Path(__file__).parent / "docs" / "wheel" / "week.js"
PLANETS = [("♀", "Venus"), ("♂", "Mars"), ("♄", "Saturn")]


def jd(day, hour=0):
    return S.jd_of(dt.datetime(day.year, day.month, day.day, hour, tzinfo=S.TZ))


def label(d):
    return f"{d:%b}".upper() + f" {d.day}"


def sign_of(body, t):
    return int(S.lon(body, t) // 30)


def crossings(f, t0, t1, step=0.1):
    """Times in [t0, t1) when f rises through zero."""
    t = t0
    while t < t1:
        if f(t) < 0 <= f(t + step) and f(t + step) - f(t) < 90:
            r = S.bisect(f, t, t + step)
            if r < t1:
                yield r
        t += step


def block(start):
    end = start + dt.timedelta(days=7)
    t0, t1, mid = jd(start), jd(end), jd(start + dt.timedelta(days=3), 12)
    phases = [(S.to_local(r), sign_of("Moon", r), n) for ang, n in ((0, "New Moon"), (180, "Full Moon"))
              for r in crossings(lambda x: S.wrap(S.lon("Moon", x) - S.lon("Sun", x) - ang), t0, t1 + 2)]
    rows = []
    for r in sorted(x for s in range(12) for x in crossings(lambda x: S.wrap(S.lon("Moon", x) - s * 30), t0, t1)):
        s = sign_of("Moon", r + 0.01)
        notes = [f"Moon meets {b} in {S.SIGNS[s]}" for _, b in PLANETS
                 for c in crossings(lambda x: S.wrap(S.lon("Moon", x) - S.lon(b, x)), r, r + 2.6) if sign_of("Moon", c) == s]
        notes += [f"{n} on {w:%b} {w.day}" for w, ps, n in phases if ps == s and 0 <= S.jd_of(w) - r < 2.6]
        rows.append(f'    {{ sign: "{S.SIGNS[s]}", date: "{label(S.to_local(r))}", note: "{" · ".join(notes) or "Moon enters " + S.SIGNS[s]}" }}')
    pl = [f'    {{ glyph: "{g}", sign: "{S.SIGNS[sign_of(b, mid)]}", label: "{b.upper()}" }}' for g, b in PLANETS]
    return (f'window.WEEK = {{\n  dates: "{label(start)} – {label(end - dt.timedelta(days=1))} · SIDEREAL",\n'
            "  moonJourney: [\n" + ",\n".join(rows) + "\n  ],\n  planets: [\n" + ",\n".join(pl) + "\n  ]\n};\n")


if __name__ == "__main__":
    out = block(dt.date.fromisoformat(sys.argv[1]))
    print(out)
    if "--write" in sys.argv:
        text = FILE.read_text(encoding="utf-8")
        FILE.write_text(re.sub(r"^window\.WEEK = \{.*?^\};\n", lambda _: out, text, flags=re.S | re.M), encoding="utf-8")
        print(f"Saved to {FILE}")
