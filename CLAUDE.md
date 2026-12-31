# Natal Notes site — how to work in this repo

Static site for mynatalnotes.com, served by GitHub Pages from `docs/` on `main`.
`pip install pyyaml markdown pyswisseph`, then `python3 build.py` regenerates `docs/`. Never hand-edit `docs/`.

## Files
- `content/journals.yml` the 12 journals (Amazon links). `content/site.yml` settings.
- `content/posts/<publish-date>-<slug>.md` horoscopes, monthly overviews, guides (front matter in `posts.py`).
- `content/calendar.yml` the publishing queue. `content/keywords.md` what people search.
- `static/pins/` Pinterest pin graphics (copied to `docs/pins/` by the build, so they survive rebuilds). Never save pins straight into `docs/`.
- `sky.py` the ephemeris engine. `python3 sky.py 2027-01` writes `content/sky/2027-01.json`
  and prints every date, degree and nakshatra for the month. Sidereal, Lahiri ayanamsa, mean node, US Eastern time.

## Weekly Moon Wheel (/wheel/, alias /weekly/)
- `static/wheel.js`, `static/wheel.css`, `build_wheel()` in `build.py`. Links: `/wheel/?sign=virgo`, `/wheel/?film=1`.
- Nothing is updated by hand. The page shows the 7 days from today (US Eastern) by itself; `?start=2027-01-07` or the
  date box above the script shows any other 7 days, for filming ahead.
- Positions: `wheel_data.py` computes them from `sky.py` on every build into `docs/wheel/sky.js`, through the end of the year after next.
- Predictions in the script are written fresh for every Moon stop: `content/wheel/<date the Moon enters>.yml`, one line per
  Moon sign (all 12). To write more:
  1. `python3 wheel_data.py 2027-01-07 28` prints the facts for each stop of the next 28 days and marks the ones that need lines.
  2. Write only from those facts: which planets sit with the Moon, which aspect it, the sign's ruler, New or Full Moon, and the
     house for each sign. Planets only, never tarot. Never a planet, house or event the brief doesn't list.
  3. Follow Rogenie's own sample script (December 31, 2026). It replaced the joking version from earlier that day
     (greeting reworded from "Virgo Moon, Virgo rising" to "or" with her yes, so nobody thinks they need both):
     "Hey Virgo Moon or Virgo rising, here is your next 7 days reading, strictly based on your planetary positions. Today, December
     31st, your Moon is in Libra, your second house. This is your money. I am feeling like you've been wanting something for such
     a long time. Now would be a good time to buy it. It will bring good energy. On January 3rd, your Moon is in Scorpio, ruling
     your third house of effort and messages. Clear up those drafts if the message is meant to make peace with the other person.
     No reason to carry that energy around. On January 5th, your Moon moves to Sagittarius, your fourth house of home and family.
     Get the laundry done, organize your home, scrub that bathtub clean. This will dramatically make a difference in what seems to
     be chaotic universal energy at the start of 2027."
     `wheel.js` adds the hook, the greeting, the date + sign + house sentence, and her closing (with "Your <Sign> journal is on
     Amazon, link in bio. Love and peace."). You write only what comes after the house sentence: "I am feeling like..." and on.
     Shape of one reading, 20-50 words: how the viewer may feel or what is on their mind (first sentence up to 16 words); one or two
     simple, practical things to do in that house of life; why it helps, in a kind last line (up to 20 words). Calm, warm, plain
     words, spoken like a caring friend. "I am feeling like" opens some readings, not all. No jokes at the viewer's expense.
     The caption under the wheel shows the first and last sentence, so those two must make sense together.
     Every sentence must relate to the viewer; there is no time limit. Planet names are optional and must be in the brief.
     Viewers are in their 20s, 30s and 40s, any gender: mix dating, roommates and first jobs with kids, mortgages, aging parents,
     marriage and career changes. Give each sign a different everyday example that fits its house, vary how readings open, and
     don't reuse examples or last lines from earlier files. No doom, no promises that something will happen or someone will come
     back, never tarot, no dashes or quote marks. Don't repeat the date, sign or house number, and don't refer to a time inside
     the stop, because a week can begin partway through it.
  - Every video opens with a very strong hook, spoken first and shown on the wheel. Rogenie's own ("They say billionaires use
     planetary positions to get ahead. You can too.") opens every script that starts before January 7, 2027 (`HOOK_UNTIL` in
     `wheel.js`); after that `content/wheel/hooks.yml` rotates, 36 lines, so no two signs share one in a week. Claims about
     billionaires or the rich always start with "they say". Never quote or name a real person.
  4. Run the command again: every stop must say `written` with no WARNING, then `python3 build.py`.
  A missing or failing file never breaks the site: that stop falls back to the fixed house line in `wheel.js`.
- While `subscribe_action` in `site.yml` is blank, the wheel offers the free forecast where the subscribe line goes. It switches by itself.

## Brand
- Reader: women 22-40 who know their sun, moon and rising and want depth, not fluff.
- Copy method: Eugene Schwartz, adapted in `COPY-STYLE.md` (one desire, awareness level, a real computed mechanism,
  specifics instead of adjectives). Read it before writing; the accuracy rules below still win.
