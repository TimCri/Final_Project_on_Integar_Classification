/*
 * COSC 369 - Final project, Question 5
 *
 * Reads exactly two input files, a class schedule and a faculty-information
 * file, and writes each professor's teaching schedule and office hours.
 *
 * Usage: scheduler <class_schedule_file> <faculty_info_file>
 * Run it from q5_schedule/: results are written to output/.
 */
#include <errno.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>

#include "course.h"
#include "faculty.h"
#include "parser.h"
#include "scheduler.h"

#define REPORT_FILE  "output/schedule_report.txt"
#define OFFICE_FILE  "output/office_hours.csv"
#define COURSES_FILE "output/class_schedule.csv"

/* Warns when the two input files disagree about who teaches what. */
static void check_inputs(const CourseList *courses, const FacultyList *faculty) {
    for (int i = 0; i < courses->count; i++) {
        const Course *c = &courses->courses[i];
        const Faculty *f = find_faculty_by_name(faculty, c->instructor);
        if (f == NULL)
            fprintf(stderr, "Warning: %s teaches %s but is not in the faculty file\n",
                    c->instructor, c->code);
        else if (!faculty_teaches(f, c->code))
            fprintf(stderr, "Warning: %s is not in the faculty file's course list for %s\n",
                    c->code, c->instructor);
    }
}

/* Warns when a professor's classes overlap. Sections that meet at exactly the
   same time are treated as one combined class. */
static void check_class_conflicts(const CourseList *courses) {
    for (int i = 0; i < courses->count; i++) {
        for (int j = i + 1; j < courses->count; j++) {
            const Course *a = &courses->courses[i], *b = &courses->courses[j];
            int same_time = a->start_min == b->start_min && a->end_min == b->end_min;
            if (strcmp(a->instructor, b->instructor) == 0 && (a->days & b->days) && !same_time
                && a->start_min < b->end_min && b->start_min < a->end_min)
                fprintf(stderr, "Warning: %s has overlapping classes %s and %s\n",
                        a->instructor, a->code, b->code);
        }
    }
}

int main(int argc, char *argv[]) {
    static CourseList courses;
    static FacultyList faculty;
    static OfficeScheduleList office;

    if (argc != 3) {
        fprintf(stderr, "Usage: %s <class_schedule_file> <faculty_info_file>\n", argv[0]);
        return 1;
    }
    if (load_course_list(argv[1], &courses) != 0 || load_faculty_list(argv[2], &faculty) != 0)
        return 1;
    printf("Loaded %d courses and %d faculty members.\n", courses.count, faculty.count);

    check_inputs(&courses, &faculty);
    check_class_conflicts(&courses);
    generate_office_schedules(&courses, &faculty, &office);

    for (int i = 0; i < office.count; i++) {
        const OfficeSchedule *s = &office.schedules[i];
        if (s->minutes_assigned < s->minutes_required)
            fprintf(stderr, "Warning: only %d of %d office-hour minutes fit for %s\n",
                    s->minutes_assigned, s->minutes_required, s->instructor);
    }

    if (mkdir("output", 0755) != 0 && errno != EEXIST) {
        perror("output");
        return 1;
    }
    if (write_report(REPORT_FILE, &courses, &faculty, &office) != 0
        || write_csv_summary(OFFICE_FILE, &courses, &office) != 0
        || write_csv_courses(COURSES_FILE, &courses) != 0)
        return 1;
    printf("Wrote %s, %s and %s.\n", REPORT_FILE, OFFICE_FILE, COURSES_FILE);
    return 0;
}
