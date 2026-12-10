"""
Write the semester as an iCalendar (.ics) file instead of the HTML planner.

    text = build_ics(meta, cal, meetings, weeks, plan=None)

The arguments are what main.py already has: `meta` (course, title, year, term),
the calendar from unsw_calendar.parse_calendar(), the timetable meetings, and
the weeks from main.build_schedule(). Because the classes come from
build_schedule(), every class is on the day it really runs:

  * a class on a non-compensated holiday / Military Training Day is not there;
  * a class on a compensated day is on its compensation day, at its usual
    time, and the classes normally held on the compensation day are not there;
  * there are no classes in the mid-semester break (the Orange Book period);
  * study-week lab slots appear only when the plan puts a lab in them.

Two kinds of event:

  class events     one per class that runs (lecture, tutorial, lab ...), timed,
                   in Canberra time (TZID Australia/Sydney).
                   UID: <COURSE>-<YEAR>-<TERM>-<session id>@zeit-course-scheduler
  calendar events  all-day, from the academic calendar alone: teaching weeks,
                   the Orange Book period, holidays, compensated days and their
                   compensation days, study recess, exams. These do not depend
                   on the course: their UIDs and text are the same in every
                   course's file, so a calendar app that matches events by UID
                   keeps one copy when two courses go into one calendar.

`plan` is a plan exported from the planner (its JSON button). Its "schedule"
says what each session holds; with it, each class event names its content and
gives the time of each piece. Without it the events carry the class only.
"""

import datetime as dt

TZID = "Australia/Sydney"          # Canberra keeps Sydney time
UID_HOST = "zeit-course-scheduler"
PRODID = "-//zeit_course_scheduler//planner ICS//EN"
ORANGE_BOOK = "Orange Book period"

# Australia/Sydney since 2008: AEDT from the first Sunday in October,
# AEST from the first Sunday in April.
VTIMEZONE = [
    "BEGIN:VTIMEZONE",
    f"TZID:{TZID}",
    "X-LIC-LOCATION:" + TZID,
    "BEGIN:STANDARD",
    "DTSTART:19700405T030000",
    "RRULE:FREQ=YEARLY;BYMONTH=4;BYDAY=1SU",
    "TZOFFSETFROM:+1100",
    "TZOFFSETTO:+1000",
    "TZNAME:AEST",
    "END:STANDARD",
    "BEGIN:DAYLIGHT",
    "DTSTART:19701004T020000",
    "RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=1SU",
    "TZOFFSETFROM:+1000",
    "TZOFFSETTO:+1100",
    "TZNAME:AEDT",
    "END:DAYLIGHT",
    "END:VTIMEZONE",
]

DOW = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
DOW_FULL = {"Mon": "Monday", "Tue": "Tuesday", "Wed": "Wednesday",
            "Thu": "Thursday", "Fri": "Friday", "Sat": "Saturday",
            "Sun": "Sunday"}


# ---- small helpers -----------------------------------------------------------

def _d(iso):
    return dt.date.fromisoformat(iso) if iso else None


def _short(date):
    return f"{DOW[date.weekday()]} {date.day} {date:%b}"


def _hm(text):
    h, m = text.split(":")
    return int(h), int(m)


def _local(date, hm):
    h, m = _hm(hm)
    return dt.datetime(date.year, date.month, date.day, h, m)


def _add_min(hm, minutes):
    h, m = _hm(hm)
    t = h * 60 + m + int(round(minutes))
    return f"{t // 60}:{t % 60:02d}"


def _type_name(atype):
    return {"lab": "Lab"}.get(atype, (atype or "class").capitalize())


def _lead_sids(weeks):
    """{(activity, week): [session ids in time order]}: the sessions of a lead
    section, which the other sections of the activity follow."""
    out = {}
    for w in weeks:
        if w.get("break"):
            continue
        for day in w["days"]:
            for b in day["blocks"]:
                if b.get("sid") and b["type"] not in ("lab", "lost", "moved"):
                    out.setdefault((b["type"], w["n"]), []).append(b["sid"])
    return out


