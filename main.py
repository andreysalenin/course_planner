#!/usr/bin/env python3
"""
Course schedule planner generator.

Collects

  * the class times for one course from the UNSW public timetable
    (unsw_timetable.py - requests + BeautifulSoup), and
  * the UNSW Canberra semester dates, compensated days and non-compensated days
    from the academic calendar page (unsw_calendar.py - Playwright to download,
    BeautifulSoup to read),

works out which sessions actually run (holidays, Military Training Days,
compensation days, mid-semester break), and writes ONE self-contained
interactive HTML planner next to this script.

    python main.py                  # the planner, no course in it yet
                                    #   (course_planner.html): pick one in the page
    python main.py --zeit 3220      # the planner with ZEIT3220 loaded: its
                                    #   timetable, and its design from courses.py
    python main.py --zeit 2208      # the same for ZEIT2208
    python main.py --zeit 1234      # any other ZEIT course: the timetable is
                                    #   fetched (an error if there is none),
                                    #   the design starts empty
    python main.py --zpem 1301      # any UNSW Canberra course, by school:
                                    #   --zbus --zeit --zgen --zhss --zint --zpem
    python main.py --course ZPEM1301   # the same, with the whole code
    python main.py --zeit 3220 --sem 2 --year 2028   # another semester / year
    python main.py --zeit 3220 --plan plan.json      # start from an exported plan
    python main.py --serve          # the planner on http://127.0.0.1:8765, with a
                                    #   helper that fetches timetables for it
    python main.py --zeit 3220 --ics                 # a calendar (.ics) of the classes
    python main.py --zeit 3220 --classic             # the classic per-course planner

How each course is taught (units, reviews, Gs, labs ...) is described in
courses.py - that is the file to edit.

Downloaded pages are saved in the cache/ folder the first time and read from
there on every later run (see page_cache.py). Nothing is downloaded again
until you ask for it:

    python main.py --force              # refresh both pages
    python main.py --force timetable    # refresh only the timetable page
    python main.py --force calendar     # refresh only the calendar page
    python main.py --offline            # never download; fail if not cached

First-time setup:

    pip install -r requirements.txt
    playwright install chromium
"""

# ---- output -----------------------------------------------------------------
OUTPUT_HTML = "{course}_{year}_{term}_planner.html"       # the planner, a course loaded
OUTPUT_CLASSIC = "{course}_{year}_{term}_classic.html"    # --classic
OUTPUT_ICS = "{course}_{year}_{term}.ics"
OPEN_IN_BROWSER = True            # open the planner when the script finishes

# ------------------------------------------------------------------------------

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import webbrowser
from pathlib import Path

import courses
import ics_export
import page_cache
import unsw_calendar
import unsw_timetable as tt

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "planner_template.html"

TERM_TO_SEMESTER = {"Z1": 1, "Z2": 2, "S1": 1, "S2": 2}
DOW = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

# Filled in by main() from the chosen course profile.
YEAR = courses.YEAR
COURSE = TERM = None


# ---- data gathering (cache first; download only when missing or forced) --------

def _fetch(label, name, url, download, parse, force, offline, how=""):
    """Get one page through the cache and say where it came from."""
    cached = (page_cache.CACHE_DIR / name).exists()
    if (force or not cached) and not offline:
        print(f"{label}: downloading {url}{how} ...", flush=True)
    try:
        data, info = page_cache.get(name, url, download, parse,
                                    force=force, offline=offline)
    except page_cache.CacheError as exc:
        hint = (f"\n{label}: is {COURSE} the right code, and does it run in "
                f"{YEAR} ({TERM})?") if label == "Timetable" else ""
        sys.exit(f"{label}: {exc}{hint}")
    when = info["fetched"].replace("T", " ")[:16]
    if info["source"] == "downloaded":
        print(f"{label}: saved to cache/{name}")
    elif info["source"] == "stale":
        print(f"{label}: REFRESH FAILED ({info['error']})\n"
              f"{label}: using the copy downloaded {when} (cache/{name})")
    else:
        print(f"{label}: cache/{name}, downloaded {when} "
              f"(--force to refresh)")
    data["live"] = info["source"] == "downloaded"
    data["fetched"] = info["fetched"]
    return data


