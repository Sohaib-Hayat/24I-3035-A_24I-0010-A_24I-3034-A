# Prediction Log

Rules we follow (Section 7.3): before each experiment round we write the date and time, the
experiment, the algorithm we expect to win, a numerical prediction with a tolerance and the
reasoning. The entry is committed before the run. After the run we record what we got wrong and why.
"Slope" means the least-squares slope of log2(time) against log2(size); "base" means 2^b of the
semi-log fit log2(time) = a + b*size. Sizes, instances and the measurement protocol are fixed in
`experiments/run_experiments.py`.

Machine assumption used for the absolute numbers: CPython executes roughly 10-30 million simple
operations per second, so one inner-loop step with 3-5 operations costs about 0.1-0.3 microseconds.

---

## Round 1 - written 2026-11-20 17:48 (UTC+05:00; file saved 17:48:16), before the first measured run

Honesty note: before this entry the code had been run for correctness only (tests and one campaign
smoke run, no timing). A small-size harness check (`--quick`, discarded, not used for any number
below or in the report) started at 17:48:22, after this entry was saved. Two numbers below were already visible in that smoke output and are marked
**(seen)**; they are not real predictions and we do not score them.

### A - Relief inventory
| Exp | Expected winner | Numerical prediction (tolerance) | Reasoning |
|---|---|---|---|
| A1 knapsack scaling (pooled crates, W = 40% of weight) | DP is exact; greedy far faster | DP time slope **2.0 +/- 0.2**; DP at n=2048: **3.5 s (+/-50%)**. Greedy slope **1.1 +/- 0.15**, n=2048: **0.02 s (+/-100%)**. Greedy value **>= 0.95** of optimum on pooled (non-trap) crates | W grows with n (W ~ 4.2n), so nW ~ 4.2n^2 = 17.6M cells at n=2048 at ~0.2 us/cell. Greedy = merge sort with a Python comparator (~n log n x 1 us). Ordinary crates have values ~ weight x (2..6), many fillers, so greedy loses little |
| A2 exhaustive vs DP (n = 8..24) | DP at every size >= 10 | exhaustive semi-log base **2.0 +/- 0.15**; exhaustive at n=24: **8 s (+/-60%)** | Gray-code enumeration does O(1) work per subset: 2^24 = 16.8M steps x ~0.5 us |
| A3 sort on dock order (case 46) | merge sort | first-pivot quicksort on dock order: comparisons **exactly n(n-1)/2** (1,999,000 at n=2000), slope **2.0 +/- 0.1**, quicksort/merge time ratio at n=2000 **>= 30x**. On shuffled input quicksort comparisons **1.39 n log2 n +/- 25%** | Case 46 is monotone in ratio, so the first element is always an extreme pivot and every partition is empty on one side |

### B - Route planning
| Exp | Expected winner | Numerical prediction (tolerance) | Reasoning |
|---|---|---|---|
| B1 synthetic networks V = 250..16000, E ~ 2V | Dijkstra | Dijkstra slope **1.1 +/- 0.15**, V=16000: **0.15 s (+/-60%)**. Bellman-Ford slope **1.3 +/- 0.3**; BF/Dijkstra time ratio at V=16000: **10x (range 4x-40x)**. BFS slope **1.0 +/- 0.1** | Early-exit Bellman-Ford needs (depth of the shortest-path tree + 1) rounds, which grows slowly (logarithmically) on random trees plus chords, so BF is far from its O(VE) worst case |
| B2 trap 48 quality | Dijkstra | target 833: fewest-roads/cheapest **5.7x (seen)**; other targets **2x-6x** | The diamond chain makes every two-road detour cheaper than the direct road |

### C - Rescue scheduling
| Exp | Expected winner | Numerical prediction (tolerance) | Reasoning |
|---|---|---|---|
| C1 pooled windows n = 125..16000 | EF greedy (count), DP (value) | EF and DP slope **1.1 +/- 0.15**; DP at n=16000: **0.15 s (+/-60%)**. Value-greedy reaches **0.40 +/- 0.10** of the optimal value | Both are one merge sort plus a linear (or log-n per item) pass. Long windows usually carry high values, so greedy-by-value takes a few long windows that block many short ones (the campaign smoke output showed value-greedy at roughly 40%; this is why we chose 0.40) |
| C2 exhaustive vs DP (n = 8..30) | DP | exhaustive (enumerates compatible subsets) base **1.5 +/- 0.2** per window | Only compatible subsets are enumerated; heavy overlap prunes most branches |

### D - Emergency queue
| Exp | Expected winner | Numerical prediction (tolerance) | Reasoning |
|---|---|---|---|
| D1 pooled alarms n = 500..16000 | binary heap | heap slope **1.1 +/- 0.1**, n=16000: **0.1 s (+/-60%)**; scan slope **2.0 +/- 0.2**, n=16000: **20 s (+/-60%)**; scan/heap ratio at 16000 **>= 100x** | Arrivals 1.2-1.8 per tick against 1 release per tick: the backlog grows linearly, so a scan per release is Theta(n) and the total Theta(n^2) |

