"""Browser test of the generic course planner (course_planner.html).

    python tests/test_app_browser.py

Needs Playwright with Chromium and the saved pages in cache/
(academic_calendar.html and the ZEIT3220 / ZEIT2208 timetables); skipped,
with a note, when either is missing.
Builds the page into a temporary folder, opens it from disk, feeds it each
cached timetable page, and checks that

  * its sessions are exactly the ones main.build_schedule() finds,
  * auto-place, a drag from the store, a border drag and undo work,
  * its .ics has the same UIDs, times and calendar events as ics_export.py,
  * a course from another school (fixture: ZPEM1301's class list) works the
    same, its repeated tutorial sections following one lead section; a new
    course starts with flat L1-L11 / T1-T11; Design... lists lost labs, and
    week-1 labs before any lecture/tutorial as possibly lost,
  * lectures/tutorials and labs sit in their own columns, and the tabs
    All | LEC+TUT | LAB fold the other kind away and are remembered,
  * Separate | Sequential reorders the columns, and is remembered,
  * a lecture can have its own colour or a gradient (design.paint),
  * Design...'s lost days fill as many columns as whole entries fit, and the
    HTML table for Moodle copies and saves,
  * a meeting has no head line; its day carries LEC / TUT / LAB top right,
  * Titles in the tab bar: none / abbreviated / full titles under each code,
    the bubbles growing by whole lines for full ones, all of it gliding; a
    lecture and its tutorial side by side read as one cell; titles can be typed
    in the store, a tutorial takes its lecture's until given its own; Design... offers two
    "Other..." assessments whose name is selected to type over,
  * a class not held has its LEC / TUT / LAB struck through, and the reason
    on two lines when the day runs another day's timetable,
  * the lock on a session ties its pieces so they move together (a ring on
    the pieces' outer edges, the pieces one gap inside it; corners 4u / 3u /
    2u / 1u from the band inwards (column tops 2u), square where two pieces
    meet; locking glides and moves no label; every day bubble one height),
    and the
    Global lock button (as they were / locked / unlocked); the tab bar stays put,
  * assessment kinds of one's own (Design...): column, class and lab-session,
  * during the semester this week and today are marked and Today scrolls
    there,
  * find narrows the store and dims the rest of the grid,
  * a note on a class meeting shows on its date line and goes into the
    .ics (and the Moodle table when marked for students),
  * a plan carries over from another year, by week or in order,
  * Clear plan and Clear everything (settings menu) do what they say, and
    the Import icon brings an exported plan back.
"""
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import course_app  # noqa: E402
import ics_export  # noqa: E402
import main  # noqa: E402
import unsw_calendar as uc  # noqa: E402
import unsw_timetable as tt  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("app browser SKIP: Playwright is not installed")
    sys.exit(0)

CACHE = ROOT / "cache"
# a fresh clone of the repo has the calendar but not the timetable pages (they are UNSW's and are
# not in the repo): skip, and say how to get them
missing = [n for n in ("academic_calendar.html", "ZEIT3220_2027_timetable.html", "ZEIT2208_2027_timetable.html")
           if not (CACHE / n).exists()]
if missing:
    print(f"app browser SKIP: not downloaded yet: {', '.join('cache/' + n for n in missing)} "
          f"(run: python main.py --zeit 3220 --no-open, and --zeit 2208)")
    sys.exit(0)
cal_html = (CACHE / "academic_calendar.html").read_text(encoding="utf-8")
cal = uc.parse_calendar(cal_html, 2027, 1)


def python_side(course, ctypes):
    html = (CACHE / f"{course}_2027_timetable.html").read_text(encoding="utf-8")
    meetings = tt.parse_course(html, course, 2027, term="Z1")["meetings"]
    weeks, lec, labs = main.build_schedule(cal, meetings, ctypes)
    meta = {"course": course, "title": "", "year": 2027, "term": "Z1"}
    text, _ = ics_export.build_ics(meta, cal, meetings, weeks)
    return html, sorted(s["sid"] for s in lec), text


def ics_events(text):
    out = {}
    for block in text.replace("\r\n ", "").split("BEGIN:VEVENT")[1:]:
        f = dict(ln.split(":", 1) for ln in block.split("\r\n") if ":" in ln)
        start = next(v for k, v in f.items() if k.startswith("DTSTART"))
        out[f["UID"]] = (start, f["SUMMARY"] if f["UID"].startswith("unsw") else "")
    return out


