% Learned by Popper from examples. Not written by hand.

prime(A) :- one(B), total_primes(A,B).

prime_power(A) :- one(B), distinct_primes(A,B).

semiprime(A) :- two(B), total_primes(A,B).

sphenic(A) :- three(B), distinct_primes(A,B), total_primes(A,B).

square_free(A) :- distinct_primes(A,B), total_primes(A,B).