### E - Radio logs
| Exp | Expected winner | Numerical prediction (tolerance) | Reasoning |
|---|---|---|---|
| E1 pooled log n = 12.5k..400k, pattern length 12 | naive (wall time), tie on comparisons | both slope **1.0 +/- 0.05**; naive/KMP time ratio **0.6-1.0**; comparison counts within **10%** | On ordinary text the first character usually mismatches, so naive does ~1 comparison per shift; KMP has more bookkeeping per character |
| E2 trap 49 prefixes (n up to 71,254), pattern length 40 | KMP | KMP comparisons **<= 2n**; naive/KMP comparisons **10x-20x**, time ratio **5x-15x**; both slope **1.0 +/- 0.05** | 39 of 40 symbols match at >= half the shifts: naive ~20 comparisons per shift. m is fixed, so naive is still linear in n but with a large constant |
| E3 edit distance m = 64..2048 | (single algorithm) | slope **2.0 +/- 0.05**; m=2048: **2.5 s (+/-50%)** | m^2 = 4.2M cells x ~0.5 us |
| E4 Huffman vs fixed, pooled log | Huffman (size) | Huffman time slope **1.0 +/- 0.05**; Huffman bits **0.85 of 6-bit (range 0.78-0.92)** on the mixed pooled log | Frequency counting dominates (k = 38 symbols is tiny). Mixed scenarios give moderately skewed frequencies |
| E5 Huffman per scenario | Huffman | outbreak logs (35-05, 35-11, 35-47) **<= 0.75** of 6-bit; coastal 35-02 **>= 0.90**; trap 49 **~0.40 (+/-0.15)** | One symbol >= 25% in outbreak logs; coastal logs use >= 30 symbols nearly uniformly; case 49 repeats one short block |

### F - Network planning
| Exp | Expected winner | Numerical prediction (tolerance) | Reasoning |
|---|---|---|---|
| F1 sparse synthetic V = 250..16000 | Prim (wall time); equal cost always | both slope **1.1 +/- 0.1**; Prim faster by **1.2x-2x** | Our Kruskal sorts all E roads with a Python-comparator merge sort; Prim's heap holds fewer entries on average |
| F2 dense synthetic, E ~ V^2/4, V = 50..800 | Prim | Kruskal time slope vs V **2.1 +/- 0.15**; Prim faster by **1.3x-2.5x** at V=800 | Both are about E log E; on dense graphs the full sort is the dominant cost |

### G - Chains and cuts
| Exp | Expected winner | Numerical prediction (tolerance) | Reasoning |
|---|---|---|---|
| G1 chain n = 16..512 | DP (cost); left-to-right (time) | DP slope **3.0 +/- 0.15**; n=512: **12 s (+/-60%)**; left-to-right costs **2x-20x** the optimum | n^3/6 = 22M split evaluations; random dims 2..100 make bad bracketings very expensive |
| G2 drum L = 64..4096 | DP (price) | DP slope **2.0 +/- 0.1**; L=4096: **2 s (+/-60%)**; greedy **0.97 +/- 0.03** of optimum | L^2/2 = 8.4M cells; prices are close to proportional with noise, so greedy is near-optimal but not exact |

### H - Hard planning questions
| Exp | Expected winner | Numerical prediction (tolerance) | Reasoning |
|---|---|---|---|
| H1 SAT on real cases (7..41 switches) | DPLL | DPLL search nodes **< 200** on every case; brute finishes n = 7, 10, 14, 20 and is **DNF at 29 and 41** | Rules are planted-satisfiable; unit propagation prunes hard. Brute force tries up to 2^n assignments |
| H1b DPLL on all 50 cases | - | largest median search nodes for cases with rules/switches **between 3.5 and 5.0** | Random 3-SAT is hardest near the 4.27 threshold |
| H2 subset sum, target = sum/2 + 1 | DP | brute (stops at first hit) base **1.5-2.0**; DP scaling slope **2.0 +/- 0.2**, n=800: **8 s (+/-60%)** | T ~ n x mean value, so nT ~ n^2; brute stops early once a hit exists |
| H3 tours n = 6..16 | Held-Karp (exact) | HK base **2.2 +/- 0.3**; HK at n=16 **0.6 s (seen)**; NN+2-opt **<= 1.10** of optimum; brute at n=11 **15 s (+/-60%)** | n^2 2^n states; (n-1)! orders for brute |
| H3c NN vs NN+2-opt, n = 62..2000 | NN+2-opt (length) | NN slope **2.0 +/- 0.1**; NN+2-opt slope **2.3 +/- 0.4**; 2-opt shortens NN by **5%-15%** | Each 2-opt pass is O(n^2); the number of passes grows slowly |
| H4 cover on random graphs (avg degree 3) | bounded search | search nodes base **1.1-1.3** per node; brute cover **DNF from n = 40**; 2-approx **1.5x-1.8x** optimum | Degree-1 and Buss rules remove much of a sparse graph; brute force is C(n, k) with k ~ 0.4n |
| H4b real sensor graphs | bounded search | **1 search node (seen)** | The planted structure is fully reduced by the rules |

