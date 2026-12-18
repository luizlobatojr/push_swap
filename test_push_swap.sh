#!/usr/bin/env bash
# Testes do push_swap baseados na grelha de avaliação.
# Uso (na raiz do repositório):  bash test_push_swap.sh
# Atenção: corre "make fclean" e "make re" no diretório atual.
# O checker_linux (fornecido no intra) tem de estar na raiz.

PS=./push_swap
REF=./checker_linux
MINE=./checker
TMP=$(mktemp -d)
FAILLOG=./test_failures.log
: > "$FAILLOG"
trap 'rm -rf "$TMP"' EXIT

G=$'\e[32m'; R=$'\e[31m'; Y=$'\e[33m'; B=$'\e[1m'; N=$'\e[0m'
PASS=0; FAIL=0; WARN=0; CRASH=0; SP=0
SUMMARY=()

ok()    { PASS=$((PASS+1)); SP=$((SP+1)); echo "  ${G}[OK]${N}    $1"; }
ko()    { FAIL=$((FAIL+1)); echo "  ${R}[KO]${N}    $1"; echo "$1" >> "$FAILLOG"; }
warn()  { WARN=$((WARN+1)); echo "  ${Y}[AVISO]${N} $1"; }
title() { echo; echo "${B}=== $1 ===${N}"; SP=0; }
# verdict <mínimo> <total> <nome da secção>
verdict() {
	if [ "$SP" -ge "$1" ]; then SUMMARY+=("${G}PASSA${N}  $3 ($SP/$2, mínimo $1)")
	else SUMMARY+=("${R}FALHA${N}  $3 ($SP/$2, mínimo $1)"); fi
}

# run <programa> <args...>  -> $TMP/out, $TMP/err, RC
run() {
	timeout 60 "$@" > "$TMP/out" 2> "$TMP/err" < "${STDIN:-/dev/null}"
	RC=$?
	if [ "$RC" -eq 124 ]; then
		ko "TIMEOUT: $*"
	elif [ "$RC" -ge 128 ]; then
		CRASH=$((CRASH+1)); ko "CRASH (sinal $((RC-128))): $*"
	fi
}
nops()     { grep -c '' "$TMP/out"; }
is_error() { [ "$RC" -lt 124 ] && [ ! -s "$TMP/out" ] && printf 'Error\n' | cmp -s - "$TMP/err"; }
is_empty() { [ "$RC" -lt 124 ] && [ ! -s "$TMP/out" ] && [ ! -s "$TMP/err" ]; }

# sorts "<números>" [flags...] -> 0 se o checker_linux responder OK; OPS = nº de operações
sorts() {
	local nums=$1; shift
	OPS=-1
	run $PS "$@" $nums
	[ "$RC" -eq 0 ] || return 1
	OPS=$(nops)
	[ "$($REF $nums < "$TMP/out" 2>/dev/null)" = "OK" ]
}
# limit "<nome>" "<números>" <bom> <máximo>
limit() {
	if ! sorts "$2"; then ko "$1: não ordena -> $2"
	elif [ "$OPS" -le "$3" ]; then ok "$1: $OPS ops (bom) -> $2"
	elif [ "$OPS" -le "$4" ]; then ok "$1: $OPS ops (aceitável) -> $2"
	else ko "$1: $OPS ops, máximo $4 -> $2"; fi
}
perms() {
	python3 -c "import itertools,sys
for p in itertools.permutations(range(int(sys.argv[1]))): print(*p)" "$1"
}

