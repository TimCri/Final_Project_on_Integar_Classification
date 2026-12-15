#include <stdio.h>
#include <string.h>
#include "scheduler.h"

#define WORKDAY_START (8 * 60)   /* 8:00 AM */
#define WORKDAY_END   (17 * 60)  /* 5:00 PM */
#define MIDDAY        (13 * 60)  /* 1:00 PM: hours after a morning class end here */
#define EVENING       (17 * 60)  /* 5:00 PM: classes from here on are evening classes */
#define BLOCK         120        /* usual length of an office-hour block */
#define MIN_BLOCK     30         /* shortest block worth scheduling */

static const unsigned char day_bits[NUM_DAYS] = {
    DAY_MON, DAY_TUE, DAY_WED, DAY_THU, DAY_FRI
};

static int min_int(int a, int b) { return a < b ? a : b; }
static int max_int(int a, int b) { return a > b ? a : b; }

/* Which end of a block stays fixed when it has to be shortened. */
typedef enum { KEEP_START, KEEP_END } Anchor;

/* Shortens [*start, *end) so that it does not overlap [busy_start, busy_end).
   If the fixed end is itself busy, the block becomes empty. */
static void avoid(int busy_start, int busy_end, Anchor anchor, int *start, int *end) {
    if (*start >= busy_end || busy_start >= *end) return; /* no overlap */
    if (anchor == KEEP_START) *end = max_int(*start, busy_start);
    else *start = min_int(*end, busy_end);
}

/* Adds an office-hour block, shortened to fit around the instructor's classes,
   the blocks already placed and the hours still required. */
static void place(const CourseList *courses, OfficeSchedule *sched, int day,
                  int start, int end, Anchor anchor, const char *related) {
    int remaining = sched->minutes_required - sched->minutes_assigned;
    if (remaining <= 0 || sched->block_count >= MAX_OFFICE_BLOCKS) return;

    for (int i = 0; i < courses->count; i++) {
        const Course *c = &courses->courses[i];
        if (strcmp(c->instructor, sched->instructor) == 0 && course_meets_on(c, day))
            avoid(c->start_min, c->end_min, anchor, &start, &end);
    }
    for (int i = 0; i < sched->block_count; i++) {
        const OfficeBlock *b = &sched->blocks[i];
        if (b->day_index == day) avoid(b->start_min, b->end_min, anchor, &start, &end);
    }
    if (end - start > remaining) {
        if (anchor == KEEP_START) end = start + remaining;
        else start = end - remaining;
    }
    if (end - start < min_int(MIN_BLOCK, remaining)) return;

    OfficeBlock *b = &sched->blocks[sched->block_count++];
    b->day_index = day;
    b->start_min = start;
    b->end_min = end;
    snprintf(b->related_course, sizeof(b->related_course), "%s", related);
    sched->minutes_assigned += end - start;
}

/* First choice, the pattern in the lecturer's sample table: from the end of a
   morning class until 1:00 PM, and the two hours before an evening class. */
static void place_usual_hours(const CourseList *courses, OfficeSchedule *sched) {
    for (int day = 0; day < NUM_DAYS; day++) {
        for (int i = 0; i < courses->count; i++) {
            const Course *c = &courses->courses[i];
            if (strcmp(c->instructor, sched->instructor) != 0 || !course_meets_on(c, day))
                continue;
            if (c->end_min < MIDDAY)
                place(courses, sched, day, c->end_min, MIDDAY, KEEP_START, c->code);
            if (c->start_min >= EVENING)
                place(courses, sched, day, c->start_min - BLOCK, c->start_min, KEEP_END, c->code);
        }
    }
}

