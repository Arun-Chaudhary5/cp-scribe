// Daily CP: a roadmap of real LeetCode and Codeforces problems, arranged by topic, easy to hard, practised the cp-scribe way. Solve one a day to keep the streak.
const settingsOf = ctx => ctx.settings ?? Object.fromEntries(Object.entries(widget.settings).map(([key, s]) => [key, s.default]));
const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const system = ({ ground = { light: "#FFFFFF", dark: "#1F1F1F" }, well = { light: "#F4F4F4", dark: "#2C2C2C" }, ink = { light: "#1A1A1A", dark: "#EFEFEF" }, gray = { light: "#1A1A1AB3", dark: "#EFEFEFB3" }, accent = ink, muted = { light: "#1A1A1A9E", dark: "#EFEFEF8C" } } = {}) => {
  const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: ink, lineLimit: 1, ...o }), pill = (label, color, { icon, font = 15, ...o }) => HStack({ spacing: 6, clip: "capsule", ...o }, icon ? Icon(icon, { font: 17, weight: "semibold", color }) : null, t(label, font, "semibold", { color, padding: { trailing: icon ? 4 : 0 } }));
  return { ground, well, ink, gray, accent, muted, t, second: (s, font = 15, o = {}) => t(s, font, "regular", { color: gray, ...o }),
    main: (label, action, args, o) => Button({ action, args, hidden: o?.hidden }, pill(label, ground, { height: 40, padding: { horizontal: 16 }, background: ink, ...o, hidden: undefined })),
    quiet: (label, action, args, o) => Button({ action, args, hidden: o?.hidden }, pill(label, ink, { height: 32, padding: { horizontal: 12 }, border: { color: { color: ink, opacity: 0.2 }, width: 1 }, ...o, hidden: undefined })),
    round: (icon, label, action, args, o) => Button({ action, args, hidden: o?.hidden }, Icon(icon, { label, font: 17, color: gray, width: 32, height: 32, ...o, hidden: undefined })),
    root: { containerBackground: { linear: [ground, ground] }, tint: accent, color: ink, lineGap: 3, padding: 4, ...FULL } }; };
