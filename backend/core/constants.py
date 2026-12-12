"""Static data taken from the requirement PDF (AQM forms and file indexes)."""

# AQM Index (1. Academic File)
ACADEMIC_FILE_ITEMS = [
    "Academic Calendar", "Syllabus", "Time Table", "Academic Diary",
    "Lecture Engagement Register", "University Question Papers", "Books Refered",
    "Question Bank (Theory)", "Question Bank (Objective)", "Attendance Record",
    "Continuous Assessment Record", "Unit Test : Question Paper, Result",
    "Lab Manual", "Assignments/Tutorial", "Subject Notes in OBE Format",
    "Presentations (PPTs)", "Additional Topics covered (other than syllabus)",
    "Model Answer Sheets", "Expert Lectures Records",
    "Industrial or Site Visit Records", "Visual Aids",
]

# AQM Index (2. Personal File)
PERSONAL_FILE_ITEMS = [
    "Resume/ Biodata", "Teaching Load", "Proctor Record",
    "Institute Responsibility Records", "Department Responsibility Records",
    "Leave Record", "Research Paper Publications",
    "FDP, Training, Seminar, Webinar Attended",
    "National / International Conferences", "Any special Achievements / Awards",
]

# Academic Quality Monitoring form: (code, group heading, particular)
AQM_PARTICULARS = [
    ("A", "Preparation of Course File", None),
    ("A1", "Preparation of Course File", "% Notes completed"),
    ("A2", "Preparation of Course File", "As per syllabus"),
    ("A3", "Preparation of Course File", "Quality of notes"),
    ("A4", "Preparation of Course File", "Figures, tables, examples etc."),
    ("B", "Preparation of PPT", None),
    ("B1", "Preparation of PPT", "% Completed in PPT"),
    ("B2", "Preparation of PPT", "As per syllabus"),
    ("B3", "Preparation of PPT", "Quality of PPT"),
    ("B4", "Preparation of PPT", "Figures, tables, examples etc."),
    ("C", "Visual Aids", None),
    ("D", "Expert's Lecture", None),
    ("E", "Industrial/Site Visit", None),
    ("F", "Role as Proctor", None),
]

DEFAULT_FEEDBACK_QUESTIONS = [
    {"id": "q1", "text": "Syllabus coverage and pace of teaching"},
    {"id": "q2", "text": "Clarity of explanation / communication"},
    {"id": "q3", "text": "Use of PPT, visual aids and examples"},
    {"id": "q4", "text": "Punctuality and regularity"},
    {"id": "q5", "text": "Doubt solving and approachability"},
]
