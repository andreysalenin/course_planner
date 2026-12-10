"""Offline checks of the page readers, the Playwright download and the cache.

    python tests/test_scrapers.py

Uses saved copies of the two page layouts, so it needs no network.
"""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import page_cache
import unsw_calendar as uc
import unsw_timetable as tt

# ---- calendar: read a saved page --------------------------------------------
cal_html = (HERE / "fixture_calendar.html").read_text(encoding="utf-8")
cal = uc.parse_calendar(cal_html, 2027, 1)
assert (cal["teaching_start"], cal["teaching_end"]) == ("2027-02-22", "2027-06-04"), cal
assert (cal["break_start"], cal["break_end"]) == ("2027-04-03", "2027-04-18"), cal
assert [(c["date"], c["comp_date"]) for c in cal["compensated"]] == [
    ("2027-03-29", "2027-04-01"), ("2027-05-07", "2027-05-05"),
    ("2027-05-31", "2027-06-01"), ("2027-09-17", "2027-09-15"),
    ("2027-10-15", "2027-10-19")], cal["compensated"]
assert [n["date"] for n in cal["noncompensated"]] == [
    "2027-03-08", "2027-03-26", "2027-03-27", "2027-03-28", "2027-04-23",
    "2027-04-25", "2027-04-26", "2027-06-14", "2027-10-04", "2027-10-14"]
assert cal["noncompensated"][6]["event"] == "ANZAC Day Public Holiday"
assert not cal["warnings"], cal["warnings"]
assert uc.parse_calendar(cal_html, 2027, 2)["teaching_start"] == "2027-07-12"
assert uc.parse_calendar(cal_html, 2026, 1)["teaching_start"] == "2026-02-23"
try:
    uc.parse_calendar(cal_html, 2031, 1)
    raise SystemExit("expected CalendarError for a year that is not on the page")
except uc.CalendarError as e:
    print("missing year   ->", e)

# the strings captured from the live page on 8 Dec 2026 must read the same way
live = uc.interpret(json.loads((HERE / "calendar_raw_2027.json").read_text()), 2027, 1)
for k in ("teaching_start", "teaching_end", "break_start", "break_end",
          "compensated", "noncompensated"):
    assert live[k] == cal[k], k
print("calendar OK    :", cal["teaching_start"], "to", cal["teaching_end"],
      "| break", cal["break_start"], "to", cal["break_end"], "|",
      len(cal["compensated"]), "compensated,", len(cal["noncompensated"]),
      "non-compensated")

# ---- calendar: the Playwright download returns a page that reads the same ----
try:
    dom = uc.download_page((HERE / "fixture_calendar.html").as_uri())
    assert uc.parse_calendar(dom, 2027, 1)["compensated"] == cal["compensated"]
    print("playwright OK  : downloaded page reads the same")
except RuntimeError as e:
    print("playwright SKIP:", e)

# ---- timetable ---------------------------------------------------------------
tt_html = (HERE / "fixture_timetable.html").read_text(encoding="utf-8")
data = tt.parse_course(tt_html, "ZEIT3220", 2027, term="Z1")
got = sorted((m["atype"], m["day"], m["start"], m["end"], m["room"], m["section"])
             for m in data["meetings"])
assert got == [("lab", "Thu", 10.0, 12.0, "Z-16-114", "H10A"),
               ("lab", "Wed", 10.0, 12.0, "Z-16-114", "W10A"),
               ("lecture", "Thu", 13.0, 15.0, "Z-32-SR05", "A"),
               ("lecture", "Tue", 15.0, 17.0, "Z-32-SR05", "A")], got
assert data["title"] == "Engineering Electromagnetics", data["title"]
assert tt.parse_course(tt_html, "ZEIT3220", 2027, term="Z2")["meetings"] == []
print("timetable OK   :", [(m["atype"], m["day"], tt.fmt_time(
    tt.period_adjusted(m["start"], m["end"])[0])) for m in data["meetings"]])

# ---- a course with lectures AND tutorials, and the calendar applied to it ----
import main  # noqa: E402  (only its functions are used; nothing runs on import)

