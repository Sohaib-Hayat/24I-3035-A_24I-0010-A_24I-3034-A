# Growth fits (time and operation counts)

| experiment | algorithm | instance | model | sizes | size_min | size_max | theory | time_estimate | time_ci | time_r2 | llo_pred_s | llo_meas_s | llo_rel_err | ops_estimate | ops_ci | ops_r2 | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1_knapsack_scaling | knapsack-dp | all | log-log (power) | 7 | 32 | 2048 | O(nW), W~n -> 2 | slope 1.849 | [1.726, 1.972] | 0.9967 | 1.955 | 2.252 | 13.2% | slope 2.020 | [1.980, 2.060] | 0.9997 | yes |
| A1_knapsack_scaling | greedy-ratio | all | log-log (power) | 7 | 32 | 2048 | O(n log n) -> ~1.1 | slope 0.949 | [0.748, 1.151] | 0.9671 | 0.007933 | 0.01531 | 48.2% | slope 1.191 | [1.168, 1.214] | 0.9997 | yes |
| A2_knapsack_exact | exhaustive | all | semi-log (exponential) | 6 | 8 | 24 | O(2^n) -> base 2 | base 1.980 | [1.867, 2.100] | 0.9962 | 3.985 | 7.406 | 46.2% | base 2.000 | [2.000, 2.000] | 1.0000 | yes |
| A2_knapsack_exact | knapsack-dp | all | log-log (power) | 6 | 8 | 24 |  | slope 1.700 | [0.929, 2.470] | 0.9036 | 0.000385 | 0.0003022 | 27.4% | slope 2.626 | [2.451, 2.801] | 0.9977 | yes |
| A3_sort_dock_order | merge-sort | 1-46 dock-order | log-log (power) | 5 | 125 | 2000 | O(n log n) -> ~1.1 | slope 1.179 | [0.937, 1.421] | 0.9877 | 0.00827 | 0.005607 | 47.5% | slope 1.192 | [1.159, 1.225] | 0.9998 | yes |
| A3_sort_dock_order | merge-sort | 1-46 shuffled | log-log (power) | 5 | 125 | 2000 | O(n log n) -> ~1.1 | slope 1.142 | [0.900, 1.384] | 0.9869 | 0.008484 | 0.007006 | 21.1% | slope 1.177 | [1.152, 1.201] | 0.9999 | yes |
| A3_sort_dock_order | quicksort-first-pivot | 1-46 dock-order | log-log (power) | 5 | 125 | 2000 | dock order O(n^2) -> 2 | slope 1.188 | [0.665, 1.712] | 0.9457 | 0.02335 | 0.02038 | 14.6% | slope 1.207 | [0.951, 1.463] | 0.9868 | yes |
| A3_sort_dock_order | quicksort-first-pivot | 1-46 shuffled | log-log (power) | 5 | 125 | 2000 | dock order O(n^2) -> 2 | slope 1.211 | [0.959, 1.463] | 0.9873 | 0.009255 | 0.0088 | 5.2% | slope 1.260 | [1.159, 1.362] | 0.9981 | yes |
| B1_route_scaling | dijkstra-heap | all | log-log (power) | 7 | 250 | 16000 | O((V+E) log V) -> ~1.1 | slope 1.144 | [1.125, 1.164] | 0.9998 | 0.1228 | 0.121 | 1.4% | slope 1.002 | [0.998, 1.005] | 1.0000 | yes |
| B1_route_scaling | bellman-ford | all | log-log (power) | 7 | 250 | 16000 | O(VE) worst; rounds*E | slope 1.279 | [1.224, 1.335] | 0.9986 | 0.153 | 0.1625 | 5.8% | slope 1.183 | [1.151, 1.215] | 0.9995 | yes |
| B1_route_scaling | bfs | all | log-log (power) | 7 | 250 | 16000 | O(V+E) -> 1 | slope 1.098 | [1.003, 1.193] | 0.9944 | 0.0147 | 0.02009 | 26.8% | slope 1.000 | [1.000, 1.001] | 1.0000 | yes |
| B3_route_corridor | dijkstra-heap | all | log-log (power) | 6 | 250 | 8000 | O((V+E) log V) -> ~1.1 | slope 1.301 | [0.809, 1.792] | 0.9311 | 0.01603 | 0.05121 | 68.7% | slope 1.001 | [0.999, 1.002] | 1.0000 | yes |
| B3_route_corridor | bellman-ford | all | log-log (power) | 6 | 250 | 8000 | rounds ~ V: O(VE) -> 2 | slope 2.370 | [1.806, 2.934] | 0.9715 | 7.756 | 38.8 | 80.0% | slope 1.993 | [1.968, 2.018] | 0.9999 | yes |
| C1_windows_scaling | earliest-finish | all | log-log (power) | 8 | 125 | 16000 | O(n log n) -> ~1.1 | slope 1.100 | [1.060, 1.141] | 0.9987 | 0.0872 | 0.1035 | 15.7% | slope 1.120 | [1.108, 1.133] | 0.9999 | yes |
| C1_windows_scaling | weighted-dp | all | log-log (power) | 8 | 125 | 16000 | O(n log n) -> ~1.1 | slope 1.121 | [1.091, 1.151] | 0.9993 | 0.1224 | 0.1398 | 12.4% | slope 1.143 | [1.135, 1.152] | 0.9999 | yes |
| C1_windows_scaling | greedy-value | all | log-log (power) | 8 | 125 | 16000 | O(n log n + nk) | slope 1.139 | [1.105, 1.174] | 0.9991 | 0.1273 | 0.1541 | 17.4% | slope 1.146 | [1.132, 1.161] | 0.9998 | yes |
| C2_windows_exact | exhaustive | all | semi-log (exponential) | 7 | 8 | 30 | O(2^n) worst | base 1.458 | [1.422, 1.496] | 0.9966 | 0.2562 | 0.3058 | 16.2% | base 1.492 | [1.463, 1.522] | 0.9982 | yes |
| C2_windows_exact | weighted-dp | all | log-log (power) | 7 | 8 | 30 |  | slope 0.884 | [0.509, 1.259] | 0.8803 | 0.0002 | 0.0001697 | 17.8% | slope 1.347 | [1.258, 1.437] | 0.9966 | yes |
| D1_queue_scaling | binary-heap | all | log-log (power) | 6 | 500 | 16000 | O(n log n) -> ~1.1 | slope 1.252 | [1.053, 1.451] | 0.9871 | 0.1264 | 0.2071 | 39.0% | slope 1.161 | [1.141, 1.181] | 0.9998 | yes |
| D1_queue_scaling | linear-scan | all | log-log (power) | 6 | 500 | 16000 | O(n * backlog) -> 2 | slope 2.020 | [1.665, 2.376] | 0.9842 | 3.152 | 8.756 | 64.0% | slope 1.912 | [1.893, 1.932] | 0.9999 | yes |
| E1_search_scaling | kmp | all | log-log (power) | 6 | 12500 | 400000 | O(n+m) -> 1 | slope 0.977 | [0.818, 1.135] | 0.9866 | 0.09307 | 0.1062 | 12.3% | slope 0.999 | [0.998, 1.000] | 1.0000 | yes |
| E1_search_scaling | naive | all | log-log (power) | 6 | 12500 | 400000 | O(nm) worst, ~n typical | slope 0.998 | [0.888, 1.108] | 0.9937 | 0.1086 | 0.1158 | 6.3% | slope 1.000 | [0.999, 1.000] | 1.0000 | yes |
| E2_search_trap49 | kmp | all | log-log (power) | 5 | 3539 | 56624 | O(n+m) -> 1 | slope 0.924 | [0.639, 1.209] | 0.9726 | 0.01423 | 0.01949 | 27.0% | slope 0.998 | [0.996, 0.999] | 1.0000 | yes |
| E2_search_trap49 | naive | all | log-log (power) | 5 | 3539 | 56624 | O(nm), m fixed -> 1 | slope 0.992 | [0.819, 1.166] | 0.9910 | 0.1599 | 0.2162 | 26.0% | slope 1.004 | [1.001, 1.006] | 1.0000 | yes |
| E3_edit_scaling | edit-dp | all | log-log (power) | 6 | 64 | 2048 | O(m^2) -> 2 | slope 2.056 | [1.935, 2.177] | 0.9982 | 1.526 | 1.465 | 4.2% | slope 2.000 | [2.000, 2.000] | 1.0000 | yes |
| E4_huffman_scaling | huffman | all | log-log (power) | 6 | 12500 | 400000 | O(n + k log k) -> 1 | slope 0.970 | [0.857, 1.084] | 0.9929 | 0.06621 | 0.0815 | 18.8% | slope 0.989 | [0.981, 0.996] | 1.0000 | yes |
| E4_huffman_scaling | fixed-6bit | all | log-log (power) | 6 | 12500 | 400000 | O(n) -> 1 | slope 0.860 | [0.769, 0.951] | 0.9942 | 0.01 | 0.008651 | 15.6% | slope 1.000 | [1.000, 1.000] | 1.0000 | yes |
| F1_mst_scaling | kruskal-uf | all | log-log (power) | 7 | 250 | 16000 | O(E log E) -> ~1.1 | slope 1.175 | [0.958, 1.392] | 0.9748 | 0.8188 | 0.442 | 85.3% | slope 1.112 | [1.099, 1.125] | 0.9999 | yes |
| F1_mst_scaling | prim-heap | all | log-log (power) | 7 | 250 | 16000 | O(E log V) -> ~1.1 | slope 1.188 | [1.095, 1.281] | 0.9954 | 0.7465 | 0.6118 | 22.0% | slope 1.131 | [1.118, 1.145] | 0.9999 | yes |
| F2_mst_dense | kruskal-uf | all | log-log (power) | 5 | 50 | 800 | E~V^2: O(V^2 log V) -> ~2.2 | slope 2.580 | [2.209, 2.951] | 0.9939 | 3.037 | 5.637 | 46.1% | slope 2.189 | [2.184, 2.195] | 1.0000 | yes |
| F2_mst_dense | prim-heap | all | log-log (power) | 5 | 50 | 800 | E~V^2: O(V^2 log V) -> ~2.2 | slope 2.408 | [1.721, 3.096] | 0.9764 | 6.762 | 2.119 | 219.1% | slope 2.184 | [2.165, 2.203] | 1.0000 | yes |
| G1_chain_scaling | chain-dp | all | log-log (power) | 6 | 16 | 512 | O(n^3) -> 3 | slope 3.251 | [2.825, 3.677] | 0.9912 | 8.173 | 21.93 | 62.7% | slope 3.001 | [3.000, 3.002] | 1.0000 | yes |
| G1_chain_scaling | left-to-right | all | log-log (power) | 6 | 16 | 512 | O(n) -> 1 | slope 0.974 | [0.595, 1.352] | 0.9273 | 0.0008485 | 0.001465 | 42.1% | slope 1.017 | [1.006, 1.028] | 0.9999 | yes |
| G2_drum_scaling | drum-dp | all | log-log (power) | 7 | 64 | 4096 | O(L^2) -> 2 | slope 1.963 | [1.866, 2.060] | 0.9982 | 0.9472 | 1.203 | 21.3% | slope 1.997 | [1.995, 1.999] | 1.0000 | yes |
| G2_drum_scaling | drum-greedy | all | log-log (power) | 7 | 64 | 4096 | O(L log L) -> ~1.1 | slope 1.139 | [1.086, 1.192] | 0.9984 | 0.03128 | 0.03047 | 2.7% | slope 0.000 | [0.000, 0.000] | 1.0000 | yes |
| G2b_drum_noisy | drum-dp | all | log-log (power) | 7 | 64 | 4096 | O(L^2) -> 2 | slope 2.000 | [1.796, 2.204] | 0.9922 | 1.561 | 2.416 | 35.4% | slope 1.997 | [1.995, 1.999] | 1.0000 | yes |
| G2b_drum_noisy | drum-greedy | all | log-log (power) | 7 | 64 | 4096 | O(L log L) -> ~1.1 | slope 1.222 | [1.129, 1.316] | 0.9956 | 0.06513 | 0.06053 | 7.6% | slope 0.996 | [0.443, 1.549] | 0.8108 | yes |
| H1_sat | dpll | all | log-log (power) | 6 | 7 | 41 | exponential worst | slope 1.782 | [1.350, 2.214] | 0.9705 | 0.007579 | 0.01035 | 26.8% | slope 0.475 | [0.045, 0.905] | 0.7017 | yes |
| H1_sat | brute-sat | all | semi-log (exponential) | 4 | 7 | 20 | O(2^n m) worst | base 1.322 | [0.871, 2.007] | 0.8055 | 0.0006637 | 0.01348 | 95.1% | base 1.623 | [1.249, 2.109] | 0.9694 | no (fewer than 5 sizes) |
| H2_subset_exact | brute-subset | all | semi-log (exponential) | 6 | 8 | 24 | O(2^n) worst | base 1.374 | [1.218, 1.551] | 0.9301 | 0.02409 | 0.07042 | 65.8% | base 1.373 | [1.225, 1.538] | 0.9372 | yes |
| H2_subset_exact | subset-dp | all | log-log (power) | 6 | 8 | 24 | O(nT) | slope 1.937 | [1.644, 2.229] | 0.9883 | 0.01842 | 0.01658 | 11.1% | slope 1.952 | [1.854, 2.050] | 0.9987 | yes |
| H2_subset_scaling | subset-dp | all | log-log (power) | 6 | 25 | 800 | O(nT), T~n -> 2 | slope 1.900 | [1.650, 2.150] | 0.9911 | 7.78 | 13.69 | 43.2% | slope 1.986 | [1.921, 2.051] | 0.9994 | yes |
| H3_tour_exact | held-karp | all | semi-log (exponential) | 6 | 6 | 16 | O(n^2 2^n) | base 2.163 | [2.034, 2.301] | 0.9967 | 0.6242 | 0.9475 | 34.1% | base 2.518 | [2.383, 2.660] | 0.9982 | yes |
| H3_tour_exact | nn+2opt | all | log-log (power) | 6 | 6 | 16 | O(n^2) per pass | slope 0.159 | [-1.185, 1.503] | 0.0262 | 0.0002156 | 0.0002962 | 27.2% | slope 2.378 | [1.618, 3.139] | 0.9496 | yes |
| H3_tour_exact | brute-tour | all | semi-log (exponential) | 3 | 6 | 10 | O(n!) | base 8.038 | [2.297, 28.126] | 0.9978 |  |  |  | base 7.416 | [2.760, 19.927] | 0.9985 | no (fewer than 5 sizes) |
| H3c_tour_heuristic | nearest-neighbour | all | log-log (power) | 6 | 62 | 2000 | O(n^2) -> 2 | slope 1.808 | [1.741, 1.874] | 0.9993 | 0.725 | 0.6538 | 10.9% | slope 2.004 | [2.001, 2.007] | 1.0000 | yes |
| H3c_tour_heuristic | nn+2opt | all | log-log (power) | 6 | 62 | 2000 | O(n^2) per pass | slope 2.284 | [2.016, 2.553] | 0.9929 | 14.59 | 21.12 | 30.9% | slope 2.220 | [2.023, 2.416] | 0.9960 | yes |
| H4_cover_random | bounded-search | all | semi-log (exponential) | 6 | 10 | 56 | O(2^k m) | base 1.047 | [1.022, 1.073] | 0.8760 | 0.002651 | 0.001096 | 141.8% | base 1.023 | [0.966, 1.083] | 0.2330 | yes |
| H4_cover_random | brute-cover | all | semi-log (exponential) | 3 | 10 | 20 | O(C(n,k) m) | base 2.011 | [1.120, 3.611] | 0.9957 |  |  |  | base 2.037 | [1.546, 2.684] | 0.9991 | no (fewer than 5 sizes) |
| H4_cover_random | 2-approx | all | log-log (power) | 6 | 10 | 56 | O(m) -> 1 | slope 0.399 | [0.046, 0.753] | 0.7115 | 7.067e-05 | 9.19e-05 | 23.1% | slope 1.000 | [1.000, 1.000] | 1.0000 | yes |
| H4c_cover_dense | bounded-search | all | semi-log (exponential) | 7 | 16 | 54 | O(2^k m) | base 1.076 | [1.027, 1.128] | 0.7674 | 0.06003 | 0.01263 | 375.2% | base 1.085 | [1.027, 1.146] | 0.7450 | yes |
| H4c_cover_dense | brute-cover | all | semi-log (exponential) | 3 | 16 | 24 | O(C(n,k) m) | base 1.973 | [1.004, 3.878] | 0.9939 |  |  |  | base 2.006 | [1.742, 2.310] | 0.9997 | no (fewer than 5 sizes) |
| H4c_cover_dense | 2-approx | all | log-log (power) | 7 | 16 | 54 | O(m) -> 1 | slope 0.438 | [0.147, 0.728] | 0.7498 | 0.0002083 | 0.0002445 | 14.8% | slope 1.000 | [1.000, 1.000] | 1.0000 | yes |
| I1_closest_scaling | closest-dc | all | log-log (power) | 6 | 125 | 3900 | O(n log n) -> ~1.1 | slope 1.314 | [1.173, 1.455] | 0.9941 | 0.1875 | 0.1849 | 1.4% | slope 1.190 | [1.162, 1.217] | 0.9997 | yes |
| I1_closest_scaling | closest-brute | all | log-log (power) | 6 | 125 | 3900 | O(n^2) -> 2 | slope 1.995 | [1.565, 2.426] | 0.9764 | 4.098 | 2.542 | 61.2% | slope 2.002 | [2.001, 2.003] | 1.0000 | yes |
| I2_multiply_scaling | karatsuba | all | log-log (power) | 7 | 128 | 8192 | O(d^1.585) -> 1.585 | slope 1.587 | [1.506, 1.669] | 0.9980 | 1.916 | 2.084 | 8.0% | slope 1.589 | [1.584, 1.595] | 1.0000 | yes |
| I2_multiply_scaling | schoolbook | all | log-log (power) | 7 | 128 | 8192 | O(d^2) -> 2 | slope 1.995 | [1.789, 2.201] | 0.9920 | 15.47 | 9.642 | 60.4% | slope 2.000 | [2.000, 2.000] | 1.0000 | yes |
