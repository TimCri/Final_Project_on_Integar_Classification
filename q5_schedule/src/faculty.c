#include <string.h>
#include "faculty.h"

const Faculty *find_faculty_by_name(const FacultyList *list, const char *name) {
    for (int i = 0; i < list->count; i++) {
        if (strcmp(list->faculty[i].name, name) == 0) {
            return &list->faculty[i];
        }
    }
    return NULL;
}

int faculty_teaches(const Faculty *f, const char *code) {
    size_t len = strlen(code);
    const char *p = f->courses;
    while (*p != '\0') {
        size_t n = strcspn(p, ",");
        if (n == len && strncmp(p, code, n) == 0) return 1;
        p += n;
        if (*p == ',') p++;
    }
    return 0;
}
