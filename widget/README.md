# Daily CP Problem: an iPhone widget

A Home Screen widget that gives you one real **LeetCode** or **Codeforces** problem a day, from a
roadmap of **195 problems across 18 topics**, arranged easy to hard. It's the daily-practice
side of cp-scribe: the widget keeps the habit going, and `scribe` helps you work through each
problem.

## What it shows

- **Today's problem.** Tap the title to open it on LeetCode or Codeforces.
- **A practice flow** for each problem: stage buttons, Failed or Skip, and Undo (see below).
- **XP, levels and a streak**, plus this week's seven days.
- **A difficulty dot** on each problem, coloured the way each site does it: LeetCode Easy,
  Medium and Hard; Codeforces rating bands.
- **Extra large (iOS 27):** today's problem, then a list of the problems coming up.
- **Lock Screen:** your streak and today's problem.

XP: LeetCode Easy 10, Medium 20, Hard 40. Codeforces: 10 + (rating − 800) / 40, rounded.
Manual problems earn 1.5× XP.

## Practise the cp-scribe way, from the widget

A widget can't take typed text or run code, so it carries the cp-scribe **method** instead.
Each problem goes through four stages, and the main button moves you to the next one:

1. **Plan steps.** Write your approach as numbered steps.
2. **Translate.** Tap the **Translator** button (medium and large; always shown) to open the **cp-scribe translator** page
   (`translator/index.html`). Paste only the input format, the output format and your
   numbered steps (type, or dictate with the mic where your device offers it), then tap **Translate**. Claude types the C++ under the transcriber rules,
   asks a question if a step is ambiguous, flags code that matches none of your steps, and
   fixes compile errors in syntax only, showing the diff. The page also has a **Gap check**.
   The problem's name, link and statement are never sent. In **manual** mode this stage is
   **Write code**: you write the C++ yourself, and the link is hidden.
3. **Run samples.**
4. **Submit** on the judge yourself, then tap **Solved**, or **Failed**.

After **Failed**, the widget asks why it failed, as `scribe record` does: wrong idea, missed
case, too slow, or translation. You must save a cause before the next try.

**Manual mode** follows cp-scribe's rule: the first problem of every topic and every fifth
problem. Large and extra large show your manual results for this month (problems solved, and
tries per problem).

The translator page needs Claude to run it: it asks Claude through the Claude artifact runtime
(the `sample` capability), so it works as a Claude artifact, not as a plain web page. To make
your own copy, ask Claude to publish `widget/translator/index.html` as an artifact with the
`sample` capability, then put its link in `CLAUDE` in `widget.js`.

## On your laptop: the desktop app

`desktop/index.html` is the same practice tool as a small desktop app for Linux, macOS or
Windows. It's a Claude artifact you install from the Claude desktop app (the artifact's menu,
then **Install as app**). It has:

- the roadmap, streak, XP, week and practice stages, as on the phone;
- the **translator** built in (formats and steps only, never the problem itself);
- **Run samples:** it compiles your code with `g++` on your laptop and runs your samples, showing
  only the verdict. The samples never go to Claude. This needs the app's "full access"
  permission, and it is **not a sandbox**: the program runs as you;
- **Keep on top**, to float beside your editor, and a tray item with your streak.

Your progress there is saved to your Claude account, so the desktop app and its claude.ai
page share it. The iPhone widget keeps its own, separate progress.

## The roadmap

| # | Topic | # | Topic |
|---|---|---|---|
| 1 | Warm-up (Codeforces 800–1000) | 10 | Greedy & sorting |
| 2 | Arrays & hashing | 11 | Trees |
| 3 | Prefix sums | 12 | Heaps |
| 4 | Two pointers | 13 | Backtracking |
| 5 | Sliding window | 14 | Graphs |
| 6 | Stack | 15 | DSU & shortest paths |
| 7 | Binary search | 16 | DP |
| 8 | Linked list | 17 | Bits & tries |
| 9 | Math | 18 | Range queries |

Each topic starts with LeetCode problems to learn the idea, then Codeforces problems, in
rating order, for contest practice. Only free LeetCode problems are included. The widget links
to each problem's page and holds no statements.

## Install it on your iPhone

The widget runs inside the **Claude** app's widgets (iOS 26.4 or later, newest Claude app).

1. Open a chat in the Claude app on your iPhone.
2. Attach `widget.js` and `widget.json` from this folder, and ask Claude to make this iPhone widget.
3. Add "Widgets" from Claude to your Home Screen, then pick **Daily CP Problem** (touch and
   hold the widget, then Edit Widget).

## Add or change problems

Rows live in `ROAD` in `widget.js`, as `[site, id, title, level, topic]`:

```js
["lc", "two-sum", "Two Sum", "Easy", 1]        // LeetCode: slug, exact title, Easy|Medium|Hard
["cf", "4/A", "Watermelon", 800, 0]            // Codeforces: contest/index, exact name, rating
```

Then check every row against the sites' own data:

```bash
python3 widget/verify_roadmap.py   # needs network; checks that each problem exists, its title, level, and that it's free
```

A pull request that changes the roadmap must pass this check. Ideas welcome: new topics
(strings, geometry, game theory), better ordering, more Codeforces problems at 1600+, or a
setting to choose a track (interview only, contest only).
