"""
UNSW Canberra academic calendar -> semester dates.

    html = download_page()                    # Playwright: open the page, save its DOM
    cal = parse_calendar(html, 2027, semester=1)   # BeautifulSoup: read the dates

Downloading and reading are separate so the page can be cached: Playwright is
only needed when the page is actually downloaded.

The page keeps every calendar in the DOM (hidden tabs included), so nothing has
to be clicked. Inside the "UNSW Canberra - Semester dates" accordion
(li[data-hash="sem"]) each year has a tab panel with class "<year>Tab"; in it

  * the "Semester N" table            (teaching period, mid-semester break ...)
  * the "Compensated dates" table     (public holiday / MTD -> compensation day)
  * the "Non-compensated dates" list  (no classes, nothing moved)

Result (all dates ISO strings):

    {"year", "semester", "source",
     "teaching_start", "teaching_end", "break_start", "break_end",
     "sessions":       [{"session", "dates", "start", "end"}],
     "compensated":    [{"event", "date", "comp_date"}],
     "noncompensated": [{"event", "date"}],
     "warnings":       [...]}
"""

import datetime as dt
import re

from bs4 import BeautifulSoup

CAL_URL = ("https://www.unsw.edu.au/student/managing-your-studies/key-dates/"
           "academic-calendar")

USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

MONTHS = {m: i + 1 for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun",
     "jul", "aug", "sep", "oct", "nov", "dec"])}
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday",
            "saturday", "sunday"]

_DAY_MONTH = r"(\d{1,2})\s+([A-Za-z]{3,9})(?:\s+(\d{4}))?"
RANGE_RE = re.compile(_DAY_MONTH + r"\s*[-–—]\s*" + _DAY_MONTH)
WEEKDAY_DATE_RE = re.compile(
    r"(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday),?\s+" + _DAY_MONTH,
    re.IGNORECASE)


class CalendarError(RuntimeError):
    pass


# ---- text -> dates -----------------------------------------------------------

def _date(day, month, year):
    return dt.date(int(year), MONTHS[month[:3].lower()], int(day))


def parse_range(text, year):
    """'22 Feb - 4 Jun' -> (date, date).  A year written in the text wins."""
    m = RANGE_RE.search(text or "")
    if not m:
        return None
    d1, m1, y1, d2, m2, y2 = m.groups()
    y2 = y2 or year
    y1 = y1 or y2
    try:
        return _date(d1, m1, y1), _date(d2, m2, y2)
    except (KeyError, ValueError):
        return None


def parse_weekday_date(text, year, warnings=None):
    """First 'Monday, 29 March' in the text -> date. Warns if the weekday name
    doesn't agree with the calendar (a sign we're reading the wrong year)."""
    m = WEEKDAY_DATE_RE.search(text or "")
    if not m:
        return None
    wd, d, mon, y = m.groups()
    try:
        date = _date(d, mon, y or year)
    except (KeyError, ValueError):
        return None
    if warnings is not None and WEEKDAYS[date.weekday()] != wd.lower():
        warnings.append(f"'{m.group(0)}' is a {date:%A} in {date.year}")
    return date


def interpret(raw, year, semester=1):
    """Turn the raw strings from extract() into dated records."""
    if not raw or raw.get("error"):
        raise CalendarError((raw or {}).get("error", "nothing extracted")
                            + (f" (years on page: {raw.get('years')})"
                               if raw and raw.get("years") else ""))
    warnings = []
    out = {"year": year, "semester": semester, "sessions": [],
           "compensated": [], "noncompensated": [], "warnings": warnings}

    want = f"semester {semester}"
    for row in raw.get("sessions", []):
        if not row.get("section", "").lower().startswith(want):
            continue
        rng = parse_range(row["dates"], year)
        rec = {"session": row["session"], "dates": row["dates"],
               "start": rng[0].isoformat() if rng else None,
               "end": rng[1].isoformat() if rng else None}
        out["sessions"].append(rec)
        name = row["session"].lower()
        if rng and "teaching period" in name and "teaching_start" not in out:
            out["teaching_start"], out["teaching_end"] = rec["start"], rec["end"]
        elif rng and "break" in name and "break_start" not in out:
            out["break_start"], out["break_end"] = rec["start"], rec["end"]

    if "teaching_start" not in out:
        raise CalendarError(f"no 'Semester {semester} teaching period' row found")
    out.setdefault("break_start", None)
    out.setdefault("break_end", None)

    for row in raw.get("compensated", []):
        date = parse_weekday_date(row.get("date"), year, warnings)
        comp = parse_weekday_date(row.get("compensation"), year, warnings)
        if date and comp:
            out["compensated"].append({"event": row["event"],
                                       "date": date.isoformat(),
                                       "comp_date": comp.isoformat()})
        else:
            warnings.append(f"could not read compensated row: {row}")

    for text in raw.get("noncompensated", []):
        date = parse_weekday_date(text, year, warnings)
        event = re.split(r"\s+[-–—]\s+", text, maxsplit=1)[0].strip()
        if date:
            out["noncompensated"].append({"event": event,
                                          "date": date.isoformat()})
        else:
            warnings.append(f"could not read non-compensated item: {text!r}")
    return out


