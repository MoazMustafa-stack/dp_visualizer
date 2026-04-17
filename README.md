# dp_visualizer

A terminal-based tool that animates Dynamic Programming algorithms step by step, watch the table fill itself, see which cells depend on which, and trace back the optimal solution.

Built with zero dependencies (pure Python stdlib). Optional `colorama` for better Windows color rendering.

![Python](https://img.shields.io/badge/python-3.7%2B-blue) ![License](https://img.shields.io/badge/license-MIT-green)

---

## What's inside

| Problem | Command |
|---|---|
| Longest Common Subsequence | `lcs` |
| 0/1 Knapsack | `knapsack` |
| Edit Distance (Levenshtein) | `editdist` |

Each problem animates its DP table cell-by-cell with color coding:
-  **Yellow**  cell currently being computed
- **Blue** cells it depends on
-  **Green**  final answer cell
- **Red**  traceback path

---

## Usage

### LCS
```bash
python main.py lcs ABCBDAB BDCABA --speed slow
python main.py lcs AGGTAB GXTXAYB --speed fast --replay
python main.py lcs ABC ABC --speed instant --export trace.txt
```

### Knapsack
```bash
python main.py knapsack --items "A,2,6 B,3,10 C,4,12" --capacity 5
python main.py knapsack --items "Gold,10,60 Silver,20,100 Bronze,30,120" --capacity 50 --speed fast
```
Item format: `name,weight,value` � space-separated.

### Edit Distance
```bash
python main.py editdist kitten sitting --speed slow
python main.py editdist saturday sunday --speed fast --replay
```

### Flags
| Flag | What it does |
|---|---|
| `--speed slow\|fast\|instant` | Controls animation delay (default: slow) |
| `--replay` | After solving, step through each frame manually |
| `--export <file>` | Dump the full trace to a text file |
| `--no-color` | Plain output, no ANSI codes |



## Example output

```
$ python main.py editdist kitten sitting --speed instant

     ""   s    i    t    t    i    n    g
""  [ 0]  [ 1]  [ 2]  [ 3]  [ 4]  [ 5]  [ 6]  [ 7]
k   [ 1]  [ 1]  [ 2]  [ 3]  [ 4]  [ 5]  [ 6]  [ 7]
i   [ 2]  [ 2]  [ 1]  [ 2]  [ 3]  [ 4]  [ 5]  [ 6]
t   [ 3]  [ 3]  [ 2]  [ 1]  [ 2]  [ 3]  [ 4]  [ 5]
t   [ 4]  [ 4]  [ 3]  [ 2]  [ 1]  [ 2]  [ 3]  [ 4]
e   [ 5]  [ 5]  [ 4]  [ 3]  [ 2]  [ 2]  [ 3]  [ 4]
n   [ 6]  [ 6]  [ 5]  [ 4]  [ 3]  [ 3]  [ 2]  [ 3]

Edit Distance: 3
```
