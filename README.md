# Run-length decoding with local struct formats and byte arithmetic
[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/aree0704/runlength-sprint/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/leaderboard)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/aree0704/runlength-sprint/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

## Method

Read the input as bytes. From the current letter, move forward 4,096 bytes or to the final LF, whichever comes first. If the proposed cut is inside a decimal count, advance to the next letter or LF. Delete digits in this chunk to get its letters. Subtract twice the number of letters from the chunk length to count the decimal digits beyond the first in each pair.

- **More than 48 extra digits.** Shift the slice by one byte and translate each letter or LF to the format code s. For example, `a3b12\n` gives `3s12s`. Load Struct and itemgetter on first use, select one prepared byte string for each letter, and pack the fields in C. Retry with larger buffers if the result contains NUL.
- **At most 48 extra digits.** Mark the positions of letters and digits. Find adjacent digits to locate longer counts. Decode the intervening one-digit spans with wide integer addition and a character map. Expand individual longer counts directly.

Each block creates just the translation it uses. The previous entry created a full-line format and a second set of markers for sparse blocks. Output goes through a 64 KiB binary buffer. The program closes the file before direct exit.

## Why it is exact

Every chunk contains complete pairs. The byte at its right boundary closes the last format field, then starts the next chunk if it is a letter. The shifted format therefore contains exactly one width per argument, even for adjacent equal letters. A single pair contributes at most six extra digits, so itemgetter always receives multiple indices on this path and returns a tuple.

Each string field copies exactly its requested width, padding a short buffer with zero bytes. Only lowercase letters can appear in the decoded data, so NUL detects every case of padding. No bytes from a failed attempt are written. Buffer lengths grow from 5,000 to 20,000, 80,000, 320,000 and at most 1,280,000, which covers every valid count.

On the sparse path each letter is marked s and each digit d, including input letters literally named d or s, which both become s. The final sentinel `sdd` closes a trailing count and provides a match beyond the chunk. The first dd begins at the first digit of the next multidigit count. Subtracting one gives its letter position, or the chunk length for the sentinel. Every preceding pair occupies exactly two bytes, so stride-two slices separate letters and digits. Empty spans are valid.

With zero-based letter index i and digit d from 1 through 9, the two translated bytes add to 9i + d − 1. This lies between 0 and 233. No carry reaches the next byte, and the explicit little-endian conversion length preserves zero codes for a1. The character map produces d copies of letter i. For a longer count the next s marks the exact end of its decimal text. The loop resumes at that letter. One LF is appended after all chunks.

## CPU results

Net user plus system CPU in milliseconds, means ± approximate 95% confidence intervals. Each set has ten lines with 868,001 pairs in total. Only seed 48263971 was used for tuning in this round. The last seed was timed after all other sets. The 29 ms target remains unmet.

| Set | Seed | Fourth | Third | Paired saving |
|---|---:|---:|---:|---:|
| Tune | 48263971 | 31.59±0.15 | 33.21±0.16 | 1.620±0.165 |
| Holdout | 9786329 | 31.83±0.18 | 33.39±0.17 | 1.555±0.162 |
| Variant | 3041927 | 31.80±0.17 | 32.83±0.16 | 1.035±0.148 |
| Matched | 3041927 | 31.69±0.16 | 32.75±0.16 | 1.053±0.148 |
| Last | 75812063 | 31.69±0.20 | 32.88±0.19 | 1.194±0.167 |

The tables give **fourth / third** in milliseconds. The largest holdout saving came from the case at both limits. The long tail regressed on that set by about 0.12 ms.

| Kind | Tune | Holdout | Last |
|---|---:|---:|---:|
| Single | -0.46±0.04/-0.47±0.05 | -0.50±0.05/-0.50±0.05 | -0.48±0.04/-0.42±0.06 |
| Mostly ones | 3.64±0.04/3.73±0.05 | 3.62±0.05/3.74±0.05 | 3.64±0.05/3.74±0.06 |
| One digit | 2.63±0.05/2.84±0.04 | 2.63±0.05/2.87±0.06 | 2.64±0.08/2.86±0.07 |
| Two digits | 3.27±0.05/3.41±0.05 | 3.36±0.05/3.44±0.05 | 3.36±0.08/3.48±0.09 |
| Long tail | 3.98±0.05/4.01±0.05 | 4.14±0.09/4.02±0.04 | 3.98±0.08/3.98±0.07 |
| Repeated letters | 2.60±0.04/2.79±0.04 | 2.55±0.05/2.73±0.06 | 2.57±0.06/2.75±0.06 |
| Few letters | 4.62±0.05/4.77±0.05 | 4.63±0.05/4.77±0.07 | 4.59±0.06/4.70±0.08 |
| Zeros | 4.24±0.06/4.35±0.05 | 4.30±0.05/4.41±0.05 | 4.27±0.06/4.36±0.07 |
| Stretches | 3.68±0.06/3.82±0.04 | 3.73±0.05/3.84±0.06 | 3.77±0.07/3.86±0.06 |
| Both caps | 3.38±0.06/3.95±0.07 | 3.37±0.05/4.06±0.05 | 3.34±0.06/3.57±0.06 |

