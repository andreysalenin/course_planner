# Changelog

Shared memory for everyone (and every chat) working on this folder.
Read `CLAUDE.md` for the rules. Newest entry first.

**Entry template** - copy, fill in, put it directly under "History":

```
### YYYY-MM-DD - short title
- **Changed:** what, and in which files.
- **Behaviour:** what the owner will notice in the planner or on the command line.
- **Saved plans / exports:** affected or not; any migration added.
- **Checked:** what was actually run, and what was not.
```

---

## Open items

Remove a line when it is done; add what you leave unfinished.

### Waiting on the owner

- What "G" and "CEA" stand for (they are treated as: a short piece that takes no
  lecture slot; a whole-day item).
- ZEIT3220 assessment weeks (tht1 wk 3, lab1 wk 6, tht3 wk 7, tht4 wk 10,
  lab2 wk 13) were copied from the 2026 sheet and not confirmed for 2027.
- ZEIT2208: no G after the Unit 4 review by default (as in 2026); the stepper
  goes up to 4.
- ZEIT2208 labs do not fit by default: each stream starts with 3C and DEMO3
  unplaced. How to resolve it (open "miss" sessions, week 14, a LEC/TUT slot) is
  the owner's call in the planner.
- TeX export is a first pass; the owner said "we'll get to this one later".
- "Orange Book period" in the .ics is taken to be the calendar's
  mid-semester break (3-18 Apr 2027). Confirm, and say if it should also be
  named that in the planner.
- Generic planner: what "Q" stands for. Qs are treated like Gs (short
  numbered pieces, 10 min by default).
- Generic planner: take-home tests are week markers (Assessment cell, an
  all-day .ics event over the week), not due dates. Say if they need a day.
- Generic planner presets leave out ZEIT3220's same-day group, Unit 2 switch,
  Gs-open-the-day rule and the assessment weeks (tht1, lab1, tht3 ...). THT
  count starts at 0.
- `--classic` and `planner_template.html` are now redundant with the planner
  page; removing them needs the owner's OK.
- .ics: no SEQUENCE / update handling. Re-importing a regenerated file may be
  skipped or duplicated depending on the calendar app; deleting the old
  import first is the safe way.

- Generic planner: only lectures (and custom items) can have their own
  colour or gradient (entry 23); reviews, tutorials, Gs and labs have no
  square of their own in Design... yet. "Cell" was read as one lecture's
  piece; colouring a whole session cell in the grid is not built.

- GitHub: this folder is not a git checkout of
  andreysalenin/course_planner, so later changes are not pushed by
  themselves. Either make it one (`git init`, add the remote, `git fetch`,
  `git reset origin/main`: the files already match) or ask Claude to push
  again from its workspace. The repo's `cache/index.json` lists only the
  calendar; the local one lists more pages (both fine).

- The HTML table for Moodle has not been pasted into a real Moodle editor
  yet (entry 27). If Moodle drops the borders, its `generaltable` class
  still draws them in Moodle themes; if it drops something else, say what.

- Week-1 labs before any lecture/tutorial are only flagged (entry 28):
  Auto-place and the lab chain still use them. Say if they should be skipped
  (e.g. start each stream's chain after the first lecture).

- Two meetings of one kind on one weekday share a bubble side by side
  (entry 39); never seen in a real timetable yet (tested with an injected
  meeting).

- Titles (entry 42): in the grid, the Moodle table, the .xlsx list of
  pieces and the .ics (entry 51 corrected "only in the grid"). Not in the
  PDF grid or the .tex. Say if those should carry them too, and whether 6
  lines is the right cap for full ones.
- Lecture + tutorial (entries 43, 44): "the same topic" is read as same unit
  and same number (U1L1 + U1T1): the pair reads as one cell, and the
  tutorial takes the lecture's title unless it has its own (entry 45).
  Say if it should follow something
  else (an explicit link in Design..., say). While a lock glides, a joined
  pair's text width is refreshed only when the glide ends.

- Overnight nice-to-haves (entries 47-50), each its own commit, to keep or
  drop: Today marker, store find box, notes on a class, carry a plan over.
  Notes are not in the PDF / .xlsx / .tex, and the Python `--ics` does not
  know about them. Carry-over needs the old year's calendar in the page
  (2026 and 2027 today) and was only tried with a 2026 plan made from the
  2027 timetable (no real 2026 timetable is cached).

### Cleanup candidates

- `cache/calendar_2027_S1.json` and `cache/timetable_ZEIT3220_2027_Z1.json` are
  left over from the first cache design and are not read any more. Deleting
  them needs the owner's OK.
- `Claude outputs/ZEIT3220_2027_Z1_planner.html` is an old copy (03:15 UTC,
  8 Dec) that no script writes. Ask before removing.
- Naming: `lectures` (Python), `DATA.lectures`, `LEC`, the `'lec'` track and
  `lecBox` (template) all mean "content sessions" (lecture or tutorial).
- `unsw_timetable.fetch_course()` and `unsw_calendar.scrape_calendar()` are
  convenience wrappers that `main.py` no longer calls.
- `tests/calendar_raw_2027.json` holds strings captured from the live calendar
  page by an earlier in-page extractor; one test assertion still uses it.
- `tests/fixture_*.html` are hand-built reductions of the page structure, not
  real pages. The real pages are in `cache/`.
- `planner_template.html` is about 1,500 lines of CSS and JS in one file. It
  could be split into source parts that `main.py` assembles, as long as the
  output stays one self-contained file.
- `main.py` sets module globals `YEAR`, `COURSE`, `TERM` inside `main()`.
- A lab is drawn as a demo (solid colour) when its name contains "DEMO"
  (`isDemo` in the template). It no longer affects where a lab may go. A
  profile option would be cleaner.
- No automated browser test for the per-course template (the generic
  planner has `tests/test_app_browser.py`); see "Testing a template change".
- `app_template.html` repeats the timetable reader, `build_schedule` and the
  .ics writer in JS. `tests/test_app_browser.py` keeps them in step with the
  Python; any change to one side needs the other.
- `requirements.txt` is unpinned.

### Never exercised

- `--year` other than 2027 against live pages. The 2026 calendar reads
  correctly from the real cached page; no 2026 timetable page was downloaded.
- Semester 2 (`Z2`): the calendar reader returns Semester 2 dates from the real
  page, but no course profile uses it and no planner was built for it.
- A course with two content sessions on the same weekday, or with more than
  two lab streams.
- Generic planner: a live timetable download through `--serve` (only the
  cache path was run); the copy and paste route in a real desktop browser
  (Chrome, Edge, Firefox, Safari) -- only headless Chromium was run.
- Other schools (entry 26): no ZBUS / ZGEN / ZHSS / ZINT / ZPEM page has been
  downloaded by the owner's Python yet. They were read through Claude's web
  tool (ZHSS1201, ZPEM1301, ZBUS1101, ZGEN2222, ZHSS8203 on 2026-12-10), and
  the tests use a hand-built fixture with ZPEM1301's class list. First real
  run: `python main.py --course ZPEM1301` (or ZHSS1201) and check the page.
- A course whose lead section and followers meet a different number of times
  a week (the k-th follower meeting takes the lead's k-th plan); a section
  whose holiday falls on a day the lead runs (the lead's plan still shows, the
  section is listed as not held).

---

## History

### 2026-12-11 - 51 - README for the public repo; Open items brought up to date
- **Changed:** `README.md` (new), `CHANGELOG.md` (Open items), `CLAUDE.md`
  (Files table).
- **README.md:** what the planner is, the GitHub Pages link, the three
  steps to bring a timetable in, what the page does (including entries
  47-50), the command line, the tests, and pointers to `CLAUDE.md` /
  `CHANGELOG.md` for contributors. No licence is stated: that is the
  owner's call.
- **Open items corrected:** the line "Titles (entry 42): only in the grid"
  was partly wrong when written: piece titles were already in the Moodle
  table, the .xlsx list of pieces and the .ics descriptions. Only the PDF
  grid (it has unit titles in its key) and the .tex leave them out. The
  "No README" cleanup line is done (the unpinned `requirements.txt` stays).
  New lines for entries 47-50 (what is left to decide) were added.
- **Checked:** the commands in the README against `python main.py --help`.

### 2026-12-11 - 50 - Carry a plan over from another year (nice-to-have)
- **Changed:** `app_template.html` (export/import menu item `#mCarry`;
  `#carrydlg`, `#carryIn`; `sessionKeys`, `carryPlan`, `applyCarry`,
  `savedPlans`, `openCarry`), `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:** Export and import > "Carry over another year's plan..."
  opens a dialog. It lists the plans saved in this browser for other
  years / semesters (this course first), or takes a plan exported as
  .json. Choosing one replaces this plan's design and placements with that
  plan's: the design comes over whole (units, titles, tutorials,
  assessment kinds, labs, colours, groups, paint), except which section
  leads a repeated activity (that stays this timetable's). Every placed
  piece goes to the class that takes its old class's place:
  - **By teaching week** (default): the k-th lecture (tutorial, ...) of
    week n goes to the k-th lecture of week n; a lab to the same week of
    the stream in the same place in the week (1st stream to 1st stream);
    the Assessment column week to week. Keeps assessment weeks.
  - **In order:** the n-th lecture goes to the n-th lecture, the n-th lab
    of a stream to the n-th. Keeps the course flowing when holidays fall
    elsewhere.
  Pieces that find no class (a holiday this year, a missing stream) wait
  in the store and are named in the dialog's result, with a pointer to
  Auto-place. Notes (entry 49) and ties go with their classes. It is one
  undo step. A plan from a year / semester whose calendar is not built
  into the page is refused with that reason (it cannot tell the old
  classes' weeks).
- **Checked:** in Claude's workspace a 2026 Semester 1 plan was made from
  the 2027 timetable with the 2026 calendar (the cache has no 2026
  timetables): ZEIT3220 by week placed 76 of 79 (U3L7, U3L8, CST had their
  2026 week-6 Thursday, a holiday in 2027), every one in the same week and
  slot; in order 79 of 79. ZEIT2208: 45 of 47 by week (labs 2A, 2B), 47
  of 47 in order, lab order kept in each stream. `tests/test_app_browser.py`
  covers it.
- Made overnight as a nice-to-have: drop it by reverting this entry's
  commit. Nothing in the saved-plan shape changed.

### 2026-12-11 - 49 - A note on a class meeting (nice-to-have)
- **Changed:** `app_template.html` (`S.notes`, `noteOf`, `noteHtml`,
  `notePen`, `#notepop` with `openNote` / `saveNote` / `closeNote`;
  `classEvents` and `buildHtmlTable`; colour `--note`),
  `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:** hovering a class's day bubble shows a pencil on its date
  line, beside the lock. It opens a small editor (Enter saves, Shift+Enter
  for a new line, Esc or a click elsewhere cancels, Remove takes the note
  away). The note then sits on the date line in amber italics, cut to fit
  (the full text is in its tooltip; the bubble keeps its one height);
  clicking it edits it. Any class meeting can have one: lecture, tutorial
  or lab. Every change is one undo step.
- **Where notes go:** the grid, the .ics (a "Note: ..." line in the
  class's description; a section that follows a lead section gets the
  lead's note) and the JSON export. The Moodle table only shows a note
  marked "Also in the Moodle table (students see it)", in italics under
  the class's content: off by default, because notes may be private. Not
  in the PDF, .xlsx or .tex. Clear plan keeps notes (they belong to the
  date, not to the items). The .ics from Python (`--ics`) does not know
  about notes.
- **Saved plans:** new optional key `notes: {<session id>: {t, pub}}` in
  the state; a plan without it (every older one) reads as "no notes", so
  no migration is needed. A note on a session that no longer runs (the
  timetable changed) is kept but not shown.
- **Checked:** `tests/test_app_browser.py` (pencil, Enter, date line, same
  bubble height, .ics, Moodle only when marked, two undo steps, JSON
  round trip) and by eye in light and dark on ZEIT2208.
- Made overnight as a nice-to-have: drop it by reverting this entry's
  commit (a plan saved with notes still opens without them).

### 2026-12-11 - 48 - Find box in the store (nice-to-have)
- **Changed:** `app_template.html` (`.sfind` row with `#storeFind` under the
  store's head; `applyFind`, `markFound`, `FIND`; `data-find` on a store
  group; the "/" shortcut; `INFO.store`), `tests/test_app_browser.py`,
  `CLAUDE.md`.
