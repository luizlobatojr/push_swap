*This project has been created as part of the 42 curriculum by amalicer, lubatist.*


# Push_swap

## Description

**Push_swap** is an algorithmic project from the 42 curriculum focused on sorting data using two stacks (`a` and `b`) and a restricted set of operations, aiming to generate the smallest possible sequence of instructions.

In this version of the project, we explore algorithmic complexity concretely by implementing **four distinct sorting strategies** (`--simple`, `--medium`, `--complex`, and `--adaptive`) along with a **disorder metric** that evaluates how unsorted the input stack is before any operations are executed. The program can also run in a **benchmark mode** (`--bench`) to report disorder percentage, selected strategy, complexity class, and exact operation counts.

### Contributions

As a group project completed by two learners, responsibilities were shared as follows:

* **`lubatist`**: \[Describe main contributions, e.g., parsing & validation, disorder calculation, medium/complex sorting algorithms, Makefile, testing\].
* **`<partner_login>`**: \[Describe main contributions, e.g., stack data structure & operations, simple & adaptive algorithms, benchmark mode, checker bonus, documentation\].

*(Both learners reviewed, tested, and understand all parts of the codebase.)*

## Instructions

### Prerequisites

* `cc` (GCC or Clang)
* `make`

### Compilation

To compile the mandatory `push_swap` program, run:

```bash
make
```

If you also have the bonus `checker` program, compile it with:

```bash
make bonus
```

Additional `Makefile` rules:

* `make clean`: Removes object files (`.o`).
* `make fclean`: Removes object files and executables.
* `make re`: Recompiles the project from scratch.

### Execution

Run `push_swap` with a list of integers (the first argument is placed at the top of stack `a`):

```bash
./push_swap [options] <integers...>
```

#### Available Options

* `--simple`: Forces the $O(n^2)$ baseline algorithm.
* `--medium`: Forces the $O(n\sqrt{n})$ algorithm.
* `--complex`: Forces the $O(n \log n)$ algorithm.
* `--adaptive`: Uses the disorder-based adaptive algorithm (default behavior when no flag is provided).
* `--bench`: Prints benchmark metrics (disorder %, strategy, complexity class, total and per-operation counts) to `stderr` while keeping the operations stream on `stdout`.

#### Usage Examples

Default execution (`--adaptive`):

```bash
./push_swap 2 1 3 6 5 8
```

Forcing a specific strategy and verifying with `checker_linux`:

```bash
ARG="4 67 3 87 23"
./push_swap --complex $ARG | ./checker_linux $ARG
```

Running with benchmark mode on 500 random numbers:

```bash
ARG=$(shuf -i 0-9999 -n 500 | tr '\n' ' ')
./push_swap --bench $ARG 2> bench.txt | ./checker_linux $ARG
cat bench.txt
```

Error handling examples (outputs `Error\n` to `stderr`):

```bash
./push_swap 0 one 2 3
./push_swap 3 2 3
```

## Algorithm Selection & Justification

### Complexity Model

All stated complexity classes represent the **number of generated Push_swap operations** (`sa`, `sb`, `ss`, `pa`, `pb`, `ra`, `rb`, `rr`, `rra`, `rrb`, `rrr`), rather than classical CPU time complexity in array-based sorting.

### Disorder Metric

Before performing any moves, the program computes a disorder value between `0` and `1`:

* **0.00**: The stack is already sorted in ascending order.
* **1.00**: The stack is in reverse order (worst case).

It inspects every pair `(i, j)` with `i < j` and counts how many times `a[i] > a[j]` (inversions/mistakes), dividing by the total number of pairs.

### Implemented Strategies

1. **Simple Strategy (`--simple`) — $O(n^2)$**

   * **Algorithm:** \[e.g., Min/Max Extraction / Selection Sort adaptation\]
   * **How it works:** Repeatedly locates the smallest element in stack `a`, rotates it to the top using the shortest direction (`ra` or `rra`), pushes it to `b`, and finally pushes all elements back to `a`.
   * **Justification:** Simple, predictable, and has very low overhead on very small or nearly sorted inputs.

2. **Medium Strategy (`--medium`) — $O(n\sqrt{n})$**

   * **Algorithm:** \[e.g., Chunk-based / Block-based Sorting\]
   * **How it works:** Normalizes values into ranks/indices and divides them into $\approx \sqrt{n}$ chunks. Elements are pushed to `b` chunk by chunk, then pulled back to `a` in descending order using optimal rotations.
   * **Justification:** Balances rotation cost and push count well for moderately disordered inputs without the bit-level overhead of Radix.

3. **Complex Strategy (`--complex`) — $O(n \log n)$**

   * **Algorithm:** \[e.g., Radix Sort (LSD) / Quick Sort / Merge Sort adaptation\]
   * **How it works:** \[Briefly describe your chosen $O(n \log n)$ approach, e.g., maps values to 0..n-1 indices and sorts bit by bit from least significant to most significant using `pb` and `ra`, then pushes back with `pa`.\]
   * **Justification:** Scales reliably on large inputs (100 and 500 elements), guaranteeing consistent operation counts within the project benchmarks.

4. **Adaptive Strategy (`--adaptive`) — Default** The adaptive strategy dynamically selects one of the three regimes based on the measured disorder:

   * **Low disorder (`disorder < 0.2`):** Uses the **$O(n^2)$** method, avoiding unnecessary chunking or bit passes when the stack is already close to sorted.
   * **Medium disorder (`0.2 <= disorder < 0.5`):** Uses the **$O(n\sqrt{n})$** method, taking advantage of partial order with moderate partitioning overhead.
   * **High disorder (`disorder >= 0.5`):** Uses the **$O(n \log n)$** method to minimize growth in operations for heavily scrambled stacks.

## Performance Benchmarks

Target thresholds for random inputs:

* **100 numbers:** `< 2000` ops (pass) | `< 1500` (good) | `< 700` (excellent)
* **500 numbers:** `< 12000` ops (pass) | `< 8000` (good) | `< 5500` (excellent)

## Resources

* [Big-O Notation & Algorithmic Complexity (Wikipedia)](https://en.wikipedia.org/wiki/Big_O_notation)
* [Push_swap Visualizer](https://github.com/o-reo/push_swap_visualizer)
* [Radix Sort Explanation](https://en.wikipedia.org/wiki/Radix_sort)
* [Linux Man Pages (`read`, `write`, `malloc`, `free`, `exit`)](https://man7.org/linux/man-pages/)

### AI Usage

AI tools were used during this project as a learning and productivity aid for:

* **Requirement analysis:** Reviewing the project subject (`en.subject.pdf`) and summarizing constraints for strategies, disorder metrics, and benchmark formatting.
* **Conceptual clarification:** Discussing Big-O complexity in the Push_swap operation model and comparing sorting strategies.
* **Documentation:** Structuring, formatting, and proofreading this `README.md`.

All source code, algorithmic implementations, debugging, and peer validation were performed and understood by the authors.
