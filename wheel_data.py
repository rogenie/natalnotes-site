"""Sky data for the Weekly Moon Wheel, computed from sky.py on every build (docs/wheel/sky.js).

moon:    every sidereal sign the Moon enters: [date, sign index, [[date, note], ...]]
planets: every sign change: {name: [[date from which it sits there, sign index], ...]}
lines:   freshly written predictions, {date the Moon enters: 12 lines, Aries first}
static/wheel.js cuts the 7 days it needs out of this, so nothing is edited by hand.
Sidereal (Lahiri), US Eastern dates. Signs count from 0 = Aries.
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

import yaml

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
    sky_ = build(first, dt.date(today.year + 2, 12, 31))
    sky_["lines"] = fresh(today)
    return "window.MOON_SKY = " + json.dumps(sky_, ensure_ascii=False, separators=(",", ":")) + ";\n"


# ---------- fresh prediction lines: content/wheel/<date the Moon enters the sign>.yml ----------
LINES = Path(__file__).parent / "content" / "wheel"
ASPECTS = {"Mars": (4, 7, 8), "Jupiter": (5, 7, 9), "Saturn": (3, 7, 10)}  # every other planet: the 7th only
RULERS = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
HOUSES = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th", "12th"]
MONTHS = "January February March April May June July August September October November December".split()


def stays(start, days):
    """What the sky holds for each Moon stay from the one in progress on `start`."""
    t0 = jd(start)
    moves = changes("Moon", t0 - 3, t0 + days + 3, 0.25)
    out = []
    for (t, s), (u, _) in zip(moves, moves[1:]):
        if u <= t0 or t >= t0 + days:
            continue
        with_, sees, events = {}, {}, []
        for p in S.GRAHAS:
            there = {sign(p, t + 0.01), sign(p, u - 0.01)}
            if s in there:
                m = meets(lambda x: S.lon(p, x), t, u)
                with_[p] = f"exact {day(m):%b} {day(m).day}" if m else "same sign, no exact meeting"
            if p not in ("Rahu", "Ketu") and any((s - q) % 12 + 1 in ASPECTS.get(p, (7,)) for q in there):
                sees[p] = S.SIGNS[sign(p, t + 0.01)]
            if len(there) > 1:
                events.append(f"{p} moves into {S.SIGNS[sign(p, u - 0.01)]}")
        for angle, name in ((0, "New Moon"), (180, "Full Moon")):
            if (m := meets(lambda x: S.lon("Sun", x) + angle, t, u)) is not None:
                events.append(f"{name} {day(m):%b} {day(m).day} in {S.place(S.lon('Moon', m))['nakshatra']}")
        out.append({"date": str(day(t)), "leaves": str(day(u)), "sign": s, "with": with_, "sees": sees, "events": events,
                    "ruler": f"{RULERS[s]} in {S.SIGNS[sign(RULERS[s], t + 0.01)]}"})
    return out


def check_lines(stay, lines):
    """Problems with one file's 12 lines, measured against the computed sky."""
    errs, s = [], stay["sign"]
    known = {"Moon", RULERS[s], *stay["with"], *stay["sees"]} | {e.split()[0] for e in stay["events"]}
    text_events = " ".join(stay["events"])
    if not isinstance(lines, dict) or set(lines) != set(S.SIGNS):
        return ["needs exactly one line for each of the 12 Moon signs"]
    if len(set(lines.values())) < 12:
        errs.append("two signs share the same line")
    if len({re.split(r"(?<=[.!?]) ", str(x))[-1] for x in lines.values()}) < 12:
        errs.append("two signs share the same last sentence")
    for name, line in lines.items():
        house = HOUSES[(s - S.SIGNS.index(name)) % 12]
        words = len(str(line).split())
        if not 24 <= words <= 50:  # the full reading has to fit in a 44 second script
            errs.append(f"{name}: {words} words, wants 24 to 50")
        parts = re.split(r"(?<=[.!?]) ", str(line))  # the wheel shows the first and last sentence
        if not str(line)[:1].islower() or len(parts) < 3:
            errs.append(f"{name}: starts in lower case (it follows 'your first house, so') and has 3 or more sentences")
        if len(parts[0].split()) > 12 or len(parts[-1].split()) > 11:
            errs.append(f"{name}: first sentence up to 12 words, last up to 11, so the caption stays short")
        for p in S.GRAHAS + ["Uranus", "Neptune", "Pluto"]:
            if re.search(rf"\b{p}\b", line) and p not in known:
                errs.append(f"{name}: {p} has no part in this stay")
        for h in re.findall(r"\b\d+(?:st|nd|rd|th)\b", line):
            if h != house:
                errs.append(f"{name}: says {h}, the Moon is in the {house}")
        for z in S.SIGNS:
            if re.search(rf"\b{z}\b", line) and z not in (name, S.SIGNS[s]):
                errs.append(f"{name}: names {z}, the Moon is in {S.SIGNS[s]}")
        for kind in ("New Moon", "Full Moon", "eclipse", "retrograde"):
            if kind.lower() in line.lower() and kind not in text_events:
                errs.append(f"{name}: no {kind} in this stay")
        for m, d in re.findall(rf"\b({'|'.join(x[:3] for x in MONTHS)})[a-z]* (\d+)\b", line):
            days_ = {f"{x:%b} {x.day}" for x in (dt.date.fromisoformat(stay["date"]) + dt.timedelta(i) for i in range(4)) if str(x) <= stay["leaves"]}
            if f"{m} {d}" not in days_:
                errs.append(f"{name}: {m} {d} is outside this stay")
        if re.search(r"tarot|death|die\b|illness|disease|pregnan|accident|guarantee|soulmate|will meet|[\"“”—<>]", line, re.I):
            errs.append(f"{name}: a word or mark the wheel doesn't use")
    return errs


def fresh(today):
    """{entry date: 12 lines, Aries first} for every file that passes. A file that fails is skipped, so the fixed lines show."""
    files = {f.stem: f for f in sorted(LINES.glob("*.yml"))}
    out = {}
    if files:
        first = max(dt.date.fromisoformat(min(files)), today - dt.timedelta(days=10))
        for stay in stays(first, 90):
            if f := files.get(stay["date"]):
                lines = yaml.safe_load(f.read_text(encoding="utf-8"))
                errs = check_lines(stay, lines)
                for e in errs:
                    print(f"WARNING {f.name}: {e}")
                if not errs:
                    out[stay["date"]] = [lines[n] for n in S.SIGNS]
    return out


if __name__ == "__main__":  # the writing brief: python3 wheel_data.py [start date] [days]
    begin = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date.today()
    have = fresh(begin)
    for st in stays(begin, int(sys.argv[2]) if len(sys.argv) > 2 else 28):
        print(f"\n{st['date']} to {st['leaves']}  Moon in {S.SIGNS[st['sign']]}  [{'written' if st['date'] in have else 'NEEDS LINES'}]")
        print("  with the Moon:", "; ".join(f"{p} ({v})" for p, v in st["with"].items()) or "no planet")
        print("  aspecting it: ", "; ".join(f"{p} from {v}" for p, v in st["sees"].items()) or "none")
        print("  sign's ruler: ", st["ruler"], "| events:", "; ".join(st["events"]) or "none")
        print("  houses:       ", ", ".join(f"{n} {HOUSES[(st['sign'] - i) % 12]}" for i, n in enumerate(S.SIGNS)))
