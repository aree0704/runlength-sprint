# Run-length decoding with struct and byte arithmetic
[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/aree0704/runlength-sprint/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/leaderboard)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/aree0704/runlength-sprint/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

## Method

The entry reads one file as bytes. It translates letters and the final LF into the struct field code `s`. The translated line starts with an extra field code. Skipping that byte turns `a3b12\n` into the format `3s12s`. Each decimal count now specifies the width of one byte-string field.

The decoder cuts the input at the first letter at least 4,096 bytes from the start of each batch, or at the final LF. It extracts the letters by deleting digits. The format length minus twice the number of letters gives the number of digits beyond the first digit of each count.

- **More than 32 extra digits.** Load Struct and itemgetter on first use. Select a prepared byte string for each letter in order, then pack the batch. A zero in the result triggers a retry with four times as many copies of each letter.
- **At most 32 extra digits.** Find multi-digit counts by searching for adjacent digits. Decode the intervening single-digit spans in bulk with integer addition and a character map. Expand each isolated longer count directly.

The choice is local to each batch. A change of density later in the input can switch the method. The program writes through a 64 KiB binary buffer, appends one LF and closes the output before direct process exit.

## Why it is exact

A cut lands on a letter or the final LF. That byte terminates the preceding format field, and the next batch begins at the same letter when one exists. The format and the extracted letters therefore contain exactly one field and one argument per complete pair. Adjacent runs of the same letter remain separate and ordered.

A single pair has at most six extra digits, so the struct path always has multiple arguments. This matters because itemgetter with one index would return a single object. Each `s` field copies the requested number of bytes from a repeated letter, padding short sources with NUL. A valid decoded letter can never be NUL. The decoder checks the entire block before writing any of it. Starting at 5,000, the buffer lengths grow to 20,000, 80,000, 320,000 and at most 1,280,000. The last length covers every legal count. A retry cannot duplicate output.

On the other path, converting digits to `d` makes the first `dd` identify the beginning of a multi-digit field. The trailing sentinel makes the search stop at the batch length when no such field remains. Before the match, each field occupies exactly two bytes. Stride-two slices select the original letters and first digits. With letter index i from 0 through 25 and digit d from 1 through 9, the byte sum is 9i + d − 1, between 0 and 233. No byte carries into its neighbor. The explicit conversion width preserves even zero-valued codes for `a1`. The character map returns exactly d copies of letter i. Parsing the following long count through the next field terminator preserves all decimal digits, including zeros.

## CPU results

Mean net CPU milliseconds ± approximate 95% confidence interval. Each set has ten cases and 868,001 pairs. Only the training set informed changes. The new seed was timed last. This revision saved 20.1% to 24.2% against [the previous entry](lab/second.py). The 25 ms target remains unmet.

| Set | Seed | This revision | Second | Paired saving |
|---|---:|---:|---:|---:|
| Train | 1234401 | 32.78 ± 0.16 | 41.80 ± 0.18 | 9.02 ± 0.17 |
| Holdout | 9786329 | 33.00 ± 0.16 | 41.28 ± 0.16 | 8.29 ± 0.16 |
| Prior fresh | 8165317 | 33.76 ± 0.28 | 42.61 ± 0.23 | 8.85 ± 0.21 |
| Variant | 3041927 | 32.58 ± 0.26 | 42.97 ± 0.25 | 10.38 ± 0.21 |
| Matched control | 3041927 | 32.90 ± 0.22 | 43.22 ± 0.24 | 10.32 ± 0.20 |
| New | 61390721 | 33.04 ± 0.19 | 43.22 ± 0.19 | 10.18 ± 0.16 |

The following tables give **this revision / second**, in milliseconds.

| Kind | Train | Holdout | New |
|---|---:|---:|---:|
| Single | −0.42±0.03 / −0.43±0.04 | −0.41±0.04 / −0.43±0.04 | −0.48±0.06 / −0.47±0.05 |
| Mostly ones | 3.71±0.05 / 4.79±0.06 | 3.70±0.06 / 4.80±0.05 | 3.70±0.06 / 4.72±0.04 |
| One digit | 2.81±0.05 / 2.80±0.07 | 2.76±0.07 / 2.74±0.05 | 2.80±0.03 / 2.81±0.04 |
| Two digits | 3.36±0.05 / 6.24±0.07 | 3.33±0.06 / 6.16±0.06 | 3.38±0.05 / 6.18±0.04 |
| Long tail | 3.99±0.06 / 6.08±0.07 | 4.01±0.06 / 6.17±0.06 | 3.94±0.06 / 6.10±0.07 |
| Repeated letters | 2.73±0.04 / 2.76±0.04 | 2.75±0.05 / 2.76±0.04 | 2.75±0.05 / 2.76±0.04 |
| Few letters | 4.73±0.07 / 5.78±0.04 | 4.69±0.05 / 5.75±0.05 | 4.73±0.06 / 5.85±0.08 |
| Zeros | 4.32±0.07 / 5.35±0.07 | 4.34±0.07 / 5.32±0.06 | 4.32±0.06 / 5.32±0.07 |
| Stretches | 3.91±0.05 / 4.61±0.06 | 3.80±0.04 / 4.18±0.05 | 3.83±0.06 / 6.05±0.05 |
| Both caps | 3.63±0.05 / 3.82±0.05 | 4.03±0.05 / 3.83±0.05 | 4.07±0.07 / 3.90±0.05 |

