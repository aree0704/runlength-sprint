# Revision 2 experiments

## Training measurements

Every candidate ran in alternating order with lab/first.py on CPU 3. The ten kind columns and sum are mean net CPU milliseconds. The last column is candidate minus first in that comparison with a 95% paired interval. Negative differences favor the candidate. Round counts exclude one warm-up.

| Idea | Rounds | Single | Ones | Digit | Double | Tail | Repeat | Few | Zeros | Stretches | Caps | Sum | Difference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Identical |220|-0.54|5.65|3.61|8.35|6.93|3.44|7.02|6.50|7.17|4.76|52.88|0.02 ± 0.20|
| 2 KiB blocks |240|-0.42|6.19|3.83|8.93|7.33|3.74|7.61|6.98|6.66|5.19|56.04|2.99 ± 0.18|
| Span search |260|-0.41|5.97|3.72|8.60|7.04|3.60|7.18|6.67|5.63|5.16|53.17|0.60 ± 0.18|
| Carry |250|-0.18|6.04|3.91|6.92|7.15|3.74|7.49|6.77|7.62|5.04|54.49|1.30 ± 0.22|
| Wide |250|-0.26|5.94|3.86|8.00|7.14|3.66|8.26|6.75|7.46|5.00|55.81|2.66 ± 0.20|
| Chunk joins |300|-0.47|5.63|3.64|7.62|7.33|3.46|6.96|6.68|7.69|4.76|53.30|0.23 ± 0.14|
| Stream |320|-0.45|5.13|3.15|6.52|6.44|3.07|6.12|5.70|6.70|3.98|46.37|-6.77 ± 0.15|
| Mix |320|-0.45|5.10|3.12|6.46|6.38|3.07|6.13|5.75|4.99|4.12|44.67|-8.11 ± 0.15|
| ASCII text |340|0.72|6.34|4.32|7.65|7.67|4.29|7.34|6.90|6.18|5.45|56.86|3.59 ± 0.17|
| UTF-8 text |320|-0.49|5.13|3.17|6.53|6.43|3.07|6.16|5.73|4.99|4.23|44.96|-7.96 ± 0.16|
| Index |340|-0.51|5.06|3.18|6.54|6.37|3.14|6.22|5.69|4.99|4.28|44.94|-9.01 ± 0.18|
| Base |280|-0.53|5.13|3.09|6.49|6.32|3.00|6.10|5.71|4.98|4.09|44.37|-8.93 ± 0.16|
| Whole count |220|-0.52|5.16|3.16|6.61|6.47|3.13|6.36|5.76|6.74|4.23|47.10|-6.00 ± 0.21|
| Disable GC |260|-0.46|5.15|3.09|6.41|6.41|3.13|6.17|5.68|5.01|4.13|44.70|-8.09 ± 0.14|
| Bytes join |180|-0.53|5.49|3.07|6.64|5.95|3.08|6.41|5.81|5.04|4.11|45.07|-8.23 ± 0.17|
| Raw I/O |210|-0.47|5.17|3.23|6.46|6.30|3.31|6.13|5.62|5.19|5.02|45.95|-7.67 ± 0.25|
| Large |300|-0.52|4.99|3.10|6.43|6.60|3.03|5.93|5.50|4.98|4.13|44.18|-9.18 ± 0.18|
| Early |300|-0.50|4.83|2.79|6.11|6.29|2.73|5.72|5.41|4.66|3.79|41.82|-11.64 ± 0.22|
| Precompute |320|-0.44|4.68|2.78|6.03|6.24|2.73|5.75|5.25|4.46|3.74|41.22|-11.72 ± 0.18|
| Omit slice |300|-0.40|4.81|2.65|6.58|6.18|2.64|6.01|5.87|4.49|3.70|42.52|-10.76 ± 0.21|
| 16 KiB |320|-0.45|4.72|2.78|6.12|5.90|2.75|5.75|5.22|4.46|3.77|41.04|-12.26 ± 0.16|
| Eager |210|-0.45|5.91|2.77|7.72|7.19|2.74|7.07|6.43|4.58|3.89|47.85|-5.04 ± 0.23|
| Big endian |320|-0.46|4.70|2.82|6.13|5.96|2.74|5.82|5.32|4.44|3.81|41.28|-12.80 ± 0.24|
| Release integers |180|-0.47|4.68|2.73|6.04|6.04|2.72|5.68|5.16|4.45|3.72|40.76|-12.42 ± 0.24|
| 16 KiB output buffer |180|-0.46|4.64|2.80|6.04|5.88|2.83|5.70|5.21|4.61|3.97|41.24|-12.17 ± 0.21|
| Prefill cache |180|-0.31|4.77|2.83|6.52|5.94|2.76|6.18|5.21|4.54|3.85|42.29|-11.03 ± 0.19|
| 32-byte search |240|-0.47|4.71|2.74|6.10|5.92|2.71|5.68|5.19|4.46|3.71|40.75|-12.20 ± 0.17|
| 12 KiB batch |240|-0.41|4.70|2.73|6.09|6.03|2.71|5.72|5.32|4.53|3.75|41.17|-12.09 ± 0.17|