| Kind | Variant | Matched |
|---|---:|---:|
| Single | -0.54±0.04/-0.48±0.04 | -0.48±0.04/-0.47±0.04 |
| Mostly ones | 3.63±0.06/3.70±0.06 | 3.62±0.05/3.70±0.05 |
| One digit | 2.66±0.04/2.85±0.03 | 2.62±0.05/2.79±0.05 |
| Two digits | 3.29±0.04/3.40±0.04 | 3.32±0.04/3.39±0.04 |
| Long tail | 4.07±0.05/4.00±0.05 | 3.98±0.06/4.02±0.06 |
| Repeated letters | 2.59±0.05/2.82±0.06 | 2.56±0.06/2.80±0.06 |
| Few letters | 4.67±0.05/4.76±0.05 | 4.63±0.06/4.71±0.05 |
| Zeros | 4.18±0.04/4.28±0.05 | 4.35±0.06/4.41±0.05 |
| Stretches | 3.79±0.06/3.83±0.05 | 3.75±0.05/3.83±0.04 |
| Both caps | 3.45±0.05/3.66±0.06 | 3.34±0.05/3.59±0.04 |

The local interpreter was CPython 3.13.18 on CPU 3. After one warm-up the benchmark ran 360 rounds per set, alternating fourth/null/third and third/null/fourth. Each timing came from wait4 on a fresh process. Output was checked outside timing. Net CPU subtracts the neighboring null process. A single pair can have a negative net time because early exit saves more than the decoding costs. Totals and differences are calculated before rounding, per round, with Student intervals. The intervals measure local timing variation on fixed inputs. The official Python build, sealed data, hardware and trimmed scoring have not been verified.

In 160 paired public rounds practice measured 3.00 ± 0.03 against 3.03 ± 0.03 ms, a saving of 0.03 ± 0.04. Large measured 3.33 ± 0.06 against 3.97 ± 0.04 ms, a saving of 0.64 ± 0.07. See [NOTES.md](NOTES.md) for the component profile, all 19 training experiments, generator assumptions and attribution.

## Reproduction

Set PY to the Python 3.13 executable and KIT to the official kit directory. Run from the project root on Linux. Adjust CPU 3 if necessary. The competition entry runs as `"$PY" -P -s main.py` and reads MAKEFUN_INPUT_DIR and MAKEFUN_OUTPUT_DIR with defaults /input and /output.

```sh
mkdir -p .work/r4 tests/examples/input tests/examples/reference
cp "$KIT"/examples/input/*.in tests/examples/input/
cp "$KIT"/examples/reference/*.out tests/examples/reference/
"$PY" tests/run_public.py
"$PY" tests/verify.py main.py lab/*.py
"$PY" tests/boundaries.py main.py lab/*.py
"$PY" tests/padding.py main.py lab/*.py
"$PY" tests/threshold.py main.py lab/*.py
"$PY" tests/files.py main.py lab/*.py
taskset -c 3 "$PY" tests/startup.py
taskset -c 3 "$PY" tests/blockcost.py
taskset -c 3 "$PY" tests/options.py
taskset -c 3 "$PY" tests/options.py main.py lab/third.py
taskset -c 3 "$PY" tests/spacing.py
taskset -c 3 "$PY" tests/public_cpu.py
for data in tune hold variant matched last
do
    "$PY" tests/round4.py --cpu 3 --data "$data" -n 360
done
```

The public runner gives every invocation a fresh input folder and saves checked answers in MAKEFUN_OUTPUT_DIR or out/. The round4 driver uses the alternating benchmark in tests/bench.py with [the third entry](lab/third.py) as its default comparator.

Each of the 12 retained programs passed 6 public cases, 7 edge cases, 200,000 short random lines, 300 generated lines, 879 boundary cases, 1,740 buffer and cut checks, 896 threshold checks and 322 additional file-based runs. There were zero differences against the expected output, including the final LF. Tests explicitly reject NUL bytes. Counts of one to six digits cross proposed cuts. Seven digits exhaust the output allowance in a single pair.

## Licence

MIT. See [LICENSE](LICENSE).
