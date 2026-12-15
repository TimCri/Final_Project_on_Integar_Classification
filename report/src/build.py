#!/usr/bin/env python3
"""Write report.html, the source of the project report. Run `make report` to build the PDF."""
import html

n = 0


def box(title, h=3.4):
    global n
    n += 1
    return (f'<table class="shot"><tr><th>Screenshot {n}: {title}</th></tr>'
            f'<tr><td style="height:{h}in">Paste screenshot here</td></tr></table>')


def code(s):
    return f'<pre>{html.escape(s.strip(chr(10)))}</pre>'


def table(head, *rows):
    return ('<table class="data"><thead><tr>' + ''.join(f'<th>{h}</th>' for h in head)
            + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
            + '</tbody></table>')


def steps(*s):
    return '<ol>' + ''.join(f'<li>{x}</li>' for x in s) + '</ol>'


def test(title, st, exp, shot, h=3.4):
    return (f'<div class="test"><h3>Test {title}</h3>{steps(*st)}<p><b>Expected result:</b> {exp}</p>'
            + box(shot, h)
            + '<p class="pf">Result: &#9744; Pass &nbsp;&nbsp; &#9744; Fail &nbsp;&nbsp;&nbsp; '
              'Notes: ______________________________________________</p></div>')


def b(x, y, w, h, l1, l2='', acc=False):
    t = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{"#e8eff9" if acc else "#fff"}" stroke="#44546a"/>'
    cx = x + w / 2
    if l2:
        return t + (f'<text x="{cx}" y="{y + h / 2 - 4}" text-anchor="middle" font-weight="bold">{l1}</text>'
                    f'<text x="{cx}" y="{y + h / 2 + 12}" text-anchor="middle" font-size="11">{l2}</text>')
    return t + f'<text x="{cx}" y="{y + h / 2 + 4}" text-anchor="middle" font-weight="bold">{l1}</text>'


def a(*p):
    return f'<path d="{" ".join(p)}" fill="none" stroke="#44546a" marker-end="url(#ar)"/>'