def get_timetable(force=False, offline=False):
    def parse(html):
        data = tt.parse_course(html, COURSE, YEAR, term=TERM)
        if not data["meetings"]:
            terms = sorted({m["term_code"] or "?" for m in
                            tt.parse_course(html, COURSE, YEAR)["meetings"]})
            if terms:
                raise ValueError(f"{COURSE} has no {TERM} class times in "
                                 f"{YEAR}, only {', '.join(terms)} (--sem 2 "
                                 f"for Z2)")
            raise ValueError(f"the {YEAR} page lists no class times for "
                             f"{COURSE} yet (often only its enrolment); they "
                             f"usually appear closer to the semester")
        return data

    return _fetch("Timetable", f"{COURSE}_{YEAR}_timetable.html",
                  tt.URL_TEMPLATE.format(year=YEAR, course=COURSE),
                  tt.fetch_page, parse, force, offline)


def get_calendar(force=False, offline=False, show_browser=False):
    semester = TERM_TO_SEMESTER.get(TERM.upper(), 1)

    def download(url):
        return unsw_calendar.download_page(url, headless=not show_browser)

    def parse(html):
        return unsw_calendar.parse_calendar(html, YEAR, semester)

    return _fetch("Calendar ", "academic_calendar.html", unsw_calendar.CAL_URL,
                  download, parse, force, offline, how=" with Playwright")


# ---- which sessions actually run ----------------------------------------------

def _d(iso):
    return dt.date.fromisoformat(iso) if iso else None


def _short(date):
    return f"{DOW[date.weekday()]} {date.day} {date:%b}"


