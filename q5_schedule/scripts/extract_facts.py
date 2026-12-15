#!/usr/bin/env python3
"""Learn facts from unstructured text and write them as Prolog facts.

Reads the syllabus (a Word document) and the lecturer's tables (text copied
from the project handout). Nothing about the course is typed in here: the
patterns describe how a syllabus is worded, not what this one says.
Times are stored as minutes after midnight.
"""
import re
from datetime import datetime
from pathlib import Path

import docx

HERE = Path(__file__).resolve().parent.parent
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday"]
TIME = r"(\d{1,2}(?::\d\d)?)\s*([ap]m)?"
RANGE = re.compile(TIME + r"\s*(?:to|-|–)\s*" + TIME, re.I)
COURSE = r"[A-Z]{4} \d{3}"


def find_days(text):
    """'Tue/Thursday' -> ['tuesday', 'thursday']"""
    found = re.findall(r"\b(mon|tue|wed|thu|fri)[a-z]*", text.lower())
    return [d for d in DAYS if d[:3] in found]


def find_times(text):
    """'10:45-1pm' -> (645, 780). A missing AM/PM is worked out from the other."""
    m = RANGE.search(text)
    if not m:
        return None

    def minutes(clock, half):
        hour, _, minute = clock.partition(":")
        return (int(hour) % 12 + (12 if half == "pm" else 0)) * 60 + int(minute or 0)

    start_half, end_half = (m.group(i).lower() if m.group(i) else None for i in (2, 4))
    if not end_half:
        return None
    end = minutes(m.group(3), end_half)
    start = minutes(m.group(1), start_half or end_half)
    if not start_half and start >= end:  # 10:45-1pm cannot start at 10:45 PM
        start = minutes(m.group(1), "am")
    return (start, end) if start < end else None


def atom(value):
    if isinstance(value, int):
        return str(value)
    text = re.sub(r"\s+", " ", str(value)).strip()
    return "'" + text.replace("\\", "\\\\").replace("'", "\\'") + "'"


def read_syllabus(path):
    doc = docx.Document(str(path))
    lines = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    facts = []

    title = next(m for l in lines
                 if (m := re.match(rf"({COURSE}) \((\d) Credit\)\s+(.+?)\s{{2,}}", l)))
    course = title.group(1)
    facts += [("course_title", course, title.group(3)),
              ("credits", course, int(title.group(2)))]

    # "Label: value" lines
    labels = {}
    for line in lines:
        m = re.match(r"(Instructor|Office Location|Email|Class Hours|Office Hours):\s*(.+)", line)
        if m:
            labels.setdefault(m.group(1), m.group(2))
    professor = labels["Instructor"]
    facts += [("instructor", course, professor),
              ("office", professor, labels["Office Location"]),
              ("email", professor, labels["Email"])]
    for label, predicate in (("Class Hours", "class_time"), ("Office Hours", "office_time")):
        start, end = find_times(labels[label])
        facts += [(predicate, course, day, start, end) for day in find_days(labels[label])]

    for i, line in enumerate(lines):
        if line == "COURSE DESCRIPTION":
            facts.append(("description", course, lines[i + 1]))
        elif line.startswith("COURSE PREREQUISITE"):
            # "COSC 214 or COSC 330": any one of these is enough
            facts += [("prerequisite_option", course, c) for c in re.findall(COURSE, line)]
        elif m := re.match(r"(\d+)\s*%?\s*-\s*(\d+)\s*%\s*=\s*([A-F])$", line):
            facts.append(("grade", course, int(m.group(1)), int(m.group(2)), m.group(3)))
        elif m := re.match(r"(?:Departmental )?(Policy on [^:]+|Academic Integrity):\s*(.+)", line):
            name = m.group(1).lower()
            topic = next((t for t in ("attendance", "late work", "devices", "integrity")
                          if t in name), name)
            facts.append(("policy", course, topic, m.group(2)))

    for table in doc.tables:
        for row in table.rows:
            cells = [re.sub(r"\s+", " ", c.text).strip() for c in row.cells]
            if len(cells) == 2 and (m := re.match(r"\d+\. (.+)", cells[0])):
                facts.append(("weight", course, m.group(1).lower(), int(cells[1].rstrip("%"))))
            elif m := re.match(r"Week (\d+) ([A-Z][a-z]{2})[a-z]* (\d+),? (\d{4})", cells[0]):
                date = datetime.strptime(" ".join(m.group(2, 3, 4)), "%b %d %Y")
                for text in cells[1:]:
                    if text and not text.startswith("Chapter"):
                        facts.append(("event", course, int(m.group(1)),
                                      date.strftime("%Y-%m-%d"), text.rstrip(",.")))
    return facts


def read_lecturer_tables(path):
    text = path.read_text(encoding="utf-8")
    classes, _, office = text.partition("OFFICE HOURS")
    facts = []
    for m in re.finditer(rf"({COURSE})\s*\(([^)]+)\)\s*(.+?)\s+([A-Z]{{2}} \d+)$", classes, re.M):
        start, end = find_times(m.group(3))
        facts += [("course_title", m.group(1), m.group(2)), ("room", m.group(1), m.group(4))]
        facts += [("class_time", m.group(1), d, start, end) for d in find_days(m.group(3))]
    day = None
    for line in office.splitlines():
        if m := re.match(r"(\w+day):", line):
            day = m.group(1).lower()
        course, times = re.search(rf"\(({COURSE})\)", line), find_times(line)
        if day and course and times:
            facts.append(("office_time", course.group(1), day, *times))
    return facts


def main():
    syllabus = read_syllabus(HERE / "data/COSC369_syllabus.docx")
    tables = read_lecturer_tables(HERE / "data/lecturer_tables.txt")
    titled = {f[1] for f in syllabus if f[0] == "course_title"}
    facts = list(dict.fromkeys(
        syllabus + [f for f in tables if f[0] != "course_title" or f[1] not in titled]))

    out = ["% Learned from the syllabus and the lecturer's tables by extract_facts.py.",
           "% Times are minutes after midnight."]
    for predicate in dict.fromkeys(f[0] for f in facts):
        out.append("")
        out += [f"{predicate}({', '.join(map(atom, f[1:]))})." for f in facts if f[0] == predicate]
    (HERE / "output/syllabus_facts.pl").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Learned {len(facts)} facts ({len(syllabus)} from the syllabus).")


if __name__ == "__main__":
    main()
