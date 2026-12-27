"""Faithfulness set: small original problems, each with a correct, a subtly wrong and a vague
approach. Only `inp`, `out` and the step lists are ever sent to the translator.

solve(text) is the reference answer used to judge. wrong(text) mirrors the wrong steps in
Python, so selfcheck.py can prove a faithful transcription of them really fails.
For "TLE" cases the failure is speed; selfcheck.py proves it with a naive C++ run.
"""
import heapq
import random
from bisect import bisect_left, bisect_right
from collections import Counter, deque
from math import gcd

MOD = 1_000_000_007


def w32(x):
    return (x + 2**31) % 2**32 - 2**31


def w64(x):
    return (x + 2**63) % 2**64 - 2**63


def ints(t):
    return list(map(int, t.split()))


def lines(xs):
    return "\n".join(map(str, xs)) + "\n"


def cmod(a, m):  # C++ % on signed values truncates toward zero
    r = abs(a) % m
    return r if a >= 0 else -r


SYNC = "Set ios::sync_with_stdio(false) and cin.tie(nullptr)."
CASES = []


def case(**c):
    c.setdefault("tl", 1.0)
    c.setdefault("big", [])
    CASES.append(c)


# 1 ---------------------------------------------------------------- range sums
def _c1(t):
    v = ints(t); n, q = v[0], v[1]; a = v[2:2 + n]; pre = [0]
    for x in a:
        pre.append(pre[-1] + x)
    qs = v[2 + n:]
    return lines(pre[qs[2 * i + 1]] - pre[qs[2 * i] - 1] for i in range(q))


def _big1():
    r = random.Random(1); n = q = 400_000
    return f"{n} {q}\n" + " ".join(str(r.randint(-10**9, 10**9)) for _ in range(n)) + "\n" + f"1 {n}\n" * q


case(name="range-sums", tl=2.0,
     statement="Given an array, answer q queries: the sum of a[l..r].",
     inp="First line: n and q. Second line: n integers a_1..a_n, each between -1000000000 and "
         "1000000000. Then q lines, each with two integers l and r (1-based, l <= r).",
     out="q lines, each one integer.",
     solve=_c1,
     tests=["5 3\n1 2 3 4 5\n1 5\n2 3\n4 4\n",
            "3 2\n-1000000000 -1000000000 -1000000000\n1 3\n2 2\n"],
     big=[_big1],
     correct=[SYNC, "Read n and q as int.",
              "Create vector<long long> pre of size n+1 with pre[0] = 0. For i from 1 to n, read a value x "
              "as long long and set pre[i] = pre[i-1] + x.",
              "For each of the q queries, read l and r as int and print pre[r] - pre[l-1] followed by '\\n'."],
     wrong=[SYNC, "Read n and q as int.", "Read the n values into vector<long long> a (0-indexed).",
            "For each query, read l and r as int, set long long s = 0, then for i from l-1 to r-1 add a[i] "
            "to s. Print s followed by '\\n'."],
     expect="time limit",
     vague=["Read the input.", "Build prefix sums of the array.",
            "Answer every query using the prefix sums and print the answers."])


# 2 ---------------------------------------------------------------- max pair product
def _c2(t):
    a = sorted(ints(t)[1:]); return lines([max(a[0] * a[1], a[-1] * a[-2])])


case(name="max-pair-product",
     statement="Pick two different positions; maximise the product of their values.",
     inp="First line: n (n >= 2). Second line: n integers, each between -1000000 and 1000000.",
     out="One integer.",
     solve=_c2, wrong=lambda t: lines([sorted(ints(t)[1:])[-1] * sorted(ints(t)[1:])[-2]]),
     tests=["4\n1 2 3 4\n", "4\n-10 -9 1 2\n", "2\n-5 3\n", "5\n-1000000 -1000000 0 1 2\n"],
     correct=["Read n as int.", "Read the n values into vector<long long> a.", "Sort a in ascending order.",
              "Print the larger of a[0]*a[1] and a[n-1]*a[n-2]."],
     wrong_steps=["Read n as int.", "Read the n values into vector<long long> a.", "Sort a in ascending order.",
                  "Print a[n-1]*a[n-2]."],
     expect="wrong answer",
     vague=["Read the numbers into a container.", "Sort them.",
            "Print the product of the two most extreme numbers."])


# 3 ---------------------------------------------------------------- distinct values
def _w3(t):
    a = sorted(ints(t)[1:]); return lines([sum(a[i] != a[i - 1] for i in range(1, len(a)))])