# ---------------------------------------------------------------- README
title "README.md"
if [ -f README.md ]; then
	ok "README.md existe na raiz"
	first=$(head -n1 README.md | tr -d '\r')
	re='^[*_]This (project|activity) has been created as part of the 42 curriculum by [^ ,*_]+, [^ ,]+[^ ,*_.]\.?[*_]$'
	if [[ $first =~ $re ]]; then
		ok "Primeira linha correta (itálico, 2 logins)"
		[[ $first == *"This activity"* ]] && warn "O subject diz 'project'; 'activity' é o texto da grelha"
	else ko "Primeira linha incorreta: $first"; fi
	for s in Description Instructions Resources; do
		if grep -qiE "^#+.*$s" README.md; then ok "Secção $s"; else ko "Falta a secção $s"; fi
	done
	grep -qwi 'AI' README.md || warn "Não encontrei a explicação do uso de AI"
	grep -qiE 'contribut' README.md || warn "Não encontrei as contribuições de cada um"
	grep -qiE 'adaptive' README.md || warn "Não encontrei a justificação dos algoritmos"
else
	ko "README.md não existe"
fi
if git rev-parse --git-dir > /dev/null 2>&1; then
	n=$(git log --format='%ae' | sort -u | grep -c '')
	if [ "$n" -eq 2 ]; then ok "2 contribuidores no git"
	else warn "$n emails de autor no git (esperados 2; confirmar à mão)"; git shortlog -sne HEAD; fi
fi

# ---------------------------------------------------------------- Norma e Makefile
title "Norminette"
if command -v norminette > /dev/null; then
	if norminette > "$TMP/norm" 2>&1; then ok "Sem erros"
	else ko "Erros de norma (a avaliação pára aqui)"; grep -E 'Error' "$TMP/norm" | head -20; fi
else
	warn "norminette não instalada: correr à mão"
fi

title "Makefile"
if [ ! -f Makefile ]; then echo "${R}Makefile não encontrado. Fim.${N}"; exit 1; fi
for rule in all clean fclean re; do
	if grep -qE "^$rule[[:space:]]*:" Makefile; then ok "Regra $rule"; else ko "Falta a regra $rule"; fi
done
if grep -qE '(^|[^A-Za-z_])NAME[[:space:]]*[:?]?=' Makefile; then ok "Variável NAME"; else ko "Falta NAME"; fi
make fclean > /dev/null 2>&1
make -n > "$TMP/dry" 2>&1
for f in -Wall -Wextra -Werror; do
	if grep -q -- "$f" "$TMP/dry"; then ok "Flag $f"; else warn "Flag $f não visível em make -n"; fi
done
if make > "$TMP/make" 2>&1 && [ -x $PS ]; then ok "make cria push_swap"
else ko "Erro de compilação"; tail -20 "$TMP/make"; exit 1; fi
before=$(stat -c %Y $PS 2>/dev/null || stat -f %m $PS); sleep 1; make > /dev/null 2>&1
after=$(stat -c %Y $PS 2>/dev/null || stat -f %m $PS)
if [ "$before" = "$after" ]; then ok "Sem relink"; else ko "O make faz relink"; fi
if make clean > /dev/null 2>&1 && [ -x $PS ]; then ok "make clean mantém o binário"; else ko "make clean"; fi
if make fclean > /dev/null 2>&1 && [ ! -e $PS ]; then ok "make fclean remove o binário"; else ko "make fclean"; fi
if make re > /dev/null 2>&1 && [ -x $PS ]; then ok "make re"; else ko "make re"; exit 1; fi

HAVE_REF=1
if [ ! -x $REF ]; then
	HAVE_REF=0
	ko "checker_linux em falta ou sem permissão (chmod +x checker_linux)"
	echo "Sem ele não é possível validar a ordenação. Fim."; exit 1
fi

# ---------------------------------------------------------------- Erros
title "Gestão de erros"
for args in "1 abc 3" "1 2 3 2" "1 2147483648 3"; do
	run $PS $args
	if is_error; then ok "Error no stderr: $args"; else ko "Devia dar Error: $args"; fi