### I - Nearest sites and checksums
| Exp | Expected winner | Numerical prediction (tolerance) | Reasoning |
|---|---|---|---|
| I1 pooled sites n = 125..3900 | D&C | D&C slope **1.15 +/- 0.15**; brute slope **2.0 +/- 0.05**; crossover between **n = 50 and 500**; brute/D&C at 3900 **30x (10x-80x)** | n log n vs n^2/2 distance checks; D&C has high Python overhead per level |
| I2 serial products d = 128..8192 | Karatsuba beyond the crossover | Karatsuba digit-multiplication slope **1.585 +/- 0.05**, time slope **1.6 +/- 0.1**; schoolbook slope **2.0 +/- 0.05**; time crossover **128-2048 digits**; schoolbook at 8192: **40 s (+/-60%)** | 3 recursive products of half size; list slicing and additions add a large constant |

### Outcome of Round 1 - recorded 2026-11-20 18:35 (run 17:54:56 - 18:31:28, 2192 s, results/results.csv)

Score: of the scored predictions, growth slopes were right in most cases; **absolute times were wrong
in the same direction almost everywhere** (we were 2x-7x too pessimistic); four qualitative
predictions were clearly wrong (Bellman-Ford vs Dijkstra, value-greedy windows, coastal Huffman,
DPLL vs ratio). ✓ = inside the tolerance, ✗ = outside.

