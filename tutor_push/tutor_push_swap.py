#!/usr/bin/env python3
"""tutor_push_swap.py - Tutor e validador (estilo Moulinette) para o push_swap.

Coloque este arquivo na raiz do seu projeto e rode:  python3 tutor_push_swap.py
Requer Python 3.8+, cc e (recomendado) valgrind. Não usa bibliotecas externas.
O tutor nunca altera os seus arquivos .c/.h/Makefile; só grava o progresso
em .tutor_progress.json.

Atualizado para o enunciado v1.2 (4 estratégias, disorder, --bench, README):
  * Fase 13 (ex89-ex97): seletores, métrica de disorder, --bench, regimes do
    adaptativo, complexidade medida, metas 2000/12000, norminette e README.
  * Metas mínimas agora seguem o enunciado (100 < 2000, 500 < 12000).
  * --bonus testa o checker (make bonus) sem depender do progresso.
  * Progresso gravado de forma atômica; ex01-ex88 mantêm a numeração.
"""

import argparse
import itertools
import json
import os
import random
import re
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import resource
except ImportError:  # Windows nativo
    resource = None

INT_MAX = 2147483647
INT_MIN = -2147483648
CC = os.environ.get("CC", "cc")
CFLAGS = ["-Wall", "-Wextra", "-Werror", "-g"]
SANFLAGS = ["-fsanitize=address,undefined", "-fno-sanitize-recover=all"]
PROGRESS = ".tutor_progress.json"
FORBIDDEN = {"atoi", "atol", "atoll", "strtol", "strtoll", "strtoul", "scanf",
             "sscanf", "__isoc99_sscanf", "__isoc99_scanf", "__isoc23_sscanf",
             "__isoc23_strtol", "qsort", "bsearch", "printf", "fprintf",
             "sprintf", "snprintf", "puts", "putchar", "fputs", "fwrite",
             "__printf_chk", "__fprintf_chk", "__sprintf_chk"}
OPS = ("sa", "sb", "ss", "pa", "pb", "ra", "rb", "rr", "rra", "rrb", "rrr")

USE_COLOR = sys.stdout.isatty() and "NO_COLOR" not in os.environ


def color(code, text):
    return "\033[%sm%s\033[0m" % (code, text) if USE_COLOR else text


def green(t):
    return color("32;1", t)


def red(t):
    return color("31;1", t)


def yellow(t):
    return color("33;1", t)


def bold(t):
    return color("1", t)


def short(value, limit=600):
    text = str(value)
    if len(text) <= limit:
        return text
    return text[:limit] + " ...(%d caracteres no total)" % len(text)


class Fail(Exception):
    def __init__(self, test, entrada="", esperado="", obtido="", nota=""):
        super().__init__(test)
        self.test, self.entrada, self.esperado = test, entrada, esperado
        self.obtido, self.nota = obtido, nota

    def show(self):
        print(red("\n[KO] " + self.test))
        for label, val in (("Entrada ", self.entrada),
                           ("Esperado", self.esperado),
                           ("Obtido  ", self.obtido)):
            if val != "":
                lines = short(val, 1500).splitlines() or [""]
                print("  %s: %s" % (bold(label), lines[0]))
                for line in lines[1:40]:
                    print("            " + line)
        if self.nota:
            print("  " + yellow("Nota: ") + self.nota)


# --------------------------------------------------------------------------
# Execução de processos
# --------------------------------------------------------------------------
class Result:
    def __init__(self, code, out, err, timeout):
        self.code, self.out, self.err, self.timeout = code, out, err, timeout


def _limit_output():
    resource.setrlimit(resource.RLIMIT_FSIZE, (32 * 1024 * 1024,) * 2)


def execute(cmd, stdin="", timeout=10, cwd=None, env=None):
    full_env = dict(os.environ)
    full_env["ASAN_OPTIONS"] = "exitcode=98"
    full_env["UBSAN_OPTIONS"] = "halt_on_error=1:exitcode=98"
    full_env.update(env or {})
    with tempfile.TemporaryFile() as fi, tempfile.TemporaryFile() as fo, \
            tempfile.TemporaryFile() as fe:
        fi.write(stdin.encode())
        fi.seek(0)
        timed = False
        try:
            code = subprocess.run(
                cmd, stdin=fi, stdout=fo, stderr=fe, timeout=timeout, cwd=cwd,
                env=full_env,
                preexec_fn=_limit_output if resource else None).returncode
        except subprocess.TimeoutExpired:
            code, timed = -9, True
        fo.seek(0)
        fe.seek(0)
        return Result(code, fo.read().decode(errors="replace"),
                      fe.read().decode(errors="replace"), timed)


def check_crash(res, name, entrada, valgrind=False):
    """Transforma timeout, sinais e erros de memória em falhas legíveis."""
    if res.timeout:
        raise Fail(name, entrada, "terminar a tempo", "TIMEOUT",
                   "Provável loop infinito (condição de parada ou 'next' errado).")
    if res.code < 0:
        try:
            sig = signal.Signals(-res.code).name
        except ValueError:
            sig = str(-res.code)
        note = "Verifique ponteiros NULL, limites de array e uso após free."
        if sig == "SIGXFSZ":
            note = "Saída gigantesca: há um loop imprimindo sem parar."
        raise Fail(name, entrada, "execução sem crash", sig, note)
    if "LeakSanitizer" in res.err:
        raise Fail(name, entrada, "zero vazamentos", res.err[:1500],
                   "Todo malloc precisa de um free, inclusive nos caminhos de erro.")
    if "AddressSanitizer" in res.err or "runtime error:" in res.err:
        raise Fail(name, entrada, "nenhum erro de memória/UB", res.err[:1800],
                   "Leia o primeiro bloco do relatório: ele indica arquivo e linha.")
    if valgrind and res.code == 97:
        raise Fail(name, entrada, "valgrind limpo", res.err[:1800],
                   "Procure 'definitely lost' ou 'Invalid read/write' no relatório.")


# --------------------------------------------------------------------------
# Modelo de referência das stacks (o "checker" do tutor)
# --------------------------------------------------------------------------
def apply_op(op, a, b):
    """a e b são listas com o topo na posição 0."""
    if op in ("sa", "ss") and len(a) > 1:
        a[0], a[1] = a[1], a[0]
    if op in ("sb", "ss") and len(b) > 1:
        b[0], b[1] = b[1], b[0]
    if op == "pa" and b:
        a.insert(0, b.pop(0))
    if op == "pb" and a:
        b.insert(0, a.pop(0))
    if op in ("ra", "rr") and len(a) > 1:
        a.append(a.pop(0))
    if op in ("rb", "rr") and len(b) > 1:
        b.append(b.pop(0))
    if op in ("rra", "rrr") and len(a) > 1:
        a.insert(0, a.pop())
    if op in ("rrb", "rrr") and len(b) > 1:
        b.insert(0, b.pop())


def simulate(values, output, name, entrada, limit=None):
    """Valida a lista de instruções e confere se ordena. Devolve a contagem."""
    if output and not output.endswith("\n"):
        raise Fail(name, entrada, "cada instrução terminada por \\n",
                   repr(output[-40:]))
    ops = output.split("\n")[:-1]
    a, b = list(values), []
    for i, op in enumerate(ops):
        if op not in OPS:
            raise Fail(name, entrada, "apenas as 11 instruções oficiais",
                       "linha %d: %r" % (i + 1, op),
                       "Nada além das instruções pode ir para o stdout.")
        apply_op(op, a, b)
    if a != sorted(values) or b:
        raise Fail(name, entrada, "A = %s e B vazia" % short(sorted(values), 200),
                   "A = %s | B = %s (%d instruções)"
                   % (short(a, 200), short(b, 200), len(ops)),
                   "As instruções impressas, aplicadas à entrada, não ordenam.")
    if limit is not None and len(ops) > limit:
        raise Fail(name, entrada, "no máximo %d instruções" % limit,
                   "%d instruções" % len(ops), "Está ordenando, mas caro demais.")
    return len(ops)


def rand_values(n, seed=None):
    rng = random.Random(seed)
    values = set()
    while len(values) < n:
        values.add(rng.randint(-100000, 100000))
    values = list(values)
    rng.shuffle(values)
    return values


# --------------------------------------------------------------------------
# Contexto: compilação e execução do projeto do aluno
# --------------------------------------------------------------------------
HARNESS_TOP = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
#include <unistd.h>

static void t__fail(const char *in, const char *exp, const char *got)
{
    fflush(stdout);
    fprintf(stderr, "@@FAIL@@\n%s\n@@\n%s\n@@\n%s", in, exp, got);
    fflush(stderr);
    _exit(99);
}
static void t__ok(const char *in)
{
    printf("@@OK@@%s\n", in);
    fflush(stdout);
}
static void t__int(const char *in, long exp, long got)
{
    char e[32], g[32];
    if (exp == got)
    {
        t__ok(in);
        return ;
    }
    snprintf(e, sizeof e, "%ld", exp);
    snprintf(g, sizeof g, "%ld", got);
    t__fail(in, e, g);
}
static void t__str(const char *in, const char *exp, const char *got)
{
    if (strcmp(exp, got) != 0)
        t__fail(in, exp, got);
    t__ok(in);
}
#define TRUE_(in, cond, exp) do { if (!(cond)) t__fail(in, exp, "condição falsa"); t__ok(in); } while (0)
"""

HARNESS_STACK = r"""
#include "push_swap.h"

static t_stack *t__mk(const int *v, int n)
{
    t_stack *head = NULL;
    while (n-- > 0)
    {
        t_stack *node = calloc(1, sizeof *node);
        node->value = v[n];
        node->index = -1;
        node->next = head;
        head = node;
    }
    return (head);
}
static const char *t__dump(t_stack *s)
{
    static char buf[8][16384];
    static int  k;
    char        *p = buf[k = (k + 1) % 8];
    size_t      len = 0;
    int         guard = 0;

    p[0] = 0;
    while (s && guard++ < 1000 && len < sizeof buf[0] - 32)
    {
        len += sprintf(p + len, "%s%d", len ? " " : "", s->value);
        s = s->next;
    }
    return (p);
}
static void t__free(t_stack *s)
{
    while (s)
    {
        t_stack *n = s->next;
        free(s);
        s = n;
    }
}
static t_stack *t__args(int argc, char **argv)
{
    int     n = argc - 1;
    int     *v = malloc(sizeof(int) * (n + 1));
    t_stack *s;
    int     i;

    for (i = 0; i < n; i++)
        v[i] = (int)strtol(argv[i + 1], NULL, 10);
    s = t__mk(v, n);
    free(v);
    return (s);
}
"""


class Context:
    def __init__(self, root, quick=False):
        self.root = Path(root).resolve()
        self.quick = quick
        self.build = Path(tempfile.mkdtemp(prefix="ps_tutor_"))
        self.cache = {}
        self.valgrind = shutil.which("valgrind")
        self.san = self._probe_san()

    def close(self):
        shutil.rmtree(self.build, ignore_errors=True)

    def _probe_san(self):
        src = self.build / "probe.c"
        src.write_text("int main(void){return 0;}\n")
        exe = self.build / "probe"
        res = execute([CC, *SANFLAGS, str(src), "-o", str(exe)], timeout=60)
        return res.code == 0 and execute([str(exe)]).code == 0

    # ---- arquivos --------------------------------------------------------
    def need(self, *paths):
        for rel in paths:
            if not (self.root / rel).is_file():
                raise Fail("Arquivo obrigatório ausente", rel,
                           "arquivo presente na raiz do projeto", "não encontrado",
                           "Use exatamente o caminho pedido no enunciado.")

    def sources(self, with_main=False):
        files = sorted((self.root / "src").rglob("*.c"))
        files += sorted((self.root / "libft").glob("*.c"))
        main = self.root / "src" / "main.c"
        # Arquivos do bônus (sufixo _bonus ou pasta bonus) ficam de fora da
        # parte obrigatória, como pede o enunciado.
        files = [f for f in files if not f.stem.endswith("_bonus")
                 and "bonus" not in f.relative_to(self.root).parts[:-1]]
        return [f for f in files if with_main or f != main]

    def includes(self):
        return ["-I", str(self.root / "includes"), "-I", str(self.root / "libft"),
                "-I", str(self.root / "src")]

    def compile_obj(self, src, san):
        key = (str(src), san)
        if key in self.cache:
            return self.cache[key]
        obj = self.build / ("o%d.o" % len(self.cache))
        cmd = [CC, *CFLAGS, *(SANFLAGS if san else []), *self.includes(),
               "-c", str(src), "-o", str(obj)]
        res = execute(cmd, timeout=60)
        if res.code != 0:
            raise Fail("Erro de compilação", str(Path(src).name),
                       "compilar com -Wall -Wextra -Werror", res.err[:2500],
                       "Corrija o primeiro erro; confira as assinaturas do enunciado.")
        self.cache[key] = obj
        return obj

    def link(self, objs, san, name):
        exe = self.build / name
        res = execute([CC, *(SANFLAGS if san else []), *map(str, objs),
                       "-o", str(exe)], timeout=60)
        if res.code != 0:
            missing = sorted(set(re.findall(
                r"undefined reference to [`'](\w+)'", res.err)))
            note = ("Faltam as funções: " + ", ".join(missing)
                    + " (nome exato e sem 'static').") if missing else \
                "Procure funções ausentes ou definidas duas vezes."
            raise Fail("Erro de linkagem", "", "executável gerado",
                       res.err[:1800], note)
        return exe

    def forbidden_check(self):
        if not shutil.which("nm"):
            return
        for src in self.sources(with_main=True):
            obj = self.compile_obj(src, False)
            res = execute(["nm", "-u", str(obj)])
            used = {line.split()[-1].split("@")[0]
                    for line in res.out.splitlines() if line.strip()}
            if sys.platform == "darwin":
                used = {name[1:] if name.startswith("_") else name
                        for name in used}
            bad = sorted(used & FORBIDDEN)
            if bad:
                raise Fail("Função não permitida", str(src.relative_to(self.root)),
                           "apenas read, write, malloc, free, exit e código seu",
                           ", ".join(bad),
                           "Em src/ você deve implementar isso você mesmo.")

    # ---- testes unitários -------------------------------------------------
    def unit_exe(self, name, protos, body, stack):
        """Compila um main de teste + todos os .c do aluno (menos main.c)."""
        if stack:
            self.need("includes/push_swap.h")
        if not self.sources():
            raise Fail("Nenhum código encontrado", "src/", "arquivos .c", "vazio")
        self.forbidden_check()
        code = (HARNESS_TOP + (HARNESS_STACK if stack else "") + "\n" + protos
                + "\nint main(int argc, char **argv)\n{\n(void)argc;\n(void)argv;\n"
                + body + "\nreturn (0);\n}\n")
        path = self.build / (name + ".c")
        path.write_text(code)
        exes = []
        for san in ([True] if self.san else [False]) + \
                ([False] if self.san and self.valgrind else []):
            objs = [self.compile_obj(s, san) for s in self.sources()]
            objs.append(self.compile_harness(path, san))
            exes.append(self.link(objs, san, "%s_%d" % (name, san)))
        return exes

    def compile_harness(self, path, san):
        obj = path.with_suffix(".%d.o" % san)
        res = execute([CC, "-Wall", "-g", "-Werror=implicit-function-declaration",
                       *(SANFLAGS if san else []), *self.includes(), "-c",
                       str(path), "-o", str(obj)], timeout=60)
        if res.code != 0:
            raise Fail("Sua interface não bate com o enunciado", path.name,
                       "assinaturas e struct exatamente como pedidas",
                       res.err[:2000],
                       "'conflicting types' = protótipo diferente; "
                       "'no member' = campo da struct ausente.")
        return obj

    def run_unit(self, exes, name, args=(), stdin="", timeout=15):
        entrada = " ".join(map(str, args))
        res = execute([str(exes[0]), *map(str, args)], stdin, timeout)
        self.unit_status(res, name, entrada)
        if not self.quick and self.valgrind and len(args) < 20:
            plain = exes[-1]
            vres = execute(self.vg(plain, args), stdin, timeout * 4)
            self.unit_status(vres, name + " (valgrind)", entrada, True)
        return res

    def unit_status(self, res, name, entrada, valgrind=False):
        if "@@FAIL@@" in res.err:
            parts = res.err.split("@@FAIL@@\n", 1)[1].split("\n@@\n")
            parts += [""] * (3 - len(parts))
            raise Fail(name, parts[0], parts[1], parts[2])
        try:
            check_crash(res, name, entrada, valgrind)
        except Fail as failure:
            if not entrada:
                passed = re.findall(r"@@OK@@(.*)", res.out)
                failure.entrada = ("quebrou depois da verificação: " + passed[-1]
                                   if passed else "quebrou na primeira verificação")
                failure.test = "Teste unitário " + name
            raise
        if res.code != 0:
            raise Fail(name, entrada, "exit 0", "exit %d" % res.code,
                       "Sua função não deve chamar exit() aqui.\n" + res.err[:600])

    def unit(self, name, protos, body, stack=False):
        self.run_unit(self.unit_exe(name, protos, body, stack), name)

    def vg(self, exe, args):
        return [self.valgrind, "--quiet", "--leak-check=full",
                "--show-leak-kinds=all", "--errors-for-leak-kinds=all",
                "--error-exitcode=97", str(exe), *map(str, args)]

    # ---- programas completos ----------------------------------------------
    def program_exe(self, sources, name):
        exes = []
        for san in ([True] if self.san else [False]) + \
                ([False] if self.san and self.valgrind else []):
            objs = [self.compile_obj(s, san) for s in sources]
            exes.append(self.link(objs, san, "%s_%d" % (name, san)))
        return exes

    def push_swap(self):
        self.need("src/main.c", "includes/push_swap.h")
        self.forbidden_check()
        return self.program_exe(self.sources(with_main=True), "push_swap")

    def drill(self, rel):
        self.need(rel)
        return self.program_exe([self.root / rel], Path(rel).stem)

    def run_program(self, exes, args, name, stdin="", timeout=20, vg=False):
        args = [str(a) for a in args]
        entrada = short("args: " + " ".join(repr(a) for a in args), 700)
        res = execute([str(exes[0]), *args], stdin, timeout)
        check_crash(res, name, entrada)
        if vg and self.valgrind and not self.quick:
            vres = execute(self.vg(exes[-1], args), stdin, timeout * 5)
            check_crash(vres, name + " (valgrind)", entrada, True)
        return res

    def expect_error(self, exes, args, vg=False):
        res = self.run_program(exes, args, "Entrada inválida", vg=vg)
        if res.err != "Error\n" or res.out != "":
            raise Fail("Entrada inválida deve gerar erro", repr(list(args)),
                       "stderr = 'Error\\n' e stdout vazio",
                       "stderr = %r | stdout = %r" % (res.err[:100], res.out[:100]))

    def expect_valid(self, exes, args, silent=False, vg=False):
        res = self.run_program(exes, args, "Entrada válida", vg=vg)
        if res.err != "" or (silent and res.out != ""):
            raise Fail("Entrada válida", repr(list(args))[:600],
                       "stderr vazio" + (" e stdout vazio" if silent else ""),
                       "stderr = %r | stdout = %r" % (res.err[:100], res.out[:100]))
        return res

    def expect_sorts(self, exes, values, limit=None, args=None, vg=False,
                     timeout=20):
        args = [str(v) for v in values] if args is None else args
        res = self.run_program(exes, args, "Ordenação", vg=vg, timeout=timeout)
        entrada = short(" ".join(args), 900)
        if res.err:
            raise Fail("Ordenação", entrada, "stderr vazio", res.err[:300])
        return simulate(values, res.out, "Ordenação", entrada, limit)


# --------------------------------------------------------------------------
# Registro dos exercícios
# --------------------------------------------------------------------------
EXERCISES = []


class Exercise:
    def __init__(self, num, phase, title, spec, hints, test):
        self.num, self.phase, self.title = num, phase, title
        self.spec, self.hints, self.test = spec, hints, test


def ex(num, phase, title, spec, *hints):
    def deco(fn):
        EXERCISES.append(Exercise(num, phase, title, spec.strip("\n"), hints, fn))
        return fn
    return deco


# ===== FASE 1 - Fundamentos ===============================================
P1 = "Fase 1 - Fundamentos de C"


@ex(1, P1, "argc e argv", """
Arquivo : drills/ex01.c (programa independente, com main; pode usar printf)
Saída   : "Recebidos: N\\n", onde N é a quantidade de argumentos (sem o nome
          do programa).
