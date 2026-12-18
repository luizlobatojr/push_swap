#!/bin/bash

run_test()
{
    ARG="$1"

    RESULT=$(./push_swap $ARG | ./checker_linux $ARG)

    if [ "$RESULT" = "OK" ]; then
        echo "PASS: $ARG"
    else
        echo "FAIL: $ARG"
    fi
}

run_test "1 2 3 4"
run_test "4 3 2 1"
run_test "3 0 2 1"
run_test "-10 100 -50 0"
run_test "5 1 4 2 3"
run_test "42 -42"