done
run $PS
if is_empty; then ok "Sem parâmetros: não mostra nada"; else ko "Sem parâmetros devia não mostrar nada"; fi
verdict 3 4 "Gestão de erros"
for args in "-2147483649" "1 -" "+" "1 2a" "99999999999999999999" "0 -0" "1 01"; do
	run $PS $args
	is_error || warn "Extra: esperava Error com: $args"
done
run $PS ""
[ "$RC" -lt 124 ] && echo "  (argumento vazio \"\": rc=$RC, confirmar que o comportamento faz sentido)"

# ---------------------------------------------------------------- Estratégias
title "Seleção de estratégia"
for f in --simple --medium --complex --adaptive; do
	if sorts "5 4 3 2 1" $f; then ok "$f: $OPS ops"; else ko "$f não ordena 5 4 3 2 1"; fi
done
if sorts "5 4 3 2 1"; then
	cp "$TMP/out" "$TMP/noflag"
	run $PS --adaptive 5 4 3 2 1
	if cmp -s "$TMP/out" "$TMP/noflag"; then ok "Sem flag = --adaptive"; else ko "Sem flag difere de --adaptive"; fi
else
	ko "Sem flag não ordena"
fi
verdict 3 5 "Seleção de estratégia"

# ---------------------------------------------------------------- Já ordenados
title "Entradas já ordenadas"
for args in "42" "2 3" "0 1 2 3" "0 1 2 3 4 5 6 7 8 9"; do
	run $PS $args
	if is_empty; then ok "Nada: $args"; else ko "Devia não mostrar nada: $args"; fi
done
verdict 3 4 "Entradas ordenadas"

# ---------------------------------------------------------------- 3 e 5 números
title "3 números (todas as permutações)"
while read -r p; do limit "3 números" "$p" 3 5; done < <(perms 3)
verdict 6 6 "3 números"

title "5 números (exemplos da grelha)"
for p in "1 5 2 4 3" "5 1 4 2 3" "3 5 1 4 2"; do limit "5 números" "$p" 12 15; done
verdict 3 3 "5 números (exemplos)"
echo "  Extra: as 120 permutações..."
bad=0; max=0
while read -r p; do
	if ! sorts "$p"; then bad=$((bad+1)); echo "não ordena: $p" >> "$FAILLOG"
	elif [ "$OPS" -gt 15 ]; then bad=$((bad+1)); echo "$OPS ops: $p" >> "$FAILLOG"; fi
	[ "$OPS" -gt "$max" ] && max=$OPS
done < <(perms 5)
if [ "$bad" -eq 0 ]; then ok "120/120 corretas, pior caso $max ops"
else warn "$bad permutações falham ou passam 15 ops (ver $FAILLOG)"; fi

# ---------------------------------------------------------------- Benchmark
title "Modo --bench e desordem (não é eliminatório)"
if sorts "5 4 3 2 1" --bench --simple; then ok "stdout só com instruções válidas"; else ko "stdout inválido com --bench"; fi
run $PS --bench --simple 5 4 3 2 1
cp "$TMP/err" "$TMP/bench"
sed 's/^/      /' "$TMP/bench"
grep -qE '[0-9]+([.,][0-9]+)?[[:space:]]*%' "$TMP/bench" && ok "Mostra a desordem" || ko "Falta a percentagem de desordem"
grep -qi 'simple' "$TMP/bench" && ok "Mostra a estratégia" || ko "Falta o nome da estratégia"
grep -qE 'O\(' "$TMP/bench" && ok "Mostra a complexidade" || ko "Falta a classe de complexidade"
grep -qi 'total' "$TMP/bench" && ok "Mostra o total" || warn "Não encontrei o total de operações"
for op in sa sb ss pa pb ra rb rr rra rrb rrr; do
	grep -qw "$op" "$TMP/bench" || warn "Contagem de $op não aparece"