html2 = (HERE / "fixture_timetable_zeit2208.html").read_text(encoding="utf-8")
d2 = tt.parse_course(html2, "ZEIT2208", 2027, term="Z1")
assert sorted((m["atype"], m["day"], m["section"]) for m in d2["meetings"]) == [
    ("lab", "Fri", "F15A"), ("lab", "Tue", "T10A"),
    ("lecture", "Mon", "A"), ("tutorial", "Wed", "W13A")], d2["meetings"]
assert d2["title"] == "Digital Electronics and Microcontrollers"

weeks, sessions, labs = main.build_schedule(cal, d2["meetings"],
                                            ("lecture", "tutorial"))
kinds = [s["atype"] for s in sessions]
assert (kinds.count("lecture"), kinds.count("tutorial")) == (11, 12), kinds
by_date = {s["date"]: s for s in sessions}
# Easter Monday and Reconciliation Day lectures are delivered on the
# compensation days; Canberra Day and the ANZAC holiday lectures are lost.
assert by_date["2027-04-01"]["runs"] == "Mon" and by_date["2027-06-01"]["runs"] == "Mon"
assert "2027-03-08" not in by_date and "2027-04-26" not in by_date
assert "2027-05-05" not in by_date            # Wed tutorial lost to the Friday timetable
blocks = {d["date"]: [b["type"] for b in d["blocks"]]
          for w in weeks if not w["break"] for d in w["days"]}
assert blocks["2027-03-29"] == ["moved"] and blocks["2027-03-08"] == ["lost"]
assert blocks["2027-05-07"] == ["moved"]      # Friday lab runs on Wed 5 May instead
wk9 = {s["section"]: s for s in labs[8]["streams"]}
assert wk9["F15A"]["status"] == "ok" and wk9["F15A"]["date"] == "2027-05-05"
assert [w["week"] for w in labs if w["complete"]] == [1, 2, 3, 4, 6, 8, 9, 10, 11, 12]
# the study recess as week 14: lab slots only, one per stream
weeks14, sessions14, labs14 = main.build_schedule(
    cal, d2["meetings"], ("lecture", "tutorial"), study_week_labs=True)
assert len(sessions14) == len(sessions) and len(labs14) == len(labs) + 1
assert weeks14[-1]["n"] == 14 and weeks14[-1]["study"] and labs14[-1]["study"]
assert {s["section"]: s["date"] for s in labs14[-1]["streams"]} == {
    "T10A": "2027-06-08", "F15A": "2027-06-11"}, labs14[-1]
print("schedule OK    : 11 lectures + 12 tutorials, moved vs lost classes,",
      "10 full lab weeks, study week 14")

# ---- --ics: the semester as a calendar file -------------------------------------
import datetime as dt  # noqa: E402
import ics_export  # noqa: E402

meta = {"course": "ZEIT2208", "title": d2["title"], "year": 2027, "term": "Z1"}
now = dt.datetime(2026, 12, 9, tzinfo=dt.timezone.utc)
text, info = ics_export.build_ics(meta, cal, d2["meetings"], weeks14, now=now)
lines = text.split("\r\n")
assert text.endswith("\r\n") and "\n" not in text.replace("\r\n", "")
assert all(len(x.encode("utf-8")) <= 75 for x in lines), "line not folded"
flat = text.replace("\r\n ", "")                      # unfold
events = [dict(ln.split(":", 1) for ln in ev.split("\r\n")[1:]
               if ":" in ln and not ln.startswith("END"))
          for ev in flat.split("BEGIN:VEVENT")[1:]]
uids = [e["UID"] for e in events]
assert len(uids) == len(set(uids)) == info["classes"] + info["calendar"]
timed = {(e["DTSTART;TZID=Australia/Sydney"][:8], e["SUMMARY"])
         for e in events if "DTSTART;TZID=Australia/Sydney" in e}
days = {}
for date, summ in timed:
    days.setdefault(date, []).append(summ)
