# LIFELINE - Algorithmic Relief-Command Engine (Iteration 2)

Group 35 - Section A - Design and Analysis of Algorithms, FAST-NUCES Islamabad

| Member | Roll number | Section |
|---|---|---|
| Maaz Bilal | 24I-3035 | A |
| Muhammad Sohaib Hayat Rana | 24I-0010 | A |
| Muhammad Umer | 24I-3034 | A |

Repository: see `repository.txt`. Final report: `report.pdf` (LaTeX source in `report/`). Proposal: `proposal/proposal.pdf`.

---

## 1. Setup

* Python 3.9 or newer (Round 3 measured on CPython 3.13.7, Windows 11; Rounds 1-2 on CPython 3.13, Linux).
* Packages: `openpyxl` (read the Iteration 1 cases.xlsx only), `numpy`, `scipy`, `matplotlib` (fits and plots only),
  `pytest` (tests), `Pillow` (terminal screenshots only).

```
pip install openpyxl numpy scipy matplotlib pytest pillow
```

## 2. The one command

```
python run.py all
```

This uses the master dataset in `data/master_v1` (release **master_release_v1**; download instructions
in `data/MASTER_DATASET.md`). It prints the release version and SHA-256 and checks every file against
the release's `CHECKSUMS.txt`, writes the sample outputs of all nine modules, plays the seven-day
campaign on six cases, runs every experiment and makes all plots and tables in `results/`. It took
73 minutes on the laptop in `results/environment.txt`. `python run.py all --quick` is a smoke run with
fewer sizes (it writes `results_quick.csv`).

Other commands:

```
python run.py info                                   # release, checksums, seed-35 samples, chosen cases
python run.py module A --case 7-47                   # one module (A..I) on one master case
python run.py campaign --case 1-40 --case 4-48       # seven-day campaign (default: the six chosen cases)
python -m pytest -q tests                            # 156 unit / reference / integration tests
python tests/fault_injection.py                      # suite run once clean and once per injected fault
python tests/master_sweep.py                         # contract checks on all 3,622 master cases (~8 min)
python experiments/run_experiments.py                # experiments only -> results/results.csv
python experiments/make_plots.py                     # fits, plots and tables from results.csv
python experiments/screenshots.py                    # terminal captures used in the report
python ui/server.py                                  # web interface (Section 11 bonus) at http://localhost:8035
```

### Web interface (Section 11 bonus)

`python ui/server.py` (or double-click `start_ui.cmd`) loads the master dataset and opens
http://localhost:8035 in the browser. It needs no packages beyond the ones above: the server uses only
the Python standard library and the page is plain HTML and JavaScript, with no internet access needed.

* **Load a case:** type any of the 3,622 case ids (with suggestions) or click a trap, campaign or sample case.
  An unknown id gives a clear message instead of an error page.
* **Run the modules:** one tab per module A to I, computed live by the same functions the CLI and the tests
  use, each shown as figures, tables and charts with the primary in blue and the baseline in amber: chosen
  crates (A), cheapest vs fewest-roads routes (B), a timeline of chosen windows (C), the alarm backlog over
  time (D), phrase counts, edit script and Huffman code (E), cable totals (F), bracketing and drum cuts (G),
  a map of the tour over the sites (H) and the closest pair on the site map (I).
* **Seven-day campaign:** a day strip (trip made or cut off), DP vs greedy charts for loading and windows,
  the day-by-day table and every constraint check.