def _esc(text):
    return (str(text).replace("\\", "\\\\").replace(";", "\\;")
            .replace(",", "\\,").replace("\r\n", "\n").replace("\n", "\\n"))


def _fold(line):
    """Fold a content line at 75 octets (RFC 5545 3.1), never inside a
    UTF-8 character."""
    out, cur, size = [], "", 0
    for ch in line:
        n = len(ch.encode("utf-8"))
        if size + n > 75:
            out.append(cur)
            cur, size = " ", 1
        cur += ch
        size += n
    out.append(cur)
    return out


# ---- the plan ------------------------------------------------------------------

def plan_index(plan, meta):
    """What an exported plan says each session holds.

    Returns ({sid: [items]}, {(week, section): [lab labels]}, warnings).
    Empty maps (and a warning) when the plan has no schedule or belongs to
    another course / year / term."""
    if not plan:
        return {}, {}, []
    sched = plan.get("schedule")
    if not sched:
        return {}, {}, ["the plan has no 'schedule' (export it with the "
                        "planner's JSON button); content left out"]
    who = (plan.get("course"), plan.get("year"), plan.get("term"))
    want = (meta["course"], meta["year"], meta["term"])
    if all(who) and who != want:
        return {}, {}, ["the plan is for %s %s %s, not %s %s %s; content "
                        "left out" % (who + want)]
    lec = {s["sid"]: s.get("items", []) for s in sched.get("lectures", [])}
    labs = {}
    for w in sched.get("labs", []):
        for s in w.get("streams", []):
            labs[(w["week"], s.get("section"))] = list(s.get("labs") or [])
    return lec, labs, []


# ---- events --------------------------------------------------------------------

def _room_names(meetings):
    return {m["room"]: m.get("location") or m["room"]
            for m in meetings if m.get("room")}


def class_events(meta, weeks, meetings, plan_lec=None, plan_labs=None,
                 compensated=()):
    """One timed event per class that runs. `plan_lec` / `plan_labs` from
    plan_index(); None means no plan was given. `compensated` is the
    calendar's compensated list (to name the holiday on a compensation day)."""
    comp_for = {x["comp_date"]: x for x in compensated}
    course = meta["course"]
    tag = f"{course}-{meta['year']}-{meta['term']}"
    where = _room_names(meetings)
    have_plan = plan_lec is not None
    plan_lec, plan_labs = plan_lec or {}, plan_labs or {}
    unmatched = 0
    events = []
    lead_sids = _lead_sids(weeks)
    for w in weeks:
        if w.get("break"):
            continue
        n, study = w["n"], bool(w.get("study"))
        nth = {}                  # (activity, section) -> meetings so far this week
        for day in w["days"]:
            date = _d(day["date"])
            for b in day["blocks"]:
                if b["type"] in ("lost", "moved"):
                    continue
                kind = b["type"]
                desc = [f"Week {n}" + (" (study week)" if study else "")
                        + f" - {_type_name(kind)} {b.get('section') or ''}"
                        .rstrip()]
                if day["status"] == "swap":
                    c = comp_for.get(day["date"])
                    desc.append(
                        f"Compensation day: the {DOW_FULL[day['runs']]} "
                        f"timetable runs today"
                        + (f", for {c['event']} {_short(_d(c['date']))}"
                           if c else "")
                        + f". The usual {DOW_FULL[day['dow']]} classes are "
                        f"not held.")
                if kind == "lab":
                    sday, _, sect = b.get("stream", "").partition("-")
                    stream = f"{sday} {sect}".strip()
                    labels = plan_labs.get((n, b.get("section")))
                    if study and not labels:
                        continue        # closed slot: only used when planned
                    uid = f"{tag}-lab-{b.get('stream')}-w{n:02d}"
                    if not have_plan:
                        summary = f"{course} Lab ({stream})"
                    elif labels:
                        summary = f"{course} Lab {' + '.join(labels)} ({stream})"
                        desc.append("Planned: " + ", ".join(labels))
                    else:
                        summary = f"{course} Lab ({stream}) - no lab planned"
                        desc.append("Planned: nothing in this session")
                elif b.get("sid"):
                    uid = f"{tag}-{b['sid']}"
                    summary = f"{course} {_type_name(kind)}"
                    items = plan_lec.get(b["sid"])
                    if have_plan and items is None:
                        unmatched += 1
                    elif have_plan:
                        names = [i["label"] for i in items]
                        summary += ": " + (", ".join(names) if names
                                           else "free")
                        t = b["start"]
                        desc.append("Planned:")
                        for i in items:
                            t1 = _add_min(t, i.get("minutes") or 0)
                            desc.append(f"  {t}-{t1}  {i['label']}")
                            t = t1
                else:   # a section that follows the lead, or an unplanned activity
                    sect = b.get("section") or ""
                    uid = (f"{tag}-{kind}-{sect + '-' if sect else ''}"
                           f"{day['date']}-{b['start'].replace(':', '')}")
                    summary = f"{course} {_type_name(kind)}"
                    if b.get("follow") is not None:
                        k = nth.get((kind, sect), 0)
                        nth[(kind, sect)] = k + 1
                        leads = lead_sids.get((kind, n), [])
                        lead = leads[k] if k < len(leads) else None
                        desc.append(f"Same as section {b['follow']} this week")
                        if have_plan and lead is None:
                            summary += (f" - section {b['follow']} has no "
                                        f"class to follow this week")
                        elif have_plan:
                            items = plan_lec.get(lead) or []
                            names = [i["label"] for i in items]
                            summary += ": " + (", ".join(names) if names
                                               else "free")
                            t = b["start"]
                            desc.append("Planned:")
                            for i in items:
                                t1 = _add_min(t, i.get("minutes") or 0)
                                desc.append(f"  {t}-{t1}  {i['label']}")
                                t = t1
                if b.get("room"):
                    desc.append(f"Room: {b['room']}")
                events.append({
                    "uid": uid, "summary": summary,
                    "start": _local(date, b["start"]),
                    "end": _local(date, b["end"]),
                    "location": where.get(b.get("room"), b.get("room") or ""),
                    "description": "\n".join(desc),
                    "categories": [course, _type_name(kind)],
                })
    return events, unmatched


