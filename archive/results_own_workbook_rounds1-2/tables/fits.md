# Growth fits (time and operation counts)

| experiment | algorithm | instance | model | sizes | size_min | size_max | theory | time_estimate | time_ci | time_r2 | llo_pred_s | llo_meas_s | llo_rel_err | ops_estimate | ops_ci | ops_r2 | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1_knapsack_scaling | knapsack-dp | all | log-log (power) | 7 | 32 | 2048 | O(nW), W~n -> 2 | slope 2.059 | [2.015, 2.103] | 0.9997 | 1.362 | 1.372 | 0.7% | slope 2.006 | [1.993, 2.019] | 1.0000 | yes |
| A1_knapsack_scaling | greedy-ratio | all | log-log (power) | 7 | 32 | 2048 | O(n log n) -> ~1.1 | slope 1.196 | [1.056, 1.335] | 0.9898 | 0.005769 | 0.01002 | 42.5% | slope 1.198 | [1.170, 1.226] | 0.9996 | yes |
| A2_knapsack_exact | exhaustive | all | semi-log (exponential) | 6 | 8 | 24 | O(2^n) -> base 2 | base 1.984 | [1.941, 2.028] | 0.9995 | 2.74 | 3.562 | 23.1% | base 2.000 | [2.000, 2.000] | 1.0000 | yes |
| A2_knapsack_exact | knapsack-dp | all | log-log (power) | 6 | 8 | 24 |  | slope 1.691 | [1.021, 2.362] | 0.9247 | 0.0001299 | 0.0002493 | 47.9% | slope 2.161 | [1.987, 2.334] | 0.9967 | yes |
| A3_sort_dock_order | merge-sort | dock-order | log-log (power) | 5 | 125 | 2000 | O(n log n) -> ~1.1 | slope 1.025 | [0.735, 1.314] | 0.9769 | 0.003226 | 0.003893 | 17.1% | slope 1.153 | [1.130, 1.176] | 0.9999 | yes |
| A3_sort_dock_order | merge-sort | shuffled | log-log (power) | 5 | 125 | 2000 | O(n log n) -> ~1.1 | slope 1.047 | [0.823, 1.271] | 0.9866 | 0.004269 | 0.005186 | 17.7% | slope 1.175 | [1.153, 1.197] | 0.9999 | yes |
| A3_sort_dock_order | quicksort-first-pivot | dock-order | log-log (power) | 5 | 125 | 2000 | dock order O(n^2) -> 2 | slope 1.795 | [1.338, 2.251] | 0.9812 | 0.05487 | 0.1062 | 48.3% | slope 1.872 | [1.614, 2.130] | 0.9944 | yes |
| A3_sort_dock_order | quicksort-first-pivot | shuffled | log-log (power) | 5 | 125 | 2000 | dock order O(n^2) -> 2 | slope 1.157 | [1.107, 1.208] | 0.9994 | 0.005079 | 0.00519 | 2.1% | slope 1.229 | [1.106, 1.353] | 0.9970 | yes |
| B1_route_scaling | dijkstra-heap | all | log-log (power) | 7 | 250 | 16000 | O((V+E) log V) -> ~1.1 | slope 1.177 | [1.025, 1.329] | 0.9876 | 0.08437 | 0.1098 | 23.2% | slope 1.002 | [0.998, 1.005] | 1.0000 | yes |
| B1_route_scaling | bellman-ford | all | log-log (power) | 7 | 250 | 16000 | O(VE) worst; rounds*E | slope 1.201 | [1.140, 1.263] | 0.9980 | 0.08074 | 0.07877 | 2.5% | slope 1.183 | [1.151, 1.215] | 0.9995 | yes |
| B1_route_scaling | bfs | all | log-log (power) | 7 | 250 | 16000 | O(V+E) -> 1 | slope 1.053 | [0.920, 1.185] | 0.9882 | 0.009852 | 0.01074 | 8.3% | slope 1.000 | [1.000, 1.001] | 1.0000 | yes |
| B3_route_corridor | dijkstra-heap | all | log-log (power) | 6 | 250 | 8000 | O((V+E) log V) -> ~1.1 | slope 0.975 | [0.900, 1.050] | 0.9969 | 0.006745 | 0.00623 | 8.3% | slope 1.001 | [0.999, 1.002] | 1.0000 | yes |
| B3_route_corridor | bellman-ford | all | log-log (power) | 6 | 250 | 8000 | rounds ~ V: O(VE) -> 2 | slope 2.045 | [1.947, 2.144] | 0.9988 | 5.142 | 4.421 | 16.3% | slope 1.993 | [1.968, 2.018] | 0.9999 | yes |
| C1_windows_scaling | earliest-finish | all | log-log (power) | 8 | 125 | 16000 | O(n log n) -> ~1.1 | slope 1.127 | [1.070, 1.183] | 0.9975 | 0.06377 | 0.08633 | 26.1% | slope 1.129 | [1.112, 1.145] | 0.9998 | yes |
| C1_windows_scaling | weighted-dp | all | log-log (power) | 8 | 125 | 16000 | O(n log n) -> ~1.1 | slope 1.110 | [1.005, 1.216] | 0.9910 | 0.09619 | 0.08715 | 10.4% | slope 1.146 | [1.132, 1.159] | 0.9999 | yes |
| C1_windows_scaling | greedy-value | all | log-log (power) | 8 | 125 | 16000 | O(n log n + nk) | slope 1.120 | [1.079, 1.162] | 0.9986 | 0.09064 | 0.08898 | 1.9% | slope 1.145 | [1.130, 1.161] | 0.9998 | yes |
| C2_windows_exact | exhaustive | all | semi-log (exponential) | 7 | 8 | 30 | O(2^n) worst | base 1.443 | [1.381, 1.508] | 0.9891 | 0.7438 | 0.2554 | 191.3% | base 1.481 | [1.416, 1.549] | 0.9902 | yes |
| C2_windows_exact | weighted-dp | all | log-log (power) | 7 | 8 | 30 |  | slope 0.633 | [0.506, 0.761] | 0.9701 | 9.161e-05 | 0.0001049 | 12.7% | slope 1.323 | [1.249, 1.397] | 0.9976 | yes |
| D1_queue_scaling | binary-heap | all | log-log (power) | 6 | 500 | 16000 | O(n log n) -> ~1.1 | slope 1.074 | [0.957, 1.191] | 0.9939 | 0.06855 | 0.06585 | 4.1% | slope 1.178 | [1.144, 1.211] | 0.9996 | yes |
| D1_queue_scaling | linear-scan | all | log-log (power) | 6 | 500 | 16000 | O(n * backlog) -> 2 | slope 1.967 | [1.886, 2.047] | 0.9991 | 2.78 | 2.765 | 0.5% | slope 1.942 | [1.893, 1.991] | 0.9997 | yes |
| E1_search_scaling | kmp | all | log-log (power) | 6 | 12500 | 400000 | O(n+m) -> 1 | slope 1.029 | [0.873, 1.186] | 0.9881 | 0.048 | 0.06891 | 30.3% | slope 0.972 | [0.963, 0.982] | 0.9999 | yes |
| E1_search_scaling | naive | all | log-log (power) | 6 | 12500 | 400000 | O(nm) worst, ~n typical | slope 1.043 | [0.979, 1.107] | 0.9980 | 0.05879 | 0.06061 | 3.0% | slope 0.971 | [0.961, 0.981] | 0.9999 | yes |
| E2_search_trap49 | kmp | all | log-log (power) | 5 | 4453 | 71254 | O(n+m) -> 1 | slope 0.860 | [0.473, 1.247] | 0.9435 | 0.0112 | 0.01048 | 6.8% | slope 0.999 | [0.998, 1.000] | 1.0000 | yes |
| E2_search_trap49 | naive | all | log-log (power) | 5 | 4453 | 71254 | O(nm), m fixed -> 1 | slope 1.074 | [0.902, 1.246] | 0.9925 | 0.1798 | 0.2449 | 26.6% | slope 1.004 | [0.997, 1.011] | 1.0000 | yes |
| E3_edit_scaling | edit-dp | all | log-log (power) | 6 | 64 | 2048 | O(m^2) -> 2 | slope 2.124 | [2.006, 2.242] | 0.9984 | 0.6883 | 0.7673 | 10.3% | slope 2.000 | [2.000, 2.000] | 1.0000 | yes |
| E4_huffman_scaling | huffman | all | log-log (power) | 6 | 12500 | 400000 | O(n + k log k) -> 1 | slope 0.960 | [0.895, 1.026] | 0.9976 | 0.02217 | 0.02396 | 7.4% | slope 0.989 | [0.982, 0.996] | 1.0000 | yes |
| E4_huffman_scaling | fixed-6bit | all | log-log (power) | 6 | 12500 | 400000 | O(n) -> 1 | slope 0.955 | [0.831, 1.078] | 0.9914 | 0.005714 | 0.00595 | 4.0% | slope 1.000 | [1.000, 1.000] | 1.0000 | yes |
| F1_mst_scaling | kruskal-uf | all | log-log (power) | 7 | 250 | 16000 | O(E log E) -> ~1.1 | slope 1.106 | [1.097, 1.115] | 0.9999 | 0.1885 | 0.1938 | 2.8% | slope 1.112 | [1.099, 1.125] | 0.9999 | yes |
| F1_mst_scaling | prim-heap | all | log-log (power) | 7 | 250 | 16000 | O(E log V) -> ~1.1 | slope 1.140 | [1.035, 1.244] | 0.9937 | 0.2264 | 0.2027 | 11.7% | slope 1.131 | [1.118, 1.145] | 0.9999 | yes |
| F2_mst_dense | kruskal-uf | all | log-log (power) | 5 | 50 | 800 | E~V^2: O(V^2 log V) -> ~2.2 | slope 2.197 | [2.055, 2.339] | 0.9988 | 0.9219 | 1.202 | 23.3% | slope 2.189 | [2.184, 2.195] | 1.0000 | yes |
| F2_mst_dense | prim-heap | all | log-log (power) | 5 | 50 | 800 | E~V^2: O(V^2 log V) -> ~2.2 | slope 2.161 | [1.892, 2.430] | 0.9954 | 1.284 | 1.28 | 0.3% | slope 2.184 | [2.165, 2.203] | 1.0000 | yes |
| G1_chain_scaling | chain-dp | all | log-log (power) | 6 | 16 | 512 | O(n^3) -> 3 | slope 2.936 | [2.744, 3.128] | 0.9978 | 2.34 | 3.548 | 34.1% | slope 3.001 | [3.000, 3.002] | 1.0000 | yes |
| G1_chain_scaling | left-to-right | all | log-log (power) | 6 | 16 | 512 | O(n) -> 1 | slope 0.797 | [0.633, 0.960] | 0.9786 | 0.000326 | 0.00034 | 4.1% | slope 1.017 | [1.006, 1.028] | 0.9999 | yes |
| G2_drum_scaling | drum-dp | all | log-log (power) | 7 | 64 | 4096 | O(L^2) -> 2 | slope 2.065 | [1.933, 2.197] | 0.9969 | 0.5808 | 0.5679 | 2.3% | slope 1.997 | [1.995, 1.999] | 1.0000 | yes |
| G2_drum_scaling | drum-greedy | all | log-log (power) | 7 | 64 | 4096 | O(L log L) -> ~1.1 | slope 1.213 | [1.070, 1.357] | 0.9895 | 0.01514 | 0.01129 | 34.1% | slope 0.000 | [0.000, 0.000] | 1.0000 | yes |
| G2b_drum_noisy | drum-dp | all | log-log (power) | 7 | 64 | 4096 | O(L^2) -> 2 | slope 2.006 | [1.852, 2.160] | 0.9956 | 0.536 | 0.5954 | 10.0% | slope 1.997 | [1.995, 1.999] | 1.0000 | yes |
| G2b_drum_noisy | drum-greedy | all | log-log (power) | 7 | 64 | 4096 | O(L log L) -> ~1.1 | slope 1.177 | [1.004, 1.350] | 0.9840 | 0.01865 | 0.01182 | 57.8% | slope 0.996 | [0.443, 1.549] | 0.8108 | yes |
| H1_sat | dpll | all | log-log (power) | 6 | 7 | 41 | exponential worst | slope 1.186 | [0.733, 1.638] | 0.9296 | 0.00247 | 0.002993 | 17.5% | slope 0.665 | [-0.050, 1.380] | 0.6247 | yes |
| H1_sat | brute-sat | all | semi-log (exponential) | 5 | 7 | 29 | O(2^n m) worst | base 1.695 | [1.257, 2.287] | 0.9130 | 0.1979 | 51.51 | 99.6% | base 1.711 | [1.339, 2.187] | 0.9418 | yes |
| H2_subset_exact | brute-subset | all | semi-log (exponential) | 6 | 8 | 24 | O(2^n) worst | base 1.453 | [1.232, 1.714] | 0.9078 | 0.001913 | 0.02233 | 91.4% | base 1.445 | [1.241, 1.684] | 0.9184 | yes |
| H2_subset_exact | subset-dp | all | log-log (power) | 6 | 8 | 24 | O(nT) | slope 2.126 | [1.874, 2.379] | 0.9927 | 0.003904 | 0.004572 | 14.6% | slope 2.091 | [1.854, 2.329] | 0.9934 | yes |
| H2_subset_scaling | subset-dp | all | log-log (power) | 6 | 25 | 800 | O(nT), T~n -> 2 | slope 2.012 | [1.874, 2.149] | 0.9976 | 3.463 | 3.365 | 2.9% | slope 2.045 | [1.961, 2.128] | 0.9991 | yes |
| H3_tour_exact | held-karp | all | semi-log (exponential) | 6 | 6 | 16 | O(n^2 2^n) | base 2.315 | [2.200, 2.437] | 0.9981 | 0.4417 | 0.491 | 10.0% | base 2.518 | [2.383, 2.660] | 0.9982 | yes |
| H3_tour_exact | nn+2opt | all | log-log (power) | 6 | 6 | 16 | O(n^2) per pass | slope 1.781 | [1.237, 2.325] | 0.9538 | 0.0002358 | 0.0001735 | 35.9% | slope 2.960 | [2.050, 3.871] | 0.9532 | yes |
| H3_tour_exact | brute-tour | all | semi-log (exponential) | 3 | 6 | 10 | O(n!) | base 7.822 | [2.095, 29.203] | 0.9975 |  |  |  | base 7.416 | [2.760, 19.927] | 0.9985 | no (fewer than 5 sizes) |
| H3c_tour_heuristic | nearest-neighbour | all | log-log (power) | 6 | 62 | 2000 | O(n^2) -> 2 | slope 1.971 | [1.888, 2.053] | 0.9991 | 0.3706 | 0.4416 | 16.1% | slope 2.004 | [2.001, 2.007] | 1.0000 | yes |
| H3c_tour_heuristic | nn+2opt | all | log-log (power) | 6 | 62 | 2000 | O(n^2) per pass | slope 2.182 | [2.067, 2.296] | 0.9986 | 5.593 | 6.24 | 10.4% | slope 2.153 | [2.021, 2.286] | 0.9980 | yes |
| H4_cover_random | bounded-search | all | semi-log (exponential) | 6 | 10 | 56 | O(2^k m) | base 1.059 | [1.030, 1.090] | 0.8881 | 0.002246 | 0.0008106 | 177.1% | base 1.023 | [0.966, 1.083] | 0.2330 | yes |
| H4_cover_random | brute-cover | all | semi-log (exponential) | 4 | 10 | 28 | O(C(n,k) m) | base 1.979 | [1.842, 2.127] | 0.9988 | 112.2 | 66.72 | 68.2% | base 1.962 | [1.816, 2.121] | 0.9986 | no (fewer than 5 sizes) |
| H4_cover_random | 2-approx | all | log-log (power) | 6 | 10 | 56 | O(m) -> 1 | slope 0.705 | [0.401, 1.010] | 0.9119 | 4.225e-05 | 5.186e-05 | 18.5% | slope 1.000 | [1.000, 1.000] | 1.0000 | yes |
| H4c_cover_dense | bounded-search | all | semi-log (exponential) | 7 | 16 | 54 | O(2^k m) | base 1.078 | [1.046, 1.111] | 0.8916 | 0.01513 | 0.004871 | 210.7% | base 1.085 | [1.027, 1.146] | 0.7450 | yes |
| H4c_cover_dense | brute-cover | all | semi-log (exponential) | 3 | 16 | 24 | O(C(n,k) m) | base 2.050 | [1.721, 2.443] | 0.9996 |  |  |  | base 2.006 | [1.742, 2.310] | 0.9997 | no (fewer than 5 sizes) |
| H4c_cover_dense | 2-approx | all | log-log (power) | 7 | 16 | 54 | O(m) -> 1 | slope 0.602 | [0.423, 0.780] | 0.9377 | 4.509e-05 | 5.096e-05 | 11.5% | slope 1.000 | [1.000, 1.000] | 1.0000 | yes |
| I1_closest_scaling | closest-dc | all | log-log (power) | 6 | 125 | 3900 | O(n log n) -> ~1.1 | slope 1.180 | [1.147, 1.213] | 0.9996 | 0.03685 | 0.03666 | 0.5% | slope 1.201 | [1.180, 1.222] | 0.9998 | yes |
| I1_closest_scaling | closest-brute | all | log-log (power) | 6 | 125 | 3900 | O(n^2) -> 2 | slope 2.040 | [1.996, 2.083] | 0.9998 | 1.309 | 1.208 | 8.4% | slope 2.002 | [2.001, 2.003] | 1.0000 | yes |
| I2_multiply_scaling | karatsuba | all | log-log (power) | 7 | 128 | 8192 | O(d^1.585) -> 1.585 | slope 1.637 | [1.550, 1.724] | 0.9979 | 1.001 | 0.7956 | 25.9% | slope 1.594 | [1.589, 1.600] | 1.0000 | yes |
| I2_multiply_scaling | schoolbook | all | log-log (power) | 7 | 128 | 8192 | O(d^2) -> 2 | slope 2.051 | [1.971, 2.131] | 0.9989 | 4.556 | 5.7 | 20.1% | slope 2.000 | [2.000, 2.000] | 1.0000 | yes |
