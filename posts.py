"""Sidereal horoscopes, monthly sky overviews and guides for mynatalnotes.com.

Posts live in content/posts/*.md with YAML front matter:

  kind: forecast | overview | guide
  title: the query, as people type it
  sign: scorpio            (forecast only)
  month: 2027-01           (forecast and overview)
  slug: rahu-ketu-...      (guide only)
  date: 2026-12-06         (publish date; future-dated posts are not built)
  description: 150-160 characters, the direct answer
  faq: [{q, a}, ...]       3-5 real follow-up questions

URLs:
  forecast  /sidereal-horoscope/<sign>/<month>-<year>/
  overview  /vedic-astrology/<month>-<year>/
  guide     /guides/<slug>/

check_post() fails the build if any date or degree in the text is not in the computed sky
(content/sky/<yyyy-mm>.json, made by sky.py), or if a post breaks the editorial rules.
"""
import json
import re
import datetime as dt
from pathlib import Path

import markdown
import yaml

SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio",
         "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
HOUSE = {1: "self, body, how you come across", 2: "money, speech, family", 3: "effort, courage, siblings, messages",
         4: "home, mother, inner peace", 5: "creativity, romance, children, study", 6: "work, routines, health habits, conflict",
         7: "partners and close one-on-ones", 8: "change, shared money, what's hidden", 9: "beliefs, teachers, travel, luck",
         10: "career and reputation", 11: "gains, friends, goals", 12: "rest, endings, spending, the inner life"}
ORD = {1: "1st", 2: "2nd", 3: "3rd"}
BANNED = [r"\bguarantee", r"\bdefinitely will\b", r"\byou will meet\b", r"\bget pregnant\b", r"\binvest in\b",
          r"\bbuy (?:stock|crypto)", r"\bdiagnos", r"\bcures?\b", r"\bproves?\b", r"\b100%"]
MIN_WORDS = {"forecast": 900, "overview": 700, "guide": 900}
MAX_WORDS = {"forecast": 1900, "overview": 1800, "guide": 2200}


def ordinal(n):
    return ORD.get(n, f"{n}th")


def month_label(ym):
    y, m = map(int, ym.split("-"))
    return f"{MONTHS[m - 1]} {y}"


def month_slug(ym):
    y, m = map(int, ym.split("-"))
    return f"{MONTHS[m - 1].lower()}-{y}"


def load_sky(root):
    return {p.stem: json.loads(p.read_text()) for p in sorted((root / "content" / "sky").glob("*.json"))}


def post_path(p):
    if p["kind"] == "forecast":
        return f"/sidereal-horoscope/{p['sign']}/{month_slug(p['month'])}/"
    if p["kind"] == "overview":
        return f"/vedic-astrology/{month_slug(p['month'])}/"
    return f"/guides/{p['slug']}/"


def load_posts(root, today):
    posts = []
    for f in sorted((root / "content" / "posts").glob("*.md")):
        raw = f.read_text(encoding="utf-8")
        _, fm, body = raw.split("---", 2)
        p = yaml.safe_load(fm)
        p["body"], p["file"] = body.strip(), f.name
        if isinstance(p["date"], str):
            p["date"] = dt.date.fromisoformat(p["date"])
        if p["date"] > today:
            continue
        p["path"] = post_path(p)
        posts.append(p)
    posts.sort(key=lambda p: (p["date"], p["file"]))
    return posts


# ---------- accuracy check ----------

DEG_RE = re.compile(r"(\d{1,2})°(?:\s?(\d{1,2})['’′])?\s+(" + "|".join(SIGNS) + r")\b")
DATE_RE = re.compile(r"\b(" + "|".join(MONTHS) + r")\s+(\d{1,2})(?:\s?[–-]\s?(\d{1,2}))?(?:,?\s+(\d{4}))?\b")


BODY_NAMES = ["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Rahu", "Ketu",
              "Uranus", "Neptune", "Pluto"]


def event_names(e):
    t = e["type"]
    if t in ("ingress", "station"):
        return {e["body"]}
    if t in ("conjunction", "opposition"):
        return set(e["bodies"])
    if t in ("new_moon", "full_moon"):
        return {"Moon"}
    return {"eclipse"}