# 11 lectures + 12 tutorials + 23 lab classes; study-week slots stay out
assert info["classes"] == 46 == len(timed), info
assert "20270401" in days and days["20270401"] == ["ZEIT2208 Lecture"], days.get("20270401")
assert "20270308" not in days                         # Canberra Day: lecture lost
assert days["20270505"] == ["ZEIT2208 Lab (Fri F15A)"]  # Friday timetable runs
assert not [d for d in days if "20270403" <= d <= "20270418"]   # Orange Book
assert not [d for d in days if d >= "20270607"]       # study week: nothing planned
allday = {e["SUMMARY"]: (e["DTSTART;VALUE=DATE"], e["DTEND;VALUE=DATE"])
          for e in events if "DTSTART;VALUE=DATE" in e}
assert allday["Orange Book period (mid-semester break)"] == ("20270403", "20270419")
assert allday["Easter Monday (classes move to Thu 1 Apr)"][0] == "20270329"
assert allday["Monday timetable (for Easter Monday Mon 29 Mar)"][0] == "20270401"
assert allday["Canberra Day (no classes)"][0] == "20270308"
assert allday["S1 Week 7"] == ("20270419", "20270424")
assert "S1 Week 14" not in allday
assert not [k for k in allday if "Sep" in k or "Oct" in k]   # Semester 2 days left out
orange = next(e for e in events if e["SUMMARY"].startswith("Orange"))
assert "weeks 6 and 7" in orange["DESCRIPTION"]
# the calendar events do not depend on the course (same UIDs in every file)
t2, _ = ics_export.build_ics(dict(meta, course="ZEIT3220"), cal,
                             d2["meetings"], weeks14, now=now)
assert ({u for u in uids if u.startswith("unsw-canberra-")}
        == {ln[4:] for ln in t2.replace("\r\n ", "").split("\r\n")
            if ln.startswith("UID:unsw-canberra-")})

# with a plan: content in the summary, timed pieces, a study-week demo
plan = {"course": "ZEIT2208", "year": 2027, "term": "Z1", "schedule": {
    "lectures": [{"sid": s["sid"], "items": [
        {"label": "U2 REVIEW", "minutes": 90}, {"label": "G2", "minutes": 20}]}
        for s in sessions14],
    "labs": [{"week": 14, "streams": [{"section": "T10A", "labs": ["DEMO3"]},
                                      {"section": "F15A", "labs": []}]}]}}
tp, ip = ics_export.build_ics(meta, cal, d2["meetings"], weeks14, plan, now=now)
tp = tp.replace("\r\n ", "")
assert ip["plan_used"] and ip["classes"] == 47 and not ip["warnings"], ip
assert "SUMMARY:ZEIT2208 Lecture: U2 REVIEW\\, G2" in tp
assert "10:00-11:30  U2 REVIEW\\n  11:30-11:50  G2" in tp
assert "SUMMARY:ZEIT2208 Lab DEMO3 (Tue T10A)" in tp
assert "SUMMARY:ZEIT2208 Lab (Fri F15A) - no lab planned" in tp
_, iw = ics_export.build_ics(dict(meta, course="ZEIT3220"), cal,
                             d2["meetings"], weeks14, plan, now=now)
assert not iw["plan_used"] and "not ZEIT3220" in iw["warnings"][0], iw
print("ics OK         :", info["classes"], "classes,", info["calendar"],
      "calendar events; compensation days, Orange Book, plan content")

# ---- the generic planner: built-in calendar and course presets ------------------
import course_app  # noqa: E402

assert course_app.calendar_years(cal_html) == [2026, 2027]
pre = course_app.presets()
z3 = pre["ZEIT3220"]
assert [u["count"] for u in z3["units"]] == [8] * 5
assert [u["review"] for u in z3["units"]] == [True, False, True, True, True]
assert z3["kinds"]["g"]["count"] == 12 and z3["perSession"] == 2
assert [c["label"] for c in z3["custom"]] == ["INTRO", "CLOSE", "CEA"]
assert z3["kinds"]["g"]["pos"] == "start" and z3["kinds"]["g"]["spread"]
grp = {tuple(m["id"] for m in g["members"]): g for g in z3["groups"]}
assert grp[("U5L7", "U5L8", "R5")]["members"][2]["min"] == 50
assert ("U2L2", "U2L3", "U2L4") in grp
last = grp[("G11", "G12", "X2")]
assert last["auto"] == "last" and [m["rest"] for m in last["members"]] == [False, True, False]
assert [tuple(m["id"] for m in g["members"]) for g in pre["ZEIT2208"]["groups"]] == [
    ("R1", "G1"), ("R2", "G2"), ("R3", "G3")]
