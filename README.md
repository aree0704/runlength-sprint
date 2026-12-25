# Run-length decoding in bounded batches
[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/aree0704/runlength-sprint/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/leaderboard)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/aree0704/runlength-sprint/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

## Method

The entry reads the sole input file as bytes. It translates letters into separators and digits into numeric values, skipping the first letter and final LF. It cuts this sequence at the first separator at or beyond 16 KiB from the current start, or at the end. A second translation of the original input, one byte earlier, gives each letter an offset and gives each digit zero. One integer addition per batch combines the two translations.

For example, `a2b13` becomes the four byte values `11 255 20 3`. Here 255 separates runs and 3 continues the count that started with 1. The dictionary expands a distinct packed pair once and caches the resulting text. Each batch can be joined, encoded and written independently. This bounds the lifetime of the temporary integers, lists and joined text.

If the first 8 KiB contain at least 4,020 separators, the program also looks for spans of single-digit runs. It reads every second byte of such a span and expands it through the standard library character map decoder. A cluster of longer counts goes through the same dictionary as above. The program writes through a 64 KiB binary buffer, appends one LF and closes the file before exiting directly.

## Why it is exact

Number the letters from 0 through 25. At each position the original adjacent bytes determine the sum.

| Original adjacent bytes | Packed value |
|---|---|
| Letter i and first digit d | 9(i + 1) + d, from 10 through 243 |
| Two digits | The second digit, from 0 through 9 |
| Digit and letter | 255 |

No sum carries into another byte. The exact output width preserves zero bytes, including trailing zeros. At a batch cut, the separator is skipped but its original letter supplies the next batch's first offset. Thus every pair is complete, including consecutive runs with the same letter.

A start code indexes the original letter and first digit. Each continuation multiplies the count by ten and adds its digit. In the optional span search, a zero mark identifies a continuation and the preceding byte starts that multi-digit run. The sentinel makes the final cut fall at the end of the batch. After a continuation the first stretch of 80 non-continuation marks starts on a separator. If there is no such stretch, the dictionary decodes the remainder. These choices affect cost only.

## Whole-process CPU measurements

Mean net CPU milliseconds ± approximate 95% confidence interval. Positive savings favor this revision. The ten lines per set contain 868,001 pairs. All measurements use CPython 3.13.18 on CPU 3 with one warm-up and 240 timed rounds per set.

| Set | Seed | This revision | lab/first.py | Paired saving |
|---|---:|---:|---:|---:|
| Train | 1234401 | 41.12 ± 0.23 | 53.53 ± 0.24 | 12.41 ± 0.19 |
| Holdout | 9786329 | 40.96 ± 0.25 | 53.17 ± 0.23 | 12.21 ± 0.20 |
| Fresh | 8165317 | 41.85 ± 0.19 | 54.52 ± 0.20 | 12.67 ± 0.18 |
| Variant | 3041927 | 42.98 ± 0.39 | 53.44 ± 0.51 | 10.47 ± 0.26 |
| Matched control | 3041927 | 43.87 ± 0.70 | 54.35 ± 0.70 | 10.48 ± 0.65 |

The three original-distribution means for train, holdout and fresh are below the 42 ms target. The fresh interval extends to 42.04 ms. Both runs of seed 3041927 missed the target. The stretches line in that seed had 4,017 separators in the sample, three below the cutoff. It used the dictionary throughout. The entry was frozen before confirmation.

Each cell below shows **this revision / first** in ms. Negative net readings on short lines arise because early exit can save more time than the decoding takes.