- **Behaviour:** typing in the box narrows the store to the items whose
  code or title contains every word typed (a tutorial that follows its
  lecture's title is found by that title), or whose group's name or unit
  title does ("thursday" finds that lab stream, a unit's title finds the
  unit). Sections with a match open while finding and fold back after;
  that is not remembered as the owner opening them. In the grid everything
  that does not match is dimmed, so placed matches stand out; clicking a
  placed tile in the store still scrolls to it. "/" jumps to the box, Esc
  clears it. Works with All / Left. Nothing is saved: the find is gone on
  reload. Made overnight as a nice-to-have: drop it by reverting this
  entry's commit.
- **Saved plans / exports:** not affected.
- **Checked:** `tests/test_app_browser.py` (a title typed in the store is
  found together with its tutorial, a weekday finds its stream's labs, a
  folded section opens and closes again without being remembered, Esc
  clears, "Nothing matches" when nothing does) and by eye on ZEIT3220.

### 2026-12-11 - 47 - This week and today marked; a Today button (nice-to-have)
- **Changed:** `app_template.html` (`todayIso`, `inWeek`; `.wkc.now`,
  `.day.today`; `#btnToday` at the left of the tab bar),
  `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:** while the semester runs, the current teaching week's
  number cell turns the focus blue (with a thin ring) and the day bubbles
  of today -- held or not -- get a blue line and a blue date. A "Today"
  button appears at the left of the tab bar and scrolls the grid to this
  week. Outside the semester (as now, December 2026) nothing changes and the
  button is hidden. "Today" is the browser's own date. Made overnight as a
  nice-to-have: drop it by reverting this entry's commit.
- **Saved plans / exports:** not affected.
- **Checked:** in Claude's workspace with the clock fixed at 16 Mar 2027
  (week 4 marked, the Tuesday lecture's bubble, Today scrolls to it) and at
  11 Dec 2026 (nothing marked, no button); `tests/test_app_browser.py`
  passes with both.

### 2026-12-11 - 46 - The store's "placed" check sits in a small filled circle
- **Changed:** `app_template.html` (`--ok` colour; `.tile.placed` is faded by
  its colours instead of `opacity` / `grayscale`, so what is drawn over it
  stays crisp; `.tile.placed::after` is the circle, `::before` the check;
  `.tile.grad.placed` and `.tile.placed.ingroup` faded the same way).
- **Behaviour:** a placed tile in the store has its check mark inside a small
  filled circle (0.72 rem) centred on its top right corner, with the
  faintest green: the circle 6 % green over the card colour with a 15 %
  green rim, the check 35 % green in the mid-grey ink; dark mode the same
  mix over its own colours. The tile itself looks as faded as before
  (38 % text, a greyed, lighter dashed border, no fill).
- **Saved plans / exports:** not affected.
- **Checked:** in Claude's workspace: ZEIT3220's store after Auto-place, light
  and dark, at 3x zoom (lecture rows and the Gs' tiles, also tiles in a
  group); `tests/test_app_browser.py` passes. On the owner's machine
  (with entry 45, which had not reached it): offline tests; pages rebuilt.

### 2026-12-11 - 45 - A tutorial takes its lecture's title until given its own; "lecture; tutorial" in a joined cell
- **Changed:** `app_template.html` (`buildItems`: a tutorial's title is its
  own (`units[].tutTitles[k]` / `flatTut.titles[k]`) or else lecture k's,
  items carry `tutOwn` / `lecTitle`; `normaliseDesign` keeps those fields
  again; Design...'s `tutorialTitles` has an input again, its placeholder the
  lecture's title, kept in step as that is typed; `readDesignInputs` reads
  it; the store's tutorial rows have a field too (`setStoreTitle`); a joined
  pair's title), `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:** revises entry 44, as the owner asked. A tutorial (U1T3 / T3)
  shows the title of the lecture with its number (U1L3 / L3), greyed, in
  the store and Design..., until a title of its own is typed there; blank,
  or the lecture's very words, and it follows the lecture's again (also
  when the lecture's is renamed later). A lecture and its tutorial joined
  in one cell (entry 43) whose titles differ read "U1L1+U1T1" over
  "lecture title; tutorial title"; with the same title (or the tutorial
  following the lecture's) the title shows once. Tutorial titles typed
  before entry 44 come back only for designs not opened in the page while
  entry 44 was live (2026-12-11), which dropped them.
- **Saved plans / exports:** the design has `tutTitles` / `flatTut.titles`
  again (own titles only); older plans and JSON exports still open.
- **Checked:** in Claude's workspace: ZEIT3220 with U1T1's own title beside
  U1L1 (joined cell "Introduction; Units and dimensions problems"), the
  store's greyed tutorial titles; `tests/test_app_browser.py` passes (a
  tutorial's own title typed in the store, back to the lecture's when blank
  or the same, Design... fields and their live placeholder, the joined pair
  "Lecture three; Tutorial three"). The owner's computer was offline:
  `course_planner.html` for GitHub was built in Claude's workspace, and
  these files were not yet copied to the owner's folder when this was
  written.

### 2026-12-11 - 44 - Titles typed in the store; tutorials take their lecture's title; no symbol on Design
- **Changed:** `app_template.html` (`#btnDesign` text; `buildItems` gives a
  tutorial the title of the lecture with its number; `normaliseDesign`
  drops `units[].tutTitles` and `flatTut.titles`; `tutorialTitles` shows
  the inherited title greyed (`.inh`, `data-inh`) instead of an input, kept
  in step by an `input` listener on `#dBody`; the `data-ttitle` reader is
  gone; the store's `group` / `titleCell` / `setStoreTitle` and listeners
  on `#store`), `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:**
  - The Design button is the word "Design…" only; the four-point star (it
    looked like an AI mark) is gone, also on narrow windows where it was
    the whole button.
  - The store lists every lecture with its title beside it, and each title
    can be typed there: it reads as plain text until hovered (a faint
    "title" shows where there is none) or focused; Enter or leaving the
    field saves it (one undo step), Esc puts it back, Tab goes on to the
    next. A unit's title can be typed in its heading the same way (it names
    the review: "Review: <unit title>"). Items added under Other have a
    title field too. Before, the store showed titles only once a lecture
    had one, and only Design... could set them. The store is longer now (a
    row per lecture); its sections still fold.
  - Tutorials have no title of their own: U1T3 (or T3) shows the title of
    U1L3 (or L3) -- in the store and Design... greyed, in the grid's titles,
    the .ics. Titles typed for tutorials before this are dropped from the
    design when it is opened. With a skipped tutorial number the tutorials
    after it are renumbered, so they take the titles of the lectures with
    their new numbers.
- **Saved plans / exports:** the design loses `tutTitles` / `flatTut.titles`
  (no longer read); older plans and JSON exports still open.
- **Checked:** in Claude's workspace: ZEIT3220 with titles typed in the store
  (Tab to the next, Enter, a unit title, undo), the tutorials' titles in the
  store and Design... (live while typing); `tests/test_app_browser.py`
  passes with new checks (store typing and Tab, inherited titles, no
  tutorial title fields, the button text). The lab drag check now scrolls
  the store first, as the longer store puts the labs below the fold. On the
  owner's machine: offline tests; pages rebuilt.

### 2026-12-11 - 43 - Titles glide in and out; a lecture and its tutorial read as one cell
- **Changed:** `app_template.html` (`@property --trk` and a transition on
  `#grid` (`--ttl`, 300 ms); minutes and titles fade (opacity) instead of
  `display:none`; `switchTitles` (FLIP: each piece's code, minutes and title
  slide from where they were, measured against its day bubble, Web
  Animations with `composite: 'add'` over the lock offsets; `#grid.ttsw`
  holds the transform transition off meanwhile); title-mode text inset by a
  left margin, so a piece's width never changes with Titles; `topicKey`,
  `oneTopic`, `lk-a` / `lk-b` pieces and a `.bd.lk` bridge; `fitTitles`
  also sets a pair's text width `--lkw`, and runs on window resize),
  `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:**
  - Titles (entry 42) no longer jumps: every day bubble grows or shrinks to
    its new height, and each piece's code slides between centre and top left
    while the minutes fade out and the title in (or back). Off with the
    system's reduced-motion setting.
  - A lecture and the tutorial of the same unit and number (U1L1 + U1T1, or
    L3 + T3) next to each other in one session are one topic: with titles on,
    the line and the gap between them give way to one cell -- the gap fills
    with their colour and the top and bottom lines run across -- reading
    "U1L1+U1T1" over the lecture's title (the tutorial's if the lecture has
    none), across both pieces. Titles off, they are two pieces as before. Two
    lectures (U1L1 | U1L2), or a lecture and another number's tutorial, are
    never joined. They stay two pieces underneath: each keeps its own length,
    border handle, drag and x.
- **Saved plans / exports:** not affected.
- **Checked:** in Claude's workspace: ZEIT3220 sampled every 40 ms through each
  switch (heights, the code's position, fades: smooth, no jump back), with
  U1T1 put after U1L1 (close-ups none / mid-switch / abbreviated / full);
  `tests/test_app_browser.py` passes with new checks (heights pass through
  the values between, the code slides one way step by step, minutes and title
  opacities; L3 + T3 joined with the title across both, L4 beside them not).
  On the owner's machine: offline tests; pages rebuilt.

### 2026-12-11 - 42 - Titles on the pieces (none / abbreviated / full); "Other..." assessments
- **Changed:** `app_template.html` (`AK_PRESETS`: the "Assessment" preset
  replaced by two with a `menu` text and `edit`; the add handler selects the
  new name; the tab bar's `#btnTitles` with `TITLES`, `paintTitles`,
  `fitTitles`, `TT_LINE`, `TT_MAX`; `chipHtml` writes `.ti` and `--fl`;
  CSS under `#grid.tt` / `#grid.tt-full`), `tests/test_app_browser.py`,
  `CLAUDE.md`.
- **Behaviour:**
  - Design..., Assessments: "+ Assessment..." no longer offers "Assessment
    (A, assessment column)" but "Other... (assessment column)" (a kind named
    "Other assessment", label A, in the Assessment column) and "Other...
    (in-session)" ("Other in-session assessment", label S, in a lecture /
    tutorial session). On adding one, its name is selected, so typing
    replaces it.
  - **Titles** in the tab bar, beside Global lock and built the same way:
    one square button that steps none (grey x) -> abbreviated (A...) -> full
    (Abc) -> none, remembered in this browser (`coursePlanner:ui`, not in
    the plan, not undoable). With titles on, every piece shows its code top
    left, no minutes, and its title under it, left-aligned: one line cut
    with ... when abbreviated; when full, every day bubble grows by whole
    title lines (12 px = 3u each) until the longest title fits (at most 6
    lines, then ...). Turning titles on adds one u (4 px) to every bubble so
    a locked piece keeps a gap round its two lines; all bubbles keep one
    height. Titles shown are the ones written in Design... (lectures,
    tutorials, reviews from a unit's title, own items); class tests, take-
    home tests and assessment items, whose titles only repeat their codes,
    show none. A "free" piece drops its minutes too. Locking still moves no
    text: a title's code and lines sit half-way between where they would
    start locked and unlocked (as entry 38 did for centred labels).
- **Saved plans / exports:** not affected; titles are not added to the PDF,
  .xlsx, .tex or the Moodle table (they already are in .ics descriptions).
- **Checked:** in Claude's workspace: ZEIT3220 with titles in unit 1 and 2 in
  all three modes, a tied and an untied session close up, the tab bar;
  text drift while a lock closes in full mode under 0.01 px;
  `tests/test_app_browser.py` passes with new checks (the Other... options,
  the selected name and where; Titles cycle, code left and title under it,
  cut when abbreviated, whole and fitted when full, bubble heights base,
  base + 4, base + 4 + 12 (n - 1), remembered over a reload). On the owner's
  machine: offline tests; pages rebuilt.

### 2026-12-10 - 41 - Back to round corners (the cut corners did not render evenly)
- **Changed:** `app_template.html` (the corner shapes of entries 39-40 --
  `SHAPE`, `cornerPts`, `shapeCss`, the clip-paths and the `::after` corner
  lines -- are gone; corners are `border-radius` again; `--rt` for the top
  of a column; piece ends `e-l` / `e-r` keep their rounding, inner corners
  square), `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:** the owner saw the cut corners' lines "interacting funny":
  each outline was drawn in two ways -- straight edges as the box's own
  border (snapped to whole pixels by the browser), the cut corner by a
  clipped layer (smoothed across pixels) -- so at 100 % / 125 % / 150 %
  display scaling the corner looked lighter than the edges, with darker
  spots where the two met. Drawing every line the second way would make
  all of them soft at Windows scaling, so the corners are circles again,
  drawn by the browser in one piece. Kept from entries 38-40: radii from
  the outside in -- band foot 4u (16 px) > day bubble 3u > ring 2u > tied
  piece ends 1u, untied piece ends 2u; square corners where two pieces
  meet; one height for every day bubble; warnings on the date line;
  drop / over-full states on the bubble's line. New: the top of a column
  (its head and the band's top corners) is 2u (8 px) instead of 16 -- the
  owner found 16 there heavy, and nothing nests in those corners.
  Entries 39 and 40 (the cut corners, `SHAPE.theta` / `along`) no longer
  apply.
- **Saved plans / exports:** not affected.
- **Checked:** in Claude's workspace: ZEIT3220 at 1x / 1.25x / 1.5x scaling,
  pixel close-ups of a bubble, a tied ring, a column head and a session's
  ends; `tests/test_app_browser.py` passes (radii 2u/4u band, 3u bubble, 2u
  ring, 1u tied ends, 2u untied ends and 0 where pieces meet; hit tests;
  one bubble height). On the owner's machine (with entry 40, which had not
  reached it): offline tests; pages rebuilt.

### 2026-12-10 - 40 - Corners: the arc leaves the top / bottom edge, the sharp corner is on the side
- **Changed:** `app_template.html` (`SHAPE.along: 'h'`; `cornerPts` mirrors
  entry 39's corner on its diagonal; the piece's x moved in a little to
  clear the cut), `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:** entry 39's corners the other way round, as the owner asked:
  every corner now leaves the top (or bottom) edge smoothly, curves down
  through 60 degrees and meets the side at a sharp corner; the cut's chord
  is at 120 degrees to the side (the tangent there at 150). At the top of a
  column the cut runs 14 px along the top and 8 px down the side. Nesting,
  gaps (one u per level, the true parallel curve), square corners where two
  pieces meet, the one bubble height: all as in entry 39. `SHAPE.along =
  'v'` gives entry 39's corners back.
- **Saved plans / exports:** not affected.
- **Checked:** in Claude's workspace: ZEIT3220 rebuilt, close-ups of the
  column head, the band's foot and a session's ends; the x on a piece;
  `tests/test_app_browser.py` passes (gaps against the true arc, the arc
  flat where it leaves the top edge, chord at 120 degrees to the side).
  The owner's computer was offline: `course_planner.html` for GitHub was
  built in Claude's workspace (a build of entry 39 there differed from the
  owner-machine build only in its build time), and these files were not
  yet copied to the owner's folder when this was written.