/* Second choice: any other free time next to a class during the working day. */
static void place_near_classes(const CourseList *courses, OfficeSchedule *sched) {
    for (int day = 0; day < NUM_DAYS; day++) {
        for (int i = 0; i < courses->count; i++) {
            const Course *c = &courses->courses[i];
            if (strcmp(c->instructor, sched->instructor) != 0 || !course_meets_on(c, day))
                continue;
            if (c->start_min <= WORKDAY_END)
                place(courses, sched, day, max_int(WORKDAY_START, c->start_min - BLOCK),
                      c->start_min, KEEP_END, c->code);
            place(courses, sched, day, c->end_min, min_int(WORKDAY_END, c->end_min + BLOCK),
                  KEEP_START, c->code);
        }
    }
}

/* Last choice: a morning block on a preferred day without classes. */
static void place_preferred_days(const CourseList *courses, const Faculty *fac,
                                 OfficeSchedule *sched) {
    for (int day = 0; day < NUM_DAYS; day++) {
        int teaches = 0;
        for (int i = 0; i < courses->count; i++) {
            const Course *c = &courses->courses[i];
            if (strcmp(c->instructor, fac->name) == 0 && course_meets_on(c, day)) teaches = 1;
        }
        if (!teaches && (fac->preferred_days & day_bits[day]))
            place(courses, sched, day, WORKDAY_START, WORKDAY_START + BLOCK, KEEP_START, "");
    }
}

/* Orders blocks by day, then by start time (insertion sort: the list is short). */
static void sort_blocks(OfficeSchedule *sched) {
    for (int i = 1; i < sched->block_count; i++) {
        OfficeBlock b = sched->blocks[i];
        int key = b.day_index * 1440 + b.start_min;
        int j = i - 1;
        while (j >= 0 && sched->blocks[j].day_index * 1440 + sched->blocks[j].start_min > key) {
            sched->blocks[j + 1] = sched->blocks[j];
            j--;
        }
        sched->blocks[j + 1] = b;
    }
}

void generate_office_schedules(const CourseList *courses, const FacultyList *faculty,
                               OfficeScheduleList *out) {
    out->count = 0;
    for (int i = 0; i < faculty->count; i++) {
        const Faculty *fac = &faculty->faculty[i];
        OfficeSchedule *sched = &out->schedules[out->count++];
        memset(sched, 0, sizeof(*sched));
        snprintf(sched->instructor, sizeof(sched->instructor), "%s", fac->name);
        sched->minutes_required = fac->weekly_office_hours * 60;

        place_usual_hours(courses, sched);
        place_near_classes(courses, sched);
        place_preferred_days(courses, fac, sched);
        sort_blocks(sched);
    }
}

static void fmt_range(char *buf, size_t size, int start, int end) {
    char s[16], e[16];
    minutes_to_time_str(start, s, sizeof(s));
    minutes_to_time_str(end, e, sizeof(e));
    snprintf(buf, size, "%s - %s", s, e);
}

static void print_teaching_table(FILE *f, const CourseList *courses, const char *instructor) {
    fprintf(f, "  %-12s %-34s %-25s %-8s\n", "Course", "Title", "Times", "Room");
    fprintf(f, "  %-12s %-34s %-25s %-8s\n", "------", "-----", "-----", "----");
    for (int i = 0; i < courses->count; i++) {
        const Course *c = &courses->courses[i];
        if (strcmp(c->instructor, instructor) != 0) continue;

        char days[8] = { 0 };
        int p = 0;
        for (int d = 0; d < NUM_DAYS; d++) {
            if (course_meets_on(c, d)) days[p++] = day_letter(d);
        }
        days[p] = '\0';

        char range[24];
        fmt_range(range, sizeof(range), c->start_min, c->end_min);

        char times[40];
        snprintf(times, sizeof(times), "%s %s", days, range);

        fprintf(f, "  %-12s %-34s %-25s %-8s\n", c->code, c->title, times, c->room);
    }
}