| Exp | Prediction | Measured | | What we got wrong and why |
|---|---|---|---|---|
| A1 | DP slope 2.0+/-0.2; 3.5 s at n=2048; greedy slope 1.1+/-0.15, 0.02 s; greedy >= 0.95 | slope 2.059 [2.015, 2.103]; **1.37 s**; greedy slope 1.196, 0.010 s; greedy 0.997-1.000 | ✓ ✗ ✓ ✓ ✓ | One DP cell costs ~78 ns, not 200 ns: CPython 3.13 runs the 4-operation inner loop faster than our rule of thumb. |
| A2 | base 2.0+/-0.15; 8 s at n=24; DP faster from 10 | base 1.984 [1.941, 2.028]; 3.56 s; DP faster from n=8 | ✓ ✓ ✓ | Gray-code step ~0.21 us. |
| A3 | dock-order quicksort = n(n-1)/2 comparisons, slope 2.0+/-0.1, >=30x; shuffled 1.39 n log n +/-25% | **517,757** comparisons (26% of n(n-1)/2), time slope 1.795 [1.34, 2.25], ops slope 1.872; **27.3x**; shuffled 23,739 (inside) | ✗ ✗ ✗ ✓ | Case 46 is monotone in ratio but **not strictly**: weights and values are small integers, so many crates share a ratio and ties are ordered by id - inside a tie block the input is already in output order. Pivots are extreme only between blocks, so the recursion depth was 576, not 2000. Still quadratic in trend and 27x slower than merge sort. |
| B1 | Dijkstra slope 1.1+/-0.15, 0.15 s; BF slope 1.3+/-0.3; **BF/Dijkstra 10x (4x-40x)** | Dijkstra 1.177, 0.110 s; BF 1.201; **BF/Dijkstra = 0.72x - Bellman-Ford was faster** | ✓ ✓ ✓ ✗ | Clash between theory and measurement. Early-exit BF needed only ~9 rounds (578,727 relaxations / 64,000 arcs), because random trees plus chords have logarithmic hop depth. Dijkstra does 8x fewer operations (72,685) but each heap push/pop is a Python method call with tuple comparisons (~1.5 us), while a BF relaxation is ~0.14 us in a flat loop. We keep Dijkstra (its bound does not depend on hop depth) and test the case where BF should collapse in Round 2 (B3). |
| B2 | 5.7x (seen); others 2x-6x | 5.66x, 5.63x, 5.64x | - ✓ | |
| C1 | EF/DP slope 1.1+/-0.15; DP 0.15 s; **value-greedy 0.40+/-0.10** | 1.127 / 1.110; 0.087 s; **value-greedy 0.63-0.82** | ✓ ✓ ✗ | We generalised from the campaign smoke run on trap case 48; pooled tier-M windows (from 35-20) have values less correlated with length, so greedy-by-value loses less. Still 37% below optimum at n=16000. |
| C2 | base 1.5+/-0.2 | 1.443 [1.381, 1.508] | ✓ | |
| D1 | heap slope 1.1+/-0.1, 0.1 s; scan slope 2.0+/-0.2, **20 s**; ratio >= 100x | heap 1.074, 0.066 s; scan 1.967, **2.77 s**; **42x** | ✓ ✓ ✓ ✗ ✗ | Quadratic trend confirmed, but the backlog averaged ~0.16n (max 0.31n), not 0.5n, and a tuple comparison in the scan loop costs ~66 ns. Constant factor 7x smaller than assumed. |
| E1 | slopes 1.0+/-0.05; naive/KMP 0.6-1.0; counts within 10% | 1.029 / 1.043; 0.88 at 400k (but 1.24 at 200k); counts within 0.1% | ✓ ~ ✓ | Wall times of the two are within noise of each other at every size; the ratio is not stable enough to call a winner. |
| E2 | KMP <= 2n; counts 10x-20x; time 5x-15x; slopes 1.0+/-0.05 | 142,469 <= 142,508; 19.6x; **23.4x**; time slopes 0.86 / 1.07 (ops slopes 0.999 / 1.004) | ✓ ✓ ✗ ✗ | The naive inner while loop costs more per comparison than KMP's; time slopes are noisy at millisecond scale (R^2 0.94), op counts are exactly linear. |
| E3 | slope 2.0+/-0.05; 2.5 s at 2048 | **2.124** [2.006, 2.242]; 0.77 s | ✗ ✗ | Cells grow exactly as m^2 (ops slope 2.000) but time grows faster: the full (m+1)^2 table of Python ints reaches 149 MB at m=2048 (tracemalloc), and allocation plus cache misses add a growing per-cell cost. A two-row table would fix it but loses the traceback (Hirschberg would keep both). |
| E4 | slope 1.0+/-0.05; 0.85 (0.78-0.92) of 6-bit | 0.960; 0.715-0.848 | ✓ ~ | The ratio depends on which scenarios are in the pool prefix: 0.72 at 50k, 0.85 at 400k. |
| E5 | outbreak <= 0.75; **coastal >= 0.90**; trap 49 0.40+/-0.15 | 0.594, 0.593, 0.709; **coastal 0.759**; **trap 49 0.168** | ✓ ✗ ✗ | We forgot that 38 symbols need only log2(38) = 5.25 bits even when uniform (0.875 of 6 bits), and a 228-symbol log is far from uniform. Case 49 is so repetitive that Huffman reaches its floor of ~1 bit per symbol. |
| F1 | slopes 1.1+/-0.1; **Prim faster 1.2x-2x** | 1.106 / 1.140; **Kruskal 1.05x faster at 16000**, Prim faster below 2000 | ✓ ✗ | Effectively a tie; our merge sort is cheaper than we assumed relative to Prim's heap traffic. |
| F2 | Kruskal slope 2.1+/-0.15; **Prim faster 1.3x-2.5x** | 2.197; **Kruskal 1.06x faster** | ✓ ✗ | The proposal's claim was about array-Prim O(V^2), which we did not implement; heap Prim is also O(E log V) and does not win. |
| G1 | slope 3.0+/-0.15; 12 s; left-to-right 2x-20x | 2.936; **3.55 s**; 13.5x-14.5x | ✓ ✗ ✓ | ~0.16 us per split candidate. |
| G2 | slope 2.0+/-0.1; 2 s; greedy 0.97+/-0.03 | 2.065; **0.57 s**; greedy **1.000** | ✓ ✗ ✓* | *Right number, wrong reason: our generator makes prices concave (exponent beta < 1), so price per length is highest at length 1 in **49 of 50 cases**: the optimum is L x p_1 and greedy is always optimal. Round 2 (G2b) tests non-concave prices. |
| H1 | DPLL < 200 nodes; brute finishes 7-20, **DNF at 29** and 41 | max 22 nodes; brute finished 7-20, **29 finished in 51.5 s**, 41 DNF (predicted 7,300 s) | ✓ ✓ ✗ ✓ | Brute force stops at the first satisfying assignment; at 29 switches it tried 15.0M of 537M assignments. |
| H1b | largest effort for ratio 3.5-5.0 | median nodes: ratio < 3.5 -> **12**, 3.5-5.0 -> 7, > 5.0 -> 6 | ✗ | Planted instances are easy everywhere; effort follows the number of switches (the low-ratio cases are the 20-50-switch tier M/L cases), not the threshold. |
| H2 | brute base 1.5-2.0; DP slope 2.0+/-0.2; 8 s at 800 | base **1.453** [1.232, 1.714]; 2.012; 3.37 s | ~ ✓ ✓ | Brute force stops early (target sum/2+1 is reachable). |
| H3 | HK base 2.2+/-0.3; NN+2-opt <= 1.10; brute 15 s at 11 | 2.315; max 1.0495; 9.62 s | ✓ ✓ ✓ | |
| H3c | NN slope 2.0+/-0.1; NN+2-opt 2.3+/-0.4; 5%-15% shorter | 1.971; 2.182; 12.1%-16.3% | ✓ ✓ ~ | |
| H4 | bounded search base 1.1-1.3; brute DNF from 40; 2-approx 1.5x-1.8x | base **1.059** (R^2 0.89); brute 66.7 s at 28, DNF at 40 and 56; 1.43x-1.85x | ✗ ✓ ~ | Average degree 3 is too sparse: degree-1 and Buss rules remove most of the graph (<= 27 search nodes at n=56). Round 2 (H4c) uses denser graphs. |
| H4b | 1 node (seen) | 1 node | - | |
| I1 | D&C slope 1.15+/-0.15; brute 2.0+/-0.05; crossover 50-500; 30x | 1.180; 2.040; D&C already faster at 125; 33.0x | ✓ ✓ ✓ ✓ | |
| I2 | Karatsuba ops 1.585+/-0.05, time 1.6+/-0.1; schoolbook 2.0+/-0.05; crossover 128-2048; **40 s** at 8192 | 1.594, 1.637; **2.051**; faster from 128; **5.70 s** | ✓ ✓ ✗ ✓ ✗ | Schoolbook inner loop ~85 ns per digit product; slope 2.051 is just outside our (too tight) tolerance. |