def calendar_events(cal, weeks):
    """All-day events from the academic calendar: teaching weeks, the Orange
    Book period, holidays, compensated / compensation days, study recess and
    exams. Nothing in here depends on the course."""
    sem = f"S{cal.get('semester', 1)}"
    t0, t1 = _d(cal["teaching_start"]), _d(cal["teaching_end"])
    b0, b1 = _d(cal.get("break_start")), _d(cal.get("break_end"))
    later = [_d(s["end"]) for s in cal.get("sessions", []) if s.get("end")
             and ("study" in s["session"].lower()
                  or "exam" in s["session"].lower())]
    last = max([t1] + [d for d in later if d >= t1])
    events = []

    def add(key, first, final, summary, description=""):
        events.append({"uid": f"unsw-canberra-{key}-{first.isoformat()}",
                       "summary": summary, "all_day": True,
                       "start": first, "end": final + dt.timedelta(days=1),
                       "description": description,
                       "categories": ["UNSW Canberra calendar"]})

    taught = [w for w in weeks if not w.get("break") and not w.get("study")]
    for w in taught:
        mon = _d(w["monday"])
        add("week", mon, mon + dt.timedelta(days=4), f"{sem} Week {w['n']}",
            f"Teaching week {w['n']} of {len(taught)}, Semester "
            f"{cal.get('semester', 1)} {cal['year']}")

    if b0 and b1:
        before = [w["n"] for w in taught if _d(w["monday"]) < b0]
        after = [w["n"] for w in taught if _d(w["monday"]) > b1]
        between = (f"Between teaching weeks {before[-1]} and {after[0]}. "
                   if before and after else "")
        add("orange-book", b0, b1, f"{ORANGE_BOOK} (mid-semester break)",
            f"{between}No classes. On the UNSW academic calendar as the "
            f"mid-semester break, {_short(b0)} - {_short(b1)}.")

    for x in cal.get("compensated", []):
        src, dst = _d(x["date"]), _d(x["comp_date"])
        if not (t0 <= src <= t1 or t0 <= dst <= t1):
            continue                    # another semester's
        sdow = DOW_FULL[DOW[src.weekday()]]
        ddow = DOW_FULL[DOW[dst.weekday()]]
        add("compensated", src, src,
            f"{x['event']} (classes move to {_short(dst)})",
            f"Compensated: the {sdow} classes are held on {_short(dst)} "
            f"instead, at their usual times.")
        add("compensation", dst, dst,
            f"{sdow} timetable (for {x['event']} {_short(src)})",
            f"Compensation day: the {sdow} classes of {_short(src)} "
            f"({x['event']}) are held today. The usual {ddow} classes are "
            f"not held.")

    for x in cal.get("noncompensated", []):
        d = _d(x["date"])
        if not t0 <= d <= last:
            continue
        teaching = (d <= t1 and d.weekday() < 5
                    and not (b0 and b1 and b0 <= d <= b1))
        add("holiday", d, d,
            x["event"] + (" (no classes)" if teaching else ""),
            "Not compensated: classes on this day are not held."
            if teaching else "")

    for s in cal.get("sessions", []):
        name = s["session"]
        if s.get("start") and s.get("end") and (
                "study" in name.lower() or "exam" in name.lower()):
            add("session", _d(s["start"]), _d(s["end"]), name)
    return events