### 2026-12-10 - 39 - Hybrid corners; one height for every day bubble
- **Changed:** `app_template.html` (`SHAPE`, `cornerPts`, `shapeCss` write a
  `<style id="shapes">` at start-up; band, head, bubble, week, Assessment,
  Orange Book, track and piece boxes are clipped to it and draw the line
  round each cut in `::after` from `--ln`; pieces carry `e-l` / `e-r` for
  the session's ends; `.day` has one height `--dayh`; `cellHtml` puts
  warnings on the date line, the reason (and "held ... instead") in the
  pieces' place, two meetings side by side; the calendar cell is capped;
  drop / over-full states colour the bubble's line instead of an outline;
  `planner.cornerPts`, `shapeCss`, `SHAPE` exposed for tests),
  `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:**
  - **Corners:** no quarter circles any more. A corner is a 60-degree arc that
    leaves the side and runs into a sharp corner on the top or bottom edge
    (the cut's chord meets that edge at 120 degrees; the tangent at the
    corner is 150). It is set once on the column bands (arc radius 4u =
    16 px, so the cut at the top of a column is 8 px across instead of 16)
    and every box inside takes the band's corner offset inwards by its
    depth -- bubble u, ring and untied pieces 2u, tied pieces 3u -- the true
    parallel curve, so the gap round a corner is the gap along the edges
    and the arc radius still steps 4u / 3u / 2u / 1u; deeper in, the arc
    gets shorter and the corners squarer. Locking glides between the 2u and
    3u shapes. **Pieces are shaped only at a session's two ends**; where two
    pieces meet (U2L1 | U2L2) the corners are square -- the time runs on.
    Straight edges are still the boxes' own borders (crisp; dashed where
    they were), only the cut is drawn separately. `SHAPE.theta = 30` would
    give a true 120-degree corner instead (squarer inside; not chosen).
  - **One height for every day bubble** (date line + one gap + the pieces'
    height): the reason a class is not held takes the pieces' place and
    height, its two lines as tall as a piece's code and minutes; "LEC held
    5 May instead" (was a tag) is a line of it; "before any LEC" and "3
    sections not held" (were tags) are warnings on the date line; two
    meetings on one day sit side by side in the bubble; the Calendar cell
    and the Assessment cell never grow a row (Calendar text cut, all of it
    in the tooltip; Assessment tiles sized for two rows, a scroll past that).
  - Drop target / allowed drop / over-full: the bubble's line turns blue /
    light blue / orange (with a tint) instead of an outline round the
    session (an outline cannot follow the new corners).
  - Entries 37 and 38 described rounded corners (`border-radius` 4u ... 1u)
    and tags in a bubble: both replaced as above.
- **Saved plans / exports:** not affected (drawing only; PDF unchanged).
- **Checked:** in Claude's workspace: ZEIT3220, ZEIT2208, the ZPEM1301 fixture
  (also with a second Tuesday lecture injected, for two meetings in one
  bubble), light and dark, close-ups of each level's corners;
  `tests/test_app_browser.py` passes with new checks: every point of each
  level's corner exactly u from the corner outside it (against the true
  arc), the cut corner and square inner corners by hit-testing, one bubble
  height, the reason as tall as the pieces, no tags. On the owner's
  machine: offline tests; pages rebuilt.

### 2026-12-10 - 38 - One unit for gaps and corners; locking glides; lost classes struck through
- **Changed:** `app_template.html` (`#grid` spacing variables `--u`, `--G`,
  `--r1`, `--r2`, `--cr`, `--br`, `--tt`; radii of the week, day, assessment,
  Orange Book, tag, session, piece and tile boxes; `.track` / `.chip` /
  label transitions; `--f` per piece from `sesHtml`; `tieGlide` around
  `toggleTie` and `setAllTies`; `whyNot` gives two lines for a day that runs
  another day's timetable; `cellHtml` strikes the type label instead of a
  lost tag), `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:**
  - **Corners and gaps from one unit**, u = 4 px, set from the outside in:
    column band 4u (16 px) > day bubble 3u (12 px) > a tie's ring 2u (8 px) >
    tied pieces 1u (4 px). Untied pieces sit where the ring would be, at 2u,
    so with nothing locked there are just the 3u bubbles and 2u pieces. Each
    box sits one u inside the next (its 1 px line + one 3 px gap), so all
    corners run parallel; 3 px is also the gap between two slots, two pieces,
    and inside the ring. Week, Assessment and Orange Book boxes are 3u too.
    Entry 33's gap was 4 px between slots and the bubble corner 6 px; entry
    37's ring was 1.5 px with a 3 px gap: all now as above.
  - **Locking glides** (220 ms): the ring fades in on the pieces' outer
    edges while the pieces step in and their corners tighten; unlocking
    reverses it; the Global lock glides every slot it changes. Off with the
    system's reduced-motion setting.
  - **Labels do not move.** Each piece's label (code and minutes) sits half
    way between where it would be centred unlocked and locked, so it is at
    most half a step off centre either way and stays put while the lock
    opens or closes (measured: under 0.01 px of drift during the glide).
  - **A class not held**: the "LAB 12:10" tag is gone; the bubble's LEC /
    TUT / LAB is struck through in the warning colour (time, section and
    reason in its tooltip). Tags for a class held on another day ("LEC ->
    5 May") stay. A day that runs another day's timetable reads "Mon
    timetable" over "Thu classes not held", the two lines left-aligned with
    each other and the pair centred in the bubble.
- **Saved plans / exports:** not affected (drawing only).
- **Checked:** in Claude's workspace: ZEIT3220 and ZEIT2208, light and dark,
  screenshots (also one mid-glide); measured radii 16/12/8/4 and 8 untied,
  every nested inset 4 px, 3 px between pieces, labels unmoved during and
  after locking and at the average of the two centres;
  `tests/test_app_browser.py` passes with those checks plus the struck
  label and the two-line reason. On the owner's machine: offline tests;
  pages rebuilt.

### 2026-12-10 - 37 - Meetings lose their head line; the tie ring sits on the pieces' edges
- **Changed:** `app_template.html` (CSS for `.dn`, `.ses`, `.track`, `.lk`;
  `sesHtml` no longer writes the `.sh` head; new `lockHtml`, `colFirst`;
  `cellHtml` writes the date line with the lock and the type label; the lab
  column head adds the room; the border drag measures the track without its
  padding), `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:** each meeting used to open with a line like "LEC 15:10-17:00
  Z-32-SR05" in a white box of its own. That line and that box are gone: the
  pieces sit straight in the day bubble, and the bubble's top right corner
  says LEC / TUT / LAB (in the column's accent; greyed in a bubble whose
  class is not held). The time and room are in the column head (lab heads
  now show the room too) and in the meeting's tooltip; a meeting whose time
  or room is not the column's shows its own on the date line. The study
  week's optional lab slots keep their dashed outline (now on the bubble).
  The padlock moved to the date line, just left of the LEC / TUT / LAB label
  (shown on hover, blue while tied); entry 30 put it on the head line, which
  no longer exists. **Tied pieces:** the blue ring is now drawn exactly where
  the pieces' outer edges were (the session's track), and the pieces step in
  by one gap -- 3 px, the same as between two pieces -- with ring corners that
  follow the pieces' corners (4 px + gap + ring). An untied slot is bubble,
  then pieces; a tied one bubble, ring, pieces.