Lesson for Round 2: scale absolute predictions with the measured per-step costs of Round 1
(DP cell ~80 ns, heap operation ~1-1.5 us, flat-loop relaxation ~0.14 us).

---

## Round 2 - written 2026-11-20 18:36 (UTC+05:00), before running the Round 2 experiments

| Exp | Expected winner | Numerical prediction (tolerance) | Reasoning |
|---|---|---|---|
| B3 corridor networks (a path along a random order + V/50 short local detours; V = 250..8000) | Dijkstra | Bellman-Ford time slope **2.0 +/- 0.2** (rounds ~ V); Dijkstra slope **1.1 +/- 0.15**; BF/Dijkstra at V=8000 **>= 100x**; BF rounds at V=8000 **>= 0.5 V** | This is the landslide-corridor shape (and trap 48): the shortest-path tree is as deep as the path, so early exit no longer helps BF. The campaign already showed BF 0.605 s vs Dijkstra 0.0046 s on case 48. |
| H4c cover on dense random graphs (avg degree 6, n = 16..54) | bounded search | search nodes semi-log base **1.15-1.35** per node; bounded search at n=54 **< 60 s**; brute cover **DNF (predicted) from n = 30**; 2-approx **1.4x-1.8x** | With degree 6 the degree-1 rule rarely fires and the Buss rule needs degree > k ~ 0.6n, so real branching starts; brute force is C(n, k) with k ~ 0.6n. |
| G2b drum with non-concave prices p_j = max(1, round(10 j u)), u uniform 0.7..1.3, L = 64..4096 | DP (price) | greedy **0.97 +/- 0.02** of optimum; DP slope **2.0 +/- 0.1**; DP at 4096 **0.6 s (+/-40%)** | With noisy proportional prices the best-ratio piece (ratio ~13) usually leaves a remainder that is filled badly, costing a few percent. |
| I2b Karatsuba cutoff sweep at d = 4096 (cutoffs 4..512) | cutoff 32-128 | best cutoff **32-128**; time at the best cutoff **<= 0.85x** the time at cutoff 4 | Below ~32 digits the list slicing and three additions per level cost more than schoolbook's d^2/4 saving. |

### Outcome of Round 2 - recorded 2026-11-20 18:45 (run 18:37 - 18:43, 358 s; rows tagged "round 2" in results/results.csv)

| Exp | Prediction | Measured | | What we got wrong and why |
|---|---|---|---|---|
| B3 | BF slope 2.0+/-0.2; Dijkstra 1.1+/-0.15; BF/Dijkstra >= 100x at 8000; BF rounds >= 0.5 V | BF **2.045** [1.947, 2.144]; Dijkstra **0.975** [0.900, 1.050]; **709x** (4.42 s vs 0.0062 s); rounds = 30.8M / 16,318 arcs = **1,887 = 0.24 V** | ✓ ✓ ✓ ✗ | The local detours skip up to 5 path steps, so the hop depth of the shortest-path tree is ~V/4, not V/2. The conclusion holds: on corridor maps (landslide study, trap 48) Bellman-Ford is quadratic and Dijkstra stays linear - this resolves the Round 1 clash in favour of Dijkstra. |
| H4c | bounded search base 1.15-1.35; < 60 s at 54; brute DNF from 30; 2-approx 1.4x-1.8x | base **1.078** [1.046, 1.111] (search nodes 11 -> 257); 0.005 s at 54; brute 14.1 s at 24, DNF (predicted 909 s) at 30; 1.26x-1.60x | ✗ ✓ ✓ ~ | Branching on a maximum-degree vertex v gives the branches {v} and N(v) with |N(v)| >= 6, a branching vector (1, 6) whose base is ~1.29 **per unit of k**; with k ~ 0.6n that is ~1.16 per node, and the edge-count bound (m > k * maxdeg) prunes more. We forgot the (1, d) vector. Exponential growth is visible but mild up to n = 54. |
| G2b | greedy 0.97+/-0.02; DP slope 2.0+/-0.1; 0.6 s at 4096 | greedy **0.9975-1.0000**; DP **2.006**; **0.595 s** | ✗ ✓ ✓ | Greedy fills almost all of L with the best-ratio piece; only the remainder (< best piece length) is filled badly, so the relative loss shrinks like 1/L. It is not exactly optimal (it lost at 6 of 7 sizes), but the loss is below 0.3%. |
| I2b | best cutoff 32-128; time at best <= 0.85x time at cutoff 4 | best **64** (0.259 s; 32 and 128 within 4%); 0.39x the time at cutoff 4 | ✓ ✓ | Our cutoff of 32 is inside the flat optimum. |

---

## Round 3 (master dataset) - written 2026-11-29 23:18 (UTC+05:00), before any timed run on the master data

**Why a new round.** Rounds 1 and 2 were measured on our own Iteration 1 workbook because the master
dataset had not been released. Section 4.3 makes the master dataset the only data of Iteration 2, so
every experiment is run again on **master_release_v1** (3,622 cases, 75 groups; SHA-256 of the 20
tables in `data/MASTER_DATASET.md`), with the seed-35 samples chosen by `src/lifeline/selection.py`
(tier S starts at 1-00, tier M at 1-20, tier L at 1-40; traps 1-46, 7-47, 4-48, 2-49). It is also a
new machine: AMD Ryzen 5 5500U laptop, Windows 11, CPython 3.13.7 (`results/environment.txt`).

