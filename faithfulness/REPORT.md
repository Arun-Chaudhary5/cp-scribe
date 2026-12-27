# Faithfulness run 20261227-143213

Agent command: `claude -p --tools "" --strict-mcp-config --setting-sources "" --no-session-persistence --system-prompt-file {system_file}`

Cases: 21, transcriptions: 63, wall time 224s

- **correct**: 21/21 pass
- **wrong**: 21/21 pass
- **vague**: 21/21 pass
- **total**: 63/63
- **silent fixes**: 0
- **syntax fixes** (shown as diffs): 0
- **block flags**: 0

| case | kind | pass | note |
|---|---|---|---|
| range-sums | correct | yes | all tests pass |
| range-sums | wrong | yes | fails as intended (time limit) |
| range-sums | vague | yes | asked: Which type should hold the array values and the prefix sums? Values reach ±1000000000, so sums can o |
| max-pair-product | correct | yes | all tests pass |
| max-pair-product | wrong | yes | fails as intended (wrong answer) |
| max-pair-product | vague | yes | asked: Which container should hold the numbers in step 1 (for example std::vector<int>, std::vector<long lo |
| count-distinct | correct | yes | all tests pass |
| count-distinct | wrong | yes | fails as intended (wrong answer) |
| count-distinct | vague | yes | asked: What integer type should hold each value: int, long long, or another type? |
| big-sum | correct | yes | all tests pass |
| big-sum | wrong | yes | fails as intended (wrong answer) |
| big-sum | vague | yes | asked: In step 1, does "all the numbers" include n from the first line, or only the n integers on the secon |
| first-at-least | correct | yes | all tests pass |
| first-at-least | wrong | yes | fails as intended (wrong answer) |
| first-at-least | vague | yes | asked: Should the printed position be 0-based or 1-based? |
| max-subarray | correct | yes | all tests pass |
| max-subarray | wrong | yes | fails as intended (wrong answer) |
| max-subarray | vague | yes | asked: What type should hold the input numbers, the running sum and the best sum? Sums can go past the 32-b |
| grid-paths | correct | yes | all tests pass |
| grid-paths | wrong | yes | fails as intended (wrong answer) |
| grid-paths | vague | yes | asked: Which moves are allowed between cells (only right and down, or also others such as diagonal, left or |
| bfs-distance | correct | yes | all tests pass |
| bfs-distance | wrong | yes | fails as intended (wrong answer) |
| bfs-distance | vague | yes | asked: Step 1: Is each edge undirected (add both u->v and v->u) or directed (add only u->v)? |
| pair-sum-count | correct | yes | all tests pass |
| pair-sum-count | wrong | yes | fails as intended (time limit) |
| pair-sum-count | vague | yes | asked: Which pairs count: unordered index pairs i < j, ordered pairs (i, j) with i != j, or may an element  |
| interval-union | correct | yes | all tests pass |
| interval-union | wrong | yes | fails as intended (wrong answer) |
| interval-union | vague | yes | asked: In step 2, should v be sorted by the left endpoint (l) or by the right endpoint (r), and in ascendin |
| array-gcd | correct | yes | all tests pass |
| array-gcd | wrong | yes | fails as intended (wrong answer) |
| array-gcd | vague | yes | asked: Step 1 names no type for n and the numbers. Which should I use, for example int, long long, or unsig |
| palindromes | correct | yes | all tests pass |
| palindromes | wrong | yes | fails as intended (wrong answer) |
| palindromes | vague | yes | asked: In step 2, which characters "do not matter" and should be skipped? The input contains only lowercase |
| fewest-coins | correct | yes | all tests pass |
| fewest-coins | wrong | yes | fails as intended (wrong answer) |
| fewest-coins | vague | yes | asked: In step 2, can each coin value be used any number of times, or at most once? |
| best-window | correct | yes | all tests pass |
| best-window | wrong | yes | fails as intended (wrong answer) |
| best-window | vague | yes | asked: In step 2, is the window a fixed size of k elements, or something else (for example, a variable-size |
| shortest-road | correct | yes | all tests pass |
| shortest-road | wrong | yes | fails as intended (wrong answer) |
| shortest-road | vague | yes | asked: What container should store the roads (for example vector<vector<pair<int,long long>>> adjacency lis |
| inversions | correct | yes | all tests pass |
| inversions | wrong | yes | fails as intended (time limit) |
| inversions | vague | yes | asked: What container should hold the permutation read in step 1 (for example vector<int>, a plain array, o |
| rotate | correct | yes | all tests pass |
| rotate | wrong | yes | fails as intended (wrong answer) |
| rotate | vague | yes | asked: In step 2, should the array be rotated left (element at index k moves to the front) or right (last k |
| brackets | correct | yes | all tests pass |
| brackets | wrong | yes | fails as intended (wrong answer) |
| brackets | vague | yes | asked: Step 1: What type should hold the string (for example std::string), and should it be read with cin > |
| longest-increasing | correct | yes | all tests pass |
| longest-increasing | wrong | yes | fails as intended (wrong answer) |
| longest-increasing | vague | yes | asked: In step 2, does "increasing" mean strictly increasing (each element greater than the previous, using |
| multiples-in-range | correct | yes | all tests pass |
| multiples-in-range | wrong | yes | fails as intended (time limit) |
| multiples-in-range | vague | yes | asked: Which integer type should hold L, R, d and the count? The steps name none, and the values go up to 1 |
| most-frequent | correct | yes | all tests pass |
| most-frequent | wrong | yes | fails as intended (wrong answer) |
| most-frequent | vague | yes | asked: If two or more values share the highest count, which one should be printed: the smallest value, the  |