""", "Qual é o valor de argc quando você não passa nada?",
    "argv[0] não conta como argumento do usuário.")
def t01(c):
    exe = c.drill("drills/ex01.c")
    for args in ([], ["5"], ["5", "2", "8", "1", "4"], ["", "a b"]):
        res = c.run_program(exe, args, "Contagem de argumentos", vg=True)
        want = "Recebidos: %d\n" % len(args)
        if res.out != want:
            raise Fail("Contagem de argumentos", repr(args), repr(want), repr(res.out))


@ex(2, P1, "Percorrer argumentos", """
Arquivo : drills/ex02.c
Saída   : cada argumento (sem argv[0]) em uma linha, na ordem recebida.
          Sem argumentos: nenhuma saída.
""", "Seu loop deve começar em qual índice?",
    "Um argumento com espaços continua sendo um único argumento.")
def t02(c):
    exe = c.drill("drills/ex02.c")
    for args in ([], ["1"], ["-5", "10", "0"], ["a b", "", str(INT_MIN)]):
        res = c.run_program(exe, args, "Listar argumentos", vg=True)
        want = "".join(a + "\n" for a in args)
        if res.out != want:
            raise Fail("Listar argumentos", repr(args), repr(want), repr(res.out))


@ex(3, P1, "String para inteiro (básico)", """
Arquivo  : src/utils/convert.c
Protótipo: int ft_str_to_int(const char *s);
Regra    : s contém apenas dígitos e cabe em int. Não use atoi/strtol.
(A partir daqui, o código em src/ não pode usar printf, atoi, qsort etc.)
""", "Como transformar o caractere '7' no número 7 usando a tabela ASCII?",
    "Pense no que acontece com o acumulado quando chega um novo dígito.")
def t03(c):
    cases = ["0", "7", "42", "1000", "007", "2147483647"]
    body = "".join('t__int("ft_str_to_int(\\"%s\\")", %dL, ft_str_to_int("%s"));\n'
                   % (s, int(s), s) for s in cases)
    c.unit("ex03", "int ft_str_to_int(const char *s);", body)


@ex(4, P1, "Sua própria ft_atoi", """
Arquivo  : src/utils/ft_atoi.c
Protótipo: int ft_atoi(const char *s);
Regra    : como o atoi da libc: ignora espaços iniciais (' ' e \\t..\\r),
           aceita UM sinal +/-, para no primeiro não-dígito. Sem overflow
           na entrada, mas INT_MIN e INT_MAX devem funcionar.
""", "São três etapas em sequência: espaços, sinal, dígitos.",
    "-INT_MIN não cabe em int. Em que tipo você acumula?")
def t04(c):
    cases = [("0", 0), ("42", 42), ("-42", -42), ("+42", 42), ("   -7", -7),
             ("\\t\\n 15", 15), ("12abc", 12), ("abc", 0), ("--5", 0),
             ("+-5", 0), ("", 0), ("2147483647", INT_MAX),
             ("-2147483648", INT_MIN)]
    body = "".join('t__int("ft_atoi(\\"%s\\")", %dLL, ft_atoi("%s"));\n'
                   % (s.replace("\\", "\\\\"), v, s) for s, v in cases)
    c.unit("ex04", "int ft_atoi(const char *s);", body)


VALID_NUM = ["0", "1", "-1", "+1", "007", "123456", "99999999999999999999"]
INVALID_NUM = ["", "+", "-", "a", "1a", "a1", "--1", "+-1", "1-", " 1", "1 ",
               "1.5", "0x10"]


@ex(5, P1, "Validar formato numérico", """
Arquivo  : src/validation.c
Protótipo: int ft_is_number(const char *s);   // 1 = válido, 0 = inválido
Válido   : um sinal opcional (+ ou -) seguido de PELO MENOS um dígito e mais
           nada. Aqui o tamanho do número não importa (overflow é o ex07).
""", "Teste mentalmente: \"\", \"-\" e \"1-\".",
    "Depois do sinal, exija um dígito antes de aceitar.")
def t05(c):
    body = "".join('t__int("ft_is_number(\\"%s\\")", %d, !!ft_is_number("%s"));\n'
                   % (s, ok, s)
                   for ok, group in ((1, VALID_NUM), (0, INVALID_NUM))
                   for s in group)
    c.unit("ex05", "int ft_is_number(const char *s);", body)


@ex(6, P1, "Números negativos", """
Arquivo  : src/validation.c
Protótipo: int ft_is_negative(const char *s);
Retorna 1 se s é um número válido (ex05) e seu valor é menor que zero.
""", "\"-0\" e \"-000\" são negativos?", "Reaproveite ft_is_number.")
def t06(c):
    cases = [("-1", 1), ("-2147483648", 1), ("-007", 1), ("1", 0), ("+1", 0),
             ("0", 0), ("-0", 0), ("-000", 0), ("-", 0), ("-a", 0), ("", 0)]
    body = "".join('t__int("ft_is_negative(\\"%s\\")", %d, !!ft_is_negative("%s"));\n'
                   % (s, v, s) for s, v in cases)
    c.unit("ex06", "int ft_is_negative(const char *s);", body)


@ex(7, P1, "Detectar overflow de int", """
Arquivo  : src/validation.c
Protótipo: int ft_parse_int(const char *s, int *out);
Retorna 1 e grava em *out se s é um número válido dentro de [INT_MIN, INT_MAX].
Caso contrário retorna 0. Strings com centenas de dígitos também retornam 0.
Zeros à esquerda são permitidos ("000000000001" vale 1).
""", "Verifique o limite DURANTE o acúmulo, não só no final.",
    "O limite negativo é um a mais que o positivo.",
    "Contar caracteres não basta: lembre dos zeros à esquerda.")
def t07(c):
    good = [("0", 0), ("-0", 0), ("+5", 5), ("2147483647", INT_MAX),
            ("-2147483648", INT_MIN), ("000000000000000001", 1),
            ("-00000000002147483648", INT_MIN)]
    bad = ["2147483648", "-2147483649", "4294967296", "4294967297",
           "9223372036854775808", "18446744073709551617", "9" * 300,
           "-" + "9" * 300, "", "-", "12a", " 1"]
    body = "int v;\n"
    for s, val in good:
        body += ('v = 12345;\nt__int("ft_parse_int(\\"%s\\") retorno", 1, '
                 '!!ft_parse_int("%s", &v));\nt__int("*out de \\"%s\\"", %dLL, v);\n'
                 % (s, s, s, val))
    for s in bad:
        body += ('t__int("ft_parse_int(\\"%s\\") retorno", 0, '
                 '!!ft_parse_int("%s", &v));\n' % (s[:40], s))
    c.unit("ex07", "int ft_parse_int(const char *s, int *out);", body)


@ex(8, P1, "Detectar duplicados", """
Arquivo  : src/validation.c
Protótipo: int ft_has_duplicates(int *arr, int size);   // 1 = há repetidos
size pode ser 0 ou 1. O array não deve ser modificado.
""", "Compare cada elemento com os que vêm DEPOIS dele.",
    "Cuidado para não comparar um elemento com ele mesmo.")
def t08(c):
    cases = [([5], 0), ([1, 2, 3], 0), ([1, 1], 1), ([1, 2, 1], 1),
             ([3, 4, 5, 5], 1), ([INT_MIN, INT_MAX, 0, -1], 0),
             ([INT_MIN, 0, INT_MIN], 1)]
    body = 't__int("size = 0", 0, !!ft_has_duplicates(NULL, 0));\n'
    for i, (v, want) in enumerate(cases):
        body += ('int a%d[] = {%s};\nt__int("array {%s}", %d, '
                 '!!ft_has_duplicates(a%d, %d));\n'
                 % (i, c_list(v), c_list(v), want, i, len(v)))
    c.unit("ex08", "int ft_has_duplicates(int *arr, int size);", body)


def c_int(v):
    return "(-2147483647 - 1)" if v == INT_MIN else str(v)


def c_list(values):
    return ", ".join(c_int(v) for v in values) or "0"


@ex(9, P1, "Array dinâmico", """
Arquivo  : src/parsing.c
Protótipo: int *ft_build_array(char **strs, int count);
Retorna um array (malloc) com os count números convertidos, na ordem.
Retorna NULL, sem vazar memória, se count <= 0, se algum item for inválido ou
estourar int, ou se houver duplicados.
""", "Reaproveite ft_parse_int e ft_has_duplicates.",
    "Ao falhar no meio do caminho, o que já foi alocado precisa de free.")
def t09(c):
    body = """
char *ok[] = {"5", "2", "-8", "2147483647", "-2147483648"};
int want[] = {5, 2, -8, INT_MAX, INT_MIN};
int *r = ft_build_array(ok, 5);
TRUE_("5 2 -8 INT_MAX INT_MIN", r != NULL, "array não nulo");
for (int i = 0; i < 5; i++)
    t__int("5 2 -8 INT_MAX INT_MIN (um dos índices)", want[i], r[i]);
free(r);
char *dup[] = {"1", "2", "+1"};
TRUE_("1 2 +1", ft_build_array(dup, 3) == NULL, "NULL (duplicado)");
char *bad[] = {"1", "abc"};
TRUE_("1 abc", ft_build_array(bad, 2) == NULL, "NULL (inválido)");
char *big[] = {"1", "2147483648"};
TRUE_("1 2147483648", ft_build_array(big, 2) == NULL, "NULL (overflow)");
char *emp[] = {""};
TRUE_("string vazia", ft_build_array(emp, 1) == NULL, "NULL");
TRUE_("count = 0", ft_build_array(ok, 0) == NULL, "NULL");
"""
    c.unit("ex09", "int *ft_build_array(char **strs, int count);", body)


@ex(10, P1, "Liberar memória", """
Arquivo  : src/parsing.c
Protótipo: void ft_free_array(int **arr);
Libera *arr e coloca *arr em NULL. Deve ser seguro chamar com arr == NULL ou
*arr == NULL, e chamar duas vezes seguidas.
""", "Por que a função recebe um ponteiro para ponteiro?",
    "free(NULL) é seguro; desreferenciar NULL não é.")
def t10(c):
    body = """
int *p = malloc(sizeof(int) * 10);
ft_free_array(&p);
TRUE_("depois de liberar", p == NULL, "ponteiro == NULL");
ft_free_array(&p);
ft_free_array(NULL);
"""
    c.unit("ex10", "void ft_free_array(int **arr);", body)


# ===== FASE 2 - Stack =====================================================
P2 = "Fase 2 - Estruturas de dados: Stack"


def stack_unit(c, name, protos, body):
    c.unit(name, protos, body, stack=True)


@ex(11, P2, "A estrutura t_stack", """
Arquivo : includes/push_swap.h (com include guard)
Defina o tipo t_stack: um nó com os campos  int value;  int index;
e um ponteiro  next  para o próximo nó. O topo da stack é o primeiro nó.
Inclua no header os #include que a struct e seus protótipos precisarem.
""", "Dentro da própria struct o typedef ainda não existe: use a tag.",
    "Include guard: #ifndef / #define / #endif.")
def t11(c):
    stack_unit(c, "ex11", '#include "push_swap.h"', """
t_stack b = {2, 1, NULL};
t_stack a = {1, 0, &b};
t__int("a.next->value", 2, a.next->value);
t__int("a.next->index", 1, a.next->index);
""")


@ex(12, P2, "Criar um nó", """
Arquivo  : src/stack.c
Protótipo: t_stack *stack_new(int value);
Aloca um nó com o valor, index = -1 e next = NULL. NULL se malloc falhar.
""", "malloc não zera a memória: inicialize todos os campos.",
    "sizeof do tipo, não do ponteiro.")
def t12(c):
    stack_unit(c, "ex12", "t_stack *stack_new(int value);", """
