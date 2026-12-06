*This project has been created as part of the 42 curriculum by amalicer, lubatist.*

# push_swap

## Description

Sort a stack of distinct integers using a second stack and the eleven
*Push_swap* operations (`sa sb ss pa pb ra rb rr rra rrb rrr`), printing the
shortest sequence we can find. The program embeds four strategies, selectable at
runtime, plus a benchmark mode. The bonus `checker` validates an operation list.

| Selector | Strategy | Class (in Push_swap operations) |
|---|---|---|
| `--simple` | selection sort (min extraction) | O(n²) |
| `--medium` | sliding-window chunk sort, ≈ √n chunks | O(n√n) |
| `--complex` | binary LSD radix sort on ranks | O(n log n) |
| `--adaptive` (default) | picks a method from the measured disorder | O(n²) / O(n√n) / O(n log n) |

### Contributions

- **amalicer**: stacks, operations, parsing, `--simple`, `--complex`, bench mode, Makefile.
- **lubatist**: chunk sort, quick/insertion strategies, adaptive dispatcher, checker, tests.

(Replace the logins above and in the 42 headers before submitting.)

## Instructions

```
make            # builds ./push_swap
make bonus      # builds ./checker
make clean | fclean | re
tests/run_tests.sh 100 20      # random tests, every strategy, verified by ./checker
```

```
./push_swap [--simple|--medium|--complex|--adaptive] [--bench] 2 1 3 6 5 8
ARG="4 67 3 87 23"; ./push_swap --complex $ARG | ./checker $ARG       # OK
./push_swap --bench $ARG 2> bench.txt >/dev/null
```

Behaviour: no argument → no output. Invalid input (non-integer, out of `int`
range, duplicates, unknown or repeated strategy flag) → `Error\n` on stderr.
Each argument may also hold several space-separated numbers (`"3 2 1"`).
`--bench` prints on **stderr**: disorder (2 decimals), strategy / class, total
operations and the count per operation.

## Algorithms and justification

All inputs are first replaced by their **rank** (0…n-1), so every algorithm
works on a permutation. All moves are executed on real stacks (circular buffers,
every operation O(1)) and then recorded. A final **peephole pass** merges
`ra+rb→rr`, `rra+rrb→rrr`, `sa+sb→ss`, cancels inverse pairs (`pa pb`,
`ra rra`, …) and does so even across operations on the other stack, which commute.

**Disorder** = inversions / pairs, computed before any move (O(n²) comparisons,
not operations). Thresholds are compared with exact integers (`mistakes·5 < pairs`).

**Simple, O(n²)** – while `a` is not sorted, rotate (shortest way) the minimum to
the top and `pb`; then `pa` everything. Each of ≤ n extractions costs ≤ n/2
rotations + 2 pushes → ≤ n²/2 + 2n ops. Already-sorted input costs 0.

**Medium, O(n√n)** – a window of c ≈ n/10 (n ≤ 150) or 0.055·n ranks slides
upwards: elements inside the window are pushed to `b` (the lowest ones are sent
to the bottom with `rb`), the nearest one (either direction) is always chosen.
Then the maximum is repeatedly rotated to the top of `b` and `pa`'d. With
k ≈ √n windows phase 1 costs O(n·k) rotations and phase 2 O(n·n/k) ⇒ O(n√n).
Window size was tuned empirically (n=100 and n=500) for the benchmarks.

**Complex, O(n log n)** – LSD radix on ranks, one bit per pass: ⌈log₂ n⌉ passes,
each ≤ n (`pb`/`ra`) + n (`pa`) operations. Stops early once `a` is sorted.

**Adaptive** – measures disorder `d` and chooses:

| Regime | Methods | Why / bound |
|---|---|---|
| `d < 0.2` | *insertion with finger*: `pb` each element into `b`, kept cyclically sorted; `b` is rotated only as far as the insertion point from the previous one | nearly sorted input arrives next to the previous insertion point ⇒ ~O(n + inversions) ops, ≤ n²/2 + 2n worst case ⇒ O(n²) |
| `0.2 ≤ d < 0.5` | best of {chunk sort, quicksort} | both ≤ O(n√n) |
| `d ≥ 0.5` | best of {recursive quicksort, radix} | both O(n log n) |

*Quicksort on stacks*: the top *m* elements of a stack hold a contiguous rank
range. They are split at the median rank (exact, since ranks are known) between
the stacks, the upper half is sorted in `a`, then the lower half is brought
from `b`. Each recursion level costs ≤ 3n ops (split, restore rotations,
pushes) and the depth is ⌈log₂ n⌉ ⇒ O(n log n) ops, O(n) extra space (stack `b`
plus O(log n) recursion). Running a constant number of candidates keeps the
class; the shortest result is printed. For n ≤ 8 (constant size) every method
is also tried.

*Thresholds 0.2 / 0.5*: dictated by the subject; they split the expected disorder
of random input (≈ 0.5, σ≈0.03 for n=100) between the O(n√n) and O(n log n)
regimes, and 0.2 corresponds to ≤ 10 % of all pairs inverted, where finger insertion
beats every global method.

**Space**: O(n) (two stacks of capacity n+1, the operation list, the rank array).

### Measured results (random inputs, checked with the provided checker)

| Strategy | n=100 avg (max) | n=500 avg (max) |
|---|---|---|
| simple | ≈ 1470 (1570) | ≈ 32500 |
| medium | ≈ 600 (700) | ≈ 5570 (5860) |
| complex | ≈ 1005 | ≈ 6730 |
| adaptive | ≈ 635–665 (≈ 730) | ≈ 5130 (5210) |

Targets: 100 numbers < 700 and 500 numbers < 5500 on average are met; a few
high-disorder samples at n=100 land slightly above 700 (always < 1500 / < 2000).

## Resources

- Push_swap subject (42), Knuth, *The Art of Computer Programming vol. 3* (sorting).
- Cormen et al., *Introduction to Algorithms* (quicksort, radix sort, complexity).
- Common community write-ups on chunk/radix approaches to push_swap.

**AI usage**: an AI assistant generated the first version of the code structure,
the peephole optimiser, the algorithms and this README, and helped run
benchmarks / norminette. Both learners must read, understand and be able to
explain every part before the defence.