static void print_office_hours(FILE *f, const OfficeSchedule *sched) {
    fprintf(f, "  OFFICE HOURS  (%.2f of %.2f required hours/week scheduled)\n",
            sched->minutes_assigned / 60.0, sched->minutes_required / 60.0);
    fprintf(f, "  NOTE: Instructors are not to be interrupted during class times.\n\n");

    for (int day = 0; day < NUM_DAYS; day++) {
        fprintf(f, "    %-10s", day_name(day));
        int printed = 0;
        for (int i = 0; i < sched->block_count; i++) {
            const OfficeBlock *b = &sched->blocks[i];
            if (b->day_index != day) continue;

            char range[24];
            fmt_range(range, sizeof(range), b->start_min, b->end_min);

            if (printed) fprintf(f, "\n    %-10s&  %s", "", range);
            else fprintf(f, "  %s", range);

            if (b->related_course[0] != '\0') fprintf(f, " (%s)", b->related_course);
            printed = 1;
        }
        if (!printed) fprintf(f, "  --");
        fprintf(f, "\n");
    }
}

int write_report(const char *filename, const CourseList *courses, const FacultyList *faculty,
                  const OfficeScheduleList *office_list) {
    FILE *f = fopen(filename, "w");
    if (!f) {
        fprintf(stderr, "Error: could not open '%s' for writing\n", filename);
        return -1;
    }

    fprintf(f, "================================================================\n");
    fprintf(f, "           FACULTY TEACHING & OFFICE HOURS SCHEDULE\n");
    fprintf(f, "================================================================\n\n");

    for (int i = 0; i < faculty->count; i++) {
        const Faculty *fac = &faculty->faculty[i];
        fprintf(f, "----------------------------------------------------------------\n");
        fprintf(f, "%s  (%s)\n", fac->name, fac->department);
        fprintf(f, "Office: %s\n", fac->office_room);
        fprintf(f, "----------------------------------------------------------------\n\n");

        fprintf(f, "CLASS SCHEDULE\n");
        print_teaching_table(f, courses, fac->name);
        fprintf(f, "\n");

        for (int j = 0; j < office_list->count; j++) {
            if (strcmp(office_list->schedules[j].instructor, fac->name) == 0) {
                print_office_hours(f, &office_list->schedules[j]);
                break;
            }
        }
        fprintf(f, "\n");
    }

    fclose(f);
    return 0;
}

int write_csv_courses(const char *filename, const CourseList *courses) {
    FILE *f = fopen(filename, "w");
    if (!f) {
        fprintf(stderr, "Error: could not open '%s' for writing\n", filename);
        return -1;
    }

    fprintf(f, "Instructor,Code,Title,Days,Start,End,Room\n");
    for (int i = 0; i < courses->count; i++) {
        const Course *c = &courses->courses[i];

        char days[8] = { 0 };
        int p = 0;
        for (int d = 0; d < NUM_DAYS; d++) {
            if (course_meets_on(c, d)) days[p++] = day_letter(d);
        }
        days[p] = '\0';

        char s[16], e[16];
        minutes_to_time_str(c->start_min, s, sizeof(s));
        minutes_to_time_str(c->end_min, e, sizeof(e));

        fprintf(f, "\"%s\",\"%s\",\"%s\",%s,%s,%s,\"%s\"\n",
                c->instructor, c->code, c->title, days, s, e, c->room);
    }

    fclose(f);
    return 0;
}

int write_csv_summary(const char *filename, const CourseList *courses, const OfficeScheduleList *office_list) {
    (void)courses;
    FILE *f = fopen(filename, "w");
    if (!f) {
        fprintf(stderr, "Error: could not open '%s' for writing\n", filename);
        return -1;
    }

    fprintf(f, "Instructor,Day,Start,End,RelatedCourse\n");
    for (int i = 0; i < office_list->count; i++) {
        const OfficeSchedule *sched = &office_list->schedules[i];
        for (int j = 0; j < sched->block_count; j++) {
            const OfficeBlock *b = &sched->blocks[j];
            char s[16], e[16];
            minutes_to_time_str(b->start_min, s, sizeof(s));
            minutes_to_time_str(b->end_min, e, sizeof(e));
            fprintf(f, "\"%s\",%s,%s,%s,%s\n",
                    sched->instructor, day_name(b->day_index), s, e, b->related_course);
        }
    }

    fclose(f);
    return 0;
}
