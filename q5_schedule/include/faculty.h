#ifndef FACULTY_H
#define FACULTY_H

#include "course.h"

#define MAX_FACULTY 100
#define DEPT_LEN    48
#define COURSES_LEN 256

typedef struct {
    char name[NAME_LEN];
    char department[DEPT_LEN];
    int weekly_office_hours;      /* required office hours per week, in whole hours */
    char office_room[ROOM_LEN];
    unsigned char preferred_days; /* DAY_* bitmask, used as fallback when teaching
                                      days alone can't cover the required hours */
    char courses[COURSES_LEN];    /* comma-separated codes of the courses taught */
} Faculty;

typedef struct {
    Faculty faculty[MAX_FACULTY];
    int count;
} FacultyList;

/* Returns a pointer to the faculty member named `name`, or NULL if not found. */
const Faculty *find_faculty_by_name(const FacultyList *list, const char *name);

/* True if `code` is in the faculty member's list of courses taught. */
int faculty_teaches(const Faculty *f, const char *code);

#endif /* FACULTY_H */