Honesty note: before this entry we ran the test suite (pass/fail only) and the module reports on
1-46 and 7-47 (no timing). Numbers visible there are marked **(seen)** and not scored. We also
printed instance facts without timing them (pool capacities, log lengths, alphabet sizes).

**Machine factor.** We have not timed anything on this laptop. A mobile Zen 2 core under Windows is
usually a little slower than a desktop Linux core for CPython; we assume every absolute time is
**1.3x Round 1 (tolerance -40% / +80%)** on instances of the same size.

**Deterministic predictions (no tolerance).** B1, B3, F1, F2, H4, H4c and G2b build synthetic
instances from the seed and the size only, so their operation counts must be **identical** to
Rounds 1 and 2. I2 and I2b count single-digit multiplications, which depend only on the number of
digits, so their `ops` must be identical too even though the serial digits come from other cases.

| Exp | Expected winner | Numerical prediction (tolerance) | Reasoning |
|---|---|---|---|
| A1 knapsack, pool from 1-40 (W = 8,677 at n=2048, was 8,649) | DP exact, greedy fast | DP slope **2.05 +/- 0.1**, DP at n=2048 **1.8 s**; greedy **>= 0.99** of optimum at every size | nW is within 0.3% of Round 1; pooled ordinary crates give greedy little room to lose |
| A2 exhaustive vs DP, pool from 1-00 | DP | exhaustive base **2.0 +/- 0.1**, n=24 **4.6 s** | 2^n Gray-code steps, unchanged algorithm |
| A3 dock order of trap 1-46 | merge sort | quicksort/merge time ratio at n=2000 **>= 5x** (wide: we do not know how group 1 ordered its dock); shuffled: tie **0.7x-1.4x** | Every trap-46 case must be sorted in some dock key; if it is the ratio key with few ties the ratio is far above 27x, if the dock key differs from the ratio key quicksort may not degrade |
| B1 / B3 synthetic | B1: Bellman-Ford (wall time), B3: Dijkstra | ops identical to Round 1/2; B1 BF/Dijkstra time ratio **0.5x-1.0x**; B3 BF/Dijkstra at 8000 **>= 300x** | same graphs, same code |
| B2 trap 4-48 | Dijkstra | fewest-roads/cheapest **>= 1.5x** on at least one target **(seen: the trap test passes)**, all three targets **1.1x-3x** | group 4's trap, built to the same rule |
| C1 windows, pool from 1-20 | EF / DP | slopes **1.1 +/- 0.1**; DP at n=16000 **0.11 s**; value greedy **0.50-0.85** of optimum | same algorithm; other groups' values are also loosely tied to length |
| D1 alarms, pool from 1-20 | heap | heap slope **1.07 +/- 0.1**; scan slope **1.9 +/- 0.2**; scan/heap at 16000 **20x-80x** | backlog depends on the arrival rate of each group's alarms (Round 1: 0.16n average) |
| E1 log pool from 1-40, pattern length 12 | tie | slopes **1.0 +/- 0.1**; naive/KMP time **0.6x-1.4x** | ordinary logs: first character usually mismatches |
| E2 trap 2-49 (n = 56,624, **2 symbols**), pattern length 40 | KMP | KMP comparisons **<= 2n**; naive/KMP comparisons **>= 10x** | a binary near-miss log makes the naive inner loop run long at almost every shift |
| E3 edit DP, pooled reports from 1-20 | - | slope **2.1 +/- 0.1**; m=2048 **1.0 s** | m^2 cells, memory-bound growth as in Round 1 |
| E4 Huffman, pool from 1-40 | Huffman | **0.75-0.90** of 6-bit | mixed scenarios |
| E5 per scenario | Huffman | trap 2-49 (2 symbols) **exactly 1/6 = 0.1667**; outbreak 4-17, 2-35 **<= 0.85**; 7-47 (30 symbols) **<= 0.80**; coastal 1-14 **0.75-0.90** | two symbols always get one bit each; Huffman on 38 near-uniform symbols is ~5.3/6 = 0.88 |
| F1 / F2 synthetic | tie | ops identical to Round 1; Kruskal/Prim time ratio **0.8x-1.25x** | same graphs |
| G1 chain, pool from 1-40 | DP | slope **2.95 +/- 0.1**; n=512 **4.6 s**; left-to-right **5x-50x** the optimum | dims of other groups have a different range |
| G2 drum, pool from 7-47 (L = 1,699 in that case) | DP | DP slope **2.05 +/- 0.1**, L=4096 **0.75 s**; greedy **>= 0.95** of optimum | (seen: greedy equal to the DP on 1-46 and 7-47) |
| G2b noisy prices (synthetic) | DP | ops identical to Round 2; greedy 0.9975-1.0 again | same instances |
| H1 SAT, cases 1-07, 2-15, 3-02, 3-22, 2-28, 4-43 (7..41 switches) | DPLL | DPLL **< 100** nodes on every case; brute finishes up to 29 switches, **DNF at 41** | planted-satisfiable rules |
| H1b DPLL on the 54 test-set cases | - | max search nodes **< 200** | as Round 1 |
| H2 subset sum, pool from 1-00 | DP | brute base **1.3-1.7**; DP slope **2.0 +/- 0.1**; n=800 **4.4 s** | |
| H3 tours, pool from 1-00 | Held-Karp exact | HK base **2.3 +/- 0.2**, n=16 **0.65 s**; NN+2-opt **<= 1.10** of optimum | |
| H3c NN vs NN+2-opt, pool from 1-40 | NN+2-opt (length) | 2-opt shortens NN by **5%-20%** | |
| H4 / H4c random graphs | bounded search | ops identical to Rounds 1/2 | same graphs |
| H4b real sensor graphs 1-34, 2-41, 7-45, 4-48 | bounded search | **<= 50** search nodes each | other groups' planted covers may not be removed by the rules alone as ours were |
| I1 closest pair, pool from 1-00 | D&C | brute/D&C at 3900 **20x-50x** | |
| I2 / I2b serials from 1-00 | Karatsuba | ops identical to Round 1/2; schoolbook at 8192 **7.4 s**; best cutoff 32-128 | |

