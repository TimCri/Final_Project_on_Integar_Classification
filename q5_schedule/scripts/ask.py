#!/usr/bin/env python3
"""Answer questions about professors' schedules and the COSC 369 syllabus.

    ask.py                    interactive
    ask.py "a question"       one question
    ask.py --demo             a fixed list of questions

Dr. Tankeh's answers come from the facts and rules learned from the documents.
Other professors have no syllabus here, so theirs come from the C scheduler.
A question that the data cannot answer is refused, not guessed.
"""
import csv
import re
import sys
from datetime import datetime
from difflib import get_close_matches
from pathlib import Path

import janus_swi as janus

HERE = Path(__file__).resolve().parent.parent
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday"]
LETTERS = dict(zip("MTWRF", DAYS))
UNKNOWN = ("I can't answer that from the syllabus and schedules. Try asking about office "
           "hours, classes, rooms, email, prerequisites, policies, grading or dates.")

# Words used to understand a question. Misspelled words are matched to these.
VOCABULARY = DAYS + """office hours class classes teach teaches teaching course courses email
contact room where when prerequisite prerequisites attendance late device devices phone laptop
headphones plagiarism cheating integrity grade grading weight worth exam final midterm quiz
assignment project presentation proposal reading available free schedule description about
credits rule professor instructor location meet meets percent""".split()

DEMO = [
    "When are Dr. Tankeh's office hours?",
    "Is Professor Tankeh available on Wednesday at 4 PM?",
    "Is Dr. Tankeh free on Tuesday at 10 AM?",
    "What are the office hours for COSC 631?",
    "What rule do the office hours follow?",
    "What does Dr. Tankeh teach?",
    "When does COSC 330 meet?",
    "Where is COSC 631?",
    "Who teaches COSC 369?",
    "Where is Dr. Tankeh's office?",
    "What is the professor's email?",
    "What are the prerequisites for COSC 369?",
    "What is the late work policy?",
    "How much is the final project worth?",
    "What grade is 85?",
    "When is the final exam?",
    "When is Quiz 2?",
    "When are Curtis Roberts's office hours?",
    "wen are profesor tankehs ofice hours on thursdy",
    "When are Dr. Smith's office hours?",
    "Who won the game last night?",
]


def rows(query):
    """Run a Prolog query; return its distinct solutions as tuples, in variable order."""
    names = list(dict.fromkeys(re.findall(r"\b[A-Z]\w*\b", re.sub(r"'(?:\\.|[^'])*'", "", query))))
    return list(dict.fromkeys(tuple(r[n] for n in names) for r in janus.query(query)))


def quote(text):
    return "'" + text.replace("\\", "\\\\").replace("'", "\\'") + "'"


def clock(minutes):
    return f"{(minutes // 60 - 1) % 12 + 1}:{minutes % 60:02} {'AM' if minutes < 720 else 'PM'}"


def to_minutes(text):
    t = datetime.strptime(text, "%I:%M %p")
    return t.hour * 60 + t.minute


def natural_list(items, word="and"):
    items = list(items)
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} {word} {items[-1]}"


