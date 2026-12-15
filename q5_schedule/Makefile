# Question 5: C scheduler, static library, documents and syllabus learning.
#
#   make        build the library and program, then generate the schedules
#   make learn  learn facts from the syllabus and rules from the office hours
#   make ask    ask questions about the professor's schedule
#   make demo   answer a fixed list of questions
#   make test   check the schedules, the learned rules and the answers

CC      := cc
CFLAGS  := -std=c11 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Iinclude -O2
PYTHON  ?= $(or $(wildcard ../.venv/bin/python),python3)

LIB_OBJ := build/course.o build/faculty.o build/parser.o build/scheduler.o
LIB     := lib/libschedule.a
BIN     := bin/scheduler
INPUTS  := data/class_schedule.txt data/faculty_info.txt
REPORT  := output/schedule_report.txt
EXCEL   := output/faculty_schedule.xlsx
FACTS   := output/syllabus_facts.pl
RULES   := output/learned_rules.pl

.PHONY: all docs learn ask demo test clean
all: docs

# 1. Compile each module. -MMD writes the header dependencies to build/*.d.
build/%.o: src/%.c | build
	$(CC) $(CFLAGS) -MMD -c $< -o $@

# 2. Archive the modules into a static library.
$(LIB): $(LIB_OBJ) | lib
	rm -f $@
	ar rcs $@ $^

# 3. Link main.o with the library.
$(BIN): build/main.o $(LIB) | bin
	$(CC) -o $@ build/main.o -Llib -lschedule

# 4. Run the program on its two input files.
$(REPORT): $(BIN) $(INPUTS) | output
	./$(BIN) $(INPUTS)

# 5. Convert the CSV output to an Excel workbook.
$(EXCEL): $(REPORT) scripts/csv_to_excel.py
	$(PYTHON) scripts/csv_to_excel.py output/class_schedule.csv output/office_hours.csv $@

docs: $(EXCEL)

# 6. Learn from the unstructured documents.
$(FACTS): scripts/extract_facts.py data/COSC369_syllabus.docx data/lecturer_tables.txt | output
	$(PYTHON) scripts/extract_facts.py

$(RULES): scripts/learn_rules.py learn/bias.pl $(FACTS)
	$(PYTHON) scripts/learn_rules.py

learn: $(RULES)

ask: docs learn
	$(PYTHON) scripts/ask.py

demo: docs learn
	$(PYTHON) scripts/ask.py --demo

test: docs learn
	$(PYTHON) scripts/test_q5.py

build lib bin output:
	mkdir -p $@

clean:
	rm -rf build bin lib

-include $(wildcard build/*.d)
