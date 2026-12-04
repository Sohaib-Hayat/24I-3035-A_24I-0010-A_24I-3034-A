# Solution quality of baselines and heuristics

| experiment | measure | instance | size | value |
|---|---|---|---|---|
| A1_knapsack_scaling | greedy value / DP value | pool@35-40 | 32 | 1.0000 |
| A1_knapsack_scaling | greedy value / DP value | pool@35-40 | 64 | 0.9970 |
| A1_knapsack_scaling | greedy value / DP value | pool@35-40 | 128 | 1.0000 |
| A1_knapsack_scaling | greedy value / DP value | pool@35-40 | 256 | 0.9994 |
| A1_knapsack_scaling | greedy value / DP value | pool@35-40 | 512 | 0.9996 |
| A1_knapsack_scaling | greedy value / DP value | pool@35-40 | 1024 | 0.9998 |
| A1_knapsack_scaling | greedy value / DP value | pool@35-40 | 2048 | 1.0000 |
| C1_windows_scaling | value-greedy value / DP value | pool@35-20 | 125 | 0.8239 |
| C1_windows_scaling | value-greedy value / DP value | pool@35-20 | 250 | 0.7142 |
| C1_windows_scaling | value-greedy value / DP value | pool@35-20 | 500 | 0.7542 |
| C1_windows_scaling | value-greedy value / DP value | pool@35-20 | 1000 | 0.7071 |
| C1_windows_scaling | value-greedy value / DP value | pool@35-20 | 2000 | 0.7173 |
| C1_windows_scaling | value-greedy value / DP value | pool@35-20 | 4000 | 0.7360 |
| C1_windows_scaling | value-greedy value / DP value | pool@35-20 | 8000 | 0.6818 |
| C1_windows_scaling | value-greedy value / DP value | pool@35-20 | 16000 | 0.6298 |
| G1_chain_scaling | left-to-right cost / optimal cost | pool@35-40 | 16 | 13.4560 |
| G1_chain_scaling | left-to-right cost / optimal cost | pool@35-40 | 32 | 13.8060 |
| G1_chain_scaling | left-to-right cost / optimal cost | pool@35-40 | 64 | 14.2630 |
| G1_chain_scaling | left-to-right cost / optimal cost | pool@35-40 | 128 | 14.4460 |
| G1_chain_scaling | left-to-right cost / optimal cost | pool@35-40 | 256 | 14.4630 |
| G1_chain_scaling | left-to-right cost / optimal cost | pool@35-40 | 512 | 14.4700 |
| G2_drum_scaling | greedy price / DP price | pool@35-49 | 64 | 1.0000 |
| G2_drum_scaling | greedy price / DP price | pool@35-49 | 128 | 1.0000 |
| G2_drum_scaling | greedy price / DP price | pool@35-49 | 256 | 1.0000 |
| G2_drum_scaling | greedy price / DP price | pool@35-49 | 512 | 1.0000 |
| G2_drum_scaling | greedy price / DP price | pool@35-49 | 1024 | 1.0000 |
| G2_drum_scaling | greedy price / DP price | pool@35-49 | 2048 | 1.0000 |
| G2_drum_scaling | greedy price / DP price | pool@35-49 | 4096 | 1.0000 |
| H3_tour_exact | NN+2-opt length / optimal length | pool@35-00 | 6 | 1.0000 |
| H3_tour_exact | NN+2-opt length / optimal length | pool@35-00 | 8 | 1.0074 |
| H3_tour_exact | NN+2-opt length / optimal length | pool@35-00 | 10 | 1.0000 |
| H3_tour_exact | NN+2-opt length / optimal length | pool@35-00 | 12 | 1.0000 |
| H3_tour_exact | NN+2-opt length / optimal length | pool@35-00 | 14 | 1.0495 |
| H3_tour_exact | NN+2-opt length / optimal length | pool@35-00 | 16 | 1.0425 |
| H3c_tour_heuristic | NN+2-opt length / NN length | pool@35-40 | 62 | 0.8705 |
| H3c_tour_heuristic | NN+2-opt length / NN length | pool@35-40 | 125 | 0.8711 |
| H3c_tour_heuristic | NN+2-opt length / NN length | pool@35-40 | 250 | 0.8599 |
| H3c_tour_heuristic | NN+2-opt length / NN length | pool@35-40 | 500 | 0.8789 |
| H3c_tour_heuristic | NN+2-opt length / NN length | pool@35-40 | 1000 | 0.8370 |
| H3c_tour_heuristic | NN+2-opt length / NN length | pool@35-40 | 2000 | 0.8580 |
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
| E4_huffman_scaling | Huffman bits / 6-bit bits | pool@35-40 | 12500 | 0.7519 |
| E4_huffman_scaling | Huffman bits / 6-bit bits | pool@35-40 | 25000 | 0.7629 |
| E4_huffman_scaling | Huffman bits / 6-bit bits | pool@35-40 | 50000 | 0.7152 |
| E4_huffman_scaling | Huffman bits / 6-bit bits | pool@35-40 | 100000 | 0.7668 |
| E4_huffman_scaling | Huffman bits / 6-bit bits | pool@35-40 | 200000 | 0.7962 |
| E4_huffman_scaling | Huffman bits / 6-bit bits | pool@35-40 | 400000 | 0.8475 |
| B2_trap48_quality | dijkstra-heap | 35-48 target 833 | 1949 | round 1; cheapest=6640, fewest-roads cost=37562 (5.66x), roads 1380 vs 690 |
| B2_trap48_quality | dijkstra-heap | 35-48 target 555 | 1949 | round 1; cheapest=9404, fewest-roads cost=52982 (5.63x), roads 1948 vs 974 |
| B2_trap48_quality | dijkstra-heap | 35-48 target 1910 | 1949 | round 1; cheapest=9103, fewest-roads cost=51306 (5.64x), roads 1888 vs 944 |
| E5_huffman_quality | huffman | 35-05 | 358 | round 1; scenario 6: 0.5940 of 6-bit (1276 vs 2148 bits) |
| E5_huffman_quality | huffman | 35-11 | 467 | round 1; scenario 6: 0.5931 of 6-bit (1662 vs 2802 bits) |
| E5_huffman_quality | huffman | 35-47 | 60702 | round 1; scenario 6: 0.7086 of 6-bit (258076 vs 364212 bits) |
| E5_huffman_quality | huffman | 35-02 | 228 | round 1; scenario 3: 0.7588 of 6-bit (1038 vs 1368 bits) |
| E5_huffman_quality | huffman | 35-49 | 71254 | round 1; scenario 2: 0.1675 of 6-bit (71611 vs 427524 bits) |
| H4b_cover_real | bounded-search | 35-22 | 39 | round 1; k=12, cover=12 |
| H4b_cover_real | bounded-search | 35-41 | 189 | round 1; k=36, cover=36 |
| H4b_cover_real | bounded-search | 35-45 | 380 | round 1; k=32, cover=32 |
| H4b_cover_real | bounded-search | 35-48 | 299 | round 1; k=81, cover=79 |