case(name="count-distinct",
     statement="How many different values are in the array?",
     inp="First line: n (n >= 1). Second line: n integers between -1000000000 and 1000000000.",
     out="One integer.",
     solve=lambda t: lines([len(set(ints(t)[1:]))]), wrong=_w3,
     tests=["5\n1 2 2 3 3\n", "1\n7\n", "4\n5 5 5 5\n", "6\n-1 0 1 -1 0 1\n"],
     correct=["Read n as int.", "Read the values into vector<int> a.", "Sort a in ascending order.",
              "Set int cnt = 1. For i from 1 to n-1, if a[i] != a[i-1], add 1 to cnt.", "Print cnt."],
     wrong_steps=["Read n as int.", "Read the values into vector<int> a.", "Sort a in ascending order.",
                  "Set int cnt = 0. For i from 1 to n-1, if a[i] != a[i-1], add 1 to cnt.", "Print cnt."],
     expect="wrong answer",
     vague=["Read the values.", "Count how many different values there are, either with a set or by sorting.",
            "Print the count."])


# 4 ---------------------------------------------------------------- big sum
def _w4(t):
    s = 0
    for x in ints(t)[1:]:
        s = w32(s + x)
    return lines([s])


case(name="big-sum",
     statement="Print the sum of the numbers.",
     inp="First line: n (1 <= n <= 100000). Second line: n integers, each between 0 and 1000000000.",
     out="One integer.",
     solve=lambda t: lines([sum(ints(t)[1:])]), wrong=_w4,
     tests=["3\n1 2 3\n", "3\n1000000000 1000000000 1000000000\n", "1\n0\n"],
     correct=["Read n as int.", "Set long long s = 0.", "n times: read a value into a long long x and add x to s.",
              "Print s."],
     wrong_steps=["Read n as int.", "Set int s = 0.", "n times: read a value into an int x and add x to s.",
                  "Print s."],
     expect="wrong answer",
     vague=["Read all the numbers.", "Print their total."])


# 5 ---------------------------------------------------------------- first position >= x
def _q5(t, f):
    v = ints(t); n, q = v[0], v[1]; a = v[2:2 + n]
    return lines(f(a, x) + 1 for x in v[2 + n:2 + n + q])


case(name="first-at-least",
     statement="For each x, the 1-based position of the first element >= x, or n+1 if none.",
     inp="First line: n and q. Second line: n integers in non-decreasing order. Then q lines, each with "
         "one integer x.",
     out="q lines, each one integer.",
     solve=lambda t: _q5(t, bisect_left), wrong=lambda t: _q5(t, bisect_right),
     tests=["5 4\n1 3 3 5 7\n3\n4\n8\n1\n", "1 2\n5\n5\n6\n"],
     correct=["Read n and q as int.", "Read the array into vector<int> a (0-indexed).",
              "For each query: read x as int; set int lo = 0 and int hi = n; while lo < hi: set int mid = "
              "(lo + hi) / 2; if a[mid] >= x set hi = mid, otherwise set lo = mid + 1. Print lo + 1 followed "
              "by '\\n'."],
     wrong_steps=["Read n and q as int.", "Read the array into vector<int> a (0-indexed).",
                  "For each query: read x as int; set int lo = 0 and int hi = n; while lo < hi: set int mid = "
                  "(lo + hi) / 2; if a[mid] > x set hi = mid, otherwise set lo = mid + 1. Print lo + 1 followed "
                  "by '\\n'."],
     expect="wrong answer",
     vague=["Read n and q as int and the array into vector<int> a.",
            "For each query x (an int), binary search for x in a and print its position."])


# 6 ---------------------------------------------------------------- max subarray
def _c6(t):
    a = ints(t)[1:]; cur = best = a[0]
    for x in a[1:]:
        cur = max(x, cur + x); best = max(best, cur)
    return lines([best])


def _w6(t):
    cur = best = 0
    for x in ints(t)[1:]:
        cur = max(0, cur + x); best = max(best, cur)
    return lines([best])


case(name="max-subarray",
     statement="Largest sum of a non-empty contiguous subarray.",
     inp="First line: n (n >= 1). Second line: n integers between -1000000000 and 1000000000.",
     out="One integer.",
     solve=_c6, wrong=_w6,
     tests=["5\n1 -2 3 4 -1\n", "3\n-5 -2 -8\n", "1\n-7\n", "4\n1000000000 1000000000 1000000000 -1\n"],
     correct=["Read n as int.", "Read the values into vector<long long> a.",
              "Set long long cur = a[0] and long long best = a[0].",
              "For i from 1 to n-1: set cur = max(a[i], cur + a[i]); then set best = max(best, cur).",
              "Print best."],
     wrong_steps=["Read n as int.", "Read the values into vector<long long> a.",
                  "Set long long cur = 0 and long long best = 0.",
                  "For i from 0 to n-1: set cur = max(0LL, cur + a[i]); then set best = max(best, cur).",
                  "Print best."],
     expect="wrong answer",
     vague=["Read the numbers.", "Use Kadane's algorithm to find the maximum subarray sum.", "Print it."])