int v[] = {0, -42, INT_MAX, INT_MIN};
for (int i = 0; i < 4; i++)
{
    t_stack *n = stack_new(v[i]);
    TRUE_("stack_new", n != NULL, "nó alocado");
    t__int("value", v[i], n->value);
    t__int("index", -1, n->index);
    TRUE_("next", n->next == NULL, "NULL");
    free(n);
}
""")


@ex(13, P2, "Inserir nós", """
Arquivo   : src/stack.c
Protótipos: void stack_push_front(t_stack **s, t_stack *node);  // no topo
            void stack_add_back(t_stack **s, t_stack *node);    // no fundo
Devem funcionar com a stack vazia (*s == NULL). Se node == NULL, nada muda.
""", "Em push_front a ordem das duas atribuições importa.",
    "add_back em lista vazia é um caso especial.")
def t13(c):
    stack_unit(c, "ex13",
               "t_stack *stack_new(int);\nvoid stack_push_front(t_stack **, t_stack *);\n"
               "void stack_add_back(t_stack **, t_stack *);", """
t_stack *s = NULL;
stack_add_back(&s, stack_new(2));
t__str("add_back(2) em vazia", "2", t__dump(s));
stack_push_front(&s, stack_new(1));
t__str("push_front(1)", "1 2", t__dump(s));
stack_add_back(&s, stack_new(3));
t__str("add_back(3)", "1 2 3", t__dump(s));
stack_add_back(&s, NULL);
stack_push_front(&s, NULL);
t__str("inserir NULL", "1 2 3", t__dump(s));
t__free(s);
s = NULL;
stack_push_front(&s, stack_new(9));
t__str("push_front em vazia", "9", t__dump(s));
t__free(s);
""")


@ex(14, P2, "Remover o primeiro nó", """
Arquivo  : src/stack.c
Protótipo: t_stack *stack_pop(t_stack **s);
Destaca o nó do topo e o devolve com next = NULL (NÃO libera: quem chama é o
dono). Stack vazia: retorna NULL.
""", "Guarde o nó antes de mover a cabeça.",
    "Não esqueça de isolar o nó removido do resto da lista.")
def t14(c):
    stack_unit(c, "ex14", "t_stack *stack_pop(t_stack **);", """
int v[] = {1, 2, 3};
t_stack *s = t__mk(v, 3);
t_stack *n = stack_pop(&s);
TRUE_("pop de 1 2 3", n && n->value == 1 && n->next == NULL, "nó 1 isolado");
t__str("restante", "2 3", t__dump(s));
free(n);
free(stack_pop(&s));
free(stack_pop(&s));
TRUE_("após remover tudo", s == NULL, "cabeça NULL");
TRUE_("pop em vazia", stack_pop(&s) == NULL, "NULL");
""")


@ex(15, P2, "Contar elementos", """
Arquivo  : src/stack.c
Protótipo: int stack_size(t_stack *s);
""", "Qual a resposta para a stack vazia?",
    "Percorra até o ponteiro ser NULL, não até next ser NULL.")
def t15(c):
    stack_unit(c, "ex15", "int stack_size(t_stack *);", """
int v[600];
for (int i = 0; i < 600; i++)
    v[i] = i;
int sizes[] = {0, 1, 2, 5, 600};
for (int i = 0; i < 5; i++)
{
    t_stack *s = t__mk(v, sizes[i]);
    t__int("stack_size", sizes[i], stack_size(s));
    t__free(s);
}
""")


@ex(16, P2, "Imprimir a stack", """
Arquivo  : src/stack.c
Protótipo: void stack_print(t_stack *s);
Saída (stdout, apenas com write): valores do topo ao fundo separados por um
espaço e terminados por "\\n". Stack vazia imprime só "\\n".
Ferramenta de debug: o push_swap final não deve chamá-la.
""", "Escreva um putnbr próprio.",
    "INT_MIN quebra a troca ingênua de sinal.")
def t16(c):
    exes = c.unit_exe("ex16", "void stack_print(t_stack *);", """
t_stack *s = t__args(argc, argv);
stack_print(s);
t__free(s);
""", True)
    for v in ([], [1], [3, -2, 0, 10], [INT_MIN, INT_MAX, -100]):
        res = c.run_unit(exes, "stack_print", v)
        want = " ".join(map(str, v)) + "\n"
        if res.out != want:
            raise Fail("stack_print", str(v), repr(want), repr(res.out))


@ex(17, P2, "Destruir a stack", """
Arquivo  : src/utils/free_stack.c
Protótipo: void stack_clear(t_stack **s);
Libera todos os nós e deixa *s == NULL. Seguro com s == NULL ou *s == NULL.
""", "Guarde o próximo ANTES de liberar o atual.",
    "Não esqueça de atualizar o ponteiro do chamador.")
def t17(c):
    stack_unit(c, "ex17", "void stack_clear(t_stack **);", """
int v[] = {1, 2, 3, 4, 5};
t_stack *s = t__mk(v, 5);
stack_clear(&s);
TRUE_("clear de 5 nós", s == NULL, "*s == NULL");
stack_clear(&s);
stack_clear(NULL);
""")


# ===== FASE 3 - Duas stacks ===============================================
P3 = "Fase 3 - Construir as duas stacks"


@ex(18, P3, "Criar a stack A", """
Arquivo  : src/stack.c
Protótipo: t_stack *stack_from_array(int *arr, int size);
arr[0] fica no TOPO. size 0: NULL. Reutilize as funções anteriores. Se um
malloc falhar, libere o que já criou e retorne NULL.
""", "Inserir no topo ou no fundo? Pense na ordem final.",
    "Reaproveite stack_new e stack_clear.")
def t18(c):
    stack_unit(c, "ex18", "t_stack *stack_from_array(int *, int);", """
int v[] = {5, 2, 8, 1, 4};
t_stack *a = stack_from_array(v, 5);
t__str("{5,2,8,1,4}", "5 2 8 1 4", t__dump(a));
t__free(a);
TRUE_("size = 0", stack_from_array(v, 0) == NULL, "NULL");
a = stack_from_array(v, 1);
t__str("{5}", "5", t__dump(a));
t__free(a);
""")


@ex(19, P3, "Stack B vazia", """
Arquivo  : src/stack.c
Protótipo: void stacks_init(t_stack **a, t_stack **b);
Deixa as duas stacks vazias e prontas para uso (não libera nada).
""", "Como se representa uma lista ligada vazia?",
    "Você altera o ponteiro do chamador, por isso o **.")
def t19(c):
    stack_unit(c, "ex19", "void stacks_init(t_stack **, t_stack **);", """
t_stack *a = (t_stack *)1;
t_stack *b = (t_stack *)1;
stacks_init(&a, &b);
TRUE_("stacks_init", a == NULL && b == NULL, "a == NULL e b == NULL");
""")


@ex(20, P3, "Inserir vários números", """
Arquivo  : src/stack.c
Protótipo: int stack_append_array(t_stack **s, int *arr, int size);
Acrescenta os valores no FUNDO, na ordem. Retorna 1, ou 0 se malloc falhar.
""", "Qual função do ex13 preserva a ordem?", "A stack pode já ter elementos.")
def t20(c):
    stack_unit(c, "ex20", "int stack_append_array(t_stack **, int *, int);", """
int v[] = {1, 2, 3, 4, 5};
t_stack *a = NULL;
t__int("retorno", 1, !!stack_append_array(&a, v, 5));
t__str("5 números em A vazia", "1 2 3 4 5", t__dump(a));
stack_append_array(&a, v, 2);
t__str("acrescentar 1 2", "1 2 3 4 5 1 2", t__dump(a));
t__free(a);
""")


TRANSFER_BODY = """
int v[] = {3, 2, 1};
t_stack *x = t__mk(v, 3);
t_stack *y = NULL;
t_stack *first = x;
FN(&x, &y);
t__str("origem [3 2 1]: origem após", "2 1", t__dump(x));
t__str("origem [3 2 1]: destino após", "3", t__dump(y));
TRUE_("transferência", y == first, "o MESMO nó (sem malloc novo)");
FN(&x, &y);
FN(&x, &y);
t__str("após 3 transferências", "1 2 3", t__dump(y));
TRUE_("origem esvaziada", x == NULL, "NULL");
FN(&x, &y);
t__str("transferir de origem vazia", "1 2 3", t__dump(y));
t__free(y);
"""


@ex(21, P3, "Mover de A para B", """
Arquivo  : src/transfer.c
Protótipo: void stack_transfer(t_stack **from, t_stack **to);
Move o NÓ do topo de from para o topo de to, sem alocar nem liberar.
from vazia: nada acontece.
""", "Você já tem pop e push_front.", "Trate o retorno NULL do pop.")
def t21(c):
    stack_unit(c, "ex21", "void stack_transfer(t_stack **, t_stack **);",
               TRANSFER_BODY.replace("FN", "stack_transfer"))


@ex(22, P3, "Mover de B para A", """
Arquivo  : src/transfer.c
Protótipo: void stack_transfer_back(t_stack **a, t_stack **b);
Move o topo de B para o topo de A. Atenção à ordem dos parâmetros: (a, b).
""", "Pode ser escrita usando a função anterior.",
    "Qual stack é a origem aqui?")
def t22(c):
    stack_unit(c, "ex22", "void stack_transfer_back(t_stack **, t_stack **);", """
int va[] = {9};
int vb[] = {1, 2};
t_stack *a = t__mk(va, 1);
t_stack *b = t__mk(vb, 2);
stack_transfer_back(&a, &b);
t__str("A=[9] B=[1 2]: A após", "1 9", t__dump(a));
t__str("A=[9] B=[1 2]: B após", "2", t__dump(b));
stack_transfer_back(&a, &b);
stack_transfer_back(&a, &b);
t__str("B vazia não altera A", "2 1 9", t__dump(a));
t__free(a);
""")


@ex(23, P3, "Stack vazia?", """
Arquivo  : src/stack.c
Protótipo: int stack_is_empty(t_stack *s);   // 1 = vazia
""", "Não é preciso percorrer nada.")
def t23(c):
    stack_unit(c, "ex23", "int stack_is_empty(t_stack *);", """
t__int("vazia", 1, stack_is_empty(NULL));
int v[] = {0};
t_stack *s = t__mk(v, 1);
t__int("[0] (valor zero não é vazio)", 0, stack_is_empty(s));
t__free(s);
""")


@ex(24, P3, "Elemento do topo", """
Arquivo  : src/stack.c
Protótipo: int stack_peek(t_stack *s, int *out);
Grava o valor do topo em *out e retorna 1. Vazia: retorna 0 sem tocar em *out.
""", "Por que não retornar o valor direto? Qual valor indicaria 'vazia'?")
def t24(c):
    stack_unit(c, "ex24", "int stack_peek(t_stack *, int *);", """
int out = 77;
t__int("vazia: retorno", 0, stack_peek(NULL, &out));
t__int("vazia: *out intacto", 77, out);
int v[] = {INT_MIN, 2};
t_stack *s = t__mk(v, 2);
t__int("[INT_MIN 2]: retorno", 1, stack_peek(s, &out));
t__int("[INT_MIN 2]: *out", INT_MIN, out);
t__str("peek não remove", "-2147483648 2", t__dump(s));
t__free(s);
""")


@ex(25, P3, "Último elemento", """
Arquivo  : src/stack.c
Protótipo: t_stack *stack_last(t_stack *s);   // NULL se vazia
""", "Pare no nó cujo next é NULL.", "Teste s == NULL antes de acessar next.")
def t25(c):
    stack_unit(c, "ex25", "t_stack *stack_last(t_stack *);", """
TRUE_("vazia", stack_last(NULL) == NULL, "NULL");
int v[] = {4, 5, 6};
t_stack *s = t__mk(v, 3);
t__int("[4 5 6]", 6, stack_last(s)->value);
TRUE_("[4]", (t__free(s->next), s->next = NULL, stack_last(s) == s), "o próprio nó");
t__free(s);
""")


# ===== FASE 4 - Operações =================================================
P4 = "Fase 4 - Operações oficiais"

OP_FILES = {"s": "src/operations/swap.c", "p": "src/operations/push.c",
            "r": "src/operations/rotate.c",
            "x": "src/operations/reverse_rotate.c"}


def op_signature(op):
    if op in ("sa", "ra", "rra"):
        return "void %s(t_stack **a);" % op
    if op in ("sb", "rb", "rrb"):
        return "void %s(t_stack **b);" % op
    return "void %s(t_stack **a, t_stack **b);" % op


def test_op(c, op):
    call = {"sa": "sa(&a)", "ra": "ra(&a)", "rra": "rra(&a)", "sb": "sb(&b)",
            "rb": "rb(&b)", "rrb": "rrb(&b)"}.get(op, "%s(&a, &b)" % op)
    body = """
int na = atoi(argv[1]);
t_stack *a = t__args(na + 1, argv + 1);
t_stack *b = t__args(argc - na - 1, argv + na + 1);
%s;
fflush(stdout);
fprintf(stderr, "%%s|%%s", t__dump(a), t__dump(b));
t__free(a);
t__free(b);
""" % call
    exes = c.unit_exe("op_" + op, op_signature(op), body, True)
    sizes = [(0, 0), (1, 1), (2, 2), (3, 0), (0, 3), (1, 0), (0, 1), (5, 4),
             (2, 5)]
    for na, nb in sizes:
        vals = rand_values(na + nb, seed=na * 10 + nb)
        if len(vals) > 2:
            vals[0], vals[1] = INT_MIN, INT_MAX
        a, b = vals[:na], vals[na:]
        res = c.run_unit(exes, "Operação " + op, [na, *a, *b])
        wa, wb = list(a), list(b)
        apply_op(op, wa, wb)
        got = res.err.strip("\n")
        want = "%s|%s" % (" ".join(map(str, wa)), " ".join(map(str, wb)))
        entrada = "%s com A=%s B=%s" % (op, a, b)
        if got != want:
            raise Fail("Operação " + op, entrada, "A|B = " + want, "A|B = " + got,
                       "Confira o último next (deve ser NULL) e a cabeça da lista.")
        if (wa, wb) != (a, b) and res.out != op + "\n":
            raise Fail("Saída da operação " + op, entrada, repr(op + "\n"),
                       repr(res.out), "Uma única linha com o nome da instrução.")


def register_op(num, op, desc, filekey, hint1, hint2):
    spec = ("Arquivo  : %s\nProtótipo: %s\nEfeito   : %s\n"
            "Imprime \"%s\\n\" no stdout (com write). Com elementos insuficientes,\n"
            "não faz nada (sem crash). Apenas religue ponteiros; não aloque."
            % (OP_FILES[filekey], op_signature(op), desc, op))
    ex(num, P4, "Operação " + op, spec, hint1, hint2)(lambda c: test_op(c, op))


register_op(26, "sa", "troca os dois primeiros de A.", "s",
            "Quais ponteiros mudam: a cabeça e dois 'next'.",
            "Separe a lógica (silenciosa) da impressão: você vai reusá-la em ss.")
register_op(27, "sb", "troca os dois primeiros de B.", "s",
            "A lógica é idêntica à de sa: não duplique código.",
            "Só muda a string impressa.")
register_op(28, "ss", "sa e sb ao mesmo tempo.", "s",
            "A saída deve ser só \"ss\", nunca \"sa\" e \"sb\".",
            "Chame a lógica silenciosa duas vezes.")
register_op(29, "pa", "move o topo de B para o topo de A.", "p",
            "Você já fez a transferência no ex21/22.",
            "B vazia: não faça nada.")
register_op(30, "pb", "move o topo de A para o topo de B.", "p",
            "Cuidado com a ordem dos parâmetros: continua (a, b).",
            "A vazia: não faça nada.")
register_op(31, "ra", "o primeiro de A vira o último.", "r",
            "Remova do topo, insira no fundo.", "0 ou 1 elemento: nada muda.")
register_op(32, "rb", "o primeiro de B vira o último.", "r",
            "Reaproveite a lógica de ra.", "Só muda a string.")
register_op(33, "rr", "ra e rb ao mesmo tempo.", "r",
            "Imprima uma única linha.", "Uma das stacks pode estar vazia.")
register_op(34, "rra", "o último de A vira o primeiro.", "x",
            "Você precisa do penúltimo nó.",
            "O penúltimo passa a apontar para NULL.")
register_op(35, "rrb", "o último de B vira o primeiro.", "x",
            "Reaproveite a lógica de rra.", "Só muda a string.")
register_op(36, "rrr", "rra e rrb ao mesmo tempo.", "x",
            "Uma única linha: \"rrr\".", "Teste com uma stack vazia.")


# ===== FASE 5 - Validação do programa =====================================
P5 = "Fase 5 - Validação dos argumentos"

MAIN_RULES = """
Arquivo : src/main.c (compilado com todos os .c de src/ e libft/)
A partir daqui o teste é no programa push_swap inteiro. Regras gerais:
  - erro: escrever "Error\\n" no stderr (fd 2) e nada no stdout;
  - nenhum vazamento, nem nos caminhos de erro.