| Kind | Prior fresh | Variant | Matched control |
|---|---:|---:|---:|
| Single | 0.09±0.05 / 0.54±0.06 | −0.47±0.07 / −0.47±0.06 | −0.43±0.05 / −0.43±0.06 |
| Mostly ones | 3.67±0.05 / 4.84±0.05 | 3.68±0.07 / 4.82±0.06 | 3.70±0.06 / 4.89±0.07 |
| One digit | 2.86±0.05 / 2.83±0.05 | 2.85±0.06 / 2.85±0.06 | 2.83±0.07 / 2.80±0.07 |
| Two digits | 3.36±0.04 / 6.12±0.06 | 3.41±0.07 / 6.19±0.05 | 3.44±0.07 / 6.17±0.06 |
| Long tail | 4.03±0.16 / 5.95±0.11 | 4.01±0.05 / 6.23±0.14 | 4.00±0.05 / 6.22±0.11 |
| Repeated letters | 2.76±0.06 / 2.80±0.05 | 2.76±0.06 / 2.78±0.06 | 2.74±0.08 / 2.76±0.06 |
| Few letters | 4.84±0.08 / 5.81±0.07 | 4.75±0.07 / 5.80±0.06 | 4.73±0.07 / 5.78±0.07 |
| Zeros | 4.34±0.05 / 5.38±0.06 | 4.23±0.04 / 5.06±0.07 | 4.41±0.07 / 5.31±0.06 |
| Stretches | 3.83±0.06 / 4.43±0.07 | 3.78±0.05 / 5.81±0.04 | 3.80±0.08 / 5.87±0.08 |
| Both caps | 3.98±0.07 / 3.93±0.10 | 3.58±0.04 / 3.90±0.07 | 3.67±0.07 / 3.85±0.07 |

Local CPython 3.13.18 ran pinned to CPU 3 for one warm-up and 240 timed rounds per set. Each case used fresh processes in alternating A/null/B and B/null/A order. The parent measured user and system CPU with wait4, subtracted the adjacent null script, and checked output bytes outside timing. Negative readings can occur when direct exit saves more time than decoding costs. Totals and paired differences are computed per round before estimating Student's t intervals. The intervals describe local noise on fixed inputs. Official hardware, Python build, hidden data and trimmed scoring may yield different results.

In 60 paired rounds, the public practice case improved from 4.29 ± 0.05 to 3.07 ± 0.04 ms. The full-size case regressed from 3.78 ± 0.04 to 3.91 ± 0.06 ms. See [NOTES.md](NOTES.md) for experiment results, attribution, assumptions and remaining costs.

## Tests

Set PY to the Python 3.13 executable and KIT to the official kit directory. Run from the repository root on Linux with taskset. Choose an available CPU if CPU 3 is unavailable.

```sh
mkdir -p tests/examples/input tests/examples/reference
cp "$KIT"/examples/input/*.in tests/examples/input/
cp "$KIT"/examples/reference/*.out tests/examples/reference/
"$PY" tests/run_public.py
"$PY" tests/verify.py main.py lab/*.py
"$PY" tests/boundaries.py main.py lab/*.py
"$PY" tests/padding.py main.py lab/*.py
"$PY" tests/files.py main.py lab/*.py
for data in train hold fresh variant
do
    "$PY" tests/bench.py --cpu 3 --data "$data" -n 240
done
"$PY" tests/matched.py 3
"$PY" tests/bench.py --cpu 3 --data new -n 240
taskset -c 3 "$PY" tests/startup.py
taskset -c 3 "$PY" tests/parts.py
taskset -c 3 "$PY" tests/costs.py
```

The entry runs as `"$PY" -P -s main.py`. It reads MAKEFUN_INPUT_DIR and MAKEFUN_OUTPUT_DIR with defaults `/input` and `/output`. The public runner uses a fresh input directory per case and publishes checked outputs to MAKEFUN_OUTPUT_DIR or `out/`.

Each retained version passed six public cases, seven edges, 200,000 random short lines, 300 generated lines, 879 boundary cases, 1,740 buffer and cut tests and another 322 file-based runs. The independent decoder compares every byte including the final LF. Tests explicitly reject NUL padding. Seven decimal digits require the entire million-letter allowance, so that width is exercised as a single pair. All shorter widths are tested across cuts. No differences were observed.

## Licence

MIT. See [LICENSE](LICENSE).