def sky_facts(sky, months):
    """dates: {iso date: names involved}; degs: [(sign, degree, names)].
    A date or degree in the text only passes if its sentence names something that
    actually happens on that date, or sits at that degree."""
    dates, degs, edges = {}, [], set()
    for ym in months:
        d = sky.get(ym)
        if not d:
            continue
        y, m = map(int, ym.split("-"))
        first = dt.date(y, m, 1)
        last = (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1))
        edges |= {first.isoformat(), last.isoformat()}
        for e in d["events"]:
            names = event_names(e)
            dates.setdefault(e["date"], []).append(names)
            if e["type"] == "ingress":
                degs += [(e["sign"], 0.0, names), (e["sign"], 29.99, names)]
            elif "deg" in e:
                degs.append((e["sign"], e["deg"], names | ({"Sun", "Moon"} if "eclipse" in names or "Moon" in names else set())))
        for key in ("positions_start", "positions_mid", "positions_end"):
            for b, pos in d[key].items():
                if b != "Moon":
                    degs.append((pos["sign"], pos["deg"], {b}))
    return dates, degs, edges


def named(sentence):
    low = sentence.lower()
    out = {b for b in BODY_NAMES if b.lower() in low}
    if "eclipse" in low:
        out.add("eclipse")
    return out


def sentences(text):
    return [x for x in re.split(r"(?<=[.!?])\s+|\n|\|", text) if x.strip()]


def months_for(p, sky):
    if p["kind"] in ("forecast", "overview"):
        y, m = map(int, p["month"].split("-"))
        prev = f"{y - (m == 1)}-{(m - 2) % 12 + 1:02d}"
        nxt = f"{y + (m == 12)}-{m % 12 + 1:02d}"
        return [prev, p["month"], nxt]
    return list(sky)


def check_post(p, sky):
    errs = []
    text = (p["body"] + "\n" + "\n".join(f"{f['q']} {f['a']}" for f in p.get("faq", [])) + "\n" + p["description"]
            + "\n" + "\n".join(p.get("summary", [])))
    if not 3 <= len(p.get("summary", [])) <= 5:
        errs.append("needs a 3-5 line `summary:` (the quick read at the top of the article)")
    dates, degs, edges = sky_facts(sky, months_for(p, sky))
    if p["kind"] == "forecast":
        edges |= {d.isoformat() for d in window(p)}   # the forecast's own first and last day
    if p["kind"] in ("forecast", "overview") and p["month"] not in sky:
        errs.append(f"no sky data for {p['month']}: run python3 sky.py {p['month']}")
    base_year = int(p["month"][:4]) if p.get("month") else p["date"].year
    for sent in sentences(text):
        here = named(sent)
        for m in DATE_RE.finditer(sent):
            mon, day, _, year = m.groups()
            mi = MONTHS.index(mon) + 1
            years = [int(year)] if year else [base_year, base_year + 1, base_year - 1]
            ok = False
            for y in years:
                try:
                    iso = dt.date(y, mi, int(day)).isoformat()
                except ValueError:
                    continue
                if iso in edges or any(n <= here for n in dates.get(iso, [])):
                    ok = True
            if not ok:
                errs.append(f"date doesn't match a computed event named in its sentence: '{m.group(0)}' in \"{sent.strip()[:90]}\"")
        for m in DEG_RE.finditer(sent):
            d, mins, sign = m.groups()
            val = int(d) + (int(mins) / 60 if mins else 0)
            tol = 0.35 if mins else 1.0
            if not any(s == sign and names <= here | {"Sun", "Moon"} and names & here and (abs(val - x) <= tol or (not mins and 0 <= x - val < 1.0))
                       for s, x, names in degs):
                errs.append(f"degree doesn't match a computed position named in its sentence: '{m.group(0)}' in \"{sent.strip()[:90]}\"")
    low = text.lower()
    for b in BANNED:
        if re.search(b, low):
            errs.append(f"banned phrase: '{b}'")
    words = len(re.findall(r"\b\w+\b", p["body"]))
    if not MIN_WORDS[p["kind"]] <= words <= MAX_WORDS[p["kind"]]:
        errs.append(f"{words} words; {p['kind']} needs {MIN_WORDS[p['kind']]}-{MAX_WORDS[p['kind']]}")
    if not p["body"].startswith("**"):
        errs.append("first paragraph must be the bold direct answer")
    if not 3 <= len(p.get("faq", [])) <= 5:
        errs.append("needs 3-5 FAQ entries")
    if not 120 <= len(p["description"]) <= 165:
        errs.append(f"description is {len(p['description'])} characters; keep it 120-165")
    if p["kind"] == "forecast" and p["sign"].title() not in SIGNS:
        errs.append(f"unknown sign {p['sign']}")
    return [f"{p['file']}: {e}" for e in errs]