def build_schedule(cal, meetings, content_types=("lecture",),
                   study_week_labs=False):
    """Apply the calendar to the weekly timetable.

    Returns (weeks, sessions, labs):
      weeks    - every Mon-Fri week of the teaching period, break weeks included;
                 each teaching week carries its five days with their status and
                 the class blocks that run (or are lost) that day
      sessions - the sessions that carry lecture content (activities listed in
                 content_types), in date order, each tagged with its "atype"
      labs     - one record per teaching week listing each lab stream

    study_week_labs adds the study recess as one more week (after the last
    teaching week) in which each lab stream has its usual slot. Nothing is
    timetabled then, so the planner keeps those slots closed until used.
    """
    start, end = _d(cal["teaching_start"]), _d(cal["teaching_end"])
    b0, b1 = _d(cal.get("break_start")), _d(cal.get("break_end"))
    noncomp = {_d(x["date"]): x["event"] for x in cal["noncompensated"]}
    comp_src = {_d(x["date"]): x for x in cal["compensated"]}
    comp_dst = {_d(x["comp_date"]): x for x in cal["compensated"]}

    def in_break(d):
        return bool(b0 and b1 and b0 <= d <= b1)

    for m in meetings:
        m["week_set"] = tt.parse_weeks(m.get("weeks"))
        s, e = tt.period_adjusted(m["start"], m["end"])
        m["t0"], m["t1"] = tt.fmt_time(s), tt.fmt_time(e)
        m["minutes"] = int(round((e - s) * 60))
    # an activity taught in several sections: only its lead section carries
    # content sessions; the others follow it (blocks marked "follow")
    leads = lead_sections(meetings, content_types)
    lab_streams = sorted({(m["day"], m["section"]) for m in meetings
                          if m["atype"] == "lab"},
                         key=lambda x: (DOW.index(x[0]), x[1] or ""))

    weeks, lectures, labs = [], [], []
    n = 0
    monday = start - dt.timedelta(days=start.weekday())
    while monday <= end:
        dates = [monday + dt.timedelta(days=i) for i in range(5)]
        if all(in_break(d) for d in dates):
            weeks.append({"n": None, "break": True,
                          "monday": monday.isoformat(),
                          "label": "Mid-semester break"})
            monday += dt.timedelta(days=7)
            continue
        n += 1
        week = {"n": n, "break": False, "monday": monday.isoformat(), "days": []}
        lab_rec = {"sid": f"lab-w{n:02d}", "week": n, "streams": []}
        stream_status = {}

        for d in dates:
            own = DOW[d.weekday()]
            day = {"date": d.isoformat(), "dow": own, "status": "teach",
                   "label": "", "note": "", "runs": own, "blocks": []}
            if d < start or d > end:
                day.update(status="out", runs=None)
            elif in_break(d):
                day.update(status="off", runs=None, label="Mid-semester break")
            elif d in noncomp:
                day.update(status="off", runs=None, label=noncomp[d],
                           note="No classes (not compensated)")
            elif d in comp_src:
                c = comp_src[d]
                day.update(status="off", runs=None, label=c["event"],
                           note=f"Classes move to {_short(_d(c['comp_date']))}")
            elif d in comp_dst:
                c = comp_dst[d]
                src = _d(c["date"])
                runs = DOW[src.weekday()]
                day.update(status="swap", runs=runs,
                           label=f"{runs} timetable",
                           note=f"Runs the {_short(src)} classes "
                                f"({c['event']}); {own} classes are lost")

            for m in sorted(meetings, key=lambda m: m["start"]):
                if m["week_set"] and n not in m["week_set"]:
                    continue
                runs_today = day["runs"] == m["day"]
                own_today = own == m["day"] and day["status"] != "out"
                if runs_today:
                    blk = {"type": m["atype"], "section": m["section"],
                           "start": m["t0"], "end": m["t1"],
                           "minutes": m["minutes"], "room": m["room"]}
                    follows = leads.get(m["atype"])
                    if follows is not None and (m["section"] or "") != follows:
                        blk["follow"] = follows
                    elif m["atype"] in content_types:
                        sid = (f"{m['atype'][:3]}-{d.isoformat()}-"
                               f"{m['t0'].replace(':', '')}")
                        lectures.append({
                            "sid": sid, "atype": m["atype"],
                            "date": d.isoformat(), "dow": own,
                            "runs": m["day"], "week": n, "start": m["t0"],
                            "end": m["t1"], "minutes": m["minutes"],
                            "room": m["room"], "section": m["section"]})
                        blk["sid"] = sid
                    elif m["atype"] == "lab":
                        blk["sid"] = lab_rec["sid"]
                        blk["stream"] = f"{m['day']}-{m['section']}"
                        stream_status[(m["day"], m["section"])] = {
                            "status": "ok", "date": d.isoformat(), "dow": own,
                            "start": m["t0"], "end": m["t1"], "room": m["room"]}
                    day["blocks"].append(blk)
                elif own_today and d in comp_src:
                    # not lost: this class is delivered on the compensation day
                    day["blocks"].append({
                        "type": "moved", "atype": m["atype"],
                        "section": m["section"], "start": m["t0"],
                        "end": m["t1"], "why": day["label"],
                        "to": comp_src[d]["comp_date"]})
                elif own_today:
                    day["blocks"].append({
                        "type": "lost", "atype": m["atype"],
                        "section": m["section"], "start": m["t0"],
                        "end": m["t1"], "why": day["label"]})
                    if m["atype"] == "lab":
                        stream_status[(m["day"], m["section"])] = {
                            "status": "lost", "date": d.isoformat(),
                            "dow": own, "why": day["label"]}
            week["days"].append(day)

        for key in lab_streams:
            rec = stream_status.get(key, {"status": "none"})
            lab_rec["streams"].append({"key": f"{key[0]}-{key[1]}",
                                       "day": key[0], "section": key[1],
                                       **rec})
        lab_rec["complete"] = (bool(lab_rec["streams"]) and
                               all(s["status"] == "ok"
                                   for s in lab_rec["streams"]))
        if lab_streams:
            labs.append(lab_rec)
        weeks.append(week)
        monday += dt.timedelta(days=7)

    recess = next((x for x in cal.get("sessions", [])
                   if "study" in x["session"].lower()
                   and x.get("start") and x.get("end")), None)
    if study_week_labs and lab_streams and recess:
        r0, r1 = _d(recess["start"]), _d(recess["end"])
        monday = r0 + dt.timedelta(days=(7 - r0.weekday()) % 7)
        if monday > r1:
            monday = r0 - dt.timedelta(days=r0.weekday())
        n += 1
        week = {"n": n, "break": False, "study": True, "label": "Study week",
                "monday": monday.isoformat(), "days": []}
        lab_rec = {"sid": f"lab-w{n:02d}", "week": n, "study": True,
                   "complete": False, "streams": []}
        found = {}
        for i in range(5):
            d = monday + dt.timedelta(days=i)
            own = DOW[d.weekday()]
            day = {"date": d.isoformat(), "dow": own, "status": "study",
                   "label": "", "note": "Study recess: no timetabled classes",
                   "runs": None, "blocks": []}
            if d in noncomp:
                day.update(status="off", label=noncomp[d])
            elif not r0 <= d <= r1:
                day.update(status="out", note="")
            else:
                for m in sorted(meetings, key=lambda m: m["start"]):
                    if m["atype"] != "lab" or m["day"] != own:
                        continue
                    day["blocks"].append({
                        "type": "lab", "section": m["section"],
                        "start": m["t0"], "end": m["t1"],
                        "minutes": m["minutes"], "room": m["room"],
                        "sid": lab_rec["sid"],
                        "stream": f"{m['day']}-{m['section']}"})
                    found[(m["day"], m["section"])] = {
                        "status": "ok", "date": d.isoformat(), "dow": own,
                        "start": m["t0"], "end": m["t1"], "room": m["room"]}
            week["days"].append(day)
        for key in lab_streams:
            lab_rec["streams"].append({"key": f"{key[0]}-{key[1]}",
                                       "day": key[0], "section": key[1],
                                       **found.get(key, {"status": "none"})})
        labs.append(lab_rec)
        weeks.append(week)

    lectures.sort(key=lambda s: (s["date"], s["start"]))
    for m in meetings:
        m.pop("week_set", None)
    return weeks, lectures, labs