| Kind | Train | Holdout | Fresh |
|---|---:|---:|---:|
| Single | -0.45±0.05 / -0.51±0.04 | -0.43±0.06 / -0.51±0.07 | 0.50±0.05 / 0.85±0.05 |
| Mostly ones | 4.75±0.07 / 5.76±0.06 | 4.76±0.08 / 5.77±0.06 | 4.76±0.07 / 5.76±0.05 |
| One digit | 2.76±0.06 / 3.62±0.06 | 2.71±0.08 / 3.64±0.07 | 2.72±0.04 / 3.63±0.05 |
| Two digits | 6.09±0.05 / 8.57±0.10 | 6.10±0.09 / 8.57±0.07 | 6.07±0.06 / 8.48±0.06 |
| Long tail | 5.96±0.06 / 6.93±0.05 | 6.07±0.06 / 6.94±0.06 | 5.98±0.07 / 6.79±0.05 |
| Repeated letters | 2.77±0.06 / 3.45±0.04 | 2.81±0.08 / 3.51±0.07 | 2.70±0.06 / 3.50±0.06 |
| Few letters | 5.80±0.06 / 7.16±0.06 | 5.73±0.07 / 7.10±0.08 | 5.72±0.06 / 7.16±0.06 |
| Zeros | 5.25±0.04 / 6.54±0.05 | 5.28±0.05 / 6.57±0.09 | 5.27±0.07 / 6.64±0.05 |
| Stretches | 4.40±0.05 / 7.18±0.05 | 4.14±0.07 / 6.85±0.04 | 4.32±0.05 / 7.00±0.04 |
| Both caps | 3.79±0.06 / 4.82±0.07 | 3.78±0.07 / 4.74±0.05 | 3.82±0.04 / 4.72±0.05 |

| Kind | Variant | Matched control |
|---|---:|---:|
| Single | -0.47±0.06 / -0.52±0.06 | -0.52±0.11 / -0.52±0.18 |
| Mostly ones | 4.82±0.08 / 6.02±0.11 | 4.82±0.11 / 6.25±0.22 |
| One digit | 2.86±0.11 / 3.76±0.13 | 2.89±0.13 / 3.67±0.14 |
| Two digits | 6.22±0.12 / 8.54±0.12 | 6.26±0.13 / 8.70±0.17 |
| Long tail | 6.18±0.10 / 7.11±0.11 | 6.34±0.22 / 7.16±0.18 |
| Repeated letters | 2.74±0.07 / 3.50±0.09 | 2.81±0.13 / 3.51±0.13 |
| Few letters | 5.88±0.14 / 7.26±0.14 | 5.93±0.23 / 7.29±0.16 |
| Zeros | 5.16±0.19 / 6.23±0.13 | 5.41±0.15 / 6.61±0.09 |
| Stretches | 5.76±0.07 / 6.74±0.08 | 5.91±0.13 / 6.89±0.18 |
| Both caps | 3.82±0.07 / 4.82±0.09 | 4.02±0.16 / 4.81±0.10 |

Tests alternate A/null/B and B/null/A per case and round. The parent uses wait4 to collect whole-process user and system CPU, subtracts the adjacent null result and checks the output separately. Totals and paired differences are computed within each round before estimating Student's t intervals. These intervals describe local timing noise on fixed inputs. The grader's hardware, Python build, sealed data and trimmed scoring can change the outcome. See [NOTES.md](NOTES.md) for the experiments and generator assumptions.

In 60 paired rounds on the two long public cases, practice took 4.32 ± 0.06 ms against 5.25 ± 0.06 ms, and full size took 3.87 ± 0.08 ms against 4.77 ± 0.06 ms.

## Running the tests

Set PY to the Python 3.13 executable and KIT to the official kit directory. Run from the repository root on Linux with taskset. Choose a permitted CPU if CPU 3 is unavailable.

```sh
mkdir -p tests/examples/input tests/examples/reference
cp "$KIT"/examples/input/*.in tests/examples/input/
cp "$KIT"/examples/reference/*.out tests/examples/reference/
"$PY" tests/run_public.py
"$PY" tests/verify.py main.py lab/*.py
"$PY" tests/files.py main.py lab/*.py
"$PY" tests/boundaries.py main.py lab/*.py
for data in train hold fresh variant
do
    "$PY" tests/bench.py --cpu 3 --data "$data" -n 240
done
"$PY" tests/matched.py 3
taskset -c 3 "$PY" tests/costs.py
```

The entry runs as `"$PY" -P -s main.py`. It reads MAKEFUN_INPUT_DIR and MAKEFUN_OUTPUT_DIR with defaults `/input` and `/output`. The public runner creates a fresh input directory per case and publishes checked outputs to MAKEFUN_OUTPUT_DIR or `out/`.

All 12 retained programs passed six public examples, seven edge cases, 200,000 randomized short lines and 300 generated lines each. Another 306 lines per program ran in 3,672 separate processes. All programs also passed 879 boundary cases each. Comparisons include the single final LF. No differences were observed.

## Licence

MIT. See [LICENSE](LICENSE).
