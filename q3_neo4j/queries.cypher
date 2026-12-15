// Question 3: classify integers by matching the shape of the graph.
// Each query starts with "// name:" so run_neo4j.py can label its result table.
// They can also be pasted into Neo4j Browser one at a time.

// ---- (c) Identify each class and link its integers to the category --------

// name: prime
// One HAS_FACTOR relationship, with exponent 1.
MATCH (i:Integer)-[f:HAS_FACTOR]->(:Prime)
WITH i, count(f) AS primes, sum(f.exponent) AS total
WHERE primes = 1 AND total = 1
MATCH (c:Category {name: 'prime'})
MERGE (i)-[:BELONGS_TO]->(c)
RETURN i.value AS n ORDER BY n;

// name: prime_power
// One HAS_FACTOR relationship, with any exponent.
MATCH (i:Integer)-[f:HAS_FACTOR]->(:Prime)
WITH i, count(f) AS primes
WHERE primes = 1
MATCH (c:Category {name: 'prime_power'})
MERGE (i)-[:BELONGS_TO]->(c)
RETURN i.value AS n ORDER BY n;

// name: semiprime
// The exponents add up to 2.
MATCH (i:Integer)-[f:HAS_FACTOR]->(:Prime)
WITH i, sum(f.exponent) AS total
WHERE total = 2
MATCH (c:Category {name: 'semiprime'})
MERGE (i)-[:BELONGS_TO]->(c)
RETURN i.value AS n ORDER BY n;

// name: sphenic
// Three HAS_FACTOR relationships, all with exponent 1.
MATCH (i:Integer)-[f:HAS_FACTOR]->(:Prime)
WITH i, count(f) AS primes, max(f.exponent) AS largest
WHERE primes = 3 AND largest = 1
MATCH (c:Category {name: 'sphenic'})
MERGE (i)-[:BELONGS_TO]->(c)
RETURN i.value AS n ORDER BY n;

// name: square_free
// No HAS_FACTOR relationship has an exponent above 1.
MATCH (i:Integer)
WHERE NOT EXISTS { MATCH (i)-[f:HAS_FACTOR]->(:Prime) WHERE f.exponent > 1 }
MATCH (c:Category {name: 'square_free'})
MERGE (i)-[:BELONGS_TO]->(c)
RETURN i.value AS n ORDER BY n;

// ---- (d) Results in tabular form ------------------------------------------

// name: members_of_each_class
MATCH (c:Category)
OPTIONAL MATCH (i:Integer)-[:BELONGS_TO]->(c)
WITH c, i ORDER BY i.value
RETURN c.name AS class, count(i) AS members, collect(i.value) AS integers
ORDER BY class;

// name: classes_of_each_integer
MATCH (i:Integer)
OPTIONAL MATCH (i)-[:BELONGS_TO]->(c:Category)
WITH i, c ORDER BY c.name
WITH i, collect(c.name) AS classes
MATCH (i)-[f:HAS_FACTOR]->(p:Prime)
WITH i, classes, f, p ORDER BY p.value
RETURN i.value AS n,
       collect(toString(p.value) + '^' + toString(f.exponent)) AS factors,
       classes, size(classes) > 1 AS multiple_classes
ORDER BY n;

// ---- (e) Graph visualisation ----------------------------------------------

// name: graph
// In Neo4j Browser this draws six integers with their primes and classes.
MATCH path = (i:Integer)-[:HAS_FACTOR|BELONGS_TO]->()
WHERE i.value IN [7, 12, 30, 49, 77, 105]
RETURN path;
