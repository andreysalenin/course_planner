# zeit_course_scheduler - rules for working in this folder

Several chats work on this project. None of them remembers the others. The
files on disk and `CHANGELOG.md` are the only shared memory, so:

## Before you change anything

1. Read `CHANGELOG.md`: the "Open items" section first, then the newest entries.
2. Read the files you are about to touch **as they are on disk now**. Another
   chat or the owner may have changed them since anything you were told.
3. If a request conflicts with a rule under "Behaviour that must not regress",
   say so and ask before changing the rule.

## After you change anything

1. Rebuild the pages (`--zeit 3220`, `--zeit 2208`, no `--zeit`, and `--classic`
   for both if you touched `planner_template.html`) and run the tests (see "Commands").
2. Add an entry at the **top** of the history in `CHANGELOG.md`, using the
   template at the top of that file. One entry per piece of work, written for
   someone who has not seen your chat. Never rewrite or delete older entries;
   if an old entry is now wrong, say so in your new entry.
3. Update "Open items" in `CHANGELOG.md`: remove what you finished, add what you
   left unfinished or noticed but did not fix.
4. If you changed how the project is laid out, run or tested, update this file.

## What this is

A generator for an interactive course-schedule planner (UNSW Canberra, ADFA).
Since 2026-12-09 (CHANGELOG entry 17) there is ONE planner page,
`app_template.html`, for every course:

- `python main.py --zeit 3220` downloads (or reads from `cache/`) the course's
  timetable and writes `ZEIT3220_2027_Z1_planner.html` with that course
  loaded and its design from `courses.py`. Any UNSW Canberra course works
  (entries 26, 27): one option per school, `--zbus --zeit --zgen --zhss
  --zint --zpem` + 4 digits, or `--course ZPEM1301` (4 digits alone mean
  ZEIT). In `main.py` the chosen course is `args.course`. One without a profile starts
  with an empty design; one without a timetable page, or whose page has no
  class times yet, is an error.
- `python main.py` (no `--zeit`) writes `course_planner.html`: the same page
  with no course in it; the owner, or anyone it is sent to, picks one there.
- `python main.py --serve` serves that page with a helper that fetches
  timetables.

The academic calendar is built into every page. The owner plans the semester
in the page (drag and drop from the store) and exports .ics / JSON from it.