# ---- assembling the file -----------------------------------------------------

def _vevent(ev, stamp):
    lines = ["BEGIN:VEVENT", f"UID:{ev['uid']}@{UID_HOST}", f"DTSTAMP:{stamp}"]
    if ev.get("all_day"):
        lines += [f"DTSTART;VALUE=DATE:{ev['start']:%Y%m%d}",
                  f"DTEND;VALUE=DATE:{ev['end']:%Y%m%d}",
                  "TRANSP:TRANSPARENT"]
    else:
        lines += [f"DTSTART;TZID={TZID}:{ev['start']:%Y%m%dT%H%M%S}",
                  f"DTEND;TZID={TZID}:{ev['end']:%Y%m%dT%H%M%S}",
                  "TRANSP:OPAQUE"]
    lines.append(f"SUMMARY:{_esc(ev['summary'])}")
    if ev.get("location"):
        lines.append(f"LOCATION:{_esc(ev['location'])}")
    if ev.get("description"):
        lines.append(f"DESCRIPTION:{_esc(ev['description'])}")
    if ev.get("categories"):
        lines.append("CATEGORIES:" + ",".join(_esc(c)
                                               for c in ev["categories"]))
    lines.append("END:VEVENT")
    return lines


def build_ics(meta, cal, meetings, weeks, plan=None, now=None):
    """The whole .ics file as text (CRLF line ends).

    Returns (text, info) where info = {"classes", "calendar", "warnings"}."""
    lec, labs, warnings = plan_index(plan, meta)
    use_plan = bool(plan) and not warnings
    classes, unmatched = class_events(meta, weeks, meetings,
                                      lec if use_plan else None,
                                      labs if use_plan else None,
                                      cal.get("compensated", []))
    if unmatched:
        warnings.append(f"{unmatched} content session(s) are not in the plan "
                        f"(was it exported from an older timetable?)")
    general = calendar_events(cal, weeks)
    now = now or dt.datetime.now(dt.timezone.utc)
    stamp = now.astimezone(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    name = f"{meta['course']} {meta['year']} {meta['term']}"
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:{PRODID}",
             "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
             f"X-WR-CALNAME:{_esc(name)}", f"X-WR-TIMEZONE:{TZID}"]
    if meta.get("title"):
        lines.append(f"X-WR-CALDESC:{_esc(meta['course'] + ' ' + meta['title'])}")
    lines += VTIMEZONE
    for ev in sorted(general, key=lambda e: (e["start"], e["uid"])):
        lines += _vevent(ev, stamp)
    for ev in sorted(classes, key=lambda e: (e["start"], e["uid"])):
        lines += _vevent(ev, stamp)
    lines.append("END:VCALENDAR")
    text = "\r\n".join(part for line in lines for part in _fold(line)) + "\r\n"
    return text, {"classes": len(classes), "calendar": len(general),
                  "warnings": warnings, "plan_used": use_plan}