DEFS = ('<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        'orient="auto"><path d="M0 0L10 5L0 10z" fill="#44546a"/></marker></defs>')

# Figure 1: the shared dataset
d1 = ('<svg viewBox="0 0 680 290" font-size="13">' + DEFS
      + b(230, 5, 220, 44, 'data/integers.csv', '20 integers', True)
      + b(230, 79, 220, 44, 'build_dataset.py', 'factorises and formats') + a('M340 49V77'))
for x, (p, q) in zip([10, 180, 350, 520], [('Prolog', 'rules and queries'), ('Datalog', 'derived relations'),
                                          ('Neo4j', 'graph patterns'), ('Popper', 'learned rules')]):
    d1 += (b(x, 160, 150, 44, p, q) + a(f'M340 123V141H{x + 75}V158')
           + f'<path d="M{x + 75} 204V222H340" fill="none" stroke="#44546a"/>')
d1 += a('M340 222V240') + b(200, 242, 280, 44, 'compare_results.py',
                            'checks all four against the answer key', True) + '</svg>'

# Figure 3: Question 5
d2 = ('<svg viewBox="0 0 680 265" font-size="13">' + DEFS
      + b(5, 10, 190, 44, 'Two input files', 'class schedule, faculty info', True) + a('M195 32H238')
      + b(240, 10, 190, 44, 'C scheduler', 'uses libschedule.a') + a('M430 32H473')
      + b(475, 10, 200, 44, 'Schedules', 'text, CSV and Excel')
      + b(5, 110, 190, 44, 'Word syllabus, tables', 'unstructured text', True) + a('M195 132H238')
      + b(240, 110, 190, 44, 'extract_facts.py', 'learns 63 facts') + a('M430 132H473')
      + b(475, 110, 200, 44, 'Popper', 'learns the office-hours rule')
      + b(240, 210, 190, 44, 'ask.py', 'answers questions', True) + a('M335 154V208') + a('M575 154V232H432')
      + '<path d="M475 44H455V82H220V222H238" fill="none" stroke="#44546a" marker-end="url(#ar)"/></svg>')

H = []
w = H.append

w('''<div class="cover"><p class="uni">BOWIE STATE UNIVERSITY<br>Department of Computer Science</p>
<h1>Integer Classification and Professor Schedules</h1><p class="sub">Final Project Technical Report</p>
<p>COSC 369 Software Engineering I<br>Instructor: Dr. Appolo Tankeh</p>
<p>Student name: ______________________________<br><br>Date: ______________________________</p></div>''')

w('''<h2>1. Summary</h2>
<p>Four systems (Prolog, Datalog, Neo4j and Popper) classified the same 20 integers by prime factorisation. All four matched the answer key on all 100 decisions (20 integers, five classes each). Popper was not given the classification rules: it learned them from examples, and they were correct on 479 integers it had not seen.</p>
<p>A fifth system reads a course syllabus, learns facts and an office-hours rule, and answers questions about the professor's schedule. Its C program generates the same office hours as the table in the assignment.</p>
<p>Sections 4 to 8 cover the five questions. Each one explains the design, then gives numbered test steps, the expected result and a box for a screenshot.</p>''')

w('<h2 class="flow">2. System design</h2><p>One file, <code>data/integers.csv</code>, feeds Questions 1 to 4. '
  'Any difference in the results would therefore come from the system, not from the data.</p><figure>' + d1
  + '<figcaption>Figure 1. The four classification systems share one dataset and one check.</figcaption></figure>')
w('<p>Following the assignment, a number is written as the unit followed by its primes, for example 12 = 1 × 2<sup>2</sup> × 3. '
  'A zero collapses the whole product to zero, and 1 is the unit itself, so neither has a class.</p><h3>Classes</h3>')
w(table(['Class', 'Form', 'Example'], ['Prime', 'p', '7'], ['Prime power', 'p<sup>k</sup>, with k ≥ 1', '27 = 3<sup>3</sup>'],
        ['Semiprime', 'p × q, where p and q may be equal', '15 = 3 × 5 and 49 = 7<sup>2</sup>'],
        ['Sphenic', 'p × q × r, all different', '30 = 2 × 3 × 5'], ['Square-free', 'no prime is repeated', '210 = 2 × 3 × 5 × 7']))
w('<p>Because k may be 1, every prime is also a prime power.</p><h3>Test integers</h3><p>The dataset holds the 15 integers '
  'suggested in the assignment, plus 2, 8, 13, 90 and 210. Twelve of the 20 belong to more than one class.</p>')
w(table(['Integers', 'Classes', 'More than one class'], ['2, 7, 13', 'prime, prime power, square-free', '<b>Yes</b>'],
        ['49, 121', 'prime power, semiprime', '<b>Yes</b>'], ['15, 77', 'semiprime, square-free', '<b>Yes</b>'],
        ['30, 42, 66, 70, 105', 'sphenic, square-free', '<b>Yes</b>'], ['8, 16, 27', 'prime power', 'No'],
        ['210', 'square-free', 'No'], ['12, 36, 60, 90', 'none of the five', 'No']))
w('<p>The answer key is computed separately. It applies each definition by brute force and never looks at prime exponents, '
  'so it does not share the logic it checks.</p>')

w('<h2>3. Setup for testing</h2><p>Run every command in a terminal opened in the project\'s main folder. The project was '
  'tested on macOS with SWI-Prolog 10.0.2, Soufflé 2.5, Python 3.13, Neo4j 5 and Popper 4.4.0.</p>')
w(test('3.1: install and start Neo4j',
       ['Install the logic systems, if they are missing:' + code('brew install swi-prolog\nbrew install souffle-lang/souffle/souffle'),
        'Install the Python packages and Popper:' + code('make setup'),
        'Open Docker Desktop and wait until it says it is running. Then start Neo4j and check it:'
        + code('make neo4j-up\ndocker compose ps')],
       'the last command lists a <code>neo4j</code> service with a status that starts with <code>Up</code>. Neo4j stops '
       'when Docker Desktop closes, so after a restart repeat this step before Test 6.1.',
       'Neo4j running in Docker', 2.2))

# Question 1
w('<h2>4. Question 1: Prolog</h2><p>The Prolog program stores each factorisation as facts and recognises a class by the '
  'shape of the factor list. It can also classify integers outside the dataset, by factorising them on demand.</p>'
  '<h3>Facts and rules</h3><p><code>factor(N, P, E)</code> means that the prime P divides N exactly E times. So 12 = '
  '2<sup>2</sup> × 3 is stored as two facts:</p>' + code('factor(12, 2, 2).\nfactor(12, 3, 1).')
  + '<p><code>factorisation(N, Factors)</code> collects those facts into a list of prime-exponent pairs. Each class is '
    'then a pattern:</p>' + code('''prime(N)       :- factorisation(N, [_-1]).
prime_power(N) :- factorisation(N, [_-_]).
semiprime(N)   :- factorisation(N, [_-1, _-1]).
semiprime(N)   :- factorisation(N, [_-2]).
sphenic(N)     :- factorisation(N, [_-1, _-1, _-1]).
square_free(N) :-
    factorisation(N, Factors),
    forall(member(_-E, Factors), E =:= 1).'''))
w('<h3>How facts and rules answer a query</h3><p>For the query <code>class(49, C)</code>, Prolog tries the <code>class</code> '
  'rules from top to bottom:</p>'
  + steps('It finds the fact <code>factor(49, 7, 2)</code> and builds the list <code>[7-2]</code>.',
          '<code>[7-2]</code> does not match the prime pattern <code>[_-1]</code>, so that rule fails and Prolog backtracks.',
          'It matches <code>[_-_]</code>, so the first answer is <code>prime_power</code>.',
          'Asked for more, Prolog continues and matches <code>[_-2]</code>, so the next answer is <code>semiprime</code>.')
  + '<p>The facts state what is known, and the rules state what it means. Unification matches the two, and backtracking '
    'finds every answer. The same rules also run in reverse: <code>class(N, sphenic)</code> lists every sphenic number in '
    'the dataset.</p>')
w(test('4.1: unit tests and full classification',
       ['Run:' + code('make q1'), 'Scroll to the line <code>All 22 tests passed</code> and the classification list below it.'],
       'all 22 tests pass, and all 20 integers are listed with their classes.',
       'Prolog unit tests and classification of all 20 integers', 4.2))
w(test('4.2: user queries',
       ['Start Prolog:' + code('swipl q1_prolog/classify.pl'),
        'Type each query in the table and press Enter. If Prolog waits after an answer, press <code>;</code> for the next one.',
        'Type <code>halt.</code> to leave.'],
       'the answers in this table.</p>'
       + table(['Query', 'Answer'], ['<code>classify(30).</code>', '1 x 2 x 3 x 5: sphenic, square_free'],
               ['<code>class(49, C).</code>', 'prime_power, then semiprime'],
               ['<code>findall(N, class(N, sphenic), Ns).</code>', '[30, 42, 66, 70, 105]'],
               ['<code>classify(1001).</code>', '1 x 7 x 11 x 13: sphenic, square_free (not in the dataset)'],
               ['<code>classify(0).</code>', 'the whole product collapses to zero']) + '<p>',
       'Prolog queries and answers'))

# Question 2
w('<h2>5. Question 2: Datalog</h2><p>The Datalog program, written for Soufflé, stores one relation and derives every class '
  'from it.</p><h3>Relation and rules</h3><p><code>factor(n, p, e)</code> holds an integer, a prime factor and its exponent. '
  'Two derived relations count the primes. For 12 = 2<sup>2</sup> × 3, <code>distinct_primes</code> is 2 (different primes) '
  'and <code>total_primes</code> is 3 (the sum of the exponents).</p>' + code('''prime(n)       :- total_primes(n, 1).
prime_power(n) :- distinct_primes(n, 1).
semiprime(n)   :- total_primes(n, 2).
sphenic(n)     :- distinct_primes(n, 3), total_primes(n, 3).
has_square(n)  :- factor(n, _, e), e > 1.
square_free(n) :- integer(n), !has_square(n).''')
  + '<h3>Stored facts and derived classifications</h3>'
  + table(['', 'Stored facts', 'Derived classifications'], ['Example', '<code>factor(30, 2, 1)</code>', '<code>sphenic(30)</code>'],
          ['Source', 'Read from <code>factor.facts</code>', 'Computed by the rules'],
          ['When the data changes', 'The file is edited', 'Recomputed on the next run'],
          ['Database term', 'Extensional database', 'Intensional database'])
  + '<p>No file says that 30 is sphenic. Soufflé applies the rules to the 41 stored facts until nothing new can be derived. '
    'Storing the classes as well would repeat information and could contradict the factors. Prolog searches for one answer '
    'at a time, while Soufflé computes every member of every class at once.</p>')
w(test('5.1: all integers in each class', ['Run:' + code('make q2')],
       'one list per class, then the integers in several classes and in none.</p>'
       + table(['List', 'Expected integers'], ['prime', '2, 7, 13'], ['prime_power', '2, 7, 8, 13, 16, 27, 49, 121'],
               ['semiprime', '15, 49, 77, 121'], ['sphenic', '30, 42, 66, 70, 105'],
               ['square_free', '2, 7, 13, 15, 30, 42, 66, 70, 77, 105, 210'],
               ['multi_class', '12 integers, each with its number of classes'], ['unclassified', '12, 36, 60, 90']) + '<p>',
       'Datalog results for each class', 3.8))

# Question 3
w('<h2>6. Question 3: Neo4j</h2><p>The graph links each integer to its primes, so a class becomes a pattern of '
  'relationships.</p><h3>Graph model</h3>'
  + table(['Element', 'Meaning', 'Count or property'], ['<code>(:Integer)</code>', 'an integer to classify', '20 nodes'],
          ['<code>(:Prime)</code>', 'a prime factor', '6 nodes'], ['<code>(:Category)</code>', 'one of the five classes', '5 nodes'],
          ['<code>[:HAS_FACTOR]</code>', 'integer to prime', '<code>exponent</code> property'],
          ['<code>[:BELONGS_TO]</code>', 'integer to category', 'added by the queries'])
  + '<h3>Classification queries</h3><p>Each query counts an integer\'s <code>HAS_FACTOR</code> relationships or checks '
    'their exponents. This one finds the sphenic numbers and links them to their category:</p>'
  + code('''MATCH (i:Integer)-[f:HAS_FACTOR]->(:Prime)
WITH i, count(f) AS primes, max(f.exponent) AS largest
WHERE primes = 3 AND largest = 1
MATCH (c:Category {name: 'sphenic'})
MERGE (i)-[:BELONGS_TO]->(c)
RETURN i.value AS n ORDER BY n;''')
  + table(['Class', 'Pattern in the graph'], ['Prime', 'one relationship, with exponent 1'],
          ['Prime power', 'one relationship, with any exponent'], ['Semiprime', 'the exponents add up to 2'],
          ['Sphenic', 'three relationships, all with exponent 1'], ['Square-free', 'no relationship has an exponent above 1']))
w('<h3>Graph visualisation</h3><figure><img src="../../q3_neo4j/output/graph.png"><figcaption>Figure 2. Six integers '
  'with their primes and classes, drawn from the Neo4j database.</figcaption></figure><p>The relationships hold everything '
  'that classification needs. In Figure 2, 30 and 105 each have three arrows to primes, all labelled 1, so both are sphenic. '
  '49 has one arrow labelled 2, so it is both a prime power and a semiprime. 12 has an arrow labelled 2 and another labelled '
  '1, which matches no class. Shared primes are also visible: 7 divides 7, 49, 77 and 105.</p>')
w(test('6.1: load the graph and run the queries',
       ['Make sure Docker Desktop is open and Neo4j is running (Test 3.1), then run:' + code('make q3'),
        'Scroll to the tables <code>members_of_each_class</code> and <code>classes_of_each_integer</code>.'],
       '5 categories, 20 integers and 6 primes are loaded. The class sizes are prime 3, prime_power 8, semiprime 4, '
       'sphenic 5 and square_free 11.',
       'Neo4j results in tabular form', 4.2))
w('<p><b>Using Neo4j Aura instead of Docker:</b> set the connection from the credentials file Aura gave you, then run '
  '<code>make q3</code> as above. The loader removes only <code>Integer</code>, <code>Prime</code> and <code>Category</code> '
  'nodes, so other data in the database is kept. For Test 6.2, open the instance in the Aura console and use <b>Query</b> '
  'instead of <code>localhost:7474</code>.</p>'
  + code("export NEO4J_URI='neo4j+s://<instance id>.databases.neo4j.io'\nexport NEO4J_USER='<username>'\n"
         "export NEO4J_PASSWORD='<password>'"))
w(test('6.2: view the graph in Neo4j Browser',
       ['Open <code>http://localhost:7474</code> in a web browser.',
        'Sign in with the username <code>neo4j</code> and the password <code>integers369</code>.',
        'Paste this query into the query box at the top of the page, then click the run button. Cypher runs inside Neo4j, '
        'not in the terminal.' + code('''MATCH path = (i:Integer)-[:HAS_FACTOR|BELONGS_TO]->()
WHERE i.value IN [7, 12, 30, 49, 77, 105]
RETURN path;''')],
       'a graph of the six integers with their primes and categories, matching Figure 2.',
       'Graph in Neo4j Browser', 4.2))

# Question 4
w('<h2>7. Question 4: Popper</h2><p>Popper was given examples and background knowledge, but no classification rules. It '
  'learned a correct rule for all five classes, two more than the assignment requires.</p><h3>What Popper is given</h3>'
  + table(['File', 'Contents'],
          ['<code>bk.pl</code>', 'Background knowledge for the 20 integers: number of distinct primes, total primes, '
                                 'largest exponent, and whether the integer is even or odd'],
          ['<code>exs.pl</code>', 'Positive and negative examples, such as <code>pos(sphenic(30))</code> and '
                                  '<code>neg(sphenic(60))</code>'],
          ['<code>bias.pl</code>', 'The hypothesis space: which properties a rule may use, their types, and at most 3 '
                                   'conditions and 4 variables per rule'])
  + '<p>Even and odd are irrelevant to every class. They were included to see whether Popper would ignore them, and it '
    'did.</p><h3>Rules discovered</h3>' + code('''prime(A)       :- total_primes(A,B), one(B).
prime_power(A) :- distinct_primes(A,B), one(B).
semiprime(A)   :- total_primes(A,B), two(B).
sphenic(A)     :- distinct_primes(A,B), total_primes(A,B), three(B).
square_free(A) :- distinct_primes(A,B), total_primes(A,B).''')
  + '<p>The square-free rule uses the same variable B twice. It says that the number of distinct primes equals the total '
    'number of primes, which is true only when no prime is repeated. The order of the conditions can change between runs, '
    'but the meaning does not.</p>')
w('<h3>How Popper learns, compared with Prolog and Datalog</h3><p>Popper <i>learns from failures</i> in a loop:</p>'
  + steps('<b>Generate</b> a small rule allowed by the bias.', '<b>Test</b> it on the examples, using Prolog.',
          '<b>Constrain</b> the search. If the rule covers a negative example it is too general, so Popper also rules out '
          'more general versions. If it misses positive examples it is too specific, so Popper rules out more specific '
          'versions as complete solutions.',
          'Repeat, trying short rules first, until a solution covers every positive example and no negative one.')
  + table(['', 'Prolog and Datalog (deductive)', 'Popper (inductive)'], ['Starts from', 'facts and rules', 'facts and examples'],
          ['Produces', 'classifications', 'rules'], ['Direction', 'general to specific', 'specific to general'],
          ['Certainty', 'conclusions follow from the rules', 'rules fit the examples and must be tested on new data'])
  + '<p>That last row is why the learned rules were tested on integers that Popper had not seen.</p>')
w(test('7.1: learn the rules', ['Run:' + code('make q4'), 'Scroll to the heading <code>Rules discovered</code>.'],
       'five rules equivalent to those above. Each solution reports precision 1.00 and recall 1.00.',
       'Rules learned by Popper'))
w(test('7.2: classify unseen integers', ['In the same output, scroll to <code>Test on 479 unseen integers</code>.'],
       'no false positives (FP) or false negatives (FN) on the integers from 2 to 500 that were not used for learning.</p>'
       + table(['Class', 'TP', 'TN', 'FP', 'FN', 'Accuracy'], ['prime', '92', '387', '0', '0', '100%'],
               ['prime_power', '106', '373', '0', '0', '100%'], ['semiprime', '149', '330', '0', '0', '100%'],
               ['sphenic', '56', '423', '0', '0', '100%'], ['square_free', '294', '185', '0', '0', '100%']) + '<p>',
       'Learned rules tested on unseen integers'))

# Question 5
w('<h2>8. Question 5: Syllabus and professor schedule</h2><p>This system extends the midterm project. The midterm answered '
  'questions from a facts file that was typed by hand. This version reads the Word syllabus itself, learns an office-hours '
  'rule, and uses both to answer questions.</p><figure>' + d2 + '<figcaption>Figure 3. The C scheduler (top) and the '
  'learning system (middle) both supply the question-answering program.</figcaption></figure>')
w('<h3>C program and modules</h3><p>The program takes exactly two input files: a class schedule and a faculty-information '
  'file. It places office hours after a morning class until 1:00 PM and in the two hours before an evening class. If more '
  'hours are required, it uses other free time near classes, then the professor\'s preferred days. Office hours never '
  'overlap a class.</p>'
  + table(['Module', 'Purpose'], ['<code>course.c</code>', 'days, times and course data'],
          ['<code>faculty.c</code>', 'finding professors and the courses they teach'],
          ['<code>parser.c</code>', 'reading and checking the two input files'],
          ['<code>scheduler.c</code>', 'placing office hours and writing the results'],
          ['<code>main.c</code>', 'command line, warnings and overall control']))
w('<h3>Static library</h3><p>A static library is an archive of compiled object files. At link time, the linker copies the '
  'code the program needs from the archive into the executable, so the finished program runs without the library file. A '
  'shared library, by contrast, is loaded when the program runs. The first four modules are archived as '
  '<code>libschedule.a</code>:</p>'
  + code('''cc -Iinclude -c src/parser.c -o build/parser.o        (compile each module)
ar rcs lib/libschedule.a build/course.o build/faculty.o \\
    build/parser.o build/scheduler.o
cc -o bin/scheduler build/main.o -Llib -lschedule      (link)''')
  + '<p><code>ar rcs</code> adds the object files (r), creates the archive if needed (c) and writes an index of its symbols '
    '(s). <code>-Llib</code> tells the linker where to look, and <code>-lschedule</code> means <code>libschedule.a</code>.</p>')
w('<h3>Makefile</h3><p>Each Makefile rule names a target, the files it depends on and the commands that build it. '
  '<code>make</code> compares timestamps and rebuilds only the targets that are older than something they depend on. The '
  'chain runs from source files to object files, library, program, schedules and Excel workbook. A change to one C file '
  'therefore recompiles that file alone, then repeats the later steps. A change to an input file only regenerates the '
  'documents. The compiler also records which headers each file includes, so editing a header rebuilds the right '
  'modules.</p>')
w('<h3>Input files: local or Internet</h3><p>Both input files are stored locally in <code>q5_schedule/data</code>. Their '
  'paths are passed on the command line, and the program opens them with <code>fopen</code>. Local files were chosen '
  'because the program then works without a network, gives the same result on every run and needs no download code in C. '
  'The drawback is that someone must replace the files when the schedule changes.</p>')
w('<h3>Learning facts and rules</h3><p>A Python script finds patterns in the syllabus, such as "Office Hours: '
  'Tue/Thursday: 10:45-1pm", and turns them into Prolog facts. It learned 63 facts: 52 from the syllabus, and 11 more from '
  'the tables in the assignment.</p><p>Popper then learned when the professor holds office hours:</p>'
  + code('''office_hour(Course,Day,Start,End) :-
    class_end(Course,Day,Start), one_pm(End), morning(Start).
office_hour(Course,Day,Start,End) :-
    class_start(Course,Day,End), two_hours_before(Start,End), evening(End).''')
  + '<p>The variables are renamed here for reading. In words: office hours run from the end of a morning class until '
    '1:00 PM, and for the two hours before an evening class. Popper trained on COSC 369 and COSC 631 only. The rule then '
    'predicted both COSC 330 office hours correctly.</p>')
w(test('8.1: build the library and generate the schedules',
       ['Run:' + code('make q5'), 'Scroll to the top of the output, which shows the compile, <code>ar</code> and link commands.',
        'List the contents of the library:' + code('ar t q5_schedule/lib/libschedule.a')],
       'the build has no compiler warnings, and 57 courses and 28 faculty members are loaded. The library lists '
       '<code>course.o</code>, <code>faculty.o</code>, <code>parser.o</code> and <code>scheduler.o</code>. The warning about '
       'Marcella Wilson is correct: two of those classes overlap in the source schedule.',
       'Build output and library contents'))
w(test('8.2: the Makefile rebuilds only what changed',
       ['Mark one source file as changed, then build twice:'
        + code('touch q5_schedule/src/parser.c\nmake -C q5_schedule\nmake -C q5_schedule')],
       'the first build compiles only <code>parser.c</code>, then rebuilds the library, program and documents. The second '
       'reports that there is nothing to be done.',
       'Incremental build', 2.6))
w(test('8.3: generated schedule',
       ['Open <code>q5_schedule/output/faculty_schedule.xlsx</code> in Excel.', 'Select the sheet <code>Dr. Appolo Tankeh</code>.'],
       'three classes, and the same office hours as the assignment:</p>'
       + table(['Day', 'Office hours', 'Course'], ['Monday', '10:45 AM - 1:00 PM', 'COSC 330'],
               ['Tuesday', '10:45 AM - 1:00 PM', 'COSC 369'], ['Wednesday', '10:45 AM - 1:00 PM', 'COSC 330'],
               ['Wednesday', '3:00 PM - 5:00 PM', 'COSC 631'], ['Thursday', '10:45 AM - 1:00 PM', 'COSC 369']) + '<p>',
       'Excel schedule for Dr. Tankeh'))
w(test('8.4: learned facts and rule',
       ['Open <code>q5_schedule/output/run.txt</code>, which holds the output of <code>make q5</code>.',
        'Find <code>Learned 63 facts</code>, <code>Learned rules</code> and <code>Prediction for the held-out course</code>.'],
       'two learned rules, and both COSC 330 predictions marked correct.',
       'Learned facts, rules and prediction'))
w(test('8.5: ask questions',
       ['Start the program:' + code('make ask'), 'Type each question in the table, then <code>quit</code>.'],
       'the answers in this table. The last question checks that the program refuses to guess.</p>'
       + table(['Question', 'Expected answer'], ["When are Dr. Tankeh's office hours?", 'the five periods in Test 8.3'],
               ['Is Dr. Tankeh available on Wednesday at 4 PM?', 'Yes, office hours from 3:00 PM to 5:00 PM'],
               ['Is Dr. Tankeh free on Tuesday at 10 AM?', 'No, teaching COSC 369'],
               ['What are the prerequisites for COSC 369?', 'COSC 214 or COSC 330'],
               ['When is the final exam?', 'Monday, December 21, 2026'],
               ["When are Dr. Smith's office hours?", 'no information about a professor named Smith']) + '<p>',
       'Questions and answers', 4.0))
w(test('8.6: automated tests', ['Run:' + code('make -C q5_schedule test')],
       '<code>Ran 12 tests</code> and <code>OK</code>. The tests compare the C output and the learned rule with the '
       'assignment\'s table, and check that no office hours overlap a class.',
       'Question 5 automated tests', 2.8))

# Comparison
w('<h2>9. Comparison and findings</h2>'
  + table(['System', 'How a class is expressed', 'Who writes the rules', 'Correct decisions'],
          ['Prolog', 'pattern of a factor list', 'programmer', '100 of 100'],
          ['Datalog', 'counts over a relation', 'programmer', '100 of 100'],
          ['Neo4j', 'pattern of relationships', 'programmer', '100 of 100'],
          ['Popper', 'learned rule', 'learned from examples', '100 of 100'])
  + '''<ul><li><b>Prolog</b> suits interactive questions. It is the only one of the four set up to factorise and classify a new integer on request.</li><li><b>Datalog</b> has the shortest rules and returns every class in one run.</li><li><b>Neo4j</b> makes shared factors visible, but needs a running database server.</li><li><b>Popper</b> needs no hand-written rules, but depends on well-chosen examples and background knowledge.</li></ul>
<p>Testing also found a real defect. An early version of the Prolog factorisation looped forever on integers outside the dataset, because a partly filled list skipped the stopping condition. The unit test for 97 exposed it, and it was corrected.</p>''')
w(test('9.1: compare all four systems', ['After Tests 4.1, 5.1, 6.1 and 7.1, run:' + code('make compare')],
       'every integer is marked correct for all four systems, and each system matches 100 of 100 decisions.',
       'Comparison of the four systems', 4.2))
w('''<h3>Limitations</h3><ul><li>The office-hours rule was learned from three examples, and only one is for an evening class. More schedules would be needed to trust it for other professors.</li><li>Popper's background knowledge already counts the primes. It learned how to combine those counts, not how to factorise.</li><li>The fact extractor expects headings worded like those in this syllabus. A different layout would need new patterns.</li><li>Office rooms and required hours for the CTEC faculty are assumptions carried over from the midterm.</li></ul>
<h2 class="flow">10. Conclusion</h2><p>Prime factorisation is enough to classify integers in four quite different systems, and all four agree. The deductive systems apply rules that a person wrote, while Popper recovered equivalent rules from 20 examples. The same method worked on the syllabus: facts extracted from a document, plus a learned rule, were enough to answer questions about a professor's schedule.</p>
<h2 class="flow">11. Assistance and references</h2><h3>Assistance</h3><p>Claude Code, an AI assistant from Anthropic, helped write the project code, the tests and this report. The C code and CTEC schedule data in Question 5 come from the midterm project.</p><p>Other people who helped, and how: ______________________________________________</p>
<h3>References</h3><ul><li>A. Cropper and R. Morel, "Learning programs by learning from failures," <i>Machine Learning</i>, 2021. https://arxiv.org/abs/2005.02259</li><li>Popper: https://github.com/logic-and-learning-lab/Popper</li><li>SWI-Prolog: https://www.swi-prolog.org</li><li>Soufflé: https://souffle-lang.github.io</li><li>Neo4j Cypher Manual: https://neo4j.com/docs/cypher-manual/</li><li>GNU Make Manual: https://www.gnu.org/software/make/manual/</li><li>COSC 369 Software Engineering I syllabus, Bowie State University, 2026.</li></ul>''')

CSS = '''@page{size:Letter;margin:.9in 1in}body{font:11pt/1.42 Arial,Helvetica,sans-serif;color:#1a1a1a;margin:0}
h1{font-size:25pt;line-height:1.2;margin:1.3in 0 .15in}h2{font-size:17pt;color:#1f3864;margin:0 0 8pt;break-before:page}
h2.flow{break-before:auto;margin-top:22pt}h3{font-size:12.5pt;color:#1f3864;margin:16pt 0 5pt}h2,h3{break-after:avoid}
p{margin:0 0 8pt}ol,ul{margin:0 0 8pt;padding-left:22pt}li{margin-bottom:4pt}sup{line-height:0}
.cover{text-align:center;padding-top:1in}.cover p{margin-bottom:.45in}.uni{font-weight:bold}.sub{font-size:15pt}
code,pre{font-family:Menlo,"Courier New",monospace;font-size:9pt}
pre{background:#f3f4f6;border:1px solid #d5d8dd;padding:6pt 8pt;margin:4pt 0 8pt;white-space:pre-wrap;break-inside:avoid;line-height:1.4}
table{border-collapse:collapse;width:100%;margin:4pt 0 10pt}.data{font-size:10pt;break-inside:avoid}
.data th,.data td{border:1px solid #b8bec8;padding:4pt 7pt;text-align:left;vertical-align:top}.data th{background:#e8eff9}
.shot{break-inside:avoid;margin:8pt 0}.shot th{border:1.5px solid #44546a;background:#e8eff9;padding:5pt 8pt;text-align:left;font-size:10pt}
.shot td{border:1.5px solid #44546a;text-align:center;vertical-align:middle;color:#667}
.test{break-inside:avoid}.pf{font-size:10pt}
figure{margin:6pt 0 10pt;text-align:center;break-inside:avoid}figure svg,figure img{width:100%}figcaption{font-size:9.5pt;color:#444}'''

body = ''.join(H).replace('<p></p>', '')
with open('report.html', 'w', encoding='utf-8') as f:
    f.write(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>COSC 369 Final Project Report</title>'
            f'<style>{CSS}</style></head><body>{body}</body></html>')
print(f'report.html written with {n} screenshot boxes')