Entradas válidas ainda não precisam ser ordenadas (isso vem depois).
Neste exercício: """


@ex(37, P5, "Sem argumentos", MAIN_RULES +
    "sem argumentos, não imprime nada.",
    "Trate argc antes de alocar qualquer coisa.")
def t37(c):
    c.expect_valid(c.push_swap(), [], silent=True, vg=True)


@ex(38, P5, "Um único número", MAIN_RULES +
    "um número válido é aceito, sem saída.",
    "Monte a stack com as funções que já existem e libere antes de sair.")
def t38(c):
    exe = c.push_swap()
    for v in ("0", "42", str(INT_MAX), str(INT_MIN), "+7", "-0"):
        c.expect_valid(exe, [v], silent=True, vg=True)


@ex(39, P5, "Números negativos", MAIN_RULES +
    "negativos (inclusive INT_MIN) são aceitos.",
    "Um '-' no começo não é uma opção de linha de comando aqui.")
def t39(c):
    exe = c.push_swap()
    c.expect_valid(exe, ["-5", "10", "0"], vg=True)
    c.expect_valid(exe, [str(INT_MIN), "-1", str(INT_MAX)], silent=True, vg=True)


@ex(40, P5, "Duplicados", MAIN_RULES +
    "valores repetidos geram erro (compare valores, não texto).",
    "\"1\", \"+1\" e \"01\" são o mesmo número.", "E \"0\" com \"-0\"?")
def t40(c):
    exe = c.push_swap()
    for args in (["1", "1", "2"], ["3", "2", "3"], ["0", "-0"], ["1", "+1"],
                 ["8", "008"], [str(INT_MIN), "5", str(INT_MIN)],
                 [str(i) for i in range(100)] + ["50"]):
        c.expect_error(exe, args, vg=True)


@ex(41, P5, "Letras e símbolos", MAIN_RULES + "texto não numérico gera erro.",
    "Valide a string antes de convertê-la.", "ft_atoi aceita \"12abc\"; você não.")
def t41(c):
    exe = c.push_swap()
    for args in (["abc", "2", "3"], ["12a"], ["1", "-"], ["+"], ["--1"],
                 ["1.5"], ["1", "2", "3x"], ["0x1"]):
        c.expect_error(exe, args, vg=True)


@ex(42, P5, "Fora do intervalo de int", MAIN_RULES +
    "valores além de INT_MIN/INT_MAX geram erro.",
    "Use ft_parse_int do ex07.")
def t42(c):
    exe = c.push_swap()
    for v in ("2147483648", "-2147483649", "4294967297", "9" * 100):
        c.expect_error(exe, [v], vg=True)
        c.expect_error(exe, ["1", v, "3"], vg=True)
    c.expect_valid(exe, [str(INT_MIN), str(INT_MAX)], silent=True)


@ex(43, P5, "Argumentos com espaços", MAIN_RULES + """
cada argumento pode conter vários números separados por espaços:
  ./push_swap "1 2 3"      ./push_swap "1 2" 3
Argumento vazio ou só com espaços é erro.""",
    "Você vai precisar quebrar a string (um split seu).",
    "Duplicados devem ser detectados entre argumentos diferentes.",
    "O split aloca várias coisas: libere todas, também no erro.")
def t43(c):
    exe = c.push_swap()
    for args in (["1 2 3"], ["1 2", "3"], ["  1   2  ", "  3"],
                 ["-3 -2", "-1 0"]):
        c.expect_valid(exe, args, silent=True, vg=True)
    c.expect_valid(exe, ["3 1 2"], vg=True)
    for args in ([""], ["   "], ["1", ""], ["", "1"], ["1 2", "2"], ["1 2 2"],
                 ["1 a 3"], ["1 2147483648"]):
        c.expect_error(exe, args, vg=True)


@ex(44, P5, "Já ordenados", MAIN_RULES + "entrada ordenada não produz nenhuma saída.",
    "Nenhuma instrução e nenhum debug no stdout.")
def t44(c):
    exe = c.push_swap()
    for args in (["1", "2", "3"], ["-10", "-5", "0", "7"], ["1 2 3 4 5"],
                 [str(i) for i in range(-50, 50)]):
        c.expect_valid(exe, args, silent=True, vg=len(args) < 10)


@ex(45, P5, "Inválidos misturados", MAIN_RULES +
    "um único item inválido em qualquer posição invalida tudo.",
    "Valide TUDO antes de imprimir qualquer instrução.")
def t45(c):
    exe = c.push_swap()
    for args in (["3", "2", "1", "x"], ["x", "3", "2"], ["5", "4", "5", "1"],
                 ["3 2", "1 b"], ["9", "8", "2147483648"], ["2", "1", ""]):
        c.expect_error(exe, args, vg=True)


# ===== FASE 6 - Ordenação simples =========================================
P6 = "Fase 6 - Ordenação simples"


def sort_exes(c, fn, protos, one_stack=False, index=False):
    call = "%s(&a)" % fn if one_stack else "%s(&a, &b)" % fn
    pre = "index_stack(a);\n" if index else ""
    if index:
        protos += "\nint index_stack(t_stack *a);"
    body = """
t_stack *a = t__args(argc, argv);
t_stack *b = NULL;
%s%s;
fflush(stdout);
fprintf(stderr, "%%s|%%s", t__dump(a), t__dump(b));
(void)b;
t__free(a);
t__free(b);
""" % (pre, call)
    return c.unit_exe("sort_" + fn, protos, body, True)


def check_sort(c, exes, values, limit, name):
    res = c.run_unit(exes, name, values, timeout=40)
    entrada = short(" ".join(map(str, values)), 900)
    count = simulate(values, res.out, name, entrada, limit)
    state = res.err.strip("\n")
    want = " ".join(map(str, sorted(values))) + "|"
    if len(values) < 100 and state != want:
        raise Fail(name, entrada, "stacks reais A|B = " + want, state,
                   "A saída impressa não corresponde ao que mudou na memória.")
    return count


@ex(46, P6, "A stack está ordenada?", """
Arquivo  : src/sorting/sort_small.c
Protótipo: int stack_is_sorted(t_stack *s);   // 1 = crescente do topo ao fundo
Vazia e com 1 elemento contam como ordenadas.
""", "Compare cada nó com o seguinte.", "Não acesse next->value se next é NULL.")
def t46(c):
    cases = [([], 1), ([1], 1), ([1, 2, 3], 1), ([INT_MIN, 0, INT_MAX], 1),
             ([2, 1], 0), ([1, 3, 2], 0), ([2, 1, 3], 0),
             ([INT_MAX, INT_MIN], 0), ([1, 2, 3, 4, 0], 0)]
    body = ""
    for i, (v, want) in enumerate(cases):
        body += ('int v%d[] = {%s};\nt_stack *s%d = t__mk(v%d, %d);\n'
                 't__int("[%s]", %d, stack_is_sorted(s%d));\nt__free(s%d);\n'
                 % (i, c_list(v), i, i, len(v), c_list(v), want, i, i))
    stack_unit(c, "ex46", "int stack_is_sorted(t_stack *);", body)


def three(c, perms):
    exes = sort_exes(c, "sort_three", "void sort_three(t_stack **a);", True)
    for p in perms:
        check_sort(c, exes, list(p), 0 if list(p) == sorted(p) else 2,
                   "sort_three")


@ex(47, P6, "Três números: casos de um movimento", """
Arquivo  : src/sorting/sort_three.c
Protótipo: void sort_three(t_stack **a);
Resolva primeiro: [2 1 3], [3 1 2], [2 3 1] e [1 2 3].
Use apenas as operações oficiais (no máximo 2 instruções).
""", "No papel: o que sa, ra e rra fazem com cada um desses casos?",
    "Onde está o maior elemento?")
def t47(c):
    three(c, [(2, 1, 3), (3, 1, 2), (2, 3, 1), (1, 2, 3)])


@ex(48, P6, "Três números: todas as combinações", """
Mesma função sort_three: agora as 6 permutações (máximo 2 instruções).
""", "Faltam os casos que precisam de dois movimentos.",
    "Colocando o maior no fundo, o que sobra?")
def t48(c):
    three(c, itertools.permutations([1, 2, 3]))


@ex(49, P6, "sort_three genérica", """
Mesma função sort_three, agora com quaisquer valores (negativos, INT_MIN,
INT_MAX). Compare os valores entre si; não presuma 1, 2, 3.
""", "Subtrair dois ints para comparar pode estourar: use < e >.")
def t49(c):
    for values in ([INT_MIN, 0, INT_MAX], [-30, -20, -10], [5, 500, 50000]):
        three(c, itertools.permutations(values))


@ex(50, P6, "Dois números", """
Arquivo  : src/sorting/sort_small.c
Protótipo: void sort_two(t_stack **a);
No máximo 1 instrução; nenhuma se já estiver ordenado.
""", "Só existem dois casos.")
def t50(c):
    exes = sort_exes(c, "sort_two", "void sort_two(t_stack **a);", True)
    for v in ([1, 2], [2, 1], [INT_MAX, INT_MIN], [-1, -2]):
        check_sort(c, exes, v, 0 if v == sorted(v) else 1, "sort_two")


def small_perms(c, fn, n, limit):
    exes = sort_exes(c, fn, "void %s(t_stack **a, t_stack **b);" % fn)
    base = [INT_MIN, -7, 0, 42, INT_MAX][:n]
    perms = list(itertools.permutations(base))
    if c.quick:
        perms = perms[::max(1, len(perms) // 8)]
    full = c.quick
    for i, p in enumerate(perms):
        # valgrind só numa amostra: o ASan já cobre todas as permutações
        c.quick = full or i % 12 != 1
        try:
            check_sort(c, exes, list(p), limit, fn)
        finally:
            c.quick = full


@ex(51, P6, "Quatro números", """
Arquivo  : src/sorting/sort_small.c
Protótipo: void sort_four(t_stack **a, t_stack **b);
Todas as 24 permutações, no máximo 12 instruções, B vazia ao final.
""", "Reduza a um problema que você já resolveu.",
    "Leve o menor para B, ordene 3, devolva.",
    "Para trazer o menor ao topo, ra ou rra? Depende da posição.")
def t51(c):
    small_perms(c, "sort_four", 4, 12)


@ex(52, P6, "Cinco números", """
Arquivo  : src/sorting/sort_small.c
Protótipo: void sort_five(t_stack **a, t_stack **b);
Todas as 120 permutações, no máximo 12 instruções, B vazia ao final.
""", "Mesma ideia do ex51, um nível acima.",
    "Estourou o limite? Você está girando pelo lado mais longo.")
def t52(c):
    small_perms(c, "sort_five", 5, 12)


# ===== FASE 7 - Indexação =================================================
P7 = "Fase 7 - Indexação e normalização"


def minmax(c, fn, pick):
    body = ""
    cases = [[5], [3, 1, 2], [-10, 50, 0], [INT_MAX, INT_MIN, 0],
             [-5, -2, -9], [1, 2, 3, 4, 100], [100, 4, 3, 2, 1]]
    for i, v in enumerate(cases):
        body += ('int v%d[] = {%s};\nt_stack *s%d = t__mk(v%d, %d);\n'
                 't__int("%s de [%s]", %s, %s(s%d));\nt__free(s%d);\n'
                 % (i, c_list(v), i, i, len(v), fn, c_list(v), c_int(pick(v)),
                    fn, i, i))
    stack_unit(c, fn, "int %s(t_stack *s);" % fn, body)


@ex(53, P7, "Menor número", """
Arquivo  : src/sorting/index_stack.c
Protótipo: int stack_min(t_stack *s);   // s nunca vazia neste teste
""", "Qual o valor inicial correto? Não é 0.")
def t53(c):
    minmax(c, "stack_min", min)


@ex(54, P7, "Maior número", """
Arquivo  : src/sorting/index_stack.c
Protótipo: int stack_max(t_stack *s);
""", "Todos negativos: seu valor inicial ainda funciona?")
def t54(c):
    minmax(c, "stack_max", max)


@ex(55, P7, "Cópia ordenada", """
Arquivo  : src/sorting/index_stack.c
Protótipo: int *sorted_copy(int *arr, int size);
Devolve um novo array (malloc) ordenado; o original não muda. size >= 1.
""", "Copie primeiro, ordene a cópia.",
    "Um algoritmo O(n^2) simples basta para n = 500.")
def t55(c):
    body = ""
    for i, v in enumerate([[1], [3, 1, 2], [INT_MAX, -1, INT_MIN, 0],
                           rand_values(60, 5)]):
        s = sorted(v)
        body += """
int a%(i)d[] = {%(v)s};
int o%(i)d[] = {%(v)s};
int w%(i)d[] = {%(s)s};
int *r%(i)d = sorted_copy(a%(i)d, %(n)d);
TRUE_("sorted_copy, caso %(i)d", r%(i)d && r%(i)d != a%(i)d, "array novo");
TRUE_("sorted_copy, caso %(i)d", !memcmp(r%(i)d, w%(i)d, sizeof w%(i)d), "ordenado");
TRUE_("sorted_copy, caso %(i)d", !memcmp(a%(i)d, o%(i)d, sizeof o%(i)d), "original intacto");
free(r%(i)d);
""" % {"i": i, "v": c_list(v), "s": c_list(s), "n": len(v)}
    c.unit("ex55", "int *sorted_copy(int *arr, int size);", body)


@ex(56, P7, "Atribuir índices a um array", """
Arquivo  : src/sorting/index_stack.c
Protótipo: int *index_array(int *arr, int size);
Novo array (malloc) onde r[i] é a posição de arr[i] na ordem crescente
(0 .. size-1). Ex.: {50,-10,100,20,0} -> {3,0,4,2,1}.
""", "Use a cópia ordenada como tabela de consulta.",
    "Libere a cópia temporária.")
def t56(c):
    body = ""
    for i, v in enumerate([[50, -10, 100, 20, 0], [7],
                           [INT_MAX, INT_MIN], rand_values(50, 9)]):
        order = sorted(v)
        body += """
int a%(i)d[] = {%(v)s};
int w%(i)d[] = {%(w)s};
int *r%(i)d = index_array(a%(i)d, %(n)d);
TRUE_("index_array", r%(i)d != NULL, "array alocado");
for (int k = 0; k < %(n)d; k++)
    t__int("index_array, caso %(i)d (um dos elementos)", w%(i)d[k], r%(i)d[k]);
free(r%(i)d);
""" % {"i": i, "v": c_list(v), "w": c_list([order.index(x) for x in v]),
            "n": len(v)}
    c.unit("ex56", "int *index_array(int *arr, int size);", body)


INDEX_BODY = """
t_stack *a = t__args(argc, argv);
t_stack *n;
int ret = index_stack(a);
t__int("retorno de index_stack", 1, !!ret);
for (n = a; n; n = n->next)
    fprintf(stderr, "%d:%d ", n->value, n->index);
