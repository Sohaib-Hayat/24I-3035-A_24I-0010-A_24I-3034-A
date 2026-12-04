# Solution quality of baselines and heuristics

| experiment | measure | instance | size | value |
|---|---|---|---|---|
| A1_knapsack_scaling | greedy value / DP value | pool@1-40 | 32 | 0.9915 |
| A1_knapsack_scaling | greedy value / DP value | pool@1-40 | 64 | 0.9976 |
| A1_knapsack_scaling | greedy value / DP value | pool@1-40 | 128 | 0.9983 |
| A1_knapsack_scaling | greedy value / DP value | pool@1-40 | 256 | 0.9988 |
| A1_knapsack_scaling | greedy value / DP value | pool@1-40 | 512 | 0.9997 |
| A1_knapsack_scaling | greedy value / DP value | pool@1-40 | 1024 | 0.9998 |
| A1_knapsack_scaling | greedy value / DP value | pool@1-40 | 2048 | 1.0000 |
| C1_windows_scaling | value-greedy value / DP value | pool@1-20 | 125 | 0.9154 |
| C1_windows_scaling | value-greedy value / DP value | pool@1-20 | 250 | 0.9123 |
| C1_windows_scaling | value-greedy value / DP value | pool@1-20 | 500 | 0.8143 |
| C1_windows_scaling | value-greedy value / DP value | pool@1-20 | 1000 | 0.7951 |
| C1_windows_scaling | value-greedy value / DP value | pool@1-20 | 2000 | 0.7513 |
| C1_windows_scaling | value-greedy value / DP value | pool@1-20 | 4000 | 0.7524 |
| C1_windows_scaling | value-greedy value / DP value | pool@1-20 | 8000 | 0.7084 |
| C1_windows_scaling | value-greedy value / DP value | pool@1-20 | 16000 | 0.6094 |
| G1_chain_scaling | left-to-right cost / optimal cost | pool@1-40 | 16 | 1.3340 |
| G1_chain_scaling | left-to-right cost / optimal cost | pool@1-40 | 32 | 1.3340 |
| G1_chain_scaling | left-to-right cost / optimal cost | pool@1-40 | 64 | 1.3330 |
| G1_chain_scaling | left-to-right cost / optimal cost | pool@1-40 | 128 | 1.3340 |
| G1_chain_scaling | left-to-right cost / optimal cost | pool@1-40 | 256 | 1.3340 |
| G1_chain_scaling | left-to-right cost / optimal cost | pool@1-40 | 512 | 2.0000 |
| G2_drum_scaling | greedy price / DP price | pool@7-47 | 64 | 1.0000 |
| G2_drum_scaling | greedy price / DP price | pool@7-47 | 128 | 1.0000 |
| G2_drum_scaling | greedy price / DP price | pool@7-47 | 256 | 1.0000 |
| G2_drum_scaling | greedy price / DP price | pool@7-47 | 512 | 1.0000 |
| G2_drum_scaling | greedy price / DP price | pool@7-47 | 1024 | 1.0000 |
| G2_drum_scaling | greedy price / DP price | pool@7-47 | 2048 | 1.0000 |
| G2_drum_scaling | greedy price / DP price | pool@7-47 | 4096 | 1.0000 |
| H3_tour_exact | NN+2-opt length / optimal length | pool@1-00 | 6 | 1.0000 |
| H3_tour_exact | NN+2-opt length / optimal length | pool@1-00 | 8 | 1.0000 |
| H3_tour_exact | NN+2-opt length / optimal length | pool@1-00 | 10 | 1.0000 |
| H3_tour_exact | NN+2-opt length / optimal length | pool@1-00 | 12 | 1.0000 |
| H3_tour_exact | NN+2-opt length / optimal length | pool@1-00 | 14 | 1.0000 |
| H3_tour_exact | NN+2-opt length / optimal length | pool@1-00 | 16 | 1.0114 |
| H3c_tour_heuristic | NN+2-opt length / NN length | pool@1-40 | 62 | 0.9192 |
| H3c_tour_heuristic | NN+2-opt length / NN length | pool@1-40 | 125 | 0.8575 |
| H3c_tour_heuristic | NN+2-opt length / NN length | pool@1-40 | 250 | 0.9040 |
| H3c_tour_heuristic | NN+2-opt length / NN length | pool@1-40 | 500 | 0.8921 |
| H3c_tour_heuristic | NN+2-opt length / NN length | pool@1-40 | 1000 | 0.8553 |
| H3c_tour_heuristic | NN+2-opt length / NN length | pool@1-40 | 2000 | 0.8736 |
| H4_cover_random | 2-approx size / minimum size | random deg 3 | 10 | 1.6000 |
| H4_cover_random | 2-approx size / minimum size | random deg 3 | 14 | 1.4290 |
| H4_cover_random | 2-approx size / minimum size | random deg 3 | 20 | 1.6000 |
| H4_cover_random | 2-approx size / minimum size | random deg 3 | 28 | 1.8460 |
| H4_cover_random | 2-approx size / minimum size | random deg 3 | 40 | 1.5000 |
| H4_cover_random | 2-approx size / minimum size | random deg 3 | 56 | 1.6670 |
| H4c_cover_dense | 2-approx size / minimum size (dense) | random deg 6 | 16 | 1.6000 |
| H4c_cover_dense | 2-approx size / minimum size (dense) | random deg 6 | 20 | 1.3330 |
| H4c_cover_dense | 2-approx size / minimum size (dense) | random deg 6 | 24 | 1.4290 |
| H4c_cover_dense | 2-approx size / minimum size (dense) | random deg 6 | 30 | 1.2630 |
| H4c_cover_dense | 2-approx size / minimum size (dense) | random deg 6 | 36 | 1.4780 |
| H4c_cover_dense | 2-approx size / minimum size (dense) | random deg 6 | 44 | 1.4810 |
| H4c_cover_dense | 2-approx size / minimum size (dense) | random deg 6 | 54 | 1.4840 |
| G2b_drum_noisy | greedy price / DP price (noisy prices) | noisy proportional | 64 | 0.9975 |
| G2b_drum_noisy | greedy price / DP price (noisy prices) | noisy proportional | 128 | 0.9988 |
| G2b_drum_noisy | greedy price / DP price (noisy prices) | noisy proportional | 256 | 0.9988 |
| G2b_drum_noisy | greedy price / DP price (noisy prices) | noisy proportional | 512 | 0.9997 |
| G2b_drum_noisy | greedy price / DP price (noisy prices) | noisy proportional | 1024 | 1.0000 |
| G2b_drum_noisy | greedy price / DP price (noisy prices) | noisy proportional | 2048 | 0.9997 |
| G2b_drum_noisy | greedy price / DP price (noisy prices) | noisy proportional | 4096 | 0.9999 |
| E4_huffman_scaling | Huffman bits / 6-bit bits | pool@1-40 | 12500 | 0.8223 |
| E4_huffman_scaling | Huffman bits / 6-bit bits | pool@1-40 | 25000 | 0.8205 |
| E4_huffman_scaling | Huffman bits / 6-bit bits | pool@1-40 | 50000 | 0.8229 |
| E4_huffman_scaling | Huffman bits / 6-bit bits | pool@1-40 | 100000 | 0.7761 |
| E4_huffman_scaling | Huffman bits / 6-bit bits | pool@1-40 | 200000 | 0.7911 |
| E4_huffman_scaling | Huffman bits / 6-bit bits | pool@1-40 | 400000 | 0.8058 |
| B2_trap48_quality | dijkstra-heap | 4-48 target 258 | 2055 | cheapest=59, fewest-roads cost=187 (3.17x), roads 38 vs 3 |
| B2_trap48_quality | dijkstra-heap | 4-48 target 80 | 2055 | cheapest=11428, fewest-roads cost=12862 (1.13x), roads 942 vs 884 |
| B2_trap48_quality | dijkstra-heap | 4-48 target 1298 | 2055 | cheapest=10846, fewest-roads cost=12235 (1.13x), roads 894 vs 838 |
| E5_huffman_quality | huffman | 4-17 | 452 | scenario 6: 0.6073 of 6-bit (1647 vs 2712 bits) |
| E5_huffman_quality | huffman | 2-35 | 2076 | scenario 6: 0.7187 of 6-bit (8952 vs 12456 bits) |
| E5_huffman_quality | huffman | 7-47 | 80156 | scenario 6: 0.6661 of 6-bit (320359 vs 480936 bits) |
| E5_huffman_quality | huffman | 1-14 | 352 | scenario 3: 0.7628 of 6-bit (1611 vs 2112 bits) |
| E5_huffman_quality | huffman | 2-49 | 56624 | scenario 2: 0.1667 of 6-bit (56624 vs 339744 bits) |
| H4b_cover_real | bounded-search | 1-34 | 39 | k=5, cover=5 |
| H4b_cover_real | bounded-search | 2-41 | 125 | k=37, cover=37 |
| H4b_cover_real | bounded-search | 7-45 | 330 | k=106, cover=106 |
| H4b_cover_real | bounded-search | 4-48 | 318 | k=79, cover=79 |