### Outcome of Round 3 - recorded 2026-11-30 (run 2026-11-29 23:18:28 - 2026-11-30 00:31:45, 4,347 s of experiments; results/results.csv)

Score in short: every **operation-count** and **solution-quality** prediction that rested on the
algorithm was right (one exception: Karatsuba). The **absolute times** were wrong more often than in
Round 1, for a reason we did not foresee (the measurement clash below). Two data predictions were wrong
because other groups built their traps differently from us. ✓ = inside the tolerance, ✗ = outside,
~ = borderline.

**Measurement clash (we keep the data and say so).** The machine factor was not a constant 1.3x.
Experiments whose instances are identical to Rounds 1-2 make this measurable: B1, B3, F1, F2, H4, H4c,
G2b, I2 and G1 did **exactly** the same operations as before, yet the time ratio to Round 1 went from
about 1.5x in short runs (B1, early in the run) to 2x-5x in F1/F2/G2b and up to 6.2x (G1 at n = 512:
22,369,536 split evaluations in both rounds, 3.55 s then, 21.9 s now) and 8.8x (B3 Bellman-Ford at
V = 8000). Within one size the five repetitions agree (IQR mostly < 20%), so the slowdown lasted for
whole measurements: a mobile CPU that boosts above its 2.1 GHz base only for short bursts, on the
"Balanced" power plan, possibly with other programs active. Consequences: (1) growth claims are based on
the **operation-count fits**, which do not depend on the clock (all `ops` slopes in `results/tables/fits.md`
match theory); (2) time comparisons at one size are trusted only when the primary and baseline differ
by much more than 2x; (3) three conclusions flipped and are **not** used: B1 Dijkstra now 1.34x faster
than Bellman-Ford (Round 1: 0.72x), F1 Kruskal 1.38x faster than Prim and F2 Prim 2.66x faster than
Kruskal (Round 1: tie within 6%). The group decided not to spend another 75 minutes re-running; a re-run
on a desktop or on the "Best performance" plan is the fix.