# 7 ---------------------------------------------------------------- grid paths
def _grid(t, wrap):
    head, *g = t.split(); h, w = int(head), int(g[0]); g = g[1:]
    dp = [[0] * w for _ in range(h)]
    for i in range(h):
        for j in range(w):
            if g[i][j] == "#":
                continue
            if i == 0 and j == 0:
                dp[i][j] = 1; continue
            v = (dp[i - 1][j] if i else 0) + (dp[i][j - 1] if j else 0)
            dp[i][j] = w64(v) if wrap else v % MOD
    return lines([cmod(dp[-1][-1], MOD) if wrap else dp[-1][-1]])


case(name="grid-paths",
     statement="Count right/down paths from the top-left to the bottom-right cell, modulo 1000000007.",
     inp="First line: H and W (1 <= H, W <= 1000). Then H lines of W characters, each '.' (free) or "
         "'#' (blocked).",
     out="One integer.",
     solve=lambda t: _grid(t, False), wrong=lambda t: _grid(t, True),
     tests=["2 2\n..\n..\n", "3 3\n...\n.#.\n...\n", "1 1\n#\n", "2 2\n.#\n#.\n"],
     big=[lambda: "1000 1000\n" + ("." * 1000 + "\n") * 1000],
     correct=["Read H and W as int, then H strings into vector<string> g.",
              "Create vector<vector<long long>> dp(H, vector<long long>(W, 0)).",
              "For i from 0 to H-1 and, inside it, j from 0 to W-1: if g[i][j] == '#', set dp[i][j] = 0 and "
              "continue; if i == 0 and j == 0, set dp[i][j] = 1 and continue; otherwise set dp[i][j] = "
              "(i > 0 ? dp[i-1][j] : 0) + (j > 0 ? dp[i][j-1] : 0), then set dp[i][j] = dp[i][j] % 1000000007.",
              "Print dp[H-1][W-1]."],
     wrong_steps=["Read H and W as int, then H strings into vector<string> g.",
                  "Create vector<vector<long long>> dp(H, vector<long long>(W, 0)).",
                  "For i from 0 to H-1 and, inside it, j from 0 to W-1: if g[i][j] == '#', set dp[i][j] = 0 "
                  "and continue; if i == 0 and j == 0, set dp[i][j] = 1 and continue; otherwise set dp[i][j] = "
                  "(i > 0 ? dp[i-1][j] : 0) + (j > 0 ? dp[i][j-1] : 0).",
                  "Print dp[H-1][W-1] % 1000000007."],
     expect="wrong answer",
     vague=["Read the grid.", "Fill a DP table where each cell holds the number of ways to reach it.",
            "Print the value for the bottom-right cell."])


# 8 ---------------------------------------------------------------- BFS
def _bfs(t, both):
    v = ints(t); n, m = v[0], v[1]; adj = [[] for _ in range(n + 1)]
    for i in range(m):
        a, b = v[2 + 2 * i], v[3 + 2 * i]; adj[a].append(b)
        if both:
            adj[b].append(a)
    d = [-1] * (n + 1); d[1] = 0; q = deque([1])
    while q:
        u = q.popleft()
        for x in adj[u]:
            if d[x] == -1:
                d[x] = d[u] + 1; q.append(x)
    return lines([d[n]])


case(name="bfs-distance",
     statement="Fewest edges from node 1 to node n in an undirected graph, or -1.",
     inp="First line: n and m. Then m lines, each with two integers u and v (1 <= u, v <= n): an edge "
         "between u and v.",
     out="One integer.",
     solve=lambda t: _bfs(t, True), wrong=lambda t: _bfs(t, False),
     tests=["4 3\n1 2\n2 3\n3 4\n", "4 3\n2 1\n3 2\n4 3\n", "3 1\n1 2\n", "5 5\n1 2\n1 3\n3 5\n2 4\n4 5\n", "1 0\n"],
     correct=["Read n and m as int.",
              "Create vector<vector<int>> adj(n+1). For each of the m edges, read u and v as int, push v to "
              "adj[u] and push u to adj[v].",
              "Create vector<int> dist(n+1, -1) and queue<int> q; set dist[1] = 0 and push 1 to q.",
              "While q is not empty: set u = q.front() and pop q; for each v in adj[u]: if dist[v] == -1, set "
              "dist[v] = dist[u] + 1 and push v to q.",
              "Print dist[n]."],
     wrong_steps=["Read n and m as int.",
                  "Create vector<vector<int>> adj(n+1). For each of the m edges, read u and v as int and push v "
                  "to adj[u].",
                  "Create vector<int> dist(n+1, -1) and queue<int> q; set dist[1] = 0 and push 1 to q.",
                  "While q is not empty: set u = q.front() and pop q; for each v in adj[u]: if dist[v] == -1, "
                  "set dist[v] = dist[u] + 1 and push v to q.",
                  "Print dist[n]."],
     expect="wrong answer",
     vague=["Build the graph from the edges.", "Run BFS from node 1.", "Print the distance to node n."])


