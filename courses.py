"""
Course profiles for the schedule planner.

------------------------------------------------------------------------------
CONFIGURE ME  (change these each year and re-run main.py)
------------------------------------------------------------------------------

Each entry in COURSES describes how one course is taught. The key is also the
command-line flag:

    python main.py                # DEFAULT_COURSE
    python main.py --zeit3220
    python main.py --zeit2208

What a profile can say (anything left out takes the value in DEFAULTS):

  course            full course code, e.g. "ZEIT3220"
  term              ADFA term code: "Z1" = Semester 1, "Z2" = Semester 2
  content_sessions  which timetabled activities carry the lecture content.
                    ["lecture"] or ["lecture", "tutorial"]. With more than one,
                    every session in the planner and the exports is labelled
                    with its type.
  lectures_per_unit number of lectures in each unit; they are named U1L1, U1L2 ...
  per_session       how many of them normally share one session
  review_label      name of a unit's review; {n} is the unit number
  review_units      units that end with a review
  optional_review_unit / optional_review_default / squeeze_from
                    one unit whose review is a switch in the planner: either
                    one session takes an extra lecture and there is no review,
                    or every session is normal and the review is added.
                    squeeze_from is the lecture that starts the crowded session.
  extra_items       [(label, slots)] placed after the last unit
  same_day          groups that ALWAYS share one session and fill it, with
                    their starting lengths in minutes, e.g.
                    [{"U5L7": 30, "U5L8": 30, "REVIEW 5": 50}]
  intro / close     (label, minutes) for a short piece on the first / last
                    session, or None for no such piece

  g_mode            how the Gs are laid out:
                      "day_start"     Gs open a session. g_count of them in
                                      total, g_last_day of them always on the
                                      last session (which then has no lectures
                                      and whose final G takes the balance).
                      "after_review"  one G straight after a unit's review, in
                                      the same session. g_count says how many
                                      reviews (from the first unit on) get one.
  g_minutes         length of a G
  g_count           see g_mode
  g_last_day        see g_mode ("day_start" only)

  labs              the labs in running order. Every lab stream (each timetabled
                    lab class) works through this list in order, one lab per
                    session; the order is never broken, but each stream can be
                    shifted on its own in the planner. A session starts as
                    "miss" when another stream has no class that week.
  study_week_labs   True adds the study recess as week 14 with each stream's
                    usual lab slot, closed until used - room for a late demo.
  assessments       {label: teaching week} markers for the Assessment column

Lengths, positions, the number of Gs and everything else here are only the
STARTING plan: all of it can be changed in the planner.
"""

DEFAULT_COURSE = "zeit3220"
YEAR = 2027                       # timetable / calendar year (or --year)

# A session is used in full (1 h 50 min of content). The planner can mark where
# the break between the two periods falls, as a band through the middle.
BREAK_MINUTES = 10
SHOW_BREAK = True

# Colour per unit (Okabe-Ito, same palette as the timetable PDF script).
UNIT_COLOURS = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00",
                "#56B4E9", "#8C564B", "#7F3FBF"]

DEFAULTS = dict(
    term="Z1",
    content_sessions=["lecture"],
    per_session=1,
    review_label="REVIEW {n}",
    review_units=[],
    optional_review_unit=None,
    optional_review_default=False,
    squeeze_from=None,
    extra_items=[],
    same_day=[],
    intro=None,
    close=None,
    g_mode="day_start",
    g_minutes=20,
    g_count=0,
    g_last_day=0,
    labs=[],
    study_week_labs=False,
    assessments={},
)

COURSES = {
    # ---- ZEIT3220 Engineering Electromagnetics -------------------------------
    # 40 mini-lectures, two per lecture day. Unit 2 squeezes three into one
    # day (or gets a review instead - a switch in the planner). U5L7, U5L8 and
    # REVIEW 5 always share one day. 12 Gs open lecture days; the last day is
    # two Gs and CLOSE.
    "zeit3220": dict(
        course="ZEIT3220",
        term="Z1",
        content_sessions=["lecture"],
        lectures_per_unit=[8, 8, 8, 8, 8],
        per_session=2,
        review_label="REVIEW {n}",
        review_units=[1, 3, 4, 5],
        optional_review_unit=2,
        optional_review_default=False,   # False = start with the 2026 pattern
        squeeze_from=2,                  # U2L2 + U2L3 + U2L4 on one day
        extra_items=[("CEA", 2)],
        same_day=[{"U5L7": 30, "U5L8": 30, "REVIEW 5": 50}],
        intro=("INTRO", 20),
        close=("CLOSE", 20),
        g_mode="day_start",
        g_minutes=20,
        g_count=12,
        g_last_day=2,
        labs=["QUCS", "1A", "1B", "1C", "1C", "CST", "2A", "2B", "2C", "2C"],
        assessments={"tht1": 3, "lab1": 6, "tht3": 7, "tht4": 10, "lab2": 13},
    ),

    # ---- ZEIT2208 Digital Electronics and Microcontrollers --------------------
    # Chunkier lectures: one per session, 4 / 5 / 5 / 4 per unit. Lecture AND
    # tutorial sessions both carry content. Every unit ends with a review; a G
    # follows the review in the same session (G1-G3 in 2026, none after the
    # Unit 4 review). Three labs, each A / B / C then a DEMO.
    "zeit2208": dict(
        course="ZEIT2208",
        term="Z1",
        content_sessions=["lecture", "tutorial"],
        lectures_per_unit=[4, 5, 5, 4],
        per_session=1,
        review_label="U{n} REVIEW",
        review_units=[1, 2, 3, 4],
        g_mode="after_review",
        g_minutes=20,
        g_count=3,
        labs=["1A", "1B", "1C", "DEMO1",
              "2A", "2B", "2C", "DEMO2",
              "3A", "3B", "3C", "DEMO3"],
        study_week_labs=True,            # week 14 is open for demos
        assessments={},
    ),
}


def profile(key):
    """The profile for `key` with the defaults filled in."""
    out = dict(DEFAULTS)
    out.update(COURSES[key])
    return out