assert pre["ZEIT2208"]["contentTypes"] == ["lecture", "tutorial"]
assert pre["ZEIT2208"]["studyWeekLabs"] and len(pre["ZEIT2208"]["labs"]) == 12
assert "__APP_DATA__" in course_app.TEMPLATE.read_text(encoding="utf-8")
assert [main.course_code(x) for x in ("3220", "zeit2208", "zpem1301", "ZHSS1201", "ZBUS1101")] == [
    "ZEIT3220", "ZEIT2208", "ZPEM1301", "ZHSS1201", "ZBUS1101"]
for bad in ("32", "ZEIT", "3220x", "ABCD1234", "COMP1511"):     # only UNSW Canberra (Z...) codes
    try:
        main.course_code(bad)
        raise SystemExit(f"expected {bad!r} to be refused")
    except Exception as exc:  # argparse.ArgumentTypeError
        assert "course code" in str(exc)
# one option per school: --zpem 1301 is ZPEM1301; one course at a time
parse_cli = main.build_parser().parse_args
assert [parse_cli(a.split()).course for a in ("--zpem 1301", "--zeit 3220", "--zhss ZHSS1201", "--zbus 1101",
        "--zgen 2222", "--zint 2100", "--course zpem1301", "--zeit3220")] == [
    "ZPEM1301", "ZEIT3220", "ZHSS1201", "ZBUS1101", "ZGEN2222", "ZINT2100", "ZPEM1301", "ZEIT3220"]
assert parse_cli([]).course is None
import contextlib, io  # noqa: E401,E402
for bad in ("--zpem ZEIT3220", "--zpem 13", "--zpem 1301 --zeit 3220"):
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            parse_cli(bad.split())
            raise AssertionError(f"expected {bad!r} to be refused")
        except SystemExit:
            pass
assert main.profile_for("ZEIT3220")["g_count"] == 12
assert main.profile_for("ZPEM1301")["content_sessions"] == ["lecture", "tutorial", "seminar", "workshop"]
assert main.plan_kind({"design": {}, "place": {}}) == "app"
assert main.plan_kind({"items": [], "settings": {}}) == "classic"
print("app OK         : calendar years on the page, presets from courses.py, course codes, --zbus ... --zpem")

# ---- any UNSW Canberra course: repeated sections follow a lead section ----------
# fixture_timetable_multi.html: ZPEM1301's class list (one lecture section meeting
# four times a week, five tutorial sections, "Other" help sessions in weeks 2-13)
html3 = (HERE / "fixture_timetable_multi.html").read_text(encoding="utf-8")
d3 = tt.parse_course(html3, "ZPEM1301", 2027, term="Z1")
assert d3["title"] == "Mathematics 1A"
assert sorted({m["atype"] for m in d3["meetings"]}) == ["lab", "lecture", "other", "tutorial"]
assert [m["atype"] for m in tt.parse_course(html3, "ZPEM1301", 2027, term="Z2")["meetings"]] == ["seminar"]
ct3 = tuple(t for t in main.GENERIC_CONTENT if t in {m["atype"] for m in d3["meetings"]})
assert ct3 == ("lecture", "tutorial")
# the lead is the section that meets first in the week (Thu 14:00 before the Friday ones)
assert main.lead_sections(d3["meetings"], ct3) == {"tutorial": "H14A"}
assert main.lead_sections(d3["meetings"], ct3, {"tutorial": "F12A"}) == {"tutorial": "F12A"}
assert main.lead_sections(d3["meetings"], ct3, {"tutorial": "nope"}) == {"tutorial": "H14A"}
weeks3, ses3, _ = main.build_schedule(cal, d3["meetings"], ct3)
assert {s["section"] for s in ses3 if s["atype"] == "tutorial"} == {"H14A"}   # one tutorial a week
assert sum(s["atype"] == "lecture" for s in ses3) == 46                      # section A, four a week
follow = [b for w in weeks3 if not w["break"] for day in w["days"] for b in day["blocks"] if b.get("follow")]
assert {b["section"] for b in follow} == {"H17A", "F12A", "F14A", "F17A"} and {b["follow"] for b in follow} == {"H14A"}
meta3 = {"course": "ZPEM1301", "title": d3["title"], "year": 2027, "term": "Z1"}
first = min((s for s in ses3 if s["atype"] == "tutorial"), key=lambda s: s["date"])
plan3 = {"course": "ZPEM1301", "year": 2027, "term": "Z1",
         "schedule": {"lectures": [{"sid": first["sid"], "items": [{"label": "T1", "minutes": 50}]}], "labs": []}}