# ---------- generated tables ----------

def describe(e):
    t = e["type"]
    if t == "ingress":
        return f"{e['body']} enters {e['sign']}" + (" (retrograde)" if e["retrograde"] and e["body"] not in ("Rahu", "Ketu") else "")
    if t == "station":
        return f"{e['body']} turns {e['direction']} at {e['dms']} {e['sign']}"
    if t == "new_moon":
        return f"New Moon at {e['dms']} {e['sign']}, {e['nakshatra']}"
    if t == "full_moon":
        return f"Full Moon at {e['dms']} {e['sign']}, {e['nakshatra']}"
    if t == "solar_eclipse":
        return f"{e['kind'].title()} solar eclipse at {e['dms']} {e['sign']}, {e['nakshatra']}"
    if t == "lunar_eclipse":
        return f"{e['kind'].title()} lunar eclipse at {e['dms']} {e['sign']}, {e['nakshatra']}"
    a, b = e["bodies"]
    if t == "conjunction":
        return f"{a} meets {b} at {e['dms']} {e['sign']}"
    return f"{a} opposite {b} ({a} at {e['dms']} {e['sign']})"


def house_of(sign, rising):
    return (SIGNS.index(sign) - SIGNS.index(rising)) % 12 + 1


def fmt_date(e):
    y, m, d = map(int, e["date"].split("-"))
    return f"{MONTHS[m - 1][:3]} {d}"


def window_events(sky, start, end):
    """Every computed event dated start..end (inclusive), across month files."""
    out = []
    for d in sky.values():
        out += [e for e in d["events"] if start.isoformat() <= e["date"] <= end.isoformat()]
    return sorted(out, key=lambda e: e["jd"])


def window(p):
    """The dates a forecast covers: start/end in front matter, else its calendar month."""
    if p.get("start") and p.get("end"):
        s, e = p["start"], p["end"]
        s = dt.date.fromisoformat(s) if isinstance(s, str) else s
        e = dt.date.fromisoformat(e) if isinstance(e, str) else e
        return s, e
    y, m = map(int, p["month"].split("-"))
    return dt.date(y, m, 1), dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)


def window_label(s, e):
    if (s.year, s.month) == (e.year, e.month) and s.day == 1:
        return f"{MONTHS[s.month - 1]} {s.year}"
    left = f"{MONTHS[s.month - 1]} {s.day}" + (f", {s.year}" if s.year != e.year else "")
    return f"{left} to {MONTHS[e.month - 1]} {e.day}, {e.year}"


# "What it could mean for you" column: a plain-language reading of each key date, from the event and the
# house it falls in. Timing and themes only ("watch for", "a good day to"), never promised events.
LIFE = {1: ("your health, energy and how you look and feel", "the people you see every day"),
        2: ("money, savings and family", "family"),
        3: ("short trips, messages and siblings", "siblings, neighbours or coworkers"),
        4: ("family, home and your peace of mind", "family or the people you live with"),
        5: ("romance, dating, fun and children", "someone you're dating, a crush or your kids"),
        6: ("your health habits, daily routine and work", "coworkers or clients"),
        7: ("love, your relationship and partnerships", "a partner or someone you're close to"),
        8: ("shared money, debts and big life changes", "a partner or anyone you share money with"),
        9: ("travel, learning and luck", "a teacher, mentor or someone far away"),
        10: ("your career, reputation and work income", "a boss or someone with influence"),
        11: ("income, gains, friends and goals", "friends or a group you belong to"),
        12: ("rest, sleep, spending and travel abroad", "people far away, or just yourself")}
# The life area each house speaks to, shown first in both columns.
LABEL = {1: "Health", 2: "Money and family", 3: "Short trips", 4: "Family and home", 5: "Romance",
         6: "Health and work", 7: "Love and partnership", 8: "Shared money", 9: "Travel and luck",
         10: "Career", 11: "Money and friends", 12: "Rest and travel abroad"}
