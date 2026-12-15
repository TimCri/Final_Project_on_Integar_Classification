# Comparison of the four implementations

| n | Factorisation | Classes | More than one class | Prolog | Datalog | Neo4j | Popper |
|---|---|---|---|---|---|---|---|
| 2 | 1 x 2 | prime, prime_power, square_free | **yes** | correct | correct | correct | correct |
| 7 | 1 x 7 | prime, prime_power, square_free | **yes** | correct | correct | correct | correct |
| 8 | 1 x 2^3 | prime_power | no | correct | correct | correct | correct |
| 12 | 1 x 2^2 x 3 | none | no | correct | correct | correct | correct |
| 13 | 1 x 13 | prime, prime_power, square_free | **yes** | correct | correct | correct | correct |
| 15 | 1 x 3 x 5 | semiprime, square_free | **yes** | correct | correct | correct | correct |
| 16 | 1 x 2^4 | prime_power | no | correct | correct | correct | correct |
| 27 | 1 x 3^3 | prime_power | no | correct | correct | correct | correct |
| 30 | 1 x 2 x 3 x 5 | sphenic, square_free | **yes** | correct | correct | correct | correct |
| 36 | 1 x 2^2 x 3^2 | none | no | correct | correct | correct | correct |
| 42 | 1 x 2 x 3 x 7 | sphenic, square_free | **yes** | correct | correct | correct | correct |
| 49 | 1 x 7^2 | prime_power, semiprime | **yes** | correct | correct | correct | correct |
| 60 | 1 x 2^2 x 3 x 5 | none | no | correct | correct | correct | correct |
| 66 | 1 x 2 x 3 x 11 | sphenic, square_free | **yes** | correct | correct | correct | correct |
| 70 | 1 x 2 x 5 x 7 | sphenic, square_free | **yes** | correct | correct | correct | correct |
| 77 | 1 x 7 x 11 | semiprime, square_free | **yes** | correct | correct | correct | correct |
| 90 | 1 x 2 x 3^2 x 5 | none | no | correct | correct | correct | correct |
| 105 | 1 x 3 x 5 x 7 | sphenic, square_free | **yes** | correct | correct | correct | correct |
| 121 | 1 x 11^2 | prime_power, semiprime | **yes** | correct | correct | correct | correct |
| 210 | 1 x 2 x 3 x 5 x 7 | square_free | no | correct | correct | correct | correct |

- Prolog: 100 of 100 decisions match the answer key
- Datalog: 100 of 100 decisions match the answer key
- Neo4j: 100 of 100 decisions match the answer key
- Popper: 100 of 100 decisions match the answer key
