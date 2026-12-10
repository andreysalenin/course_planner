"""
UNSW public timetable fetcher (re-implemented from the weekly-calendar script).

    html = fetch_page(url)                               # download
    parse_course(html, "ZEIT3220", 2027, term="Z1")      # read
    fetch_course("ZEIT3220", 2027, term="Z1")            # both, no caching

parse_course and fetch_course return {"course", "title", "url", "meetings": [...]}.

Each meeting is one row of a class's "Meeting Information" table:

    {"course", "activity_raw", "atype", "day", "start", "end", "location",
     "room", "weeks", "class_nbr", "section", "teaching_period", "term_code"}

`start` / `end` are the nominal hours from the site (15.0 -> 15:00). Use
`period_adjusted()` to turn them into the real ADFA period times.
"""

import re

import requests
from bs4 import BeautifulSoup

URL_TEMPLATE = "https://timetable.unsw.edu.au/{year}/{course}.html"

REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0 (timetable-calendar script; personal use)"
}

DAY_ORDER = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
DAY_FULL = {
    "Mon": "Monday", "Tue": "Tuesday", "Wed": "Wednesday", "Thu": "Thursday",
    "Fri": "Friday", "Sat": "Saturday", "Sun": "Sunday",
}
DAY_LOOKUP = {d.lower(): d for d in DAY_ORDER}
DAY_LOOKUP.update({v.lower(): k for k, v in DAY_FULL.items()})

# UNSW Canberra (ADFA) course codes: one of these school prefixes and 4 digits.
# Their course lists: https://timetable.unsw.edu.au/<year>/<PREFIX>ADFA.html
CANBERRA_SCHOOLS = {
    "ZBUS": "Business",
    "ZEIT": "Engineering and Technology",
    "ZGEN": "University College General Education",
    "ZHSS": "Humanities & Social Sciences",
    "ZINT": "University College (Interdisciplinary)",
    "ZPEM": "Physical, Environmental & Mathematical Sciences",
}
CANBERRA_CODE_RE = re.compile(r"^Z[A-Z]{3}\d{4}$")
SCHOOL_URL = "https://timetable.unsw.edu.au/{year}/{prefix}ADFA.html"

TIME_RANGE_RE = re.compile(r"^\s*(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})\s*$")
TERM_CODE_RE = re.compile(r"^\s*([A-Za-z]{1,2}\d)\b")


# ---- helpers -----------------------------------------------------------------

def classify_activity(activity_raw):
    """Lecture / Tutorial / Laboratory / Seminar / Workshop; anything else
    with class times (ZPEM's "Other" help sessions, say) is "other".
    The planner page's classify() must give the same answers."""
    a = (activity_raw or "").lower()
    if "lecture" in a:
        return "lecture"
    if "tutorial" in a:
        return "tutorial"
    if "lab" in a:            # Laboratory / Lab
        return "lab"
    if "seminar" in a:
        return "seminar"
    if "workshop" in a:
        return "workshop"
    return "other"


def term_code_of(teaching_period):
    """'Z2 - Teaching Period Two - ADFA' -> 'Z2'."""
    if not teaching_period:
        return None
    m = TERM_CODE_RE.match(teaching_period)
    return m.group(1).upper() if m else None


def room_code(location):
    """'B32 LTNorth-Seminar Room SR05 (Z-32-SR05)' -> 'Z-32-SR05'."""
    if not location:
        return ""
    codes = re.findall(r"\(([^()]*)\)", location)
    return codes[-1].strip() if codes else location.strip()


def parse_weeks(weeks):
    """'1-6,7-13' -> {1, 2, ..., 13}.  Empty / unparseable -> None (= all)."""
    out = set()
    for part in re.split(r"[,\s]+", weeks or ""):
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
        if not m:
            continue
        a = int(m.group(1))
        b = int(m.group(2) or a)
        out.update(range(a, b + 1))
    return out or None


def period_adjusted(start, end):
    """Map a nominal hour block to real ADFA period times.
    Morning (start < noon): :00 -> :50.  Afternoon (start >= noon): :10 -> :00."""
    ten = 10 / 60.0
    if start < 12:
        return start, end - ten          # ends at :50
    return start + ten, end              # starts at :10


def fmt_time(h):
    total = int(round(h * 60))
    return f"{total // 60}:{total % 60:02d}"


# ---- scraping ----------------------------------------------------------------

