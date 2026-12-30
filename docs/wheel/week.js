/* ===== WEEKLY DATA FOR THE MOON WHEEL: the only thing to edit each week =====
   This is the one file in docs/ that is edited by hand. build.py keeps it as it is.

   dates        the 7-day window shown under the title
   moonJourney  one line per sign the Moon enters: sign, date, short note
   planets      where each planet sits: change "sign" when a planet moves

   Signs: Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces
   Keep every quote and comma. Houses, captions, script and links all update by themselves.
   To get the exact block for any week from the ephemeris: python3 wheel_week.py 2027-01-07 */
window.WEEK = {
  dates: "DEC 31 – JAN 6 · SIDEREAL",
  moonJourney: [
    { sign: "Libra", date: "DEC 31", note: "Moon enters Libra" },
    { sign: "Scorpio", date: "JAN 3", note: "Moon meets Venus in Scorpio" },
    { sign: "Sagittarius", date: "JAN 5", note: "Moon heads to the Jan 7 New Moon" }
  ],
  planets: [
    { glyph: "♀", sign: "Scorpio", label: "VENUS" },
    { glyph: "♂", sign: "Leo", label: "MARS" },
    { glyph: "♄", sign: "Pisces", label: "SATURN" }
  ]
};
