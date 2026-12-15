#!/usr/bin/env python3
"""Checks for Question 5. Run with `make test`."""
import unittest

from ask import DAYS, HERE, UNKNOWN, Assistant, rows

A = Assistant()


class Schedules(unittest.TestCase):
    def test_c_output_matches_lecturer_table(self):
        made = {(c, d, s, e) for p, c, d, s, e in A.office if p == A.professor}
        self.assertEqual(made, set(rows("office_time(C, D, S, E)")))

    def test_learned_rules_match_lecturer_table(self):
        self.assertEqual(set(rows("office_hour(C, D, S, E)")), set(rows("office_time(C, D, S, E)")))

    def test_syllabus_agrees_with_class_schedule_file(self):
        made = {(c[1], d, c[4], c[5]) for c in A.classes if c[0] == A.professor for d in c[3]}
        self.assertEqual(made, set(rows("class_time(C, D, S, E)")))

    def test_no_office_hours_during_classes(self):
        for p, _, day, start, end in A.office:
            for c in A.classes:
                if c[0] == p and day in c[3]:
                    self.assertFalse(start < c[5] and c[4] < end, (p, day, c[1]))

    def test_no_overlapping_office_hours(self):
        for i, a in enumerate(A.office):
            for b in A.office[i + 1:]:
                if a[0] == b[0] and a[2] == b[2]:
                    self.assertFalse(a[3] < b[4] and b[3] < a[4], (a, b))

    def test_everyone_gets_the_required_hours(self):
        for line in (HERE / "data/faculty_info.txt").read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                name, _, hours = line.split("|")[:3]
                total = sum(e - s for p, _, _, s, e in A.office if p == name)
                self.assertEqual(total, int(hours) * 60, name)


class Answers(unittest.TestCase):
    def check(self, question, *expected):
        answer = A.answer(question)
        for text in expected:
            self.assertIn(text, answer, question)

    def test_office_hours(self):
        self.check("When are Dr. Tankeh's office hours?", "Monday: 10:45 AM - 1:00 PM (COSC 330)",
                   "Wednesday: 3:00 PM - 5:00 PM (COSC 631)")
        self.check("office hours on friday?", "no office hours on Friday")
        self.check("wen are profesor tankehs ofice hours on thursdy", "Thursday: 10:45 AM")

    def test_availability(self):
        self.check("Is Dr. Tankeh available Wednesday at 4 PM?", "Yes")
        self.check("Can I see the professor on Thursday at noon?", "Yes")
        self.check("Is Dr. Tankeh free Tuesday at 10 AM?", "No", "COSC 369")
        self.check("Is Dr. Tankeh free Friday at 10 AM?", "doesn't show")
        self.check("Is Dr. Tankeh available Monday at 1 PM?", "doesn't show")  # ends at 1:00

    def test_classes(self):
        self.check("When does COSC 330 meet?", "Monday and Wednesday 9:30 AM - 10:45 AM", "CS 311")
        self.check("What time is class?", "COSC 369", "COSC 330", "COSC 631")
        self.check("Who teaches COSC 631?", "Dr. Appolo Tankeh")
        self.check("What does Curtis Roberts teach?", "CTEC222.170", "CTEC335.180")

    def test_syllabus(self):
        self.check("What are the prerequisites for COSC 369?", "COSC 214 or COSC 330")
        self.check("What is the professor's email?", "atankeh@bowiestate.edu")
        self.check("How much is the final project worth?", "30%")
        self.check("How much is the midterm worth?", "20%")
        self.check("What grade is 89.5?", "grade of B")
        self.check("What grade is 120?", "0 to 100")
        self.check("When is the final exam?", "December 21, 2026")
        self.check("When is the midterm?", "October 13, 2026")
        self.check("Can I use my phone in class?", "prohibited")

    def test_refuses_what_it_does_not_know(self):
        self.check("When are Dr. Smith's office hours?", "no information", "Smith")
        self.check("When does COSC 999 meet?", "no information", "COSC 999")
        self.check("What are the prerequisites for COSC 631?", "only have the syllabus")
        for question in ("Who won the game last night?", "What is the weather on Monday at noon?"):
            self.assertEqual(A.answer(question), UNKNOWN)

    def test_every_weekday_is_understood(self):
        for day in DAYS:
            self.check(f"Dr. Tankeh office hours {day}", day.title())


if __name__ == "__main__":
    unittest.main(verbosity=2)