class Assistant:
    def __init__(self):
        janus.consult(str(HERE / "knowledge.pl"))
        self.course, self.professor = rows("instructor(C, P)")[0]

        # Output of the C scheduler
        self.classes, self.office = [], []
        with open(HERE / "output/class_schedule.csv", newline="") as f:
            for r in csv.DictReader(f):
                self.classes.append((r["Instructor"], r["Code"], r["Title"],
                                     [LETTERS[d] for d in r["Days"]],
                                     to_minutes(r["Start"]), to_minutes(r["End"]), r["Room"]))
        with open(HERE / "output/office_hours.csv", newline="") as f:
            for r in csv.DictReader(f):
                self.office.append((r["Instructor"], r["RelatedCourse"], r["Day"].lower(),
                                    to_minutes(r["Start"]), to_minutes(r["End"])))

        # 'Roberts, Curtis' and 'Dr. Appolo Tankeh' are both found by surname
        self.surnames = {}
        for name in dict.fromkeys(c[0] for c in self.classes):
            bare = re.sub(r"^Dr\. ", "", name)
            surname = bare.split(",")[0] if "," in bare else bare.split()[-1]
            self.surnames.setdefault(surname.lower(), []).append(name)

    # ---- Understanding the question --------------------------------------

    def find_professors(self, question, words):
        """Return (professors, unknown name)."""
        for word in words:
            if word in self.surnames:
                return self.surnames[word], None
        titled = re.search(r"\b(?:dr|prof|professor)\b\.?\s+([a-z]+)", question, re.I)
        candidates = [w for w in words if len(w) > 4 and w not in VOCABULARY
                      and not get_close_matches(w, VOCABULARY, 1, 0.8)]
        if titled:
            candidates.insert(0, titled.group(1).lower())
        for word in candidates:
            close = get_close_matches(word, self.surnames, 1, 0.8)
            if close:
                return self.surnames[close[0]], None
        if titled and titled.group(1)[0].isupper():
            return [], titled.group(1)
        return [], None

    def find_course(self, question):
        """Return (known course codes, unknown code)."""
        m = re.search(r"\b(cosc|ctec)\s*-?\s*(\d{3}(?:\.\d{3})?)", question, re.I)
        if not m:
            return [], None
        code = m.group(1).upper() + (" " if m.group(1).lower() == "cosc" else "") + m.group(2)
        found = [c[1] for c in self.classes if c[1] == code or c[1].startswith(code + ".")]
        return found, None if found else code

    @staticmethod
    def find_time(question):
        m = re.search(r"\b(\d{1,2})(?::(\d\d))?\s*([ap])\.?m\b", question, re.I)
        if m and 1 <= int(m.group(1)) <= 12 and int(m.group(2) or 0) < 60:
            return (int(m.group(1)) % 12 + 12 * (m.group(3).lower() == "p")) * 60 + int(m.group(2) or 0)
        if re.search(r"\bnoon\b", question, re.I):
            return 720
        return None

    # ---- Schedules --------------------------------------------------------

    def office_hours(self, professor):
        """[(day, start, end, course)], in week order."""
        if professor == self.professor:
            found = [(d, s, e, c) for c, d, s, e in rows("office_hour(C, D, S, E)")]
        else:
            found = [(d, s, e, c) for p, c, d, s, e in self.office if p == professor]
        return sorted(found, key=lambda b: (DAYS.index(b[0]), b[1]))

    def answer_office_hours(self, professors, day, courses):
        lines = []
        for professor in professors:
            blocks = [b for b in self.office_hours(professor)
                      if (not day or b[0] == day) and (not courses or b[3] in courses)]
            where = (f" on {day.title()}" if day else "") + (f" for {courses[0]}" if courses else "")
            if not blocks:
                lines.append(f"{professor} has no office hours{where}.")
                continue
            lines.append(f"{professor}'s office hours{where}:")
            lines += [f"  {d.title()}: {clock(s)} - {clock(e)}" + (f" ({c})" if c else "")
                      for d, s, e, c in blocks]
        return "\n".join(lines)

    def answer_available(self, professor, day, time):
        for d, s, e, course in self.office_hours(professor):
            if d == day and s <= time < e:
                return (f"Yes. {professor} has office hours on {day.title()} from {clock(s)} to "
                        f"{clock(e)}" + (f" ({course})." if course else "."))
        for p, code, _, days, s, e, _ in self.classes:
            if p == professor and day in days and s <= time < e:
                return (f"No. {professor} is teaching {code} on {day.title()} from {clock(s)} to "
                        f"{clock(e)} and should not be interrupted.")
        return (f"{professor} has no class or office hours on {day.title()} at {clock(time)}, "
                "so the schedule doesn't show whether they are available.")

    def answer_classes(self, chosen):
        return "\n".join(f"{code} {title}: {natural_list(d.title() for d in days)} "
                         f"{clock(s)} - {clock(e)}, room {room} ({p})"
                         for p, code, title, days, s, e, room in chosen)

    # ---- Syllabus ---------------------------------------------------------

    def answer_event(self, text, has):
        """A date from the weekly timetable, or None."""
        if m := re.search(r"\b(quiz|assignment)\s*(\d)", text):
            pattern = rf"{m.group(1)} {m.group(2)}$"
        elif has("midterm") or re.search(r"\bmid[- ]?term", text):
            pattern = r".*mid[- ]?term"
        elif has("presentation"):
            pattern = r".*presentation"
        elif has("proposal"):
            pattern = r".*proposal"
        elif has("final") and has("exam"):
            pattern = r"final exam$"
        elif has("final") and has("project"):
            pattern = r"final project"
        elif has("reading"):
            pattern = r".*reading day"
        else:
            return None
        for week, date, event in rows(f"event({quote(self.course)}, W, D, T)"):
            if re.match(pattern, event, re.I):
                d = datetime.strptime(date, "%Y-%m-%d")
                return f"{event}: {d:%A, %B} {d.day}, {d.year} (week {week}, tentative schedule)."
        return "The syllabus timetable doesn't list that."

    def answer_weight(self, text, has):
        weights = rows(f"weight({quote(self.course)}, N, P)")
        wanted = None
        if has("midterm") or re.search(r"\bmid[- ]?term", text):
            wanted = "mid-term exam"
        elif has("final"):
            wanted = "final project" if has("project") else "final exam"
        elif has("quiz") or "quizzes" in text:
            wanted = "quizzes"
        elif has("assignment") or "assignments" in text:
            wanted = "assignments"
        for name, percent in weights:
            if name == wanted:
                return f"The {name} {'are' if name.endswith('s') else 'is'} worth {percent}% of the final grade."
        return f"{self.course} grading: " + ", ".join(f"{n} {p}%" for n, p in weights) + "."

    # ---- Choosing an answer -----------------------------------------------

    def answer(self, question):
        raw = re.findall(r"[a-z]+", re.sub(r"['’]s\b", "", question.lower()))
        words = set()
        for w in raw:
            close = get_close_matches(w, VOCABULARY, 1, 0.8) if len(w) > 4 else []
            words.add(w if w in VOCABULARY or not close else close[0])

        def has(*options):
            return bool(words.intersection(options))

        professors, unknown = self.find_professors(question, raw)
        if unknown:
            return f"I have no information about a professor named {unknown}."
        courses, unknown = self.find_course(question)
        if unknown:
            return f"I have no information about {unknown}."
        text = question.lower()
        day = next((d for d in DAYS if d in words), None)
        time = self.find_time(question)

        named = professors
        if not professors and courses:
            professors = list(dict.fromkeys(c[0] for c in self.classes if c[1] in courses))
        professors = professors or [self.professor]

        # Schedule questions
        if has("rule") and has("office", "hours"):
            rules = [l for l in (HERE / "output/learned_rules.pl").read_text().splitlines()
                     if ":-" in l]
            return (f"Rules learned from {self.professor}'s office hours, as "
                    "office_hour(Course, Day, Start, End):\n  " + "\n  ".join(rules))
        if day and time is not None and (
                named or has("available", "free", "office", "hours", "professor", "instructor")
                or "see" in raw):
            return "\n".join(self.answer_available(p, day, time) for p in professors)
        if has("email", "contact"):
            found = rows(f"email({quote(professors[0])}, E)")
            return (f"{professors[0]}'s email is {found[0][0]}." if found
                    else f"I have no email address for {professors[0]}.")
        if has("hours") or has("available", "free"):
            if has("class") and not has("office"):
                return self.answer_classes(c for c in self.classes
                                           if (c[1] in courses if courses else c[0] in professors))
            return self.answer_office_hours(professors, day, courses)
        if has("office"):
            found = rows(f"office({quote(professors[0])}, R)")
            return (f"{professors[0]}'s office is {found[0][0]}." if found
                    else f"I have no confirmed office for {professors[0]}.")

        # Syllabus questions. Only COSC 369 has a syllabus.
        topics = {"late work": ["late"], "attendance": ["attendance"],
                  "devices": ["device", "devices", "phone", "laptop", "headphones"],
                  "integrity": ["plagiarism", "cheating", "integrity"]}
        topic = next((t for t, keys in topics.items() if has(*keys)), None)
        about_syllabus = (topic or has("prerequisite", "prerequisites", "grade", "grading", "weight",
                                       "worth", "percent", "description", "credits", "about"))
        other = (courses and self.course not in courses) or (named and self.professor not in named)
        if about_syllabus and other:
            return f"I only have the syllabus for {self.course}."
        if topic:
            return rows(f"policy({quote(self.course)}, {quote(topic)}, T)")[0][0]
        if has("prerequisite", "prerequisites"):
            options = [p for p, in rows(f"prerequisite_option({quote(self.course)}, P)")]
            return f"{self.course} requires {natural_list(options, 'or')}."
        if has("grade") and (m := re.search(r"(?<![\w.-])(\d+(?:\.\d+)?)(?!\s*\d)",
                                            re.sub(r"(cosc|ctec)\s*\d+", "", text))):
            found = rows(f"letter_grade({quote(self.course)}, {float(m.group(1))}, L)")
            return (f"A score of {m.group(1)}% is a grade of {found[0][0]}." if found
                    else "The grade scale runs from 0 to 100.")
        if has("worth", "weight", "percent", "grading", "grade"):
            return self.answer_weight(text, has)
        if has("credits"):
            return f"{self.course} is {rows(f'credits({quote(self.course)}, N)')[0][0]} credits."
        if has("when", "wen") or re.search(r"\b(date|day) (is|of)\b", text):
            if not other and (event := self.answer_event(text, has)):
                return event

        # Class questions
        if courses:
            if has("description", "about") and self.course in courses:
                return rows(f"description({quote(self.course)}, T)")[0][0]
            return self.answer_classes(c for c in self.classes if c[1] in courses)
        if has("teach", "teaches", "teaching", "class", "classes", "course", "courses", "schedule"):
            if named or has("professor", "instructor") or (has("class", "classes") and (
                    day or has("when", "where", "room") or "time" in raw)):
                chosen = [c for c in self.classes if c[0] in professors and (not day or day in c[3])]
                return self.answer_classes(chosen) or f"{professors[0]} has no class on {day.title()}."
        if has("instructor", "professor") and "who" in raw:
            return f"{self.professor} teaches {self.course}."
        return UNKNOWN


def main():
    assistant = Assistant()
    if sys.argv[1:] == ["--demo"]:
        for question in DEMO:
            print(f"Q: {question}\nA: {assistant.answer(question)}\n")
    elif len(sys.argv) > 1:
        print(assistant.answer(" ".join(sys.argv[1:])))
    else:
        print("Ask about a professor's schedule or the COSC 369 syllabus. Type 'quit' to stop.")
        while True:
            try:
                question = input("\n> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if question.lower() in ("quit", "exit"):
                break
            if question:
                print(assistant.answer(question))


if __name__ == "__main__":
    main()
