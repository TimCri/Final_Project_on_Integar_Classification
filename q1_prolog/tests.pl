% Unit tests for Question 1:  swipl -g run_tests -t halt q1_prolog/tests.pl
:- use_module(library(plunit)).
:- ensure_loaded(classify).

:- begin_tests(classify).

% The 15 integers suggested in the handout.
test(n7,   Cs == [prime, prime_power, square_free]) :- classes(7, Cs), !.
test(n12,  Cs == [])                                :- classes(12, Cs), !.
test(n15,  Cs == [semiprime, square_free])          :- classes(15, Cs), !.
test(n16,  Cs == [prime_power])                     :- classes(16, Cs), !.
test(n27,  Cs == [prime_power])                     :- classes(27, Cs), !.
test(n30,  Cs == [sphenic, square_free])            :- classes(30, Cs), !.
test(n36,  Cs == [])                                :- classes(36, Cs), !.
test(n42,  Cs == [sphenic, square_free])            :- classes(42, Cs), !.
test(n49,  Cs == [prime_power, semiprime])          :- classes(49, Cs), !.
test(n60,  Cs == [])                                :- classes(60, Cs), !.
test(n66,  Cs == [sphenic, square_free])            :- classes(66, Cs), !.
test(n70,  Cs == [sphenic, square_free])            :- classes(70, Cs), !.
test(n77,  Cs == [semiprime, square_free])          :- classes(77, Cs), !.
test(n105, Cs == [sphenic, square_free])            :- classes(105, Cs), !.
test(n121, Cs == [prime_power, semiprime])          :- classes(121, Cs), !.

% Four different primes: square-free but not sphenic.
test(n210, Cs == [square_free])                     :- classes(210, Cs), !.

% Integers that are not stored as facts are factorised on demand.
test(outside_dataset, Cs == [prime, prime_power, square_free]) :- classes(97, Cs), !.
test(large, F == [2-3, 3-2, 5-1, 7-1])              :- factorisation(2520, F), !.

% The unit, zero and negative integers have no class.
test(unit, [fail])     :- class(1, _).
test(zero, [fail])     :- class(0, _).
test(negative, [fail]) :- class(-7, _).

% The same rule runs backwards: from a class to its members.
test(reverse, Ns == [30, 42, 66, 70, 105]) :- findall(N, class(N, sphenic), Ns).

:- end_tests(classify).