const DAY = 86400000;
const dayAt = (year, month, day) => Date.UTC(year, month - 1, day) / DAY;
const FORMATS = new Map(), formatOf = (locale, options) => { const key = locale + JSON.stringify(options); if (!FORMATS.has(key)) FORMATS.set(key, new Intl.DateTimeFormat(locale, options)); return FORMATS.get(key); };
const dayOf = (when, zone) => {
  if (typeof when === "string" && /^\d{4}-\d{2}-\d{2}([T ][\d:.]+)?$/.test(when)) return dayAt(+when.slice(0, 4), +when.slice(5, 7), +when.slice(8, 10));
  if (typeof when === "number" && Math.abs(when) < 1e7) return when;
  const date = new Date(typeof when === "number" && when >= 1e9 && when < 4e9 ? when * 1000 : when ?? NaN), p = {};
  if (isNaN(date)) return NaN;
  for (const { type, value } of formatOf("en-US", { timeZone: zone, year: "numeric", month: "numeric", day: "numeric" }).formatToParts(date)) p[type] = +value;
  return dayAt(p.year, p.month, p.day);
};
const partsOf = day => { const d = new Date(day * DAY); return { year: d.getUTCFullYear(), month: d.getUTCMonth() + 1, n: d.getUTCDate(), weekday: d.getUTCDay() }; };
const sayDay = (day, locale, options = { weekday: "short", month: "short", day: "numeric" }) => formatOf(locale, { ...options, timeZone: "UTC" }).format(new Date(day * DAY));
const count = (n, one, many = one + "s") => n + " " + (+n === 1 ? one : many);
const daysFrom = (first, n) => Array.from({ length: n }, (_, i) => first + i);
const midnights = (now, n = 3) => Array.from({ length: n }, (_, i) => { const d = new Date(now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; });
const weekOf = (day, firstWeekday = 0) => daysFrom(day - (partsOf(day).weekday - firstWeekday + 7) % 7, 7);
const weekdayLabels = (locale, firstWeekday = 0, width = "narrow") => daysFrom(3 + firstWeekday, 7).map(day => sayDay(day, locale, { weekday: width }));
const streak = (markOf, today) => { if (markOf(today) === false) return 0; let n = 0; for (let day = markOf(today) ? today : today - 1; markOf(day) && n < 3660; day--) n++; return n; };

// The roadmap: topic blocks in the usual interview order, each from easy to hard, LeetCode for the idea and Codeforces for contest practice.
// Every title, difficulty and rating was read from LeetCode's and Codeforces' own data (all free problems). [site, id, title, level, topic]
const TOPICS = ["Warm-up", "Arrays & hashing", "Prefix sums", "Two pointers", "Sliding window", "Stack", "Binary search", "Linked list", "Math", "Greedy & sorting", "Trees", "Heaps", "Backtracking", "Graphs", "DSU & paths", "DP", "Bits & tries", "Range queries"];
const ROAD = [
  ["cf", "4/A", "Watermelon", 800, 0], ["cf", "71/A", "Way Too Long Words", 800, 0], ["cf", "231/A", "Team", 800, 0], ["cf", "158/A", "Next Round", 800, 0],
  ["cf", "282/A", "Bit++", 800, 0], ["cf", "50/A", "Domino piling", 800, 0], ["cf", "263/A", "Beautiful Matrix", 800, 0], ["cf", "112/A", "Petya and Strings", 800, 0],
  ["cf", "339/A", "Helpful Maths", 800, 0], ["cf", "281/A", "Word Capitalization", 800, 0], ["cf", "236/A", "Boy or Girl", 800, 0], ["cf", "266/A", "Stones on the Table", 800, 0],
  ["cf", "546/A", "Soldier and Bananas", 800, 0], ["cf", "977/A", "Wrong Subtraction", 800, 0], ["cf", "791/A", "Bear and Big Brother", 800, 0], ["cf", "69/A", "Young Physicist", 1000, 0],
  ["cf", "118/A", "String Task", 1000, 0], ["cf", "1/A", "Theatre Square", 1000, 0], ["lc", "two-sum", "Two Sum", "Easy", 1], ["lc", "contains-duplicate", "Contains Duplicate", "Easy", 1],
  ["lc", "valid-anagram", "Valid Anagram", "Easy", 1], ["lc", "majority-element", "Majority Element", "Easy", 1], ["lc", "longest-common-prefix", "Longest Common Prefix", "Easy", 1],
  ["lc", "group-anagrams", "Group Anagrams", "Medium", 1], ["lc", "top-k-frequent-elements", "Top K Frequent Elements", "Medium", 1], ["lc", "product-of-array-except-self", "Product of Array Except Self", "Medium", 1],
  ["lc", "valid-sudoku", "Valid Sudoku", "Medium", 1], ["lc", "sort-colors", "Sort Colors", "Medium", 1], ["lc", "rotate-array", "Rotate Array", "Medium", 1],
  ["lc", "longest-consecutive-sequence", "Longest Consecutive Sequence", "Medium", 1], ["cf", "4/C", "Registration System", 1300, 1], ["lc", "first-missing-positive", "First Missing Positive", "Hard", 1],
  ["lc", "range-sum-query-immutable", "Range Sum Query - Immutable", "Easy", 2], ["lc", "subarray-sum-equals-k", "Subarray Sum Equals K", "Medium", 2], ["lc", "range-sum-query-2d-immutable", "Range Sum Query 2D - Immutable", "Medium", 2],
  ["lc", "continuous-subarray-sum", "Continuous Subarray Sum", "Medium", 2], ["cf", "313/B", "Ilya and Queries", 1100, 2], ["cf", "1398/C", "Good Subarrays", 1600, 2],
  ["cf", "466/C", "Number of Ways", 1700, 2], ["lc", "valid-palindrome", "Valid Palindrome", "Easy", 3], ["lc", "move-zeroes", "Move Zeroes", "Easy", 3], ["lc", "remove-duplicates-from-sorted-array", "Remove Duplicates from Sorted Array", "Easy", 3],
  ["lc", "two-sum-ii-input-array-is-sorted", "Two Sum II - Input Array Is Sorted", "Medium", 3], ["lc", "3sum", "3Sum", "Medium", 3], ["lc", "4sum", "4Sum", "Medium", 3],
  ["lc", "container-with-most-water", "Container With Most Water", "Medium", 3], ["lc", "trapping-rain-water", "Trapping Rain Water", "Hard", 3], ["cf", "6/C", "Alice, Bob and Chocolate", 1200, 3],
  ["cf", "1006/C", "Three Parts of the Array", 1200, 3], ["cf", "279/B", "Books", 1400, 3], ["lc", "best-time-to-buy-and-sell-stock", "Best Time to Buy and Sell Stock", "Easy", 4],
  ["lc", "longest-substring-without-repeating-characters", "Longest Substring Without Repeating Characters", "Medium", 4], ["lc", "minimum-size-subarray-sum", "Minimum Size Subarray Sum", "Medium", 4],
  ["lc", "longest-repeating-character-replacement", "Longest Repeating Character Replacement", "Medium", 4], ["lc", "permutation-in-string", "Permutation in String", "Medium", 4],
  ["lc", "minimum-window-substring", "Minimum Window Substring", "Hard", 4], ["lc", "sliding-window-maximum", "Sliding Window Maximum", "Hard", 4], ["lc", "valid-parentheses", "Valid Parentheses", "Easy", 5],
  ["lc", "min-stack", "Min Stack", "Medium", 5], ["lc", "evaluate-reverse-polish-notation", "Evaluate Reverse Polish Notation", "Medium", 5], ["lc", "generate-parentheses", "Generate Parentheses", "Medium", 5],
  ["lc", "daily-temperatures", "Daily Temperatures", "Medium", 5], ["lc", "car-fleet", "Car Fleet", "Medium", 5], ["lc", "largest-rectangle-in-histogram", "Largest Rectangle in Histogram", "Hard", 5],
  ["cf", "5/C", "Longest Regular Bracket Sequence", 1900, 5], ["lc", "binary-search", "Binary Search", "Easy", 6], ["lc", "search-a-2d-matrix", "Search a 2D Matrix", "Medium", 6],
  ["lc", "find-first-and-last-position-of-element-in-sorted-array", "Find First and Last Position of Element in Sorted Array", "Medium", 6], ["lc", "koko-eating-bananas", "Koko Eating Bananas", "Medium", 6],
  ["lc", "find-minimum-in-rotated-sorted-array", "Find Minimum in Rotated Sorted Array", "Medium", 6], ["lc", "search-in-rotated-sorted-array", "Search in Rotated Sorted Array", "Medium", 6],
  ["lc", "time-based-key-value-store", "Time Based Key-Value Store", "Medium", 6], ["cf", "706/B", "Interesting drink", 1100, 6], ["cf", "1201/C", "Maximum Median", 1400, 6],
  ["cf", "812/C", "Sagheer and Nubian Market", 1500, 6], ["lc", "median-of-two-sorted-arrays", "Median of Two Sorted Arrays", "Hard", 6], ["lc", "reverse-linked-list", "Reverse Linked List", "Easy", 7],
  ["lc", "merge-two-sorted-lists", "Merge Two Sorted Lists", "Easy", 7], ["lc", "linked-list-cycle", "Linked List Cycle", "Easy", 7], ["lc", "reorder-list", "Reorder List", "Medium", 7],
  ["lc", "remove-nth-node-from-end-of-list", "Remove Nth Node From End of List", "Medium", 7], ["lc", "add-two-numbers", "Add Two Numbers", "Medium", 7], ["lc", "copy-list-with-random-pointer", "Copy List with Random Pointer", "Medium", 7],
  ["lc", "lru-cache", "LRU Cache", "Medium", 7], ["lc", "merge-k-sorted-lists", "Merge k Sorted Lists", "Hard", 7], ["lc", "reverse-nodes-in-k-group", "Reverse Nodes in k-Group", "Hard", 7],
  ["lc", "happy-number", "Happy Number", "Easy", 8], ["cf", "26/A", "Almost Prime", 900, 8], ["cf", "579/A", "Raising Bacteria", 1000, 8], ["lc", "powx-n", "Pow(x, n)", "Medium", 8],
  ["lc", "count-primes", "Count Primes", "Medium", 8], ["cf", "230/B", "T-primes", 1300, 8], ["cf", "1294/C", "Product of Three Numbers", 1300, 8], ["cf", "1360/D", "Buying Shovels", 1300, 8],
  ["lc", "jump-game", "Jump Game", "Medium", 9], ["lc", "jump-game-ii", "Jump Game II", "Medium", 9], ["lc", "gas-station", "Gas Station", "Medium", 9], ["lc", "partition-labels", "Partition Labels", "Medium", 9],
  ["lc", "merge-intervals", "Merge Intervals", "Medium", 9], ["lc", "insert-interval", "Insert Interval", "Medium", 9], ["lc", "non-overlapping-intervals", "Non-overlapping Intervals", "Medium", 9],
  ["cf", "489/C", "Given Length and Sum of Digits...", 1400, 9], ["cf", "1324/D", "Pair of Topics", 1400, 9], ["cf", "545/C", "Woodcutters", 1500, 9], ["lc", "invert-binary-tree", "Invert Binary Tree", "Easy", 10],
  ["lc", "maximum-depth-of-binary-tree", "Maximum Depth of Binary Tree", "Easy", 10], ["lc", "same-tree", "Same Tree", "Easy", 10], ["lc", "diameter-of-binary-tree", "Diameter of Binary Tree", "Easy", 10],
  ["lc", "balanced-binary-tree", "Balanced Binary Tree", "Easy", 10], ["lc", "subtree-of-another-tree", "Subtree of Another Tree", "Easy", 10], ["lc", "binary-tree-level-order-traversal", "Binary Tree Level Order Traversal", "Medium", 10],
  ["lc", "binary-tree-right-side-view", "Binary Tree Right Side View", "Medium", 10], ["lc", "count-good-nodes-in-binary-tree", "Count Good Nodes in Binary Tree", "Medium", 10],
  ["lc", "validate-binary-search-tree", "Validate Binary Search Tree", "Medium", 10], ["lc", "kth-smallest-element-in-a-bst", "Kth Smallest Element in a BST", "Medium", 10],
  ["lc", "lowest-common-ancestor-of-a-binary-search-tree", "Lowest Common Ancestor of a Binary Search Tree", "Medium", 10], ["lc", "construct-binary-tree-from-preorder-and-inorder-traversal", "Construct Binary Tree from Preorder and Inorder Traversal", "Medium", 10],
  ["lc", "binary-tree-maximum-path-sum", "Binary Tree Maximum Path Sum", "Hard", 10], ["lc", "serialize-and-deserialize-binary-tree", "Serialize and Deserialize Binary Tree", "Hard", 10],
  ["lc", "kth-largest-element-in-a-stream", "Kth Largest Element in a Stream", "Easy", 11], ["lc", "last-stone-weight", "Last Stone Weight", "Easy", 11], ["lc", "kth-largest-element-in-an-array", "Kth Largest Element in an Array", "Medium", 11],
  ["lc", "k-closest-points-to-origin", "K Closest Points to Origin", "Medium", 11], ["lc", "task-scheduler", "Task Scheduler", "Medium", 11], ["lc", "find-median-from-data-stream", "Find Median from Data Stream", "Hard", 11],
  ["lc", "subsets", "Subsets", "Medium", 12], ["lc", "permutations", "Permutations", "Medium", 12], ["lc", "combination-sum", "Combination Sum", "Medium", 12],
  ["lc", "subsets-ii", "Subsets II", "Medium", 12], ["lc", "combination-sum-ii", "Combination Sum II", "Medium", 12], ["lc", "letter-combinations-of-a-phone-number", "Letter Combinations of a Phone Number", "Medium", 12],
  ["lc", "word-search", "Word Search", "Medium", 12], ["lc", "palindrome-partitioning", "Palindrome Partitioning", "Medium", 12], ["lc", "n-queens", "N-Queens", "Hard", 12],
  ["lc", "number-of-islands", "Number of Islands", "Medium", 13], ["lc", "max-area-of-island", "Max Area of Island", "Medium", 13], ["lc", "clone-graph", "Clone Graph", "Medium", 13],
  ["lc", "rotting-oranges", "Rotting Oranges", "Medium", 13], ["lc", "surrounded-regions", "Surrounded Regions", "Medium", 13], ["lc", "pacific-atlantic-water-flow", "Pacific Atlantic Water Flow", "Medium", 13],
  ["lc", "course-schedule", "Course Schedule", "Medium", 13], ["lc", "course-schedule-ii", "Course Schedule II", "Medium", 13], ["cf", "862/B", "Mahmoud and Ehab and the bipartiteness", 1300, 13],
  ["cf", "520/B", "Two Buttons", 1400, 13], ["cf", "580/C", "Kefa and Park", 1500, 13], ["cf", "1176/E", "Cover it!", 1700, 13], ["lc", "word-ladder", "Word Ladder", "Hard", 13],
  ["lc", "number-of-provinces", "Number of Provinces", "Medium", 14], ["lc", "redundant-connection", "Redundant Connection", "Medium", 14], ["cf", "277/A", "Learning Languages", 1400, 14],
  ["cf", "1167/C", "News Distribution", 1400, 14], ["lc", "network-delay-time", "Network Delay Time", "Medium", 14], ["lc", "path-with-minimum-effort", "Path With Minimum Effort", "Medium", 14],
  ["lc", "min-cost-to-connect-all-points", "Min Cost to Connect All Points", "Medium", 14], ["lc", "cheapest-flights-within-k-stops", "Cheapest Flights Within K Stops", "Medium", 14],
  ["lc", "swim-in-rising-water", "Swim in Rising Water", "Hard", 14], ["cf", "20/C", "Dijkstra?", 1900, 14], ["cf", "25/D", "Roads not only in Berland", 1900, 14],
  ["lc", "climbing-stairs", "Climbing Stairs", "Easy", 15], ["lc", "min-cost-climbing-stairs", "Min Cost Climbing Stairs", "Easy", 15], ["lc", "house-robber", "House Robber", "Medium", 15],
  ["lc", "house-robber-ii", "House Robber II", "Medium", 15], ["lc", "unique-paths", "Unique Paths", "Medium", 15], ["lc", "decode-ways", "Decode Ways", "Medium", 15],
  ["lc", "coin-change", "Coin Change", "Medium", 15], ["lc", "coin-change-ii", "Coin Change II", "Medium", 15], ["lc", "maximum-product-subarray", "Maximum Product Subarray", "Medium", 15],
  ["lc", "word-break", "Word Break", "Medium", 15], ["lc", "longest-increasing-subsequence", "Longest Increasing Subsequence", "Medium", 15], ["lc", "longest-palindromic-substring", "Longest Palindromic Substring", "Medium", 15],
  ["cf", "189/A", "Cut Ribbon", 1300, 15], ["cf", "1195/C", "Basketball Exercise", 1400, 15], ["cf", "455/A", "Boredom", 1500, 15], ["lc", "longest-common-subsequence", "Longest Common Subsequence", "Medium", 15],
  ["lc", "target-sum", "Target Sum", "Medium", 15], ["lc", "partition-equal-subset-sum", "Partition Equal Subset Sum", "Medium", 15], ["lc", "edit-distance", "Edit Distance", "Medium", 15],
  ["cf", "431/C", "k-Tree", 1600, 15], ["cf", "474/D", "Flowers", 1700, 15], ["lc", "burst-balloons", "Burst Balloons", "Hard", 15], ["lc", "regular-expression-matching", "Regular Expression Matching", "Hard", 15],
  ["lc", "single-number", "Single Number", "Easy", 16], ["lc", "number-of-1-bits", "Number of 1 Bits", "Easy", 16], ["lc", "counting-bits", "Counting Bits", "Easy", 16],
  ["lc", "reverse-bits", "Reverse Bits", "Easy", 16], ["lc", "missing-number", "Missing Number", "Easy", 16], ["lc", "sum-of-two-integers", "Sum of Two Integers", "Medium", 16],
  ["cf", "1097/B", "Petr and a Combination Lock", 1200, 16], ["lc", "implement-trie-prefix-tree", "Implement Trie (Prefix Tree)", "Medium", 16], ["lc", "design-add-and-search-words-data-structure", "Design Add and Search Words Data Structure", "Medium", 16],
  ["lc", "word-search-ii", "Word Search II", "Hard", 16], ["lc", "range-sum-query-mutable", "Range Sum Query - Mutable", "Medium", 17], ["cf", "339/D", "Xenia and Bit Operations", 1700, 17],
  ["lc", "count-of-smaller-numbers-after-self", "Count of Smaller Numbers After Self", "Hard", 17], ["cf", "61/E", "Enemy is weak", 1900, 17],
];
const urlOf = p => (p[0] === "lc" ? "https://leetcode.com/problems/" + p[1] + "/" : "https://codeforces.com/problemset/problem/" + p[1]);
const xpOf = p => (p[0] === "lc" ? { Easy: 10, Medium: 20, Hard: 40 }[p[3]] : Math.round(10 + (p[3] - 800) / 40));
const metaOf = (p, short) => (p[0] === "lc" ? (short ? "LC " : "LeetCode · ") + p[3] : (short ? "CF " : "Codeforces · ") + p[3]);
const P = (light, dark) => ({ light, dark }), WIDE = { maxWidth: "infinity" }, LEFT = { maxWidth: "infinity", frameAlign: "leading" };
const GREEN = P("#0B5D2E", "#6EE7A0"), FIRE = P("#8A3300", "#FFB070"), RED = P("#8E1B1B", "#FF9B9B");
// Difficulty as colour, the way the two sites show it: LeetCode easy, medium, hard; Codeforces rating bands.
const DIFF = { Easy: P("#0B6B3A", "#6EE7A0"), Medium: P("#8A5A00", "#FFCF5C"), Hard: P("#A01818", "#FF8A8A") };
const band = r => (r < 1200 ? P("#4A5560", "#C6CFD8") : r < 1400 ? P("#0B6B3A", "#6EE7A0") : r < 1600 ? P("#006B6B", "#5CE1E6") : r < 1900 ? P("#1F3FBF", "#8FA8FF") : P("#7A1FA8", "#D89BFF"));
const tone = p => (p[0] === "lc" ? DIFF[p[3]] : band(p[3]));
const S = system({ ground: P("#A5DDFE", "#012A3E"), well: P("#7DCFFE", "#003A54"), ink: P("#012333", "#E5F4FE"), gray: P("#012333BF", "#E5F4FEB8"), accent: P("#024E6E", "#85D2FE"), muted: P("#012333B8", "#E5F4FE9E") });
const { t, second, main, quiet, round, root, ground, ink, muted } = S;

// The cp-scribe method, one problem at a time: write your steps, have them translated (or write the C++ yourself), run the samples, submit.
// A failure must be recorded with its cause before the next try. The first problem of a topic and every fifth problem are manual.
const STAGES = ["Plan steps", "Translate", "Run samples", "Submit"], CAUSES = ["Wrong idea", "Missed case", "Too slow", "Translation"];
const isManual = pos => pos === 0 || ROAD[pos]?.[4] !== ROAD[pos - 1]?.[4] || (pos + 1) % 5 === 0;
const TRANSCRIBER = "You are a transcriber, not a solver. Turn the numbered steps into C++17 that does exactly what they say, including anything wrong, slow or incomplete. "
  + "Do not add, remove, reorder or improve any logic. Do not add special cases, bounds checks or faster data structures that the steps do not name. "
  + "Choose a type or container only if the steps name it; otherwise ask. If a step can be read in two ways, reply only with a question. "
  + "Do not comment on whether the approach is right. Label every block with its step number.\n\n"
  + "(cp-scribe) I will paste only the INPUT FORMAT, the OUTPUT FORMAT and my numbered STEPS. Never ask for the problem statement, name, link or samples. "
  + "Reply with QUESTION: lines if a step is ambiguous, otherwise with one C++17 code block, with a // step N comment before the code of each step.";
const CLAUDE = "https://claude.ai/code/new?q=" + encodeURIComponent(TRANSCRIBER);   // a new Claude Code session with the rules filled in; you paste your own steps

function now(ctx) {
  const d = dayOf(ctx.now, ctx.timeZone), s = ctx.state, log = s.log, pos = s.pos ?? 0, first = settingsOf(ctx).weekStartsOn === "Sunday" ? 0 : 1;
  const markOf = day => (log[day]?.done ? true : undefined), p = ROAD[pos] ?? null, left = p ? ROAD.slice(pos) : [];
  const pr = s.prac?.pos === pos ? s.prac : { pos, stage: 0, tries: 0, need: false, cause: 0, causes: [] }, month = partsOf(d).year * 12 + partsOf(d).month;
  const mine = (s.hist ?? []).filter(h => h.m && partsOf(h.d).year * 12 + partsOf(h.d).month === month);
  return { d, pos, p, pr, manual: isManual(pos), today: log[d]?.n ?? (log[d]?.done ? 1 : 0), st: streak(markOf, d), markOf, first, week: weekOf(d, first),
    xp: s.xp, level: Math.floor(s.xp / 100) + 1, canUndo: s.last?.day === d, next: left.slice(1, 13),
    monthSolved: mine.length, monthTries: mine.length ? (mine.reduce((a, h) => a + h.tries, 0) / mine.length).toFixed(1) : "-" };
}

const fire = (n, font) => HStack({ spacing: 3 }, Icon("fire", { font: 17, style: "fill", color: n ? FIRE : muted, label: "Streak" }), t(n, font, "bold", { contentTransition: "numericText", monospacedDigit: true }));
const weekDots = (n, width) => Dots({ data: n.week.map(day => (n.markOf(day) ? 1 : 0)), columns: 7, gap: 0.4, color: GREEN, today: n.week.indexOf(n.d), width, label: n.week.filter(n.markOf).length + " of 7 days solved this week" });
const title = (p, font, lines, o = {}) => Link(urlOf(p), t(p[2], font, "semibold", { lineLimit: lines, minHeight: 32, ...LEFT, ...o }));
// The one main control follows the stage; after a failure it saves the chosen cause.
const mainOf = (n, short) => n.pr.need ? ["Save", "record"] : [short ? ["Planned", n.manual ? "Written" : "Coded", "Ran OK", "Solved"][n.pr.stage]
  : ["Steps done", n.manual ? "Written" : "Translated", "Samples OK", "Accepted"][n.pr.stage], n.pr.stage < 3 ? "next" : "solve"];
const mainBtn = (n, o, short) => { const [label, action] = mainOf(n, short); return main(label, action, { day: n.d }, { ...WIDE, ...o }); };
const secondBtn = (n, o) => n.pr.need ? quiet(CAUSES[n.pr.cause], "cause", undefined, { font: 13, ...o }) : n.pr.stage >= 2 ? quiet("Failed", "fail", { day: n.d }, { font: 13, ...o }) : quiet("Skip", "skip", { day: n.d }, { font: 13, ...o });
const undoBtn = n => round("arrow-bend-up-left", "Undo", "undo", undefined, { hidden: !n.canUndo });
const codeLink = n => (n.manual ? Spacer({ minLength: 32, maxWidth: 32 }) : Link(CLAUDE, Icon("terminal-window", { font: 17, color: S.gray, width: 32, height: 32, label: "Translate my steps in Claude Code" })));
const stageText = (n, short) => n.pr.need ? (short ? "Record" : "Why did it fail?") : short ? (n.manual ? "Manual " : "Step ") + (n.pr.stage + 1) + "/4"
  : (n.pr.stage + 1) + "/4 " + (n.pr.stage === 1 && n.manual ? "Write code" : STAGES[n.pr.stage]);
const stepper = n => HStack({ spacing: 4, width: 76, label: "Step " + (n.pr.stage + 1) + " of 4" }, [0, 1, 2, 3].map(k => Capsule({ fill: k < n.pr.stage ? GREEN : k === n.pr.stage ? (n.pr.need ? RED : ink) : { color: ink, opacity: 0.18 }, width: 16, height: 6 })));
const dot = (p, d = 8) => Circle({ fill: tone(p), width: d, height: d });
const meta = (p, font, short, extra = "") => HStack({ spacing: 6 }, dot(p), second(metaOf(p, short) + extra, font));
const restart = (n, o, short) => main(short ? "Restart" : "Start again", "restart", undefined, { ...WIDE, ...o });
const days = (n, ctx, size) => ZStack({ label: n.week.filter(n.markOf).length + " of 7 days solved this week", ...WIDE }, HStack({ spacing: 0, ...WIDE }, n.week.map((day, i) => VStack({ spacing: 4, ...WIDE },
  t(weekdayLabels(ctx.locale, n.first)[i], 13, day === n.d ? "bold" : "regular", { color: day === n.d ? ink : muted }),
  ZStack({ width: size + 6, height: size + 6 }, Circle({ fill: n.markOf(day) ? GREEN : { color: ink, opacity: 0.18 }, width: size, height: size }),
    n.markOf(day) ? Icon("check", { font: 11, weight: "bold", color: ground, label: "Solved" }) : null,
    day === n.d && !n.markOf(day) ? Circle({ stroke: ink, lineWidth: 2, width: size + 6, height: size + 6 }) : null)))));

function render(ctx) {
  const n = now(ctx), f = ctx.family, p = n.p, col = { ...root, design: "rounded", align: "leading", spacing: 0 };
  if (f === "small") {
    if (!p) return VStack(col, HStack(t("All done", 15, "semibold"), Spacer(), fire(n.st, 13)), second(ROAD.length + " cleared", 13, { padding: { top: 4 } }), Spacer(),
      HStack({ spacing: 8, margin: { horizontal: -4, bottom: -4 } }, restart(n, { height: 32, font: 13 }, true), undoBtn(n)));
    return VStack(col, HStack(t(stageText(n, true), 13, "semibold", { color: n.pr.need ? RED : S.gray }), Spacer(), fire(n.st, 13)), Spacer({ minLength: 2, maxHeight: 4 }),
      n.pr.need ? t(CAUSES[n.pr.cause], 17, "semibold", { lineLimit: 2, ...LEFT, maxHeight: "infinity", frameAlign: "topLeading" }) : title(p, 13, 4, { lineGap: 0 }), Spacer({ minLength: 2 }),
      HStack({ spacing: 8, margin: { horizontal: -4, bottom: -4 } }, mainBtn(n, { height: 32, font: 13 }, true),
        n.pr.need ? round("arrows-clockwise", "Next cause", "cause") : undoBtn(n)));
  }
  if (f === "medium") {
    if (!p) return HStack({ ...col, spacing: 8, align: "top" }, VStack({ align: "leading", spacing: 4, ...FULL }, fire(n.st, 13), t("Roadmap done", 17, "semibold"), second(ROAD.length + " cleared", 13)),
      VStack({ spacing: 8, width: 110, margin: { trailing: -4, vertical: -4 } }, restart(n, {}, true), Spacer(), HStack(Spacer(), undoBtn(n))));
    const left = VStack({ align: "leading", spacing: 0, ...FULL }, HStack({ spacing: 10, height: 20 }, fire(n.st, 13), weekDots(n, 70)), Spacer({ minLength: 6, maxHeight: 6 }),
      title(p, 13, 3), Spacer({ minLength: 4 }), meta(p, 13, true, n.manual ? " · Manual" : ""), Spacer({ minLength: 4, maxHeight: 4 }),
      t(stageText(n), 13, "semibold", { color: n.pr.need ? RED : S.gray, lineLimit: 1, minScale: 0.85 }));
    const right = VStack({ spacing: 8, width: 110, margin: { trailing: -4, vertical: -4 } }, mainBtn(n, { font: 13 }, true), secondBtn(n, WIDE),
      HStack({ spacing: 8 }, codeLink(n), Spacer({ minLength: 0 }), undoBtn(n)));
    return HStack({ ...col, spacing: 8, align: "top" }, left, right);
  }
  // Large and extra large: the streak leads; the label turns green once today is solved, and a bar fills toward the next level.
  const hero = HStack({ align: "top" }, VStack({ align: "leading", spacing: 2 }, n.today ? t(n.today > 1 ? n.today + " solved today" : "Solved today", 15, "semibold", { color: GREEN }) : second("Streak"),
      HStack({ spacing: 6 }, Icon("fire", { font: 28, style: "fill", color: n.st ? FIRE : muted, label: "Streak" }), t(count(n.st, "day"), 34, "bold", { contentTransition: "numericText", accentable: true }))),
    Spacer(), VStack({ align: "trailing", spacing: 2 }, second("Level " + n.level), t(n.xp + " XP", 20, "bold", { contentTransition: "numericText", monospacedDigit: true }),
      Progress({ value: n.xp % 100, total: 100, tint: GREEN, width: 84, padding: { top: 4 } })));
  const card = (tf, th) => p ? VStack({ align: "leading", spacing: 0, ...LEFT },
      HStack({ spacing: 8, align: "top" }, title(p, tf, 2, { height: th, frameAlign: "topLeading" }), Link(urlOf(p), Icon("arrow-square-out", { font: 17, color: S.gray, width: 32, height: 32, label: "Open " + p[2] }))),
      VStack({ padding: { top: 4 } }, meta(p, 15, false, (n.manual ? " · Manual" : "") + " · +" + Math.round(xpOf(p) * (n.manual ? 1.5 : 1)) + " XP")), Spacer({ minLength: 8, maxHeight: 8 }),
      HStack({ spacing: 10, height: 32 }, stepper(n), t(stageText(n), 13, "semibold", { color: n.pr.need ? RED : S.gray, ...LEFT, minScale: 0.85 }), codeLink(n)), Spacer({ minLength: 8, maxHeight: 8 }),
      HStack({ spacing: 8, margin: { horizontal: -4 } }, mainBtn(n), secondBtn(n, { width: 110 }), undoBtn(n)))
    : VStack({ align: "leading", spacing: 6, ...LEFT }, t("Roadmap done", 28, "bold"), second(ROAD.length + " problems, " + TOPICS.length + " topics", 15),
      Spacer({ minLength: 8, maxHeight: 8 }), HStack({ spacing: 8, margin: { horizontal: -4 } }, restart(n), undoBtn(n)));
  const stats = second("Manual this month: " + count(n.monthSolved, "solve") + " · " + n.monthTries + " tries each", 13, LEFT);
  if (f === "large") return VStack(col, hero, Spacer({ minLength: 8, maxHeight: 12 }), days(n, ctx, 16), Spacer({ minLength: 8, maxHeight: 12 }), card(20, 54), Spacer({ minLength: 8 }), stats);
  // Extra large, like iOS 27's full-page widgets: today's problem on top, then the road ahead as a list, as Calendar's Up Next does.
  const next = n.next.length ? List({ id: "next", spacing: 0 }, Header({ height: 32 }, t(count(ROAD.length - n.pos - 1, "problem") + " ahead", 17, "semibold", { maxWidth: "infinity", frameAlign: "leading", minScale: 0.8 })),
      n.next.map(r => Link(urlOf(r), HStack({ spacing: 10, height: 48, ...LEFT }, t(r[2], 13, "semibold", { lineLimit: 2, ...LEFT }), dot(r, 10)))))
    : VStack({ ...FULL, align: "leading" }, second(p ? "Last problem on the roadmap" : "Start again for another lap", 15, LEFT));
  return VStack(col, hero, Spacer({ minLength: 8, maxHeight: 8 }), days(n, ctx, 16), Spacer({ minLength: 8, maxHeight: 8 }), VStack({ height: 170, layoutPriority: 1, ...LEFT }, card(17, 48)),
    Spacer({ minLength: 8, maxHeight: 8 }), stats, Spacer({ minLength: 8, maxHeight: 8 }), next);
}

// Every action keeps a snapshot first, so Undo puts back exactly what the last tap changed.
const snap = (s, d) => { s.last = { day: d, pos: s.pos ?? 0, xp: s.xp, entry: s.log[d] ?? null, prac: s.prac ? JSON.parse(JSON.stringify(s.prac)) : null, hist: (s.hist ?? []).length }; };
const fresh = pos => ({ pos, stage: 0, tries: 0, need: false, cause: 0, causes: [] });
const current = s => (s.prac?.pos === (s.pos ?? 0) ? s.prac : (s.prac = fresh(s.pos ?? 0)));

widget = {
  layout: 2,
  settings: { weekStartsOn: { title: "Week starts on", type: "list", choices: ["Monday", "Sunday"], default: "Monday" } },
  initialState: { log: {}, xp: 0, pos: 0, last: null, prac: null, hist: [] },
  refreshMinutes: 720,
  leftOut: { small: ["skip", "fail"] },   // small keeps the stage button, Undo and the cause picker; Skip and Failed need medium or larger
  timeline(ctx) { return midnights(ctx.now); },
  actions: {
    next(ctx, a) { const d = dayOf(ctx.now, ctx.timeZone), s = ctx.state, pr = current(s); if (!ROAD[s.pos ?? 0] || a?.day !== d || pr.need || pr.stage >= 3) return; snap(s, d); pr.stage++; },
    fail(ctx, a) { const d = dayOf(ctx.now, ctx.timeZone), s = ctx.state, pr = current(s); if (!ROAD[s.pos ?? 0] || a?.day !== d || pr.need || pr.stage < 2) return; snap(s, d); pr.tries++; pr.need = true; pr.cause = 0; },
    cause(ctx) { const pr = current(ctx.state); if (pr.need) pr.cause = (pr.cause + 1) % CAUSES.length; },
    record(ctx) { const d = dayOf(ctx.now, ctx.timeZone), s = ctx.state, pr = current(s); if (!pr.need) return; snap(s, d); pr.causes.push(CAUSES[pr.cause]); pr.need = false; pr.stage = 0; },
    solve(ctx, a) {
      const d = dayOf(ctx.now, ctx.timeZone), s = ctx.state, pos = s.pos ?? 0, p = ROAD[pos], pr = current(s);
      if (!p || a?.day !== d || pr.need || pr.stage < 3) return;   // only from Submit; the day may have changed since this picture
      snap(s, d);
      const gain = Math.round(xpOf(p) * (isManual(pos) ? 1.5 : 1)), e = s.log[d] ?? {};
      s.log[d] = { done: true, n: (e.n ?? (e.done ? 1 : 0)) + 1, xp: (e.xp ?? 0) + gain };
      s.hist = [...(s.hist ?? []), { d, m: isManual(pos) ? 1 : 0, tries: pr.tries + 1, causes: pr.causes }].slice(-400);
      s.xp += gain; s.pos = pos + 1; s.prac = fresh(pos + 1);
      for (const k of Object.keys(s.log)) if (+k < d - 400) delete s.log[k];
    },
    skip(ctx, a) { const d = dayOf(ctx.now, ctx.timeZone), s = ctx.state, pos = s.pos ?? 0; if (!ROAD[pos] || a?.day !== d) return; snap(s, d); s.pos = pos + 1; s.prac = fresh(pos + 1); },
    undo(ctx) {
      const d = dayOf(ctx.now, ctx.timeZone), s = ctx.state, l = s.last;
      if (!l || l.day !== d) return;
      s.pos = l.pos; s.xp = l.xp; if (l.entry) s.log[d] = l.entry; else delete s.log[d]; s.prac = l.prac; s.hist = (s.hist ?? []).slice(0, l.hist); s.last = null;
    },
    restart(ctx) { const d = dayOf(ctx.now, ctx.timeZone), s = ctx.state; snap(s, d); s.pos = 0; s.prac = fresh(0); },
  },
  render(ctx) { return render(ctx); },
  lockScreen: {
    circular: ctx => { const n = now(ctx); return VStack({ spacing: 0 }, Icon("fire", { font: 16, style: "fill", label: "Streak" }), Text(String(n.st), { font: 20, weight: "bold", lineLimit: 1, minScale: 0.6 })); },
    rectangular: ctx => { const n = now(ctx); return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" }, Text(n.st + "-day streak", { font: 15, weight: "semibold", lineLimit: 1, minScale: 0.6 }),
      Text(n.p ? n.p[2] : "Roadmap done", { font: 15, lineLimit: 2 })); },
    inline: ctx => { const n = now(ctx); return Text(n.st + "-day streak · " + (n.today ? "done" : "open")); },
  },
};
