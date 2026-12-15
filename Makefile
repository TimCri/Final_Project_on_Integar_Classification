# COSC 369 final project. Run `make setup` once, then `make all`.
# Each question saves what it printed in its output/run.txt.

SHELL       := /bin/bash
.SHELLFLAGS := -o pipefail -c
PY          := .venv/bin/python
POPPER_TAG  := v4.4.0

.PHONY: all setup data q1 q2 q3 q4 q5 compare test ask neo4j-up neo4j-down report
all: q1 q2 q3 q4 compare q5

setup:
	python3 -m venv .venv
	$(PY) -m pip install -q -r requirements.txt
	test -d tools/Popper || git -c advice.detachedHead=false clone -q --depth 1 \
		--branch $(POPPER_TAG) https://github.com/logic-and-learning-lab/Popper.git tools/Popper

data:
	python3 scripts/build_dataset.py

q1: data
	@mkdir -p q1_prolog/output
	( swipl -g run_tests -t halt q1_prolog/tests.pl && \
	  swipl -g demo -g "export('q1_prolog/output/results.csv')" -t halt q1_prolog/classify.pl \
	) 2>&1 | tee q1_prolog/output/run.txt

q2: data
	@mkdir -p q2_datalog/output
	souffle -F q2_datalog/facts -D q2_datalog/output q2_datalog/classify.dl 2>&1 \
		| tee q2_datalog/output/run.txt

neo4j-up:
	docker compose up -d

neo4j-down:
	docker compose down

q3: data
	@mkdir -p q3_neo4j/output
	$(PY) q3_neo4j/run_neo4j.py 2>&1 | tee q3_neo4j/output/run.txt

q4: data
	@mkdir -p q4_popper/output
	$(PY) q4_popper/run_popper.py 2>&1 | tee q4_popper/output/run.txt

# Compares the saved results of q1 to q4 with the answer key.
compare:
	python3 scripts/compare_results.py

q5:
	@mkdir -p q5_schedule/output
	( $(MAKE) --no-print-directory -C q5_schedule clean && \
	  $(MAKE) --no-print-directory -C q5_schedule docs && \
	  $(MAKE) --no-print-directory -C q5_schedule -W scripts/extract_facts.py learn && \
	  $(MAKE) --no-print-directory -C q5_schedule demo && \
	  $(MAKE) --no-print-directory -C q5_schedule test ) 2>&1 | tee q5_schedule/output/run.txt

ask:
	@$(MAKE) -s -C q5_schedule ask

test: q1 q2 q3 q4 compare
	$(MAKE) -C q5_schedule test

# Builds report/COSC369_Final_Project_Report.pdf from report/src/build.py (needs Google Chrome).
CHROME := /Applications/Google Chrome.app/Contents/MacOS/Google Chrome
report:
	cd report/src && ../../$(PY) build.py
	"$(CHROME)" --headless=new --disable-gpu --no-pdf-header-footer --allow-file-access-from-files \
		--user-data-dir="$(CURDIR)/report/src/.chrome" --print-to-pdf="$(CURDIR)/report/src/raw.pdf" \
		"file://$(CURDIR)/report/src/report.html" 2>/dev/null
	$(PY) report/src/finish_pdf.py report/src/raw.pdf report/COSC369_Final_Project_Report.pdf