# ---- content config -> planner seed --------------------------------------------

# Keys that made up the content fingerprint before course profiles existed.
# The fingerprint decides whether a plan saved in the browser still belongs to
# this configuration, so it must not change just because a new option appears.
_FINGERPRINT_KEYS = (
    "units", "perDay", "optionalReviewUnit", "optionalReviewDefault",
    "squeezeFrom", "extras", "sameDay", "gMin", "introMin", "closeMin",
    "breakMin", "showBreak", "introLabel", "closeLabel", "gCount", "gLast",
    "labs", "assessments")
_NEW_KEY_DEFAULTS = {"contentTypes": ["lecture"], "gMode": "day_start",
                     "reviewLabel": "REVIEW {n}"}


def build_content(prof):
    units = []
    for u, count in enumerate(prof["lectures_per_unit"], start=1):
        review = True if u in prof["review_units"] else (
            "optional" if u == prof["optional_review_unit"] else False)
        units.append({"n": u, "lectures": count, "review": review,
                      "colour": courses.UNIT_COLOURS[
                          (u - 1) % len(courses.UNIT_COLOURS)]})
    intro, close = prof["intro"], prof["close"]
    content = {
        "units": units,
        "perDay": prof["per_session"],
        "optionalReviewUnit": prof["optional_review_unit"],
        "optionalReviewDefault": prof["optional_review_default"],
        "squeezeFrom": prof["squeeze_from"],
        "extras": [{"id": f"X{i}", "label": lab, "size": size}
                   for i, (lab, size) in enumerate(prof["extra_items"])],
        "sameDay": [[{"label": k, "minutes": v} for k, v in grp.items()]
                    for grp in prof["same_day"]],
        "gMin": prof["g_minutes"],
        "introMin": intro[1] if intro else prof["g_minutes"],
        "closeMin": close[1] if close else prof["g_minutes"],
        "breakMin": courses.BREAK_MINUTES, "showBreak": courses.SHOW_BREAK,
        "introLabel": intro[0] if intro else None,
        "closeLabel": close[0] if close else None,
        "gCount": prof["g_count"], "gLast": prof["g_last_day"],
        "labs": prof["labs"],
        "assessments": [{"label": k, "week": v}
                        for k, v in prof["assessments"].items()],
        "contentTypes": list(prof["content_sessions"]),
        "gMode": prof["g_mode"],
        "reviewLabel": prof["review_label"],
    }
    finger = {k: content[k] for k in _FINGERPRINT_KEYS}
    finger.update({k: content[k] for k, v in _NEW_KEY_DEFAULTS.items()
                   if content[k] != v})
    blob = json.dumps(finger, sort_keys=True).encode()
    content["hash"] = hashlib.sha1(blob).hexdigest()[:10]
    return content


# ---- report + write ------------------------------------------------------------

