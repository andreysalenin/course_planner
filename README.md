# Course planner (UNSW Canberra)

A planner for laying out a semester of a UNSW Canberra (ADFA) course: which
lecture, tutorial, test and lab goes into which class, on a grid of the real
teaching weeks. Holidays, compensation days, the mid-semester break and the
study week come from the UNSW academic calendar, so the grid shows only the
classes that will actually run.

**Use it in the browser:** https://andreysalenin.github.io/course_planner/

The page is one self-contained HTML file. It needs no server, sends nothing
anywhere, and keeps plans in the browser (export a plan as .json to move it
to another browser or another person).

## Bringing a course's timetable in

timetable.unsw.edu.au does not let other web pages read it, so the page
cannot fetch it. In the page, enter the course code and year, then:

1. open the course's timetable page (the page gives the link),
2. select everything there (Ctrl+A) and copy it (Ctrl+C),
3. paste it into the planner (Ctrl+V).

A saved timetable page (.html) can be dropped onto the planner instead. With
the Python helper running (`python main.py --serve`) the page fetches it for
you.

## What it does

- **Design**: units with lectures (and tutorials), reviews, Gs, Qs, class
  tests, take-home tests, your own assessment kinds, labs, titles and
  colours.
- **Plan**: drag pieces from the store onto classes. A class's time is
  shared between its pieces on a 5-minute grid; drag a border to change a
  length. Auto-place fills what is left. Labs keep their order in each
  stream. The padlock ties a class's pieces so they move together.
- **Find** a piece by code or title (press `/`), see this week marked
  during the semester, write a note on any class, show titles in the grid.
- **Carry a plan over** from last year: the design and every placement,
  matched by teaching week or in order.
- **Export**: calendar (.ics, with the real dates and rooms), PDF, Excel
  (.xlsx), LaTeX (.tex), a table for Moodle, and the plan itself (.json).

## Running it locally (Python)

```
pip install -r requirements.txt
playwright install chromium            # only for downloading the academic calendar

python main.py                         # course_planner.html, no course in it
python main.py --zeit 3220             # the planner with ZEIT3220 built in
python main.py --zpem 1301             # any UNSW Canberra course (--zbus --zeit --zgen --zhss --zint --zpem)
python main.py --serve                 # the planner plus a helper that fetches timetables
python main.py --zeit 3220 --ics       # a calendar file straight from Python
python main.py --help                  # everything else
```

Downloaded pages are kept in `cache/`. Course profiles (the starting design
for a course) are in `courses.py`.

## Tests

```
python tests/test_scrapers.py          # page readers, schedule builder, cache (offline)
python tests/test_app_browser.py       # the planner in headless Chromium (needs Playwright)
```

## For contributors

`CLAUDE.md` describes how the project fits together and the behaviour that
must not change; `CHANGELOG.md` records every change, newest first. UNSW
timetable pages, and pages built with one inside them, are not committed
(see `.gitignore`).