INGRESS = {
    "Sun": "For the next month the spotlight is on {a}. A good time to take the lead and be seen.",
    "Mercury": "Calls, messages and paperwork turn to {a}. A good few weeks to talk things through with {w}.",
    "Venus": "Things feel easier and sweeter around {a}. Watch for kind moments with {w}.",
    "Mars": "Energy rises around {a}. Great for getting things done; watch for short tempers with {w}.",
    "Jupiter": "A growth chapter opens for {a}. Help, good advice or an opening may come through {w}.",
    "Saturn": "A slow, serious chapter begins for {a}. Steady effort pays off more than shortcuts.",
    "Rahu": "A new hunger builds around {a}. Exciting, but check the facts before you leap.",
    "Ketu": "You may lose interest in old patterns around {a}. Let go of what no longer fits."}
RETRO = {
    "Mercury": "Expect mix-ups or delays around {a}. Double-check messages, plans and bookings.",
    "Venus": "Old feelings and old connections may resurface around {a}. Go slow on new commitments.",
    "Mars": "Energy dips around {a}. Finish what you started rather than starting fights or new projects.",
    "Jupiter": "Growth around {a} slows down. A good time to review and rethink rather than push.",
    "Saturn": "Old duties around {a} come back for review. Fix the foundations."}
DIRECT = {
    "Mercury": "Mix-ups around {a} start to clear. Plans you paused can move again.",
    "Venus": "Love and money matters around {a} start to feel clearer again.",
    "Mars": "Energy returns around {a}. Things that stalled can start moving.",
    "Jupiter": "Growth around {a} picks up again. Plans you've been reworking can move forward.",
    "Saturn": "Pressure around {a} eases a little, and slow work starts to show results."}
OUTER = "A slow background shift around {a}. You may not notice much day to day."
CONJ = [
    ("Rahu", "Exciting, mixed-up energy around {a}. Watch for offers that sound too good, and check the details."),
    ("Ketu", "A letting-go moment around {a}. Something may feel finished or less important."),
    ("Saturn", "A reality check around {a}. Watch for delays or extra responsibility; slow and steady works."),
    ("Jupiter", "A lucky, generous day for {a}. Good news, good advice or an opening may show up."),
    (("Venus", "Mars"), "Chemistry and passion around {a}. Good for romance and creative drive; go easy on jealousy."),
    (("Sun", "Mercury"), "Clear thinking about {a}. A good day to make a plan or have an important talk."),
    (("Mercury", "Venus"), "Sweet words around {a}. Good for a kind message, a creative idea or smoothing things over."),
    (("Mercury", "Mars"), "Sharp words around {a}. Good for quick decisions, but think before you hit send."),
    (("Sun", "Venus"), "Warmth and charm around {a}. A good day to be seen and appreciated."),
    (("Sun", "Mars"), "High energy around {a}. Good for bold moves; watch for clashes with {w}.")]


def area_label(e, sign):
    h = house_of(e["sign"], sign)
    if e["type"] == "opposition":
        return f"{LABEL[h]} vs {LABEL[(h + 5) % 12 + 1].lower()}"
    return LABEL[h]


def meaning(e, sign):
    h = house_of(e["sign"], sign)
    a, w = LIFE[h]
    t = e["type"]
    if t == "new_moon":
        txt = "A fresh start for {a}. A good day to set one intention and take a small first step."
    elif t == "full_moon":
        txt = "Feelings peak around {a}. Something you started may come to a head; good for finishing, not forcing."
    elif t in ("solar_eclipse", "lunar_eclipse"):
        txt = "A turning point around {a}. Plans may shift; stay flexible and don't force big decisions."
    elif t == "ingress":
        txt = INGRESS.get(e["body"], OUTER)
    elif t == "station":
        table = RETRO if e["direction"] == "retrograde" else DIRECT
        txt = table.get(e["body"], OUTER)
    elif t == "conjunction":
        b = set(e["bodies"])
        txt = next((x for k, x in CONJ if (k in b if isinstance(k, str) else set(k) <= b)),
                   "Two planets meet around {a}. A day to notice what's changing.")
    elif t == "opposition":
        h2 = (h + 5) % 12 + 1
        return (f"A tug-of-war, with {LABEL[h].lower()} on one side and {LABEL[h2].lower()} on the other. "
                "Watch for tension; try to balance both rather than pick a side.")
    else:
        txt = OUTER
    return txt.format(a=a, w=w)