t__free(a);
"""


def check_index(c, cases):
    exes = c.unit_exe("index", "int index_stack(t_stack *a);", INDEX_BODY, True)
    for v in cases:
        res = c.run_unit(exes, "index_stack", v)
        order = sorted(v)
        want = "".join("%d:%d " % (x, order.index(x)) for x in v)
        if res.err != want:
            raise Fail("index_stack (valor:índice)", short(v), want, res.err,
                       "Os valores não mudam; só o campo index.")


@ex(57, P7, "Índices na stack", """
Arquivo  : src/sorting/index_stack.c
Protótipo: int index_stack(t_stack *a);
Preenche o campo index de cada nó (0 .. n-1) sem alterar valores nem ordem.
Retorna 1, ou 0 se um malloc falhar. Stack vazia: retorna 1.
""", "Você pode reaproveitar o ex56 ou contar quantos são menores.",
    "Cuidado com malloc(0) e vazamentos temporários.")
def t57(c):
    check_index(c, [[], [4], [50, 10, 100, 20, 30], [3, 2, 1]])


@ex(58, P7, "Índices com negativos e extremos", """
Mesma função index_stack, com negativos, INT_MIN, INT_MAX e 500 valores.
""", "Não use o próprio valor como índice nem subtraia para comparar.")
def t58(c):
    check_index(c, [[50, -10, 100, 20, 0], [INT_MAX, INT_MIN, 0, -1, 1],
                    rand_values(500, 3)])


# ===== FASE 8 - Radix =====================================================
P8 = "Fase 8 - Radix Sort"


@ex(59, P8, "Converter para binário", """
Arquivo  : src/sorting/radix_sort.c
Protótipo: void int_to_binary(int n, char *out);
n >= 0. Escreve a representação binária sem zeros à esquerda ("0" para 0),
terminada em '\\0'. out tem pelo menos 33 bytes.
""", "Os restos da divisão por 2 saem na ordem inversa.", "Trate n == 0.")
def t59(c):
    body = "char out[33];\n"
    for n in (0, 1, 2, 5, 8, 42, 255, 499, INT_MAX):
        body += ('memset(out, 88, 33);\nint_to_binary(%d, out);\n'
                 't__str("int_to_binary(%d)", "%s", out);\n'
                 % (n, n, format(n, "b")))
    c.unit("ex59", "void int_to_binary(int n, char *out);", body)


@ex(60, P8, "Quantos bits?", """
Arquivo  : src/sorting/radix_sort.c
Protótipo: int count_bits(int n);
n >= 0. Número de bits necessários para escrever n (count_bits(0) == 0).
""", "Quantos deslocamentos até o número virar zero?")
def t60(c):
    body = "".join('t__int("count_bits(%d)", %d, count_bits(%d));\n'
                   % (n, n.bit_length(), n)
                   for n in (0, 1, 2, 3, 4, 7, 8, 99, 499, 1023, 1024, INT_MAX))
    c.unit("ex60", "int count_bits(int n);", body)


@ex(61, P8, "Consultar um bit", """
Arquivo  : src/sorting/radix_sort.c
Protótipo: int get_bit(int n, int pos);   // retorna exatamente 0 ou 1
n >= 0, pos de 0 (menos significativo) a 30.
""", "Desloque e depois isole com máscara.", "Retorne 1, não o valor da máscara.")
def t61(c):
    body = "".join('t__int("get_bit(%d, %d)", %d, get_bit(%d, %d));\n'
                   % (n, p, (n >> p) & 1, n, p)
                   for n in (0, 1, 5, 42, 499, INT_MAX)
                   for p in (0, 1, 2, 3, 5, 8, 30))
    c.unit("ex61", "int get_bit(int n, int pos);", body)


def check_pass(c, fn, expected_fn):
    body = """
int bit = atoi(argv[1]);
t_stack *a = t__args(argc - 1, argv + 1);
t_stack *b = NULL;
index_stack(a);
%s(&a, &b, bit);
fflush(stdout);
fprintf(stderr, "%%s|%%s", t__dump(a), t__dump(b));
t__free(a);
t__free(b);
""" % fn
    protos = ("int index_stack(t_stack *a);\n"
              "void %s(t_stack **a, t_stack **b, int bit);" % fn)
    exes = c.unit_exe(fn, protos, body, True)
    for n, bit in ((5, 0), (8, 0), (8, 1), (8, 2), (13, 3), (2, 0)):
        values = rand_values(n, seed=n + bit)
        order = sorted(values)
        res = c.run_unit(exes, fn, [bit, *values])
        wa, wb = expected_fn(values, lambda x: (order.index(x) >> bit) & 1)
        want = "%s|%s" % (" ".join(map(str, wa)), " ".join(map(str, wb)))
        entrada = "bit %d, A = %s (índices %s)" % (
            bit, values, [order.index(x) for x in values])
        if res.err.strip("\n") != want:
            raise Fail(fn, entrada, "A|B = " + want, "A|B = " + res.err.strip("\n"))
        a, b = list(values), []
        for op in res.out.split():
            if op not in OPS:
                raise Fail(fn, entrada, "somente instruções oficiais", repr(op))
            apply_op(op, a, b)
        if (a, b) != (wa, wb):
            raise Fail(fn, entrada, "instruções impressas coerentes com a memória",
                       res.out)


@ex(62, P8, "Separar pelo bit", """
Arquivo  : src/sorting/radix_sort.c
Protótipo: void radix_split(t_stack **a, t_stack **b, int bit);
Os nós já têm index. Visite cada elemento de A exatamente uma vez: se o bit
do INDEX for 0, pb; se for 1, ra. Não devolva nada de B.
""", "O tamanho de A muda durante o loop. Meça antes de começar.",
    "Use o campo index, não value.")
def t62(c):
    check_pass(c, "radix_split",
               lambda v, bit: ([x for x in v if bit(x)],
                               [x for x in v if not bit(x)][::-1]))


@ex(63, P8, "Uma passagem completa", """
Arquivo  : src/sorting/radix_sort.c
Protótipo: void radix_pass(t_stack **a, t_stack **b, int bit);
radix_split seguido de devolver TODOS os elementos de B para A.
""", "Resultado: os de bit 0 antes dos de bit 1, mantendo a ordem relativa.")
def t63(c):
    check_pass(c, "radix_pass",
               lambda v, bit: ([x for x in v if not bit(x)]
                               + [x for x in v if bit(x)], []))


def radix_check(c, sizes, limits, seeds):
    exes = sort_exes(c, "radix_sort",
                     "void radix_sort(t_stack **a, t_stack **b);", index=True)
    stats = []
    for n, limit in zip(sizes, limits):
        for seed in range(2 if c.quick else seeds):
            stats.append((n, check_sort(c, exes, rand_values(n, seed * 31 + n),
                                        limit, "radix_sort com %d números" % n)))
    return stats


@ex(64, P8, "Radix completo", """
Arquivo  : src/sorting/radix_sort.c
Protótipo: void radix_sort(t_stack **a, t_stack **b);
Os nós já chegam com index preenchido (o teste chama index_stack antes).
Repita a passagem para todos os bits necessários.
""", "Quantos bits tem o maior índice?",
    "O maior índice é n-1, não n.")
def t64(c):
    radix_check(c, [4, 8], [None, None], 6)


@ex(65, P8, "Integração de pa e pb", """
radix_sort para qualquer tamanho de 2 a 9 (inclusive potências de 2 e
vizinhos), com B vazia ao final e negativos na entrada.
""", "Teste os limites: 2, 3, 4, 5, 8, 9.")
def t65(c):
    radix_check(c, list(range(2, 10)), [None] * 8, 4)


@ex(66, P8, "10 números", "radix_sort com 10 números: máximo 70 instruções.",
    "10 números precisam de 4 passagens. Você faz mais que isso?")
def t66(c):
    radix_check(c, [10], [70], 8)


@ex(67, P8, "100 números", "radix_sort com 100 números: máximo 1084 instruções.",
    "100 números precisam de 7 passagens.",
    "Não faça passagens sobre bits que são sempre zero.")
def t67(c):
    radix_check(c, [100], [1084], 5)


@ex(68, P8, "500 números", "radix_sort com 500 números: máximo 6784 instruções.",
    "500 números precisam de 9 passagens.",
    "Se estiver lento, procure stack_size dentro da condição de um loop.")
def t68(c):
    radix_check(c, [500], [6784], 3)


# ===== FASE 9 - Otimização ================================================
P9 = "Fase 9 - Otimização"
SMALL_LIMITS = {2: 1, 3: 2, 4: 12, 5: 12}


def redundant(output):
    pairs = {("sa", "sa"), ("sb", "sb"), ("ra", "rra"), ("rra", "ra"),
             ("rb", "rrb"), ("rrb", "rb"), ("pa", "pb"), ("pb", "pa")}
    ops = output.split()
    return [p for p in zip(ops, ops[1:]) if p in pairs]


@ex(69, P9, "Dispatcher sem desperdício", """
Arquivo  : src/sorting/sort.c
Protótipo: void sort_stack(t_stack **a, t_stack **b);
Escolhe a estratégia pelo tamanho (nada se ordenada; 2, 3, 4, 5; grandes) e o
main.c passa a chamá-la. Para 2 a 5 elementos não pode haver pares que se
anulam em sequência (ex.: ra seguido de rra, pb seguido de pa).
Lembre de indexar antes de usar o radix.
""", "Primeiro 'if': já está ordenada?",
    "Quem chama index_stack? Decida em um único lugar.")
def t69(c):
    exe = c.push_swap()
    for n in (2, 3, 4, 5):
        perms = list(itertools.permutations([-3, 0, 5, 9, 12][:n]))
        if c.quick:
            perms = perms[::5]
        for p in perms:
            res = c.run_program(exe, p, "Programa completo")
            entrada = " ".join(map(str, p))
            simulate(list(p), res.out, "Programa completo", entrada,
                     SMALL_LIMITS[n])
            if redundant(res.out):
                raise Fail("Operações que se anulam", entrada,
                           "nenhum par inútil", str(redundant(res.out)[0]))
    for n in (6, 10, 100):
        c.expect_sorts(exe, rand_values(n, n))
    c.expect_sorts(exe, [3, 1, 2], args=["3 1", "2"], vg=True)
    c.expect_sorts(exe, rand_values(8, 1), vg=True)


@ex(70, P9, "Detectar listas ordenadas", """
O programa não imprime nada para entradas já ordenadas, de qualquer tamanho;
quase ordenadas (só um par trocado) continuam sendo ordenadas corretamente.
""", "A checagem vem antes de qualquer escolha de algoritmo.")
def t70(c):
    exe = c.push_swap()
    for n in (1, 2, 5, 100, 500):
        values = sorted(rand_values(n, n))
        c.expect_valid(exe, values, silent=True)
        if n > 1:
            values[-1], values[-2] = values[-2], values[-1]
            c.expect_sorts(exe, values)


@ex(71, P9, "Contador de movimentos", """
Arquivo : drills/ex71.c (programa independente)
Lê instruções do stdin (uma por linha) e imprime a quantidade seguida de "\\n".
Se alguma linha não for uma das 11 instruções oficiais: "Error\\n" no stderr e
nada no stdout. Entrada vazia: 0.
Uso: ./push_swap 3 2 1 | ./contador
""", "read() pode entregar a linha em pedaços: leia byte a byte ou use buffer.",
    "A última linha também termina com \\n.")
def t71(c):
    exe = c.drill("drills/ex71.c")
    rng = random.Random(71)
    big = [rng.choice(OPS) for _ in range(6000)]
    for ops in ([], ["sa"], list(OPS), big):
        res = c.run_program(exe, [], "Contador", stdin="".join(o + "\n" for o in ops),
                            vg=len(ops) < 20)
        if res.out != "%d\n" % len(ops):
            raise Fail("Contador", short(ops, 200), "%d" % len(ops), repr(res.out))
    for bad in ("sx\n", "sa\nrrrr\n", "sa\n\n", " sa\n"):
        res = c.run_program(exe, [], "Contador: instrução inválida", stdin=bad)
        if res.err != "Error\n" or res.out:
            raise Fail("Contador: instrução inválida", repr(bad),
                       "stderr 'Error\\n', stdout vazio",
                       "stderr %r, stdout %r" % (res.err, res.out))


def bench(c, exe, n, runs, limit, label=None):
    counts = [c.expect_sorts(exe, rand_values(n, 1000 + n + i), limit)
              for i in range(2 if c.quick else runs)]
    if not c.quick:
        print("    %-12s n=%-4d média %7.1f | pior %5d | limite %s"
              % (label or "aleatório", n, sum(counts) / len(counts),
                 max(counts), limit))
    return max(counts)


@ex(72, P9, "Comparar entradas", """
Benchmark do seu push_swap com entradas diferentes: invertida, quase ordenada,
só negativos, extremos de int e aleatória. Todas devem ordenar; com 100
elementos o limite é 1500 instruções.
""", "Entradas extremas costumam revelar erros de comparação.")
def t72(c):
    exe = c.push_swap()
    nearly = list(range(100))
    nearly[10], nearly[60] = nearly[60], nearly[10]
    cases = {"invertida": list(range(100, 0, -1)), "quase": nearly,
             "negativos": [-x for x in rand_values(300, 2) if x > 0][:100],
             "extremos": rand_values(98, 4) + [INT_MAX, INT_MIN]}
    for label, values in cases.items():
        count = c.expect_sorts(exe, values, 1500)
        if not c.quick:
            print("    %-10s %d instruções" % (label, count))
    bench(c, exe, 100, 5, 1500)


def quiz(c, rel, questions):
    """Respostas em um arquivo texto 'chave=valor'."""
    path = c.root / rel
    model = "\n".join("# %s\n%s=" % (q, k) for k, q, _ in questions)
    if not path.is_file():
        raise Fail("Arquivo de respostas ausente", rel,
                   "crie o arquivo com este modelo", "não encontrado",
                   "\n" + model)
    answers = {}
    for line in path.read_text(errors="replace").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, val = line.split("=", 1)
            answers[key.strip()] = val.strip().lower()
    for key, question, accepted in questions:
        if answers.get(key, "") not in accepted:
            raise Fail("Resposta incorreta ou vazia: " + key, question,
                       "resposta correta (não revelada)",
                       repr(answers.get(key, "")))


@ex(73, P9, "Analisar o Radix", """
Arquivo : respostas/ex73.txt, uma resposta numérica por linha (chave=valor):
  passagens_100=  (quantas passagens de bit para 100 números?)
  passagens_500=  (e para 500?)
  movimentos_split=  (quantas instruções um radix_split faz com n elementos
                      quando n = 100?)
  pa_8=  (quantos pa a PRIMEIRA passagem faz com n = 8, índices 0..7?)
""", "O maior índice define o número de bits.",
    "Cada elemento recebe exatamente uma instrução no split.",
    "Quantos índices de 0 a 7 têm o último bit igual a 0?")
def t73(c):
    quiz(c, "respostas/ex73.txt", [
        ("passagens_100", "passagens de bit para 100 números", {"7"}),
        ("passagens_500", "passagens de bit para 500 números", {"9"}),
        ("movimentos_split", "instruções de um radix_split com n = 100", {"100"}),
        ("pa_8", "quantos pa na primeira passagem com n = 8", {"4"})])


@ex(74, P9, "Estratégias para conjuntos pequenos", """
O programa completo respeita: 2 números <= 1 instrução, 3 <= 2, 4 e 5 <= 12,
e nenhuma permutação pode falhar. Inclui entradas com um único argumento.
""", "Revise a escolha entre ra e rra pela posição do menor.")
def t74(c):
    exe = c.push_swap()
    for n, limit in SMALL_LIMITS.items():
        perms = list(itertools.permutations([INT_MIN, -1, 0, 1, INT_MAX][:n]))
        if c.quick:
            perms = perms[::7]
        for i, p in enumerate(perms):
            args = [" ".join(map(str, p))] if i % 2 else None
            c.expect_sorts(exe, list(p), limit, args=args)


@ex(75, P9, "Custos da estratégia de inserção (Turk)", """
Estude o algoritmo Turk e implemente suas duas peças de custo.
Arquivo   : src/sorting/cost.c
Protótipos: int rotation_cost(int pos, int size);
   Rotações para levar a posição pos (0 = topo) ao topo: positivo = usar ra,
   negativo = usar rra; escolha o caminho mais curto (empate: qualquer um).
            int combined_cost(int cost_a, int cost_b);
   Total de instruções para executar as duas rotações, aproveitando rr/rrr.