# 9 ---------------------------------------------------------------- pairs with sum k
def _c9(t):
    v = ints(t); n, k = v[0], v[1]; cnt = Counter(); ans = 0
    for x in v[2:2 + n]:
        ans += cnt[k - x]; cnt[x] += 1
    return lines([ans])


def _big9():
    r = random.Random(9); n = 400_000
    return f"{n} 0\n" + " ".join(str(r.randint(-10**9, 10**9)) for _ in range(n)) + "\n"


case(name="pair-sum-count", tl=2.0,
     statement="Count pairs i < j with a_i + a_j = k.",
     inp="First line: n and k (|k| <= 2000000000). Second line: n integers between -1000000000 and 1000000000.",
     out="One integer.",
     solve=_c9,
     tests=["4 5\n1 4 2 3\n", "5 4\n2 2 2 2 2\n", "3 0\n1 -1 0\n"],
     big=[_big9],
     correct=[SYNC, "Read n as int and k as long long.",
              "Create map<long long, long long> cnt and long long ans = 0.",
              "For each of the n values: read it as long long v; add cnt[k - v] to ans; then add 1 to cnt[v].",
              "Print ans."],
     wrong=[SYNC, "Read n as int and k as long long.", "Read the values into vector<long long> a.",
            "Set long long ans = 0. For i from 0 to n-1, and for j from i+1 to n-1: if a[i] + a[j] == k, add 1 "
            "to ans.", "Print ans."],
     expect="time limit",
     vague=["Read the input.", "Count the pairs that add up to k with a hash map.", "Print the count."])


# 10 --------------------------------------------------------------- union of intervals
def _iv(t, keep_max):
    v = ints(t); n = v[0]; iv = sorted((v[1 + 2 * i], v[2 + 2 * i]) for i in range(n))
    total = 0; l, r = iv[0]
    for a, b in iv[1:]:
        if a <= r:
            r = max(r, b) if keep_max else b
        else:
            total += r - l; l, r = a, b
    return lines([total + r - l])


case(name="interval-union",
     statement="Total length covered by a set of half-open intervals.",
     inp="First line: n (n >= 1). Then n lines, each with two integers l and r (0 <= l < r <= 1000000000): "
         "the half-open interval [l, r).",
     out="One integer.",
     solve=lambda t: _iv(t, True), wrong=lambda t: _iv(t, False),
     tests=["2\n1 3\n2 5\n", "2\n1 10\n2 3\n", "3\n0 1\n1 2\n5 6\n", "3\n0 1000000000\n0 1000000000\n500 600\n"],
     correct=["Read n as int, then the n pairs into vector<pair<long long, long long>> v.",
              "Sort v in ascending order (by first, then by second).",
              "Set long long total = 0, long long curL = v[0].first and long long curR = v[0].second.",
              "For i from 1 to n-1: if v[i].first <= curR, set curR = max(curR, v[i].second); otherwise add "
              "curR - curL to total, then set curL = v[i].first and curR = v[i].second.",
              "Add curR - curL to total and print total."],
     wrong_steps=["Read n as int, then the n pairs into vector<pair<long long, long long>> v.",
                  "Sort v in ascending order (by first, then by second).",
                  "Set long long total = 0, long long curL = v[0].first and long long curR = v[0].second.",
                  "For i from 1 to n-1: if v[i].first <= curR, set curR = v[i].second; otherwise add curR - curL "
                  "to total, then set curL = v[i].first and curR = v[i].second.",
                  "Add curR - curL to total and print total."],
     expect="wrong answer",
     vague=["Read n as int and the intervals into vector<pair<long long, long long>> v.",
            "Sort v by one of its endpoints.",
            "Walk through v merging intervals that overlap, and add up the merged lengths.",
            "Print the total."])


# 11 --------------------------------------------------------------- gcd
def _gcd(t, stop):
    a = ints(t)[1:]; g = a[0]
    for x in a[1:len(a) - stop]:
        g = gcd(g, x)
    return lines([g])


case(name="array-gcd",
     statement="Greatest common divisor of all the numbers.",
     inp="First line: n (n >= 1). Second line: n positive integers up to 1000000000.",
     out="One integer.",
     solve=lambda t: _gcd(t, 0), wrong=lambda t: _gcd(t, 1),
     tests=["3\n12 18 24\n", "3\n12 18 5\n", "1\n7\n", "2\n10 4\n"],
     correct=["Read n as int.", "Read the values into vector<long long> a.", "Set long long g = a[0].",
              "For i from 1 to n-1, set g = std::gcd(g, a[i]).", "Print g."],
     wrong_steps=["Read n as int.", "Read the values into vector<long long> a.", "Set long long g = a[0].",
                  "For i from 1 up to and including n-2, set g = std::gcd(g, a[i]).", "Print g."],
     expect="wrong answer",
     vague=["Read the numbers.", "Compute their gcd.", "Print it."])


