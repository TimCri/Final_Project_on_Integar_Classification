# Integer Classification and Professor Schedules

COSC 369 Software Engineering, final project.

Questions 1 to 4 classify integers by their prime factorisation in four different
systems, all using the same dataset. Question 5 learns facts and rules from a course
syllabus and answers questions about the professor's schedule.

| Question | Technology | Folder |
|---|---|---|
| 1 | Prolog (SWI-Prolog) | [q1_prolog](q1_prolog) |
| 2 | Datalog (Soufflé) | [q2_datalog](q2_datalog) |
| 3 | Neo4j and Cypher | [q3_neo4j](q3_neo4j) |
| 4 | Popper (inductive logic programming) | [q4_popper](q4_popper) |
| 5 | C, Python, Prolog and Popper | [q5_schedule](q5_schedule) |

## Setup

Tested on macOS with SWI-Prolog 10.0.2, Soufflé 2.5, Python 3.13 and Neo4j 5.
You also need Git, a C compiler, `make` and Docker Desktop.

```bash
brew install swi-prolog
brew install souffle-lang/souffle/souffle
make setup        # Python packages and Popper v4.4.0
make neo4j-up     # starts Neo4j; Docker Desktop must be running
```

## Run

```bash
make all          # every question, then the comparison
```

Or one at a time: `make q1`, `make q2`, `make q3`, `make q4`, `make compare`, `make q5`.
Each question saves what it printed in `output/run.txt` inside its folder.
Stop Neo4j with `make neo4j-down`.

## Dataset

[data/integers.csv](data/integers.csv) holds 20 integers: the 15 suggested in the
assignment, plus 2, 8, 13, 90 and 210. `make data` factorises them and writes the input
files for Questions 1 to 4. To use other integers, edit that file and run `make all`.

| Class | Meaning | Example |
|---|---|---|
| Prime | p | 7 |
| Prime power | p^k, k ≥ 1, so every prime is also a prime power | 27 = 3^3 |
| Semiprime | p × q, where p and q may be equal | 15 = 3 × 5, 49 = 7^2 |
| Sphenic | p × q × r, all different | 30 = 2 × 3 × 5 |
| Square-free | no prime is repeated | 210 = 2 × 3 × 5 × 7 |

[results/comparison.md](results/comparison.md) lists the classes of every integer, marks
those in more than one class, and checks all four systems against an answer key that is
computed separately by brute force.

## Question 1: Prolog

[facts.pl](q1_prolog/facts.pl) stores the factorisations, [classify.pl](q1_prolog/classify.pl)
holds the rules and [tests.pl](q1_prolog/tests.pl) the unit tests. To ask your own questions,
run `swipl q1_prolog/classify.pl`:

```prolog
?- classify(30).          % describe one integer (any integer, not only the dataset)
?- class(49, C).          % press ; for the next class
?- class(N, sphenic).     % every sphenic number in the dataset
?- multi_class(N, Cs).    % integers in more than one class
```

## Question 2: Datalog

[factor.facts](q2_datalog/facts/factor.facts) holds the stored facts as integer, prime and
exponent. [classify.dl](q2_datalog/classify.dl) derives everything else.

## Question 3: Neo4j

[load.cypher](q3_neo4j/load.cypher) creates the graph and
[queries.cypher](q3_neo4j/queries.cypher) classifies the integers:

```
(:Integer)-[:HAS_FACTOR {exponent}]->(:Prime)
(:Integer)-[:BELONGS_TO]->(:Category)
```

The graph is drawn in [graph.png](q3_neo4j/output/graph.png). To explore it, open
http://localhost:7474, sign in as `neo4j` with the password `integers369`, and run the last
query in `queries.cypher`. Type Cypher in Neo4j's query editor, not in the terminal.

Docker Desktop must be running for `make q3`. After a restart, open it and run
`make neo4j-up` again.

To use Neo4j Aura instead of Docker, take the URI, username and password from the
credentials file Aura gave you, then run:

```bash
export NEO4J_URI='neo4j+s://<instance id>.databases.neo4j.io'
export NEO4J_USER='<username>'
export NEO4J_PASSWORD='<password>'
make q3
```

The loader removes only `Integer`, `Prime` and `Category` nodes, so other data in the
database is kept.

## Question 4: Popper

Each class has a folder with background knowledge (`bk.pl`), positive and negative examples
(`exs.pl`) and the hypothesis space (`bias.pl`). Popper learns from the 20 dataset integers.
The [learned rules](q4_popper/output/learned_rules.pl) are then tested on the other 479
integers from 2 to 500.

## Question 5: Syllabus and professor schedule

```bash
make q5           # build, generate schedules, learn, answer sample questions, test
make ask          # ask your own questions
```

1. **Schedule (C).** `bin/scheduler` reads exactly two local files,
   [class_schedule.txt](q5_schedule/data/class_schedule.txt) and
   [faculty_info.txt](q5_schedule/data/faculty_info.txt), and generates teaching schedules
   and office hours. Its modules are archived in the static library `lib/libschedule.a`.
   A Python script converts the result to
   [Excel](q5_schedule/output/faculty_schedule.xlsx).
2. **Learn facts.** [extract_facts.py](q5_schedule/scripts/extract_facts.py) reads the Word
   syllabus and the [tables from the assignment](q5_schedule/data/lecturer_tables.txt), and
   writes [Prolog facts](q5_schedule/output/syllabus_facts.pl).
3. **Learn rules.** [learn_rules.py](q5_schedule/scripts/learn_rules.py) uses Popper to find
   the [rule behind the office hours](q5_schedule/output/learned_rules.pl). It trains on
   COSC 369 and COSC 631, then predicts COSC 330.
4. **Answer questions.** [ask.py](q5_schedule/scripts/ask.py) answers from those facts and
   rules, and says so when it doesn't know.

The C code and the CTEC schedule come from the midterm project. The office-hours algorithm,
the input checks and steps 2 to 4 are new.

### Limits

- The office-hours rule is learned from three examples, and only one is an evening class.
- CTEC office rooms and required hours are assumptions carried over from the midterm.
- `Warning: Wilson, Marcella J. has overlapping classes` is expected: the two sections
  overlap in the source schedule.
