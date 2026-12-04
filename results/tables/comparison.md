# Primary vs baseline on identical inputs

| experiment | instance | primary | baseline | largest_common_size | primary_time_s | baseline_time_s | baseline_over_primary | primary_faster_from | primary_note | baseline_note |
|---|---|---|---|---|---|---|---|---|---|---|
| A1_knapsack_scaling | pool@1-40 | knapsack-dp | greedy-ratio | 2048 | 2.252 | 0.01531 | 0.01x | never in range | value=78602 | value=78602, 1.0000 of optimum |
| A2_knapsack_exact | pool@1-00 | knapsack-dp | exhaustive | 24 | 0.0003022 | 7.406 | 24507.51x | 8 | value=892 | value=892 |
| A3_sort_dock_order | 1-46 dock-order | merge-sort | quicksort-first-pivot | 2000 | 0.005607 | 0.02038 | 3.63x | 125 | counts comparisons=15386,moves=22000 | counts comparisons=75179,max_stack_depth=104,moves=11482 |
| A3_sort_dock_order | 1-46 shuffled | merge-sort | quicksort-first-pivot | 2000 | 0.007006 | 0.0088 | 1.26x | 250 | counts comparisons=19414,moves=22000 | counts comparisons=26495,max_stack_depth=25,moves=26234 |
| B1_route_scaling | synthetic | dijkstra-heap | bellman-ford | 16000 | 0.121 | 0.1625 | 1.34x | 8000 | counts edges_examined=63998,heap_comparisons=483721,heap_moves=294973,max_queue=8559,nodes_visited=16000,queue_ops=40686,relaxations=31999 | agrees with Dijkstra: True |
| B3_route_corridor | corridor | dijkstra-heap | bellman-ford | 8000 | 0.05121 | 38.8 | 757.70x | 250 | counts edges_examined=16318,heap_comparisons=1030,heap_moves=17155,max_queue=5,nodes_visited=8000,queue_ops=16080,relaxations=8159 | agrees with Dijkstra: True |
| G2b_drum_noisy | noisy proportional | drum-dp | drum-greedy | 4096 | 2.416 | 0.06053 | 0.03x | never in range | price=53248 | price=53245, 0.9999 of optimum |
| H4c_cover_dense | random deg 6 | bounded-search | brute-cover | 24 | 0.002421 | 46.17 | 19071.25x | 16 | cover=14 | cover=14 |
| C1_windows_scaling | pool@1-20 | weighted-dp | greedy-value | 16000 | 0.1398 | 0.1541 | 1.10x | 1000 | value=49016 | value=29870, 0.6094 of optimum |
| C2_windows_exact | pool@1-00 | weighted-dp | exhaustive | 30 | 0.0001697 | 0.3058 | 1802.28x | 8 | value=607 | value=607 |
| D1_queue_scaling | pool@1-20 | binary-heap | linear-scan | 16000 | 0.2071 | 8.756 | 42.27x | 500 | max_backlog=5334 | max_backlog=5334 |
| E1_search_scaling | pool@1-40 | kmp | naive | 400000 | 0.1062 | 0.1158 | 1.09x | 25000 | occurrences=1 | occurrences=1 |
| E2_search_trap49 | 2-49 | kmp | naive | 56624 | 0.01949 | 0.2162 | 11.09x | 3539 | occurrences=0 | occurrences=0 |
| E4_huffman_scaling | pool@1-40 | huffman | fixed-6bit | 400000 | 0.0815 | 0.008651 | 0.11x | never in range | bits=1933813, 0.8058 of 6-bit | bits=2400000 |
| F1_mst_scaling | synthetic | kruskal-uf | prim-heap | 16000 | 0.442 | 0.6118 | 1.38x | 500 | cost=465488 | cost=465488, equal to Kruskal: True |
| F2_mst_dense | synthetic dense | kruskal-uf | prim-heap | 800 | 5.637 | 2.119 | 0.38x | 200 | cost=819 | cost=819 |
| G1_chain_scaling | pool@1-40 | chain-dp | left-to-right | 512 | 21.93 | 0.001465 | 0.00x | never in range | cost=2801000 | cost=5603064, 2.000x optimum |
| G2_drum_scaling | pool@7-47 | drum-dp | drum-greedy | 4096 | 1.203 | 0.03047 | 0.03x | never in range | price=4096 | price=4096, 1.0000 of optimum |
| H1_sat | 1-07 | dpll | brute-sat | 7 | 0.0004426 | 0.000371 | 0.84x | never in range | satisfiable=True, ratio=2.86 | satisfiable=True |
| H1_sat | 2-15 | dpll | brute-sat | 10 | 0.0008338 | 0.0003724 | 0.45x | never in range | satisfiable=True, ratio=3.00 | satisfiable=True |
| H1_sat | 3-02 | dpll | brute-sat | 14 | 0.0009222 | 0.0005151 | 0.56x | never in range | satisfiable=True, ratio=2.29 | satisfiable=True |
| H1_sat | 3-22 | dpll | brute-sat | 20 | 0.002163 | 0.01348 | 6.23x | 20 | satisfiable=True, ratio=2.80 | satisfiable=True |
| H2_subset_exact | pool@1-00 | subset-dp | brute-subset | 24 | 0.01658 | 0.07042 | 4.25x | 24 | found=True | found=True |
| H3_tour_exact | pool@1-00 | held-karp | brute-tour | 10 | 0.006848 | 3.427 | 500.45x | 6 | length=5050 | length=5050 |
| H3c_tour_heuristic | pool@1-40 | nn+2opt | nearest-neighbour | 2000 | 21.12 | 0.6538 | 0.03x | never in range | length=117198, 0.8736 of plain NN | length=134156 |
| H4_cover_random | random deg 3 | bounded-search | brute-cover | 20 | 0.0002469 | 0.7824 | 3168.87x | 10 | cover=10 | cover=10 |
| I1_closest_scaling | pool@1-00 | closest-dc | closest-brute | 3900 | 0.1849 | 2.542 | 13.74x | 125 | d2=1 | d2=1 |
| I2_multiply_scaling | serials | karatsuba | schoolbook | 8192 | 2.084 | 9.642 | 4.63x | 128 | digits=16384 | digits=16384 |