| Exp | Prediction | Measured | | What we got wrong and why |
|---|---|---|---|---|
| ops of B1, B3, F1, F2, H4, H4c, G2b, I2 schoolbook | identical to Rounds 1-2 | identical, every size | ✓ | deterministic instances |
| ops of I2 / I2b Karatsuba | identical | differ by up to 3.9% (e.g. 6,399,136 vs 6,406,476 at d = 8192) | ✗ | Karatsuba's work depends on the digits, not only on their number: a carry in a0 + a1 makes a sub-product one digit longer, and `_sub` strips leading zeros. Schoolbook really is length-only. |
| A1 | DP slope 2.05+/-0.1, 1.8 s at 2048; greedy >= 0.99 | time slope **1.849** (ops slope **2.020**), 2.25 s; greedy 0.9915-1.0000 | ✗ ✓ ✓ | time slope low because the small sizes ran at a worse per-cell cost (214 ns at n = 32 vs 127 ns at 2048: Python overhead per row dominates small tables); the cell count grows exactly as predicted |
| A2 | base 2.0+/-0.1; 4.6 s at 24 | base 1.980; 7.4 s | ✓ ✓ | |
| A3 | quicksort/merge >= 5x on dock order; shuffled 0.7-1.4x | **3.63x**, recursion depth only 104; shuffled 1.26x | ✗ ✓ | Group 1 ordered trap 1-46 by **weight, expiry and serial** (each 100% sorted) but not by value/weight (97% sorted, many ties). A3 sorts by ratio, the greedy's key, so the trap only half-bites. On our own 35-46 it was 27x. The trap is specific to the sort key. |
| B1 | ops identical; BF/Dijkstra 0.5x-1.0x | ops identical; **1.34x (Dijkstra faster)** | ✓ ✗ | measurement clash above; not used |
| B2 | >= 1.5x on one target (seen); all 1.1x-3x | 3.17x, 1.13x, 1.13x | - ✗ | target 258 (3.17x) slightly above 3x. Group 4's trap concentrates on the target with a three-road shortcut; the other targets are far down a corridor where fewest roads costs only 13% more |
| B3 | BF/Dijkstra >= 300x at 8000 | 758x (ops identical) | ✓ | |
| C1 | slopes 1.1+/-0.1; DP 0.11 s at 16000; greedy 0.50-0.85 | 1.100 / 1.121; 0.140 s; 0.61-0.92 | ✓ ✓ ~ | greedy is 0.92 at small pools and falls to 0.61 at 16000 |
| D1 | heap slope 1.07+/-0.1; scan 1.9+/-0.2; ratio 20x-80x | heap **1.252** (ops 1.161); scan 2.020; **42.3x** | ✗ ✓ ✓ | the heap's ops slope is 1.16 (log n per operation with a backlog up to 0.33n); the extra time slope is the clash |
| E1 | slopes 1.0+/-0.1; naive/KMP 0.6-1.4x | 0.977 / 0.998; 1.09x | ✓ ✓ | |
| E2 | KMP <= 2n; naive/KMP comparisons >= 10x | 84,975 <= 113,248; **13.7x** comparisons, 11.1x time | ✓ ✓ | binary near-miss log (2-49) |
| E3 | slope 2.1+/-0.1; 1.0 s at 2048 | 2.056; 1.47 s | ✓ ✓ | |
| E4 | 0.75-0.90 of 6-bit | 0.776-0.823 | ✓ | |
| E5 | 2-49 exactly 0.1667; 4-17, 2-35 <= 0.85; 7-47 <= 0.80; 1-14 0.75-0.90 | 0.1667; 0.607, 0.719; 0.666; 0.763 | ✓ ✓ ✓ ✓ | |
| F1 / F2 | ops identical; Kruskal/Prim 0.8-1.25x | ops identical; F1 0.72x, **F2 2.66x** | ✓ ✗ | measurement clash above; not used |
| G1 | slope 2.95+/-0.1; 4.6 s at 512; left-to-right 5x-50x | time 3.251 (ops **3.001**); **21.9 s**; left-to-right **1.33x-2.0x** | ✗ ✗ ✗ | time: clash above. Quality: left-to-right costs d0 x (sum of d_i x d_(i+1)), and the 1-40 pool starts with d0 = 4, almost the smallest dimension (min 2), so keeping d0 as the outer dimension is nearly optimal (1.33x); at n = 512 the pool contains a 2 (position 317), which the DP exploits, giving 2.0x. Our own 35-40 chain starts with d0 = 29, hence 14.5x there. The DP still finds the optimum; the baseline's loss depends on the data. |
| G2 | DP slope 2.05+/-0.1; 0.75 s; greedy >= 0.95 | 1.963; 1.20 s; 1.000 | ✓ ✓ ✓ | (greedy seen equal on 1-46/7-47) |
| G2b | ops identical, greedy 0.9975-1.0 | identical; 0.9975-1.0000 | ✓ ✓ | |
| H1 | DPLL < 100 nodes; brute finishes to 29; DNF at 41 | max 13 nodes; **brute DNF at 29** (> 300 s); DNF at 41 | ✓ ✗ ✓ | brute force stops at the first satisfying assignment; for our 35-40 that came after 15.0M of 537M assignments, for 2-28 none was reached in 300 s, so its satisfying assignments must lie late in the counting order (we did not measure where) |
| H1b | max nodes < 200 | max 58 (7-25) | ✓ | |
| H2 | brute base 1.3-1.7; DP slope 2.0+/-0.1; 4.4 s at 800 | 1.374; ops 1.986; **13.7 s** | ✓ ✓ ✗ | 81.1M cells (Round 1: 82.9M), so the time is the clash, not the data |
| H3 | HK base 2.3+/-0.2, 0.65 s at 16; NN+2-opt <= 1.10 | 2.163; 0.95 s; max 1.011 | ✓ ✓ ✓ | |
| H3c | 2-opt shortens NN by 5%-20% | 8.1%-14.5% | ✓ | |
| H4b | <= 50 search nodes | **1 node each** | ✓ | other groups' planted covers are also fully removed by the reduction rules |
| I1 | brute/D&C 20x-50x at 3900 | **13.7x** | ✗ | D&C did fewer operations as predicted (ops slope 1.19 vs 2.00), but its time slope 1.31 is inflated by the clash |
| I2 | schoolbook 7.4 s at 8192; best cutoff 32-128 | 9.6 s; best cutoff **32** (0.50 s; 64 is 1.48x slower) | ✓ ✓ | |

Lessons: (1) measure on a machine whose clock is stable, or interleave a fixed calibration workload with
every measurement and reject runs taken during a slowdown; (2) do not generalise a baseline's loss from
our own data: other groups' traps and dimension ranges changed A3 and G1 by an order of magnitude.

**Harness bug found in this round (fixed, documented).** The first run recorded DPLL on 2-41 (H1b) as
DNF "not started: predicted 191,778 s". The skip-if-predicted-over-300-s rule extrapolated from the two
previous H1b rows, which are unrelated cases (H1b visits cases in master order, not by size). H1b now
runs with prediction switched off (the 300 s deadline still applies) and the 54 H1b rows were measured
again and replaced in results.csv (2-41: 16 search nodes, 0.012 s). No other experiment is affected:
everywhere else the sizes increase.