def report(cal, weeks, lectures, labs):
    by_day = {}
    for s in lectures:
        by_day.setdefault((s["atype"], s["runs"]), []).append(s)
    study = [w for w in weeks if w.get("study")]
    teaching = [w for w in weeks if not w["break"] and not w.get("study")]
    print(f"\n{len(teaching)} teaching weeks"
          + (f" + study week ({_short(_d(study[0]['monday']))}, lab slots "
             f"only)" if study else "")
          + f", {len(lectures)} content sessions "
          f"(" + ", ".join(f"{a} {d} x{len(v)}"
                           for (a, d), v in by_day.items()) + ")")
    for w in teaching:
        for day in w["days"]:
            def names(kind):
                return ", ".join(f"{b['atype']} {b['section'] or ''}".strip()
                                 for b in day["blocks"] if b["type"] == kind)

            lost, moved = names("lost"), names("moved")
            if day["status"] in ("off", "swap") or lost or moved:
                to = next((b["to"] for b in day["blocks"]
                           if b["type"] == "moved"), None)
                print(f"  wk{w['n']:>2} {_short(_d(day['date'])):<11} "
                      f"{day['label']:<28}"
                      + (f" -> lost: {lost}" if lost else "")
                      + (f" -> moved to {_short(_d(to))}: {moved}"
                         if moved else ""))
    if labs:
        full = [x["week"] for x in labs if x["complete"]]
        print(f"Lab weeks with every stream running: {len(full)} "
              f"(weeks {', '.join(map(str, full))})")
    for wmsg in cal.get("warnings", []):
        print(f"  calendar warning: {wmsg}")


def write_ics(args, timetable, cal, meetings, weeks, plan):
    meta = {"course": COURSE, "title": timetable.get("title", ""),
            "year": YEAR, "term": TERM}
    text, info = ics_export.build_ics(meta, cal, meetings, weeks, plan)
    for msg in info["warnings"]:
        print(f"ICS: {msg}")
    out = Path(args.out) if args.out else HERE / OUTPUT_ICS.format(
        course=COURSE, year=YEAR, term=TERM)
    out.write_bytes(text.encode("utf-8"))
    print(f"\n{info['classes']} class events"
          + (" with planned content" if info["plan_used"] else "")
          + f", {info['calendar']} calendar events "
          f"(weeks, {ics_export.ORANGE_BOOK}, holidays, compensation days)")
    print(f"Saved {out}")


def course_code(text):
    """'3220', 'zeit3220', 'ZEIT3220' -> 'ZEIT3220'; 'zpem1301' -> 'ZPEM1301'.
    Any UNSW Canberra code (Z + 3 letters + 4 digits); 4 digits alone mean ZEIT."""
    code = text.strip().upper()
    if re.fullmatch(r"\d{4}", code):
        code = "ZEIT" + code
    if not tt.CANBERRA_CODE_RE.match(code):
        raise argparse.ArgumentTypeError(
            f"{text!r} is not a UNSW Canberra course code: "
            f"{', '.join(tt.CANBERRA_SCHOOLS)} and 4 digits, like ZEIT3220 "
            f"or ZPEM1301 (4 digits alone mean ZEIT)")
    return code


def profile_for(code):
    """The course's profile from courses.py, or the defaults for any other."""
    key = code.lower()
    if key in courses.COURSES:
        return courses.profile(key)
    prof = dict(courses.DEFAULTS)
    prof.update(course=code, content_sessions=list(GENERIC_CONTENT))
    return prof


# what carries content for a course without a profile (whichever it has)
GENERIC_CONTENT = ("lecture", "tutorial", "seminar", "workshop")


def lead_sections(meetings, content_types, chosen=None):
    """{activity: section} for every content activity taught in more than one
    section (8 tutorial sections, say). Those sections repeat one class: the
    plan follows the lead section and the others do the same each week.
    The lead is `chosen[activity]` when that section exists, else the section
    that meets first in the week (weekday, start time, name).
    The planner page's leadSections() must give the same answers."""
    out = {}
    for a in content_types:
        ms = [m for m in meetings if m["atype"] == a]
        secs = {m.get("section") or "" for m in ms}
        if len(secs) < 2:
            continue
        pick = (chosen or {}).get(a)
        if pick not in secs:
            first = min(ms, key=lambda m: (DOW.index(m["day"]), m["start"],
                                           m.get("section") or ""))
            pick = first.get("section") or ""
        out[a] = pick
    return out


def school_code(prefix):
    """The argument type of --zbus, --zeit, ...: '1301' -> prefix + '1301'
    (the whole code, with this prefix, is fine too)."""
    def parse(text):
        code = text.strip().upper()
        if re.fullmatch(r"\d{4}", code):
            code = prefix + code
        if not (code.startswith(prefix) and tt.CANBERRA_CODE_RE.match(code)):
            raise argparse.ArgumentTypeError(
                f"--{prefix.lower()} takes the 4 digits of a {prefix} course, "
                f"like --{prefix.lower()} 1234 ({text!r} given)")
        return code
    return parse