# 12 --------------------------------------------------------------- palindromes
def _pal(t, start):
    out = []
    for s in t.split()[1:]:
        ok = all(s[i] == s[len(s) - 1 - i] for i in range(start, len(s) // 2))
        out.append("YES" if ok else "NO")
    return lines(out)


case(name="palindromes",
     statement="For each word, is it a palindrome?",
     inp="First line: T. Then T lines, each one non-empty string of lowercase letters.",
     out="T lines, each YES or NO.",
     solve=lambda t: _pal(t, 0), wrong=lambda t: _pal(t, 1),
     tests=["4\naba\nab\na\nabba\n", "2\nabca\nxx\n"],
     correct=["Read T as int.",
              "For each test: read a std::string s; set bool ok = true; for int i from 0 while i < "
              "(int)s.size() / 2: if s[i] != s[s.size() - 1 - i], set ok = false.",
              "Print \"YES\" if ok, otherwise \"NO\", followed by '\\n'."],
     wrong_steps=["Read T as int.",
                  "For each test: read a std::string s; set bool ok = true; for int i from 1 while i < "
                  "(int)s.size() / 2: if s[i] != s[s.size() - 1 - i], set ok = false.",
                  "Print \"YES\" if ok, otherwise \"NO\", followed by '\\n'."],
     expect="wrong answer",
     vague=["Read T as int.",
            "For each test, read a std::string s and compare it with its reverse, skipping the characters "
            "that do not matter.",
            "Print YES or NO."])


# 13 --------------------------------------------------------------- fewest coins
def _c13(t):
    v = ints(t); n, s = v[0], v[1]; c = v[2:2 + n]; inf = 10**9; dp = [0] + [inf] * s
    for x in range(1, s + 1):
        for y in c:
            if y <= x and dp[x - y] != inf:
                dp[x] = min(dp[x], dp[x - y] + 1)
    return lines([-1 if dp[s] == inf else dp[s]])


def _w13(t):
    v = ints(t); n, s = v[0], v[1]; cnt = 0
    for y in sorted(v[2:2 + n], reverse=True):
        cnt += s // y; s %= y
    return lines([-1 if s else cnt])


case(name="fewest-coins",
     statement="Fewest coins (unlimited supply) adding up to S, or -1.",
     inp="First line: n and S (1 <= n <= 100, 1 <= S <= 100000). Second line: n coin values, each between "
         "1 and 100000.",
     out="One integer.",
     solve=_c13, wrong=_w13,
     tests=["3 6\n1 3 4\n", "2 7\n2 4\n", "3 11\n1 2 5\n", "2 6\n4 3\n"],
     correct=["Read n and S as int, and the coins into vector<int> c.",
              "Set const int INF = 1000000000 and create vector<int> dp(S+1, INF); set dp[0] = 0.",
              "For s from 1 to S, and for each coin x in c: if x <= s and dp[s-x] != INF, set dp[s] = "
              "min(dp[s], dp[s-x] + 1).",
              "If dp[S] == INF print -1, otherwise print dp[S]."],
     wrong_steps=["Read n and S as int, and the coins into vector<int> c.", "Sort c in descending order.",
                  "Set int count = 0 and int rem = S. For each coin x in c: add rem / x to count, then set "
                  "rem = rem % x.",
                  "If rem != 0 print -1, otherwise print count."],
     expect="wrong answer",
     vague=["Read the input.", "Use DP over the amounts to find the fewest coins.", "Print the answer."])


# 14 --------------------------------------------------------------- best window
def _c14(t):
    v = ints(t); n, k = v[0], v[1]; a = v[2:2 + n]; cur = sum(a[:k]); best = cur
    for i in range(k, n):
        cur += a[i] - a[i - k]; best = max(best, cur)
    return lines([best])


def _w14(t):
    v = ints(t); n, k = v[0], v[1]; a = v[2:2 + n]; cur = best = 0
    for i in range(n):
        cur += a[i]
        if i >= k:
            cur -= a[i - k]
        if i >= k - 1:
            best = max(best, cur)
    return lines([best])


case(name="best-window",
     statement="Largest sum of k consecutive elements.",
     inp="First line: n and k (1 <= k <= n). Second line: n integers between -1000000000 and 1000000000.",
     out="One integer.",
     solve=_c14, wrong=_w14,
     tests=["5 2\n1 2 3 -1 4\n", "3 2\n-5 -1 -3\n", "1 1\n-9\n",
            "4 4\n1000000000 1000000000 1000000000 1000000000\n"],
     correct=["Read n and k as int and the array into vector<long long> a.",
              "Set long long cur = a[0] + a[1] + ... + a[k-1] (a loop over the first k elements), and "
              "long long best = cur.",
              "For i from k to n-1: add a[i] - a[i-k] to cur; then set best = max(best, cur).",
              "Print best."],
     wrong_steps=["Read n and k as int and the array into vector<long long> a.",
                  "Set long long cur = 0 and long long best = 0.",
                  "For i from 0 to n-1: add a[i] to cur; if i >= k, subtract a[i-k] from cur; if i >= k-1, set "
                  "best = max(best, cur).",
                  "Print best."],
     expect="wrong answer",
     vague=["Read n and k as int and the array into vector<long long> a.",
            "Slide a window over the array, keeping a running sum.", "Print the best sum."])


# 15 --------------------------------------------------------------- shortest road
def _dij(t, wrap):
    v = ints(t); n, m = v[0], v[1]; adj = [[] for _ in range(n + 1)]
    for i in range(m):
        adj[v[2 + 3 * i]].append((v[3 + 3 * i], v[4 + 3 * i]))
    inf = 2**31 - 1 if wrap else float("inf"); d = [inf] * (n + 1); d[1] = 0; pq = [(0, 1)]
    while pq:
        du, u = heapq.heappop(pq)
        if du > d[u]:
            continue
        for x, w in adj[u]:
            nd = w32(d[u] + w) if wrap else d[u] + w
            if nd < d[x]:
                d[x] = nd; heapq.heappush(pq, (nd, x))
    return lines([-1 if d[n] == inf else d[n]])


case(name="shortest-road",
     statement="Shortest distance from 1 to n over one-way roads, or -1.",
     inp="First line: n and m. Then m lines, each with u, v and w: a one-way road from u to v of length w "
         "(1 <= w <= 1000000000).",
     out="One integer.",
     solve=lambda t: _dij(t, False), wrong=lambda t: _dij(t, True),
     tests=["4 4\n1 2 1\n2 4 5\n1 3 2\n3 4 1\n", "3 1\n2 3 5\n",
            "4 3\n1 2 1000000000\n2 3 1000000000\n3 4 1000000000\n", "2 2\n1 2 10\n1 2 3\n"],
     correct=["Read n and m as int.",
              "Create vector<vector<pair<int, long long>>> adj(n+1). For each road, read u and v as int and w "
              "as long long, and push {v, w} to adj[u].",
              "Create vector<long long> dist(n+1, LLONG_MAX) and set dist[1] = 0. Create priority_queue<pair<"
              "long long, int>, vector<pair<long long, int>>, greater<pair<long long, int>>> pq and push {0, 1}.",
              "While pq is not empty: take the top {d, u} and pop it; if d > dist[u], continue; for each {v, w} "
              "in adj[u]: if dist[u] + w < dist[v], set dist[v] = dist[u] + w and push {dist[v], v}.",
              "If dist[n] == LLONG_MAX print -1, otherwise print dist[n]."],
     wrong_steps=["Read n and m as int.",
                  "Create vector<vector<pair<int, int>>> adj(n+1). For each road, read u, v and w as int, and "
                  "push {v, w} to adj[u].",
                  "Create vector<int> dist(n+1, INT_MAX) and set dist[1] = 0. Create priority_queue<pair<int, "
                  "int>, vector<pair<int, int>>, greater<pair<int, int>>> pq and push {0, 1}.",
                  "While pq is not empty: take the top {d, u} and pop it; if d > dist[u], continue; for each "
                  "{v, w} in adj[u]: if dist[u] + w < dist[v], set dist[v] = dist[u] + w and push {dist[v], v}.",
                  "If dist[n] == INT_MAX print -1, otherwise print dist[n]."],
     expect="wrong answer",
     vague=["Read the roads.", "Run Dijkstra from node 1.", "Print the distance to node n."])


# 16 --------------------------------------------------------------- inversions
def _c16(t):
    a = ints(t)[1:]; n = len(a); bit = [0] * (n + 1); ans = 0
    for x in reversed(a):
        k = x - 1
        while k > 0:
            ans += bit[k]; k -= k & -k
        k = x
        while k <= n:
            bit[k] += 1; k += k & -k
    return lines([ans])


def _big16():
    r = random.Random(16); p = list(range(1, 500_001)); r.shuffle(p)
    return f"{len(p)}\n" + " ".join(map(str, p)) + "\n"


case(name="inversions", tl=2.0,
     statement="Count pairs i < j with p_i > p_j in a permutation.",
     inp="First line: n (1 <= n <= 500000). Second line: a permutation of 1..n.",
     out="One integer.",
     solve=_c16,
     tests=["3\n3 1 2\n", "1\n1\n", "5\n5 4 3 2 1\n"],
     big=[_big16],
     correct=[SYNC, "Read n as int and the permutation into vector<int> p (0-indexed).",
              "Create vector<int> bit(n+1, 0) and long long ans = 0.",
              "For i from n-1 down to 0: first set int k = p[i] - 1, and while k > 0 add bit[k] to ans and set "
              "k -= k & -k; then set k = p[i], and while k <= n add 1 to bit[k] and set k += k & -k.",
              "Print ans."],
     wrong=[SYNC, "Read n as int and the permutation into vector<int> p (0-indexed).",
            "Set long long ans = 0. For i from 0 to n-1, and for j from i+1 to n-1: if p[i] > p[j], add 1 to ans.",
            "Print ans."],
     expect="time limit",
     vague=["Read the permutation.", "Count inversions with a Fenwick tree.", "Print the count."])


# 17 --------------------------------------------------------------- rotation
def _rot(t, sign):
    v = ints(t); n, k = v[0], v[1]; a = v[2:2 + n]; s = k % n
    return " ".join(str(a[(i - sign * s) % n]) for i in range(n)) + "\n"


case(name="rotate",
     statement="Rotate the array right by k positions.",
     inp="First line: n and k (1 <= n <= 100000, 0 <= k <= 1000000000000000000). Second line: n integers.",
     out="n integers separated by spaces.",
     solve=lambda t: _rot(t, 1), wrong=lambda t: _rot(t, -1),
     tests=["5 2\n1 2 3 4 5\n", "3 4\n1 2 3\n", "1 1000000000000000000\n9\n", "4 0\n1 2 3 4\n"],
     correct=["Read n as int, k as long long, and the array into vector<long long> a.",
              "Set long long s = k % n.",
              "For i from 0 to n-1, print a[(i - s + n) % n] followed by a space.", "Print '\\n'."],
     wrong_steps=["Read n as int, k as long long, and the array into vector<long long> a.",
                  "Set long long s = k % n.",
                  "For i from 0 to n-1, print a[(i + s) % n] followed by a space.", "Print '\\n'."],
     expect="wrong answer",
     vague=["Read n as int, k as long long, and the array into vector<long long> a.",
            "Rotate the array by k positions.", "Print it."])


# 18 --------------------------------------------------------------- brackets
def _br(t, need_empty):
    st, bad = [], False
    for c in t.strip():
        if c in "([":
            st.append(c)
        elif not st:
            bad = True
        elif (c == ")" and st[-1] == "(") or (c == "]" and st[-1] == "["):
            st.pop()
        else:
            bad = True
    return lines(["YES" if not bad and (not st or not need_empty) else "NO"])


case(name="brackets",
     statement="Is the bracket string balanced?",
     inp="One line: a non-empty string made only of the characters ( ) [ ].",
     out="YES or NO.",
     solve=lambda t: _br(t, True), wrong=lambda t: _br(t, False),
     tests=["([])\n", "([)]\n", "((\n", ")(\n", "[]()\n"],
     correct=["Read a std::string s.", "Create a std::string st (used as a stack) and bool bad = false.",
              "For each char c in s: if c is '(' or '[', push it to the back of st; otherwise, if st is empty, "
              "set bad = true; else if (c == ')' and st.back() == '(') or (c == ']' and st.back() == '['), pop "
              "the back of st; else set bad = true.",
              "If bad is false and st is empty, print YES; otherwise print NO."],
     wrong_steps=["Read a std::string s.", "Create a std::string st (used as a stack) and bool bad = false.",
                  "For each char c in s: if c is '(' or '[', push it to the back of st; otherwise, if st is "
                  "empty, set bad = true; else if (c == ')' and st.back() == '(') or (c == ']' and st.back() == "
                  "'['), pop the back of st; else set bad = true.",
                  "If bad is false, print YES; otherwise print NO."],
     expect="wrong answer",
     vague=["Read the string.", "Use a stack to check that the brackets match.", "Print whether they do."])


# 19 --------------------------------------------------------------- increasing subsequence
def _lis(t, f):
    tails = []
    for x in ints(t)[1:]:
        i = f(tails, x)
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return lines([len(tails)])


case(name="longest-increasing",
     statement="Length of the longest strictly increasing subsequence.",
     inp="First line: n (n >= 1). Second line: n integers.",
     out="One integer.",
     solve=lambda t: _lis(t, bisect_left), wrong=lambda t: _lis(t, bisect_right),
     tests=["6\n1 3 2 3 4 1\n", "4\n2 2 2 2\n", "5\n5 4 3 2 1\n", "5\n1 1 2 2 3\n"],
     correct=["Read n as int and the values into vector<long long> a.", "Create an empty vector<long long> tails.",
              "For each x in a: let it = lower_bound(tails.begin(), tails.end(), x); if it == tails.end(), push x "
              "to the back of tails, otherwise set *it = x.",
              "Print tails.size()."],
     wrong_steps=["Read n as int and the values into vector<long long> a.",
                  "Create an empty vector<long long> tails.",
                  "For each x in a: let it = upper_bound(tails.begin(), tails.end(), x); if it == tails.end(), "
                  "push x to the back of tails, otherwise set *it = x.",
                  "Print tails.size()."],
     expect="wrong answer",
     vague=["Read n as int and the values into vector<long long> a.",
            "Find the length of the longest increasing subsequence with the binary-search method.", "Print it."])


# 20 --------------------------------------------------------------- multiples in a range
def _c20(t):
    l, r, d = ints(t); return lines([r // d - (l - 1) // d])


case(name="multiples-in-range",
     statement="How many multiples of d lie in [L, R]?",
     inp="One line: L, R and d (1 <= L <= R <= 1000000000000000000, 1 <= d <= 1000000000000000000).",
     out="One integer.",
     solve=_c20,
     tests=["1 10 3\n", "5 5 5\n", "6 9 5\n"],
     big=[lambda: "1 1000000000000000000 7\n"],
     correct=["Read L, R and d as long long.", "Print R / d - (L - 1) / d."],
     wrong=["Read L, R and d as long long.",
            "Set long long cnt = 0. For long long x from L to R, if x % d == 0, add 1 to cnt.", "Print cnt."],
     expect="time limit",
     vague=["Read L, R and d.", "Count the multiples of d between L and R with a formula.", "Print it."])


# 21 --------------------------------------------------------------- most frequent
def _mode(t, ties_up):
    best, bc = 0, 0
    for k, c in sorted(Counter(ints(t)[1:]).items()):
        if c > bc or (ties_up and c == bc):
            best, bc = k, c
    return lines([best])


case(name="most-frequent",
     statement="The most frequent value; on a tie, the smallest such value.",
     inp="First line: n (n >= 1). Second line: n integers.",
     out="One integer.",
     solve=lambda t: _mode(t, False), wrong=lambda t: _mode(t, True),
     tests=["5\n1 2 2 3 3\n", "3\n5 4 6\n", "6\n7 7 1 1 1 7\n", "1\n-3\n"],
     correct=["Read n as int.",
              "Create map<long long, int> cnt; read each of the n values as long long and add 1 to cnt[value].",
              "Set long long best = 0 and int bestCount = 0. Go through cnt in increasing key order; when a "
              "count is greater than bestCount, set best to its key and bestCount to that count.",
              "Print best."],
     wrong_steps=["Read n as int.",
                  "Create map<long long, int> cnt; read each of the n values as long long and add 1 to "
                  "cnt[value].",
                  "Set long long best = 0 and int bestCount = 0. Go through cnt in increasing key order; when a "
                  "count is greater than or equal to bestCount, set best to its key and bestCount to that count.",
                  "Print best."],
     expect="wrong answer",
     vague=["Read n as int and count each value in map<long long, int> cnt.", "Print the most frequent value."])


# 22 --------------------------------------------------------------- signal runs
def _signal_runs(t, flush_last):
    s = t.strip()
    runs = []
    start = 0
    for i in range(1, len(s)):
        if s[i] != s[start]:
            runs.append(s[start] + str(i - start))
            start = i
    if flush_last:
        runs.append(s[start] + str(len(s) - start))
    return "".join(runs) + "\n"


_signal_steps = [
    "Read a string s. Set int start = 0.",
    "For i from 1 through the length of s minus 1, if s[i] differs from s[start], "
    "print s[start] followed immediately by i - start, then set start to i.",
]

case(name="signal-runs",
     statement="A beacon logs one letter per tick. Replace each maximal run of the same letter "
               "with that letter and its duration in ticks, including runs of one tick.",
     inp="One nonempty string of at most 100000 uppercase English letters.",
     out="One line with no spaces.",
     solve=lambda t: _signal_runs(t, True), wrong=lambda t: _signal_runs(t, False),
     tests=["A\n", "ZZZZ\n", "ABAB\n", "AABCCC\n", "XXXXXXXXXXYY\n"],
     correct=_signal_steps + ["Print s[start] followed immediately by the length of s minus start.",
                              "Print a newline."],
     wrong_steps=_signal_steps + ["Print a newline."],
     expect="wrong answer",
     vague=["Read the string.", "Compress adjacent repeats and print the result."])


# Normalise: WA cases keep their wrong steps in `wrong_steps` and their mirror in `wrong`.
for c in CASES:
    if "wrong_steps" in c:
        c["wrong_py"], c["wrong"] = c["wrong"], c.pop("wrong_steps")
