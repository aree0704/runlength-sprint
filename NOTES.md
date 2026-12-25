# Revision 4 experiments

The idea of using the line as a struct format came from public practice board titles, relayed by the entrant. No other entrant's code was read. The reference for this round is the unmodified third entry in lab/third.py. The previous entry lab/second.py is preserved too.

## Cost of the third decoder

Seed 48263971, pinned to CPU 3. Times in microseconds **summed over all blocks of one line**, median of 61 instrumented runs. Build and call split itemgetter construction and application. Sparse covers the remaining single-digit arithmetic, mapping and isolated long counts. Write covers buffered calls inside the loop. Imports and compilation are separate per-process estimates. Faults are counts.

| Kind | Blocks | Cut | Fields | Letters | Slices | Struct | Build | Call | Pack | NUL | Sparse | Write | Minor | Imports | Compile |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Single |1|0.4|0.2|0.3|0.3|0|0|0|0|0|5.0|0.7|84|0|441|
| Ones |51|7.8|70.6|202.4|36.7|1873.2|241.8|613.5|459.0|9.1|0|156.4|263|203|441|
| Digit |49|6.6|68.1|128.1|33.5|0|0|0|0|0|2800.3|171.7|199|0|441|
| Double |61|9.3|83.6|218.8|46.8|1595.1|210.5|520.3|334.9|15.4|0|284.8|279|203|441|
| Tail |44|9.3|61.5|193.4|43.2|1671.4|216.4|540.1|772.3|14.2|0|287.7|373|203|441|
| Repeat |49|6.1|67.1|127.3|31.2|0|0|0|0|0|2738.1|143.2|201|0|441|
| Few |55|8.6|76.7|340.4|43.8|2112.8|244.0|613.5|945.4|13.8|0|222.3|273|203|441|
| Zeros |51|8.8|70.8|179.7|42.6|1815.0|243.2|617.9|942.8|13.6|0|285.6|270|203|441|
| Stretches |51|8.1|69.6|138.4|40.6|1347.0|188.8|478.7|583.7|12.9|571.4|254.5|283|203|441|
| Caps |50|7.3|68.7|132.9|35.0|36.2|4.8|10.7|20.6|0.7|3524.0|295.6|267|203|441|
| Sum |462|72|637|1662|354|10451|1350|3395|4059|80|9639|2103|2493|1424|4414|

The columns cannot reconstruct the competition score. The hot probe subtracts clock overhead, groups object destruction with later calls and excludes input, setup, final flush and shutdown. CPU timings below include the whole program and subtract the null control. Minor faults are mean increments over null in 80 alternating fresh-process pairs per kind, with zero major faults. Fault handling overlaps the other timings. First writes to anonymous pages cost about 1.08 µs extra per page in a separate 256-page test. Multiplying by all 2,493 faults gives an indicative 2.68 ms, not a direct measurement of fault handling. Some faults are file-backed. In 50 direct pairs per kind the final entry reduced minor faults by about 567 across the suite, including 113 on caps.

The imports column covers the two optional packing imports. Across 300 rounds the combined increment was 203 ± 75 µs. Separate increments for struct, _struct, operator and _operator were 249, 202, 281 and 30 µs. Direct exit saved 1.27 ± 0.07 ms per process.

## Where the optimization went

- **Format parsing** was the largest measured component at 10.45 ms. None of the 302 dense blocks reused a format or letter sequence within its line. Explicit byte-order prefixes cost about the same. Removing explicit ones with two safe replacements on the ones block saved 0.38 ns per pair in parsing but required 12.04 ns per pair to prepare. Even an all-implicit format took about 16 ns per field. We kept direct parsing and focused on preventing marginal blocks from needing it. On caps only one block had needed packing, bringing the entire import and allocation cost with it.
- **Sparse decoding** took 9.64 ms. We tried selecting strings and joining them, then tested 48 size and distance combinations across four affected kinds. With 8 KiB blocks, a 96-byte lookahead for the next multidigit count took 12.69 ms across the four versus 12.67 with no lookahead in a repeat sweep. The first exploratory sweep allowed the final sentinel to count as a neighbor. Both the full-process candidate and the corrected sweep exclude that sentinel. Locally slicing a single block, raising the threshold from 32 to 48 and using little-endian conversion proved more useful as a group.
- **Translation and slicing** now use a single marker or format pass per block. The third entry materialized a full-line format before marking sparse blocks. The whole-letter alternative added a field count and another large allocation. With an initial buffer length of 5,000, padding requires at least three extra digits in one field. Every packed block already has more than 48 extra digits, so this length bound eliminates no checks. Searching precomputed markers for four digits cost 0.71–3.37 ns per pair versus 0.03–0.09 for the output NUL check. Always check the output.
- **Output sizing** targeted 16 KiB by dividing that target by the previous dense block's expansion ratio, clamped to 1,536–8,192 input bytes. Sparse blocks reset the estimate. This lost to fixed 4 KiB cuts. The estimate can overshoot on a sudden long count. A single run is always kept intact.
- **Compilation** was measured in process by compiling full sources in seven groups of 400. Ten compilations took 4.41 ms for third and 4.21 for final side by side. A separate sweep gave 4.62 for third, 4.62 for local, 2.79 for simple, 4.95 for gap, 4.67 for output, 4.36 for lean and higher, 4.48 for little, 4.40 for direct, 4.39 for three, 4.41 for once and 4.32 for rebuild. Window, pure, small, unbuffered and writer took 4.27, 4.34, 4.26, 4.25 and 4.28 ms. The dense-only version saved roughly 1.8 ms of compilation and lost 2.02 ms on digit and repeat alone, including startup. The sparse branch earns its space. These are full-source comparisons, so small deltas include surrounding changes and noise.

