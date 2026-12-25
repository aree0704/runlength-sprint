# Run-length decoding with packed byte pairs
[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/aree0704/runlength-sprint/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/leaderboard)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/aree0704/runlength-sprint/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

## Method

The entry reads the sole input file as bytes. Two translations line up each byte with its predecessor. One integer addition combines all those pairs at once. A letter and its first digit now fit in a single byte. For example, `a2b13` becomes the four byte values `11 255 20 3`. Here 255 separates the runs and 3 continues the count that started with 1.

The decoder counts separators in the first 16 KiB. At least 8,120 separators suggest few extra digits. In that case it removes separators and uses the standard library character map decoder on spans of single-digit runs. It handles each longer count separately. Otherwise it splits on 255 and looks up whole runs through a dictionary that expands each distinct pair once. Both paths join ASCII text, append exactly one LF as the final piece, and encode the result. The program closes the output before exiting directly to avoid tearing down the lists.

## Why it is exact

Number the letters from 0 through 25. Each translated position has one of three forms.

| Original adjacent bytes | Packed value |
|---|---|
| Letter i and first digit d | 9(i + 1) + d, from 10 through 243 |
| Two digits | Value of the second digit, from 0 through 9 |
| Digit and letter | 255 |

No sum carries into another byte. Specifying the exact output width preserves even a final zero. The shifted slices omit the LF and the first letter still contributes its offset to the first digit. Subtracting 10 from a start code and dividing by 9 recovers the letter index and first digit minus one as quotient and remainder. Each continuation multiplies the count by ten and adds its digit.

A start code always identifies a fresh run, including adjacent runs of the same letter. After removing separators the ranges still distinguish starts from continuations. In the character map path the first continuation marks the preceding start as the end of the bulk span, excluded from that span. The dictionary handles that start and all its continuations together. Sampling affects only which equivalent path runs.

## CPU measurements

Milliseconds of user plus system CPU, mean ± approximate 95% confidence interval. Each set has ten synthetic lines totaling 868,001 pairs. The holdout seed was reserved until the entry was fixed. The plain baseline in `lab/plainmap.py` separates letters and counts, then uses built-in integer conversion and multiplication via map. Both programs use early exit.

| Kind | Entry train | Plain train | Entry holdout | Plain holdout |
|---|---:|---:|---:|---:|
| Single | -0.50 ± 0.06 | -0.83 ± 0.06 | -0.45 ± 0.10 | -0.82 ± 0.06 |
| Mostly ones | 5.72 ± 0.06 | 9.64 ± 0.10 | 5.67 ± 0.08 | 9.57 ± 0.12 |
| One digit | 3.63 ± 0.08 | 13.00 ± 0.09 | 3.60 ± 0.06 | 12.95 ± 0.12 |
| Two digits | 8.52 ± 0.10 | 14.53 ± 0.10 | 8.59 ± 0.11 | 14.36 ± 0.10 |
| Long tail | 6.94 ± 0.12 | 10.73 ± 0.13 | 6.93 ± 0.12 | 10.56 ± 0.13 |
| Repeated letters | 3.57 ± 0.12 | 12.52 ± 0.18 | 3.50 ± 0.08 | 12.44 ± 0.15 |
| Few letters | 7.14 ± 0.08 | 14.93 ± 0.15 | 7.06 ± 0.12 | 14.76 ± 0.11 |
| Zeros | 6.54 ± 0.12 | 13.96 ± 0.12 | 6.50 ± 0.12 | 14.00 ± 0.13 |
| Stretches | 7.26 ± 0.10 | 12.61 ± 0.10 | 6.87 ± 0.10 | 12.32 ± 0.08 |
| Both caps | 4.73 ± 0.10 | 13.58 ± 0.10 | 4.74 ± 0.08 | 13.49 ± 0.17 |
| **Sum** | **53.56 ± 0.39** | **114.67 ± 0.52** | **53.00 ± 0.45** | **113.65 ± 0.54** |

The paired margin below half the baseline was 3.78 ± 0.28 ms on train and 3.83 ± 0.25 ms on holdout. For the public practice and full-size cases, 30 rounds gave 5.17 ± 0.09 ms and 4.73 ± 0.08 ms respectively.

Local CPython 3.13.18 ran on CPU 3 with one warm-up and 100 timed rounds per synthetic set. Each case used fresh processes in alternating A/null/B and B/null/A order. The parent collected whole-process usage with wait4 and checked each answer outside the timing. The null script used 92.65 ± 0.54 ms and 92.47 ± 0.53 ms per ten cases. Subtracting it can give a negative net time on the smallest case because early exit saves more than decoding costs.

Intervals use the variation across rounds with Student's t critical values. Totals and paired differences are calculated per round before estimating uncertainty. The intervals describe machine noise on fixed lines. They do not account for differences in hidden inputs, grader hardware, Python build or the contest's trimmed scoring. [Experiment results and generator assumptions](NOTES.md) give the individual alternatives.

## Running the tests

Use Linux with taskset. Set PY to the Python 3.13 executable and KIT to the official kit directory. Run from the repository root. Choose an available CPU if CPU 3 is unavailable.

```sh
mkdir -p tests/examples/input tests/examples/reference
cp "$KIT"/examples/input/*.in tests/examples/input/
cp "$KIT"/examples/reference/*.out tests/examples/reference/
"$PY" tests/run_public.py
"$PY" tests/verify.py main.py lab/*.py
"$PY" tests/files.py main.py lab/*.py
"$PY" tests/boundaries.py
"$PY" tests/bench.py --cpu 3
"$PY" tests/bench.py --cpu 3 --data hold
taskset -c 3 "$PY" tests/costs.py
```

The public runner creates a fresh input directory per case and publishes checked outputs to MAKEFUN_OUTPUT_DIR or `out/`. The entry itself uses MAKEFUN_INPUT_DIR and MAKEFUN_OUTPUT_DIR with defaults `/input` and `/output`. Its invocation is `"$PY" -P -s main.py`.

All 13 programs passed six public cases, seven edge cases, 200,000 randomized short lines and 300 generated lines each. A further 306 cases per program ran through the file interface in 3,978 separate processes. The final entry also passed 324 targeted boundary cases. All comparisons included the final LF. No differences were observed.

## Licence

MIT. See [LICENSE](LICENSE).