The **classic** per-course planner (`planner_template.html`) is kept behind
`--classic` and writes `<COURSE>_<YEAR>_<TERM>_classic.html`. Since entry 18
the new page does everything it did, in general form (see "The planner page:
behaviour that must not regress").

`--zeit 3220 --ics` writes a calendar file from Python instead of a page.

## Files

| Path | What it is |
|---|---|
| `main.py` | Command line (`--zeit`, `--serve`, `--ics`, `--classic`) and the Python schedule engine (`build_schedule`), used by `--ics`, `--classic` and the console report. |
| `ics_export.py` | `--ics`: the classes as they really run, plus all-day calendar events (weeks, Orange Book period, holidays, compensation days, study recess, exams), as one .ics file. |
| `course_app.py` | Builds the planner page (calendar, presets, and with `--zeit` the course's timetable page built in) and runs the `--serve` helper. |
| `app_template.html` | **The planner** (what `main.py` writes by default): CSS + JS in one file. Placeholder `__APP_DATA__`. Has its own JS ports of the timetable reader, `build_schedule` and the .ics writer. |
| `courses.py` | **Course profiles** (units, reviews, Gs, labs, flags). The file to edit for course content. |
| `unsw_timetable.py` | Downloads (requests) and reads (BeautifulSoup) a timetable.unsw.edu.au course page. |
| `unsw_calendar.py` | Downloads (Playwright) and reads (BeautifulSoup) the UNSW academic calendar page. |
| `page_cache.py` | On-disk cache of downloaded pages. |
| `planner_template.html` | The classic per-course planner (`--classic` only): CSS + JS in one file. Placeholders `__PLANNER_TITLE__` and `__PLANNER_DATA__`. |
| `tests/test_scrapers.py` | Offline tests: page readers, schedule builder, cache. Fixtures beside it (`fixture_timetable_multi.html`: a hand-built page with ZPEM1301's class list, for other schools and repeated sections). |
| `cache/` | Pages downloaded on the owner's machine, plus `index.json`. |
| `<COURSE>_<YEAR>_<TERM>_planner.html` | **Generated output** of `--zeit`: the planner with that course. Never edit by hand. |
| `<COURSE>_<YEAR>_<TERM>_classic.html` | **Generated output** of `--classic`. |
| `<COURSE>_<YEAR>_<TERM>.ics` | **Generated output** of `--ics`. Overwritten on every `--ics` run. |
| `course_planner.html` | **Generated output** of `main.py` with no `--zeit` (and of `--serve`). Never edit by hand. |
| `tests/test_app_browser.py` | Browser test of the generic planner (Playwright; skipped without it). Compares its sessions and .ics with the Python side. |
| `README.md` | For visitors to the public repo: what it is, the Pages link, how to use it, commands. Keep it in step when a big feature lands. |

## GitHub

Public repo https://github.com/andreysalenin/course_planner (branch `main`).
`.gitignore` says what stays out: generated pages except
`course_planner.html`, every downloaded page except
`cache/academic_calendar.html` (+ an `index.json` for it), local tools. Do not
push UNSW timetable pages or pages that embed them (the ZEIT pages do). This
folder was not a git checkout when the repo was made (entry 24).
GitHub Pages is on: https://andreysalenin.github.io/course_planner/ (the
root `index.html` forwards to `course_planner.html`, entry 25). Pages
publishes whatever `course_planner.html` is on `main`, so push it after
rebuilding.

## Commands

```
python main.py                   # the planner, no course (course_planner.html)
python main.py --zeit 3220       # the planner with ZEIT3220 (its design from courses.py)
python main.py --zeit 2208       # ... ZEIT2208; any code works (--zeit 1234)
python main.py --zpem 1301       # any UNSW Canberra course: --zbus --zeit --zgen --zhss --zint --zpem
python main.py --course ZPEM1301 # the same with the whole code
python main.py --zeit 3220 --sem 2 --year 2028   # another semester / year
python main.py --zeit 3220 --plan plan.json      # start from a plan exported from the planner
python main.py --serve           # the planner + helper on http://127.0.0.1:8765
python main.py --zeit 3220 --ics # calendar file from Python instead of a page
python main.py --zeit 3220 --classic             # the classic per-course planner
python main.py --force           # download again (or: --force timetable | calendar)
python main.py --offline         # never download; fail if a page is not cached
python main.py --no-open         # do not open the browser afterwards
python tests/test_app_browser.py # the planner in headless Chromium (needs Playwright)
python tests/test_scrapers.py    # offline tests (Playwright part is skipped if not installed)
```
(`--zeit3220` / `--zeit2208`, the old spellings, still work. `--plan` with a
plan from the classic page needs `--classic`.)

First-time setup: `pip install -r requirements.txt`, then `playwright install chromium`.

## Where code runs (as observed on 2026-12-08)

- The UNSW sites could **not** be reached from Claude's cloud workspace or from
  the shell Claude gets on the owner's computer. Only the owner's own Python
  (Windows, PyCharm venv) downloads pages. Do not claim a live download works
  unless the owner ran it; check `cache/index.json` for what was really fetched.
- In the shell on the owner's computer (a Linux VM with this folder mounted)
  there was Python 3.10 with `requests` and `bs4` but no Playwright. Rebuild
  there with `PYTHONDONTWRITEBYTECODE=1 python3 main.py --offline --no-open`
  plus `--zeit 3220`, `--zeit 2208` (and `--classic`, `--ics` as needed).
  That uses the owner's real cache.
- Never put made-up or reconstructed pages into `cache/`. Test fixtures live in
  `tests/`.
- Do not delete anything in this folder without asking the owner.

## How it fits together

1. `page_cache.get()` returns the saved page, or downloads it when missing or
   `--force`. A download is saved only after the reader accepts it.
2. `main.build_schedule()` applies the calendar to the weekly timetable:
   - non-compensated holiday / Military Training Day: classes that day are **lost**;
   - compensated day: its classes are **moved** to the compensation day, and the
     classes normally held on the compensation day are **lost**;
   - mid-semester break weeks are skipped; teaching weeks are numbered from 1
     (13 of them in 2027 Semester 1);
   - optional study week (week 14) carries lab slots only.
3. `main.build_content()` turns the course profile into the `content` block.
4. The template receives one JSON object: `meta, calendar, meetings, weeks,
   lectures, labs, content, plan`. (`lectures` means "content sessions": lectures
   and, for ZEIT2208, tutorials. Same for `LEC`, the `'lec'` track and `lecBox`
   in the template.)

Inside the template, the plan is one `state` object: `settings`, `items`
(each with `track`, `kind`, `label`, optional `pin`, `parked`, `min`, `group`,
`host`), and `ses` (per-session overrides: `cap`, `g`, `gmin`). `layout(state)`
places every item; `paint()` redraws from scratch; every edit goes through
`commit()` (undo history + save to the browser's localStorage under
`planner:<course>:<year>:<term>`).

Tracks: `lec` (content sessions), one `lab:<Day>-<Section>` per lab stream,
`asst` (one cell per week). Session ids: `lec-YYYY-MM-DD-HHMM`,
`tut-YYYY-MM-DD-HHMM`, `lab-<Day>-<Section>-wNN`, `asst-wNN`.

## The generic planner (`app_template.html`: every page main.py writes by default)

- **Getting the timetable without Python.** timetable.unsw.edu.au sends no
  CORS header, so no web page can fetch it (checked 2026-12-09 from the
  owner's machine; the public CORS proxies tried that day were dead or wanted
  an account key: do not build on them). `course_planner.html` therefore works
  on its own: Open shows three steps (open the course's timetable page,
  Ctrl+A Ctrl+C there, Ctrl+V back in the planner). The paste carries
  `text/html` and `text/plain`; the plain text (tab between cells, a line per
  row) is turned back into table rows by `textToHtml`, so one reader handles
  both. The course and year are taken from the pasted page itself. A saved
  page can also be dropped. The file can be sent to anyone.
- **The helper is optional.** `--serve` serves the page on 127.0.0.1:8765 and
  its `/timetable?course=&year=` fetches through `page_cache` (same `cache/`
  files as the command line). The page calls it only when the helper is the
  one serving it; a page opened from disk never probes localhost (browsers may
  ask about local network access).
- **A page built for a course** (`--zeit`): `APP.initial` holds the course
  and its timetable page; the page reads it with the same JS reader as a
  paste. On load it opens that course: the plan saved in this browser if
  there is one, else `APP.plan` (`--plan`, used once per export stamp), else
  the preset design. The built-in timetable always replaces the saved one.
- **Layout** (structure borrowed from the owner's F1 postmortem page; the
  planner keeps its own colours): the title is the course switcher (its
  pop-over holds the course form and Recent; while nothing is open the same
  form sits on the welcome page -- one `#courseform`, moved by
  `placeCourseForm`). The grey line under it is the status. ONE toolbar row
  that never wraps: Design (the only coloured control), Auto-place, undo/redo,
  then icons:
  help, import (`#btnImport`, always enabled, entry 36), export/import,
  light/dark, settings (timetable again, Clear plan,
  Clear everything -- two clicks, removes every `coursePlanner:*` key but
  `coursePlanner:dark` (entry 29) -- sources).
  During the semester this week (`.wkc.now`) and today (`.day.today`)
  are marked and `#btnToday` scrolls there (entry 47).
  The store has an All / Left toggle, a find box (`#storeFind`, "/";
  narrows the store, dims the rest of the grid, entry 48) and folding
  sections; lecture (and
  own-item) titles and unit titles can be typed in it (entry 44,
  `setStoreTitle`); help text lives in
  info marks (`INFO` in the template). Folds, Left, the column tab and dark
  are remembered in localStorage (`coursePlanner:ui`, `coursePlanner:dark`).
- **Grid** (entry 21): columns Wk | one per timetabled lecture/tutorial
  (`runs` weekday + type) | one per lab stream | Assessment | Calendar
  (`gridCols`), the same as the PDF. Every cell has an explicit grid row and
  column. Tabs All | LEC+TUT | LAB (`#viewtabs`, `setView`) fold the other
  kind's columns to 0 width by transitioning `grid-template-columns`
  (320 ms), then `display:none` them (class `gone`); the column gap is a left
  margin on each cell so a folded column leaves none. Sticky heads sit under
  the toolbar and the tab bar (`--barh`, `--tabh`).
  Separate | Sequential (`#ordertabs`, `setOrder`, entry 22): `gridCols`
  sorts the class columns by weekday and start time when Sequential; the PDF
  takes the same order. Each class column has a band behind it (`.colbg`,
  spanning all rows) and an accent class `a-lec` / `a-tut` / `a-lab`
  (colours `--acc-*` at the top of the template's CSS). A class column's
  sticky head is a square opaque box with its rounded face in `::before`
  (z-index -1), so nothing shows through its corners when stuck. Spacing
  lives in CSS variables on `#grid` (entries 33, 38): one unit `--u` (4px),
  set from the outside in. Every line is 1px and every clear gap `--G` =
  `--u` - 1px (between slots, between pieces, round slots inside a band,
  inside a tie's ring), so each nested box sits one `--u` in and its
  corners are one `--u` tighter: band foot `--br` 4u > day bubble `--cr`
  3u > ring and untied piece ends `--r2` 2u > tied piece ends `--r1` 1u;
  the top of a column `--rt` 2u. Plain `border-radius` (entry 41: custom
  clip-path corners, entries 39-40, rendered unevenly at Windows display
  scaling). Pieces are rounded only at a session's ends (`e-l` / `e-r`);
  where two meet the corners are square. Every day bubble has one
  height (`--dayh`: date line + gap + `--trk`); nothing may make it or a
  week row taller (reasons take the pieces' place, warnings go on the
  date line, two meetings sit side by side). Titles (entry 42,
  `#btnTitles` in the tab bar, `UI.titles`: none / abbr / full) put each
  piece's code top left and its title (`.ti`, kinds in `TITLED`) under it;
  with titles on, `--trk` is one u more, and full titles add whole 3u
  lines (`fitTitles` measures, sets `--tlines`). Switching glides
  (entry 43): `--trk` is a registered `@property` with a transition, and
  `switchTitles` slides the text (FLIP against the day bubble). A lecture
  and its tutorial side by side (`oneTopic`: U1L1 + U1T1) read as one cell
  with titles on (`lk-a` / `lk-b`, bridge `.bd.lk`, text width `--lkw`).
  A piece's
  label is offset (`--f`, its middle's share of the session) to the
  average of its locked and unlocked centres, so locking (a 220 ms glide,
  `--tt`, `tieGlide`) moves no label. The bands end in a 1px
  foot row one gap below the last week, where `.gfoot` draws the line under
  the columns without a band (mirroring the heads' bottom border).
  `tests/test_app_browser.py` measures this.
  A day bubble (`.day`, `cellHtml`) holds, per meeting, a date line (`.dn`:
  date, what is special about the day, the lock; LEC / TUT / LAB top right
  on the first line, struck through in a bubble whose class is not held)
  and the meeting's pieces (`.ses` > `.track`, no frame
  or head line of their own since entry 37). Time and room are in the column
  head (`colFirst`) and the tooltip; a meeting that differs shows its own.
- **Built-in calendar**: every year / semester panel on
  `cache/academic_calendar.html` (2026 and 2027, S1 and S2 today), read at
  build time. A new year needs `--force calendar` then `--app`/`--serve`.
- **Presets**: a course with a profile in `courses.py` starts with its units,
  reviews, Gs, labs and INTRO/CLOSE/extras (`course_app.presets()`). Profile
  rules the generic page does not model (same-day groups, the Unit 2 switch,
  Gs opening days, assessment weeks) are not carried over.
- **Tutorials** (entry 19): a number per unit (`U<n>T<k>`) or one list (`T<k>`);
  `U<n>T<k>` / `T<k>` takes lecture `k`'s title unless given its own
  (`tutTitles` / `flatTut.titles`, entries 44-45; item `tutOwn`);
  a number can be skipped (`tutSkip` / `flatTut.skip`): the count stays and the
  numbers after it move up, so tutorial numbers can follow lecture numbers or
  weeks past a lost day. With tutorials declared, tutorial sessions carry
  content and Auto-place keeps lectures and tutorials in their own sessions.
- **Model** (rules: see "The planner page: behaviour that must not regress"): the design (Design... dialog) makes the items: U<n>L<k> or
  L<k>, reviews, CT<n>, THT<n>, G<n>, Q<n>, custom items, and one copy of
  each lab per lab stream (`LB<i>@<Day>-<Section>`). `place[id] = {sid, i,
  min}` says where an item sits; a session's pieces share its minutes on a
  5-minute grid (fixed kinds take their length; a length set by dragging a
  border is kept). THTs go in a week's Assessment cell; labs in their own
  stream's lab sessions or any lecture/tutorial session (suffix M T W R F).
  **Repeated sections** (entry 26): a content activity taught in more than
  one section (8 tutorial sections, say) is one class repeated. Only its
  lead section has sessions (`leadSections` / `main.lead_sections`: the
  section that meets first in the week, or `design.lead[activity]`); the
  others are blocks with `follow` (JS: `sched.extra`), which the .ics gives
  the lead's plan of that week (k-th meeting of the week to the k-th).
  Classes nobody plans (OTH, unticked kinds) are in `sched.extra` too and in
  the .ics. Labs are not affected: their sections stay streams. Activity
  kinds: lecture, tutorial, lab, seminar, workshop, other
  (`classify` / `classify_activity`, keep the two the same).
  A course without a preset starts flat: L1-L11, and T1-T11 when its
  timetable has tutorials (entry 28; `defaultDesign` + `useTimetable`).
  Design... lists lost lectures, tutorials and labs (`lostDays`); a week-1
  lab before the first lecture/tutorial is "possibly lost" (`earlyLabs`).
  **Assessment kinds** (entry 35, `design.akinds`: id K<n>, name, label,
  count, where week | class | lab, min, colour): week kinds are items of kind
  `tht` (Assessment column), class kinds of kind `ct`, both with `ak`; lab
  kinds are a copy per stream, kind `labx` (own stream's lab sessions), but
  a running-order name matching one (`akOfLab`: DEMO1) stays a chained `lab`
  item (`LB<i>@<stream>`) carrying `ak`. `normaliseDesign` turns DEMO<n> in
  an older design's running order into a "Lab demonstrations" kind.
  `design.paint` (entry 23) gives one piece its own colour or gradient
  (`'#rrggbb'` or `'grad:<name>'`, names in `GRADS`); it wins over the
  unit / kind colour. Exports use `it.colour` (a gradient's middle colour).
- Session ids and .ics UIDs are the same as the command line's, and the .ics
  calendar events are word for word the same. `tests/test_app_browser.py`
  checks this; keep it passing.
- **Carry a plan over** (entry 50, `#mCarry`, `carryPlan`): another year's
  or semester's plan (saved in this browser or a .json) replaces this
  one's design and placements, each class matched by `sessionKeys` (by
  teaching week or in order; lab streams by their place in the week). Needs
  the old plan's calendar to be built into the page.
- Plans are saved in the browser's localStorage per page origin, so the page
  from disk and the page from the helper keep separate plans. JSON export /
  import moves a plan between them.

## The .ics file (`--ics`)

- Built from the same `build_schedule()` output as the planner, so classes are
  on the days they really run (lost / moved / swapped as above). Times are
  local Canberra time, `TZID:Australia/Sydney`, with a VTIMEZONE in the file.
- The mid-semester break on the UNSW calendar is the **Orange Book period**
  (between teaching weeks 6 and 7 in 2027 S1). It is one all-day event; no
  classes fall in it.
- All-day calendar events (weeks, Orange Book, holidays, compensated and
  compensation days, study recess, exams) do not depend on the course: same
  text and UIDs in every course's file. Keep it that way.
- Class UIDs are `<COURSE>-<YEAR>-<TERM>-<session id>` (labs:
  `...-lab-<Day>-<Section>-wNN`), so they stay the same between runs.
- Without `--plan` a class event names only the class. With a plan exported
  from the planner (its `schedule` block) it names the content and gives the
  time of each piece. Study-week lab slots appear only when the plan uses them.
  The .ics side never re-computes the layout: the planner's `resolve()` is the
  only source of what a session holds.

## The planner page: behaviour that must not regress

- A content session is used in full; its pieces share it on a 5-minute grid:
  a length set by dragging a border is kept, a group member's length (or
  "rest") next, then the kind's length (G, Q, class test, items with a
  length), and everything else shares what is left.
- **Positions.** Gs, Qs and other items have a position: opens the session,
  closes it, or anywhere. Wherever one is dropped, the session's order is
  openers, then the rest in the order dropped, then closers (`orderSession`).
- **Groups** (Design..., made from items the design defines): always one
  session, in their order, moving and leaving together (drag, double-click, x,
  drag to the store). A group cannot be split by a drop. Auto-place: "with the
  lectures" (a group with a lecture or review fills one session in course
  order), first or last session (one without lectures keeps that session to
  itself).
- **Labs keep their order** in each stream, wherever they are (lab sessions or
  lecture/tutorial sessions): a drop before an earlier lab is refused (and
  says so); a lab moved later pushes the chain along slot by slot, one moved
  earlier pulls it up; what finds no slot goes back to the store. "Keep
  streams in step" (default on): Auto-place and the chain use only weeks in
  which every stream has a lab (the classic "miss").
- **Ties** (entry 30): the padlock on a session (hover; `toggleTie`) ties its
  non-lab pieces (`S.ties`, lists of ids). Since entry 37 it sits on the
  meeting's date line (`lockHtml`), and a tied session's track draws the
  ring on its own box (`--ring`) with the pieces one `--u` inside it. `unitOf(id)` gives the tie first,
  then the design group, so a tie moves, leaves (x, double-click, store)
  and is checked by `canPlace` as one; leaving for the store ends it.
  The tab bar's Global lock button (`#btnGlock`, entries 32, 34: ? as they
  were -> blue locked -> black unlocked -> ?; `setAllTies`) sets every
  slot's ties at once; `S.tiesBefore` keeps the hand-set
  ties to go back to (`S.tieMode`). The tab bar has its own top padding
  and the stage none, so it sits where it sticks and never moves.
- **Notes** (entry 49): `S.notes[sid] = {t, pub}` (optional; absent in older
  plans). A pencil on a meeting's date line (`notePen`) opens `#notepop`;
  the note shows on the date line (`noteHtml`, cut to fit), goes into the
  .ics description and, only when `pub`, into the Moodle table.
- Auto-place: first/last anchors, then lectures/reviews/groups in course order
  (N per session), items "after the lectures", spread Gs/Qs (one per session,
  evenly, not in a kept session), then labs. It never moves what is placed.
- The ZEIT3220 / ZEIT2208 presets reproduce the classic default plans
  (checked in `tests/test_app_browser.py`: INTRO first, Gs opening days, last
  day G11 + G12 (rest) + CLOSE, U5L7 + U5L8 + REVIEW 5 at 30/30/50; R_n + G_n).
- Exports: .ics (same UIDs as `ics_export.py`), PDF (one A4 landscape page,
  written by the page itself: `buildPdf`, standard Helvetica fonts with
  their metrics in `PDF_W`, nothing embedded), .xlsx (the classic writer:
  semester grid split by minutes + a list of pieces), .tex, .json, and an
  HTML table for Moodle (`buildHtmlTable`: inline styles + Moodle's
  `generaltable` class only; copied as text/html through a copy event, not
  a selection, so the page's own styles stay out; or saved as .html).
- One self-contained file: no CDN, no external assets.

## Behaviour that must not regress (classic planner, `--classic`)


- A content session is used in full (110 min). The 10-minute break is only a
  band drawn through the middle, behind a toggle.
- Unpinned content flows in order through the free slots; dragging pins an
  item and everything unpinned re-flows around it, live during the drag.
- Lengths: G / INTRO / CLOSE have toolbar lengths (20 min default); a length
  set by dragging a border is kept; everything else shares the rest; all on a
  5-minute grid.
- ZEIT3220: Gs open lecture days; the "Number of Gs" stepper sets the total; the
  last lecture day always has 2 Gs and CLOSE, and the last G takes the balance.
  U5L7 + U5L8 + REVIEW 5 always share one day (30 + 30 + 50) and move together.
  Unit 2 switch: "3 in one day" or "2 per day + Review 2".
- ZEIT2208: one lecture per session over lecture AND tutorial sessions, each
  labelled LEC / TUT. A G follows its unit's review in the same session and
  moves with it.
- Labs: each stream is its own chain and the order of the labs within a stream
  is never broken. Dragging shifts the chain; a drop that would break the order
  is refused. Streams are independent of each other. A session starts as "miss"
  when another stream has no class that week.
- Any lab may be dropped into a LEC / TUT session (but only into its own
  stream's lab sessions, never another stream's). There it shows the stream
  suffix (3C-T, DEMO3-F) and takes an equal share of one slot, so both streams'
  copies fit side by side. The suffix is the owner's one-letter weekday code:
  M T W R F, with **R for Thursday** (`DAY_LETTER` in the template). It still belongs to its chain: one that lands before
  the lab preceding it is listed under things to check.
- A drop on a place the dragged thing may not go does nothing.
- The planner is one self-contained file: no CDN, no external assets. The XLSX
  writer is hand-rolled in the template for that reason.

## Things that will bite you

- **Content fingerprint.** `content.hash` decides whether a plan saved in the
  browser still belongs to this configuration; when it changes, the owner's
  saved plan is set aside. `main._FINGERPRINT_KEYS` keeps it stable when new
  profile options are added. Do not change the hash for an existing course
  unless its content really changed, and say so in the changelog when you do.
- **Saved-plan shape.** If you change what `state` or an item looks like, add a
  migration in `normalise()` in the template (see `migrateLabs`). Older exported
  JSON files must still import.
- **Both courses share one template.** After any template change rebuild and
  check both.
- **Drop targets are found by geometry** (`hit()`), not by the element under
  the pointer, because chips are mid-animation while the preview re-flows.
- **Console output must stay ASCII** (Windows console); files are UTF-8.
- **Generated HTML is overwritten** on every run.

## Testing a template change

For the generic planner see `tests/test_app_browser.py`. For the per-course
template there is no automated browser test in the repo. So far every template change
was checked with a throwaway Playwright script: build both courses, open the
generated HTML in headless Chromium via `file://`, fail on any console or page
error, perform the changed interaction with real mouse moves, then read
`planner.resolve()` / `planner.state` (exposed on `window.planner`) to confirm
the result, and download the three exports (open the XLSX with openpyxl).
When driving drags in a script, wait about 400 ms after an undo or drop before
measuring chip positions: they animate.