""", "Para baixo, a posição pos está a quantos movimentos do topo?",
    "Mesmo sentido: as rotações se sobrepõem. Sentidos opostos: somam.")
def t75(c):
    body = ""
    for size in range(1, 12):
        for pos in range(size):
            up, down = pos, size - pos
            cond = []
            if up <= down or pos == 0:
                cond.append("r == %d" % up)
            if down <= up and pos:
                cond.append("r == %d" % -down)
            body += ('{ int r = rotation_cost(%d, %d); if (!(%s)) { char g[16]; '
                     'sprintf(g, "%%d", r); t__fail("rotation_cost(%d, %d)", '
                     '"caminho mais curto, com o sinal certo", g); } }\n'
                     % (pos, size, " || ".join(cond), pos, size))
    for x in (-4, -1, 0, 2, 5):
        for y in (-3, 0, 1, 7):
            want = max(abs(x), abs(y)) if x * y >= 0 else abs(x) + abs(y)
            body += ('t__int("combined_cost(%d, %d)", %d, combined_cost(%d, %d));\n'
                     % (x, y, want, x, y))
    c.unit("ex75", "int rotation_cost(int pos, int size);\n"
           "int combined_cost(int cost_a, int cost_b);", body)


@ex(76, P9, "Escolha algorítmica", """
Escolha a estratégia final (Radix ou inserção/Turk) para sort_stack.
Metas do enunciado v1.2 (pior caso): 100 números < 2000 e 500 < 12000
(mínimo); < 1500 / < 8000 (bom); < 700 / < 5500 (excelente).
O tutor mostra a faixa atingida. A Fase 13 reaproveita essa escolha como
base do modo adaptativo.
""", "Meça antes de decidir: o ex71 ajuda.",
    "Com inserção, calcule o custo de cada candidato e mova o mais barato.")
def t76(c):
    exe = c.push_swap()
    w100 = bench(c, exe, 100, 15, 1999)
    w500 = bench(c, exe, 500, 5, 11999)
    if not c.quick:
        for n, worst in ((100, w100), (500, w500)):
            label = "excelente" if worst < (700 if n == 100 else 5500) else \
                "bom" if worst < (1500 if n == 100 else 8000) else "mínimo"
            print("    faixa do enunciado para n=%d: %s" % (n, label))


# ===== FASE 10 - Integração ===============================================
P10 = "Fase 10 - Programa principal"


@ex(77, P10, "main.c limpo", """
Integração 1: o main só orquestra (parsing, stacks, ordenação, limpeza).
Erros vão para o stderr, instruções para o stdout, sem nenhum debug.
""", "O stdout deve conter somente instruções.")
def t77(c):
    exe = c.push_swap()
    c.expect_valid(exe, [], silent=True)
    c.expect_error(exe, ["1", "um"])
    c.expect_sorts(exe, [5, 2, 8, 1, 4], 12, vg=True)
    text = (c.root / "src/main.c").read_text(errors="replace")
    if re.search(r"\bstack_print\s*\(", text):
        raise Fail("Debug no main", "src/main.c", "sem chamadas a stack_print",
                   "stack_print encontrado")


@ex(78, P10, "Cabeçalho completo", """
Integração 2: includes/push_swap.h declara (com include guard) as funções
usadas entre arquivos, no mínimo: as 11 operações, stack_new, stack_add_back,
stack_size, stack_clear, stack_is_sorted, index_stack, sort_stack.
""", "O header precisa funcionar incluído duas vezes.",
    "Compile cada .c incluindo apenas o que ele precisa.")
def t78(c):
    names = list(OPS) + ["stack_new", "stack_add_back", "stack_size",
                         "stack_clear", "stack_is_sorted", "index_stack",
                         "sort_stack"]
    body = "".join("(void)&%s;\n" % n for n in names)
    stack_unit(c, "ex78", '#include "push_swap.h"\n#include "push_swap.h"', body)


def symbols(c, rel):
    c.need(rel)
    obj = c.compile_obj(c.root / rel, False)
    out = execute(["nm", str(obj)]).out
    defined, undefined, data = set(), set(), set()
    for line in out.splitlines():
        parts = line.split()
        if len(parts) < 2:
            continue
        kind, name = parts[-2], parts[-1].lstrip("_") if sys.platform == "darwin" \
            else parts[-1]
        if kind == "U":
            undefined.add(name)
        elif kind == "T":
            defined.add(name)
        elif kind in ("B", "D", "C", "G", "S"):
            data.add(name)
    return defined, undefined, data


@ex(79, P10, "Operações separadas", """
Integração 3: as operações ficam em src/operations/:
swap.c (sa sb ss), push.c (pa pb), rotate.c (ra rb rr),
reverse_rotate.c (rra rrb rrr).
""", "Funções auxiliares usadas só no arquivo podem ser static.")
def t79(c):
    groups = {"s": {"sa", "sb", "ss"}, "p": {"pa", "pb"},
              "r": {"ra", "rb", "rr"}, "x": {"rra", "rrb", "rrr"}}
    for key, names in groups.items():
        defined = symbols(c, OP_FILES[key])[0]
        if names - defined:
            raise Fail("Operação no arquivo errado", OP_FILES[key],
                       "definir " + ", ".join(sorted(names)),
                       "faltam: " + ", ".join(sorted(names - defined)))


@ex(80, P10, "Parsing separado da ordenação", """
Integração 4: src/parsing.c e src/validation.c não chamam operações nem
funções de ordenação.
""", "Parsing devolve dados; quem decide ordenar é o main.")
def t80(c):
    banned = set(OPS) | {"sort_stack", "radix_sort", "sort_three", "sort_two",
                         "sort_four", "sort_five"}
    for rel in ("src/parsing.c", "src/validation.c"):
        defined, undefined, _ = symbols(c, rel)
        mixed = sorted((undefined | defined) & banned)
        if mixed:
            raise Fail("Responsabilidades misturadas", rel,
                       "sem referências à ordenação", ", ".join(mixed))


def project_copy(c):
    """Copia o projeto para testar o Makefile sem apagar nada do aluno."""
    c.need("Makefile")
    dst = c.build / ("proj%d" % random.randrange(10 ** 9))
    shutil.copytree(c.root, dst, ignore=shutil.ignore_patterns(
        ".git", "*.o", "*.a", "push_swap", "checker", "tutor_push_swap.py",
        PROGRESS))
    return dst


def make(cwd, *args):
    res = execute(["make", *args], cwd=str(cwd), timeout=120,
                  env={"MAKEFLAGS": "", "MFLAGS": ""})
    if res.code != 0 or res.timeout:
        raise Fail("make " + " ".join(args), "Makefile", "exit 0",
                   (res.out + res.err)[-1500:], "Receitas exigem TAB.")
    return res


@ex(81, P10, "Makefile sem relink", """
Integração 5: `make` gera ./push_swap. Um segundo `make` não recompila nem
relinka nada. Liste os .c explicitamente (sem wildcard, regra da Norma).
""", "Cada alvo deve depender dos arquivos que o geram.",
    "A regra do binário deve ter o nome do binário.")
def t81(c):
    dst = project_copy(c)
    make(dst)
    exe = dst / "push_swap"
    if not exe.is_file():
        raise Fail("make", "make", "arquivo ./push_swap", "não foi gerado")
    before = exe.stat().st_mtime_ns
    res = make(dst)
    if exe.stat().st_mtime_ns != before or re.search(r"\s-[co]\s", res.out):
        raise Fail("Relink", "make; make", "nada a fazer", res.out)
    if re.search(r"\$\(wildcard|\*\.c", (c.root / "Makefile").read_text()):
        raise Fail("Wildcard no Makefile", "Makefile", "fontes listados um a um",
                   "uso de wildcard / *.c")


@ex(82, P10, "all, clean, fclean e re", """
Integração 6: clean remove os objetos e mantém o binário; fclean remove também
o binário; re reconstrói do zero. Declare-os em .PHONY.
""", "fclean pode depender de clean; re de fclean e all.",
    "rm deve funcionar mesmo se não houver nada para remover.")
def t82(c):
    dst = project_copy(c)

    def objs():
        return list(dst.rglob("*.o"))
    make(dst, "all")
    make(dst, "clean")
    if objs() or not (dst / "push_swap").is_file():
        raise Fail("make clean", "all; clean", "sem .o, com push_swap",
                   "%d .o | binário: %s" % (len(objs()), (dst / "push_swap").is_file()))
    make(dst, "fclean")
    if (dst / "push_swap").is_file() or objs():
        raise Fail("make fclean", "fclean", "sem binário e sem .o", "sobrou algo")
    make(dst, "fclean")
    make(dst, "re")
    first = (dst / "push_swap").stat().st_mtime_ns
    make(dst, "re")
    if (dst / "push_swap").stat().st_mtime_ns == first:
        raise Fail("make re", "re; re", "recompilar tudo", "binário não mudou")
    if ".PHONY" not in (dst / "Makefile").read_text():
        raise Fail(".PHONY", "Makefile", ".PHONY declarado", "ausente")


@ex(83, P10, "Flags e regras", """
Integração 7: o Makefile compila com cc -Wall -Wextra -Werror; sem variáveis
globais; sem funções proibidas.
""", "Use uma variável CFLAGS.", "Variáveis static fora de funções também contam.")
def t83(c):
    dst = project_copy(c)
    res = make(dst)
    lines = [ln for ln in res.out.splitlines() if re.search(r"\s-c\s", ln)]
    if not lines:
        raise Fail("Compilação por objetos", "make", "comandos com -c visíveis",
                   res.out[-800:], "Não silencie a compilação com @ por enquanto.")
    for line in lines:
        if line.split()[0] != "cc" or \
                not all(f in line.split() for f in ("-Wall", "-Wextra", "-Werror")):
            raise Fail("Flags de compilação", "make",
                       "cc -Wall -Wextra -Werror -c ...", line)
    c.forbidden_check()
    for src in c.sources(with_main=True):
        obj = c.compile_obj(src, False)
        bad = [ln.split()[-1] for ln in execute(["nm", str(obj)]).out.splitlines()
               if len(ln.split()) == 3 and ln.split()[1] in "BbDdCGgSs"
               and not ln.split()[-1].startswith((".", "__", "l_", "ltmp"))]
        if bad:
            raise Fail("Variável global/estática mutável", src.name, "nenhuma",
                       ", ".join(bad))


def made_binary(c):
    dst = project_copy(c)
    make(dst)
    if not (dst / "push_swap").is_file():
        raise Fail("make", "make", "./push_swap", "não foi gerado")
    return [dst / "push_swap"]


@ex(84, P10, "Teste de integração", """
Integração 8: o binário gerado pelo SEU Makefile ordena entradas de vários
tamanhos e rejeita as inválidas.
""", "Se passa no tutor mas não aqui, o Makefile pode esquecer um arquivo.")
def t84(c):
    exe = made_binary(c)
    for n in (2, 3, 5, 6, 17, 100):
        c.expect_sorts(exe, rand_values(n, n * 7))
    for args in (["1", "1"], ["a"], ["2147483648"], [""]):
        c.expect_error(exe, args)


@ex(85, P10, "Zero vazamentos", """
Integração 9: valgrind (ou AddressSanitizer) limpo em entradas válidas,
inválidas, ordenadas, vazias e grandes.
""", "Os caminhos de erro são onde os vazamentos se escondem.")
def t85(c):
    exe = c.push_swap()
    cases = [[], ["1"], ["2", "1"], ["1", "2", "3"], ["3 2 1", "4"],
             [str(x) for x in rand_values(100, 8)]]
    errors = [[""], ["1", "a"], ["1 2", "1"], ["1 2", "3 x"],
              ["1", "2147483648"], ["5 4 3 2 1", ""]]
    for args in cases:
        c.expect_valid(exe, args, vg=True)
    for args in errors:
        c.expect_error(exe, args, vg=True)
    if not c.valgrind and sys.platform != "linux":
        print(yellow("    Aviso: sem valgrind neste sistema, vazamentos podem "
                     "não ser detectados. Rode no Linux antes de entregar."))


@ex(86, P10, "Todos os formatos válidos", """
Integração 10: "+5", "007", "-0", espaços extras, argumentos mistos, INT_MIN e
INT_MAX são processados corretamente.
""", "Converta primeiro, compare valores depois.")
def t86(c):
    exe = c.push_swap()
    c.expect_sorts(exe, [5, 7, -3, 0], args=["+5", "007", "-3", "-0"], vg=True)
    c.expect_sorts(exe, [INT_MAX, INT_MIN, 0], args=["  2147483647  -2147483648", "0"])
    c.expect_sorts(exe, [9, 8, 7, 6, 5, 4], args=["9 8 7", "6", "  5 4  "], vg=True)
    big = rand_values(500, 86)
    c.expect_sorts(exe, big, args=[" ".join(map(str, big))])


# ===== FASE 11 e 12 =======================================================
@ex(87, "Fase 11 - Testes e debugging", "Bateria completa", """
Toda a lista de testes do roteiro de uma vez: vazio, 1, 2, todas de 3, 5, 100 e
500 aleatórios, negativos, extremos, duplicados, strings inválidas, valgrind.
Se existir ./checker_linux na raiz, ele também será consultado.
""", "Anote a entrada que falhou e reproduza à mão.")
def t87(c):
    exe = c.push_swap()
    c.expect_valid(exe, [], silent=True, vg=True)
    c.expect_valid(exe, ["42"], silent=True, vg=True)
    c.expect_valid(exe, ["1", "2"], silent=True, vg=True)
    c.expect_sorts(exe, [2, 1], 1, vg=True)
    for p in itertools.permutations([-1, 0, 1]):
        c.expect_sorts(exe, list(p), 2)
    for i in range(20):
        c.expect_sorts(exe, rand_values(5, i), 12)
    for n, limit, runs in ((100, 1999, 20), (500, 11999, 5)):
        for _ in range(2 if c.quick else runs):
            c.expect_sorts(exe, random.sample(range(-10 ** 6, 10 ** 6), n), limit)
    c.expect_sorts(exe, [INT_MAX, -5, INT_MIN, 3], 12, vg=True)
    for args in (["1", "2", "1"], ["abc"], ["1", ""], ["--1"]):
        c.expect_error(exe, args, vg=True)
    checker = c.root / "checker_linux"
    if checker.is_file() and os.access(checker, os.X_OK):
        for n in (3, 5, 100, 500):
            args = [str(v) for v in rand_values(n, n + 87)]
            ops = c.run_program(exe, args, "checker").out
            res = execute([str(checker), *args], ops, 30)
            if res.out != "OK\n":
                raise Fail("checker_linux", " ".join(args), "OK", res.out + res.err)


@ex(88, "Fase 12 - Projeto final", "Defesa", """
O projeto do zero está pronto. Agora prove que sabe defendê-lo. Além de passar
em toda a regressão, responda em respostas/ex88.txt (chave=valor):
  lifo=            (sigla do princípio de uma stack)
  complexidade_radix=   (O(n), O(n log n) ou O(n^2), em número de instruções)
  indexar=         (s/n: o radix ordenaria negativos direto pelos bits deste
                    algoritmo, sem indexar?)
  rr_conta=        (quantas instruções o rr conta na saída?)
