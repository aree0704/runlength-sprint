# Revision 3 experiments

## Origin

The idea of using the input as a struct format came from titles on the public practice board, as relayed by the entrant in the revision instructions. No rival code was read. The implementation here combines that observation with the previous decoder's byte arithmetic and character map.

## Training measurements

Each row compares a whole program with lab/second.py on CPU 3 in alternating order. Times are mean CPU milliseconds after subtracting the adjacent null process. The last column is candidate minus second in that experiment with a 95% paired interval. Negative differences favor the candidate. The warm-up is excluded. Between-row changes include drift and interactions, so they only estimate individual contributions.

| Idea | Rounds | Single | Ones | Digit | Double | Tail | Repeat | Few | Zeros | Stretches | Caps | Sum | Difference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Initial |260|-0.28|3.88|4.09|3.47|3.98|4.03|5.01|4.58|4.33|4.38|37.47|-4.65 ± 0.23|
| Five |250|-0.43|3.70|3.90|3.14|11.66|3.81|4.88|4.50|4.24|4.20|43.60|1.63 ± 0.28|
| Grow |300|-0.34|3.80|3.95|3.36|4.06|4.04|4.76|4.34|4.12|4.14|36.23|-5.83 ± 0.16|
| Cached |210|-0.30|5.64|5.84|5.12|5.35|5.79|6.72|6.21|5.94|6.11|52.42|10.62 ± 0.21|
| Into |210|-0.13|4.24|4.48|3.86|4.22|4.52|5.23|4.86|4.60|4.69|40.56|-1.12 ± 0.20|
| Step |200|-0.39|3.70|3.91|3.32|4.38|3.90|4.83|4.38|4.17|4.24|36.44|-5.35 ± 0.18|
| Mix |280|-0.11|4.13|3.43|3.87|4.17|3.46|5.40|4.82|3.77|4.52|37.46|-4.40 ± 0.19|
| Span |260|0.03|5.16|3.22|4.69|4.95|3.10|6.29|5.72|3.27|4.12|40.55|-1.31 ± 0.27|
| Hybrid |300|0.00|4.54|3.33|3.94|4.42|3.17|5.58|5.25|4.78|4.16|39.17|-2.93 ± 0.14|
| List |320|-0.27|3.67|3.91|3.29|3.84|3.91|4.77|4.28|4.20|4.31|35.89|-6.11 ± 0.17|
| Repack |320|-0.48|3.80|4.10|3.21|4.08|4.04|4.85|4.48|4.14|4.29|36.52|-5.18 ± 0.15|
| Retry |300|-0.42|3.39|3.66|3.13|3.86|3.65|4.57|4.07|4.01|3.86|33.78|-8.57 ± 0.24|
| Eight |240|-0.47|3.95|3.85|3.15|4.38|3.90|4.97|4.38|4.09|4.07|36.27|-5.54 ± 0.18|
| Join |220|-0.42|3.77|4.10|3.79|4.51|3.99|5.09|4.73|4.38|4.64|38.56|-3.26 ± 0.17|
| POSIX |240|-0.40|3.60|3.80|3.26|3.93|3.78|4.57|4.15|4.03|4.03|34.74|-7.04 ± 0.22|
| Lazy |300|-0.44|3.68|2.89|3.37|4.13|2.76|4.73|4.30|3.96|3.61|32.98|-8.78 ± 0.16|
| Geometric |260|-0.49|3.74|2.87|3.39|4.01|2.75|4.32|3.88|3.65|32.87|-9.07 ± 0.20|
| Island |220|-0.36|4.44|3.17|3.65|4.37|3.17|5.14|6.87|3.88|4.06|38.40|-3.41 ± 0.21|
| Map |170|-0.55|3.95|4.25|3.55|4.33|4.20|4.99|4.49|4.43|4.39|38.03|-4.04 ± 0.21|
| Comprehension |180|-0.47|4.02|4.30|3.57|4.39|4.19|5.07|4.60|4.55|4.52|38.74|-3.43 ± 0.19|
| Short |300|-0.41|3.41|3.65|3.11|3.80|3.64|4.42|4.04|3.98|3.91|33.56|-8.43 ± 0.17|
| **Dynamic** |320|-0.49|3.69|2.87|3.41|3.98|2.75|4.77|4.31|3.88|3.61|32.77|-9.05 ± 0.18|
| 3 KiB |300|-0.43|3.62|2.85|3.30|3.91|2.81|4.69|4.31|3.73|4.01|32.80|-8.43 ± 0.14|
| 6 KiB |300|-0.46|4.11|2.79|3.43|4.07|2.72|5.15|4.62|4.14|3.60|34.16|-7.95 ± 0.25|
| 6 KiB, limit 16 |300|-0.46|4.10|2.82|3.43|4.05|3.35|5.18|4.52|4.14|4.27|35.39|-7.14 ± 0.42|
| Lazy short table |220|-0.47|3.64|2.83|3.27|3.94|2.73|4.63|4.21|3.84|3.53|32.13|-9.13 ± 0.17|
| Skip pure marks |220|-0.42|3.72|2.74|3.37|3.99|2.71|4.69|4.31|3.90|3.59|32.61|-9.32 ± 0.36|
| 16 KiB writer |220|-0.46|3.84|3.09|3.65|4.08|2.93|5.14|4.54|4.13|3.90|34.86|-8.88 ± 0.54|
| Count fields |260|-0.59|3.90|2.77|3.57|4.19|2.78|5.08|4.53|4.08|3.48|33.79|-8.67 ± 0.39|
| Ratio |260|-0.51|3.68|2.84|3.44|3.97|2.77|4.77|4.32|3.89|3.60|32.77|-9.01 ± 0.20|

