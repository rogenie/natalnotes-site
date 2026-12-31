/* Weekly Moon Wheel. Shows the 7 days from today (US Eastern), or from ?start=2027-01-07.
   Positions come from docs/wheel/sky.js, which build.py computes. Nothing here is edited weekly. */
(function () {
  "use strict";
  var T = "\uFE0E"; // text style, so iPad draws ♍ ♀ ♂ as plain symbols and not colored emoji
  var SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"];
  var GLYPH = ["♈", "♉", "♊", "♋", "♌", "♍", "♎", "♏", "♐", "♑", "♒", "♓"].map(function (g) { return g + T; });
  var HOUSE_MEANING = ["self + body", "money + voice", "effort + messages", "home + family", "creativity + romance",
    "work + health", "partners", "shared money + depth", "luck + learning", "career", "gains + friends", "rest + endings"];
  var ORD_WORD = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth"];
  var ORD = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th", "12th"];
  // Backup lines: used only for a stop that has no fresh predictions in content/wheel/ yet.
  var HOUSE_LINE = [
    "Focus on yourself first: body, energy, how you show up.",
    "Get clear on money in, money out, and what you say yes to.",
    "One brave message, one honest conversation. Effort pays here.",
    "Set one intention for where you live, small enough to finish.",
    "Make the thing. Post the work. Choose playful over perfect.",
    "Fix the routine before you push harder. Health is the lever.",
    "Partners and clients: honest pace, clear agreements.",
    "Shared money and deep feelings: react slow, choose depth.",
    "Luck grows through learning, mentors, and saying yes to travel.",
    "Career move: be seen for the work, not just the effort.",
    "Your circle is the opportunity. Ask, connect, collect.",
    "Rest more, spend less, don't force an answer."];
  // Year of the Yin Fire Goat: "before" until Feb 5, 2027, "live" from Feb 6, and no line once the next lunar year starts.
  var GOAT_START = "2027-02-06", GOAT_END = "2028-01-26";
  function goatState() { return start < GOAT_START ? "before" : start < GOAT_END ? "live" : ""; }
  var WORDS_A_SECOND = 2.5; // a normal talking pace, for the reading time above the script
  // How a house is said out loud: "your third house of effort and messages", or at the first stop "This is your money."
  var HOUSE_OF = ["your body and your mood", "money", "effort and messages", "home and family", "love, fun and creativity", "work and daily routine",
    "relationships", "trust and shared money", "learning and travel", "career", "friends and big wishes", "rest and letting go"];
  var HOUSE_THIS = ["This is you, your body and your mood.", "This is your money.", "This is your effort and your messages.", "This is your home and your family.",
    "This is your love life, your fun and your creativity.", "This is your work and your daily routine.", "This is your relationships.", "This is trust and shared money.",
    "This is learning and travel.", "This is your career.", "This is your friends and your big wishes.", "This is your rest, and what you are ready to let go of."];
  // Rogenie's own hook and closing (December 31, 2026). Her hook opens every script that starts before HOOK_UNTIL; after that hooks.yml rotates.
  var HER_HOOK = "They say billionaires use planetary positions to get ahead. You can too.", HOOK_UNTIL = "2027-01-07";
  function closing(name) {
    return "I created this website for you, so you can come here anytime to generate your own predictions. " +
      "Everyone has intuition, and you know yourself better than anyone else on this planet. Your success depends primarily on how you feel, your Moon, your ascendant. " +
      "Writing it down calms your nervous system, and you can do greater things. Your " + name + " journal is on Amazon, link in bio. Love and peace.";
  }

  function $(id) { return document.getElementById(id); }
  var root = document.documentElement;
  var CFG = JSON.parse($("wheel-config").textContent); // written by build.py: journal and forecast links, subscribe on/off
  var SKY = window.MOON_SKY;

  function signIndex(s) { return SIGNS.findIndex(function (n) { return n.toLowerCase() === String(s).trim().toLowerCase(); }); }

  /* ---------- the 7 days, cut from the computed sky (dates are YYYY-MM-DD text, so they compare in order) ---------- */
  var MON = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"];
  function plus(day, n) { var d = new Date(day + "T12:00:00Z"); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); }
  function dayLabel(day) { return MON[+day.slice(5, 7) - 1] + " " + +day.slice(8); }
  function spoken(day) { return new Date(day + "T12:00:00Z").toLocaleDateString("en-US", { month: "long", day: "numeric", timeZone: "UTC" }); }
  function today() {
    var p = {};
    new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit" })
      .formatToParts(new Date()).forEach(function (x) { p[x.type] = x.value; });
    return p.year + "-" + p.month + "-" + p.day;
  }
  function usable(day) { return !!SKY && /^\d{4}-\d\d-\d\d$/.test(day || "") && day >= SKY.from && plus(day, 6) <= SKY.to; }
  var start = "", dates = "", journey = [], planets = [];
  function loadWeek(day) {
    var end = plus(day, 6), mid = plus(day, 3), stops = [], before = null;
    SKY.moon.forEach(function (m) { if (m[0] < day) before = m; else if (m[0] <= end) stops.push(m); });
    if (before && !(stops[0] && stops[0][0] === day)) stops.unshift(before); // the sign the Moon is already in
    start = day;
    dates = dayLabel(day) + " – " + dayLabel(end) + " · SIDEREAL";
    journey = stops.map(function (m) {
      var here = m[0] < day, notes = m[2].filter(function (n) { return n[0] >= day; }).map(function (n) { return n[1]; });
      return { sign: m[1], fresh: (SKY.lines || {})[m[0]], date: dayLabel(here ? day : m[0]), spoken: spoken(here ? day : m[0]), here: here,
        note: notes.join(" · ") || (here ? "Moon starts the week here" : "Moon enters " + SIGNS[m[1]]) };
    });
    planets = SKY.planets.map(function (p) {
      var s = p.at[0][1];
      p.at.forEach(function (a) { if (a[0] <= mid) s = a[1]; });
      return { sign: s, name: p.label, text: p.glyph + T + " " + p.label.toUpperCase() };
    });
  }

  var q = new URLSearchParams(location.search);
  var first = usable(q.get("start")) ? q.get("start") : today();
  if (!usable(first)) {
    $("title").textContent = "Moon Wheel";
    $("capBig").textContent = "This week's positions are being updated";
    $("capSmall").textContent = "Please check back soon.";
    return;
  }
  loadWeek(first);
  var wanted = signIndex(q.get("sign") || "");
  var film = root.classList.contains("film"); // set in <head> from ?film=1 so nothing flashes
  // ?film=1 with no sign: the wheel waits, and the first sign tapped on it turns to the top.
  var choosing = film && wanted < 0;
  var moon = wanted >= 0 ? wanted : choosing ? 0 : 5;
  var step = -1; // -1 = Moon sign, 0..n-1 = the journey, n = journal

  /* ---------- wheel: drawn once, then only rotated ---------- */
  var NS = "http://www.w3.org/2000/svg", R = 300, RIN = 98;
  function el(tag, attrs, parent, text) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function polar(r, deg) { var a = (deg - 90) * Math.PI / 180; return [r * Math.cos(a), r * Math.sin(a)]; }
  function sector(a0, a1) {
    var p = [polar(R, a0), polar(R, a1), polar(RIN, a1), polar(RIN, a0)];
    return "M" + p[0] + "A" + R + "," + R + " 0 0 1 " + p[1] + "L" + p[2] + "A" + RIN + "," + RIN + " 0 0 0 " + p[3] + "Z";
  }
  var svg = $("wheel"), spin = el("g", {}, svg), sectors = [], houses = [], marks = [], upright = [];
  function label(r, i) { // a group that stays level while the wheel turns
    var p = polar(r, i * 30), g = el("g", {}, spin);
    upright.push({ g: g, x: p[0].toFixed(2), y: p[1].toFixed(2) });
    return g;
  }
  SIGNS.forEach(function (name, i) { sectors.push(el("path", { d: sector(i * 30 - 15, i * 30 + 15), "class": "sector", "data-i": i }, spin)); });
  SIGNS.forEach(function (name, i) {
    var g = label(259, i);
    el("text", { "class": "glyph", y: 6, "data-i": i }, g, GLYPH[i]);
    el("text", { "class": "sname", y: 27, "data-i": i }, g, name.slice(0, 4).toUpperCase());
    houses.push(el("text", { "class": "house", y: 9, "data-i": i }, label(208, i)));
    marks.push(label(150, i));
  });
  el("circle", { "class": "ring", r: R }, spin);
  el("circle", { "class": "ring", r: RIN }, spin);
  el("circle", { "class": "hub", r: 88 }, svg);
  var hubGlyph = el("text", { "class": "hub-glyph", y: 6 }, svg);
  var hubName = el("text", { "class": "hub-name", y: 35 }, svg);
  var hubMoon = el("text", { "class": "hub-name", y: 57 }, svg);

  var angle = 0, raf = 0;
  function place(a) {
    angle = a;
    spin.setAttribute("transform", "rotate(" + a.toFixed(3) + ")");
    upright.forEach(function (u) { u.g.setAttribute("transform", "translate(" + u.x + " " + u.y + ") rotate(" + (-a).toFixed(3) + ")"); });
  }
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)");
  function turnTo(target) {
    cancelAnimationFrame(raf);
    var from = angle, d = ((target - from) % 360 + 540) % 360 - 180, t0 = null; // shortest way round
    if (calm.matches || Math.abs(d) < 0.01) { place(((from + d) % 360 + 360) % 360); return; }
    raf = requestAnimationFrame(function tick(t) {
      if (t0 === null) t0 = t;
      var k = Math.min(1, (t - t0) / 1100);
      place(from + d * (1 - Math.pow(1 - k, 4)));
      if (k < 1) raf = requestAnimationFrame(tick);
    });
  }

  // Each fresh line is: how it may feel. A real-life moment and advice. The planets. A short kind ending.
  function sentences(j) { return j.fresh[moon].match(/.+?[.!?](?= |$)/g).map(function (x) { return x.trim(); }); }
  function lineFor(j) { // the caption: the first and last sentence
    if (!j.fresh) return HOUSE_LINE[houseOf(j.sign)];
    var p = sentences(j);
    return p[0][0].toUpperCase() + p[0].slice(1) + " " + p[p.length - 1];
  }
  function houseOf(sign) { return (sign - moon + 12) % 12; }

  function render() {
    var n = journey.length, j = step >= 0 && step < n ? journey[step] : null, last = step >= n, name = SIGNS[moon];
    Array.prototype.forEach.call($("picker").children, function (b, i) { b.setAttribute("aria-pressed", String(!choosing && i === moon)); });
    $("title").textContent = choosing ? "Weekly Moon Wheel" : name + " Moon";
    $("dates").textContent = dates;
    sectors.forEach(function (s, i) {
      s.setAttribute("class", "sector" + (!choosing && i === moon ? " moon" : "") + (j && j.sign === i ? " step" : ""));
      houses[i].textContent = choosing ? "" : houseOf(i) + 1;
      var lines = planets.filter(function (p) {
        // when the Moon meets a planet, show them together even if that planet changes sign mid-week
        return (j && j.note.indexOf("meets " + p.name) >= 0 ? j.sign : p.sign) === i;
      }).map(function (p) { return [p.text, "planet"]; });
      if (j && j.sign === i) lines.unshift(["☽" + T + " MOON", "planet moonmark"], [j.date, "planet moonmark"]);
      var g = marks[i], gap = Math.min(20, 76 / Math.max(1, lines.length));
      while (g.firstChild) g.removeChild(g.firstChild);
      lines.forEach(function (l, k) {
        var t = el("text", { "class": l[1], y: ((k - (lines.length - 1) / 2) * gap + 6).toFixed(1), "data-i": i }, g, l[0]);
        if (gap < 17) t.style.fontSize = (gap * .9).toFixed(1) + "px";
      });
    });
    hubGlyph.textContent = choosing ? "☽" + T : GLYPH[moon];
    hubName.textContent = choosing ? "TAP YOUR" : name.toUpperCase();
    hubMoon.textContent = choosing ? "MOON SIGN" : "MOON";

    var big, small, area = "";
    if (choosing) {
      big = "Tap your Moon sign"; small = "Watch where the Moon travels in your chart this week";
    } else if (step < 0) {
      big = hook(); small = "";
    } else if (j) {
      var h = houseOf(j.sign);
      big = j.date + " · Moon in " + SIGNS[j.sign] + ", your " + ORD[h] + " house";
      area = HOUSE_MEANING[h];
      small = lineFor(j); // what it means in real life, in the script's own words
    } else {
      big = "Write it in your " + name + " journal";
      small = film ? "On Amazon, link in bio · or " + (CFG.subscribe ? "subscribe free" : "read your free forecast") + " at mynatalnotes.com"
        : "185 lined pages, an affirmation on every one. Sold on Amazon.";
    }
    $("capBig").textContent = big;
    $("capBig").classList.toggle("hook", step < 0 && !choosing);
    $("capArea").textContent = area;
    $("capSmall").textContent = small;
    $("capSmall").classList.toggle("long", small.length > 130);
    var slug = name.toLowerCase();
    $("cta").hidden = !last;
    $("journalLink").href = "/journals/" + slug + "/";
    $("journalLink").textContent = "See the " + name + " journal";
    $("secondLink").href = CFG.subscribe ? "#subscribe" : CFG.forecast[slug] || "/sidereal-horoscope/";
    $("secondLink").textContent = CFG.subscribe ? "Get the free weekly prediction" : "Read your free " + name + " forecast";
    $("nextBtn").textContent = last ? "↺ Start over" : "Next →";
    $("backBtn").disabled = step < 0;
    svg.setAttribute("aria-label", choosing ? "Zodiac wheel. Choose a Moon sign." : "Zodiac wheel with " + name + " at the top as the 1st house. " + big);
  }

  /* ---------- narration script ---------- */
  function count(t) { return t.split(/\s+/).length; }
  // The opening line, shown big on the wheel. Twelve signs get twelve different hooks in any week, and a sign waits 36 weeks to hear one again.
  function hook() {
    if (start < HOOK_UNTIL) return HER_HOOK;
    var list = SKY.hooks || [], weekNo = Math.floor(Date.parse(start + "T12:00:00Z") / 6048e5);
    return list.length ? list[(weekNo * 13 + moon) % list.length].replace(/\{sign\}/g, SIGNS[moon]) : "Hey Moon sign " + SIGNS[moon] + ".";
  }
  function nth(text) { // "January 3" is read as "January 3rd"
    return text.replace(/\d+$/, function (n) { return n + (n > 10 && n < 14 ? "th" : ["th", "st", "nd", "rd"][n % 10] || "th"); });
  }
  function buildScript() { // the shape of Rogenie's sample: hook, greeting, one part per Moon stop, closing.
    var name = SIGNS[moon];
    var out = [["Hook, tap " + name.toUpperCase(), hook()], ["Hold on " + name.toUpperCase() + " 1ST",
      "Hey " + name + " Moon or " + name + " rising, here is your next 7 days reading, strictly based on your planetary positions."]];
    journey.forEach(function (j, n) {
      var h = houseOf(j.sign), said = j.fresh ? j.fresh[moon] : HOUSE_LINE[h], sign = SIGNS[j.sign], house = "your " + ORD_WORD[h] + " house";
      var where = n ? "On " + nth(j.spoken) + (n === 1 ? ", your Moon is in " + sign + ", ruling " : ", your Moon moves to ") + (n === 1 ? "" : sign + ", ") + house + " of " + HOUSE_OF[h] + "."
        : (start === today() ? "Today, " : "On ") + nth(j.spoken) + ", your Moon is in " + sign + ", " + house + ". " + HOUSE_THIS[h];
      out.push(["Slide to " + sign.toUpperCase() + " " + ORD[h].toUpperCase(), where + " " + said[0].toUpperCase() + said.slice(1)]);
    });
    out.push(["Tap Next, journal on screen", closing(name)]);
    out.seconds = Math.round(out.reduce(function (t, l) { return t + count(l[1]); }, 0) / WORDS_A_SECOND);
    return out;
  }
  function renderScript() {
    var box = $("scriptText");
    box.textContent = "";
    var script = buildScript();
    $("readTime").textContent = "About " + script.seconds + " seconds to read";
    script.forEach(function (l) {
      var p = document.createElement("p"), c = document.createElement("span");
      c.className = "cue"; c.textContent = "[" + l[0] + "]";
      p.appendChild(c); p.appendChild(document.createTextNode(' "' + l[1] + '"'));
      box.appendChild(p);
    });
  }
  function copied(good) {
    $("copyBtn").textContent = good ? "Copied ✓" : "Select + copy";
    setTimeout(function () { $("copyBtn").textContent = "Copy"; }, 1600);
  }
  $("copyBtn").onclick = function () {
    var text = buildScript().map(function (l) { return "[" + l[0] + '] "' + l[1] + '"'; }).join("\n\n");
    if (!navigator.clipboard) return copied(false);
    navigator.clipboard.writeText(text).then(function () { copied(true); }, function () { copied(false); });
  };

  /* ---------- controls ---------- */
  function choose(i) {
    choosing = false; moon = i; step = -1;
    turnTo(-30 * i); render(); renderScript();
    q.set("sign", SIGNS[i].toLowerCase());
    try { history.replaceState(null, "", "?" + q + location.hash); } catch (e) { /* bookmark link only */ }
  }
  function next() {
    if (choosing) return choose(5);
    step = step >= journey.length ? -1 : step + 1; render();
  }
  function back() { if (step >= 0) { step--; render(); } }
  function setFilm(on) {
    film = on;
    root.classList.toggle("film", on);
    if (!on) choosing = false;
    if (on) q.set("film", "1"); else q.delete("film");
    try { history.replaceState(null, "", location.pathname + (q.toString() ? "?" + q : "")); } catch (e) { /* bookmark link only */ }
    window.scrollTo(0, 0);
    render();
    (on ? $("nextBtn") : $("filmBtn")).focus({ preventScroll: true });
  }

  SIGNS.forEach(function (name, i) {
    var b = document.createElement("button");
    b.type = "button"; b.textContent = GLYPH[i] + " " + name;
    b.onclick = function () { choose(i); };
    $("picker").appendChild(b);
  });
  $("nextBtn").onclick = next;
  $("backBtn").onclick = back;
  $("filmBtn").onclick = function () { setFilm(true); };
  $("exitFilm").onclick = function () { setFilm(false); };
  $("title").onclick = function () { if (film) setFilm(false); };
  svg.addEventListener("click", function (e) {
    var i = e.target.getAttribute("data-i");
    if (!choosing) next(); else if (i !== null) choose(+i);
  });
  document.addEventListener("keydown", function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return;
    if (e.key === "ArrowRight") { e.preventDefault(); next(); }
    else if (e.key === "ArrowLeft") { e.preventDefault(); back(); }
    else if (e.key === "Escape" && film) setFilm(false);
  });

  /* ---------- starfield: painted once per screen size, never animated ---------- */
  var sky = $("stars"), wide = 0, tall = 0;
  function stars() {
    if (innerWidth === wide && innerHeight <= tall) return; // Safari's address bar sliding away is not a resize
    wide = innerWidth; tall = innerHeight;
    var d = Math.min(2, window.devicePixelRatio || 1), c = sky.getContext("2d");
    sky.width = wide * d; sky.height = tall * d; c.scale(d, d); c.fillStyle = "#fff8e6";
    for (var i = 0; i < 220; i++) {
      c.globalAlpha = Math.random() * .8 + .15;
      c.beginPath(); c.arc(Math.random() * wide, Math.random() * tall, Math.random() * 1.3 + .3, 0, 7); c.fill();
    }
  }
  addEventListener("resize", stars);

  /* ---------- which 7 days ---------- */
  function setStart(day) {
    if (!usable(day)) return;
    loadWeek(day); step = -1;
    if (day === today()) q.delete("start"); else q.set("start", day);
    try { history.replaceState(null, "", location.pathname + (q.toString() ? "?" + q : "")); } catch (e) { /* bookmark link only */ }
    refresh();
  }
  function refresh() {
    $("startDay").value = start;
    $("todayBtn").hidden = !q.has("start");
    $("goatLine").textContent = { before: "2027 Yin Fire Goat year · starts February 6", live: "Year of the Yin Fire Goat" }[goatState()] || "";
    render(); renderScript();
  }
  $("startDay").min = SKY.from; $("startDay").max = plus(SKY.to, -6);
  $("startDay").onchange = function () { setStart(this.value); };
  $("todayBtn").onclick = function () { setStart(today()); };
  if (first !== q.get("start")) q.delete("start");
  // A page left open overnight moves on to the new day by itself.
  document.addEventListener("visibilitychange", function () {
    if (!document.hidden && !q.has("start") && start !== today()) setStart(today());
  });

  place(-30 * moon); refresh(); stars();
})();
