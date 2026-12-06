# Passo a passo: como criar o projeto push_swap

Guia na ordem em que o projeto foi construído. Cada passo diz **o que fazer**, **porquê** e **como testar** antes de avançar.

---

## Passo 0 — Perceber o enunciado

- Tens duas pilhas, `a` (com números sem duplicados) e `b` (vazia).
- Só podes usar 11 operações: `sa sb ss pa pb ra rb rr rra rrb rrr`.
- O programa `push_swap` imprime a lista de operações que ordena `a` (menor no topo), uma por linha.
- Quatro estratégias selecionáveis por flag:
  - `--simple`: O(n²)
  - `--medium`: O(n√n)
  - `--complex`: O(n log n)
  - `--adaptive` (por defeito): escolhe conforme o **disorder**
- `--bench` imprime métricas no **stderr**.
- Erros: `Error\n` no stderr (não inteiro, fora do `int`, duplicados, flag inválida).
- Bónus: programa `checker` que lê operações do stdin e escreve `OK` / `KO` / `Error`.
- Regras de código: C, Norm, sem variáveis globais, Makefile sem relink, funções externas só `read write malloc free exit`.
- Metas: 100 números < 700 ops (excelente), 500 números < 5500 ops (excelente).

---

## Passo 1 — Estrutura de pastas

```
push_swap/
├── Makefile
├── README.md
├── include/        push_swap.h  checker_bonus.h
├── libft/          mini libft própria (+ Makefile)
├── src/            código do push_swap
├── bonus/          checker (*_bonus.c)
└── tests/          run_tests.sh
```

```bash
mkdir -p push_swap/{include,libft,src,bonus,tests}
```

---

## Passo 2 — Mini libft

Só o necessário (já que `printf` não é permitido):
`ft_strlen`, `ft_strcmp`, `ft_isdigit`, `ft_putstr_fd`, `ft_putnbr_fd`.
Cria `libft/Makefile` com `all clean fclean re` e gera `libft.a`.

**Teste:** `make -C libft` compila sem warnings.

---

## Passo 3 — Tipos de dados (`push_swap.h`)

Define:

- `t_op` — enum das operações (`SA, SB, SS, PA, PB, RA, RB, RR, RRA, RRB, RRR, OP_NONE`).
- `t_stack` — **buffer circular** `{int *data; int cap; int head; int size;}`.
  - Assim `ra`, `rra`, `pa`, `pb`, `sa` são todas **O(1)**.
- `t_ops` — vetor dinâmico de operações geradas (dobra a capacidade com `malloc` + cópia, sem `realloc`).
- `t_ctx` — contexto `{a, b, ops}` passado a todas as estratégias.
- `t_opts` — flags + números lidos.
- `t_res` — resultado (contexto vencedor, nome/classe da estratégia, disorder).

> Porquê buffer circular? Com listas ligadas o `rra` seria O(n); com array simples, `ra` seria O(n).

---

## Passo 4 — Pilhas e operações

1. `stack.c`: `stack_init`, `stack_free`, `stack_at(i)`, `stack_push`, `stack_pop`.
   - Capacidade `n + 1` para haver sempre um slot livre no `rotate`.
2. `stack_rot.c`: `stack_swap`, `stack_rotate`, `stack_reverse`.
3. `apply.c`: `apply_op(a, b, op)` executa uma operação (sem `switch`, que a Norm proíbe: usa `if`).
4. `ops_buf.c`:
   - `ops_add` (acrescenta ao vetor),
   - `ctx_init` / `ctx_free`,
   - `exec(ctx, op)` = **executa na pilha real + regista**.
5. `ops_name.c`: converte `op ↔ texto` com uma tabela de largura fixa (`"sa  sb  ss  pa  ..."`).

**Ideia-chave:** as estratégias nunca simulam; manipulam as pilhas reais via `exec`. Se o algoritmo estiver errado, o resultado final é errado, por isso o `checker` apanha tudo.

---

## Passo 5 — Parsing e validação

- `args_utils.c`
  - `count_tokens`: quantos números tem um argumento (aceita `"3 2 1"`).
  - `parse_token`: converte com sinal opcional e **deteta overflow** (`-2147483648…2147483647`). Rejeita `"-"`, `"+"`, `"1a"`, `""`.
- `args.c`: percorre `argv`; argumentos que começam por `--` são flags (`--simple`, `--medium`, `--complex`, `--adaptive`, `--bench`); dois seletores de estratégia → `Error`.
- `rank.c`: **normaliza para ranks 0…n-1** com merge sort + pesquisa binária; **duplicados são detetados aqui** (vizinhos iguais após ordenar).

> Trabalhar com ranks simplifica todos os algoritmos: o resultado é sempre uma permutação de 0…n-1.