- **Saved plans / exports:** not affected (layout only; PDF, xlsx, .ics,
  Moodle table unchanged).
- **Checked:** in Claude's workspace: ZEIT3220 and ZEIT2208 pages, light and
  dark, screenshots; measured the ring (pieces 4.5 px inside the track box on
  all four sides = 1.5 px ring + 3 px gap; 3 px between pieces; the track box
  is the same size tied or not); `tests/test_app_browser.py` passes with the
  lock's new place and new checks (ring geometry, no head lines, one type
  label per bubble). On the owner's machine: offline tests; pages rebuilt.

### 2026-12-10 - 36 - Import icon in the toolbar, always there
- **Changed:** `app_template.html` (new icon button `#btnImport` between help
  and export; it opens the same file picker as Export > Import, `#fileIn` /
  `openFile`), `tests/test_app_browser.py`, `CLAUDE.md` (toolbar line).
- **Behaviour:** the toolbar's square icons are now help, **import** (an
  arrow up out of a tray), export (arrow down), light/dark, settings. Import
  is enabled at all times, also on the welcome page with no course open and
  right after Clear everything. It takes an exported plan (.json: opens its
  course and year with the plan) or a saved timetable page (.html), exactly
  as Import in the export menu did; that menu item stays.
- **Saved plans / exports:** not affected.
- **Checked:** in Claude's workspace: `tests/test_app_browser.py` passes with
  a new check (after Clear everything the icon is visible and enabled, and
  choosing an exported ZEIT2208 plan through it opens ZEIT2208 with the
  plan's placements); screenshot of the icon row. On the owner's machine:
  offline tests; pages rebuilt.

### 2026-12-10 - 35 - Assessment kinds of one's own; DEMO1-3 become lab demonstrations
- **Changed:** `app_template.html` (`design.akinds`, `AK_WHERE`, `AK_PRESETS`,
  `akOfLab`, `oneOf`; `normaliseDesign` migration; `buildItems` makes their
  items; `canDrop` knows kind `labx`; store section "Assessments & pieces"
  and the Labs section show them; Design... rows with name, label, where,
  number, length, colour, x, and a "+ Assessment..." picker; PDF colour key),
  `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:** Design... > Assessments & short pieces can now hold any
  number of assessment kinds besides class tests, take-home tests, Gs and Qs.
  "+ Assessment..." starts one from Lab reports (LR, Assessment column), Lab
  summaries (LS, Assessment column), Lab demonstrations (DEMO, lab session),
  Lab tests (LT, lab session) or a blank Assessment; name, label, colour,
  number, length and where it goes can all be changed:
  - **Assessment column**: LR1, LR2 ... go into a week's Assessment cell,
    like take-home tests (the .ics makes them an all-day week marker,
    "LR1 (Lab report 1) - week 3"; the Moodle table lists them under Due).
  - **Lecture / tutorial session**: into a lecture or tutorial session, like
    class tests (a length makes them fixed, blank shares the session).
  - **Lab session (each stream)**: one copy per lab stream, only into that
    stream's lab sessions. A name that is also in the labs' running order
    (DEMO1 in "1A 1B 1C DEMO1 2A ...") keeps that place in each stream's
    chain, so the chain, Auto-place and the order checks treat it as before;
    one not in the running order is dropped by hand (Auto-place leaves it;
    the lab chain moves past the slot it holds).
  Assessment items take their kind's colour and title ("Lab demonstration
  2"). **DEMO1-3:** a design saved before this (ZEIT2208's preset, saved
  plans, exported JSON) whose running order names DEMO<n> gets a "Lab
  demonstrations" kind (DEMO, lab session, orange) automatically; the DEMOs
  keep their ids (LB4@..., LB8@..., LB12@...), so their placements stay.
- **Saved plans / exports:** the design gains `akinds`; older designs are
  migrated as above. Items: `<kind id>.<n>` (column / class), and
  `<kind id>.<n>@<stream>` for lab-session ones not in the running order.
  Exports list them by label; the PDF colour key names each kind used.
- **Checked:** in Claude's workspace: ZEIT2208 page (DEMO migration, Auto-place
  still chains them), Lab reports and Lab tests added through Design...,
  drops checked, .ics / PDF / xlsx / Moodle table built; screenshots of the
  Design... section and the store; `tests/test_app_browser.py` passes with a
  new check. On the owner's machine: offline tests; pages rebuilt.

### 2026-12-10 - 34 - Global lock: one square button instead of three words
- **Changed:** `app_template.html` (`#locktabs` replaced by "Global lock"
  and the square `#btnGlock`; `GLOCK` states, `QUERY_SVG`; `paintLockTabs`
  paints the button), `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:** the owner found Lock all | Unlock all | As they were (entry
  32) too wordy. The tab bar now says "Global lock" followed by one small
  square button showing the current state: a grey question mark (each slot as
  it was set; the default), a blue closed padlock on a light blue square
  (every slot locked), a black open padlock (every slot unlocked). Each click
  steps on: question mark -> locked -> unlocked -> question mark, which puts
  back the ties set by hand. The tooltip names the state and what the next
  click does. What each state does is unchanged from entry 32.
- **Saved plans / exports:** not affected (same `tieMode` values).
- **Checked:** in Claude's workspace: screenshots of the three states (light
  and dark); `tests/test_app_browser.py` passes (cycle and ties checked). On
  the owner's machine: offline tests; pages rebuilt.

### 2026-12-10 - 33 - Grid spacing: one gap round every slot; matching lines above and below
- **Changed:** `app_template.html` (grid CSS variables `--G` 4px gap /
  inset, `--cg` 6px column space, `--gg` 15px group space, `--cr` 6px slot
  corner, `--br` band corner = `--cr + --G + 1px`; `#grid` has a row gap of
  `--G` and no column gap, the column space is each cell's left margin as
  before; the 4px `.gpad` row is gone; `.gfoot` is now one 1px line per
  column without a band), `tests/test_app_browser.py` (geometry check),
  `CLAUDE.md`.
- **Behaviour:** inside every lecture/tutorial/lab band the slots have the
  same room on all four sides and between each other: one gap (4px), from
  the head down to week 1, between weeks, on the left and right, and under
  the last week. The bands' rounded corners are the slots' corners grown by
  that room, so the curves run parallel. The line under the last week is now
  level with the bands' bottom edge and is drawn only under the columns
  without a band (Wk, Assessment, Calendar), exactly like the line under the
  heads above week 1 (same positions and lengths). **Entry 31 is partly
  superseded:** its line "across the grid" and its extra padding row are
  replaced by this. Folded columns no longer leave a 3px column gap behind.
- **Saved plans / exports:** not affected.
- **Checked:** in Claude's workspace: measured in headless Chromium (insets
  4/4/4/4 and 4 between weeks for every band; foot lines equal the head lines
  in position and width; the foot line's top is the bands' bottom border
  row), screenshots at 2x; `tests/test_app_browser.py` passes with the new
  geometry check. On the owner's machine: offline tests; pages rebuilt.

### 2026-12-10 - 32 - Tab bar stays put; global Lock all / Unlock all / As they were
- **Changed:** `app_template.html` (`#stage` has no top padding, `.gbar` its
  own; `--barh` / `--tabh` take exact fractional heights; new `#locktabs`,
  `setAllTies`, `paintLockTabs`; plan state `tieMode`, `tiesBefore`; the tab
  bar always shows when a course is open), `tests/test_app_browser.py`,
  `CLAUDE.md`.
- **Behaviour:** the bar with All | LEC | LAB and Separate | Sequential no
  longer jumps up by the page's top padding (and a rounding pixel) when the
  page starts scrolling: it sits at rest exactly where it sticks, a constant
  distance below the toolbar. New control in that bar: **Lock all | Unlock
  all | As they were**. Lock all ties the pieces of every slot as they are
  now (every lecture/tutorial slot with two or more non-lab pieces); Unlock
  all unties every slot; As they were puts back the ties from before the
  first Lock all / Unlock all. Clicking a slot's own padlock afterwards makes
  the current ties the new "as they were". Pieces placed after Lock all are
  not tied until locked. All of it is undoable.
- **Saved plans / exports:** the plan gains `tieMode` ("asis" when absent)
  and, while Lock all / Unlock all is on, `tiesBefore`. Older plans load
  unchanged.
- **Checked:** in Claude's workspace: headless Chromium (bar position at
  scroll 0, 40, 300, 2000 px identical; Lock all / Unlock all / As they were
  / undo); `tests/test_app_browser.py` passes with new checks. On the
  owner's machine: offline tests; pages rebuilt.

### 2026-12-10 - 31 - Grid: sticky heads with clean corners; bands close under week 13
- **Changed:** `app_template.html` (CSS of `.gh.c-c` / `.gh.c-l` and their
  `::before`; new `.gpad` / `.gfoot` rows in `paintGrid`; the column bands
  reach one row further). `CLAUDE.md`.
- **Behaviour:** the owner's screenshot showed two flaws. (1) Once a class
  column's head stuck under the tab bar, what scrolled underneath showed
  through its rounded top corners. The head's box is now square and opaque
  (page colour); its rounded tinted face and accent line are drawn by a
  `::before` behind its text, so nothing shows through and everything is cut
  at the head's bottom edge. (2) The column bands ended flush with week 13's
  cells, so their rounded corners did not meet. A short row after the last
  week now gives the bands room to close round the cells, and a line runs
  across the grid below them, like the one under the heads above week 1.
- **Saved plans / exports:** not affected.
- **Checked:** in Claude's workspace: headless Chromium screenshots (2x),
  light and dark, scrolled so the heads stick and at the bottom;
  `tests/test_app_browser.py` passes. On the owner's machine: offline tests;
  pages rebuilt.

