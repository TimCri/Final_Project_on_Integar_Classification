% Question 5 knowledge base: learned facts + learned rules + a few definitions.
:- use_module(library(clpfd)).
:- style_check(-singleton).   % Popper's rules are loaded exactly as learned

:- ensure_loaded('output/syllabus_facts').
:- ensure_loaded('output/learned_rules').

% The vocabulary Popper's rules are written in, for any course and any time.
class_start(Course, Day, T) :- class_time(Course, Day, T, _).
class_end(Course, Day, T)   :- class_time(Course, Day, _, T).
noon(720).
one_pm(780).
two_pm(840).
morning(T) :- T #< 720.
evening(T) :- T #>= 1020.
one_hour_before(S, E)  :- E #= S + 60.
two_hours_before(S, E) :- E #= S + 120.

% letter_grade(+Course, +Score, -Letter), from the syllabus grade scale.
% The scale is in whole percentages, so 89.5 counts as 89.
letter_grade(Course, Score, Letter) :-
    Whole is floor(Score),
    grade(Course, Low, High, Letter),
    Whole >= Low, Whole =< High.
