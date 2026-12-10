"""
The generic course planner: one page for any UNSW Canberra course.

    python main.py --app      # write course_planner.html (calendar built in)
    python main.py --serve    # write it, serve it on http://127.0.0.1:8765
                              # and fetch timetables for it

The page (app_template.html) asks for a course code, semester and year,
reads that course's page from timetable.unsw.edu.au, applies the academic
calendar that is built into it, and lets you plan the semester.

Why a helper: the timetable site does not allow other web pages to read it
(no CORS header; checked on 2026-12-09 from the owner's machine), so a page
opened from disk cannot fetch it. `--serve` runs a small local server that
serves the page and fetches timetables for it through page_cache (so pages
land in cache/ like the command line's). Without the helper the page still
works: save the timetable page from the browser and drop the file on it.

The built-in calendar is every year and semester the cached academic
calendar page holds (cache/academic_calendar.html). Refresh that page with
`python main.py --force calendar`, then build again.
"""

import datetime as dt
import json
import re
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import courses
import page_cache
import unsw_calendar
import unsw_timetable as tt

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "app_template.html"
OUTPUT = HERE / "course_planner.html"
PORT = 8765
COURSE_RE = tt.CANBERRA_CODE_RE      # ZBUS / ZEIT / ZGEN / ZHSS / ZINT / ZPEM + 4 digits


# ---- the built-in calendar ----------------------------------------------------

def calendar_years(html):
    """Years that have a panel on the academic calendar page."""
    return sorted({int(y) for y in re.findall(r'class="[^"]*\b(\d{4})Tab\b', html)})


def built_in_calendars(force=False, offline=False):
    """{"2027-1": calendar, ...} for every year / semester on the cached page,
    and the cache info of that page."""
    def parse(html):
        if not calendar_years(html):
            raise ValueError("no year panels on the page")
        return html

    def download(url):
        return unsw_calendar.download_page(url)

    html, info = page_cache.get("academic_calendar.html", unsw_calendar.CAL_URL,
                                download, parse, force=force, offline=offline)
    out = {}
    for year in calendar_years(html):
        for sem in (1, 2):
            try:
                cal = unsw_calendar.parse_calendar(html, year, sem)
            except unsw_calendar.CalendarError:
                continue
            out[f"{year}-{sem}"] = cal
    return out, info


def presets():
    """Starting designs for the courses that have a profile in courses.py.

    The profile's rules become the page's general tools:
      g_mode "day_start"   Gs open a session and are spread over the sessions;
                           the last g_last_day of them form a group with CLOSE
                           on the last session, the last G taking the rest
      g_mode "after_review"  each of the first g_count reviews is grouped with
                           its G, in the same session
      same_day             a group with those lengths
      squeeze_from         (optional review off) three lectures in one session:
                           a group
      intro / close        items that open / close a session; INTRO goes to the
                           first session, extra_items after the lectures
    """
    out = {}
    cols = courses.UNIT_COLOURS
    for key in courses.COURSES:
        p = courses.profile(key)
        units, ids = [], {}
        for i, c in enumerate(p["lectures_per_unit"]):
            n = i + 1
            review = (n in p["review_units"]
                      or (n == p["optional_review_unit"] and p["optional_review_default"]))
            units.append({"n": n, "title": "", "colour": cols[i % len(cols)],
                          "count": c, "titles": [], "review": review})
            for k in range(1, c + 1):
                ids[f"U{n}L{k}"] = f"U{n}L{k}"
            if review:
                ids[p["review_label"].format(n=n)] = f"R{n}"
        custom = []

        def item(label, minutes, pos="any", auto="none"):
            cid = f"X{len(custom) + 1}"
            custom.append({"id": cid, "label": label, "min": minutes,
                           "colour": "#6B6B6B", "pos": pos, "auto": auto})
            ids[label] = cid
            return cid

        if p["intro"]:
            item(p["intro"][0], p["intro"][1], pos="start", auto="first")
        if p["close"]:
            item(p["close"][0], p["close"][1], pos="end")
        for label, _slots in p["extra_items"]:
            item(label, None, auto="after")
        groups = []

        def group(members, auto="none"):
            groups.append({"id": f"GR{len(groups) + 1}", "auto": auto,
                           "members": members})

        n_g, day_start = p["g_count"], p["g_mode"] == "day_start"
        for grp in p["same_day"]:
            group([{"id": ids[label], "min": minutes, "rest": False}
                   for label, minutes in grp.items() if label in ids])
        sq, ou = p["squeeze_from"], p["optional_review_unit"]
        if sq and ou and not p["optional_review_default"]:
            group([{"id": f"U{ou}L{k}", "min": None, "rest": False}
                   for k in range(sq, sq + 3)])
        if day_start and p["g_last_day"] and n_g >= p["g_last_day"]:
            last = [{"id": f"G{k}", "min": None, "rest": k == n_g}
                    for k in range(n_g - p["g_last_day"] + 1, n_g + 1)]
            if p["close"]:
                last.append({"id": ids[p["close"][0]], "min": None, "rest": False})
            group(last, auto="last")
        if p["g_mode"] == "after_review":
            reviewed = [u["n"] for u in units if u["review"]][:n_g]
            for k, n in enumerate(reviewed, start=1):
                group([{"id": f"R{n}", "min": None, "rest": False},
                       {"id": f"G{k}", "min": None, "rest": False}])
        out[p["course"]] = {
            "useUnits": True, "unitCount": len(units), "units": units,
            "flat": {"count": 12, "colour": cols[0], "titles": []},
            "perSession": p["per_session"], "reviewLabel": p["review_label"],
            "kinds": {"ct": {"count": 0, "min": 50, "colour": "#C0392B"},
                      "tht": {"count": 0, "colour": "#E69F00"},
                      "g": {"count": n_g, "min": p["g_minutes"],
                            "colour": "#708090",
                            "pos": "start" if day_start else "any",
                            "spread": day_start},
                      "q": {"count": 0, "min": 10, "colour": "#00A5A5",
                            "pos": "any", "spread": False}},
            "labs": list(p["labs"]), "labColour": "#8C564B",
            "studyWeekLabs": p["study_week_labs"], "labsInStep": True,
            "custom": custom, "groups": groups,
            "contentTypes": list(p["content_sessions"]),
        }
    return out


