"""Sky data for the Weekly Moon Wheel, computed from sky.py on every build (docs/wheel/sky.js).

moon:    every sidereal sign the Moon enters: [date, sign index, [[date, note], ...]]
planets: every sign change: {name: [[date from which it sits there, sign index], ...]}
static/wheel.js cuts the 7 days it needs out of this, so nothing is edited by hand.
Sidereal (Lahiri), US Eastern dates. Signs count from 0 = Aries.
"""
import datetime as dt
import json

import sky as S

PLANETS = [("♀", "Venus"), ("♂", "Mars"), ("♄", "Saturn")]


def jd(day):
    return S.jd_of(dt.datetime(day.year, day.month, day.day, tzinfo=S.TZ))


def sign(body, t):
    return int(S.lon(body, t) // 30)


def day(t):
    return S.to_local(t).date()


def changes(body, t0, t1, step):
    """(time, new sign) for each sign change, in either direction."""
    t, out = t0, []
    while t < t1:
        a, b = sign(body, t), sign(body, t + step)
        if a != b:
            edge = b * 30 if (b - a) % 12 == 1 else a * 30
            out.append((S.bisect(lambda x: S.wrap(S.lon(body, x) - edge), t, t + step), b))
        t += step
    return out


def meets(target, t0, t1):
    """Time in [t0, t1) when the Moon catches target(t), or None. The Moon moves under 40 degrees in a sign's stay."""
    f = lambda x: S.wrap(S.lon("Moon", x) - target(x))
    a, b = f(t0), f(t1)
    return S.bisect(f, t0, t1) if a < 0 <= b and b - a < 90 else None


def build(start, end):
    t0, t1 = jd(start), jd(end)
    moves = changes("Moon", t0 - 3, t1 + 3, 0.25)
    moon = []
    for (t, s), (u, _) in zip(moves, moves[1:]):
        notes = []
        for _, p in PLANETS:
            if (m := meets(lambda x: S.lon(p, x), t, u)) is not None:
                notes.append((m, f"Moon meets {p} in {S.SIGNS[s]}"))
        for angle, name in ((0, "New Moon"), (180, "Full Moon")):
            if (m := meets(lambda x: S.lon("Sun", x) + angle, t, u)) is not None:
                notes.append((m, f"{name} on {day(m):%b} {day(m).day}"))
        moon.append([str(day(t)), s, [[str(day(m)), n] for m, n in sorted(notes)]])
    planets = [{"glyph": g, "label": p, "at": [[str(day(t0 - 3)), sign(p, t0 - 3)]]
                + [[str(day(t)), s] for t, s in changes(p, t0 - 3, t1 + 3, 1)]} for g, p in PLANETS]
    return {"from": str(start), "to": str(end), "moon": moon, "planets": planets}


def script(today):
    """From the start of last month to the end of the year after next, so the page runs even if builds stop."""
    first = (today.replace(day=1) - dt.timedelta(days=1)).replace(day=1)
    return "window.MOON_SKY = " + json.dumps(build(first, dt.date(today.year + 2, 12, 31)), ensure_ascii=False, separators=(",", ":")) + ";\n"
