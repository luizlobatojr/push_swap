
#!/bin/bash

set -euo pipefail

TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT

if [ ! -x ./push_swap ] || [ ! -x ./checker_linux ]; then
    echo "Erro: push_swap ou checker_linux não encontrado."
    exit 1
fi

RESULTS="$TMP_DIR/results.csv"
echo "size,disorder,test,strategy,operations,real_disorder" \
    > "$RESULTS"

SIZES=(3 5 10 20 50 100 500)
DISORDERS=(0.05 0.35 0.75)
STRATEGIES=(simple medium complex adaptive)

echo "SIZE | DISORDER | TEST | STRATEGY | OPS | CHECKER"

for n in "${SIZES[@]}"
do
    for disorder in "${DISORDERS[@]}"
    do
        for test in $(seq 1 20)
        do
            ARG=$(python3 - "$n" "$disorder" "$test" <<'PY'
import random
import sys

n = int(sys.argv[1])
ratio = float(sys.argv[2])
seed = int(sys.argv[3])

random.seed(seed + n * 100)

max_inv = n * (n - 1) // 2
remaining_inv = round(ratio * max_inv)

available = list(range(n))
permutation = []

for i in range(n):
    capacity = n - i - 1
    future_capacity = capacity * (capacity - 1) // 2
    low = max(0, remaining_inv - future_capacity)
    high = min(capacity, remaining_inv)
    digit = random.randint(low, high)

    permutation.append(available.pop(digit))
    remaining_inv -= digit

print(" ".join(str(x + 1) for x in permutation))
PY
)

            read -r -a ARGS <<< "$ARG"

            for strategy in "${STRATEGIES[@]}"
            do
                ./push_swap --bench --"$strategy" "${ARGS[@]}" \
                    > "$TMP_DIR/operations.txt" \
                    2> "$TMP_DIR/benchmark.txt"

                ./checker_linux "${ARGS[@]}" \
                    < "$TMP_DIR/operations.txt" \
                    > "$TMP_DIR/checker.txt"

                if ! grep -qx "OK" "$TMP_DIR/checker.txt"; then
                    echo "ERRO: $n elementos, $disorder, $strategy"
                    exit 1
                fi

                OPS=$(wc -l < "$TMP_DIR/operations.txt")

                TOTAL=$(awk '/total_ops/ {print $3}' \
                    "$TMP_DIR/benchmark.txt")

                REAL_DISORDER=$(awk '/disorder:/ {print $3}' \
                    "$TMP_DIR/benchmark.txt")

                if [ -z "$TOTAL" ] || [ "$OPS" != "$TOTAL" ]; then
                    echo "ERRO: contador divergente."
                    exit 1
                fi

                if [ -z "$REAL_DISORDER" ]; then
                    echo "ERRO: disorder não encontrado no benchmark."
                    exit 1
                fi

                printf "%4s | %8s | %4s | %-8s | %5s | OK\n" \
                    "$n" "$disorder" "$test" "$strategy" "$OPS"

                echo "$n,$disorder,$test,$strategy,$OPS,$REAL_DISORDER" \
                    >> "$RESULTS"
            done
        done
    done
done

echo
echo "========== ESTATISTICAS =========="

awk -F, '
NR > 1 {
    key = $1 "," $2 "," $4

    sum[key] += $5

    if (!(key in min) || $5 < min[key])
        min[key] = $5

    if (!(key in max) || $5 > max[key])
        max[key] = $5

    disorder_sum[key] += $6
    count[key]++
}
END {
    for (key in sum)
    {
        printf "%-20s media: %8.1f min: %6d max: %6d disorder_real: %.2f%%\n",
            key, sum[key] / count[key], min[key], max[key],
            disorder_sum[key] / count[key]
    }
}
' "$RESULTS"

echo
echo "Todos os testes foram concluidos."
