% Question 1: classify integers greater than 1 by their prime factorisation.
%
%   swipl q1_prolog/classify.pl
%   ?- classify(30).            describe one integer
%   ?- class(30, C).            every class of 30
%   ?- class(N, sphenic).       every sphenic number in the dataset
%   ?- classes(49, Cs).         the classes of 49 as a list

:- use_module(library(lists)).
:- use_module(library(apply)).

% ---- Facts ---------------------------------------------------------------
% facts.pl stores factor(N, P, E): the prime P divides N exactly E times.
% For example 12 = 2^2 x 3 is stored as factor(12, 2, 2) and factor(12, 3, 1).
:- ensure_loaded(facts).

% number_in_dataset(?N): N has at least one stored factor.
number_in_dataset(N) :-
    setof(X, P^E^factor(X, P, E), Ns),
    member(N, Ns).

% factorisation(?N, -Factors): Factors is a list of Prime-Exponent pairs.
% Stored facts are used first. An integer outside the dataset is factorised
% on demand, so the user can ask about any integer greater than 1.
factorisation(N, Factors) :-
    number_in_dataset(N),
    findall(P-E, factor(N, P, E), Factors).
factorisation(N, Factors) :-
    integer(N), N > 1,
    \+ factor(N, _, _),
    factorise(N, 2, Factors).

% factorise(+N, +P, -Factors): trial division, starting from the divisor P.
% Factors is unified only after each cut. The rules below call this with a
% partly filled list such as [_-1], and matching it in the clause head would
% skip the stopping clause and loop forever.
factorise(1, _, Factors) :- !, Factors = [].
factorise(N, P, Factors) :- P * P > N, !, Factors = [N-1].
factorise(N, P, Factors) :-
    N mod P =:= 0, !,
    divide_out(N, P, 0, E, M),
    Next is P + 1,
    Factors = [P-E|Rest],
    factorise(M, Next, Rest).
factorise(N, P, Factors) :-
    Next is P + 1,
    factorise(N, Next, Factors).

divide_out(N, P, E0, E, M) :-
    N mod P =:= 0, !,
    N1 is N // P,
    E1 is E0 + 1,
    divide_out(N1, P, E1, E, M).
divide_out(M, _, E, E, M).

% ---- Rules ---------------------------------------------------------------
% Each rule matches the shape of the factorisation.

% p
prime(N) :- factorisation(N, [_-1]).

% p^k with k >= 1. A prime is p^1, so every prime is also a prime power.
prime_power(N) :- factorisation(N, [_-_]).

% p x q (different primes) or p^2
semiprime(N) :- factorisation(N, [_-1, _-1]).
semiprime(N) :- factorisation(N, [_-2]).

% p x q x r, three different primes
sphenic(N) :- factorisation(N, [_-1, _-1, _-1]).

% no prime is repeated
square_free(N) :-
    factorisation(N, Factors),
    forall(member(_-E, Factors), E =:= 1).

% ---- Queries -------------------------------------------------------------

% class(?N, ?Class): N belongs to Class. Works in either direction.
class(N, prime)       :- prime(N).
class(N, prime_power) :- prime_power(N).
class(N, semiprime)   :- semiprime(N).
class(N, sphenic)     :- sphenic(N).
class(N, square_free) :- square_free(N).

classes(N, Classes) :-
    factorisation(N, _),
    findall(C, class(N, C), Classes).

% multi_class(?N, -Classes): N belongs to more than one class.
multi_class(N, Classes) :-
    classes(N, Classes),
    Classes = [_, _|_].

% classify(+N): print the factorisation and classes of N.
classify(0) :- !,
    writeln('0: a zero factor makes the whole product collapse to zero.').
classify(1) :- !,
    writeln('1: the unit. It has no prime factors, so it has no class.').
classify(N) :-
    integer(N), N > 1, !,
    once(factorisation(N, Factors)),
    product_text(Factors, Text),
    once(classes(N, Classes)),
    ( Classes == [] -> Shown = 'none of the five classes'
    ; atomic_list_concat(Classes, ', ', Shown) ),
    format("~w = ~w~t~34|~w~n", [N, Text, Shown]).
classify(_) :-
    writeln('Please enter an integer greater than 1.').

% product_text(+Factors, -Text): the unit followed by the primes.
product_text(Factors, Text) :-
    maplist(power_text, Factors, Powers),
    atomic_list_concat([1|Powers], ' x ', Text).

power_text(P-1, P) :- !.
power_text(P-E, Text) :- format(atom(Text), '~w^~w', [P, E]).

% ---- Demonstration -------------------------------------------------------

demo :-
    writeln('== Classification of every integer in the dataset =='),
    forall(number_in_dataset(N), classify(N)),
    nl, writeln('== Members of each class =='),
    forall(member(C, [prime, prime_power, semiprime, sphenic, square_free]),
           ( findall(N, (number_in_dataset(N), class(N, C)), Ns),
             format("~w~t~14|~w~n", [C, Ns]) )),
    nl, writeln('== Integers in more than one class =='),
    forall(( number_in_dataset(N), multi_class(N, Cs) ),
           format("~w~t~6|~w~n", [N, Cs])),
    nl, writeln('== Integers outside the dataset, and the special cases =='),
    forall(member(N, [0, 1, 97, 1001, 1024, 2310]), classify(N)).

% Write n,class rows for scripts/compare_results.py.
export(File) :-
    setup_call_cleanup(
        open(File, write, S),
        ( writeln(S, 'n,class'),
          forall(( number_in_dataset(N), class(N, C) ), format(S, "~w,~w~n", [N, C])) ),
        close(S)).
