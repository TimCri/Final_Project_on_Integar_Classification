% The hypothesis space: which rules Popper may consider for prime_power/1.

% Limits on the size of a rule.
max_vars(4).
max_body(3).

% The relation to learn.
head_pred(prime_power,1).

% The properties a rule body may use. even/1 and odd/1 are irrelevant to every
% class; Popper has to find that out from the examples.
body_pred(distinct_primes,2).
body_pred(total_primes,2).
body_pred(max_exponent,2).
body_pred(even,1).
body_pred(odd,1).
body_pred(one,1).
body_pred(two,1).
body_pred(three,1).
body_pred(four,1).

% Types stop Popper from mixing up an integer with a count.
type(prime_power,(integer,)).
type(distinct_primes,(integer,count)).
type(total_primes,(integer,count)).
type(max_exponent,(integer,count)).
type(even,(integer,)).
type(odd,(integer,)).
type(one,(count,)).
type(two,(count,)).
type(three,(count,)).
type(four,(count,)).