def build_app(out=OUTPUT, force=False, offline=False, quiet=False,
              initial=None, plan=None):
    """Write the planner page with the calendar built in. Returns its path.

    initial  a course to open with: {course, year, sem, html (the timetable
             page), url, fetched, source}. The page reads the timetable
             itself, as it reads a pasted one.
    plan     a plan exported from the page, to start from."""
    cals, info = built_in_calendars(force, offline)
    data = {
        "calendars": cals,
        "calendarFetched": info["fetched"],
        "calendarUrl": unsw_calendar.CAL_URL,
        "built": dt.datetime.now().isoformat(timespec="seconds"),
        "helperPort": PORT,
        "presets": presets(),
        "initial": initial,
        "plan": plan,
        "timetableUrl": tt.URL_TEMPLATE,
    }
    html = TEMPLATE.read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = html.replace("__APP_DATA__", payload)
    Path(out).write_text(html, encoding="utf-8")
    if not quiet:
        when = info["fetched"].replace("T", " ")[:16]
        print(f"Calendar: cache/academic_calendar.html, downloaded {when}; "
              f"built in: {', '.join(k.replace('-', ' S') for k in cals)}")
        print(f"Saved {out}")
    return Path(out)


# ---- the local helper -----------------------------------------------------------

def fetch_timetable(course, year, force=False):
    """The course's timetable page through the cache: (html, info)."""
    def parse(html):
        meetings, _ = tt.parse_meetings(html, course)
        if not meetings:
            raise ValueError(f"no class meetings for {course} on the page")
        return html

    return page_cache.get(f"{course}_{year}_timetable.html",
                          tt.URL_TEMPLATE.format(year=year, course=course),
                          tt.fetch_page, parse, force=force)


class Handler(BaseHTTPRequestHandler):
    app_path = OUTPUT

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):  # noqa: N802 (http.server naming)
        url = urlparse(self.path)
        if url.path in ("/", "/index.html", "/" + OUTPUT.name):
            out = Path(self.app_path)
            if TEMPLATE.stat().st_mtime > out.stat().st_mtime:
                try:  # the template was edited: rebuild so the change shows
                    build_app(out, offline=True, quiet=True)
                except Exception as exc:  # noqa: BLE001
                    print(f"  could not rebuild the page: {exc}")
            self._send(200, Path(self.app_path).read_bytes(),
                       "text/html; charset=utf-8")
        elif url.path == "/ping":
            self._send(200, json.dumps({"ok": True, "helper": "course_app"}))
        elif url.path == "/timetable":
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            course = (q.get("course") or "").strip().upper()
            year = q.get("year", "")
            if not COURSE_RE.match(course) or not year.isdigit():
                self._send(400, json.dumps({"ok": False, "error":
                                            "a UNSW Canberra course (like ZEIT3220 or ZPEM1301) and a year"}))
                return
            force = q.get("force") in ("1", "true")
            try:
                html, info = fetch_timetable(course, int(year), force)
            except page_cache.CacheError as exc:
                print(f"  {course} {year}: {exc}")
                # 200 with ok: false -- the page shows the reason; a 5xx would
                # only add a red line to the browser console
                self._send(200, json.dumps({"ok": False, "error": str(exc)}))
                return
            print(f"  {course} {year}: {info['source']} "
                  f"({info['fetched'].replace('T', ' ')[:16]})")
            self._send(200, json.dumps({
                "ok": True, "html": html, "url": info["url"],
                "fetched": info["fetched"], "source": info["source"],
                "error": info.get("error")}))
        else:
            self._send(404, json.dumps({"ok": False, "error": "not found"}))

    def log_message(self, fmt, *args):   # keep the console quiet
        pass


def serve(port=PORT, open_browser=True, offline=False):
    path = build_app(offline=offline)
    Handler.app_path = path
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError as exc:
        sys.exit(f"Cannot listen on 127.0.0.1:{port} ({exc}). Is the helper "
                 f"already running? Open http://127.0.0.1:{port}/")
    url = f"http://127.0.0.1:{port}/"
    print(f"\nCourse planner at {url}  (Ctrl+C to stop)")
    if open_browser:
        threading.Timer(0.5, webbrowser.open, (url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