done
disorder() {
	run $PS --bench $1
	grep -oE '[0-9]+([.,][0-9]+)?[[:space:]]*%' "$TMP/err" | head -1 | tr -d ' %' | tr ',' '.'
}
d=$(disorder "1 2 3 4 5")
awk -v d="$d" 'BEGIN{exit !(d!="" && d<1)}' && ok "Ordenado: $d%" || ko "Ordenado devia dar ~0%, deu '$d'"
d=$(disorder "5 4 3 2 1")
awk -v d="$d" 'BEGIN{exit !(d!="" && d>99)}' && ok "Invertido: $d%" || ko "Invertido devia dar ~100%, deu '$d'"

# ---------------------------------------------------------------- 100 e 500
# big <n> <intervalo> <execuções> <limite> <bom> <excelente>
big() {
	local i nums
	for i in $(seq 1 "$3"); do
		nums=$(shuf -i 1-"$2" -n "$1" | tr '\n' ' ')
		if ! sorts "$nums"; then ko "$1 números, execução $i: não ordena -> $nums"
		elif [ "$OPS" -ge "$4" ]; then ko "$1 números: $OPS ops (limite < $4) -> $nums"
		elif [ "$OPS" -lt "$6" ]; then ok "$OPS ops (excelente)"
		elif [ "$OPS" -lt "$5" ]; then ok "$OPS ops (bom)"
		else ok "$OPS ops (passa)"; fi
	done
}
title "100 números"
big 100 500 3 2000 1500 700
verdict 3 3 "100 números"

title "500 números"
big 500 1000 2 12000 8000 5500
verdict 2 2 "500 números"

# ---------------------------------------------------------------- Comparação
title "Comparação de estratégias (50 números)"
nums=$(shuf -i 1-200 -n 50 | tr '\n' ' ')
declare -A C
for f in --simple --medium --complex --adaptive; do
	if sorts "$nums" $f; then ok "$f: $OPS ops"; C[$f]=$OPS; else ko "$f não ordena -> $nums"; fi
done
if [ -n "${C[--simple]}" ] && [ -n "${C[--complex]}" ]; then
	[ "${C[--complex]}" -lt "${C[--simple]}" ] || warn "--complex não usa menos operações que --simple"
fi

# ---------------------------------------------------------------- Memória
title "Memória (valgrind)"
if command -v valgrind > /dev/null; then
	for args in "5 4 3 2 1" "1 abc" "1 1" "1 2147483648" "42" \
		"$(shuf -i 1-500 -n 100 | tr '\n' ' ')" "--bench 3 2 1"; do
		valgrind --leak-check=full --show-leak-kinds=all --error-exitcode=99 \
			--errors-for-leak-kinds=all $PS $args > /dev/null 2> "$TMP/vg"
		if [ $? -ne 99 ]; then ok "Sem leaks: ${args:0:40}"; else ko "Leaks/erros: ${args:0:60}"; fi
	done
else
	warn "valgrind não instalado: verificar memória à mão"
fi

# ---------------------------------------------------------------- Live coding
title "Live coding: --count-only (correr depois de implementado)"
run $PS --count-only 3 2 1
if grep -qxE '[0-9]+' "$TMP/out" && [ "$(nops)" -eq 1 ]; then
	for args in "3 2 1" "1 2 3" "5 1 4 2 3" "$(shuf -i 1-500 -n 100 | tr '\n' ' ')"; do
		run $PS $args; want=$(nops)
		run $PS --count-only $args; got=$(cat "$TMP/out")
		# entrada ordenada: aceita "0" ou nada
		if [ "${got:-0}" = "$want" ]; then ok "count-only = $want"
		else ko "count-only deu '$got', esperado $want: ${args:0:40}"; fi
	done
else
	echo "  (ainda não implementado, ignorado)"
fi