### 2026-12-10 - 30 - Lock: tie a session's pieces and move them as one
- **Changed:** `app_template.html` (state `ties`; `derive` builds
  `V.tieOf`; `unitOf` returns an item's tie first; `tieable`, `isTied`,
  `toggleTie`; `unplace` ends the tie; lock button in `sesHtml`; tied look;
  drag marks the whole tie), `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:** hovering a lecture/tutorial session that holds two or more
  pieces shows a padlock at its top right (like an aspect-ratio lock). Click
  it to tie the pieces (e.g. G8 + U5L5 + U5L6): the padlock closes and turns
  blue, the session's strip gets a blue outline, each chip's tooltip says
  "tied, moves with ...". Dragging any tied piece moves all of them, in their
  order, into another session (they may join pieces already there; the tie
  stays among its own members); double-click or x on one sends all of them to
  the store, which ends the tie. Click the padlock again to untie. Undo
  covers all of it. Labs never take part in a tie (their stream's chain
  moves them one by one); a session with only one piece (besides labs) shows
  no padlock.
- **Saved plans / exports:** the plan gains `ties: [[item ids], ...]`. Older
  plans and exported JSON have none, which `derive` treats as empty; a tie
  whose pieces are no longer all placed in one session is dropped. Exports
  do not change.
- **Checked:** in Claude's workspace: headless Chromium with real mouse
  drags (tie, drag to an empty session, x, undo, untie) on ZEIT3220 and in
  `tests/test_app_browser.py` (three flat lectures); screenshots of the
  padlock open and closed. On the owner's machine: offline tests; pages
  rebuilt.

### 2026-12-10 - 29 - Settings: Clear plan and Clear everything
- **Changed:** `app_template.html` (settings menu: "Clear the plan" renamed
  "Clear plan"; new "Clear everything", `#btnReset`, `disarmReset`,
  `defaultYear`), `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:** settings (cog) menu. **Clear plan** takes everything off the
  timetable back into the store (as before; undo brings it back).
  **Clear everything** returns the page to new: no course open, the course
  box empty, semester 1, the default year, nothing in Recent. It removes
  every `coursePlanner:*` entry this page keeps in the browser (every
  course's plan and timetable, Recent, the last course, view settings such as
  tabs, order and folds) except light / dark. It cannot be undone, so the
  first click only arms it (the item turns red and says "Click again ...
  Export plans you want to keep first"); a second click within 5 seconds
  clears. A page built for a course (`--zeit`) still opens that course again
  on its next load, with its preset, as it would in a new browser.
- **Saved plans / exports:** Clear everything deletes the browser's saved
  plans (by design); exported .json files are not touched.
- **Checked:** in Claude's workspace: headless Chromium (both items, the
  armed state, the 5-second disarm, reload afterwards shows the empty
  welcome page); `tests/test_app_browser.py` passes with a new check. On the
  owner's machine: offline tests; pages rebuilt.

### 2026-12-10 - 28 - Flat L1-L11 / T1-T11 by default; Labs after lectures, with lost labs
- **Changed:** `app_template.html` (`defaultDesign`: `useUnits: false`,
  11 flat lectures; `useTimetable` gives a new course without a preset 11
  tutorials when its timetable has tutorials; `lostDays` also lists labs and
  `earlyLabs()`; `lostList` shows the stream and "possibly"; Design...
  section order; week-1 grid tag), `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:** a course without a preset (anything but ZEIT3220 / ZEIT2208)
  now starts with lectures not organised in units: L1-L11, and T1-T11 if the
  timetable has tutorials (none otherwise, so nothing sits unplaceable in the
  store). The presets and saved plans keep their own design. Design...: the
  first section is now "Lectures + Tutorials", followed straight away by
  Labs, then assessments, other items, groups, content sessions. Labs lists
  its lost days like lectures do, one per line with the stream ("wk 5  Fri
  26 Mar  F15A  Good Friday"), and counts them ("2 + 2 possibly"). A lab in
  week 1 that runs before the course's first lecture/tutorial session is
  listed in orange as "possibly lost: LAB before any LEC" (LEC/TUT when both
  carry content), and its grid cell carries the same warning tag.
- **Saved plans / exports:** not affected; Auto-place still uses such a
  week-1 lab slot (see Open items).
- **Checked:** in Claude's workspace: `tests/test_app_browser.py` incl. the
  defaults, the section order, the lab list and the week-1 warning (ZPEM1301
  fixture with only tutorials carrying content: its Tuesday labs come before
  the first Thursday tutorial); screenshots of both Design... sections. On
  the owner's machine: offline tests; pages rebuilt.

### 2026-12-10 - 27 - Lost days as a list; --zbus ... --zpem; HTML table for Moodle
- **Changed:** `app_template.html` (Design...: `lostDays` returns records,
  `lostList`, `fitLostLists`; export menu: `buildHtmlTable`, `copyHtml`,
  Copy table for Moodle, Export HTML table), `main.py` (`build_parser`,
  `school_code`; `args.zeit` is now `args.course`), both tests, `CLAUDE.md`.
- **Behaviour:** Design... no longer runs the lost days together in one
  sentence. Lectures and tutorials each get a heading with a count and one
  entry per line ("wk 6  Thu 1 Apr  runs the Mon timetable"), in as many
  columns as whole entries fit: the column width is the widest entry, so room
  for 2.4 entries gives 2 columns and 1.7 gives 1; the list reads down the
  first column, then the next. Command line: one option per school,
  `--zbus --zeit --zgen --zhss --zint --zpem`, each taking the 4 digits
  (`--zpem 1301` is ZPEM1301; the whole code with that prefix is accepted;
  only one course at a time). `--course ZPEM1301` stays for whole codes;
  `--zeit3220` / `--zeit2208` still work. Export menu: **Copy table for
  Moodle** puts a week-by-week table on the clipboard (Week | Date | Class |
  Content | Lab | Due; one row per lecture/tutorial, with titles; lost
  classes as "No class: <why>"; a class moved by a compensation day says
  "(Monday timetable)"; reviews and class tests in bold; the Orange Book
  period as one row). It is plain HTML with inline styles and Moodle's
  `generaltable` class, so it pastes as a table into Moodle's editor (also
  Word / Outlook); plain text has tabs between cells. **Export HTML table
  (.html)** saves the same table as `<COURSE>_<YEAR>_Z<sem>_table.html`.
  The table always has every column and all classes (the All / LEC+TUT / LAB
  tabs do not filter it).
- **Saved plans / exports:** plans not affected; new exports only.
- **Checked:** in Claude's workspace: headless Chromium screenshots of the
  lost list at 1400 / 900 / 640 px (2, 2, 1 columns for 6 entries), the
  table rendered and looked at, the clipboard read back (clean HTML, no page
  styles); `tests/test_app_browser.py` and `tests/test_scrapers.py` (new
  parser checks) pass. Not checked: a real paste into Moodle (no Moodle
  here). On the owner's machine: offline tests; pages rebuilt.

### 2026-12-10 - 26 - Any UNSW Canberra course; repeated sections follow one
- **Changed:** `unsw_timetable.py` (`CANBERRA_SCHOOLS`, `CANBERRA_CODE_RE`;
  `classify_activity` knows seminar and workshop), `main.py` (`--course`, an
  alias of `--zeit`; `course_code` takes any Z code; `GENERIC_CONTENT`;
  `lead_sections`; `build_schedule` marks follower blocks; clearer "no class
  times" message), `ics_export.py` (followers do their lead's plan; UIDs of
  classes without a session carry their section), `course_app.py` (code
  check), `app_template.html` (the same rules in JS: `classify`,
  `leadSections`, `buildSchedule` returns `extra` and `leads`,
  `classEvents` writes `extra`; grid head and "n sections not held" tag;
  Design... "Plan by" select, `design.lead`; course form school links and
  code check; "no class times yet" message; status line names the kinds),
  new `tests/fixture_timetable_multi.html`, both tests, `CLAUDE.md`.