text3, info3 = ics_export.build_ics(meta3, cal, d3["meetings"], weeks3, plan=plan3, now=now)
ev3 = [dict(ln.split(":", 1) for ln in ev.split("\r\n")[1:] if ":" in ln and not ln.startswith("END"))
       for ev in text3.replace("\r\n ", "").split("BEGIN:VEVENT")[1:]]
uids3 = [e["UID"] for e in ev3]
assert len(uids3) == len(set(uids3)), "duplicate UIDs"
wk1 = {e["UID"].split("@")[0]: e["SUMMARY"] for e in ev3 if e.get("DTSTART;TZID=Australia/Sydney", "")[:8] in ("20270225", "20270226")}
# every tutorial section in week 1 does T1, the lead's plan
assert wk1["ZPEM1301-2027-Z1-tutorial-F12A-2027-02-26-1210"] == "ZPEM1301 Tutorial: T1", wk1
assert wk1["ZPEM1301-2027-Z1-" + first["sid"]] == "ZPEM1301 Tutorial: T1"
# activities the planner does not plan are still in the calendar (help sessions from week 2)
assert sum("-other-" in u for u in uids3) == 3 * 12 - 5            # 3 sections x weeks 2-13, 5 lost to holidays
print("multi OK       : any Z code, seminar/workshop/other, 5 tutorial sections follow H14A,",
      f"{len(follow)} follower classes, {info3['classes']} class events")

# ---- cache behaviour ------------------------------------------------------------
with tempfile.TemporaryDirectory() as tmp:
    page_cache.CACHE_DIR = Path(tmp) / "cache"
    page_cache.INDEX = page_cache.CACHE_DIR / "index.json"
    calls = []

    def download(url):
        calls.append(url)
        return f"<p>version {len(calls)}</p>"

    def broken(url):
        calls.append(url)
        raise OSError("network is down")

    def parse(text):
        if "version" not in text:
            raise ValueError("not the page we wanted")
        return text

    get = page_cache.get
    d, i = get("p.html", "http://x/", download, parse)
    assert (d, i["source"], len(calls)) == ("<p>version 1</p>", "downloaded", 1)
    d, i = get("p.html", "http://x/", download, parse)            # cache hit
    assert (d, i["source"], len(calls)) == ("<p>version 1</p>", "cache", 1)
    d, i = get("p.html", "http://x/", download, parse, force=True)  # refetch
    assert (d, i["source"], len(calls)) == ("<p>version 2</p>", "downloaded", 2)
    d, i = get("p.html", "http://x/", broken, parse, force=True)    # refresh fails
    assert (d, i["source"]) == ("<p>version 2</p>", "stale") and "network" in i["error"]
    d, i = get("p.html", "http://x/", lambda u: "<p>blocked</p>", parse, force=True)
    assert (d, i["source"]) == ("<p>version 2</p>", "stale")       # bad page not saved
    assert (page_cache.CACHE_DIR / "p.html").read_text() == "<p>version 2</p>"
    d, i = get("p.html", "http://x/", broken, parse, offline=True)  # offline: no call
    assert i["source"] == "cache" and len(calls) == 3
    for kwargs, fn in (({"offline": True}, download), ({}, broken)):
        try:
            get("missing.html", "http://x/", fn, parse, **kwargs)
            raise SystemExit("expected CacheError")
        except page_cache.CacheError:
            pass
    assert json.loads(page_cache.INDEX.read_text())["p.html"]["url"] == "http://x/"
print("cache OK       : hit, --force, failed refresh, bad page, --offline, miss")