## Whole-process comparisons

CPU milliseconds, one warm-up then the indicated number of rounds. Each row ran against third in alternating order on the new training seed only. The last column is the paired candidate minus third with a 95% interval. Improvements are negative. Differences between rows are approximate and cannot be added.

| Idea | Rounds | Single | Ones | Digit | Double | Tail | Repeat | Few | Zeros | Stretches | Caps | Sum | Difference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Select |210|-0.42|3.80|3.09|3.37|4.01|3.18|4.78|4.40|4.04|3.99|34.24|0.85±0.21|
| Local |240|-0.49|3.66|2.87|3.34|3.98|2.67|4.71|4.42|3.78|3.87|32.82|-0.55±0.19|
| Whole |190|-0.45|3.88|3.05|3.61|4.21|2.89|5.06|4.50|3.93|4.11|34.79|1.76±0.29|
| Simple |220|-0.41|3.52|3.70|3.09|3.71|3.85|4.53|4.06|3.72|3.94|33.72|0.52±0.26|
| Gap |200|-0.38|3.91|2.76|3.47|4.11|2.69|5.04|4.45|4.15|4.06|34.26|1.18±0.18|
| Output |205|-0.43|4.16|2.76|3.43|4.07|2.71|4.91|4.35|3.90|3.92|33.78|0.69±0.14|
| Lean |265|-0.50|3.63|2.75|3.33|3.95|2.70|4.66|4.22|3.73|3.85|32.31|-0.86±0.20|
| Higher |300|-0.49|3.58|2.77|3.34|3.96|2.59|4.60|4.30|3.75|3.54|31.94|-1.11±0.15|
| Little |230|-0.46|3.68|2.71|3.41|4.04|2.64|4.64|4.29|3.71|3.51|32.17|-1.13±0.18|
| Direct |235|-0.47|3.64|2.73|3.31|3.97|2.61|4.65|4.31|3.67|3.44|31.87|-1.21±0.18|
| Three |235|-0.52|3.60|2.81|3.29|3.94|2.66|4.71|4.20|3.55|3.55|31.81|-1.12±0.18|
| Once |290|-0.50|3.67|2.67|3.29|4.01|2.60|4.64|4.27|3.73|3.45|31.82|-1.25±0.17|
| Rebuild |202|-0.49|3.84|2.71|3.38|4.16|2.63|4.74|4.44|3.83|3.37|32.60|-0.83±0.39|
| **Aligned** |235|-0.47|3.57|2.61|3.26|3.96|2.55|4.60|4.23|3.63|3.34|31.29|-1.58±0.14|
| Window |260|-0.51|3.58|2.64|3.29|4.02|2.52|4.65|4.27|3.68|3.35|31.49|-1.53±0.14|
| Pure |285|-0.52|3.69|2.54|3.29|4.01|2.48|4.66|4.29|3.69|3.40|31.53|-1.52±0.16|
| Small |270|-0.48|3.79|2.65|3.41|4.07|2.52|4.76|4.44|3.67|3.35|32.19|-0.95±0.18|
| Unbuffered |310|-0.47|3.69|2.63|3.32|4.00|2.50|4.67|4.29|3.72|3.38|31.73|-1.48±0.17|
| Writer |312|-0.45|3.66|2.68|3.38|4.03|2.56|4.73|4.41|3.72|3.42|32.15|-1.17±0.16|

Select joined selected strings. Local translated each block. Whole sliced a global letter sequence. Simple removed sparse handling. Gap and Output tested the lookahead and size estimator. Lean simplified retries and file handling. Higher moved the switch and used local indexing. Little combined little-endian arithmetic with compact indices. Direct retained ASCII indices. Three used 3 KiB and a limit of 40. Once avoided the second translation. Rebuild reused a selector and format while rebuilding buffers from scratch. Aligned used one local slice for sparse processing and empty bytes in unused buffer slots. It was retained. The last five tried appending the final field code, skipping pure markers, smaller 1,250-byte sources, raw input and a 32 KiB writer. None reliably improved on Aligned.

## Limits and next experiments

The synthetic distributions follow the brief with assumptions. Double and tail have 84,000 pairs each. Other long lines use 100,000. The reciprocal tail stops at 20,000. Caps distributes the missing length using 300 random weights. Zeros gives 80% of its zero-containing draws to two-digit multiples of ten for a mean near 91 before adding whole thousands. The variant uses 94% for a mean near 62.3, and draws the three common letters with probability 95% instead of 99%. Matched uses the variant seed with ordinary settings.

1. Measure whether short repeated subformats inside a block can amortize parsing after counting the extra calls.
2. Measure how much of sparse time goes to integer conversion versus character expansion on exact observed span lengths.
3. Try separate thresholds before and after the first packing import, using fresh training seeds to estimate how often a late block pays for that import.