# ---- page -> raw strings ------------------------------------------------------

def _clean(text):
    return re.sub(r"\s+", " ", (text or "").replace("\u00a0", " ")).strip()


def extract(html, year):
    """Pull the raw table / list strings for `year` out of the page."""
    soup = BeautifulSoup(html, "html.parser")
    cls = f"{year}Tab"
    panel = soup.select_one(f'li[data-hash="sem"] [class~="{cls}"]')
    if panel is None:                 # accordion renamed: find it by content
        panel = next((p for p in soup.select(f'[class~="{cls}"]')
                      if re.search(r"Semester 1 teaching period",
                                   p.get_text(), re.I)), None)
    if panel is None:
        years = sorted({m.group(1)
                        for p in soup.select("[role=tabpanel]")
                        for c in (p.get("class") or [])
                        for m in [re.fullmatch(r"(\d{4})Tab", c)] if m})
        return {"error": f"no {cls} panel on the page", "years": years}

    out = {"sessions": [], "compensated": [], "noncompensated": []}
    heading = ""
    for el in panel.select("h3, table"):
        if el.name == "h3":
            heading = _clean(el.get_text())
            continue
        rows = [[_clean(c.get_text()) for c in tr.find_all(["th", "td"])]
                for tr in el.find_all("tr")]
        rows = [r for r in rows if r]
        if not rows:
            continue
        head = [h.lower() for h in rows[0]]
        if "compensation day" in head:
            for r in rows[1:]:
                if len(r) >= 3:
                    out["compensated"].append(
                        {"event": r[0], "date": r[1], "compensation": r[2]})
        elif head[0] == "session":
            for r in rows[1:]:
                if len(r) >= 2:
                    out["sessions"].append(
                        {"section": heading, "session": r[0], "dates": r[1]})
    for li in panel.select("li.accordion-list-item"):
        button = li.find("button")
        if not button or not re.search(r"non-compensated",
                                       button.get_text(), re.I):
            continue
        for item in li.select(
                ".accordion-content ul:not(.table-listing-list) > li"):
            out["noncompensated"].append(_clean(item.get_text()))
    return out


def parse_calendar(html, year, semester=1, url=CAL_URL):
    """Read the UNSW Canberra semester dates for `year` from the page."""
    out = interpret(extract(html, year), year, semester)
    out["source"] = url
    return out


# ---- Playwright --------------------------------------------------------------

def download_page(url=CAL_URL, headless=True, timeout_ms=45000):
    """Open the academic calendar page with Playwright and return its DOM as
    HTML (the calendars are filled in by the time the tables are attached)."""
    try:
        from playwright.sync_api import sync_playwright   # imported lazily
    except ImportError as exc:
        raise RuntimeError(
            "Playwright is not installed. Run:  pip install playwright  "
            "and then:  playwright install chromium") from exc

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        try:
            page = browser.new_page(user_agent=USER_AGENT, locale="en-AU")
            page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
            page.wait_for_selector("[role=tabpanel] table", state="attached",
                                   timeout=timeout_ms)
            return page.content()
        finally:
            browser.close()


def scrape_calendar(year, semester=1, url=CAL_URL, headless=True,
                    timeout_ms=45000):
    """Download and read in one go (no caching)."""
    html = download_page(url, headless=headless, timeout_ms=timeout_ms)
    return parse_calendar(html, year, semester, url=url)