- **Behaviour:** any UNSW Canberra course opens: ZBUS, ZEIT, ZGEN, ZHSS,
  ZINT, ZPEM + 4 digits (`python main.py --course ZPEM1301`; `--zeit 3220`
  still works; 4 digits alone still mean ZEIT). Other codes (COMP1511) are
  refused with that list: the planner knows only the Canberra calendar. The
  course form links each school's course list on the timetable site for the
  chosen year. Activities: Lecture, Tutorial, Laboratory as before, plus
  Seminar and Workshop (SEM / WKS); anything else with times ("Other", e.g.
  ZPEM1301's help sessions) is OTH. A course without a profile plans
  whichever of lectures, tutorials, seminars and workshops it has. **Repeated
  sections** (the owner's choice: "plan once, sections follow"): when a
  content activity runs in more than one section (ZHSS1201: 8 tutorial
  sections; ZPEM1301: 5), only one section, the lead, has sessions in the
  grid; the lead is the section that meets first in the week unless Design...
  > "Plan by" picks another. Its column head says "H14A 14:10-15:00 · +4
  sections" (all of them in the tooltip); a week in which a holiday takes
  other sections shows "n sections not held". Labs keep their own streams as
  before. The .ics has every section: a following section's class names the
  lead's plan of that week ("Same as section H14A this week"), and classes
  nobody plans (OTH, unticked kinds) are in it too, as on the Python side.
  A course page that lists the course but no times yet (most Z2 and
  postgraduate courses on 2026-12-10 show only "Course Enrolment" / "Distance
  Delivery") now says so instead of "is it the right page?".
- **Saved plans / exports:** the design gains `lead: {activity: section}`
  (empty for older plans; `normaliseDesign` fills it). ZEIT3220 / ZEIT2208:
  nothing changes (single sections); their Python .ics is byte for byte the
  same as before (checked). The UID of a class without a planner session now
  has its section (`<tag>-<activity>-<section>-<date>-<HMM>`); no ZEIT course
  had such classes.
- **Checked:** in Claude's workspace: offline tests incl. the new multi-section
  checks (leads, overrides, follower and help-session events, unique UIDs);
  `tests/test_app_browser.py` incl. ZPEM1301 sessions and .ics UIDs equal to
  the Python side, the Friday column after "Plan by F12A", headless
  screenshots of the grid and Design...; refusal of COMP1511 on the command
  line and in the page; a page with only enrolment. On the owner's machine:
  offline tests; all pages rebuilt. No other school's page has been
  downloaded by the owner's Python yet (see Open items).

### 2026-12-10 - 25 - GitHub Pages: index.html forwards to the planner
- **Changed:** new `index.html` (a few lines: forwards to
  `course_planner.html`), `CLAUDE.md` (GitHub section). Pushed.
- **Behaviour:** the owner turned on GitHub Pages for the repo. The site
  root https://andreysalenin.github.io/course_planner/ gave 404 because
  Pages serves `index.html` there and the repo had none; the planner itself
  was already at .../course_planner.html. The root now opens the planner.
- **Saved plans / exports:** plans are saved per page address (browser
  storage), so a plan made on the Pages copy stays there; JSON export /
  import moves it between copies.
- **Checked:** .../course_planner.html loaded on Pages before the change;
  the root checked again after the push (see the chat; Pages takes a minute
  or so to rebuild).

### 2026-12-10 - 24 - Pushed to GitHub (andreysalenin/course_planner)
- **Changed:** new `.gitignore`; `tests/test_app_browser.py` skips (with a
  note on how to download them) when the ZEIT3220 / ZEIT2208 timetable pages
  are not in `cache/`; `CLAUDE.md` (the repo). No planner or engine change.
- **Behaviour:** the project is on GitHub, public:
  https://github.com/andreysalenin/course_planner, branch `main`, one
  commit. In the repo: the Python files, both templates, `requirements.txt`,
  `CLAUDE.md`, `CHANGELOG.md`, `tests/` (without the `-1` copy),
  `course_planner.html` (the page to share), and from `cache/` only
  `academic_calendar.html` with an `index.json` that lists just that page
  (so the page shows its real download date). Left out on the owner's
  choice: the downloaded timetable pages, the generated ZEIT pages, .ics,
  classic pages and PDFs, `Claude outputs/`, `.venv`, `.idea`, the `-1`
  copies. The commit was made in Claude's workspace from copies of the
  files, not from this folder: this folder is not a git checkout.
- **Saved plans / exports:** not affected.
- **Checked:** a copy of exactly what was committed: `tests/test_scrapers.py`
  passes, `python main.py --offline --no-open` builds `course_planner.html`,
  `tests/test_app_browser.py` prints its SKIP note; with the two timetable
  pages added it passes in full. On the owner's machine: offline tests.

### 2026-12-10 - 23 - A lecture's own colour, or a gradient
- **Changed:** `app_template.html` (`design.paint`, `GRADS`, `paintOf`,
  `gradCls` / `colVars` used by every tile and chip; the palette pop-over
  gains a Gradient row and "Back to the unit colour"; lecture squares in
  Design... open it), `tests/test_app_browser.py` (own colour and gradient),
  `CLAUDE.md` (model). Pages rebuilt.
- **Behaviour:** in Design..., click a lecture's square (U1L3, or L3 with
  flat lectures) to give that one lecture its own colour (the palette or a
  custom colour) or one of 8 vibrant gradients (the Design button's red to
  blue, Sunset, Ember, Lagoon, Lime, Aurora, Violet, Rose). A square with its
  own colour carries a small dot; the pop-over then offers "Back to the unit
  colour" (or "lecture colour" for flat lectures). Changing the unit colour
  leaves lectures with their own colour alone. A gradient piece has no
  border and white text in the grid, the store and the group list, and the
  gradient drifts a little under the pointer. Custom items (Other) can take a
  gradient from their colour dot too. The PDF and .xlsx have no gradients:
  they use the gradient's middle colour.
- **Saved plans / exports:** the design gains `paint: {item id: "#rrggbb" |
  "grad:<name>"}`; `normaliseDesign` gives older plans and exported JSON an
  empty one, so they import unchanged. An override is kept by item id, so a
  lecture removed by lowering the count gets its colour back if the count
  goes up again; L<n> and U<u>L<n> are separate ids.
- **Checked:** in Claude's workspace (headless Chromium): ZEIT3220 by hand
  (gradient on U1L3, colour on U2L1, a gradient set then reset on U1L5,
  flat L4, undo; light and dark screenshots; PDF and xlsx still build);
  `tests/test_app_browser.py` passes including the new check (flat lectures,
  survives reload, reset). On the owner's machine: offline tests; all three
  pages rebuilt. Not done: reviews and tutorials have no square of their own
  in Design..., so they cannot be painted yet.

### 2026-12-10 - 22 - Separate / Sequential column order; lecture, tutorial and lab accents
- **Changed:** `app_template.html` (`gridCols` sorts and marks gaps, `colCls`,
  `orderOf`, `setOrder`; column bands `.colbg`; accent colours `--acc-lec`,
  `--acc-tut`, `--acc-lab` for light and dark; `buildPdf` takes the page's
  column order), `tests/test_app_browser.py` (order and accents),
  `CLAUDE.md` (grid). Pages rebuilt.
- **Behaviour:** a toggle at the right of the tab bar, **Separate |
  Sequential**. Separate (default) is entry 21's order: lectures and
  tutorials together, then the labs. Sequential puts every class column in
  the order it runs in the week (weekday, then start time), e.g. ZEIT2208:
  Mon LEC, Tue lab, Wed TUT, Fri lab; ZEIT3220: Tue LEC, Wed lab, Thu lab,
  Thu LEC. Switching slides each column from its old place to its new one
  (320 ms). A wider gap marks where the labs start (Separate) or where a new
  weekday starts (Sequential). Remembered (`coursePlanner:ui`, key `order`).
  The All | LEC+TUT | LAB tabs work in both orders (LEC and TUT stay one
  group for them). The PDF uses the same column order; the .xlsx and .tex do
  not change. Each class column is now a tinted band in its accent with a
  heading in the same colour and a 4px top line: lectures slate (white in
  dark mode), tutorials violet, labs blue; the LEC / TUT / LAB tag inside a
  session takes the accent too. Entry 21's lab heading blue came from a
  duplicated style attribute (the intended lab colour was ignored); it is now
  the lab accent on purpose.
- **Saved plans / exports:** plans not affected. PDF column order follows
  the toggle.
- **Checked:** in Claude's workspace (headless Chromium): both courses,
  light and dark, Separate / Sequential, mid-slide, LEC tab in Sequential;
  PDF in Sequential rendered and looked at; `tests/test_app_browser.py`
  passes. On the owner's machine: offline tests; all three pages rebuilt.

### 2026-12-10 - 21 - Lecture/tutorial and lab columns; tabs All | LEC+TUT | LAB
- **Changed:** `app_template.html` (`paintGrid` rewritten with `gridCols`,
  `cellHtml`, `whyNot`; new `setView` / `paintViewSeg`; a tab bar `#gbar`
  above the grid), `tests/test_app_browser.py` (columns and tabs),
  `CLAUDE.md` (layout). Pages rebuilt.
- **Behaviour:** the grid no longer has one column per weekday mixing
  lectures, tutorials and labs. Columns are now: Wk | one per timetabled
  lecture/tutorial (weekday and type, e.g. "Monday - LEC", "Wednesday - TUT",
  with time and room in the head) | one per lab stream ("Lab T10A") |
  Assessment | Calendar (holidays, compensation days, study recess), the same
  columns as the PDF. A class moved by a compensation day sits in its own
  column with "held Wednesday (Fri timetable)" in blue; a week with no class
  shows why (holiday, "Mon timetable: Thu classes not held", study week) and
  the struck-out class. Tabs above the grid, sticky under the toolbar:
  **All | LEC+TUT | LAB** (the middle tab is named from the course's types:
  "LEC" for ZEIT3220, "LEC+TUT" for ZEIT2208). The other kind's columns fold
  away to nothing and the rest stretch into the room, in one 320 ms glide
  borrowed from the F1 sliders page's Qpos / Rpos tabs (Rpace / Qpace fold);
  while it glides a folding column keeps its content's width and is clipped
  and faded, not squeezed. Arrow keys move along the tabs. The tab is
  remembered (`coursePlanner:ui`, key `view`). A course with only one kind
  has no tabs. Drops, borders and everything else work as before in every
  view; a store item can still be dropped into a lecture with the labs folded.
- **Saved plans / exports:** not affected (layout only).
- **Checked:** in Claude's workspace (headless Chromium): both courses, light
  and dark, screenshots of All / LAB / LEC and mid-fold;
  `tests/test_app_browser.py` passes including the new check (heads, every
  session in its kind's column, folding, remembered after reload, a store
  drop with lectures folded). On the owner's machine: offline tests pass; all
  three pages rebuilt. Not run: Firefox / Safari (both animate
  grid-template-columns in current versions; older ones would switch without
  the glide).
- **Note on entry 20:** its "Left in the folder" still holds:
  `app_template-1.html` and `tests/test_app_browser-1.py` are older downloads
  and now differ from the current files; still unread by anything.

### 2026-12-10 - 20 - Export PDF (A4)
- **Changed:** `app_template.html` (PDF writer and A4 layout, menu item),
  `tests/test_app_browser.py` (the PDF is one A4 page), `CLAUDE.md` (exports).
  Built in Claude's workspace on 9 Dec while the owner's computer was offline;
  written back on 10 Dec after checking that `app_template.html` and the test
  were still exactly entry 19's.
- **Behaviour:** export menu (download icon) > Export PDF (A4) downloads
  `<COURSE>_<YEAR>_Z<sem>_A4.pdf`: the whole semester on one A4 landscape
  page. Rows are weeks (the Orange Book period a band); columns are each
  timetabled lecture/tutorial weekday (pieces as boxes sized by minutes, label
  and minutes, the date above, a class moved by a compensation day in blue),
  each lab stream, Assessment, calendar notes. Days with no class are grey
  with the reason. Grouped pieces carry a dark line on top. Footer: colour key
  and anything still in the store (in red). The page writes the PDF itself
  (no library, no network): standard Helvetica fonts, labels fitted from the
  font metrics.
- **Saved plans / exports:** not affected; new export only.
- **Checked:** in Claude's workspace (headless Chromium): both courses after
  Auto-place, PDFs checked with qpdf and pdfinfo (1 page, 842 x 595 pt) and
  rendered with pdftoppm and looked at; `tests/test_app_browser.py` passes. On
  the owner's machine: offline tests; all pages rebuilt.
- **Left in the folder:** `app_template-1.html` and `tests/test_app_browser-1.py`
  are the owner's downloads of the same two files (identical bytes); nothing
  reads them.

### 2026-12-09 - 19 - Week strip removed; tutorials as items, with skippable numbers
- **Changed:** `app_template.html`, `tests/test_app_browser.py`, `CLAUDE.md`.
- **Behaviour:**
  - The week strip in the toolbar (entry 16, item 3) is gone: the owner found it
    added nothing (clicks on weeks already on screen did nothing visible, and
    weeks 11-13 could not reach the top). The over-full link in the grey status
    line still jumps to a problem.
  - Design... > Lectures: a Tutorials count per unit (U1T1, U1T2 ...) or, with
    units off, a list (T1, T2 ...), with optional titles. Click a tutorial
    number to skip it: the count stays, later numbers move up (11 tutorials
    with T9 skipped: T1-T8, T10-T12). The dialog lists the lecture and tutorial
    days the calendar takes away (ZEIT2208 2027: lectures wk 3, wk 8;
    tutorials wk 9), to show which number to skip.
  - With tutorials declared, tutorial sessions carry content and Auto-place
    puts lectures in lecture sessions and tutorials in tutorial sessions (one
    each, in order). Without tutorials (the presets) nothing changes: ZEIT2208
    still runs its lectures over both kinds of session.
- **Saved plans / exports:** older plans get no tutorials. Exports list
  tutorials (kind "tutorial" in the spreadsheet).
- **Checked:** headless Chromium in Claude's workspace: no week strip; ZEIT2208
  with 11 lectures + 11 tutorials (T9 skipped) auto-placed with T10 in week 10
  and no mixing (now in `tests/test_app_browser.py`); per-unit tutorials with
  U2T2 skipped; the preset's Auto-place unchanged (45 placed, 3C / DEMO3 left).
  Offline tests on the owner's machine; all pages rebuilt there. Found and fixed
  on the way: a CSS class name that would have restyled the grid's lost-class tags.

### 2026-12-09 - 18 - The planner page gets the classic planner's rules, in general form
- **Changed:** `app_template.html` (positions, groups, lab order, Auto-place,
  designer sections, XLSX + TeX export with the classic writer), `course_app.py`
  (presets turn the `courses.py` rules into positions and groups),
  `tests/test_app_browser.py`, `tests/test_scrapers.py`, `CLAUDE.md` (the page's
  own must-not-regress list). Answers the owner: "not regressions, a different
  home".
- **Behaviour:**
  - Gs and Qs: position (opens the session / anywhere / closes it) and
    "spread" (Auto-place gives one per session, evenly). Other items (Design...
    > Other items, or the store) have a length, a position and an Auto-place
    place (first session, last session, after the lectures).
  - Groups (Design... > Groups): pieces made by the design that always share
    one session, in order, and move together; each with a length, "usual", or
    "rest". Grouped pieces show a line along their top; a store tile says what
    it moves with.
  - Labs keep their order per stream: a drop before an earlier lab is refused
    with a message; moving one later pushes the chain, moving one earlier pulls
    it up; "Keep streams in step" (default on) is the classic "miss".
  - Export: spreadsheet (.xlsx: grid by minutes + list) and LaTeX (.tex).
  - ZEIT3220 preset: INTRO opens the first session, Gs open sessions and are
    spread, G11 + G12 + CLOSE on the last day (G12 takes the rest, 70 min),
    U5L7 + U5L8 + REVIEW 5 (30/30/50), U2L2 + U2L3 + U2L4 in one session, CEA
    after the lectures. Auto-place places all 79 items; labs skip weeks 6 and 9.
    ZEIT2208: R_n + G_n groups (90 + 20); 3C and DEMO3 do not fit in either
    stream, as in the classic planner.
- **Saved plans / exports:** older plans load (missing fields get defaults:
  positions "anywhere", no groups, streams in step); checked with a plan
  exported by entry 13's page.
- **Checked:** headless Chromium in Claude's workspace with the built pages:
  Auto-place results above; a G dropped last still opens its session; groups
  move, leave and come back as one; refusal message; push and pull of the Wed
  stream keep the order; the designer's new controls (positions, items,
  groups, rest); XLSX opened with openpyxl, TeX compiled with pdflatex (1
  page); older plan import. `tests/test_app_browser.py` and the offline tests
  pass; all pages rebuilt on the owner's machine. Found and fixed on the way:
  typing an item's name then clicking its minutes box lost the minutes.

### 2026-12-09 - 17 - main.py writes the new planner; the old one is --classic
- **Changed:** `main.py` (new command line), `course_app.py` (`build_app(...,
  initial, plan)`), `app_template.html` (opens the course it was built for),
  tests (`--zeit` codes, plan kinds, a page built for ZEIT2208), `CLAUDE.md`
  (rewritten "What this is", files, commands; the must-not-regress list is
  now marked as the classic planner's).
- **Behaviour:** `python main.py --zeit 3220` / `--zeit 2208` write
  `ZEIT3220_2027_Z1_planner.html` / `ZEIT2208_...` as the NEW planner (store,
  designer, .ics), opening on that course with its timetable and its design
  from `courses.py`. `--zeit 1234` works for any code (empty design; lectures
  and tutorials carry content); no timetable page = an error with a hint.
  `--sem 1|2` picks the semester. No `--zeit` writes `course_planner.html`
  (blank; was `--app`, which still works). `--serve` unchanged. `--plan` takes
  a plan exported from the planner (used once; later edits in the browser win).
  `--zeit 3220 --ics` as before (`--ics` now needs `--zeit`). The old page is
  `--classic` and writes `..._classic.html`; `--zeit3220` / `--zeit2208` still
  work. **Not carried over to the new page** (still in `--classic`): ZEIT3220's
  Gs opening each day / 2 on the last day, the U5L7+U5L8+REVIEW 5 group, the
  Unit 2 switch, the fixed lab order per stream, XLSX and TeX export, and plans
  saved in the classic page's browser storage. Supersedes entry 13's "the
  per-course planners are unchanged by it".
- **Saved plans / exports:** plans saved in the classic page stay there
  (open `..._classic.html`). The new page keeps its own per course.
- **Checked:** on the owner's machine: every command-line case (no --zeit,
  3220, 2208, 9999 offline and online, a bad code, --ics with and without
  --zeit, --classic for both, --zeit3220); offline tests. In Claude's
  workspace (headless Chromium): built pages open on their course with the
  right items (79 / 49); a plan saved in the browser survives rebuild and
  reload; `--plan` used once, refused for another course;
  `tests/test_app_browser.py` passes. Not checked: a live download of a
  course code that does not exist (the owner's run will show UNSW's answer).

### 2026-12-09 - 16 - Generic planner: easier to find your way around
- **Changed:** `app_template.html`; `CLAUDE.md` (layout). Structure borrowed from
  the owner's F1 postmortem page; colours (light and dark) unchanged.
- **Behaviour:**
  1. The title is the course switcher: "ZEIT3220 Engineering Electromagnetics
     ▼" opens a pop-over with course, S1/S2, year, Open and Recent. The status
     is the grey line under it ("2027 Semester 1 - 24 lectures - 24 labs -
     15 of 79 in the store - timetable ..."). Supersedes the separate status
     line of entry 14. With nothing open, the same form is on the welcome page.
  2. One toolbar row that never wraps (checked down to 820 px): Design,
     Auto-place (moved from the store), undo/redo icons, the weeks, and four
     icons: help, export/import (was File), light/dark (was the Dark switch),
     settings (Bring in the timetable again, Clear the plan (moved from the
     store), where the timetable and calendar came from).
  3. A week strip in the toolbar: 1..13, the Orange Book period as a bar, SW
     for a study week. Click to jump; the week at the top of the page is
     marked as you scroll; a dot marks a week with an over-full session, a
     line one with a take-home test.
  4. Store: All / Left toggle (replaces "Hide placed"); sections Lectures,
     Tests & pieces, Labs, Other fold up and show "n of m left"; the help
     sentences became info marks (hover or click). Folds and Left are
     remembered.
  5. One button style: outlined boxes and icons; Design is the one coloured
     control. Smaller screens: the grid's columns and the store narrow first
     (fits at 1024 px; it used to run under the store below about 1270 px),
     then the page scrolls sideways.
- **Saved plans / exports:** not affected.
- **Checked:** headless Chromium in Claude's workspace: `tests/test_app_browser.py`
  passes; toolbar on one row at 1440/1024/820; week jump and marking; break
  bar; course pop-over open/Esc/click-away, switch course from it, Recent;
  file and settings menus one at a time; help and info marks (hover, click;
  a click on a mark in a section header does not fold it); Left; fold; dark
  icon; all three remembered over a reload; Design dialog still opens; no
  grid/store overlap at 1440/1280/1024/820. On the owner's machine: offline
  tests; both per-course planners and `course_planner.html` rebuilt.

### 2026-12-09 - 15 - Generic planner works without Python (copy and paste)
- **Changed:** `app_template.html` (paste reader, three-step card, helper only
  when it serves the page), `course_app.py` (a failed download answers 200
  with ok: false instead of 502), `tests/test_app_browser.py` (plain-text paste
  of both courses), `CLAUDE.md`.
- **Behaviour:** `course_planner.html` can be sent to anyone and used with no
  Python. Open shows: (1) a button that opens the course's timetable page,
  (2) Ctrl+A, Ctrl+C there, (3) Ctrl+V back in the planner (Cmd on a Mac).
  The paste box is focused when you come back; a paste anywhere on the page
  works, ordinary pastes into the course box are left alone, and a paste that
  is not a timetable page is refused with a hint. The pasted page decides the
  course and year (the boxes are corrected, with a note). Dropping a saved page
  still works. With `--serve` nothing changes: the helper fetches as before;
  if it cannot, the same three steps appear. A page opened from disk no longer
  tries 127.0.0.1:8765. Entry 13's "drop a saved page" fallback is now second
  choice to the paste.
- **Saved plans / exports:** not affected.
- **Checked:** on the owner's machine (built-in browser): the real ZEIT2208
  page copies as tab-separated rows with the year in "Offering Period"; the
  public CORS proxies allorigins, corsproxy.io, codetabs, cors.eu.org,
  everyorigin, thingproxy, cors.lol and whateverorigin all failed (dead,
  blocked or 401). In headless Chromium in Claude's workspace: a real Ctrl+A /
  Ctrl+C on the cached page and Ctrl+V in the planner (48 sessions, as
  fetched); plain-text-only paste for both courses gives exactly
  `build_schedule`'s sessions (now in `tests/test_app_browser.py`); wrong
  course and year in the boxes corrected; non-timetable paste refused; helper
  path and helper-cannot-download path. On the owner's machine: offline tests;
  both per-course planners and `course_planner.html` rebuilt. Not checked: a
  real paste in the owner's Chrome, Edge, Firefox or Safari.

### 2026-12-09 - 14 - Generic planner: status on its own line, colourful Design button
- **Changed:** `app_template.html` only.
- **Behaviour:** the status text ("24 content sessions - 24 lab sessions -
  ... - timetable ...") moved from the control row to a line of its own under
  it. It is one line high whether or not a course is open, never wraps (long
  text ends in "..."), so it can no longer push Design / File / Dark onto a
  second line. The File menu opens to the left of its button as before, but
  to the right when that would run off the screen. Design... is now a
  red-magenta-blue gradient button with a star, drifting on hover; grey while
  no course is open.
- **Saved plans / exports:** not affected.
- **Checked:** headless Chromium at 1600, 1280, 1024 and 800 px wide, with a
  course open: controls on one line down to 1024 px (at 800 only the Dark
  switch wraps); File menu fully on screen at every width;
  `tests/test_app_browser.py` passes. On the owner's machine: offline tests,
  both per-course planners and `course_planner.html` rebuilt.

### 2026-12-09 - 13 - Generic course planner (any course, in the page)
- **Changed:** new `app_template.html` (the page), `course_app.py` (build
  with the calendar built in; local helper), `tests/test_app_browser.py`;
  `main.py` (`--app`, `--serve`); `tests/test_scrapers.py` (presets and
  calendar years); `CLAUDE.md`. Design language borrowed from the owner's
  UNSW program builder (toolbar, yellow bar, side pane, dialogs, switches,
  palette).
- **Behaviour:** `python main.py --serve` opens a planner at
  http://127.0.0.1:8765/. Course code + S1/S2 + year, Open: the timetable is
  fetched through the helper (cached in `cache/`), the built-in calendar is
  applied (holidays, compensation days, Orange Book period), and the semester
  shows as weeks x weekdays with an Assessment column. The **store** on the
  right (replaces the tray) holds every item: lectures by unit (tight squares,
  title beside them when set), reviews, class tests, Gs, Qs, take-home tests,
  labs per stream, items added on the spot. Drag onto a session to place, drag
  back (or double-click / x) to remove; a drop where an item may not go does
  nothing. Pieces in a session share its time on a 5-minute grid; borders drag
  in 5-minute steps. The **Design...** dialog sets: units on/off, number of
  units, lectures per unit (or L1..Ln), unit and lecture titles, reviews,
  numbers and lengths of class tests / Gs / Qs, number of THTs, labs, study-
  week lab slots, which activities carry content, and every colour (palette).
  Auto-place fills lectures/reviews in order (N per session) and labs in order
  per stream; Clear empties the plan. Undo/redo, dark mode, JSON export/import,
  and **.ics export** (same UIDs, times and calendar events as `--ics`, plus
  an all-day event per placed THT). Without the helper the page explains it and
  takes a dropped, saved timetable page instead.
- **Saved plans / exports:** new page, own storage
  (`coursePlanner:<COURSE>:<YEAR>:<SEM>` in localStorage). The per-course
  planners, their saved plans and the fingerprint are untouched.
- **Checked:** offline tests on the owner's machine; both per-course planners,
  both .ics and `course_planner.html` rebuilt there; the helper run there
  against the owner's cache (page 0.14 s, ZEIT2208 timetable from cache). In
  Claude's workspace, headless Chromium with the real cached pages: ZEIT3220
  and ZEIT2208 sessions identical to `build_schedule`; .ics identical to
  `ics_export` (UIDs, times, calendar text); real mouse drags (store to
  session at a position, refusal, border, back to store, lab into LEC with -R,
  cross-stream refusal, undo); designer (counts, titles, colour, units off);
  page from disk with and without the helper; dropped page; wrong semester;
  JSON round trip; reload. The CORS refusal was observed in the owner's
  built-in browser. Not checked: a live timetable download through the helper
  (the UNSW site is unreachable from Claude's shells), Firefox/Safari, the
  owner's Windows Chrome.

### 2026-12-09 - 12 - Calendar file (--ics)
- **Changed:** new `ics_export.py`; `main.py` (`--ics`, `OUTPUT_ICS`,
  `write_ics()`; `--plan` is now read before the output is chosen, same effect
  on the HTML); `tests/test_scrapers.py` (ics section); `CLAUDE.md`.
- **Behaviour:** `python main.py --ics [--zeit2208]` writes
  `<COURSE>_<YEAR>_<TERM>.ics` instead of the planner (no browser opened).
  It holds one timed event per class that really runs, in Canberra time.
  Lost classes are left out, and classes on a compensated day are on their
  compensation day with a note. It also holds all-day events: "S1 Week n",
  "Orange Book period (mid-semester break)" (3-18 Apr 2027, between weeks 6
  and 7), each holiday ("(no classes)" on teaching days), each compensated day
  and its "Monday/Friday timetable" day, the study recess and the exams.
  Semester 2 compensated days are left out. With `--plan plan.json` (an
  export from the planner) each event also names its content, e.g.
  "ZEIT3220 Lecture: INTRO, U1L1, U1L2" with 15:10-15:30 INTRO ... in the
  description, and "ZEIT2208 Lab 2C (Fri F15A)". A plan for another course
  / year / term is refused with a message. 2027: ZEIT3220 48 classes,
  ZEIT2208 46, 30 calendar events each.
- **Saved plans / exports:** not affected; the planner is unchanged. The .ics
  reads the `schedule` block that the JSON export already contained.
- **Checked:** offline tests (new ics section) on the owner's machine; both
  planners and both .ics rebuilt there from the owner's cached pages. Both
  .ics files parsed with the `icalendar` library (unique UIDs, lines folded,
  times +11:00 before 4 Apr and +10:00 after). `--plan` checked in Claude's
  workspace with plans exported from both generated planners in headless
  Chromium; that run also checked a study-week DEMO3 and a wrong-course plan.
  Not checked: importing into Outlook / Google Calendar. Assumption, not
  confirmed by the owner: "Orange Book period" = the calendar's mid-semester
  break.

### 2026-12-08 - 11 - Thursday is "R"
- **Changed:** `planner_template.html` (`DAY_LETTER`; the stream suffix now comes
  from it); `CLAUDE.md` notes the convention.
- **Behaviour:** a lab held in a LEC/TUT slot takes the owner's weekday letter:
  M T W R F. ZEIT3220's Thursday stream now shows e.g. QUCS-R (it was QUCS-T).
  ZEIT2208 (Tuesday and Friday streams) is unchanged: -T and -F.
- **Saved plans / exports:** shape unchanged; the suffix is worked out when the
  page draws, so existing plans simply show the new letter.
- **Checked:** headless-Chromium script: both ZEIT3220 streams' QUCS in one
  lecture (QUCS-W, QUCS-R), ZEIT2208 still 3C-T / 3C-F; offline tests; both
  planners rebuilt from the owner's cached pages.

### 2026-12-08 - 10 - Any lab can go into a LEC/TUT slot
- **Changed:** `planner_template.html` (the DEMO-only restriction removed from
  `dropTracks`, `applyDrop` and the item's Place list); `CLAUDE.md` rule updated.
- **Behaviour:** every lab, not only demos, can be dragged into a lecture or
  tutorial session, shown with its stream suffix (3C-T, 2A-F) at an equal share
  of one slot. Supersedes the "A/B/C labs cannot" part of entry 8. The chain
  order within lab sessions is unchanged, and a lab still cannot go to another
  stream's lab session.
- **Saved plans / exports:** no change of shape (`host`, as in entry 8).
- **Checked:** headless-Chromium script on both courses: 3C of both streams side
  by side in the Wed 2 Jun tutorial with DEMO3 of each stream in week 14 (all
  checks pass, nothing left in the tray); an ordinary lab into an occupied
  lecture and back by its dot; out-of-order drop in lab sessions still refused.
  Both planners rebuilt from the owner's cached pages.

### 2026-12-08 - 9 - Project notes
- **Changed:** added `CLAUDE.md` (working rules) and this `CHANGELOG.md`.
- **Behaviour:** none.
- **Saved plans / exports:** not affected.
- **Checked:** facts in both files against the folder as it was at about
  05:45 UTC.
  The owner's own run at 16:36 local had downloaded the real ZEIT2208 timetable
  page, so `ZEIT2208_2027_Z1_planner.html` is built from live data.

### 2026-12-08 - 8 - Demos in LEC/TUT slots, full-width columns
- **Changed:** `planner_template.html` only.
- **Behaviour:** a lab named DEMO... can be dropped into a lecture or tutorial
  session; A/B/C labs cannot. There it shows as DEMO3-T / DEMO3-F and takes an
  equal share of one slot, so both streams' demos fit side by side. Drag it back
  to its lab sessions or click its dot to return it. A demo placed before the
  lab that precedes it in its chain is listed under things to check. Weekdays
  that receive a moved lecture or tutorial are as wide as regular LEC/TUT days;
  the "lost" marker beside a moved-in class is a small tag. Dropping on a session
  the item may not go to now does nothing (it used to keep the last valid
  preview).
- **Saved plans / exports:** new optional item field `host`. Exports carry the
  suffixed label inside the session.
- **Checked:** headless-Chromium scripts on both courses (refusal of 3C, two
  demos in one tutorial, return to week 14, popover, export, reload, import);
  earlier ZEIT3220 scripts re-run.

### 2026-12-08 - 7 - Lab chains per stream, study week
- **Changed:** `planner_template.html`, `main.py` (`build_schedule(...,
  study_week_labs)`), `courses.py` (`study_week_labs`, on for ZEIT2208),
  `tests/test_scrapers.py`.
- **Behaviour:** within a stream the lab order is fixed. Dragging a lab later
  moves it and everything after it; dragging onto an earlier free or "miss"
  session pulls the chain up; a drop that would break the order is refused. An
  added (custom) lab joins the chain where it is dropped. Week 14 (study recess)
  shows each stream's usual lab slot, closed until used, plus an Assessment cell.
- **Saved plans / exports:** week 14 appears in XLSX, TeX and JSON.
- **Checked:** offline tests; headless-Chromium scripts on both courses.

### 2026-12-08 - 6 - Independent lab streams
- **Changed:** `planner_template.html`, `main.py` (stream `key` on lab records
  and blocks).
- **Behaviour:** each lab stream has its own copy of the labs and its own
  sessions; moving one stream leaves the other alone. Unplaced labs are tagged
  with their stream. The checks list notes weeks where streams differ.
- **Saved plans / exports:** plans saved with shared labs are converted on load
  (`migrateLabs`). Exports list each stream's lab separately.
- **Checked:** headless-Chromium scripts, including import of a plan exported
  before this change.

### 2026-12-08 - 5 - Course profiles and ZEIT2208
- **Changed:** new `courses.py`; `main.py` (profiles, `--zeit3220` default,
  `--zeit2208`, `--year`, content sessions of several types, classes on a
  compensated day shown as moved instead of lost); `planner_template.html`
  (LEC/TUT labels, G after its review, optional Intro/Close, lab colours);
  `tests/` (ZEIT2208 fixture and schedule test).
- **Behaviour:** ZEIT2208 planner: 18 lectures (4/5/5/4) one per session over
  11 Monday lectures and 12 Wednesday tutorials, a review per unit, G1-G3 after
  the reviews of units 1-3, labs 1A..DEMO3 on the Tuesday and Friday streams.
- **Saved plans / exports:** the ZEIT3220 fingerprint was kept unchanged, so its
  saved plan carried over. Exports name the session type.
- **Checked:** offline tests; headless-Chromium scripts on both courses; the
  readers run against the owner's real cached pages for ZEIT3220 and the
  calendar (2026 and 2027, both semesters).

### 2026-12-08 - 4 - Page cache
- **Changed:** new `page_cache.py`; `main.py` (`--force`, `--offline`);
  `unsw_calendar.py` split into `download_page()` (Playwright) and
  `parse_calendar()` (BeautifulSoup); `unsw_timetable.py` gained
  `parse_course()`.
- **Behaviour:** pages are saved in `cache/` and reused on every run; nothing is
  downloaded again without `--force`. A failed or unreadable refresh keeps the
  old copy.
- **Saved plans / exports:** not affected.
- **Checked:** offline tests for each cache case. The owner's run at 14:21 local
  downloaded and read both real pages.

### 2026-12-08 - 3 - Same-day group and draggable lengths
- **Changed:** `planner_template.html`, `main.py` (then `SAME_DAY`, now
  `same_day` in `courses.py`).
- **Behaviour:** U5L7 + U5L8 + REVIEW 5 always share one day (30 + 30 + 50) and
  move together. The border between two pieces can be dragged in 5-minute
  steps; double-click a border or use "Reset lengths" to go back. Automatic
  splits land on the 5-minute grid (three in a day: 35 / 35 / 40).
- **Saved plans / exports:** new optional item fields `min`, `group`; per-session
  `gmin`. The fingerprint changed again (same-day groups became part of the
  content), so plans saved before this entry started fresh.
- **Checked:** headless-Chromium scripts.

### 2026-12-08 - 2 - Defaults, G count, break band, dark mode
- **Changed:** `planner_template.html`, `main.py` config.
- **Behaviour:** G / Intro / Close default to 20 minutes. "Number of Gs" stepper
  (default 12; last day always 2; the last G takes the balance). Sessions use
  the full 1 h 50 min; the break is a toggleable band. One view only (the
  bird's-eye view was removed). Light and dark themes.
- **Saved plans / exports:** the fingerprint changed here, so plans saved
  before this entry started fresh.
- **Checked:** headless-Chromium scripts in both themes.

### 2026-12-08 - 1 - First version (ZEIT3220)
- **Changed:** created `main.py`, `unsw_timetable.py` (re-implemented from the
  owner's weekly-timetable script), `unsw_calendar.py`, `planner_template.html`,
  `requirements.txt`, `tests/`.
- **Behaviour:** `python main.py` writes an interactive weekly planner for
  ZEIT3220 2027 Z1: lecture days after holidays and compensation days, drag and
  drop with live re-flow, per-day G and slot controls, tray, undo/redo, checks,
  export to JSON / XLSX / TeX, import of JSON.
- **Saved plans / exports:** first version.
- **Checked:** headless-Chromium scripts; XLSX opened with openpyxl and
  LibreOffice; TeX compiled with pdflatex. The owner's run at 13:55 local did
  the first live download of both pages.