def fetch_page(url):
    resp = requests.get(url, headers=REQUEST_HEADERS, timeout=30)
    resp.raise_for_status()
    return resp.text


def _cells(row):
    """Text of each cell in a table row, whitespace-collapsed."""
    out = []
    for c in row.find_all(["td", "th"], recursive=False):
        out.append(re.sub(r"\s+", " ", c.get_text(" ", strip=True)).strip())
    if not out:  # some rows nest cells one level deeper
        for c in row.find_all(["td", "th"]):
            out.append(re.sub(r"\s+", " ", c.get_text(" ", strip=True)).strip())
    return out


def _value_after(cells, label):
    """Return the cell immediately following the first cell equal to `label`."""
    for i, c in enumerate(cells):
        if c.strip().lower() == label.lower() and i + 1 < len(cells):
            return cells[i + 1].strip()
    return None


def parse_course_title(soup, course_code):
    """'ZEIT3220 Engineering Electromagnetics' -> 'Engineering Electromagnetics'."""
    pat = re.compile(r"^\s*" + re.escape(course_code) + r"\s+(.+?)\s*$")
    for node in soup.find_all(string=pat):
        m = pat.match(str(node))
        if m and len(m.group(1)) < 120:
            return m.group(1)
    return ""


def parse_meetings(html, course_code):
    """
    Walk every table row in document order, tracking the current class's
    Activity / Section / Teaching Period from the detail-record headers, and
    emit one meeting per row of the form  Day | Time | Location | Weeks | ...
    """
    soup = BeautifulSoup(html, "html.parser")
    current_activity = None
    current_tp = None
    current_class = None
    current_section = None
    meetings = []
    seen = set()

    for row in soup.find_all("tr"):
        cells = _cells(row)
        if not cells:
            continue

        # --- detail-record header rows update the current context ---
        if any(c.strip().lower() == "class nbr" for c in cells):
            current_class = _value_after(cells, "Class Nbr")
            current_section = _value_after(cells, "Section")
            current_activity = None          # reset for the new block
            tp = _value_after(cells, "Teaching Period")
            if tp:
                current_tp = tp

        act = _value_after(cells, "Activity")
        # Guard against the summary table's header row ("Activity | Period | ...")
        if act and act.strip().lower() != "period":
            current_activity = act

        tp = _value_after(cells, "Teaching Period")
        if tp:
            current_tp = tp

        # --- meeting rows: cell0 = weekday, cell1 = "HH:MM - HH:MM" ---
        if len(cells) >= 2:
            day_key = cells[0].strip().lower()
            m = TIME_RANGE_RE.match(cells[1])
            if day_key in DAY_LOOKUP and m:
                day = DAY_LOOKUP[day_key]
                start = int(m.group(1)) + int(m.group(2)) / 60.0
                end = int(m.group(3)) + int(m.group(4)) / 60.0
                if end <= start:
                    continue
                location = cells[2] if len(cells) >= 3 else ""
                weeks = cells[3] if len(cells) >= 4 else ""

                key = (course_code, current_activity, day, start, end,
                       location, weeks, current_class)
                if key in seen:
                    continue
                seen.add(key)

                meetings.append({
                    "course": course_code,
                    "activity_raw": current_activity or "Unknown",
                    "atype": classify_activity(current_activity),
                    "day": day,
                    "start": start,
                    "end": end,
                    "location": location,
                    "room": room_code(location),
                    "weeks": weeks,
                    "class_nbr": current_class,
                    "section": current_section,
                    "teaching_period": current_tp,
                    "term_code": term_code_of(current_tp),
                })

    return meetings, parse_course_title(soup, course_code)


def parse_course(html, course, year, term=None):
    """Read one downloaded course page.
    Returns {"course", "title", "url", "meetings"}; `term` (e.g. "Z1") keeps
    only that teaching period."""
    meetings, title = parse_meetings(html, course)
    if term:
        tf = term.strip().lower()
        meetings = [m for m in meetings
                    if (m.get("term_code") or "").lower() == tf
                    or tf in (m.get("teaching_period") or "").lower()]
    return {"course": course, "title": title,
            "url": URL_TEMPLATE.format(year=year, course=course),
            "meetings": meetings}


def fetch_course(course, year, term=None):
    """Download and read one course page (no caching)."""
    html = fetch_page(URL_TEMPLATE.format(year=year, course=course))
    return parse_course(html, course, year, term)