## What changed

- **Drop fixed 2 KiB blocks.** Repeating the density decision on each block saved 0.49 ms on stretches but added work on every other long kind. A search for the next long uninterrupted span saved 1.50 ms on stretches by itself. Keep that search only on sparse input.
- **Drop the second addition.** The carry experiment splits counts of 1 through 9 into two parts of at most five letters. Four remaining codes per letter cover 10 through 13. A mark identifies unsupported counts for exact fallback. It saved 1.56 ms on double. Compilation grew from 404 to 660 µs per launch, enough to lose the gain over ten launches.
- **Drop wide items.** On fixed two-digit samples, splitting and mapping cost 58.4 ns per item. An unsigned 16-bit view and list lookup cost 26.3 ns, an array and lookup 24.1 ns, and unpacking and mapping 29.3 ns. Padding one-digit counts, building the lookup table and handling longer numbers reduced the double gain to 0.45 ms. Few lost 1.22 ms. The one-digit view was already slower than splitting. Taking every second byte cost about 0.33 ns per item and is used on regular spans.
- **Keep streaming.** Joining small chunks and then joining the results still lost 0.23 ms. Writing each batch to a buffered binary file removed the final whole-output join and encode. Stream saved 6.77 ms against first. Mix added the span search and stride slicing for 8.11 ms total savings.
- **Keep binary output with text joins.** ASCII text loaded an additional codec on this interpreter. UTF-8 was already loaded but offered no clear improvement. Joining bytes favored tail while losing time overall. Raw reads and writes hurt caps with its many separate runs. Disabling cyclic collection also lost to base.
- **Keep the prefix decision for this revision.** Whole-line counting at a similar threshold lost the regular spans of stretches. The choice never changes the input grammar or count handling. The 32-byte search offered no clear advantage over 80 bytes against the paired reference.
- **Keep packing in batches.** Large tried 32 KiB output batches after whole-line packing. Early moved the cut before the integer operations and used 24 KiB batches. This limits temporary integer and list sizes together. The 16 KiB choice helped tail. Removing the initial input slice hurt double and zeros. A 12 KiB batch and a smaller output buffer each failed to improve the paired savings.
- **Keep the small letter and count tables.** The first byte determines both values without division. Index tested this in the text version. Precompute combined it with early packing. Building a set per batch added a traversal. Prefilling all 234 short runs lost on double and few. Fill the cache on demand.
- **Keep the original byte order and normal lifetimes.** Two further 360-round direct comparisons against the 16 KiB version gave differences of -0.013 ± 0.118 ms for big endian and +0.012 ± 0.154 ms for deleting the two integers immediately after addition.

Differences between successive rows include machine drift and interactions between choices. They only estimate individual contributions. The lab retains the original, the plain baseline and selected experiments.

## Startup and I/O

In 100 rounds of short commands the empty command averaged 9.156 ± 0.060 ms. Importing os added 48 ± 60 µs, adding the character map decoder cost 42 ± 51 µs and early exit saved 1.237 ± 0.080 ms. Importing and disabling cyclic collection added 83 ± 60 µs to the early exit command. The 16 KiB decoder compiled in 476 µs in process against 4 µs for the null script. The two directory lookups with defaults cost 1.15 µs combined. Raw and buffered reads averaged 10 and 15 µs on caps, writes including removal 166 and 176 µs.

## Data and measurement limits

The public description fixes 868,001 pairs in total but leaves the two shorter long lengths unspecified. We assigned 84,000 each to double and tail and 100,000 to each other long line. Single draws a count from several valid sizes. The tail uses the integer part of a reciprocal uniform draw capped at 20,000. Random weights share the remaining letters across 300 runs for both caps. The generator redraws long lines outside the specified output range or missing a required digit width.

Uniform sampling among numbers containing zero from 10 through 500 has mean 255. At a 5% frequency that would typically exceed the decoded cap. The main generator gives 80% of those draws to the two-digit multiples of ten, giving mean 91 before the extra whole thousands. The variant raises that weight to 94% for mean 62.3. It draws from the three common letters with probability 95% instead of 99% before excluding the previous letter. Other draws can also pick one of those letters.

Only the train seed was used for choosing the implementation. After freezing it we ran the original holdout, a fresh seed, a variant and a same-seed control. Only few and zeros differed between the last two sets. The first three sets took 41.12, 40.96 and 41.85 ms. The last two took 42.98 and 43.87 ms and both saved about 10.5 ms over first. Stretches had 4,063, 4,048, 4,027, 4,017 and 4,017 separators in the samples, respectively. The last two missed the sparse path. [README.md](README.md) gives full paired measurements, limitations and commands.

## Next experiments

1. Compare a small number of distributed samples against the prefix using new training seeds with varied stretch boundaries.
2. Measure whether an isolated long count can bypass splitting and joining in the sparse path.
3. Test a compact two-digit expansion inside a batch and account for compilation separately.