def key_dates(events, sign, esc):
    rows = []
    for e in events:
        h = house_of(e["sign"], sign)
        where = f"{ordinal(h)} house: {HOUSE[h]}"
        if e["type"] == "opposition":
            h2 = (h + 5) % 12 + 1
            where = f"{ordinal(h)} and {ordinal(h2)} houses"
        rows.append(f"<tr><td>{fmt_date(e)}</td><td>{esc(describe(e))}</td><td>{esc(where)}</td>"
                    f"<td class=\"focus\"><strong>{esc(area_label(e, sign))}:</strong> {esc(meaning(e, sign))}</td></tr>")
    return ('<div class="table-wrap"><table class="sky"><thead><tr><th scope="col">Date (ET)</th>'
            f'<th scope="col">What happens</th><th scope="col">For a {esc(sign)} Moon</th>'
            '<th scope="col">What it could mean for you</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table></div>")


def all_dates(sky_m, esc):
    rows = "".join(f"<tr><td>{fmt_date(e)}</td><td>{e['time']}</td><td>{esc(describe(e))}</td></tr>" for e in sky_m["events"])
    return ('<div class="table-wrap"><table class="sky"><thead><tr><th scope="col">Date</th><th scope="col">Time (ET)</th>'
            '<th scope="col">What happens</th></tr></thead><tbody>' + rows + "</tbody></table></div>")


ORDER = ["Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Rahu", "Ketu", "Uranus", "Neptune", "Pluto"]


# "Focus on" column: what each planet asks of the life area (house) it sits in, counted from the sign.
FOCUS_AREA = {1: "your body, energy and self-image", 2: "money, savings and how you speak", 3: "effort, writing, siblings and courage",
              4: "home, family and inner peace", 5: "creativity, romance, children and study",
              6: "work routines, health habits and problem solving", 7: "partners, clients and close one-on-ones",
              8: "shared money, research and deep change", 9: "learning, teachers, travel and beliefs",
              10: "career and your public reputation", 11: "income, friends, networks and goals",
              12: "rest, sleep, spending and your inner life"}
FOCUS_VERB = {"Sun": "Show up and lead in", "Mercury": "Plan, write and talk about", "Venus": "Bring ease and enjoyment to",
              "Mars": "Put energy into", "Jupiter": "Grow and learn through", "Saturn": "Be patient and consistent with",
              "Rahu": "Try something new in", "Ketu": "Simplify and let go in", "Uranus": "Stay open to change in",
              "Neptune": "Trust your intuition about", "Pluto": "Clear out what you've outgrown in"}
FOCUS_VERB_R = {"Mercury": "Double-check plans around", "Venus": "Revisit what you value in", "Mars": "Finish old business in",
                "Jupiter": "Rethink and deepen", "Saturn": "Rebuild the foundations of"}


def focus(body, retrograde, house):
    verb = FOCUS_VERB_R.get(body) if retrograde else None
    return f"{verb or FOCUS_VERB[body]} {FOCUS_AREA[house]}"


def positions_table(positions, esc, rising=None, when="the start of the month"):
    head = '<th scope="col">Planet</th><th scope="col">Position</th><th scope="col">Nakshatra</th>'
    if rising:
        head += f'<th scope="col">House from {esc(rising)}</th><th scope="col">Focus on</th>'
    rows = []
    for b in ORDER:
        p = positions[b]
        r = " R" if p["retrograde"] else ""
        cells = f"<th scope=\"row\">{b}</th><td>{p['dms']} {p['sign']}{r}</td><td>{p['nakshatra']} {p['pada']}</td>"
        if rising:
            h = house_of(p['sign'], rising)
            cells += f"<td>{ordinal(h)}</td><td class=\"focus\">{esc(focus(b, p['retrograde'], h))}</td>"
        rows.append(f"<tr>{cells}</tr>")
    return ('<div class="table-wrap"><table class="sky"><thead><tr>' + head + "</tr></thead><tbody>"
            + "".join(rows) + "</tbody></table></div>"
            + f'<p class="table-note">Positions at {when}, sidereal (Lahiri). R means retrograde. Rahu and Ketu use the mean node.</p>')


def render_md(text):
    out = markdown.markdown(text, extensions=["extra", "sane_lists"])
    # Amazon links are affiliate links: mark them sponsored and open them in a new tab.
    out = re.sub(r'<a href="(https://(?:link\.amazon|www\.amazon\.com)[^"]*)"',
                 r'<a href="\1" rel="sponsored noopener" target="_blank"', out)
    return out.replace("<table>", '<div class="table-wrap"><table class="sky">').replace("</table>", "</table></div>")


def word_count(p):
    return len(re.findall(r"\b\w+\b", p["body"]))