* **Feedback:** a spinner with a running timer while the engine computes; infeasible situations ("no
  route", "cut off", "no exact selection") are shown as such, and every exact solver of module H stops after
  20 s and shows DNF.

### Dataset used (Section 4.3)

**Master dataset release `master_release_v1`** (Kaggle `memoshine/lifeline-master-dataset`, version 1):
3,622 cases from 75 groups (tier S 1,429, M 1,461, L 440, X 292). SHA-256 of the 20 tables (concatenated
in file-name order): `44ea4c6504689f5490bcccefc06919c1951472f93b4c0bf649917437a46dc359`; per-file hashes
in `data/master_v1/CHECKSUMS.txt` (all 20 match). Every result in `results/` comes from this release.

The release adds two columns to every table (`group_no`, `orig_case_id`); the loader accepts them. Because
13 million rows do not fit comfortably in memory as Python objects, it indexes the byte range of each case
in every table once and parses a case only when it is used (details in `data/MASTER_DATASET.md`).

**Samples.** With group seed s = 35, s mod 7 = 0, so each tier sample starts at the first case of the tier.
`src/lifeline/selection.py` derives every case we use from these samples by a fixed rule, never by hand:
test set = 20 S + 20 M + 6 L + 8 X sample cases; traps 1-46, 7-47, 4-48, 2-49; campaign 1-00 (S), 1-34
(M, landslide), 1-40 (L, landslide), 2-41 (L), 7-47 and 4-48 (traps); pools start at 1-00, 1-20 or 1-40.
Our own 50 Iteration 1 cases are in the release as 35-00 ... 35-49, unchanged (a test checks this);
`data/cases.xlsx` is kept only as our Iteration 1 submission.

All randomness is seeded: synthetic networks and random graphs use `random.Random` seeded from the
group seed 35 and the instance size; tests use seed 35.

## 3. Layout

```
run.py                       entry point (CLI)
ui/server.py, ui/index.html  web interface (Section 11 bonus); start_ui.cmd starts it on Windows
src/lifeline/loader.py       data loader: master CSV folder (lazy, byte-indexed) or cases.xlsx; SHA-256; cache
src/lifeline/selection.py    seed-35 samples and every named case (traps, campaign, test set)
src/lifeline/validation.py   validation layer: every module checks its input (InvalidInput)
src/lifeline/pool.py         Section 4.3 samples, pools, synthetic networks
src/lifeline/core/           own binary heap, own merge sort (+ first-pivot quicksort baseline), deadline
src/lifeline/modules/        a_inventory ... i_nearest: the nine decision modules
src/lifeline/campaign.py     seven-day campaign coordinator
tests/                       unit, reference, integration and fault-injection tests
tests/reference_impl.py      independent verification code (kept separate from src/)
tests/master_sweep.py        contract checks on every master case (defect finder)
experiments/                 experiment runner, fits and plots, screenshot tools
results/                     results.csv, plots/, tables/, campaign/, sample_outputs/, master_sweep.*
data/                        MASTER_DATASET.md, master_v1/ (the release), cases.xlsx + iteration1/ (Iteration 1)
archive/                     results of Rounds 1-2 on our own workbook (superseded, kept for the prediction log)
report.pdf, report/          final report and its LaTeX source
proposal/proposal.pdf        Iteration 1 proposal
prediction_log.md            predictions written before each experiment round, outcomes after
```

## 4. Problem definitions (what each module decides)

Notation of Section 4.4: n elements, m events or pattern length, V locations, E roads, W capacity.

| Module | Input | Output and objective | Primary | Baseline(s) |
|---|---|---|---|---|
| A Relief inventory | n crates (w, v), capacity W, values of the day | subset with total weight <= W and maximum value | DP over (crate, capacity) with traceback, O(nW) | value/weight greedy (exact fractions), exhaustive 2^n |
| B Route planning | V, E roads, penalties, source 0, closed roads | cheapest route and cost or "no route"; reachable set; fewest-roads route | heap Dijkstra O((V+E) log V); BFS O(V+E) | Bellman-Ford O(VE) with early exit |
| C Rescue scheduling | n windows [start, finish) | most windows; most total value (touching = compatible) | earliest-finish greedy; weighted DP + binary search, O(n log n) | value greedy; exhaustive |
| D Emergency queue | alarms (tick, priority) | release order, one per tick, most urgent present first | own binary heap, O(n log n) | linear scan, O(n x backlog) |
| E Radio logs | log T (n), phrase P (m), reports a, b | all start positions (overlaps); min edits + script; min prefix-free code | KMP O(n+m); edit DP O(ab); Huffman O(n + k log k) | naive search O(nm); fixed 6-bit code |
| F Network planning | roads with cable cost, closed roads | min-cable tree linking every location reachable from the HQ | Kruskal + union-find, O(E log E) | heap Prim O(E log V) |
| G Chains and cuts | dims d0..dn; prices p1..pL | fewest scalar multiplications; best drum price | interval DP O(n^3); unbounded-knapsack DP O(L^2) | left-to-right; best-ratio greedy |
| H Hard questions | rules; rations; sites; sensor graph | assignment or none; exact-sum subset or none; shortest closed tour; cover <= k or none | DPLL; subset-sum DP O(nT); Held-Karp (n <= 16) / NN + 2-opt; bounded search tree | brute force; plain NN; 2-approx |
| I Nearest and checksums | sites; crate serials | closest pair (squared Euclidean); product of two long numbers | divide and conquer O(n log n); Karatsuba O(d^1.585) | brute O(n^2); schoolbook O(d^2) |

Conventions implemented exactly as in Section 4.4: directed step cost minutes(u, v) + penalty(v);
fewest-roads route = BFS with neighbours in ascending id; ratios compared by cross-multiplication
(never floats); every ordering is total with ties broken by id ascending; urgency = priority desc,
tick asc, alarm_id asc.

Interpretations we had to choose (the statement leaves them open):

* **Queue (D).** At tick t every alarm with tick <= t that has not been released is present; one is
  released per tick; ticks with an empty queue release nothing. Day-2/Day-5 extra alarms get the next
  free alarm_id, tick 0.
* **Campaign waves.** Waves are stored with wave_no 1..k; campaign "wave i" is the (i mod k)-th wave in
  ascending wave_no order (wave 0 = the first wave). Day 6 and Day 7 close the union of all waves.
* **Storm minutes.** ceil(1.5 x minutes) computed in integers as (3m + 1) // 2.
* **Long numbers (I).** X = serials of odd crate_ids concatenated in id order, Y = serials of even
  crate_ids. The statement says only "built from the serials".
* **Cable (F).** Only locations reachable from the HQ over open roads can be linked, so the output is a
  minimum spanning tree of the HQ's component (a forest is never returned).
* **Edit script (E).** ('M', i, j) keep, ('R', i, j) replace, ('D', i, -1) delete, ('I', i, j) insert;
  traceback prefers match/replace, then delete, then insert.
* **Closest pair (I).** Ties in distance go to the lexicographically smallest pair (i, j).
* **Synthetic networks.** Section 4.3 fixes minutes and penalties; cable cost is uniform 1..100 (our choice).

Infeasible situations are explicit results, never crashes or plausible fakes: "no route" (B),
nothing fits / capacity 0 (A), empty queue / idle ticks (D), "no satisfying assignment",
"no exact selection", "no cover of size <= k" (H), DNF (Timeout) for runs over the time limit.
Malformed input raises `InvalidInput` from the validation layer; the CLI prints it and exits with code 3.

## 5. Operation counts (definitions)

Preprocessing (sorting) is counted separately from the main phase (`counts` in the note column of
results.csv lists every counter; `ops` is the main count named here).

| Family | Algorithms | What `ops` counts |
|---|---|---|
| Ordering | merge sort, first-pivot quicksort | key comparisons + element moves (swap = 2 moves; merge copy = 1 move) |
| Queues | binary heap, linear scan | key comparisons + element moves (heap hole moves; scan's last-into-hole = 1 move) |
| String matching | KMP, naive, edit DP, Huffman | character comparisons (+ prefix-table comparisons for KMP); DP cells; symbols counted + heap comparisons |
| Map exploration | Dijkstra, Bellman-Ford, BFS | relaxations attempted + queue operations (Dijkstra); relaxations (BF); edges examined (BFS) |
| Cable layout | Kruskal, Prim | edges examined + find steps + unions + sort comparisons (Kruskal); edges examined + queue ops + heap comparisons (Prim) |
| Selection and tabulation | knapsack DP, greedy, windows, chain, drum | table cells computed; items examined (+ sort comparisons for greedy); split candidates tried (chain) |
| Hard problems | DPLL, brute force, subset DP, Held-Karp, cover | search nodes (DPLL, bounded search); assignments / subsets / tours tried (brute); DP cells / states (subset DP, Held-Karp) |
| Long numbers | Karatsuba, schoolbook | single-digit multiplications |
| Geometry | closest pair | distance evaluations (+ sort comparisons for D&C) |

## 6. Library use (documented as Section 7.1 requires)

* `openpyxl`, `csv`, `hashlib`, `pickle`: reading data files, checksums, a parse cache.
* `list.sort` is used once, to order each adjacency list by neighbour id when the map is built
  (data handling; it is not the route algorithm). Every sort inside a decision module uses our own
  `core/sorting.merge_sort`.
* `numpy`, `scipy.stats`, `matplotlib`: growth fits, confidence intervals and plots only.
* `heapq`, `sorted`, `itertools`, `str.find` and Python big integers appear only in
  `tests/reference_impl.py` and the tests, as independent verification.
* No library routine runs inside an algorithm being evaluated; all heaps, sorts, union-find,
  DP tables, KMP, Huffman, Karatsuba and search trees are our own code.

## 7. Changes after the proposal

| Module | Proposal | Iteration 2 | Retained / changed, and why |
|---|---|---|---|
| A | DP O(nC); greedy baseline; exhaustive to verify tier S | same | Retained. Exhaustive is both a measured baseline (A2) and a verification method. |
| B | heap Dijkstra; BFS; Bellman-Ford baseline | same | Retained. |
| C | earliest-finish greedy; weighted DP; baselines exhaustive and value greedy | same | Retained. |
| D | binary max-heap; linear scan baseline | same (min-heap on (-priority, tick, id)) | Retained. |
| E | KMP; edit DP with traceback; Huffman; naive and fixed 6-bit baselines | same | Retained. The proposal names no baseline for edit distance; it is measured for growth only (E3). |
| F | Kruskal with path compression + union by size; Prim baseline | Kruskal with path halving + union by size | Changed detail: path halving is a one-pass form of path compression with the same amortised bound; simpler to explain and iterative. |
| G | interval DP; unbounded-knapsack DP; left-to-right and greedy baselines | same | Retained. |
| H | DPLL; DP on sum; Held-Karp on tier S, NN + 2-opt on L; bounded branching with kernel; brute / NN / 2-approx baselines | Held-Karp up to 16 sites (tiers S and M), NN + 2-opt above | Changed: Held-Karp at 16 sites took about 1 s (H3), so the exact method covers tier M too. The cover experiment uses random graphs because every real sensor graph (ours and other groups') is solved by the reduction rules alone (H4b). |
| I | D&C closest pair; Karatsuba (cutoff ~50 digits) | Karatsuba cutoff 32 digits | Changed parameter: I2b measured the best cutoff at 32 on the master data (64 on ours). |
| (all) | - | own merge sort used by every module; first-pivot quicksort as dock-order baseline | Added so no module relies on a library sort; the quicksort baseline makes trap 46 measurable (A3). |
| (data) | our own 50 cases | **master_release_v1**, seed-35 samples | Changed (Section 4.3): the master dataset is the only Iteration 2 data. The loader was rewritten to read the release lazily (it adds two columns and has 13M rows), and every hard-coded case of ours was replaced by a rule in `selection.py`. Rounds 1-2 (our workbook) are in `archive/`; Round 3 repeats every experiment on the master data. |

## 8. Testing

`python -m pytest -q tests` -> **156 passed** (about 45 s) on the master dataset.
`results/fault_injection_report.txt` holds the fault-injection run.

* **Test set.** Tests that iterate cases use our seed-35 sample of the master (20 S + 20 M + 6 L + 8 X =
  54 cases from groups 1-14), so they exercise data generated by other groups, not only our own.
* **Unit tests** for every module: boundaries (empty input, capacity 0, nothing fits, touching windows,
  idle ticks, pattern longer than the log, single symbol, isolated HQ, source = target), known textbook
  answers, tie rules and malformed input (InvalidInput for each module; malformed CSV folders for the
  loader: renamed header, non-integer cell, rows of a case split apart, unknown case).
* **Loader tests**: release counts (3,622 cases; 1,429 / 1,461 / 440 / 292 per tier), all 20 checksums,
  tier and scenario rule of every case, lazy byte-range rows equal a full CSV scan, our 35-xx cases equal
  `data/cases.xlsx`, the Section 4.3 sample positions and pools.
* **Reference tests** (`tests/reference_impl.py`, separate from `src/`): the tier-S claims of the 20
  sample S cases (cargo, window count and value, drum, tour, cover), plus several hundred random small
  inputs checked against independent brute force (itertools enumeration, Floyd-Warshall, `heapq`,
  `str.find`, Python integers).
* **Invariant checks** on every output: loads within capacity and values recomputed, routes over open
  roads with recomputed cost, pairwise-compatible windows, one alarm per tick and only present alarms,
  cable trees spanning exactly the reachable set, search positions equal to `str.find`, edit scripts
  replayed to report_b, prefix-free codes that decode back.
* **Trap cases of the master dataset**, two of each from the sample: 46 (1-46, 9-46: merge sort
  O(n log n) comparisons, quicksort quadratic when the dock key is monotone), 47 (7-47, 14-47: greedy
  <= 60%), 48 (4-48, 12-48: fewest roads >= 1.5x on a target), 49 (2-49, 10-49: KMP <= 2n comparisons,
  naive > 5x KMP), and the landslide union-of-waves cut.
* **Integration tests**: the seven-day campaign on five chosen cases (closures per day, multipliers, storm
  rounding, penalties, skipped trips, no loading on day 7, every constraint check passing).
* **Fault injection** (5 faults, `tests/faults.py`): wrong window boundary (`>` instead of `>=`),
  wrong urgency tie rule, missing crate validation, penalty charged to the source, knapsack loop in
  the wrong direction. The suite **fails on every one** (2 to 8 failing tests each).
  Honest weakness: the "penalty of the source" fault is caught only by the unit and reference
  tests, not by the campaign tests, because the campaign's route check uses the same (faulty) map
  builder as the route itself.
* **Whole-master sweep** (`tests/master_sweep.py`, `results/master_sweep.txt`): every one of the 3,622
  cases is checked against its stored claims and planted data (details and the cases that disagree in 8.1).

### 8.1 Whole-master sweep and defects found (Section 4.3 "Defects")

```
MASTER-DATASET VERIFICATION SWEEP
data: data/master_v1, version master_release_v1, sha256 44ea4c6504689f5490bcccefc06919c1951472f93b4c0bf649917437a46dc359
cases checked: 3622 of 3622, 446 s, solver time limit 20 s per call

check                     ok   FAIL    DNF   skip
claim_cargo             1429      0      0      0
claim_window_count      1429      0      0      0
claim_window_value      1429      0      0      0
claim_drum              1429      0      0      0
claim_tour              1429      0      0      0
claim_cover             1429      0      0      0
pattern_counts          3622      0      0      0
edit_bound              3622      0      0      0
planted_safety          3622      0      0      0
planted_rations         3622      0      0      0
planted_cover           3622      0      0      0
planted_tour            3622      0      0      0
solve_safety            3622      0      0      0
solve_rations           3622      0      0      0
solve_cover             3622      0      0      0
targets_reachable       3622      0      0      0
```

**Result: 44,794 checks on 3,622 cases, no failure and no time-out (446 s).** Our module A, C, G and H
implementations reproduce all 1,429 tier-S optima that 75 groups computed independently by exhaustive
search, every stored phrase count is found by KMP, every report pair is within its edit bound, and every
planted assignment, ration selection, sensor cover and tour checks out with verifiers written separately
from `src/`. We therefore have **no defective case to report** for master_release_v1. Interpretation
differences we met instead (not defects): some groups store several report pairs per case (module E uses
the first), wave numbers start at 0 or 1 depending on the group (the campaign uses the waves in ascending
order, so both work), and `group_no` can be text (`43R`).

## 9. Experiments - summary (Round 3, master dataset)

Full data: `results/results.csv` (435 rows), fits `results/tables/fits.md`, primary-vs-baseline
`results/tables/comparison.md`, quality `results/tables/quality.md`, DNF predictions
`results/tables/dnf_predictions.md`, 30 plots in `results/plots/` (captions in `captions.md`).
Hardware and method: `results/environment.txt` (AMD Ryzen 5 5500U laptop, Windows 11, CPython 3.13.7).
Predictions and their outcomes: `prediction_log.md`, Round 3.

**Read this first: the timing clash.** On this laptop long measurements ran 2x-6x slower per operation than
short ones (proof: B1, B3, F1, F2, G1, G2b, H4 and I2 schoolbook did exactly the same operations as on the
Round 1 machine, but their time ratio varies from 1.5x to 8.8x). The repetitions of one measurement agree,
so the slowdown lasted whole measurements (CPU boost limits on the "Balanced" plan and/or other load). We
therefore base every **growth claim on the operation-count fit** (column "ops" below, independent of the
clock) and quote times only where the gap between algorithms is far larger than 2x. The group chose to
document this instead of re-running (prediction log, Round 3).

| Exp | Primary vs baseline (largest common size) | Growth: ops slope / base [95% CI] | Note |
|---|---|---|---|
| A1 | knapsack DP 2.25 s, 18 MB vs greedy 0.015 s (n=2048, W=8,677) | DP 2.020 [1.980, 2.060] | greedy 0.99-1.00 of optimum on pooled crates, but **0.21** on trap 7-47 (campaign day 2) |
| A2 | DP 0.30 ms vs exhaustive 7.4 s (n=24) | exhaustive base 2.000 | |
| A3 | merge sort 5.6 ms vs first-pivot quicksort 20.4 ms on the dock order of 1-46 (n=2000) | quicksort 1.21 [0.95, 1.46] | only 3.6x: group 1 sorted its dock by weight/expiry/serial, not by ratio (our 35-46: 27x) |
| B1 | Dijkstra 0.12 s vs Bellman-Ford 0.16 s (V=16000, random) | 1.002 vs 1.183 | time order flipped vs Round 1: clash, not used |
| B3 | Dijkstra 0.051 s vs Bellman-Ford 38.8 s (V=8000, corridor) | 1.001 vs **1.993** [1.968, 2.018] | 758x: corridor maps make Bellman-Ford quadratic |
| C1 | weighted DP 0.14 s vs value greedy 0.15 s (n=16000) | 1.143 vs 1.146 | greedy 0.61 of the optimal value at n=16000 |
| C2 | DP 0.17 ms vs exhaustive 0.31 s (n=30) | exhaustive base 1.49 | |
| D1 | heap 0.21 s vs scan 8.8 s (n=16000) | 1.161 vs **1.912** [1.893, 1.932] | 42x; backlog up to 0.33n |
| E1 | KMP 0.106 s vs naive 0.116 s (n=400,000) | 0.999 vs 1.000 | tie on ordinary logs |
| E2 | KMP 0.019 s vs naive 0.216 s (trap 2-49: n=56,624, **2 symbols**, m=40) | 0.998 vs 1.004 | 13.7x fewer comparisons |
| E3 | edit DP 1.47 s, 149 MB (m=2048) | 2.000 (time 2.056) | memory-bound |
| E5 | Huffman / 6-bit: outbreak 0.61-0.72, coastal 0.76, trap 2-49 exactly 1/6 | - | |
| F1 | Kruskal 0.44 s vs Prim 0.61 s (V=16000) | 1.112 vs 1.131 | identical costs; time gap is the clash |
| F2 | Kruskal 5.6 s vs Prim 2.1 s (V=800, E~V^2/4) | 2.189 vs 2.184 | Round 1: tie within 6%; clash, not used |
| G1 | chain DP 21.9 s (n=512) | **3.001** [3.000, 3.002] | left-to-right only 1.33x-2.0x the optimum on this pool (d0 = 4); 14.5x on ours |
| G2/G2b | drum DP 1.20 s / 2.42 s (L=4096) | 1.997 | greedy 1.000 on master prices, 0.9975-1.0 on noisy prices |
| H1 | DPLL <= 13 nodes vs brute force DNF at 29 switches (> 300 s) | - | DPLL <= 58 nodes on all 54 test-set cases (H1b) |
| H2 | subset DP 13.7 s at n=800 | 1.986 [1.921, 2.051] | brute base 1.37 (stops at the first hit) |
| H3 | Held-Karp 0.95 s at 16 sites; brute 3.4 s at 10 | HK base 2.52 (time 2.16) | NN+2-opt <= 1.011 of the optimum |
| H4/H4c | bounded search <= 361 nodes at n<=54; brute DNF from 28 (deg 3) / 30 (deg 6) | bounded base 1.02-1.09 | every real sensor graph (1-34, 2-41, 7-45, 4-48): 1 search node |
| I1 | D&C 0.18 s vs brute 2.54 s (n=3900) | 1.190 vs 2.002 | 13.7x |
| I2 | Karatsuba 2.08 s vs schoolbook 9.64 s (d=8192) | 1.589 vs 2.000 | 4.6x; best cutoff 32 (I2b) |

**Clashes we had to resolve.** (1) The timing clash above. (2) B1 vs B3: on random networks early-exit
Bellman-Ford can match Dijkstra in wall time although it does more operations; on corridor networks (the
landslide shape) it is 758x slower with ops slope 1.99. We keep Dijkstra because its cost does not depend
on the hop depth of the map. (3) E3: cells grow as m^2 but time grows a little faster because the full
table is kept for the edit script; we keep it and name Hirschberg as the fix. (4) Baseline losses depend on
who generated the data: A3 (27x on our trap 46, 3.6x on group 1's) and G1 (14.5x on our chain, 1.33x on
the 1-40 pool). The primaries are exact either way; only the size of the baseline's loss changes.

## 10. Campaign (Section 7.4)

`python run.py campaign` plays seven days on 1-00 (tier S), 1-34 (M, landslide), 1-40 (L, landslide),
2-41 (L), 7-47 (trap, best-looking crate) and 4-48 (trap, shortest looks cheapest), all chosen from the
seed-35 samples. Each day prints the input, the decisions of modules B, F, A, C, D, the timing of primary
and baseline and every constraint check (`results/campaign/`). **All 42 days pass all 372 checks.** 20 of
42 trips were made; 22 were skipped because the destination was cut off.

Baseline on the same days: greedy loading reached 0.213-1.000 of the DP value (mean 0.915), value-greedy
windows 0.209-1.000 (mean 0.622), and the fewest-roads route cost up to 3.37x the cheapest route (mean
1.38x). The heap and the linear scan always gave the same release order; the scan was 0.7x the heap's time
on tier S (34 alarms), 2-3x slower on tier M and 3.7-12x slower on tiers L and X.

**Difficult scenarios.**
* *7-47 (best-looking crate), Days 1-2:* the value-per-kg greedy loads value 40 against the DP's 94 on
  Day 1 (42.6%), and on Day 2, when the storm doubles tool crates, 40 against 188 (**21.3%**). Greedy fills
  the 20 kg truck with light "bait" crates and has no room for the crate that matters. The DP explores every
  capacity, so it is not fooled; its limitation is time and memory proportional to n x W.
* *4-48 (shortest looks cheapest), Days 1, 4, 7:* the fewest-roads route to location 258 has 3 roads and
  costs 187 (199 on the dangerous Day 4); the cheapest route has 38 roads and costs 59 (3.2x-3.4x cheaper).
* *1-34 and 1-40 (landslide):* from Day 2 the waves cut the HQ off (1-40 keeps 2 to 27 of 710 locations),
  so Days 2-7 have no trip; the cable layout still links exactly the reachable part and the queue keeps
  running. Remaining limitation: the engine has no fallback destination (e.g. the nearest reachable shelter).

## 11. Recommendation for the lead designer (Problem N)

All evidence below comes from the master dataset (master_release_v1, Round 3); "ops" are operation counts,
which, unlike our laptop's times, do not depend on the clock (Section 9).

| Module | Ship | Evidence (our measurements) | Depends on | Wrong when ... and how you will see it coming |
|---|---|---|---|---|
| A Inventory | knapsack DP (greedy only as a fast preview) | A1: 2.25 s and 18 MB at 2,048 crates / W = 8,677, ops slope 2.02; campaign 7-47: greedy loads only 21% of the DP value on the storm day | integer weights and a modest capacity, so n x W cells fit in time and memory | capacity measured in fine units or much larger trucks: watch **n x W**; above ~5 x 10^7 cells (~6 s and ~50 MB at our measured 127 ns per cell) switch to branch and bound |
| B Routes | heap Dijkstra + BFS for reachability and fewest roads | B3: 758x faster than Bellman-Ford on corridor maps (BF ops slope 1.99); 4-48: cheapest route 3.2x cheaper than fewest roads | every step cost >= 0 (minutes >= 1, penalties >= 0) | a negative cost appears (e.g. a "bonus" road): the validation layer rejects it; then Bellman-Ford (already implemented) is the only correct choice |
| C Windows | earliest-finish for count, weighted DP for value | C1: 0.14 s at 16,000 windows, ops slope 1.14; campaign: value greedy reached as little as 21% | one rescue team: windows only need to be pairwise compatible | more than one team or shared equipment: watch the **maximum overlap depth**; once it must be split over several teams the problem becomes interval colouring / multi-machine scheduling |
| D Queue | binary heap | D1: 42x faster than the scan at 16,000 alarms; scan ops slope 1.91 | arrivals exceed service, so the backlog grows (up to 0.33n) | not a speed problem but a **fairness** problem: strict priority starves low-priority alarms (max wait 3,226 ticks on 1-40). Watch the maximum wait of priority <= 3 alarms; add ageing to the key if it exceeds the policy limit |
| E Radio | KMP, edit DP with traceback, Huffman | E2: 13.7x fewer comparisons than naive on the binary near-miss log 2-49; E3: 1.47 s / 149 MB at 2,048 symbols; E5: Huffman 0.61-0.76 of 6 bits | reports <= ~2,000 symbols | longer reports: memory grows as m^2 (~900 MB at 5,000). Watch the **report length**; above ~3,000 switch to Hirschberg |
| F Cable | Kruskal + union-find | F1/F2: same cost as Prim at every size, ops slopes 1.11 (sparse) and 2.19 (dense) equal to Prim's | sparse maps (E <= 3V) | very dense maps (E ~ V^2): watch **E / V**; above ~V/4 try array Prim O(V^2). (Our time comparison of the two is unreliable on this laptop; Section 9) |
| G Chains / drums | interval DP; drum DP | G1: ops slope 3.00, 21.9 s at 512 stages on this laptop; left-to-right 1.33x-14.5x worse depending on the data; G2: greedy optimal on master prices | chains <= ~500 stages, drums <= ~5,000 | longer chains: n^3 gives ~8x the time at 1,000 stages; watch **n** |
| H Hard | DPLL; subset-sum DP; Held-Karp <= 16 sites then NN + 2-opt; bounded search tree for the cover | H1: <= 58 DPLL nodes on 54 cases from 14 groups, brute force DNF at 29 switches; H3: 0.95 s at 16 sites; H4b: 1 search node on every real sensor graph | planted, satisfiable, sparse instances as in the master data | instances without a planted answer, rules per switch near 4.27, or 17+ sites: watch **search nodes / DNF**; every exact solver runs under a deadline and reports DNF instead of a wrong answer |
| I Nearest / checksums | D&C closest pair; Karatsuba with cutoff 32 | I1: 13.7x faster at 3,900 sites (ops slope 1.19 vs 2.00); I2: 4.6x faster at 8,192 digits; I2b: cutoff 32 best | numbers of hundreds of digits or more | numbers below ~100 digits: Karatsuba has no advantage; watch **digit count** |

**The three failure modes of the whole engine that worry us most (ranked).**
1. **Cut-off destinations stop relief.** On 22 of 42 campaign days the destination was unreachable
   (1-34 and 1-40 from Day 2 on, 7-47 from Day 3). The engine is correct (it skips the trip), but it has no
   fallback. Measure: the fraction of reachable locations and of reachable targets per day.
2. **Starvation in the alarm queue.** Strict urgency order with arrivals above one per tick lets
   low-priority alarms wait thousands of ticks (3,226 on 1-40). Measure: maximum and 95th-percentile
   wait per priority band.
3. **Baselines and fast paths look safe on one group's data and fail on another's.** The greedy loader
   ranged from 100% to 21% of the optimum, quicksort's dock-order penalty from 27x to 3.6x and the
   left-to-right chain from 14.5x to 1.33x, all depending on which group generated the case. A designer
   tuning on a few cases would be misled. Measure: rerun `tests/master_sweep.py` and the experiments on
   every new release and compare the baseline/primary ratios per group.

## 12. Known limitations

* Timings on our laptop are unstable for long measurements (Section 9); growth claims use operation
  counts, and three time comparisons (B1, F1, F2) are not used. A re-run on a desktop is the fix.
* CPython constant factors: timings compare algorithms within one language; absolute times would be
  10x-100x smaller in a compiled language.
* Bellman-Ford can match Dijkstra on shallow random maps (B1); Dijkstra is still recommended (B3).
* The edit-distance table is O(m^2) in memory; Hirschberg is not implemented.
* Array-based Prim (the proposal's dense-graph candidate) is not implemented.
* The drum module is trivial on the master prices (greedy is optimal); its value is shown only on synthetic prices.
* Held-Karp is exact only up to 16 sites; above that NN + 2-opt gives no optimality guarantee.
* The campaign has no fallback destination when the target is cut off, and the queue has no ageing.
* Module E compares only the first report pair of a case; a few groups store several pairs.
* Experiment instances larger than one case use Section 4.3 pools and synthetic graphs (seeded).

## 13. References

1. T. H. Cormen, C. E. Leiserson, R. L. Rivest, C. Stein. *Introduction to Algorithms*, 3rd ed., MIT
   Press, 2009 (knapsack, Dijkstra, Bellman-Ford, BFS, interval scheduling, heaps, KMP, Huffman,
   Kruskal, Prim, matrix-chain, rod cutting, closest pair, vertex-cover approximation).
2. J. Kleinberg, E. Tardos. *Algorithm Design*, Pearson, 2005 (weighted interval scheduling, subset sum).
3. D. E. Knuth, J. H. Morris, V. R. Pratt. "Fast pattern matching in strings." *SIAM J. Computing* 6(2), 1977.
4. M. Davis, G. Logemann, D. Loveland. "A machine program for theorem-proving." *CACM* 5(7), 1962 (DPLL).
5. R. Bellman. "Dynamic programming treatment of the travelling salesman problem." *JACM* 9(1), 1962;
   M. Held, R. M. Karp. "A dynamic programming approach to sequencing problems." *SIAM J.* 10(1), 1962.
6. A. Karatsuba, Yu. Ofman. "Multiplication of multidigit numbers on automata." *Soviet Physics Doklady* 7, 1963.
7. R. G. Downey, M. R. Fellows. *Parameterized Complexity*, Springer, 1999 (bounded search tree, Buss kernel).
8. D. A. Huffman. "A method for the construction of minimum-redundancy codes." *Proc. IRE* 40(9), 1952.
9. S. Lin. "Computer solutions of the traveling salesman problem." *Bell System Tech. J.* 44, 1965 (2-opt).
10. Python 3.13 documentation (`time.perf_counter`, `tracemalloc`, `statistics`); NumPy, SciPy and
    Matplotlib documentation (fits and plots only).
11. AI assistance: Claude (Anthropic) was used as a coding and writing assistant. Every line was run,
    tested and checked by the group, which is responsible for all code, results and claims.