errors = []
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
    page_path = course_app.build_app(Path(tmp) / "course_planner.html",
                                     offline=True, quiet=True)
    browser = p.chromium.launch()
    pg = browser.new_page(viewport={"width": 1600, "height": 1000})
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(page_path.as_uri())
    for course, ctypes in (("ZEIT3220", ("lecture",)),
                           ("ZEIT2208", ("lecture", "tutorial"))):
        html, py_sids, py_ics = python_side(course, ctypes)
        pg.evaluate("([c, h]) => planner.useTimetable(c, 2027, 1, h, "
                    "{url: '', fetched: '2026-12-09T00:00:00', source: 'test'})",
                    [course, html])
        pg.wait_for_selector("#grid .ses")
        js_sids = pg.evaluate("planner.view.sched.sessions"
                              ".filter(s => s.kind === 'content').map(s => s.sid).sort()")
        assert js_sids == py_sids, (course, js_sids, py_sids)
        # same events as the command line (classes empty: no plan yet)
        js_ics = ics_events(pg.evaluate("planner.buildIcs().text"))
        py_ev = ics_events(py_ics)
        assert set(js_ics) == set(py_ev), set(js_ics) ^ set(py_ev)
        assert all(js_ics[u][0] == py_ev[u][0] for u in py_ev)
        assert all(js_ics[u][1] == py_ev[u][1] for u in py_ev)
        print(f"app OK         : {course} {len(js_sids)} content sessions and "
              f"{len(py_ev)} .ics events, same as the Python side")

    # any UNSW Canberra course (fixture: ZPEM1301's class list): one lecture section
    # meeting four times, five tutorial sections that follow a lead, "Other" help
    # sessions nobody plans. Same sessions and .ics events as the Python side.
    multi = (HERE / "fixture_timetable_multi.html").read_text(encoding="utf-8")
    ms3 = tt.parse_course(multi, "ZPEM1301", 2027, term="Z1")["meetings"]
    w3, lec3, _ = main.build_schedule(cal, ms3, ("lecture", "tutorial"))
    py3, _ = ics_export.build_ics({"course": "ZPEM1301", "title": "", "year": 2027, "term": "Z1"}, cal, ms3, w3)
    pg.evaluate("([h]) => planner.useTimetable('ZPEM1301', 2027, 1, h, "
                "{url: '', fetched: '2026-12-10T00:00:00', source: 'test'})", [multi])
    pg.wait_for_selector("#grid .ses")
    assert pg.evaluate("planner.view.sched.sessions.filter(s => s.kind === 'content')"
                       ".map(s => s.sid).sort()") == sorted(s["sid"] for s in lec3)
    js3, pyev3 = ics_events(pg.evaluate("planner.buildIcs().text")), ics_events(py3)
    assert set(js3) == set(pyev3), set(js3) ^ set(pyev3)
    assert all(js3[u][0] == pyev3[u][0] for u in pyev3)
    heads = pg.evaluate("[...document.querySelectorAll('#grid>.gh.c-c')].map(e => e.firstChild.textContent)")
    assert heads == ["Monday · LEC", "Tuesday · LEC", "Thursday · LEC", "Thursday · TUT", "Friday · LEC"], heads
    assert "H14A" in pg.evaluate("document.querySelector('#grid>.gh.a-tut small').textContent")
    # a new course without a preset: flat L1-L11 and T1-T11 (it has tutorials)
    assert pg.evaluate("(d => [d.useUnits, d.flat.count, d.flatTut.count])(planner.state.design)") == [False, 11, 11]
    # Design...: Lectures + Tutorials, then Labs with their lost days; with only tutorials
    # carrying content, week 1's Tuesday labs come before any of them: possibly lost
    pg.evaluate("planner.commit(st => { st.design.contentTypes = ['tutorial']; })")
    pg.click("#btnDesign")
    pg.wait_for_timeout(200)
    secs = pg.evaluate("[...document.querySelectorAll('#dBody .dsec h3')].map(h => h.firstChild.textContent.trim())")
    assert secs[:2] == ["Lectures + Tutorials", "Labs"], secs
    assert pg.evaluate("[...document.querySelectorAll('.lostdays h4')].map(h => h.textContent)")[-1] == "Labs lost this semester 2 + 2 possibly"
    assert len(pg.evaluate("[...document.querySelectorAll('.lostlist li.maybe')].map(li => li.textContent)")) == 2
    pg.keyboard.press("Escape")
    wn = pg.evaluate("[...document.querySelectorAll('#grid .dn .wn')].map(t => t.textContent)")
    assert [x for x in wn if x.startswith("before any")] == ["before any TUT"] * 2, wn
    pg.evaluate("planner.commit(st => { st.design.contentTypes = null; })")
    # plan by another section (Design...): the tutorial column moves to Friday
    pg.evaluate("planner.commit(st => { st.design.lead = {tutorial: 'F12A'}; })")
    assert pg.evaluate("[...new Set(planner.view.sched.sessions.filter(s => s.atype === 'tutorial')"
                       ".map(s => s.section))]") == ["F12A"]
    assert "Friday · TUT" in pg.evaluate("[...document.querySelectorAll('#grid>.gh.c-c')].map(e => e.firstChild.textContent)")
    print(f"app OK         : ZPEM1301 (fixture) {len(lec3)} content sessions, 5 tutorial sections follow"
          f" one, {len(pyev3)} .ics events, same as the Python side")

    # no Python needed: the timetable copied from its page (Ctrl+A, Ctrl+C) and
    # pasted. Plain text only, the hardest case: one line per row, tabs between
    # cells. The course and year come from the page, not from the boxes.
    for course, ctypes in (("ZEIT3220", ("lecture",)),
                           ("ZEIT2208", ("lecture", "tutorial"))):
        _, py_sids, _ = python_side(course, ctypes)
        tab = browser.new_page()
        tab.goto((CACHE / f"{course}_2027_timetable.html").as_uri())
        text = tab.evaluate("() => { const s = getSelection(); s.selectAllChildren(document.body);"
                            " const t = s.toString(); s.removeAllRanges(); return t; }")
        tab.close()
        pg.evaluate("localStorage.clear()")
        pg.reload()
        pg.fill("#fCourse", "ZEIT9999")
        pg.evaluate("""t => { const dt = new DataTransfer(); dt.setData('text/plain', t);
            document.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt,
            bubbles: true, cancelable: true})); }""", text)
        pg.wait_for_selector("#grid .ses")
        got = pg.evaluate("[planner.state.course, planner.view.sched.sessions"
                          ".filter(s => s.kind === 'content').map(s => s.sid).sort()]")
        assert got == [course, py_sids], (course, got[0])
        print(f"app OK         : {course} pasted as plain text, same sessions")

    # ZEIT3220 interactions (the ZEIT2208 plan is now open; reopen 3220)
    pg.set_viewport_size({"width": 1600, "height": 3400})   # the whole semester on screen, for real drags
    html, _, _ = python_side("ZEIT3220", ("lecture",))
    pg.evaluate("h => planner.useTimetable('ZEIT3220', 2027, 1, h, "
                "{url: '', fetched: '', source: 'test'})", html)
    pg.click("#btnAuto")
    rows = lambda sid: pg.evaluate(f"planner.alloc('{sid}').rows.map(r => [r.id, r.base])")  # noqa: E731
    where = lambda i: pg.evaluate(f"(planner.state.place['{i}'] || {{}}).sid || null")  # noqa: E731
    first, last = "lec-2027-02-23-1510", "lec-2027-06-03-1310"
    # the classic ZEIT3220 shape: INTRO opens the first day, Gs open theirs, the
    # last day is G11 + G12 + CLOSE with G12 taking the rest, U5L7 + U5L8 + REVIEW 5
    assert rows(first) == [["X1", 20], ["U1L1", 45], ["U1L2", 45]], rows(first)
    assert rows(last) == [["G11", 20], ["G12", 70], ["X2", 20]], rows(last)
    assert rows(where("R5")) == [["U5L7", 30], ["U5L8", 30], ["R5", 50]]
    assert pg.evaluate("planner.view.items.every(it => planner.state.place[it.id])")

    def drag(src, dst, fx=0.5):
        s0 = pg.locator(src).first.bounding_box()
        d0 = pg.locator(dst).first.bounding_box()
        pg.mouse.move(s0["x"] + s0["width"] / 2, s0["y"] + s0["height"] / 2)
        pg.mouse.down()
        pg.mouse.move(s0["x"] + s0["width"] / 2 + 5, s0["y"] + s0["height"] / 2 + 5, steps=3)
        pg.mouse.move(d0["x"] + d0["width"] * fx, d0["y"] + d0["height"] / 2, steps=12)
        pg.mouse.up()
        pg.wait_for_timeout(250)

    # a G dropped in the middle still opens the session (after INTRO)
    drag('.chip[data-id="G2"]', f'.ses[data-sid="{first}"] .track')
    assert rows(first) == [["X1", 20], ["G2", 20], ["U1L1", 35], ["U1L2", 35]], rows(first)
    bd = pg.locator(f'.bd[data-sid="{first}"][data-l="U1L1"]').bounding_box()
    ppm = pg.locator(f'.ses[data-sid="{first}"] .track').bounding_box()["width"] / 110
    pg.mouse.move(bd["x"] + 2, bd["y"] + bd["height"] / 2)
    pg.mouse.down()
    pg.mouse.move(bd["x"] + 2 + ppm * 10, bd["y"] + bd["height"] / 2, steps=8)
    pg.mouse.up()
    pg.wait_for_timeout(200)
    assert rows(first) == [["X1", 20], ["G2", 20], ["U1L1", 45], ["U1L2", 25]], rows(first)
    pg.keyboard.press("Control+z")
    pg.wait_for_timeout(100)
    assert rows(first) == [["X1", 20], ["G2", 20], ["U1L1", 35], ["U1L2", 35]], rows(first)
    # a group moves and leaves as one
    pg.dblclick('.chip[data-id="U5L8"]')
    pg.wait_for_timeout(100)
    assert [where(i) for i in ("U5L7", "U5L8", "R5")] == [None, None, None]
    # a stream's labs keep their order: refused before an earlier one; a later move carries the chain
    lab = lambda n: f"LB{n}@Wed-W10A"  # noqa: E731
    drag(f'.chip[data-id="{lab(5)}"]', '.ses[data-sid="lab:Wed-W10A:w02"] .track')
    assert where(lab(5)) != "lab:Wed-W10A:w02"
    drag(f'.chip[data-id="{lab(3)}"]', '.ses[data-sid="lab:Wed-W10A:w05"] .track')
    order = pg.evaluate("planner.view.items.filter(i => i.stream === 'Wed-W10A' && planner.state.place[i.id])"
                        ".map(i => { const s = planner.view.sesById[planner.state.place[i.id].sid]; return [i.seq, s.date + s.start.padStart(5, '0')]; })")
    assert [t for _, t in order] == sorted(t for _, t in order) and where(lab(3)) == "lab:Wed-W10A:w05", order
    # the spreadsheet and LaTeX exports
    assert pg.evaluate("planner.buildXlsx().size") > 5000
    assert "\\begin{longtable}" in pg.evaluate("planner.buildTex()")
    pdf = pg.evaluate("planner.buildPdf().text()")
    assert pdf.startswith("%PDF-1.4") and "/Count 1" in pdf and "/MediaBox [0 0 842 595]" in pdf and pdf.rstrip().endswith("%%EOF"), pdf[:80]
    print("app OK         : classic ZEIT3220 shape, G opens, border drag, undo, groups, lab order, xlsx, tex, pdf")

    # a page built for a course (main.py --zeit 2208) opens on it, with its design
    built = course_app.build_app(
        Path(tmp) / "ZEIT2208_planner.html", offline=True, quiet=True,
        initial={"course": "ZEIT2208", "year": 2027, "sem": 1,
                 "html": (CACHE / "ZEIT2208_2027_timetable.html").read_text(encoding="utf-8"),
                 "url": "", "fetched": "2026-12-09T00:00:00", "source": "cache"})
    fresh = browser.new_page()
    fresh.on("pageerror", lambda e: errors.append(str(e)))
    fresh.goto(built.as_uri())
    fresh.wait_for_selector("#grid .ses")
    got = fresh.evaluate("[planner.state.course, planner.view.items.length, "
                         "planner.view.sched.sessions.filter(s => s.kind === 'content').length]")
    assert got == ["ZEIT2208", 49, 23], got
    print("app OK         : a page built for ZEIT2208 opens on it with its design")
    # assessment kinds of one's own: ZEIT2208's DEMO1-3 (named in the labs' running order) are lab
    # demonstrations, still in each stream's chain with the same ids; a week kind goes in the
    # Assessment column, a lab-session kind not in the running order is a copy per stream
    assert fresh.evaluate("planner.state.design.akinds.map(k => [k.label, k.where, k.count])") == [["DEMO", "lab", 3]]
    demos = fresh.evaluate("planner.view.items.filter(it => it.ak === 'K1').map(it => [it.id, it.kind, it.label])")
    assert ["LB4@Tue-T10A", "lab", "DEMO1"] in demos and len(demos) == 6, demos
    fresh.evaluate("""planner.commit(st => { st.design.akinds.push({id: 'K2', name: 'Lab reports', label: 'LR', count: 2, where: 'week', min: null, colour: '#E69F00'},
        {id: 'K3', name: 'Lab tests', label: 'LT', count: 1, where: 'lab', min: null, colour: '#C0392B'}); })""")
    assert fresh.evaluate("planner.view.items.filter(it => it.ak === 'K2').map(it => [it.label, it.kind, it.title])") == [["LR1", "tht", "Lab report 1"], ["LR2", "tht", "Lab report 2"]]
    assert fresh.evaluate("planner.view.items.filter(it => it.ak === 'K3').map(it => it.id)") == ["K3.1@Tue-T10A", "K3.1@Fri-F15A"]
    first_lec = fresh.evaluate("planner.view.sched.sessions.find(s => s.kind === 'content').sid")
    assert fresh.evaluate("planner.canPlace('K2.1', 'asst:w03')") and not fresh.evaluate(f"planner.canPlace('K2.1', '{first_lec}')")
    assert fresh.evaluate("planner.canPlace('K3.1@Tue-T10A', 'lab:Tue-T10A:w05')") and not fresh.evaluate("planner.canPlace('K3.1@Tue-T10A', 'lab:Fri-F15A:w05')")
    fresh.evaluate("planner.commit(st => { planner.placeAt(st, 'K2.1', 'asst:w03', 0); })")
    assert "LR1 (Lab report 1) - week 3" in fresh.evaluate("planner.buildIcs().text").replace("\r\n ", "")
    fresh.evaluate("planner.commit(st => { st.design.akinds = st.design.akinds.filter(k => k.id === 'K1'); })")
    print("app OK         : own assessment kinds (DEMOs as lab demonstrations; column, class and lab-session kinds)")
    # tutorials: a list of 11 with T9 (the lost Wednesday of week 9) skipped;
    # Auto-place keeps lectures and tutorials in their own sessions, so T10 is in week 10
    fresh.evaluate("""planner.commit(st => { const D = st.design; D.useUnits = false; D.flat.count = 11;
        D.flatTut = {count: 11, skip: [9], titles: {}, colour: '#0072B2'}; D.groups = []; st.place = {}; })""")
    fresh.click("#btnAuto")
    labels = fresh.evaluate("planner.view.items.filter(i => i.kind === 'tut').map(i => i.label)")
    assert labels == [f"T{k}" for k in (1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12)], labels
    by_week = fresh.evaluate("""Object.fromEntries(planner.view.sched.sessions.filter(s => s.atype === 'tutorial')
        .map(s => [s.week, (planner.view.ses[s.sid] || []).join('+')]))""")
    assert "9" not in by_week and by_week["8"] == "T8" and by_week["10"] == "T10", by_week
    assert fresh.evaluate("""planner.view.sched.sessions.filter(s => s.kind === 'content').every(s =>
        (planner.view.ses[s.sid] || []).every(x => (s.atype === 'tutorial') === (planner.view.byId[x].kind === 'tut')))""")
    print("app OK         : tutorials numbered with a skip, in tutorial sessions only")

    # columns: one per timetabled lecture/tutorial (weekday and type), one per lab stream;
    # the tabs All | LEC+TUT | LAB fold the other kind away, and the choice is remembered
    heads = lambda k: fresh.evaluate(f"[...document.querySelectorAll('#grid>.gh.c-{k}')].map(e => e.firstChild.textContent)")  # noqa: E731
    assert heads("c") == ["Monday · LEC", "Wednesday · TUT"], heads("c")
    assert heads("l") == ["Lab T10A", "Lab F15A"], heads("l")
    assert fresh.evaluate("""[...document.querySelectorAll('#grid .ses')].every(e => {
        const k = planner.view.sesById[e.dataset.sid].kind; return !!e.closest(k === 'lab' ? '.c-l' : '.c-c'); })""")
    assert fresh.evaluate("[...document.querySelectorAll('#viewtabs button')].map(b => b.textContent)") == ["All", "LEC+TUT", "LAB"]
    shown = lambda k: fresh.evaluate(f"[...document.querySelectorAll('#grid>.c-{k}')].filter(e => e.offsetWidth > 0).length")  # noqa: E731
    n_c, n_l = shown("c"), shown("l")
    assert n_c and n_l
    fresh.click('#viewtabs [data-v="lab"]')
    fresh.wait_for_timeout(500)
    assert (shown("c"), shown("l")) == (0, n_l)
    fresh.reload()
    fresh.wait_for_selector("#grid .c-l .ses")
    assert fresh.evaluate("document.querySelector('#viewtabs [aria-selected=true]').dataset.v") == "lab"
    assert (shown("c"), shown("l")) == (0, n_l)
    # a drop still lands with the lectures folded away
    lab1 = "LB1@Tue-T10A"
    home = fresh.evaluate(f"planner.state.place['{lab1}'].sid")
    fresh.evaluate(f"planner.commit(st => {{ delete st.place['{lab1}']; }})")
    fresh.locator(f'#store .tile[data-id="{lab1}"]').scroll_into_view_if_needed()   # the store lists a row per lecture
    fresh.locator(f'.ses[data-sid="{home}"] .track').scroll_into_view_if_needed()
    s0 = fresh.locator(f'#store .tile[data-id="{lab1}"]').bounding_box()
    d0 = fresh.locator(f'.ses[data-sid="{home}"] .track').bounding_box()
    fresh.mouse.move(s0["x"] + s0["width"] / 2, s0["y"] + s0["height"] / 2)
    fresh.mouse.down()
    fresh.mouse.move(s0["x"] + 10, s0["y"] + 10, steps=3)
    fresh.mouse.move(d0["x"] + d0["width"] / 2, d0["y"] + d0["height"] / 2, steps=12)
    fresh.mouse.up()
    fresh.wait_for_timeout(250)
    assert fresh.evaluate(f"(planner.state.place['{lab1}'] || {{}}).sid") == home
    fresh.click('#viewtabs [data-v="lec"]')
    fresh.wait_for_timeout(500)
    assert (shown("c"), shown("l")) == (n_c, 0)
    fresh.click('#viewtabs [data-v="all"]')
    fresh.wait_for_timeout(500)
    assert (shown("c"), shown("l")) == (n_c, n_l)
    print("app OK         : lecture/tutorial and lab columns, tabs All | LEC+TUT | LAB fold and are remembered")
    # the bands: the same room (one gap) round their slots on every side; the line under the last week is
    # level with the bands' bottom edge and exactly as long as the line under the heads above week 1
    geo = fresh.evaluate("""() => {
      const r = el => el.getBoundingClientRect(), out = [];
      for (const band of document.querySelectorAll('#grid>.colbg')) {
        const B = r(band), cells = [...document.querySelectorAll(`#grid>.day[data-ck="${band.dataset.ck}"]`)].map(r).sort((a, b) => a.top - b.top);
        const head = r(document.querySelector(`#grid>.gh[data-ck="${band.dataset.ck}"]`)), last = cells[cells.length - 1];
        out.push([cells[0].left - B.left - 1, B.right - 1 - cells[0].right, cells[0].top - head.bottom, B.bottom - 1 - last.bottom, cells[1].top - cells[0].bottom].map(Math.round));
      }
      const feet = [...document.querySelectorAll('#grid>.gfoot')].map(r), heads = ['wk', 'asst', 'cal'].map(k => r(document.querySelector('#grid>.gh.c-' + k)));
      const bottom = r(document.querySelector('#grid>.colbg')).bottom;
      return {insets: out, feet: feet.map(f => [Math.round(f.left), Math.round(f.width), Math.round(f.bottom - bottom)]),
              heads: heads.map(h => [Math.round(h.left), Math.round(h.width), 0])};
    }""")
    assert geo["insets"] and all(len(set(x)) == 1 for x in geo["insets"]), geo["insets"]
    assert geo["feet"] == geo["heads"], geo
    print("app OK         : column bands keep one gap round their slots; the line under the last week matches the one above week 1")
    # Separate | Sequential: the same columns in the order they run in the week, remembered;
    # each column carries its accent (lecture, tutorial, lab)
    order = lambda: fresh.evaluate("[...document.querySelectorAll('#grid>.gh.c-c, #grid>.gh.c-l')].map(e => e.firstChild.textContent)")  # noqa: E731
    assert order() == ["Monday · LEC", "Wednesday · TUT", "Lab T10A", "Lab F15A"], order()
    assert fresh.evaluate("[...document.querySelectorAll('#grid>.gh.c-c, #grid>.gh.c-l')].map(e => e.className.match(/a-(\\w+)/)[1])") == ["lec", "tut", "lab", "lab"]
    fresh.click('#ordertabs [data-o="seq"]')
    fresh.wait_for_timeout(450)
    assert order() == ["Monday · LEC", "Lab T10A", "Wednesday · TUT", "Lab F15A"], order()
    assert fresh.evaluate("planner.buildPdf().size") > 3000
    fresh.reload()
    fresh.wait_for_selector("#grid .ses")
    assert order() == ["Monday · LEC", "Lab T10A", "Wednesday · TUT", "Lab F15A"], order()
    fresh.click('#ordertabs [data-o="sep"]')
    fresh.wait_for_timeout(450)
    assert order() == ["Monday · LEC", "Wednesday · TUT", "Lab T10A", "Lab F15A"], order()
    print("app OK         : Separate | Sequential column order, accents per lecture / tutorial / lab")
    # a lecture's own colour or gradient (Design...: click its square; flat L1, L2 ... here), kept on reload, undone by going back
    fresh.click("#btnDesign")
    fresh.click('.lts .tile[data-col="it:L2"]')
    fresh.click('#palpop .sw[data-hex="grad:sunset"]')
    fresh.click('.lts .tile[data-col="it:L5"]')
    fresh.click('#palpop .sw[data-hex="#7F3FBF"]')
    fresh.click('#dForm button[type=submit]')
    fresh.wait_for_timeout(250)
    assert fresh.evaluate("planner.state.design.paint") == {"L2": "grad:sunset", "L5": "#7F3FBF"}
    chip = lambda i: fresh.evaluate(f"(e => e && [e.className, getComputedStyle(e).getPropertyValue('--c').trim(), getComputedStyle(e).backgroundImage])(document.querySelector('#grid .chip[data-id=\"{i}\"]'))")  # noqa: E731
    c12, c21 = chip("L2"), chip("L5")
    assert "grad" in c12[0] and "linear-gradient" in c12[2], c12
    assert "grad" not in c21[0] and c21[1].upper() == "#7F3FBF", c21
    fresh.reload()
    fresh.wait_for_selector("#grid .ses")
    assert "grad" in chip("L2")[0]
    assert fresh.evaluate("planner.buildPdf().size") > 3000
    fresh.click("#btnDesign")
    fresh.click('.lts .tile[data-col="it:L2"]')
    fresh.click("#palpop .reset")
    fresh.click('#dForm button[type=submit]')
    fresh.wait_for_timeout(250)
    assert fresh.evaluate("planner.state.design.paint") == {"L5": "#7F3FBF"}
    assert "grad" not in chip("L2")[0]
    print("app OK         : a lecture's own colour and gradient")

    # lost days in Design...: one per line, in as many columns as whole entries fit
    fresh.click("#btnDesign")
    fresh.wait_for_timeout(200)
    lists = fresh.evaluate("""[...document.querySelectorAll('.lostlist')].map(ul => ({n: ul.children.length,
        lw: parseFloat(ul.style.getPropertyValue('--lw')), w: ul.clientWidth,
        cols: new Set([...ul.children].map(li => Math.round(li.getBoundingClientRect().left))).size}))""")
    assert lists and all(x["n"] for x in lists), lists
    for x in lists:   # floor of how many fit (gap 1.4rem = 22.4px), never more columns than entries
        assert x["cols"] == max(1, min(x["n"], int((x["w"] + 22.4) // (x["lw"] + 22.4)))), x
    # two blank starting points for an assessment of one's own; the name is selected, ready to type over
    opts = fresh.evaluate("[...document.querySelectorAll('#designdlg [data-aknew] option')].map(o => o.textContent)")
    assert "Other… (assessment column)" in opts and "Other… (in-session)" in opts and not any(o.startswith("Assessment (") for o in opts), opts
    n0 = fresh.evaluate("document.querySelectorAll('#designdlg [data-akname]').length")
    fresh.select_option("#designdlg [data-aknew]", label="Other… (in-session)")
    fresh.wait_for_timeout(100)
    new = fresh.evaluate("""(() => { const a = document.activeElement, i = +a.dataset.akname;
      return [a.matches('[data-akname]'), a.value, a.selectionStart, a.selectionEnd, document.querySelector(`#designdlg [data-akwhere="${i}"]`).value]; })()""")
    assert fresh.evaluate("document.querySelectorAll('#designdlg [data-akname]').length") == n0 + 1
    assert new[0] and new[2] == 0 and new[3] == len(new[1]) > 0 and new[4] == "class", new
    fresh.keyboard.press("Escape")

    # the table for Moodle: one row per class, lost ones say why; on the clipboard as clean HTML
    table = fresh.evaluate("planner.buildHtmlTable()")
    assert table.startswith('<table class="generaltable"') and "Orange Book period" in table
    rows = fresh.evaluate("""(h => { const d = new DOMParser().parseFromString(h, 'text/html');
        return [...d.querySelectorAll('tbody tr')].map(r => r.textContent); })(planner.buildHtmlTable())""")
    n_content = fresh.evaluate("planner.view.sched.sessions.filter(s => s.kind === 'content').length")
    assert sum("No class" not in r and "Orange Book" not in r for r in rows) == n_content, (len(rows), n_content)
    assert any("No class: Canberra Day" in r for r in rows)
    fresh.context.grant_permissions(["clipboard-read", "clipboard-write"])
    fresh.click("#btnFile")
    fresh.click("#mMoodle")
    clip = fresh.evaluate("""navigator.clipboard.read().then(items => items[0].getType('text/html')).then(b => b.text())""")
    assert clip.lstrip().startswith("<table") and "font-family" not in clip, clip[:200]
    with fresh.expect_download() as dl:
        fresh.click("#btnFile")
        fresh.click("#mHtml")
    assert dl.value.suggested_filename == "ZEIT2208_2027_Z1_table.html"
    print("app OK         : lost days in columns that fit; HTML table for Moodle (clipboard and file)")

    # the lock on a session ties its pieces: dragging one moves them all (in order) to another
    # session, the tie goes with them; x on one sends the tied pieces to the store and ends the tie
    lec = fresh.evaluate("planner.view.sched.sessions.filter(s => s.kind === 'content' && s.atype === 'lecture').map(s => s.sid)")
    s1, s2 = lec[1], lec[4]
    fresh.evaluate(f"""planner.commit(st => {{ for (const sid of ['{s1}', '{s2}']) for (const id of [...(planner.view.ses[sid] || [])]) delete st.place[id]; }})""")
    fresh.evaluate(f"""planner.commit(st => {{ planner.placeAt(st, 'L9', '{s1}', 0); planner.placeAt(st, 'L10', '{s1}', 1); planner.placeAt(st, 'L11', '{s1}', 2); }})""")
    fresh.wait_for_timeout(300)
    assert fresh.evaluate(f"planner.view.ses['{s1}']") == ["L9", "L10", "L11"]
    # the pieces' labels sit half-way between where they would be centred locked and unlocked, so
    # locking moves none of them, not even while the lock closes
    labels = f"""[...document.querySelectorAll('.ses[data-sid="{s1}"] .chip > .l')].map(e => {{ const r = e.getBoundingClientRect(); return r.left + r.width / 2; }})"""
    centres = f"""[...document.querySelectorAll('.ses[data-sid="{s1}"] .chip')].map(e => {{ const r = e.getBoundingClientRect(); return r.left + r.width / 2; }})"""
    l_open, c_open = fresh.evaluate(labels), fresh.evaluate(centres)
    fresh.hover(f'.ses[data-sid="{s1}"]')
    fresh.click(f'.lk[data-tie="{s1}"]')
    mid = fresh.evaluate(labels)
    fresh.wait_for_timeout(400)
    assert fresh.evaluate("planner.state.ties") == [["L9", "L10", "L11"]]
    l_tied, c_tied = fresh.evaluate(labels), fresh.evaluate(centres)
    assert max(abs(a - b) for a, b in zip(l_open + mid, l_tied * 2)) < 0.5, (l_open, mid, l_tied)
    assert max(abs(l - (a + b) / 2) for l, a, b in zip(l_tied, c_open, c_tied)) < 0.5, (l_tied, c_open, c_tied)
    # one unit, from the outside in: each box one u inside the next (1px line + one gap), one gap
    # between two pieces
    ring = fresh.evaluate(f"""(() => {{
      const r = el => el.getBoundingClientRect();
      const tr = document.querySelector('.ses[data-sid="{s1}"] .track'), day = tr.closest('.day');
      const band = document.querySelector(`#grid>.colbg[data-ck="${{day.dataset.ck}}"]`);
      const u = parseFloat(getComputedStyle(document.querySelector('#grid')).getPropertyValue('--u'));
      const T = r(tr), D = r(day), B = r(band), ch = [...tr.querySelectorAll(':scope > .chip')], C = ch.map(r);
      return {{u, insets: [D.left - B.left, B.right - D.right, T.left - D.left, D.right - T.right, D.bottom - T.bottom,
                 C[0].left - T.left, C[0].top - T.top, T.right - C.at(-1).right, T.bottom - C[0].bottom],
        between: C.slice(1).map((c, i) => c.left - C[i].right)}};
    }})()""")
    u = ring["u"]
    assert all(abs(v - u) < 0.6 for v in ring["insets"]), ring
    assert all(abs(v - (u - 1)) < 0.6 for v in ring["between"]), ring
    # corners, from the outside in (circles, drawn by the browser in one piece): band foot 4u > bubble 3u >
    # ring 2u > tied piece ends 1u, untied piece ends 2u (where the ring is); the top of a column 2u
    s3 = lec[6]
    fresh.evaluate(f"""(() => {{ const free = planner.view.items.filter(it => it.kind === 'lec' && !planner.state.place[it.id]).slice(0, 2).map(it => it.id);
      planner.commit(st => {{ for (const id of [...(planner.view.ses['{s3}'] || [])]) delete st.place[id]; }});
      planner.commit(st => free.forEach((id, i) => planner.placeAt(st, id, '{s3}', i))); }})()""")
    fresh.wait_for_timeout(300)
    radii = fresh.evaluate(f"""(() => {{
      const cs = el => getComputedStyle(el), px = v => parseFloat(v);
      const tr = document.querySelector('.ses[data-sid="{s1}"] .track'), day = tr.closest('.day');
      const band = document.querySelector(`#grid>.colbg[data-ck="${{day.dataset.ck}}"]`), tied = tr.querySelector('.chip.e-l');
      const un = [...document.querySelectorAll('#grid .ses[data-sid="{s3}"] .track > .chip')];
      return {{band: [px(cs(band).borderTopLeftRadius), px(cs(band).borderBottomLeftRadius)], day: px(cs(day).borderBottomLeftRadius),
        ring: px(cs(tr).borderBottomLeftRadius), tied: px(cs(tied).borderBottomLeftRadius),
        untied: un.map(c => [c.style.borderRadius, px(cs(c).borderTopLeftRadius), px(cs(c).borderBottomRightRadius)])}};
    }})()""")
    assert radii["band"] == [2 * u, 4 * u] and radii["day"] == 3 * u and radii["ring"] == 2 * u and radii["tied"] == u, radii
    assert radii["untied"][0][1:] == [2 * u, 0] and radii["untied"][-1][1:] == [0, 2 * u], radii
    # drawn so: a bubble's very corner is round; a session's outer corner is round, where two pieces meet
    # the corners are square (two pieces from the store in an empty session, untied)
    hits = fresh.evaluate(f"""(() => {{
      const at = (x, y) => document.elementFromPoint(x, y), un = document.querySelector('#grid .ses[data-sid="{s3}"] .track');
      un.scrollIntoView({{block: 'center'}});
      const D = un.closest('.day').getBoundingClientRect(), ch = [...un.querySelectorAll(':scope > .chip')], a = ch[0].getBoundingClientRect(), b = ch[1].getBoundingClientRect();
      return {{dayCorner: at(D.left + 1, D.bottom - 1) === un.closest('.day'), dayEdge: un.closest('.day').contains(at(D.left + 1, D.top + D.height / 2)),
              outer: ch[0].contains(at(a.left + 1, a.bottom - 1)), meet: [ch[0].contains(at(a.right - 2, a.bottom - 1)), ch[1].contains(at(b.left + 2, b.bottom - 1))],
              classes: ch.map(c => c.className.match(/e-[lr]/g) || [])}};
    }})()""")
    assert hits == {"dayCorner": False, "dayEdge": True, "outer": False, "meet": [True, True],
                    "classes": [["e-l"]] + [[]] * (len(hits["classes"]) - 2) + [["e-r"]]}, hits
    # every day bubble is one height; the reason a class is not held takes the pieces' place and height
    heights = fresh.evaluate("[...new Set([...document.querySelectorAll('#grid > .day')].map(d => Math.round(d.getBoundingClientRect().height * 10) / 10))]")
    assert len(heights) == 1, heights
    assert fresh.evaluate("[...document.querySelectorAll('#grid .day .why')].every(w => Math.abs(w.getBoundingClientRect().height - document.querySelector('#grid .track').getBoundingClientRect().height) < 0.5)")
    assert fresh.evaluate("document.querySelectorAll('#grid .tag').length") == 0
    for _ in range(2):
        fresh.keyboard.press("Control+z")
    fresh.evaluate("window.scrollTo(0, 0)")
    fresh.wait_for_timeout(300)
    c = fresh.locator(f'.ses[data-sid="{s1}"] .chip[data-id="L10"]').bounding_box()
    t = fresh.locator(f'.ses[data-sid="{s2}"] .track').bounding_box()
    fresh.mouse.move(c["x"] + c["width"] / 2, c["y"] + c["height"] / 2)
    fresh.mouse.down()
    fresh.mouse.move(c["x"] + 10, c["y"] + 10, steps=3)
    fresh.mouse.move(t["x"] + t["width"] / 2, t["y"] + t["height"] / 2, steps=15)
    fresh.mouse.up()
    fresh.wait_for_timeout(400)
    assert fresh.evaluate(f"planner.view.ses['{s1}'] || []") == []
    assert fresh.evaluate(f"planner.view.ses['{s2}']") == ["L9", "L10", "L11"]
    assert fresh.evaluate(f"document.querySelector('.ses[data-sid=\"{s2}\"]').classList.contains('tied')")
    fresh.hover(f'.ses[data-sid="{s2}"] .chip[data-id="L11"]')
    fresh.click(f'.ses[data-sid="{s2}"] .chip[data-id="L11"] .x')
    fresh.wait_for_timeout(200)
    assert fresh.evaluate(f"planner.view.ses['{s2}'] || []") == [] and fresh.evaluate("planner.state.ties") == []
    fresh.keyboard.press("Control+z")
    fresh.wait_for_timeout(300)
    assert fresh.evaluate(f"planner.view.ses['{s2}']") == ["L9", "L10", "L11"] and fresh.evaluate("planner.state.ties") == [["L9", "L10", "L11"]]
    assert fresh.evaluate("document.querySelectorAll('.ses .sh').length") == 0
    assert fresh.evaluate("[...document.querySelectorAll('#grid > .day')].every(d => d.querySelectorAll('.dn .ty').length === 1)")
    assert fresh.evaluate("[...document.querySelectorAll('#grid > .day.c-l .dn .ty')].every(x => x.textContent === 'LAB')")
    # a class the calendar takes: its LEC / TUT / LAB struck through, no tag; "Mon timetable" over
    # "Thu classes not held", left-aligned with each other, the pair centred
    assert fresh.evaluate("document.querySelectorAll('#grid .tag.lost').length") == 0
    struck = fresh.evaluate("[...document.querySelectorAll('#grid .day.off .ty.lost')].map(e => [e.textContent, getComputedStyle(e).textDecorationLine, e.title])")
    assert struck and all(s[1] == "line-through" and "not held" in s[2] for s in struck), struck
    two = fresh.evaluate("""(() => { const w = document.querySelector('#grid .day.off .why.two'); if (!w) return null;
      const d = w.closest('.day').getBoundingClientRect(), r = w.getBoundingClientRect(), s = [...w.children].map(x => x.getBoundingClientRect());
      return {n: s.length, lefts: s.map(x => Math.round(x.left)), centre: Math.round((r.left + r.right) / 2 - (d.left + d.right) / 2), text: w.textContent}; })()""")
    assert two and two["n"] == 2 and len(set(two["lefts"])) == 1 and abs(two["centre"]) <= 1 and "timetable" in two["text"], two
    print("app OK         : the lock ties a session's pieces; they move, and leave, together; locking glides and"
          " moves no label; corners 4u/3u/2u/1u from the outside in (column tops 2u), square where"
          " pieces meet; one bubble height; LEC/TUT/LAB in each day's corner, struck through when not held")
    # the global lock: one square button, as they were (?) -> locked (blue) -> unlocked -> as they were
    hand = fresh.evaluate("planner.state.ties")
    assert fresh.evaluate("document.querySelector('#btnGlock').dataset.l") == "asis"
    fresh.click("#btnGlock")
    fresh.wait_for_timeout(200)
    multi_slots = fresh.evaluate("planner.view.sched.sessions.filter(q => (planner.view.ses[q.sid] || []).filter(x => planner.view.byId[x].kind !== 'lab').length > 1).length")
    assert fresh.evaluate("document.querySelector('#btnGlock').dataset.l") == "lock"
    assert fresh.evaluate("planner.state.ties.length") == multi_slots == fresh.evaluate("document.querySelectorAll('.ses.tied').length")
    fresh.click("#btnGlock")
    fresh.wait_for_timeout(200)
    assert fresh.evaluate("document.querySelector('#btnGlock').dataset.l") == "unlock"
    assert fresh.evaluate("planner.state.ties") == [] and fresh.evaluate("document.querySelectorAll('.ses.tied').length") == 0
    fresh.click("#btnGlock")
    fresh.wait_for_timeout(200)
    assert fresh.evaluate("document.querySelector('#btnGlock').dataset.l") == "asis"
    assert fresh.evaluate("planner.state.ties") == hand
    # the tab bar keeps its place while the page scrolls
    tops = []
    for y in (0, 60, 900):
        fresh.evaluate(f"window.scrollTo(0, {y})")
        fresh.wait_for_timeout(100)
        tops.append(round(fresh.evaluate("document.querySelector('#btnGlock').getBoundingClientRect().top")))
    fresh.evaluate("window.scrollTo(0, 0)")
    assert len(set(tops)) == 1, tops
    print("app OK         : Global lock cycles as they were / locked / unlocked; the tab bar never moves when scrolling")

    # Titles (tab bar): none -> abbreviated -> full -> none. With titles the code is top left, the minutes go,
    # the title is under it (cut with ... when abbreviated); full titles grow every bubble by whole 12px lines
    fresh.evaluate("window.scrollTo(0, 0)")
    fresh.evaluate("""planner.commit(st => { const D = st.design; D.useUnits = false;
        D.flat.titles = ['A rather long lecture title that has to wrap over several lines', 'Short']; })""")
    if not fresh.evaluate("!!document.querySelector('#grid .chip[data-id=\"L1\"]')"):
        fresh.click("#btnAuto")
    fresh.wait_for_timeout(200)
    base = fresh.evaluate("document.querySelector('#grid > .day').getBoundingClientRect().height")
    heights = "[...new Set([...document.querySelectorAll('#grid > .day')].map(d => Math.round(d.getBoundingClientRect().height * 10) / 10))]"
    piece = """(() => { const c = document.querySelector('#grid .chip[data-id="L1"]'), l = c.querySelector('.l'), m = c.querySelector('.m'), ti = c.querySelector('.ti');
      const C = c.getBoundingClientRect(), Lr = l.getBoundingClientRect(), T = ti.getBoundingClientRect();
      return {mode: document.querySelector('#btnTitles').dataset.t, m: +getComputedStyle(m).opacity, ti: +getComputedStyle(ti).opacity, left: Lr.left - C.left,
              under: T.top >= Lr.bottom - 0.5, cut: ti.scrollWidth > ti.clientWidth + 1, fits: ti.scrollHeight <= ti.clientHeight + 1, text: ti.textContent}; })()"""
    assert fresh.evaluate("document.querySelector('#btnTitles').dataset.t") == "none"
    assert fresh.evaluate("+getComputedStyle(document.querySelector('#grid .chip[data-id=\"L1\"] .ti')).opacity") == 0
    # the switch glides: every bubble's height passes through the values in between, the code slides
    # (never jumping back), the minutes fade out and the title in
    glide = """new Promise(done => { const d = document.querySelector('#grid > .day'), l = document.querySelector('#grid .chip[data-id="L1"] .l'), out = [];
      document.querySelector('#btnTitles').click();
      const t0 = performance.now(); (function f() { out.push([d.getBoundingClientRect().height, l.getBoundingClientRect().left]);
        performance.now() - t0 < 450 ? requestAnimationFrame(f) : done(out); })(); })"""
    frames = fresh.evaluate(glide)
    hs, xs = [f[0] for f in frames], [f[1] for f in frames]
    assert any(base + 0.3 < h < base + 3.7 for h in hs) and abs(hs[-1] - base - 4) < 0.2, hs
    assert all(b <= a + 0.05 for a, b in zip(xs, xs[1:])) and len({round(x) for x in xs}) > 3, xs     # L1 slides left, step by step
    a = fresh.evaluate(piece)
    assert a["mode"] == "abbr" and a["m"] == 0 and a["ti"] == 1 and a["left"] < 10 and a["under"] and a["cut"], a
    assert fresh.evaluate(heights) == [round(base + 4, 1)], fresh.evaluate(heights)
    fresh.reload()
    fresh.wait_for_selector("#grid .ses")
    assert fresh.evaluate("document.querySelector('#btnTitles').dataset.t") == "abbr"     # remembered
    fresh.click("#btnTitles")
    fresh.wait_for_timeout(450)
    f = fresh.evaluate(piece)
    n = int(fresh.evaluate("getComputedStyle(document.querySelector('#grid')).getPropertyValue('--tlines')"))
    assert f["mode"] == "full" and not f["cut"] and f["fits"] and n >= 2, (f, n)
    assert fresh.evaluate(heights) == [round(base + 4 + 12 * (n - 1), 1)], (fresh.evaluate(heights), n)
    fresh.click("#btnTitles")
    fresh.wait_for_timeout(450)
    assert fresh.evaluate(heights) == [round(base, 1)] and fresh.evaluate(piece)["mode"] == "none"
    # a lecture and its tutorial side by side are one topic: with titles on they read as one cell (L3+T3 over
    # the lecture's title, across both; the line between them gone); two lectures side by side stay two
    s4 = lec[7]
    fresh.evaluate(f"""(() => {{ planner.commit(st => {{ const D = st.design; D.flatTut = {{count: 4, skip: [], titles: {{3: 'Tutorial three'}}, colour: D.flat.colour}};
        D.flat.titles[2] = 'Lecture three'; for (const id of [...(planner.view.ses['{s4}'] || []), 'L3', 'T3', 'L4']) delete st.place[id]; }});
      planner.commit(st => ['L3', 'T3', 'L4'].forEach((id, i) => planner.placeAt(st, id, '{s4}', i))); }})()""")
    fresh.wait_for_timeout(200)
    assert fresh.evaluate(f"planner.view.ses['{s4}']") == ["L3", "T3", "L4"]
    pair = """(() => { const a = document.querySelector('#grid .chip[data-id="L3"]'), b = document.querySelector('#grid .chip[data-id="T3"]'), c = document.querySelector('#grid .chip[data-id="L4"]');
      const ti = a.querySelector('.ti'), bd = a.nextElementSibling;
      return {cls: [a.matches('.lk-a'), b.matches('.lk-b'), c.matches('.lk-a, .lk-b')], l: a.querySelector('.l').innerText, ti: ti && ti.textContent,
              across: ti ? ti.getBoundingClientRect().right > b.getBoundingClientRect().left + 10 : false, bridge: +getComputedStyle(bd, '::before').opacity,
              line: getComputedStyle(a).borderRightColor, other: +getComputedStyle(b.querySelector('.l')).opacity}; })()"""
    p0 = fresh.evaluate(pair)
    assert p0["cls"] == [True, True, False] and p0["l"] == "L3" and p0["bridge"] == 0 and p0["other"] == 1, p0
    fresh.click("#btnTitles")
    fresh.wait_for_timeout(450)
    p1 = fresh.evaluate(pair)
    assert p1["l"] == "L3+T3" and p1["ti"] == "Lecture three; Tutorial three" and p1["across"] and p1["bridge"] == 1 and p1["other"] == 0 and p1["line"] == "rgba(0, 0, 0, 0)", p1
    for _ in range(2):
        fresh.click("#btnTitles")
    fresh.wait_for_timeout(450)
    print("app OK         : Titles none / abbreviated / full: they glide in and out; code top left, title under it,"
          " cut or whole; bubbles grow by whole lines; a lecture + its tutorial read as one cell")

    # titles typed in the store (Tab goes on to the next one); a tutorial takes its lecture's title until it is
    # given its own (greyed in the store and Design..., following the lecture's as it is typed)
    assert fresh.evaluate("document.querySelector('#btnDesign').textContent") == "Design…"
    fresh.evaluate("document.body.classList.remove('hideplaced')")
    was = fresh.evaluate("planner.state.design.flat.titles[1] || ''")
    fresh.click('#store input[data-stitle="L2"]')
    fresh.keyboard.press("Control+a")
    fresh.keyboard.type("Second topic")
    fresh.keyboard.press("Tab")
    fresh.wait_for_timeout(150)
    assert fresh.evaluate("document.activeElement.dataset.stitle") == "L3"
    fresh.keyboard.press("Escape")
    assert fresh.evaluate("planner.state.design.flat.titles[1]") == "Second topic"
    assert fresh.evaluate("[planner.view.byId.T2.title, planner.view.byId.T3.title]") == ["Second topic", "Tutorial three"]
    t2 = "document.querySelector('#store input[data-stitle=\"T2\"]')"
    assert fresh.evaluate(f"[{t2}.value, {t2}.placeholder, {t2}.classList.contains('inh')]") == ["", "Second topic", True]
    fresh.keyboard.press("Control+z")
    assert fresh.evaluate("planner.state.design.flat.titles[1] || ''") == was      # undone
    fresh.keyboard.press("Control+y")
    # its own title, typed in the store; blank (or the lecture's words) and it follows the lecture again
    fresh.click('#store input[data-stitle="T2"]')
    fresh.keyboard.type("Problems on topic two")
    fresh.keyboard.press("Enter")
    fresh.wait_for_timeout(100)
    assert fresh.evaluate("[planner.view.byId.T2.title, planner.state.design.flatTut.titles[2], planner.state.design.flat.titles[1]]") == ["Problems on topic two", "Problems on topic two", "Second topic"]
    fresh.click('#store input[data-stitle="T2"]')
    fresh.keyboard.press("Control+a")
    fresh.keyboard.type("Second topic")
    fresh.keyboard.press("Enter")
    fresh.wait_for_timeout(100)
    assert fresh.evaluate("[planner.view.byId.T2.title, '2' in planner.state.design.flatTut.titles]") == ["Second topic", False]
    fresh.click("#btnDesign")
    fresh.wait_for_timeout(150)
    assert fresh.evaluate("document.querySelectorAll('#dBody [data-ttitle]').length") >= 2
    t2d = "document.querySelector('#dBody [data-inh=\"flat:1\"]')"
    assert fresh.evaluate(f"[{t2d}.value, {t2d}.placeholder]") == ["", "Second topic"]
    assert fresh.evaluate("document.querySelector('#dBody [data-ttitle=\"ft:3\"]').value") == "Tutorial three"
    fresh.fill('#dBody [data-title="flat:1"]', "Second topic, renamed")
    assert fresh.evaluate(f"{t2d}.placeholder") == "Second topic, renamed"
    fresh.keyboard.press("Escape")
    print("app OK         : titles typed in the store; a tutorial takes its lecture's title until given its own;"
          " a joined pair with two titles reads 'lecture; tutorial'; Design... has no symbol")

    # during the semester this week and today's classes are marked, and Today scrolls there (entry 47)
    import datetime
    for when, week in ((datetime.datetime(2027, 3, 16, 10, 0), ["4"]), (datetime.datetime(2026, 12, 11, 10, 0), [])):
        clk = browser.new_page(viewport={"width": 1600, "height": 900})
        clk.on("pageerror", lambda e: errors.append(str(e)))
        clk.clock.set_fixed_time(when)
        clk.goto(built.as_uri())
        clk.wait_for_selector("#grid .ses")
        now = clk.evaluate("[...document.querySelectorAll('#grid .wkc.now')].map(e => e.dataset.wk)")
        assert now == week and clk.evaluate("!document.querySelector('#btnToday').hidden") == bool(week), (when, now)
        assert clk.evaluate("""[...document.querySelectorAll('#grid .day.today')].every(d => d.querySelector('.dn b') &&
            planner.view.sched.sessions.some(s => s.date === '2027-03-16'))""")
        if week:
            clk.click("#btnToday")
            clk.wait_for_timeout(800)
            y = clk.evaluate("document.querySelector('#grid .wkc.now').getBoundingClientRect().top")
            assert 200 < y < 700, y
        clk.close()
    print("app OK         : this week and today marked during the semester; Today scrolls to it; nothing outside it")
    # find (entry 48): "/" goes to the box; a code, a title word or a group's name narrows the store and
    # dims the rest of the grid; a folded section opens only while finding; Esc clears it all
    fd = browser.new_page(viewport={"width": 1600, "height": 900})
    fd.on("pageerror", lambda e: errors.append(str(e)))
    fd.goto(built.as_uri())
    fd.wait_for_selector("#grid .ses")
    fd.click("#btnAuto")
    fd.wait_for_timeout(300)
    shown = lambda: fd.evaluate("[...document.querySelectorAll('#store .tile[data-id]')].filter(e => e.offsetParent).map(e => e.dataset.id)")
    everything = shown()
    lec3 = fd.evaluate("planner.view.items.filter(it => it.kind === 'lec')[2].id")
    fd.fill(f'#store input[data-stitle="{lec3}"]', "Fourier series")
    fd.press(f'#store input[data-stitle="{lec3}"]', "Enter")
    fd.wait_for_timeout(100)
    want = set(fd.evaluate("planner.view.items.filter(it => /fourier/i.test(it.title || '')).map(it => it.id)"))
    assert lec3 in want and len(want) == 1 + fd.evaluate("planner.view.items.filter(it => it.kind === 'tut').length > 0 ? 1 : 0"), want
    fd.click("#grid .wkc")                                  # out of the field, so "/" is a shortcut
    fd.keyboard.press("/")
    assert fd.evaluate("document.activeElement.id") == "storeFind"
    fd.keyboard.type("fourier")
    fd.wait_for_timeout(100)
    got = shown()
    assert set(got) == want, (got, want)                    # its tutorial has no title of its own: it takes the lecture's
    hits = fd.evaluate("[...document.querySelectorAll('#grid .chip.fhit')].map(c => c.dataset.id)")
    assert hits and set(hits) <= want, hits
    assert fd.evaluate("document.querySelectorAll('#grid.finding .chip:not(.fhit)').length") > 0
    lab_group = fd.evaluate("planner.view.sched.streams[0]")
    fd.fill("#storeFind", "")
    fd.click('#store details.sect[data-sect="labs"] > summary')
    fd.wait_for_timeout(100)
    fd.fill("#storeFind", {"Mon": "monday", "Tue": "tuesday", "Wed": "wednesday", "Thu": "thursday", "Fri": "friday"}[lab_group["day"]])
    fd.wait_for_timeout(100)
    got = shown()
    assert got and all(i.endswith("@" + lab_group["key"]) for i in got), got
    assert fd.evaluate("document.querySelector('#store details[data-sect=labs]').open")
    fd.keyboard.press("Escape")
    fd.wait_for_timeout(200)
    assert shown() == everything
    assert not fd.evaluate("document.querySelector('#store details[data-sect=labs]').open")
    assert "labs" in fd.evaluate("JSON.parse(localStorage.getItem('coursePlanner:ui')).closed")
    assert not fd.evaluate("document.querySelector('#grid').classList.contains('finding')")
    fd.fill("#storeFind", "nothing like this")
    assert fd.text_content("#store .nofind").startswith("Nothing matches")
    fd.close()
    print("app OK         : find narrows the store (code, title, group) and dims the rest of the grid; Esc clears it")
    # a note on a class meeting (entry 49): the pencil on the date line opens the editor; the note sits on
    # the date line (the bubble keeps its height), goes into the .ics, into the Moodle table only when
    # marked for students, survives a JSON round trip, and undo takes it away
    nt = browser.new_page(viewport={"width": 1600, "height": 900})
    nt.on("pageerror", lambda e: errors.append(str(e)))
    nt.goto(built.as_uri())
    nt.wait_for_selector("#grid .ses")
    nt.click("#btnAuto")
    nt.wait_for_timeout(300)
    sid = nt.evaluate("planner.view.sched.sessions.find(s => s.kind === 'content' && s.week === 3).sid")
    bubble = lambda: nt.query_selector(f'#grid .ses[data-sid="{sid}"]').evaluate_handle("e => e.closest('.day')").as_element()
    h0 = bubble().bounding_box()["height"]
    bubble().hover()
    nt.click(f'#grid .nt[data-note="{sid}"]')
    assert nt.is_visible("#notepop") and nt.evaluate("document.activeElement.id") == "noteText"
    nt.keyboard.type("Guest lecture on FPGAs")
    nt.keyboard.press("Enter")
    nt.wait_for_timeout(200)
    assert nt.evaluate(f"planner.state.notes['{sid}']") == {"t": "Guest lecture on FPGAs", "pub": False}
    assert nt.text_content(f'#grid .nx[data-note="{sid}"]') == "Guest lecture on FPGAs"
    assert abs(bubble().bounding_box()["height"] - h0) < 0.5
    unfold = lambda s: s.replace("\r\n ", "")
    assert "DESCRIPTION:" in unfold(nt.evaluate("planner.buildIcs().text")) and "Note: Guest lecture on FPGAs" in unfold(nt.evaluate("planner.buildIcs().text"))
    assert "FPGAs" not in nt.evaluate("planner.buildHtmlTable()")
    nt.click(f'#grid .nx[data-note="{sid}"]')
    nt.check("#notePub")
    nt.click("#noteSave")
    nt.wait_for_timeout(200)
    assert "<i>Guest lecture on FPGAs</i>" in nt.evaluate("planner.buildHtmlTable()")
    kept = nt.evaluate("JSON.stringify(planner.state)")
    nt.keyboard.press("Control+z")
    nt.wait_for_timeout(200)
    assert nt.evaluate(f"planner.state.notes['{sid}'].pub") is False
    nt.keyboard.press("Control+z")
    nt.wait_for_timeout(200)
    assert not nt.evaluate(f"(planner.state.notes || {{}})['{sid}']") and not nt.query_selector(f'#grid .nx[data-note="{sid}"]')
    note_file = Path(tmp) / "noted_plan.json"
    note_file.write_text(kept, encoding="utf-8")
    nt.set_input_files("#fileIn", str(note_file))
    nt.wait_for_timeout(300)
    assert nt.evaluate(f"planner.state.notes['{sid}'].t") == "Guest lecture on FPGAs"
    nt.close()
    print("app OK         : a note on a class meeting: on its date line, in the .ics, in the Moodle table when marked, undoable, kept in JSON")
    # carry a plan over (entry 50): a 2026 plan of the course (same timetable, 2026 calendar) saved in this
    # browser is offered; by teaching week every piece that finds a class sits in the same week and the
    # same k-th class of its kind, with its note and the design's titles; undo empties it again; in order
    # places them all and keeps each lab stream's order; a year with no calendar here is refused
    cy = browser.new_page(viewport={"width": 1600, "height": 900})
    cy.on("pageerror", lambda e: errors.append(str(e)))
    cy.goto(built.as_uri())
    cy.wait_for_selector("#grid .ses")
    slot_js = """(() => { const V = planner.view, S = planner.state, o = {};
      for (const [id, p] of Object.entries(S.place)) { const s = V.sesById[p.sid];
        o[id] = s.kind === 'asst' ? 'a' + s.week : [s.kind === 'lab' ? 'lab' + V.sched.streams.findIndex(x => x.key === s.stream) : s.atype, s.week,
          V.sched.sessions.filter(q => q.week === s.week && (s.kind === 'lab' ? q.stream === s.stream : q.kind === 'content' && q.atype === s.atype)).indexOf(s)].join('|'); }
      return o; })()"""
    cy.evaluate("planner.commit(st => { st.year = 2026; st.place = {}; })")
    cy.click("#btnAuto")
    cy.wait_for_timeout(200)
    cy.evaluate("""planner.commit(st => { const s = planner.view.sched.sessions.find(q => q.kind === 'content' && q.week === 4);
      st.notes = {[s.sid]: {t: 'from 2026', pub: false}}; (st.design.units[0].titles = st.design.units[0].titles || [])[0] = 'Carried title'; })""")
    old_slots, old_n = cy.evaluate(slot_js), cy.evaluate("Object.keys(planner.state.place).length")
    old_json = cy.evaluate("JSON.stringify(planner.state)")
    cy.evaluate("planner.commit(st => { st.year = 2027; st.place = {}; st.notes = {}; st.design.units[0].titles = []; })")
    cy.click("#btnFile")
    cy.click("#mCarry")
    assert cy.is_visible("#carrydlg") and "2026 Semester 1" in cy.inner_text('#cFrom [data-cfrom="0"]')
    cy.click('#cFrom [data-cfrom="0"]')
    cy.wait_for_timeout(300)
    new_slots = cy.evaluate(slot_js)
    assert new_slots and all(old_slots[k] == v for k, v in new_slots.items()), (old_slots, new_slots)
    assert f"of {old_n} pieces placed" in cy.inner_text("#cOut")
    assert list(cy.evaluate("planner.state.notes").values()) == [{"t": "from 2026", "pub": False}]
    assert cy.evaluate("planner.state.design.units[0].titles[0]") == "Carried title"
    cy.click("#carrydlg [data-cclose]")
    cy.keyboard.press("Control+z")
    cy.wait_for_timeout(200)
    assert cy.evaluate("Object.keys(planner.state.place).length") == 0
    cy.click("#btnFile")
    cy.click("#mCarry")
    cy.check("#carrydlg input[value=order]")
    cy.click('#cFrom [data-cfrom="0"]')
    cy.wait_for_timeout(300)
    assert cy.evaluate("Object.keys(planner.state.place).length") == old_n, cy.inner_text("#cOut")
    assert cy.evaluate("""planner.view.sched.streams.every(st => { const V = planner.view, S = planner.state;
      const xs = V.items.filter(it => it.kind === 'lab' && it.stream === st.key && S.place[it.id]).map(it => V.sesById[S.place[it.id].sid].date);
      return xs.every((d, i) => !i || xs[i - 1] <= d); })""")
    old_file = Path(tmp) / "plan_2025.json"
    old_file.write_text(old_json.replace('"year":2026', '"year":2025'), encoding="utf-8")
    cy.set_input_files("#carryIn", str(old_file))
    cy.wait_for_timeout(300)
    assert "no 2025 Semester 1 calendar" in cy.inner_text("#cOut")
    cy.close()
    print("app OK         : carry a plan over from another year: by week (same week and slot) or in order (all placed, labs in order); undoable")

    # settings: Clear plan empties the timetable (undo brings it back); Clear everything, after a
    # second click, forgets every saved course and plan and leaves no course open (light/dark stays)
    assert fresh.evaluate("Object.keys(planner.state.place).length") > 0
    fresh.click("#btnCog")
    fresh.click("#btnClear")
    assert fresh.evaluate("Object.keys(planner.state.place).length") == 0
    fresh.keyboard.press("Control+z")
    fresh.wait_for_timeout(200)
    assert fresh.evaluate("Object.keys(planner.state.place).length") > 0
    plan_file = Path(tmp) / "kept_plan.json"
    plan_file.write_text(fresh.evaluate("JSON.stringify(planner.state)"), encoding="utf-8")
    fresh.click("#btnCog")
    fresh.click("#btnReset")
    assert fresh.evaluate("planner.state") is not None          # the first click only arms it
    fresh.click("#btnReset")
    fresh.wait_for_timeout(200)
    assert fresh.evaluate("planner.state") is None
    assert [k for k in fresh.evaluate("Object.keys(localStorage)") if k != "coursePlanner:dark"] == []
    assert fresh.evaluate("document.querySelector('#fCourse').value") == ""
    print("app OK         : Clear plan (undoable) and Clear everything (two clicks, nothing saved left)")
    # the Import icon in the toolbar works with no course open: it brings the plan back
    assert fresh.is_visible("#btnImport") and fresh.is_enabled("#btnImport")
    with fresh.expect_file_chooser() as fc:
        fresh.click("#btnImport")
    fc.value.set_files(str(plan_file))
    fresh.wait_for_selector("#grid .ses")
    assert fresh.evaluate("planner.state.course") == "ZEIT2208" and fresh.evaluate("Object.keys(planner.state.place).length") > 0
    print("app OK         : the Import icon opens an exported plan, with no course open")
    browser.close()

assert not errors, errors