## Decisions

- **Keep Struct instances.** The initial 20,000-byte tuple table and 4 KiB blocks improved double and tail substantially. Formats varied too much for the module cache. Reusing a bytearray with pack_into required a buffer and offset argument in addition to expanding the tuple.
- **Keep checked growth.** Five used 5,000 bytes and redid every affected block pair by pair. That cost 11.66 ms on tail alone. Grow reused a larger table after a retry. Step combined a larger table with a Python fallback. The final version multiplies the buffers by four on each failed pack. No guess about a maximum run length affects correctness.
- **Keep list indexing with itemgetter.** On the same stored indices a list took 6.16 ns per item, a tuple 7.76 ns and a dictionary 8.96 ns. Both map and a comprehension lost in fresh processes. Retry constructs the arguments and Struct in the call expression. Repack kept the selector and bound pack method and used larger blocks.
- **Keep buffered incremental output.** Joining the decoded blocks cost an extra full output allocation. Direct POSIX reads sized by fstat plus one raw write per block also lost. A smaller write buffer showed no reliable gain.
- **Keep 4 KiB batches.** In-process sweeps from 128 bytes to 64 KiB favored 8 KiB across nine long lines. Whole-process tests favored 4 KiB over 8 KiB with the same retry logic. The 3 KiB and 6 KiB hybrids scaled their extra-digit limits to 24 and 48. Lowering the latter to 16 slowed caps. Scaling the cutoff for a short last block did not help.
- **Keep the per-block choice and delayed imports.** Mix used bulk decoding only for completely regular blocks. Span scanned for uninterrupted runs, and Island split off dense clusters. Both made extra passes on mixed lines. Hybrid combined a density decision with eager allocation. Lazy builds long strings and loads the packing modules only on the first dense block. Short compiles quickly but loses on mostly single-digit data. Dynamic combines the lazy path with geometric growth.
- **Drop the last five variations.** The short-run table built on demand appeared fastest in isolation. A direct 360-round paired test against Dynamic saved 0.152 ± 0.164 ms, inconclusive. Skipping the marker pass on pure blocks did not show a clear gain against the paired control. Counting fields added a scan. The smaller writer and proportional threshold also failed to improve reliably.

## Where the time went

On six representative training blocks, tests/parts.py measured format compilation at 17.1–21.4 ns per pair. With a tuple table, creating and applying the selector took about 10.1 ns, including about 2.5 ns to turn the input bytes into indices. Packing an existing tuple took 4.3–8.8 ns per pair. Expanding it into pack_into took 7.3–12.3 ns. Searching a completed block for zero took 0.05–0.10 ns per pair. These component timings overlap and exclude startup. Testing all six standard byte-order prefixes including the default showed little effect on string fields.

Across 300 rounds the incremental import costs over an early-exit OS command were 279 ± 51 µs for struct, 250 ± 67 µs for _struct, 293 ± 45 µs for operator and 80 ± 41 µs for _operator. The two direct imports together took 265 ± 41 µs. Early exit saved 1.27 ± 0.05 ms. The two directory lookups together cost 1.16 µs. In-process compilation took 278 µs for Short, 450 µs for Dynamic and 459 µs for the previous entry.

## Generator assumptions

The rules give 868,001 pairs overall. We assigned 84,000 each to double and tail, and 100,000 to each remaining long line. The reciprocal tail is capped at 20,000. Random weights distribute the missing letters across 300 pairs on caps. Lines outside the stated bounds or missing a required count width are redrawn.

Uniform sampling among eligible numbers containing zero has mean 255 and would usually exceed the decoded cap. We give 80% of these draws to two-digit multiples of ten for a mean of 91 before the additional whole thousands. The variant uses 94% for a mean of 62.3, and draws from the common three letters with probability 95% instead of 99%. Only the training seed was used for tuning. See [README.md](README.md) for confirmation results and reproduction commands.

## Three next experiments

1. Measure a compact format representation that avoids parsing the decimal widths twice.
2. Explore selecting dense arguments in groups with fewer temporary references.
3. Compare per-block decisions based on the spacing of long counts using new training seeds.