Crie também um README.md explicando suas decisões (mínimo 100 palavras).
""", "Releia o seu radix_sort e pense no bit de sinal.",
    "Explique em voz alta cada arquivo, como faria numa avaliação.")
def t88(c):
    quiz(c, "respostas/ex88.txt", [
        ("lifo", "princípio de uma stack", {"lifo"}),
        ("complexidade_radix", "instruções do radix", {"o(n log n)", "o(nlogn)"}),
        ("indexar", "negativos sem indexar? (s/n)", {"n", "não", "nao"}),
        ("rr_conta", "quantas instruções o rr conta", {"1"})])
    readme = c.root / "README.md"
    words = len(readme.read_text(errors="replace").split()) if readme.is_file() else 0
    if words < 100:
        raise Fail("README.md", "README.md", "pelo menos 100 palavras",
                   "%d palavras" % words)
    made_binary(c)


# ===== FASE 13 - Enunciado v1.2 (estratégias, disorder, --bench) ==========
P13 = "Fase 13 - Estratégias e --bench (v1.2)"
SELECTORS = ("--simple", "--medium", "--complex", "--adaptive")
C_N2, C_N32, C_NLOGN = "o(n^2)", "o(n√n)", "o(nlogn)"
CLASS_LABEL = {C_N2: "O(n²)", C_N32: "O(n√n)", C_NLOGN: "O(n log n)"}
BENCH_KEYS = list(OPS)


def norm_class(text):
    """Normaliza 'O(n²)', 'O(n^2)', 'O(n * sqrt(n))', 'O(n^1.5)'... """
    t = text.lower().replace(" ", "").replace("*", "").replace("·", "")
    t = t.replace("×", "").replace("²", "^2").replace("^{2}", "^2")
    for alt in ("n^(3/2)", "n^{3/2}", "n^1.5", "n^{1.5}", "n^(1.5)"):
        t = t.replace(alt, "n√n")
    for alt in ("sqrt(n)", "sqrtn", "n^(1/2)", "n^{1/2}", "n^0.5"):
        t = t.replace(alt, "√n")
    return t.replace("log(n)", "logn").replace("lgn", "logn")


class ClassSet:
    """Conjunto 'virtual': aceita qualquer grafia da mesma classe."""
    def __init__(self, target):
        self.target = target

    def __contains__(self, text):
        return norm_class(text) == self.target


def inversions(values):
    return sum(1 for i in range(len(values)) for j in range(i + 1, len(values))
               if values[i] > values[j])


def pairs_of(n):
    return n * (n - 1) // 2


def disorder_pct(values):
    pairs = pairs_of(len(values))
    return 100.0 * inversions(values) / pairs if pairs else 0.0


def regime(inv, pairs):
    """Regime do enunciado, só com inteiros (sem erro de ponto flutuante)."""
    if 5 * inv < pairs:
        return C_N2
    return C_N32 if 2 * inv < pairs else C_NLOGN


def perm_with_inversions(n, k, seed=0):
    """Permutação de 0..n-1 com exatamente k inversões."""
    rng = random.Random(seed)
    perm = list(range(n))
    for _ in range(k):
        i = rng.choice([x for x in range(n - 1) if perm[x] < perm[x + 1]])
        perm[i], perm[i + 1] = perm[i + 1], perm[i]
    base = sorted(rand_values(n, seed + 1))
    return [base[x] for x in perm]


def tier(n, ops):
    limits = {100: (700, 1500, 2000), 500: (5500, 8000, 12000)}[n]
    for label, lim in zip(("excelente", "bom", "mínimo"), limits):
        if ops < lim:
            return label
    return "REPROVADO"


def parse_bench(err, name, entrada):
    """Valida o formato do --bench no stderr e devolve os campos."""
    lines = err.splitlines()
    if not lines or any(not ln.startswith("[bench]") for ln in lines):
        raise Fail(name, entrada, "stderr somente com linhas '[bench] ...'",
                   short(err, 400) or "(vazio)",
                   "O --bench imprime no stderr, depois de ordenar.")
    info = {"counts": {}}
    for line in lines:
        body = line[len("[bench]"):].strip()
        found = re.fullmatch(r"disorder:\s*(\d+\.\d{2})%", body)
        if found:
            info["disorder"] = float(found.group(1))
            continue
        found = re.fullmatch(r"strategy:\s*(.+?)\s*/\s*(O\(.+\))", body)
        if found:
            info["name"], info["cls_raw"] = found.group(1), found.group(2)
            info["cls"] = norm_class(found.group(2))
            continue
        found = re.fullmatch(r"total_ops:\s*(\d+)", body)
        if found:
            info["total"] = int(found.group(1))
            continue
        if re.fullmatch(r"(\w+:\s*\d+\s*)+", body):
            for key, val in re.findall(r"(\w+):\s*(\d+)", body):
                info["counts"][key] = int(val)
            continue
        raise Fail(name, entrada, "formato '[bench] chave: valor'", repr(line),
                   "Modelo: '[bench] disorder: 40.00%' (duas casas decimais).")
    for key in ("disorder", "name", "total"):
        if key not in info:
            raise Fail(name, entrada, "linha '%s' no --bench" % key,
                       short(err, 400), "Veja o exemplo do enunciado (VI.5.1).")
    absent = [k for k in BENCH_KEYS if k not in info["counts"]]
    if absent:
        raise Fail(name, entrada, "contagem das 11 instruções",
                   "faltam: " + ", ".join(absent))
    return info


def run_bench(c, exe, flags, values, args=None, limit=None, name="Benchmark"):
    """Roda com --bench, confere a ordenação e a coerência das contagens."""
    argv = list(flags) + ([str(v) for v in values] if args is None else list(args))
    res = c.run_program(exe, argv, name, timeout=60)
    entrada = short(" ".join(argv), 700)
    total = simulate(values, res.out, name, entrada, limit)
    info = parse_bench(res.err, name, entrada)
    real = {}
    for op in res.out.split("\n")[:-1]:
        real[op] = real.get(op, 0) + 1
    if info["total"] != total:
        raise Fail(name, entrada, "total_ops = %d (linhas do stdout)" % total,
                   "total_ops = %d" % info["total"])
    for op in OPS:
        if info["counts"][op] != real.get(op, 0):
            raise Fail(name, entrada, "%s = %d no stdout" % (op, real.get(op, 0)),
                       "%s = %d no --bench" % (op, info["counts"][op]),
                       "Conte cada instrução quando ela é emitida (rr conta 1).")
    return total, info


@ex(89, P13, "Métrica de disorder", """
O enunciado v1.2 exige medir o disorder ANTES de qualquer movimento:
    disorder = pares (i < j) com a[i] > a[j]  /  total de pares   (0 a 1)
Programa: o próprio push_swap, agora com a opção --bench (stderr), que mostra
em porcentagem com duas casas decimais, por exemplo:
    $> ./push_swap --bench 4 67 3 87 23 > /dev/null
    [bench] disorder: 40.00%
Casos: ordenada = 0.00%, invertida = 100.00%, 1 elemento = 0.00% (cuidado
com a divisão por zero: não existe nenhum par), negativos e INT_MIN/INT_MAX.
""", "4 > 3, 67 > 3, 67 > 23, 87 > 23: são 4 pares errados de 10.",
    "Com n elementos há n*(n-1)/2 pares; com n = 1 esse total é 0.",
    "Compare com '>' e não com subtração: INT_MAX - INT_MIN estoura int.")
def t89(c):
    exe = c.push_swap()
    cases = [[1, 2, 3, 4, 5, 6, 7, 8, 9, 10], list(range(10, 0, -1)),
             [4, 67, 3, 87, 23], [7], [2, 1], [INT_MAX, INT_MIN, 0],
             [-5, 3, -9, 8, 0, -1]]
    cases += [rand_values(n, 89 + n) for n in (10, 50, 100)]
    for values in cases:
        total, info = run_bench(c, exe, ["--bench"], values, name="Disorder")
        want = disorder_pct(values)
        if abs(info["disorder"] - want) > 0.0051:
            raise Fail("Disorder", short(" ".join(map(str, values)), 300),
                       "%.2f%%" % want, "%.2f%%" % info["disorder"],
                       "Meça sobre a stack inicial, antes de executar operações.")


@ex(90, P13, "Seletores de estratégia", """
O push_swap aceita um seletor opcional antes dos números:
    --simple  --medium  --complex  --adaptive (padrão se nenhum for dado)
Todos devem funcionar para QUALQUER entrada: 1, 2, 3 ou 100 números, já
ordenada, invertida ou aleatória, e também com argumentos entre aspas.
Erros continuam sendo "Error\\n" no stderr (inclusive com seletor) e um
seletor sem números não imprime nada.
""", "Trate as flags antes de montar a stack; elas não são números.",
    "'--1' NÃO é uma flag: continua sendo um argumento inválido.",
    "Uma estratégia pensada para 100 números também precisa aguentar n = 1.")
def t90(c):
    exe = c.push_swap()
    sizes = (1, 2, 3, 4, 5, 7, 20) if c.quick else (1, 2, 3, 4, 5, 7, 20, 100)
    for flag in SELECTORS + (None,):
        pre = [flag] if flag else []
        for n in sizes:
            for shape, values in (("aleatória", rand_values(n, 90 + n)),
                                  ("invertida", list(range(n, 0, -1))),
                                  ("ordenada", list(range(n)))):
                args = pre + [str(v) for v in values]
                c.expect_sorts(exe, values, None, args=args, vg=(n <= 5))
        values = rand_values(6, 90)
        c.expect_sorts(exe, values, None, args=pre + [" ".join(map(str, values))])
        if pre:
            c.expect_valid(exe, pre, silent=True)
        for bad in (["0", "one", "2", "3"], ["3", "2", "3"], ["1", ""],
                    ["2147483648"], ["--1"]):
            c.expect_error(exe, pre + bad, vg=True)


@ex(91, P13, "Modo --bench", """
Com --bench, DEPOIS de ordenar, o stderr recebe (e só então):
    [bench] disorder: 49.93%
    [bench] strategy: Adaptive / O(n√n)
    [bench] total_ops: 7997
    [bench] sa: 0 sb: 0 ss: 0 pa: 500 pb: 500
    [bench] ra: 4840 rb: 1098 rr: 0 rra: 0 rrb: 1059 rrr: 0
O stdout continua só com as instruções (dá para encadear no checker). Sem
--bench o stderr fica vazio. --bench vale antes ou depois do seletor. Em caso
de erro, só "Error\\n" aparece (sem relatório). Entrada já ordenada também
mostra o relatório (0 operações).
""", "Guarde os contadores numa struct e passe um ponteiro (sem globais).",
    "total_ops é a soma das 11 contagens; rr conta como UMA instrução.",
    "Escreva o relatório com seu ft_printf em fd 2, nunca no fd 1.")
def t91(c):
    exe = c.push_swap()
    combos = [["--bench"], ["--bench", "--simple"], ["--simple", "--bench"],
              ["--bench", "--adaptive"], ["--complex", "--bench"],
              ["--medium", "--bench"]]
    values = rand_values(20, 91)
    for flags in combos:
        run_bench(c, exe, flags, values, name="--bench " + " ".join(flags))
    run_bench(c, exe, ["--bench"], [4, 67, 3, 87, 23], name="Exemplo do enunciado")
    total, info = run_bench(c, exe, ["--bench"], [1, 2, 3, 4], name="Já ordenada")
    if total != 0:
        raise Fail("Já ordenada", "--bench 1 2 3 4", "0 operações", str(total))
    c.expect_sorts(exe, values, 1999)
    for args in (["--bench", "1", "1"], ["--bench", "a"], ["--bench", "2", "x", "1"]):
        c.expect_error(exe, args, vg=True)


@ex(92, P13, "Nome e classe de cada estratégia", """
O --bench informa "Nome / Complexidade". Forçando cada seletor, o relatório
deve citar a estratégia e a classe teórica (em número de instruções):
    --simple   -> Simple   / O(n²)        (n^2 também vale)
    --medium   -> Medium   / O(n√n)       (n^1.5 ou n*sqrt(n) também valem)
    --complex  -> Complex  / O(n log n)
    --adaptive -> Adaptive / (classe do regime escolhido, ver ex93)
Sem seletor o nome tem de ser Adaptive.
""", "O nome pode vir de uma tabela de strings indexada pela estratégia.",
    "Qual das três classes você implementou de fato em cada função?")
def t92(c):
    exe = c.push_swap()
    expected = {"--simple": ("simple", C_N2), "--medium": ("medium", C_N32),
                "--complex": ("complex", C_NLOGN)}
    values = rand_values(30, 92)
    for flag, (word, cls) in expected.items():
        total, info = run_bench(c, exe, ["--bench", flag], values, name=flag)
        if word not in info["name"].lower() or info["cls"] != cls:
            raise Fail("Estratégia " + flag, flag + " --bench",
                       "%s / %s" % (word.capitalize(), CLASS_LABEL[cls]),
                       "%s / %s" % (info["name"], info["cls_raw"]))
    for flags in ([], ["--adaptive"]):
        total, info = run_bench(c, exe, ["--bench"] + flags, values, name="Adaptive")
        if not info["name"].lower().startswith("adaptive"):
            raise Fail("Estratégia padrão", " ".join(flags) or "(sem seletor)",
                       "Adaptive / ...", "%s / %s" % (info["name"], info["cls_raw"]),
                       "Sem seletor, o padrão é --adaptive.")


@ex(93, P13, "Adaptativo: regimes e limiares", """
A estratégia adaptativa escolhe o método pelo disorder medido:
    disorder < 0.2        -> método O(n²)
    0.2 <= disorder < 0.5 -> método O(n√n)
    disorder >= 0.5       -> método O(n log n)
O --bench mostra a classe do regime escolhido ("Adaptive / O(...)"). O tutor
fabrica entradas com número exato de inversões, inclusive nas fronteiras
(0.2 exato é MÉDIO, 0.5 exato é ALTO), com o seletor padrão e com --adaptive.
No README você precisa justificar os limiares e as técnicas (ex97).
""", "Compare inteiros (5*erros < pares) se o ponto flutuante te der trabalho.",
    "Os limites são: abaixo de 0.2, de 0.2 até antes de 0.5, e de 0.5 em diante.",
    "O regime é decidido uma vez, antes do primeiro movimento.")
def t93(c):
    exe = c.push_swap()
    cases = [(5, 0), (5, 1), (5, 2), (5, 3), (5, 4), (5, 5), (5, 10),
             (21, 41), (21, 42), (21, 104), (21, 105), (100, 400), (100, 989),
             (100, 990), (100, 1500), (100, 2474), (100, 2475), (100, 3500)]
    if c.quick:
        cases = cases[::3]
    for i, (n, k) in enumerate(cases):
        values = perm_with_inversions(n, k, seed=93 + i)
        flags = ["--bench"] + (["--adaptive"] if i % 2 else [])
        total, info = run_bench(c, exe, flags, values, name="Adaptativo")
        want = regime(k, pairs_of(n))
        if not info["name"].lower().startswith("adaptive") or info["cls"] != want:
            raise Fail("Regime adaptativo", "n=%d, %d inversões (disorder %.4f)"
                       % (n, k, k / pairs_of(n)), "Adaptive / " + CLASS_LABEL[want],
                       "%s / %s" % (info["name"], info["cls_raw"]),
                       "Fronteiras: 0.2 é médio (>=) e 0.5 é alto (>=).")


@ex(94, P13, "Complexidade medida em instruções", """
A classe de cada estratégia vale para o número de INSTRUÇÕES geradas. O tutor
mede a média com n = 100 e n = 400 e olha o crescimento (razão = ops400/ops100):
    O(n log n) -> ideal ~5.2 (limite aceito 7.5)
    O(n√n)     -> ideal ~8.0 (limite aceito 11)
    O(n²)      -> ideal ~16  (limite aceito 22)
É um limite superior: um método mais rápido do que a classe prometida passa.
Se estourar, a estratégia não pertence à classe que você declarou.
""", "Uma razão perto de 16 em --complex sugere um laço quadrático escondido.",
    "Procure rotações repetidas para achar o mesmo elemento várias vezes.")
def t94(c):
    exe = c.push_swap()
    bounds = (("--simple", 22, 16.0, "O(n²)"), ("--medium", 11, 8.0, "O(n√n)"),
              ("--complex", 7.5, 5.2, "O(n log n)"))
    runs = 1 if c.quick else 3
    for flag, limit, ideal, label in bounds:
        avg = {}
        for n in (100, 400):
            counts = [c.expect_sorts(
                exe, v, None, args=[flag] + [str(x) for x in v], timeout=90)
                for v in (rand_values(n, 94 + n + i) for i in range(runs))]
            avg[n] = sum(counts) / len(counts)
        ratio = avg[400] / avg[100]
        if not c.quick:
            print("    %-10s n=100: %8.0f | n=400: %8.0f | razão %5.2f (%s ~%.1f)"
                  % (flag, avg[100], avg[400], ratio, label, ideal))
        if ratio > limit:
            raise Fail("Complexidade de " + flag, "n=100 -> n=400",
                       "razão <= %.1f (%s)" % (limit, label),
                       "razão %.2f (%.0f -> %.0f instruções)"
                       % (ratio, avg[100], avg[400]),
                       "O crescimento é maior que o da classe declarada.")


@ex(95, P13, "Benchmarks do enunciado v1.2", """
Metas do enunciado (pior caso do tutor, seletor padrão, números aleatórios):
    100 números:  < 2000 (mínimo)  < 1500 (bom)  < 700 (excelente)
    500 números:  < 12000 (mínimo) < 8000 (bom)  < 5500 (excelente)