- Voice: a sharp, warm friend who knows the sky. Direct, specific, never vague, never doom.
- Sidereal (Vedic) only. Forecasts are written for the **Moon sign (rashi) first**, the way Vedic astrology reads
  transits (gochara is counted from the natal Moon; Sade Sati too), and for the rising sign second. Byline: the Natal Notes team.

## Accuracy (the build enforces this; do not work around it)
- Every date, degree, nakshatra, retrograde and house must come from `sky.py` output. Never from memory,
  never from another site. Run `python3 sky.py <month>` and read the summary before writing.
- `build.py` fails if a "Month D" date or "D°MM' Sign" degree in the text doesn't match an event or position
  that its sentence names. Fix the text, never the checker.
- Write dates as US Eastern dates, exactly as `sky.py` prints them.
- Nakshatra rulers (Vimshottari): Ketu, Venus, Sun, Moon, Mars, Rahu, Jupiter, Saturn, Mercury, repeating from Ashwini.
- Vedic aspects: every planet aspects the 7th sign from itself; Mars also 4th and 8th, Jupiter 5th and 9th,
  Saturn 3rd and 10th (`aspects_start` in the sky file). Houses are whole-sign (`houses_start`).
- Forecasts describe timing and themes ("a strong window for", "watch for", "favours"). Never promise events,
  never predict death, illness, pregnancy, accidents, or a specific person arriving. No medical, legal,
  financial or investment advice. Anything touching health, grief, anxiety or relationships in crisis
  gets a gentle line suggesting a doctor, counsellor or someone they trust.
- Joni Patry and other astrologers are a depth benchmark only. Never copy or paraphrase their text.

## Monthly forecast (kind: forecast) — the core product
Title: `<Sign> Moon Sign Horoscope <Month Year>: Sidereal Vedic Forecast`.
A forecast covers its calendar month by default. Only if Rogenie asks for a custom window, set `start:` and `end:`
in the front matter (the tables follow the window automatically) and put the dates in the title.
Description: 120-165 characters, the month's headline for that sign.
1,100-1,600 words (build allows 900-1,900). Structure:
1. Bold first paragraph, 40-60 words: the month's headline for this Moon sign, naming the 1-2 biggest transits and their houses.
   Then one line: the window dates, "counted from a <Sign> Moon", read again from your ascendant if you have <Sign> rising,
   and a link to /sidereal-sign/ to find your Moon sign.
2. `## What's the big picture for a <Sign> Moon right now?` Saturn, Jupiter, Rahu/Ketu: house from the Moon, nakshatra,
   retrograde, aspects, and whether Sade Sati applies (Saturn in the 12th, 1st or 2nd from the Moon). Classical gochara
   notes are welcome where they fit (e.g. the Sun in the 3rd, 6th, 10th or 11th from the Moon is favourable).
3. One H2 per major event of the month in date order (stations, ingresses of Sun/Mercury/Venus/Mars/Jupiter/Saturn, eclipses, New and Full Moon, tight conjunctions). Each gives date, degree, nakshatra, the house for this sign, and what it means in plain life terms: work, money, love, home, health habits. Phrase H2s as questions readers ask ("What does Mars retrograde in Leo mean for Scorpio?").
4. `## Love and relationships`, `## Career and money` short sections pulled from Venus, Mars, Jupiter, 5th/7th/10th/11th houses.
5. `## Best days and slow days` from the events.
6. A `<div class="practice" markdown="1">` with `### Write this month`: journal prompts for the window's New and Full Moon
   (people search "<sign> new moon / full moon journal prompts"), and the sign's affirmation from journals.yml, word for word.
7. Journal links: a link and a `{{buy}}` box right after the opening, a `{{buy}}` box mid-article, an inline link where
   journaling comes up naturally, and a closing "Write <Month> down" section with a link and `{{buy}}`.
8. `summary:` in the front matter: 4-5 one-line bullets shown at the top as "Your prediction in 30 seconds"
   (**The big theme:**, **Money:** or **Love:**, **Best days:**, **Go easy:**, and Sade Sati status). Same accuracy rules.
9. Put `{{subscribe}}` on its own line about halfway through (an email sign-up box; sign-ups also appear automatically
   at the top and end of every article).
The page adds the key-dates table, planet table, journal box, FAQ, and links automatically. 3-5 FAQ entries,
each a different follow-up ("Is January 2027 a good month for <Sign> to change jobs?").

## Monthly overview (kind: overview)
Title: `Vedic Astrology <Month Year>: Sidereal Transits, Dates and Eclipses`. Walk the month's events in date order
with what each means collectively. The full events and positions tables are added automatically.

## Guides (kind: guide)
Answer one searched question (see keywords.md). Bold direct answer first, H2s as follow-up questions,
a sign-by-sign section (by Moon sign, then rising) where it applies, one `practice` block, 3-5 FAQs,
a 3-5 bullet `summary:`, and `{{subscribe}}` halfway through.

## Publishing (scheduled task)
One post per run, at most one every ~2 days (40-hour guard). Take the first `planned` calendar entry whose `date`
is today or earlier. Never backfill missed days, never publish two. Set the post's `date:` to today.
Generate sky data, write, run `python3 build.py` until it passes, check the page exists in `docs/`,
mark the calendar entry `status: published`, commit `Publish: <title>`, push to main.
Keep the calendar at least 6 weeks ahead: add the next month's overview, 12 forecasts (rotate sign order
by one) and guides from keywords.md when it runs short.
