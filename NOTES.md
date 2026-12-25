# Decoder experiments

## Screening results

Net CPU in milliseconds on the training lines. Each cell is the mean after subtracting the adjacent null script. Sums use unrounded samples. The last column gives the number of timed rounds. The separate confirmation runs in the README use a fresh comparison against the fastest plain split baseline.

| File | Single | Ones | Digit | Double | Tail | Repeat | Few | Zeros | Stretches | Caps | Sum | Rounds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| loop | 0.47 | 23.94 | 24.78 | 24.55 | 22.08 | 24.34 | 25.89 | 25.29 | 25.00 | 25.28 | 221.62 | 12 |
| split | 0.41 | 12.78 | 16.48 | 17.95 | 14.18 | 16.24 | 19.32 | 17.75 | 16.28 | 17.10 | 148.50 | 16 |
| plainmap | -0.75 | 9.55 | 12.62 | 13.97 | 10.42 | 12.23 | 14.61 | 13.66 | 12.31 | 13.48 | 112.10 | 20 |
| mapped | -0.92 | 7.46 | 11.17 | 14.79 | 9.74 | 10.71 | 14.33 | 12.52 | 11.36 | 12.23 | 103.39 | 16 |
| packed | -0.62 | 6.32 | 5.95 | 10.43 | 8.06 | 5.42 | 8.29 | 7.39 | 8.29 | 6.75 | 66.27 | 16 |
| bytes | -0.54 | 5.63 | 4.93 | 8.57 | 7.28 | 5.07 | 7.27 | 6.43 | 7.51 | 5.96 | 58.09 | 16 |
| distinct | -1.00 | 6.48 | 6.46 | 10.32 | 7.83 | 6.20 | 8.72 | 7.41 | 8.05 | 6.87 | 67.33 | 16 |
| retain | -0.75 | 5.49 | 5.10 | 7.90 | 6.61 | 5.11 | 7.04 | 6.22 | 6.88 | 5.67 | 55.28 | 20 |
| charmap | -0.57 | 6.03 | 3.61 | 9.17 | 7.68 | 3.48 | 7.54 | 6.78 | 7.70 | 4.70 | 56.12 | 16 |
| replace | -0.35 | 21.54 | 17.65 | 24.23 | 21.00 | 17.67 | 24.41 | 20.29 | 21.40 | 18.42 | 186.25 | 10 |
| writev | -0.75 | 9.60 | 9.21 | 11.27 | 11.26 | 9.34 | 10.81 | 10.10 | 11.68 | 9.28 | 91.82 | 10 |
| hybrid | -0.51 | 5.79 | 3.63 | 8.19 | 7.09 | 3.47 | 7.31 | 6.45 | 7.22 | 4.77 | 53.40 | 24 |
| main | -0.52 | 5.57 | 3.49 | 8.19 | 6.80 | 3.48 | 6.84 | 6.46 | 7.01 | 4.63 | 51.97 | 32 |

The lab files preserve the experiments. Several were measured as main.py before moving to the lab. The early split generator expression took 155.71 ms. Switching to a list and splitting text improved the baseline. A packed text variant using aligned slices and an explicit list took 63.17 ms.

| File | Decision | Reason |
|---|---|---|
| loop | Drop | Per-byte arithmetic and a new bytes object for each letter. |
| split | Comparison | Two translations, decimal conversion and multiplication in a comprehension. |
| plainmap | Target baseline | Same two translations with built-in maps, retained lists and early exit. This was the fastest plain implementation with decimal conversion per run. |
| mapped | Drop | Caching decimal strings saved conversions but left a multiplication per pair. This extra optimization is outside the plain baseline. |
| packed | Keep arithmetic | Whole-pair caching removes repeated multiplication. The intermediate Latin-1 decoding and text splitting cost time. |
| bytes | Keep | Split the packed bytes directly. Only the distinct runs need text objects. |
| distinct | Drop | Prebuilding the dictionary added a second traversal. It lost 9.30 ± 0.55 ms to lazy construction. |
| retain | Keep | Holding lists until exit saved 2.14 ± 0.65 ms against bytes in paired runs. |
| charmap | Keep sparse path | Bulk expansion helped the one-digit and repeated-letter lines. Freeing lists on dense lines lost some of the gain. |
| replace | Drop | Matching the trailing separator protects prefixes. The 26 passes and separate lookup loop were costly even on mostly ones. |
| writev | Drop | Batching 1,024 byte buffers with short-write handling still requires preparing a vector for each batch. |
| hybrid | Keep both paths | The combination beat retain by 1.84 ± 0.54 ms, including extra compilation. |
| main | Keep | Sampling the first 16 KiB and retaining lists globally saved 1.33 ± 0.42 ms against hybrid. |

## Costs outside the decoder

On CPU 3, tests/costs.py ran 100 alternating rounds of short commands. The empty command took 9.185 ± 0.079 ms. Adding the OS import cost 5 ± 52 µs, adding the character map import cost 71 ± 66 µs, and early exit after the OS import saved 1,280 ± 66 µs. Importing and disabling cyclic collection added 69 ± 42 µs to the early exit command. The program makes no large cyclic structures.

In-process compilation averaged 407 µs for main.py and 4 µs for null.py. Looking up the two directory variables together took 1.15 µs with defaults. For the caps line, raw and buffered reads averaged 10 and 16 µs. Raw and buffered writes including removal averaged 170 and 181 µs. Buffered file methods handle short transfers and closing directly.

For the bytes experiment, repeated in-process measurements on the digit line put packing at 0.64 ms, splitting at 0.59 ms, mapping at 2.12 ms and joining at 0.90 ms. Splitting alone took 2.62 ms on the double line. These warm component times omit fresh-process memory costs and do not add up to the reported scores.

## Synthetic data

Training uses seed 1234401 and confirmation uses 9786329. Each kind gets a separate random stream. The published total fixes the two shorter long lines at 168,000 pairs combined. Their individual sizes are unknown. We used 84,000 each for double and tail and 100,000 for the other seven. The smallest case draws one count from several valid sizes.

The rules leave distributions partly open. For zeros, a uniform draw over all eligible numbers has mean 255 and would usually exceed the cap. We give 80% of these draws to multiples of ten below 100. For few letters, the common three receive 99% of draws before excluding the previous letter. For both caps, random weights share the remainder among 300 runs. The tail uses the integer part of a reciprocal uniform variate capped at 20,000. Long lines are redrawn if they miss the described size range or count widths. The generated cases model the published kinds and cannot reproduce the sealed data.

## Further experiments

1. Measure a second packing step for frequent two-digit counts. It must distinguish longer continuations such as 100 and 101.
2. Compare fixed-size chunks with the prefix decision on mixed-density lines. Include the extra calls in the whole-process result.
3. Measure a representation that avoids the list of short byte strings on dense lines. Track peak memory and total CPU together.
