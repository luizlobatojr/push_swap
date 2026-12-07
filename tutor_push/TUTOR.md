# Tutor push_swap: guia de utilização

`tutor_push_swap.py` guia a construção do `push_swap` em C, um exercício de cada vez, e valida cada passo. São 88 exercícios e só avança quando o atual passa.

## Requisitos

- Linux ou WSL (o Windows nativo não é suportado; macOS não foi testado)
- Python 3.8 ou superior
- `cc`, `make` e `nm`
- `valgrind` (recomendado)

No Ubuntu ou Debian:

```bash
sudo apt install build-essential valgrind python3
```

## Início rápido

1. Copie `tutor_push_swap.py` para a raiz do projeto.
2. Execute:

```bash
python3 tutor_push_swap.py
```

3. Leia o enunciado, escreva o código no ficheiro indicado e carregue em `Enter` para testar.

## Menu

| Tecla | Ação |
|---|---|
| `Enter` ou `t` | Testar o exercício atual |
| `d` | Mostrar a dica seguinte |
| `e` | Repetir o enunciado |
| `s` | Ver o progresso por fase |
| `q` | Sair |

## Opções da linha de comandos

| Opção | Ação |
|---|---|
| `--check` | Testa o exercício atual uma vez (devolve 0 se passar, 1 se falhar) |
| `--status` | Mostra o progresso |
| `--hint` | Mostra todas as dicas do exercício atual |
| `--reset` | Volta ao ex01 sem tocar no seu código |
| `--dir CAMINHO` | Indica a raiz do projeto, se o script estiver noutra pasta |
| `--sem-regressao` | Não volta a testar os anteriores (apenas para depurar) |

Para usar outro compilador: `CC=clang python3 tutor_push_swap.py`. Para desligar as cores: `NO_COLOR=1`.

## Estrutura do projeto

```text
push_swap/
├── tutor_push_swap.py
├── Makefile              (a partir do ex81)
├── includes/
│   └── push_swap.h
├── src/
│   ├── main.c
│   ├── parsing.c
│   ├── validation.c
│   ├── stack.c
│   ├── transfer.c
│   ├── operations/
│   ├── sorting/
│   └── utils/
├── drills/               (ex01, ex02 e ex71)
├── respostas/            (ex73 e ex88)
└── README.md             (o README do seu projeto, pedido no ex88)
```

Os ficheiros são criados por si, à medida que os enunciados os pedem. Use exatamente os nomes e protótipos indicados.

## Fases

| Fase | Tema | Exercícios |
|---|---|---|
| 1 | Fundamentos de C | 01–10 |
| 2 | Estrutura de dados: stack | 11–17 |
| 3 | As duas stacks | 18–25 |
| 4 | Operações oficiais | 26–36 |
| 5 | Validação dos argumentos | 37–45 |
| 6 | Ordenação simples | 46–52 |
| 7 | Indexação e normalização | 53–58 |
| 8 | Radix Sort | 59–68 |
| 9 | Otimização | 69–76 |
| 10 | Programa principal | 77–86 |
| 11 | Testes e debugging | 87 |
| 12 | Projeto final | 88 |

## Ler uma falha

Cada falha começa por `[KO]` e mostra, conforme o caso:

- **Entrada:** os dados usados no teste
- **Esperado:** o que devia acontecer
- **Obtido:** o que aconteceu
- **Nota:** uma pista, sem a solução

Se aparecer `Regressão`, uma alteração recente partiu um exercício anterior. Corrija esse primeiro.

## Regras que o tutor aplica

- Compilação com `-Wall -Wextra -Werror`.
- Em `src/` não são aceites `atoi`, `strtol`, `printf`, `qsort` e funções semelhantes. Os programas em `drills/` não têm esta restrição.
- Erros do programa: `Error\n` no stderr.
- Sem erros de memória nem fugas.
- Máximo de 1084 instruções para 100 números e 6784 para 500.

## Ficheiros do tutor

O progresso fica em `.tutor_progress.json`. O tutor não altera os seus ficheiros `.c`, `.h` nem o `Makefile`; os testes do `Makefile` correm numa cópia temporária.

Antes de entregar na 42, não inclua no repositório o tutor, este guia, o ficheiro de progresso, `drills/` nem `respostas/`.

## Limitações

- Segue a versão clássica do roteiro. Não cobre `--bench`, métrica de desordem nem seleção de estratégias; confirme o seu enunciado.
- Não verifica a Norma: execute a `norminette` à parte.
- Passar no tutor não garante passar na avaliação da 42.