def plan_kind(plan):
    """'app' for a plan exported from the planner, 'classic' for one from the
    classic per-course planner."""
    if isinstance(plan, dict) and "design" in plan and "place" in plan:
        return "app"
    if isinstance(plan, dict) and "items" in plan and "settings" in plan:
        return "classic"
    return None


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    which = ap.add_mutually_exclusive_group()
    # one option per UNSW Canberra school: --zpem 1301 is ZPEM1301
    for prefix, school in tt.CANBERRA_SCHOOLS.items():
        which.add_argument(f"--{prefix.lower()}", metavar="NNNN", dest="course",
                           type=school_code(prefix),
                           help=f"{school}: --{prefix.lower()} 1234 is "
                                f"{prefix}1234")
    which.add_argument("--course", metavar="CODE", type=course_code,
                       help="the whole code instead, e.g. ZPEM1301 (4 digits "
                            "alone mean ZEIT). Without a course the planner "
                            "opens with none in it")
    for key in courses.COURSES:   # the old spellings --zeit3220 / --zeit2208
        which.add_argument(f"--{key}", dest="course", action="store_const",
                           const=courses.COURSES[key]["course"],
                           help=argparse.SUPPRESS)
    ap.add_argument("--sem", type=int, choices=[1, 2],
                    help="semester (default: the course's, else 1)")
    ap.add_argument("--year", type=int, default=courses.YEAR,
                    help=f"timetable / calendar year (default {courses.YEAR})")
    ap.add_argument("--force", nargs="?", const="all", default=None,
                    choices=["all", "timetable", "calendar"],
                    help="download again instead of reading cache/ "
                         "(optionally just 'timetable' or 'calendar')")
    ap.add_argument("--offline", action="store_true",
                    help="never download; fail if a page is not in cache/")
    ap.add_argument("--plan", metavar="JSON",
                    help="start from a plan exported from the planner")
    ap.add_argument("--ics", action="store_true",
                    help="write an iCalendar file of the course's classes, "
                         "holidays, compensation days and the Orange Book "
                         "period instead of a page")
    ap.add_argument("--serve", action="store_true",
                    help="serve the planner on http://127.0.0.1:8765 with a "
                         "helper that fetches timetables (the timetable site "
                         "does not let web pages read it)")
    ap.add_argument("--classic", action="store_true",
                    help="write the classic per-course planner instead "
                         "(ZEIT3220 / ZEIT2208 only)")
    ap.add_argument("--app", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--out", metavar="FILE", help="output file name")
    ap.add_argument("--no-open", action="store_true",
                    help="do not open the page in the browser")
    ap.add_argument("--show-browser", action="store_true",
                    help="run Playwright with a visible browser window")
    return ap


def main():
    global YEAR, COURSE, TERM
    ap = build_parser()
    args = ap.parse_args()
    if args.force and args.offline:
        ap.error("--force and --offline cannot be used together")

    import course_app                     # the planner page and its helper
    if args.serve:
        course_app.serve(open_browser=not args.no_open, offline=args.offline)
        return
    if args.classic and not args.course:
        args.course = courses.COURSES[courses.DEFAULT_COURSE]["course"]
    if args.ics and not args.course:
        ap.error("--ics needs a course, e.g. --zeit 3220 or --zpem 1301")
    if args.classic and args.course.lower() not in courses.COURSES:
        ap.error(f"--classic only knows "
                 f"{', '.join(c['course'] for c in courses.COURSES.values())}")

    plan = None
    if args.plan:
        plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
        kind = plan_kind(plan)
        if args.classic and kind != "classic":
            ap.error(f"{args.plan} is not a plan from the classic planner")
        if not args.classic and kind == "classic":
            ap.error(f"{args.plan} comes from the classic planner: use it with "
                     f"--classic (the planner cannot read it)")
        if args.ics and kind == "app":
            ap.error("for a calendar with your plan in it, use Export calendar "
                     "(the download icon) in the planner")
        if kind is None:
            ap.error(f"{args.plan} is not a plan exported from a planner")

    # ---- no course: the planner page, empty ------------------------------------
    if not args.course:
        if plan:
            ap.error("--plan needs the course it belongs to: --zpem 1301, ...")
        out = course_app.build_app(Path(args.out) if args.out
                                   else course_app.OUTPUT,
                                   force=args.force in ("all", "calendar"),
                                   offline=args.offline)
        if OPEN_IN_BROWSER and not args.no_open:
            webbrowser.open(out.resolve().as_uri())
        return

    prof = profile_for(args.course)
    YEAR, COURSE = args.year, args.course
    TERM = f"Z{args.sem}" if args.sem else prof["term"]
    content_types = tuple(prof["content_sessions"])
    known = COURSE.lower() in courses.COURSES

    print(f"{COURSE} {YEAR} {TERM}"
          + ("" if known else "  (no profile in courses.py: the design starts empty)"))
    timetable = get_timetable(args.force in ("all", "timetable"), args.offline)
    cal = get_calendar(args.force in ("all", "calendar"), args.offline,
                       args.show_browser)

    meetings = timetable["meetings"]
    present = {m["atype"] for m in meetings}
    if not known:                 # lectures and tutorials, whichever it has
        content_types = tuple(t for t in content_types if t in present)
    other = sorted({m["activity_raw"] for m in meetings
                    if m["atype"] not in content_types + ("lab",)})
    if other:
        print(f"Note: activities not planned by this tool: {', '.join(other)}")

    weeks, lectures, labs = build_schedule(
        cal, meetings, content_types,
        study_week_labs=prof["study_week_labs"])
    if not lectures and (args.classic or args.ics):
        sys.exit(f"No {' / '.join(content_types) or 'lecture'} sessions fall "
                 f"inside the teaching period - check the course profile in "
                 f"courses.py and --year.")
    report(cal, weeks, lectures, labs)

    if plan:
        print(f"Starting from plan {args.plan}")
        if kind == "app" and ((plan.get("course"), plan.get("year"),
                               plan.get("sem")) != (COURSE, YEAR, int(TERM[1:]))):
            sys.exit(f"{args.plan} is a plan for {plan.get('course')} "
                     f"{plan.get('year')} S{plan.get('sem')}, not {COURSE} "
                     f"{YEAR} {TERM}")

    if args.ics:
        write_ics(args, timetable, cal, meetings, weeks, plan)
        return

    if not args.classic:
        # ---- the planner page with this course loaded ----------------------------
        html, _ = page_cache.load(f"{COURSE}_{YEAR}_timetable.html")
        initial = {"course": COURSE, "year": YEAR, "sem": int(TERM[1:]),
                   "html": html, "url": timetable.get("url"),
                   "fetched": timetable.get("fetched"),
                   "source": "downloaded" if timetable["live"] else "cache"}
        out = Path(args.out) if args.out else HERE / OUTPUT_HTML.format(
            course=COURSE, year=YEAR, term=TERM)
        course_app.build_app(out, offline=True, quiet=True,
                             initial=initial, plan=plan)
        print(f"\nSaved {out}")
        if OPEN_IN_BROWSER and not args.no_open:
            webbrowser.open(out.resolve().as_uri())
        return

    # ---- --classic: the per-course planner ---------------------------------------
    data = {
        "meta": {
            "course": COURSE, "title": timetable.get("title", ""),
            "year": YEAR, "term": TERM,
            "generated": dt.datetime.now().isoformat(timespec="seconds"),
            "timetable": {"url": timetable.get("url"),
                          "live": timetable["live"],
                          "fetched": timetable.get("fetched")},
            "calendar": {"url": cal.get("source"), "live": cal["live"],
                         "fetched": cal.get("fetched")},
        },
        "calendar": cal,
        "meetings": meetings,
        "weeks": weeks,
        "lectures": lectures,
        "labs": labs,
        "content": build_content(prof),
        "plan": plan,
    }

    title = f"{COURSE} {YEAR} {TERM} planner"
    html = TEMPLATE.read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = html.replace("__PLANNER_TITLE__", title)
    html = html.replace("__PLANNER_DATA__", payload)

    out = Path(args.out) if args.out else HERE / OUTPUT_CLASSIC.format(
        course=COURSE, year=YEAR, term=TERM)
    out.write_text(html, encoding="utf-8")
    print(f"\nSaved {out}")

    if OPEN_IN_BROWSER and not args.no_open:
        webbrowser.open(out.resolve().as_uri())


if __name__ == "__main__":
    main()
