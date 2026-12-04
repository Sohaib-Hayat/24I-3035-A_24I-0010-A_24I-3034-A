# Primary vs baseline on identical inputs

| experiment | instance | primary | baseline | largest_common_size | primary_time_s | baseline_time_s | baseline_over_primary | primary_faster_from | primary_note | baseline_note |
|---|---|---|---|---|---|---|---|---|---|---|
| A1_knapsack_scaling | pool@35-40 | knapsack-dp | greedy-ratio | 2048 | 1.372 | 0.01002 | 0.01x | never in range | round 1; value=53436 | round 1; value=53436, 1.0000 of optimum |
| A2_knapsack_exact | pool@35-00 | knapsack-dp | exhaustive | 24 | 0.0002493 | 3.562 | 14286.99x | 8 | round 1; value=581 | round 1; value=581 |
| A3_sort_dock_order | dock-order | merge-sort | quicksort-first-pivot | 2000 | 0.003893 | 0.1062 | 27.28x | 125 | round 1 | round 1 |
| A3_sort_dock_order | shuffled | merge-sort | quicksort-first-pivot | 2000 | 0.005186 | 0.00519 | 1.00x | 250 | round 1 | round 1 |
| B1_route_scaling | synthetic | dijkstra-heap | bellman-ford | 16000 | 0.1098 | 0.07877 | 0.72x | 8000 | round 1 | round 1; agrees with Dijkstra: True |
| B3_route_corridor | corridor | dijkstra-heap | bellman-ford | 8000 | 0.00623 | 4.421 | 709.51x | 250 | round 2 | round 2; agrees with Dijkstra: True |
| G2b_drum_noisy | noisy proportional | drum-dp | drum-greedy | 4096 | 0.5954 | 0.01182 | 0.02x | never in range | round 2; price=53248 | round 2; price=53245, 0.9999 of optimum |
| H4c_cover_dense | random deg 6 | bounded-search | brute-cover | 24 | 0.0008396 | 14.12 | 16817.02x | 16 | round 2; cover=14 | round 2; cover=14 |
| C1_windows_scaling | pool@35-20 | weighted-dp | greedy-value | 16000 | 0.08715 | 0.08898 | 1.02x | 250 | round 1; value=28400 | round 1; value=17885, 0.6298 of optimum |
| C2_windows_exact | pool@35-00 | weighted-dp | exhaustive | 30 | 0.0001049 | 0.2554 | 2433.58x | 8 | round 1; value=790 | round 1; value=790 |
| D1_queue_scaling | pool@35-20 | binary-heap | linear-scan | 16000 | 0.06585 | 2.765 | 41.99x | 500 | round 1; max_backlog=4970 | round 1; max_backlog=4970 |
| E1_search_scaling | pool@35-40 | kmp | naive | 400000 | 0.06891 | 0.06061 | 0.88x | 12500 | round 1; occurrences=1 | round 1; occurrences=1 |
| E2_search_trap49 | 35-49 | kmp | naive | 71254 | 0.01048 | 0.2449 | 23.36x | 4453 | round 1; occurrences=0 | round 1; occurrences=0 |
| E4_huffman_scaling | pool@35-40 | huffman | fixed-6bit | 400000 | 0.02396 | 0.00595 | 0.25x | never in range | round 1; bits=2033943, 0.8475 of 6-bit | round 1; bits=2400000 |
| F1_mst_scaling | synthetic | kruskal-uf | prim-heap | 16000 | 0.1938 | 0.2027 | 1.05x | 2000 | round 1; cost=465488 | round 1; cost=465488, equal to Kruskal: True |
| F2_mst_dense | synthetic dense | kruskal-uf | prim-heap | 800 | 1.202 | 1.28 | 1.06x | 50 | round 1; cost=819 | round 1; cost=819 |
| G1_chain_scaling | pool@35-40 | chain-dp | left-to-right | 512 | 3.548 | 0.00034 | 0.00x | never in range | round 1; cost=2604234 | round 1; cost=37684166, 14.470x optimum |
| G2_drum_scaling | pool@35-49 | drum-dp | drum-greedy | 4096 | 0.5679 | 0.01129 | 0.02x | never in range | round 1; price=4096 | round 1; price=4096, 1.0000 of optimum |
| H1_sat | 35-00 | dpll | brute-sat | 7 | 0.0004072 | 0.0003935 | 0.97x | never in range | round 1; satisfiable=True, ratio=5.57 | round 1; satisfiable=True |
| H1_sat | 35-06 | dpll | brute-sat | 10 | 0.0005142 | 0.0008559 | 1.66x | 10 | round 1; satisfiable=True, ratio=5.90 | round 1; satisfiable=True |
| H1_sat | 35-07 | dpll | brute-sat | 14 | 0.000508 | 0.001405 | 2.77x | 14 | round 1; satisfiable=True, ratio=4.00 | round 1; satisfiable=True |
| H1_sat | 35-27 | dpll | brute-sat | 20 | 0.001348 | 0.01915 | 14.21x | 20 | round 1; satisfiable=True, ratio=4.35 | round 1; satisfiable=True |
| H1_sat | 35-40 | dpll | brute-sat | 29 | 0.001774 | 51.51 | 29034.52x | 29 | round 1; satisfiable=True, ratio=2.97 | round 1; satisfiable=True |
| H2_subset_exact | pool@35-00 | subset-dp | brute-subset | 24 | 0.004572 | 0.02233 | 4.88x | 24 | round 1; found=True | round 1; found=True |
| H3_tour_exact | pool@35-00 | held-karp | brute-tour | 10 | 0.00278 | 0.8481 | 305.11x | 6 | round 1; length=4846 | round 1; length=4846 |
| H3c_tour_heuristic | pool@35-40 | nn+2opt | nearest-neighbour | 2000 | 6.24 | 0.4416 | 0.07x | never in range | round 1; length=109078, 0.8580 of plain NN | round 1; length=127128 |
| H4_cover_random | random deg 3 | bounded-search | brute-cover | 28 | 0.0001716 | 66.72 | 388734.56x | 10 | round 1; cover=13 | round 1; cover=13 |
| I1_closest_scaling | pool@35-00 | closest-dc | closest-brute | 3900 | 0.03666 | 1.208 | 32.95x | 125 | round 1; d2=1 | round 1; d2=1 |
| I2_multiply_scaling | serials | karatsuba | schoolbook | 8192 | 0.7956 | 5.7 | 7.16x | 128 | round 1; digits=16384 | round 1; digits=16384 |