Além disso, cada seletor forçado precisa ORDENAR 100 e 500 números (sem meta
de operações, mas sem travar: máximo 60 s). O tutor mostra a faixa atingida.
""", "Meça cada estratégia separada com --bench antes de ajustar limiares.",
    "Se --complex passa e --adaptive não, o problema está na escolha do regime.")
def t95(c):
    exe = c.push_swap()
    runs = {100: 2 if c.quick else 10, 500: 1 if c.quick else 4}
    minimum = {100: 2000, 500: 12000}
    for n in (100, 500):
        worst = 0
        for i in range(runs[n]):
            values = rand_values(n, 95000 + n + i)
            ops = c.expect_sorts(exe, values, minimum[n] - 1, timeout=60)
            worst = max(worst, ops)
        if not c.quick:
            print("    padrão n=%-3d pior %6d -> faixa: %s" % (n, worst, tier(n, worst)))
    for flag in SELECTORS:
        for n in (100,) if c.quick else (100, 500):
            values = rand_values(n, 9500 + n)
            ops = c.expect_sorts(exe, values, None, timeout=60,
                                 args=[flag] + [str(v) for v in values])
            if not c.quick:
                print("    %-10s n=%-3d %6d instruções (%s)"
                      % (flag, n, ops, tier(n, ops)))


@ex(96, P13, "Norma (norminette)", """
O projeto inteiro (inclusive bônus) deve seguir a Norma: um único erro dá 0.
O tutor roda `norminette` em src/, includes/ e libft/ (se existirem). Sem a
norminette instalada, o tutor só avisa: rode-a no computador da escola antes
de entregar.
""", "Rode `norminette src includes` e corrija de cima para baixo.",
    "Funções com mais de 25 linhas ou mais de 5 por arquivo são os erros comuns.")
def t96(c):
    tool = shutil.which("norminette")
    if not tool:
        if not c.quick:
            print(yellow("    norminette não encontrada: etapa apenas informativa. "
                         "Rode-a antes de entregar."))
        return
    targets = [d for d in ("src", "includes", "libft") if (c.root / d).is_dir()]
    res = execute([tool, *targets], timeout=180, cwd=str(c.root))
    bad = [ln for ln in (res.out + res.err).splitlines()
           if ln.strip() and not ln.rstrip().endswith(": OK!")]
    if res.timeout or bad:
        raise Fail("Norma", " ".join(targets), "todos os arquivos 'OK!'",
                   "\n".join(bad[:25]) or "timeout",
                   "Cada linha 'Error:' indica regra e posição.")


def readme_problems(root):
    path = root / "README.md"
    if not path.is_file():
        return ["README.md ausente na raiz do repositório"]
    text = path.read_text(errors="replace")
    lines = text.splitlines()
    first = lines[0].strip() if lines else ""
    found = re.fullmatch(r"([*_])This project has been created as part of the 42 "
                         r"curriculum by (.+?)\.?\1\.?", first)
    problems, logins = [], []
    if not found:
        problems.append("1ª linha: em itálico, 'This project has been created as "
                        "part of the 42 curriculum by <login1>, <login2>.'")
    else:
        logins = [x.strip() for x in found.group(2).split(",")]
        if len(logins) != 2 or not all(re.fullmatch(r"[a-z0-9][a-z0-9_-]*", x)
                                       for x in logins):
            problems.append("a 1ª linha deve listar exatamente 2 logins reais "
                            "(projeto em dupla), sem <placeholders>")
    heads = " ".join(re.findall(r"^#{1,6}\s*(.+)$", text, re.M)).lower()
    for names in (("description", "descrição", "descricao"),
                  ("instructions", "instruções", "instrucoes"),
                  ("resources", "recursos")):
        if not any(n in heads for n in names):
            problems.append("seção '%s' ausente (título com #)" % names[0].capitalize())
    if not re.search(r"\bAI\b|\bIA\b|chatgpt|copilot|claude|gemini|"
                     r"inteligência artificial", text, re.I):
        problems.append("Resources: descrever o uso de IA (tarefas e partes)")
    body = "\n".join(lines[1:]).lower()
    for login in logins:
        if login.lower() not in body:
            problems.append("contribuição de '%s' não documentada" % login)
    if not re.search(r"contribut|contribui", body):
        problems.append("documentar o que cada integrante fez (contribuições)")
    for word in ("simple", "medium", "complex", "adaptive"):
        if word not in body:
            problems.append("explicar a estratégia '%s'" % word)
    if not re.search(r"disorder|desordem", body):
        problems.append("explicar a métrica de disorder")
    if not (re.search(r"0[.,]2", body) and re.search(r"0[.,]5", body)):
        problems.append("justificar os limiares 0.2 e 0.5 do adaptativo")
    if len(re.findall(r"o\(", body)) < 3:
        problems.append("argumento de complexidade (limites superiores O(...))")
    if not re.search(r"space|espaço|espaco|memory|memória|memoria", body):
        problems.append("complexidade de espaço (memória) no modelo push_swap")
    if len(text.split()) < 250:
        problems.append("README curto demais (%d palavras; mínimo 250)"
                        % len(text.split()))
    return problems


@ex(97, P13, "README v1.2 e defesa", """
Parte 1 - README.md na raiz, conforme o enunciado v1.2 (capítulo VII e VI.3.3):
  * 1ª linha em itálico: This project has been created as part of the 42
    curriculum by <login1>, <login2>.   (exatamente 2 integrantes)
  * seções Description, Instructions e Resources (com o uso de IA descrito);
  * contribuição de cada integrante; explicação de Simple, Medium, Complex e
    Adaptive; justificativa dos limiares 0.2 e 0.5; complexidade de tempo e
    de espaço (limites superiores) no modelo push_swap.
Parte 2 - respostas/ex97.txt (chave=valor):
  pares_100=         (total de pares comparados para n = 100)
  pares_1=           (total de pares para n = 1)
  disorder_invertida=   (% de disorder de 5 4 3 2 1)
  classe_030=        (classe do método adaptativo com disorder 0.30)
""", "Releia as seções VII e VI.3.3 do enunciado.",
    "Escreva como se um colega que nunca viu o projeto fosse ler.")
def t97(c):
    quiz(c, "respostas/ex97.txt", [
        ("pares_100", "pares para n = 100", {"4950"}),
        ("pares_1", "pares para n = 1", {"0"}),
        ("disorder_invertida", "% de disorder de 5 4 3 2 1",
         {"100", "100%", "100.00", "100.00%"}),
        ("classe_030", "classe do adaptativo com disorder 0.30",
         ClassSet(C_N32))])
    problems = readme_problems(c.root)
    if problems:
        raise Fail("README.md (enunciado v1.2)", "README.md",
                   "todos os itens obrigatórios",
                   "\n".join("- " + p for p in problems))


# ===== BÔNUS - checker (rode com: --bonus) ================================
def naive_ops(values):
    """Sequência correta (seleção) para gerar casos do checker."""
    a, b, ops = list(values), [], []
    while a:
        pos = a.index(min(a))
        if pos <= len(a) // 2:
            ops += ["ra"] * pos
            a = a[pos:] + a[:pos]
        else:
            ops += ["rra"] * (len(a) - pos)
            a = a[pos:] + a[:pos]
        ops.append("pb")
        b.insert(0, a.pop(0))
    return ops + ["pa"] * len(b)


def bonus_test(c):
    dst = project_copy(c)
    make(dst)
    make(dst, "bonus")
    if not any(p.is_file() for p in dst.rglob("*_bonus.c")):
        raise Fail("Arquivos bônus", "*_bonus.c", "arquivos *_bonus.{c,h}",
                   "nenhum encontrado", "O enunciado exige o sufixo _bonus.")
    exe = [dst / "checker"]
    if not exe[0].is_file():
        raise Fail("make bonus", "make bonus", "arquivo ./checker",
                   "não foi gerado")

    def feed(args, ops, want_out, want_err="", vg=False):
        res = c.run_program(exe, args, "checker", stdin="".join(
            o + "\n" for o in ops), vg=vg)
        if res.out != want_out or res.err != want_err:
            raise Fail("checker", "args=%s ops=%s" % (short(args, 120), short(ops, 120)),
                       "stdout %r | stderr %r" % (want_out, want_err),
                       "stdout %r | stderr %r" % (res.out[:60], res.err[:60]))
    feed([], [], "")
    feed(["3", "2", "1", "0"], ["rra", "pb", "sa", "rra", "pa"], "OK\n", vg=True)
    feed(["3", "2", "1", "0"], ["sa", "rra", "pb"], "KO\n", vg=True)
    feed(["1", "2", "3"], [], "OK\n", vg=True)
    feed(["3", "1", "2"], [], "KO\n")
    for args in (["3", "2", "one", "0"], ["", "1"], ["1", "1"],
                 ["2147483648", "1"], ["1", "-"]):
        feed(args, [], "", "Error\n", vg=True)
    for bad in (["sx"], ["SA"], [" sa"], ["sa", "", "ra"], ["rrrr"], ["sa sa"]):
        feed(["2", "1"], bad, "", "Error\n")
    for n in (3, 5, 100, 500):
        values = rand_values(n, 7000 + n)
        ops = naive_ops(values)
        a, b = list(values), []
        for op in ops:
            apply_op(op, a, b)
        assert a == sorted(values) and not b
        args = [str(v) for v in values]
        feed(args, ops, "OK\n")
        feed(args, ops[:-1], "KO\n")
    ps = c.run_program([dst / "push_swap"], [str(v) for v in rand_values(100, 5)],
                       "push_swap")
    feed([str(v) for v in rand_values(100, 5)], ps.out.split(), "OK\n")


def run_bonus(root):
    ctx = Context(root)
    try:
        print("\nTestando o bônus (checker)...")
        try:
            bonus_test(ctx)
        except Fail as failure:
            failure.show()
            return 1
        except Exception as error:
            print(red("\nErro ao executar os testes: %r" % error))
            return 1
    finally:
        ctx.close()
    print(green("\n[OK] checker aprovado."))
    print("Lembrete: o bônus só é avaliado se TODA a parte obrigatória estiver "
          "perfeita (todos os benchmarks).")
    return 0


EXERCISES.sort(key=lambda e: e.num)


# --------------------------------------------------------------------------
# Progresso e interface
# --------------------------------------------------------------------------
def load_progress(root):
    try:
        data = json.loads((root / PROGRESS).read_text())
        return min(max(int(data["concluidos"]), 0), len(EXERCISES))
    except FileNotFoundError:
        return 0
    except (ValueError, KeyError, TypeError, OSError):
        print(yellow("Progresso ilegível; recomeçando a contagem do ex01."))
        return 0


def save_progress(root, done):
    tmp = root / (PROGRESS + ".tmp")
    tmp.write_text(json.dumps({"concluidos": done}) + "\n")
    os.replace(tmp, root / PROGRESS)


def show_exercise(e):
    print("\n" + "=" * 72)
    print(bold("Exercício %02d/%d - %s" % (e.num, len(EXERCISES), e.title)))
    print(e.phase)
    print("-" * 72)
    print(e.spec)
    print("=" * 72)


def show_status(done):
    phase = None
    for e in EXERCISES:
        if e.phase != phase:
            phase = e.phase
            group = [x for x in EXERCISES if x.phase == phase]
            ok = sum(1 for x in group if x.num <= done)
            mark = green("[x]") if ok == len(group) else "[ ]"
            print("%s %-42s %2d/%2d" % (mark, phase, ok, len(group)))
    print("\nTotal: %d/%d exercícios" % (done, len(EXERCISES)))


def run_check(root, done, regression=True):
    """Testa o exercício atual e a regressão. Retorna True se avançou."""
    current = EXERCISES[done]
    ctx = Context(root)
    try:
        if not ctx.san and not ctx.valgrind:
            print(red("Sem -fsanitize=address e sem valgrind: não é possível "
                      "checar memória. Instale um dos dois."))
            return False
        if not ctx.valgrind:
            print(yellow("valgrind não encontrado: usando apenas sanitizers."))
        print("\nTestando ex%02d..." % current.num)
        label = current
        try:
            current.test(ctx)
            if regression and done:
                print("Regressão dos %d exercícios anteriores..." % done)
                ctx.quick = True
                for label in EXERCISES[:done]:
                    label.test(ctx)
        except Fail as failure:
            if label is not current:
                print(red("\nRegressão: o ex%02d (%s) deixou de passar."
                          % (label.num, label.title)))
            failure.show()
            return False
        except Exception as error:  # erro de ambiente, nunca conta como OK
            print(red("\nErro ao executar os testes: %r" % error))
            return False
    finally:
        ctx.close()
    print(green("\n[OK] ex%02d concluído!" % current.num))
    save_progress(root, done + 1)
    return True


def interactive(root, regression):
    hint_level = 0
    shown = None
    while True:
        done = load_progress(root)
        if done >= len(EXERCISES):
            print(green("\nParabéns! Todos os exercícios foram aprovados."))
            return 0
        current = EXERCISES[done]
        if shown != current.num:
            show_exercise(current)
            shown, hint_level = current.num, 0
        try:
            cmd = input("\n[Enter]=testar  d=dica  e=enunciado  s=status  "
                        "q=sair > ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if cmd == "q":
            return 0
        if cmd == "s":
            show_status(done)
        elif cmd == "e":
            show_exercise(current)
        elif cmd == "d":
            hint = current.hints[min(hint_level, len(current.hints) - 1)]
            print(yellow("Dica %d/%d: " % (min(hint_level + 1, len(current.hints)),
                                           len(current.hints))) + hint)
            hint_level += 1
        elif cmd in ("", "t"):
            if not run_check(root, done, regression):
                print("Ajuste o código e tecle Enter. Use 'd' para uma dica.")
        else:
            print("Comando desconhecido.")


def main():
    parser = argparse.ArgumentParser(description="Tutor/validador do push_swap")
    parser.add_argument("--dir", help="raiz do projeto (padrão: pasta do script)")
    parser.add_argument("--check", action="store_true",
                        help="testa o exercício atual uma vez e sai")
    parser.add_argument("--status", action="store_true", help="mostra o progresso")
    parser.add_argument("--hint", action="store_true",
                        help="mostra as dicas do exercício atual")
    parser.add_argument("--reset", action="store_true", help="volta ao ex01")
    parser.add_argument("--bonus", action="store_true",
                        help="testa o checker (make bonus), sem usar o progresso")
    parser.add_argument("--sem-regressao", action="store_true",
                        help="não retesta os anteriores (só para depurar)")
    args = parser.parse_args()
    if os.name == "nt":
        print("Use Linux, macOS ou WSL: o Windows nativo não é suportado.")
        return 2
    root = Path(args.dir).resolve() if args.dir else Path(__file__).resolve().parent
    if not shutil.which(CC):
        print(red("Compilador '%s' não encontrado." % CC))
        return 2
    if args.bonus:
        return run_bonus(root)
    if args.reset:
        save_progress(root, 0)
        print("Progresso zerado (seus arquivos não foram tocados).")
        return 0
    done = load_progress(root)
    if args.status:
        show_status(done)
        return 0
    if done < len(EXERCISES) and (args.hint or args.check):
        show_exercise(EXERCISES[done])
        if args.hint:
            for i, hint in enumerate(EXERCISES[done].hints, 1):
                print("Dica %d: %s" % (i, hint))
            return 0
        return 0 if run_check(root, done, not args.sem_regressao) else 1
    return interactive(root, not args.sem_regressao)


if __name__ == "__main__":
    sys.exit(main())