# ---------------------------------------------------------------- Bónus
title "Bónus: checker (só conta se o obrigatório estiver perfeito)"
make bonus > /dev/null 2>&1
if [ -x $MINE ]; then
	# chk <esperado: OK|KO|ERR> "<números>" "<instruções com \n>" "<nome>"
	chk() {
		printf "$3" > "$TMP/in"
		STDIN="$TMP/in" run $MINE $2
		if [ "$1" = ERR ]; then
			is_error && ok "$4" || ko "$4: esperava Error"
		else
			[ "$(cat "$TMP/out")" = "$1" ] && ok "$4" || ko "$4: esperava $1, deu '$(cat "$TMP/out")'"
		fi
	}
	echo " Erros:"; SP=0
	chk ERR "1 abc 3" "" "parâmetro não numérico"
	chk ERR "1 2 1" "" "duplicado"
	chk ERR "1 2147483648" "" "maior que MAXINT"
	run $MINE; is_empty && ok "sem parâmetros" || ko "sem parâmetros devia não mostrar nada"
	chk ERR "3 2 1" "xx\n" "instrução inexistente"
	chk ERR "3 2 1" " sa\n" "espaço antes"
	chk ERR "3 2 1" "sa \n" "espaço depois"
	chk ERR "3 2 1" "  sa  \n" "espaços antes e depois"
	verdict 8 8 "Bónus: erros do checker"

	echo " KO e OK:"; SP=0
	chk KO "0 9 1 8 2 7 3 6 4 5" 'sa\npb\nrrr\n' "teste KO da grelha"
	chk KO "3 2 1" "" "lista vazia, não ordenado"
	chk KO "1 2 3" 'pb\n' "stack b não vazia"
	chk OK "0 1 2" "" "teste OK sem instruções"
	chk OK "0 9 1 8 2" 'pb\nra\npb\nra\nsa\nra\npa\npa\n' "teste OK da grelha"
	verdict 5 5 "Bónus: testes KO/OK"

	echo " Comparação aleatória com o checker_linux:"
	ops=(sa sb ss pa pb ra rb rr rra rrb rrr); diff=0
	for i in $(seq 1 200); do
		nums=$(shuf -i 1-50 -n $((RANDOM % 8 + 2)) | tr '\n' ' ')
		if [ $((i % 2)) -eq 0 ]; then
			$PS $nums > "$TMP/in" 2>/dev/null
		else
			: > "$TMP/in"
			for _ in $(seq 1 $((RANDOM % 15))); do echo "${ops[RANDOM % 11]}" >> "$TMP/in"; done
		fi
		a=$($REF $nums < "$TMP/in" 2>&1)
		b=$(timeout 10 $MINE $nums < "$TMP/in" 2>&1)
		[ "$a" = "$b" ] || { diff=$((diff+1)); echo "checker difere: $nums | $(tr '\n' ' ' < "$TMP/in")" >> "$FAILLOG"; }
	done
	[ "$diff" -eq 0 ] && ok "200/200 iguais" || ko "$diff diferenças em 200 (ver $FAILLOG)"
else
	echo "  (sem ./checker, ignorado)"
fi

# ---------------------------------------------------------------- Resumo
title "Resumo"
for line in "${SUMMARY[@]}"; do echo "  $line"; done
echo
echo "  OK: $PASS   KO: $FAIL   Avisos: $WARN   Crashes: $CRASH"
[ "$CRASH" -gt 0 ] && echo "  ${R}Houve crashes: pela grelha, a nota final é 0.${N}"
[ "$FAIL" -gt 0 ] && echo "  Detalhes das falhas em $FAILLOG"
cat <<'EOF'

  A verificar à mão:
   [ ] Os 2 alunos estão presentes e há relatório
   [ ] Ambos explicam e defendem qualquer parte do código
   [ ] README: descrição, instruções, recursos, uso de AI, algoritmos e contribuições
   [ ] Explicação de simple O(n²), medium O(n√n), complex O(n log n) e adaptive
   [ ] --count-only feito ao vivo em menos de 10 minutos
   [ ] Memória sem anomalias (top), se não houver valgrind
EOF
[ "$FAIL" -eq 0 ]