**Teste:**
```bash
./push_swap 1 a        # Error
./push_swap 1 1        # Error
./push_swap 2147483648 # Error
./push_swap ""         # Error
./push_swap            # (nada)
```

---

## Passo 6 — Disorder

```
disorder = pares (i<j) com a[i] > a[j]  /  total de pares
```
- `disorder.c`: dois ciclos, devolve `mistakes` e `pairs` (inteiros).
- Calculado **antes** de qualquer movimento.
- Comparar limiares com inteiros, sem `double`:
  - `< 0.2` ⇔ `mistakes * 5 < pairs`
  - `< 0.5` ⇔ `mistakes * 2 < pairs`

---

## Passo 7 — Helpers de movimento (`moves.c`)

- `shortest(pos, size)`: devolve rotação com sinal (positivo = `ra`/`rb`, negativo = `rra`/`rrb`), escolhendo o caminho mais curto.
- `rot_a(c, k)` / `rot_b(c, k)`: aplica `k` rotações.
- `top_a`, `top_b`.

Em `stack_utils.c`: `is_sorted`, `top_sorted(s, m)`, `min_pos`.

---

## Passo 8 — As estratégias

### 8.1 `--simple` — O(n²) — `sort_simple.c`
Seleção: enquanto `a` não está ordenada, leva o mínimo ao topo pelo caminho mais curto e faz `pb`; no fim `pa` em tudo. Já ordenada = 0 operações.

### 8.2 `--medium` — O(n√n) — `sort_chunk.c`
Janela deslizante de ranks de tamanho `c ≈ √n`-ish:
1. Enquanto `a` não está vazia: vai buscar o elemento da janela (`rank ≤ i + c`) **mais próximo** (topo ou fundo) e faz `pb`; se for dos mais pequenos (`rank ≤ i`), `rb` para o fundo de `b`.
2. Depois, traz sempre o **máximo** de `b` ao topo (caminho mais curto) e `pa`.

Afina `c` testando valores (aqui: `n/10` para n ≤ 150, `0.055·n` acima).

### 8.3 `--complex` — O(n log n) — `sort_radix.c`
Radix LSD binário nos ranks: para cada bit, `ra` se o bit é 1, `pb` se é 0; depois `pa` em tudo. Para cedo se `a` já ficou ordenada.

### 8.4 Quicksort em pilhas — `sort_quick.c`
Para o `adaptive`. Segmento do topo com ranks contíguos `[lo, lo+m)`:
- `qa`: divide pela mediana (`pb` os menores, `ra` os maiores, `rra` para repor), ordena a metade alta em `a`, depois traz a baixa de `b`.
- `qb`: espelho (`pa` os maiores, `rb` os menores, `rrb` para repor).
- Casos base `m ≤ 2`; segmento já ordenado → salta.

### 8.5 Inserção com "dedo" — `sort_insert.c`
Para baixo disorder: `pb` cada elemento para `b`, mantido **ciclicamente ordenado** (maior no topo). Só se roda `b` até ao ponto de inserção (a partir de onde ficou a última inserção) → em listas quase ordenadas quase não há rotações. No fim roda `b` até o máximo ficar no topo e `pa` em tudo.

---

## Passo 9 — Otimizador (peephole) — `opt_combine.c` + `optimize.c`

Corre sobre a lista de operações **depois** de a estratégia terminar:

| Par | Resultado |
|---|---|
| `ra` + `rb` | `rr` |
| `rra` + `rrb` | `rrr` |
| `sa` + `sb` | `ss` |
| `ra` + `rra`, `pa` + `pb`, `sa` + `sa`… | cancelam |
| `rr` + `rra` | `rb` |

Truque: operações sobre pilhas diferentes **comutam**, por isso o merge também funciona com operações do outro stack pelo meio (ex.: `ra sb rb` → `rr sb`).

---

## Passo 10 — Modo adaptativo — `solve.c`

```
disorder < 0.2          → inserção com dedo                 (O(n²))
0.2 ≤ disorder < 0.5    → melhor de {chunk, quicksort}      (≤ O(n√n))
disorder ≥ 0.5          → melhor de {quicksort, radix}      (O(n log n))
n ≤ 8                   → experimenta todos (tamanho constante)
```
- `try_sorter(r, f)`: cria um contexto novo, corre `f`, otimiza, e guarda se for **mais curto** que o melhor até agora.
- Correr um número constante de candidatos não muda a classe de complexidade.
- Cada flag (`--simple`, etc.) força apenas o seu algoritmo.

---

## Passo 11 — Saída e benchmark

- `output.c`: junta tudo num buffer e faz `write` (rápido, trata escritas parciais).
- `bench.c` (stderr):
```
[bench] disorder: 49.93%
[bench] strategy: Adaptive / O(n√n)
[bench] total_ops: 7997
[bench] sa: 0  sb: 0  ss: 0  pa: 500  pb: 500
[bench] ra: 4840  rb: 1098  rr: 0  rra: 0  rrb: 1059  rrr: 0
```
  A percentagem usa aritmética inteira (`mistakes*10000/pairs`).
