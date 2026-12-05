# Copy style: Eugene Schwartz, the Natal Notes way

Rogenie asked for articles written in the pattern of the greatest sales copywriter in history. We follow
**Eugene Schwartz** (*Breakthrough Advertising*, 1966), the same pattern as her sister site Satsplain.
This sits on top of the voice rules in CLAUDE.md. The accuracy rules in CLAUDE.md win every conflict.

Schwartz's core idea: copy cannot create a desire. It meets a desire the reader already has, at the level
of awareness she is at. A search query is exactly that: a desire she typed out. We take his method, not
the 1960s mail-order tone. No big promises, ever.

## The method in four steps

### 1. Name the one desire
Before drafting, write one sentence: **"The reader wants to ____ without ____."**
- "The reader wants to know what January 2027 holds for her Scorpio Moon without reading a vague Sun-sign column."
- "The reader wants to find her real sidereal sign without needing to learn a whole new system."
It goes in the commit message body. Every headline, the bold opening answer and the summary serve that one sentence.

### 2. Match the reader's awareness level
| Level | What she knows | Typical search | The headline and opening do this |
|---|---|---|---|
| Unaware | Nothing about sidereal yet | None (meets us on TikTok / Pinterest) | Name a moment she recognizes |
| Problem aware | "My horoscope never sounds like me" | "why doesn't my zodiac sign fit me" | Name the problem in her words |
| Solution aware | Sidereal / Vedic exists | "what is my sidereal sign", "how to read a vedic chart" | Promise the understanding, plainly |
| Product aware | Comparing systems or forecasts | "sidereal vs tropical which is more accurate", "scorpio moon sign horoscope january 2027" | Lay out the tradeoff or give the specific forecast |
| Most aware | Knows Natal Notes | "natal notes journal" | Journal pages only, never an article |
Astrology 101 guides are mostly problem or solution aware. Monthly forecasts and transit guides are product aware:
she already wants the forecast, so the headline gives it with the specifics.

### 3. Beat the other results with a mechanism
Astrology search results are very "sophisticated" in Schwartz's sense: hundreds of pages say "a month of growth
for Scorpio". So the title or the bold opening names a **mechanism**: the specific transit, house count or rule
that makes the answer true, straight from `sky.py`.
- Weak: "Scorpio January 2027: a month of change"
- Strong: "Scorpio Moon January 2027: Mars stations in your 10th, career heats up" (only if sky.py says so)
- Weak: "Sidereal vs tropical: which is right?"
- Strong: "Sidereal vs tropical: the 24-degree shift that changes your sign"
The mechanism must be real and computed. Never a secret, a trick or "what astrologers won't tell you".

### 4. Intensify with specifics, not adjectives
Replace every adjective that carries a claim with something she can check.
- Not "a powerful transit". Instead: the date, the degree, the nakshatra and the house from her Moon.
- Not "an intense month". Instead: which planet, which house, which dates.
- Not "easy to find". Instead: "you need your birth date, time and place; the finder takes a minute".

## How each part of a post uses it
1. **Title:** her words (the search phrase from keywords.md) + the mechanism. Keep the CLAUDE.md title formats.
2. **Description:** restates the desire and the mechanism within the CLAUDE.md length.
3. **Bold opening paragraph:** answers the title in one quotable sentence first, then the biggest specific.
4. **Summary bullets:** each one a specific (planet, house, date), never a mood word.
5. **H2s:** questions she actually searches, each answered in its first sentence.
6. **Journal links:** the journal is a tool for the desire, never a promise of an outcome
   ("write the Full Moon prompt down" not "this journal will change your month").
7. **Slippery slide (Sugarman):** each paragraph ends on a line that earns the next. Curiosity, never withholding the answer.

## Rules that outrank Schwartz
- Sidereal (Lahiri) only; every date, degree, nakshatra and house from `sky.py`.
- Astrology is never called scientific, proven or accurate. Forecasts describe themes and timing, never promised events.
- No health, money, legal or pregnancy predictions; no fear, doom or fake urgency.
- Never invent journal prices, reviews, features or testimonials. Buy links only from journals.yml, with the
  Amazon Associates disclosure.
- No invented people, stories or statistics.

## Checklist
- [ ] Desire sentence and awareness level written first (in the commit body).
- [ ] Title = search phrase + a real, computed mechanism.
- [ ] First sentence answers the title on its own.
- [ ] Every claim-carrying adjective swapped for a sky.py fact.
- [ ] Build passes.