- `main.c`: sem argumentos → sai calado; erro → `Error\n` em stderr, `return 1`; libertar tudo.

---

## Passo 12 — Makefile

- Regras: `$(NAME) all clean fclean re` e `bonus`.
- Flags `-Wall -Wextra -Werror`; objetos em `obj/`; `libft` compilada pelo seu Makefile.
- **Sem relink:** objetos como dependências; correr `make` duas vezes tem de dizer *Nothing to be done*.
- `bonus` constrói `checker` reutilizando os objetos comuns (stack, ops, parsing).

---

## Passo 13 — Bónus: `checker`

1. `read_bonus.c`: lê **todo o stdin** para um buffer que cresce (evita variáveis estáticas/globais).
2. `checker_bonus.c`: parte por `\n`; cada linha tem de ser uma operação válida, **terminada por `\n`**, senão `Error` (stderr).
3. Aplica com `apply_op` (sem registar) e no fim: `OK` se `a` ordenada e `b` vazia, senão `KO`.
4. Sem argumentos: não faz nada.

```bash
./checker 3 2 1 0 <<< $'rra\npb\nsa\nrra\npa'   # OK
./checker 3 2 one 0                              # Error
```

---

## Passo 14 — Testes

```bash
# correção contra o checker fornecido e o teu
ARG=$(shuf -i 0-9999 -n 100 | tr '\n' ' ')
./push_swap $ARG | ./checker_linux $ARG
./push_swap $ARG | ./checker $ARG

# desempenho
./push_swap $ARG | wc -l
tests/run_tests.sh 100 20      # todas as estratégias
tests/run_tests.sh 500 10
```

Verifica também:
- **Casos pequenos:** 1, 2, 3, 5 números; já ordenado (0 ops); ordem inversa; negativos; `INT_MIN`/`INT_MAX`.
- **Erros:** duplicados, letras, overflow, `""`, flags repetidas.
- **Memória:** `valgrind --leak-check=full ./push_swap --adaptive $ARG >/dev/null`.
- **Norma:** `pip install norminette && norminette src include libft bonus`.

Metas: 100 números < 700 ops, 500 números < 5500 ops (em média).

---

## Passo 15 — Afinar o desempenho

Por ordem do que mais rende:
1. **Usar `rr`/`rrr`** (otimizador, passo 9).
2. **Escolher sempre o caminho mais curto** (`shortest`).
3. **Tamanho da janela** do chunk: varrer valores e medir média em muitas execuções.
4. **Escolher o elemento mais próximo** da janela (topo ou fundo).
5. **Candidatos múltiplos** no adaptativo: guardar o mais curto.
6. Medir sempre com **muitas amostras** (a média em 1 execução engana: a variação é ±100 ops).

---

## Passo 16 — Cabeçalho 42 e Norm

- Todo `.c`/`.h` precisa do **cabeçalho 42** (no VS Code/Vim, extensão "42 Header").
- Norm: ≤ 25 linhas por função, ≤ 5 funções por ficheiro, ≤ 4 parâmetros, ≤ 5 variáveis locais, declarações no topo, sem `for`/`switch`/ternário, tabs.
- Quando uma função cresce: parte em `static` auxiliares ou agrupa parâmetros numa `struct`.

---

## Passo 17 — README.md (obrigatório)

Primeira linha em itálico:
`*This project has been created as part of the 42 curriculum by <login1>, <login2>.*`

Secções: **Description**, **Instructions**, **Resources** (incluir como a IA foi usada), contribuição de cada elemento, e a **justificação dos algoritmos** (limiares 0.2/0.5, técnicas por regime, argumento de complexidade em tempo e espaço).

---

## Passo 18 — Entrega e defesa

- Faz `make fclean` antes de fazer `git add` (não enviar binários/`.o`).
- Os dois elementos têm de estar presentes e saber explicar **qualquer** parte do código.
- Prepara respostas para: porquê buffer circular? como é calculado o disorder? porque é o radix O(n log n)? como juntas `ra`+`rb`? porque são os limiares 0.2 e 0.5?
- Pode ser pedida uma pequena modificação ao vivo (por ex. mudar o tamanho da janela ou um limiar).

---

### Checklist final

- [ ] `make` não faz relink e não tem warnings
- [ ] `make bonus` gera `checker`
- [ ] `norminette` sem erros
- [ ] `valgrind` sem leaks
- [ ] 100 nºs < 700 e 500 nºs < 5500 em média, `OK` no checker
- [ ] Erros no stderr com `Error\n`
- [ ] README completo, logins corretos
- [ ] Sem variáveis globais e só funções permitidas
