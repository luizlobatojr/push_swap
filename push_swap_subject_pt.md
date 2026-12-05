# Push_swap

*Porque Swap_push não soa tão natural*

**Resumo:**
Esta atividade vai levar-te a ordenar dados numa pilha, com um conjunto limitado de instruções, usando o menor número possível de ações. Para teres sucesso, terás de manipular vários tipos de algoritmos e escolher a solução mais adequada (entre muitas) para uma ordenação de dados otimizada.

**Esta é uma atividade de grupo, a realizar por exatamente 2 aprendizes.**

Versão: 1.2

---

## Índice

- [I. Prefácio](#i-prefácio)
- [II. Instruções comuns](#ii-instruções-comuns)
- [III. Instruções sobre IA](#iii-instruções-sobre-ia)
- [IV. Introdução](#iv-introdução)
- [V. Objetivos](#v-objetivos)
- [VI. Parte obrigatória](#vi-parte-obrigatória)
  - [VI.1 Requisitos do projeto de grupo](#vi1-requisitos-do-projeto-de-grupo)
  - [VI.2 As regras](#vi2-as-regras)
  - [VI.3 Requisitos dos algoritmos](#vi3-requisitos-dos-algoritmos)
  - [VI.4 Exemplo](#vi4-exemplo)
  - [VI.5 O programa "push_swap"](#vi5-o-programa-push_swap)
  - [VI.6 Benchmark de desempenho](#vi6-benchmark-de-desempenho)
- [VII. Requisitos do README](#vii-requisitos-do-readme)
- [VIII. Parte bónus](#viii-parte-bónus)
- [IX. Submissão e avaliação entre pares](#ix-submissão-e-avaliação-entre-pares)

---

## I. Prefácio

Era uma vez, nas misteriosas terras da **Ciência da Computação**, um certo [Donald Knuth](https://pt.wikipedia.org/wiki/Donald_Knuth)¹ que popularizou a notação *Big-O* para nos ajudar a falar de como os algoritmos escalam. O Big-O é basicamente uma forma educada de dizer: *"O teu código ou vai ser rápido para sempre... ou tão lento que terás tempo para fazer café, bebê-lo e envelhecer à espera."*

Diz a lenda que, nos primeiros tempos, os programadores não tinham Big-O. Corriam o código e, se demorava demasiado, culpavam o *hardware*. Depois chegou o Big-O e estragou a diversão ao provar matematicamente que, por vezes, o teu algoritmo é simplesmente **mau**, por mais hamsters que ponhas na roda do CPU.

Porque é que isto importa para o `push_swap`? Porque aqui estás tu, armado com duas pilhas e um conjunto de movimentos estranhamente limitados, a tentar ordenar números mais depressa do que um insertion sort com falta de sono. O Big-O vai ajudar-te a enfrentar a dura verdade: uma estratégia brilhante em O(n log n) vai sempre sobreviver à tua desajeitada estratégia em O(n²) quando a entrada crescer... a menos, claro, que decidas ignorar a matemática e ver o teu número de operações disparar.

Por isso, ao desenhares os teus algoritmos, lembra-te: o Big-O não está aqui para te assustar. Está aqui para evitar que te tornes a pessoa que escreve:

```
pb; pa; pb; pa; pb; pa; ...
```

10 000 vezes seguidas e depois se pergunta porque é que o checker a detesta. **Ordena de forma inteligente, não lenta.**

---

*O Big-O não é uma classificação de tamanho de pipocas... mas, se fosse, O(n log n) continuaria a ser o ponto ideal.*

¹ Sim, o tipo com a barba gloriosa e paciência infinita.

---

## II. Instruções comuns

- O teu projeto tem de ser escrito em C.
- O teu projeto tem de ser escrito de acordo com a Norma. Se tiveres ficheiros/funções de bónus, estes são incluídos na verificação da norma e receberás **0** se houver um erro de norma.
- As tuas funções não devem terminar inesperadamente (segmentation fault, bus error, double free, etc.), exceto em caso de comportamento indefinido. Se isto ocorrer, o teu projeto será considerado não funcional e receberá **0** durante a avaliação.
- Toda a memória alocada no heap tem de ser devidamente libertada quando necessário. Memory leaks não serão tolerados.
- Se o enunciado o exigir, tens de submeter um `Makefile` que compile os teus ficheiros fonte para o output pedido com as flags `-Wall`, `-Wextra` e `-Werror`, usando `cc`. Além disso, o teu `Makefile` não deve fazer relink desnecessário.
- O teu `Makefile` tem de conter, no mínimo, as regras `$(NAME)`, `all`, `clean`, `fclean` e `re`.
- Para submeteres bónus, tens de incluir uma regra `bonus` no teu `Makefile`, que adicionará todos os headers, bibliotecas ou funções que não são permitidos na parte principal do projeto. Os bónus têm de ser colocados em ficheiros `_bonus.{c/h}`, salvo indicação em contrário no enunciado. A avaliação da parte obrigatória e da parte bónus é feita separadamente.
- Se o teu projeto permitir o uso da tua `libft`, tens de copiar as suas fontes e o respetivo `Makefile` para uma pasta `libft`. O `Makefile` do teu projeto tem de compilar a biblioteca usando o seu `Makefile` e só depois compilar o projeto.
- Encorajamos-te a criar programas de teste para o teu projeto, embora este trabalho **não tenha de ser submetido e não seja avaliado**. Dar-te-á a oportunidade de testar facilmente o teu trabalho e o dos teus pares. Vais achar estes testes especialmente úteis durante a defesa. De facto, durante a defesa, és livre de usar os teus testes e/ou os testes do par que estás a avaliar.
- Submete o teu trabalho no repositório Git atribuído. Apenas o trabalho no repositório Git será avaliado. Se a Deepthought for atribuída para avaliar o teu trabalho, isso ocorrerá após as tuas avaliações entre pares. Se ocorrer um erro em qualquer secção do teu trabalho durante a avaliação da Deepthought, a avaliação será interrompida.

---

## III. Instruções sobre IA

### ● Contexto

Durante o teu percurso de aprendizagem, a IA pode ajudar em muitas tarefas diferentes. Dedica tempo a explorar as várias capacidades das ferramentas de IA e a forma como te podem apoiar no trabalho. No entanto, aborda-as sempre com cautela e avalia criticamente os resultados. Seja código, documentação, ideias ou explicações técnicas, nunca podes ter a certeza absoluta de que a tua pergunta estava bem formulada ou de que o conteúdo gerado é correto. Os teus pares são um recurso valioso para te ajudar a evitar erros e pontos cegos.

### ● Mensagem principal

- ☛ Usa a IA para reduzir tarefas repetitivas ou fastidiosas.
- ☛ Desenvolve competências de *prompting* — tanto de programação como de outras áreas — que beneficiarão a tua carreira futura.
- ☛ Aprende como funcionam os sistemas de IA para antecipar e evitar melhor riscos comuns, enviesamentos e questões éticas.
- ☛ Continua a desenvolver tanto competências técnicas como *power skills* trabalhando com os teus pares.
- ☛ Usa apenas conteúdo gerado por IA que compreendas totalmente e pelo qual possas assumir responsabilidade.

### ● Regras do aprendiz

- Deves dedicar tempo a explorar as ferramentas de IA e a perceber como funcionam, para as poderes usar de forma ética e reduzir potenciais enviesamentos.
- Deves refletir sobre o teu problema antes de fazer o *prompt* — isto ajuda-te a escrever prompts mais claros, detalhados e relevantes, usando vocabulário rigoroso.
- Deves criar o hábito de verificar, rever, questionar e testar sistematicamente tudo o que for gerado por IA.
- Deves procurar sempre a revisão dos pares — não dependas apenas da tua própria validação.

### ● Resultados da fase

- Desenvolver competências de *prompting* tanto de uso geral como específicas do domínio.
- Aumentar a tua produtividade com o uso eficaz de ferramentas de IA.
- Continuar a reforçar o pensamento computacional, a resolução de problemas, a adaptabilidade e a colaboração.

### ● Comentários e exemplos

- Vais deparar-te regularmente com situações — exames, avaliações, etc. — em que tens de demonstrar compreensão real. Prepara-te e continua a desenvolver as tuas competências técnicas e interpessoais.
- Explicar o teu raciocínio e debater com os pares revela frequentemente lacunas na tua compreensão. Dá prioridade à aprendizagem entre pares.
- As ferramentas de IA muitas vezes não têm o teu contexto específico e tendem a dar respostas genéricas. Os teus pares, que partilham o teu ambiente, podem oferecer perspetivas mais relevantes e rigorosas.
- Enquanto a IA tende a gerar a resposta mais provável, os teus pares podem fornecer perspetivas alternativas e nuances valiosas. Conta com eles como ponto de controlo de qualidade.

> **✓ Boa prática:**
> Pergunto à IA: "Como testo uma função de ordenação?" Dá-me algumas ideias. Experimento-as e reviso os resultados com um par. Refinamos a abordagem em conjunto.

> **✗ Má prática:**
> Peço à IA que escreva uma função inteira, copio-a e colo-a no meu projeto. Durante a avaliação entre pares, não consigo explicar o que faz nem porquê. Perco credibilidade — e chumbo no projeto.

> **✓ Boa prática:**
> Uso a IA para ajudar a desenhar um parser. Depois percorro a lógica com um par. Apanhamos dois bugs e reescrevemos em conjunto — melhor, mais limpo e totalmente compreendido.

> **✗ Má prática:**
> Deixo o Copilot gerar o meu código para uma parte fundamental do projeto. Compila, mas não consigo explicar como trata os pipes. Durante a avaliação, não consigo justificar e chumbo no projeto.

---

## IV. Introdução

O projeto **Push swap** é um projeto de algoritmia muito simples e extremamente direto: é preciso ordenar dados.

Tens à tua disposição um conjunto de valores inteiros, 2 pilhas e um conjunto de operações para manipular ambas as pilhas.

O teu objetivo? Escrever um programa em C chamado `push_swap` que calcula e apresenta na saída padrão o menor programa, feito de operações da *linguagem Push swap*, que ordena os inteiros recebidos como argumentos.

Fácil?

Veremos...

---

## V. Objetivos

**O objetivo deste projeto** é fazer-te descobrir a [complexidade algorítmica](https://pt.wikipedia.org/wiki/Complexidade_computacional) de uma forma muito concreta.

Ordenar números é fácil; ordená-los *depressa* com apenas duas pilhas e um punhado de movimentos permitidos é outra história. Ordenar uma lista totalmente aleatória e ordenar uma lista quase ordenada são também duas coisas extremamente diferentes.

Vais rapidamente perceber como a escolha do algoritmo pode fazer a diferença entre uma vitória rápida e um scroll interminável de operações.

---

## VI. Parte obrigatória

### VI.1 Requisitos do projeto de grupo

- **Este projeto tem de ser realizado por exatamente 2 aprendizes a trabalhar em conjunto.**
- Ambos os aprendizes têm de contribuir de forma significativa para o projeto e compreender todos os algoritmos implementados.
- O repositório tem de indicar claramente as contribuições de ambos os aprendizes no ficheiro `README.md`.
- Durante a defesa, ambos os aprendizes têm de estar presentes e ser capazes de explicar qualquer parte do código.
- A submissão do projeto deve incluir os logins de ambos os aprendizes no repositório.

### VI.2 As regras

- Tens 2 [pilhas](https://pt.wikipedia.org/wiki/Pilha_(informática)) chamadas `a` e `b`.
- No início:
  - A pilha `a` contém uma quantidade aleatória de números negativos e/ou positivos, sem qualquer duplicado.
  - A pilha `b` está vazia.
- O objetivo é ordenar os números na pilha `a` por ordem crescente. Para isso, tens à tua disposição as seguintes operações:

| Operação | Descrição |
|----------|-----------|
| **sa** (*swap a*) | Troca os dois primeiros elementos no topo da pilha `a`. Não faz nada se houver apenas um ou nenhum elemento. |
| **sb** (*swap b*) | Troca os dois primeiros elementos no topo da pilha `b`. Não faz nada se houver apenas um ou nenhum elemento. |
| **ss** | `sa` e `sb` ao mesmo tempo. |
| **pa** (*push a*) | Pega no primeiro elemento no topo de `b` e coloca-o no topo de `a`. Não faz nada se `b` estiver vazia. |
| **pb** (*push b*) | Pega no primeiro elemento no topo de `a` e coloca-o no topo de `b`. Não faz nada se `a` estiver vazia. |
| **ra** (*rotate a*) | Desloca todos os elementos da pilha `a` uma posição para cima. O primeiro elemento torna-se o último. |
| **rb** (*rotate b*) | Desloca todos os elementos da pilha `b` uma posição para cima. O primeiro elemento torna-se o último. |
| **rr** | `ra` e `rb` ao mesmo tempo. |
| **rra** (*reverse rotate a*) | Desloca todos os elementos da pilha `a` uma posição para baixo. O último elemento torna-se o primeiro. |
| **rrb** (*reverse rotate b*) | Desloca todos os elementos da pilha `b` uma posição para baixo. O último elemento torna-se o primeiro. |
| **rrr** | `rra` e `rrb` ao mesmo tempo. |

### VI.3 Requisitos dos algoritmos

Para impor uma compreensão rigorosa da complexidade algorítmica (*temporal* e *espacial*), **tens de implementar quatro estratégias de ordenação distintas** e integrá-las no teu programa `push_swap`. O teu programa tem de ser capaz de selecionar uma estratégia em tempo de execução, com base na configuração da entrada.

#### VI.3.1 Modelo de complexidade e restrições de operações

Todas as estratégias são implementadas em C e têm de gerar sequências de operações Push_swap para realizar a ordenação. Isto significa que:

- Os teus algoritmos em C analisam a entrada e geram a sequência apropriada de operações: `sa`, `sb`, `ss`, `pa`, `pb`, `ra`, `rb`, `rr`, `rra`, `rrb`, `rrr`.
- O resultado da tua estratégia é a sequência dessas operações que ordena a pilha.
- Quando indicas uma classe de complexidade, esta tem de refletir o custo **medido em número de operações Push_swap geradas**, e não a complexidade teórica de um algoritmo clássico baseado em arrays.

#### VI.3.2 Métrica de desordem (obrigatória)

Neste enunciado, a **desordem** (*disorder*) é um número entre 0 e 1 que indica o quão longe a tua pilha `a` inicial está de estar ordenada.

Se os números já estiverem na ordem correta, a desordem é 0. Se estiverem na pior ordem possível, a desordem é 1. Qualquer valor intermédio significa que a tua pilha está parcialmente ordenada, mas ainda desorganizada.

Para a calcular, podes pensar em olhar para todos os pares possíveis de números na pilha. Sempre que um número maior aparece antes de um menor, esse par conta como um *erro*. Quanto mais erros tiveres, mais perto de 1 estará a desordem.

```
function compute_disorder(stack a):
    mistakes = 0
    total_pairs = 0
    for i from 0 to size(a)-1:
        for j from i+1 to size(a)-1:
            total_pairs += 1
            if a[i] > a[j]:
                mistakes += 1
    return mistakes / total_pairs
```

Tens de medir a desordem **antes** de efetuares quaisquer movimentos.

#### VI.3.3 Estratégias obrigatórias

1. **Algoritmo simples (O(n²))**:
   Implementa pelo menos **um** algoritmo base na classe O(n²). Exemplos:
   - Adaptação do insertion sort
   - Adaptação do selection sort
   - Adaptação do bubble sort
   - Métodos simples de extração de mínimo/máximo

2. **Algoritmo médio (O(n√n))**:
   Implementa pelo menos **um** algoritmo na classe O(n√n). Exemplos:
   - Ordenação por chunks (dividir em √n chunks)
   - Métodos de particionamento por blocos
   - Adaptações do bucket sort com √n buckets
   - Estratégias de ordenação por intervalos

3. **Algoritmo complexo (O(n log n))**:
   Implementa pelo menos **um** algoritmo na classe O(n log n). Exemplos:
   - Adaptação do radix sort (LSD ou MSD)
   - Adaptação do merge sort usando duas pilhas
   - Adaptação do quick sort com particionamento de pilhas
   - Adaptação do heap sort
   - Abordagens com árvores indexadas binárias (Binary Indexed Tree)

4. **Algoritmo adaptativo personalizado (desenho do aprendiz)**:
   Desenha uma estratégia **adaptativa** que selecione diferentes métodos internos consoante a `disorder` medida. **Não** estás limitado a nenhum algoritmo com nome específico; as técnicas internas ficam inteiramente ao teu critério. No entanto, o teu desenho tem de respeitar os seguintes **objetivos de complexidade** por regime (no modelo de operações Push_swap):

   - **Baixa desordem:** se `disorder` < 0.2, o método escolhido tem de correr em tempo O(n²).
   - **Desordem média:** se 0.2 ≤ `disorder` < 0.5, o método escolhido tem de correr em tempo O(n√n).
   - **Alta desordem:** se `disorder` ≥ 0.5, o método escolhido tem de correr em tempo O(n log n).

   Tens de documentar no teu repositório (por exemplo, no `README.md`) a justificação dos teus limiares, as técnicas internas usadas em cada regime e um breve argumento de complexidade (limites superiores) para tempo e espaço dentro do modelo Push_swap.

### VI.4 Exemplo

Para ilustrar o efeito de algumas destas operações, vamos ordenar uma lista aleatória de inteiros. Neste exemplo, consideramos que ambas as pilhas crescem a partir da direita.

```
----------------------------------------------------------------------------------------------------------
Init a and b:
2
1
3
6
5
8
_ _
a b
----------------------------------------------------------------------------------------------------------
Exec sa:
1
2
3
6
5
8
_ _
a b
----------------------------------------------------------------------------------------------------------
Exec pb pb pb:
6 3
5 2
8 1
_ _
a b
----------------------------------------------------------------------------------------------------------
Exec ra rb (equiv. to rr):
5 2
8 1
6 3
_ _
a b
----------------------------------------------------------------------------------------------------------
Exec rra rrb (equiv. to rrr):
6 3
5 2
8 1
_ _
a b
----------------------------------------------------------------------------------------------------------
Exec sa:
5 3
6 2
8 1
_ _
a b
----------------------------------------------------------------------------------------------------------
Exec pa pa pa:
1
2
3
5
6
8
_ _
a b
----------------------------------------------------------------------------------------------------------
```

Os inteiros na pilha `a` ficam ordenados em 12 operações. Consegues fazer melhor?

### VI.5 O programa "push_swap"

| | |
|---|---|
| **Nome do programa** | `push_swap` |
| **Ficheiros a submeter** | `Makefile`, `*.h`, `*.c` |
| **Makefile** | `NAME`, `all`, `clean`, `fclean`, `re` |
| **Argumentos** | pilha a: uma lista de inteiros |
| **Funções externas** | `read`, `write`, `malloc`, `free`, `exit`; `ft_printf` ou qualquer equivalente que TU tenhas codificado |
| **Libft autorizada** | Sim |
| **Descrição** | Ordenar pilhas |

O teu projeto tem de cumprir as seguintes regras:

- Tens de entregar um `Makefile` que compile os teus ficheiros fonte. Não pode fazer relink.
- Variáveis globais são proibidas.
- Tens de escrever um programa chamado `push_swap` que recebe como argumentos:
  - A pilha `a` formatada como uma lista de inteiros (o primeiro argumento é o topo da pilha).
  - Um **seletor de estratégia** opcional:
    - `--simple` Força o uso do teu algoritmo O(n²).
    - `--medium` Força o uso do teu algoritmo O(n√n).
    - `--complex` Força o uso do teu algoritmo O(n log n).
    - `--adaptive` Força o uso do teu algoritmo adaptativo com base na `disorder`. Este é o comportamento por omissão se nenhum seletor for indicado.
- O programa tem de apresentar a menor lista possível de operações Push_swap para ordenar a pilha `a`, ficando o menor número no topo.
- As operações têm de ser separadas por um `\n` e nada mais.
- A classe de complexidade reivindicada para cada algoritmo tem de ser válida neste modelo.
- A seleção de estratégia tem de funcionar para **todas as entradas válidas**. Qualquer flag de seleção deve funcionar independentemente do tamanho da entrada ou da desordem.
- Se não forem especificados parâmetros, o programa não deve apresentar nada e devolver o prompt.
- Em caso de erro, tem de apresentar `"Error"` seguido de um `\n` no erro padrão. Os erros incluem, por exemplo: argumentos que não são inteiros, inteiros fora do intervalo válido ou valores duplicados.
- O teu binário tem de incorporar as quatro estratégias (Simples O(n²), Média O(n√n), Complexa O(n log n) e Adaptativa). O nome da estratégia selecionada e a classe de complexidade têm de estar disponíveis no modo `--bench`.
- O **modo de benchmark** opcional (`--bench`) tem de apresentar, após a ordenação:
  - A desordem calculada (`disorder`) (% com duas casas decimais).
  - O nome da estratégia usada e a sua classe de complexidade teórica.
  - O número total de operações.
  - A contagem de cada tipo de operação (`sa`, `sb`, `ss`, `pa`, `pb`, `ra`, `rb`, `rr`, `rra`, `rrb`, `rrr`).

  A saída do benchmark tem de ser enviada para `stderr` e só aparecer quando a flag estiver presente.

#### VI.5.1 Exemplos de utilização

*Notação: as linhas prefixadas com `[bench]` representam mensagens impressas pelo modo de benchmark opcional (para `stderr`). O fluxo de operações permanece em `stdout`.*

```
$>./push_swap 2 1 3 6 5 8
ra
pb
rra
pb
pb
ra
pb
ra
pb
pb
pa
pa
pa
pa
pa
pa
```

**Seleção por omissão (`--adaptive`) e contagem de operações:**

```
$> ARG="4 67 3 87 23"; ./push_swap --adaptive $ARG | wc -l
13
```

**Forçar a estratégia simples (O(n²)):**

```
$> ./push_swap --simple 5 4 3 2 1
rra
pb
rra
pb
rra
pb
ra
pb
pb
pa
pa
pa
pa
pa
```

**Forçar a estratégia complexa (O(n log n)) e verificar com o checker:**

```
$> ARG="4 67 3 87 23"; ./push_swap --complex $ARG | ./checker_linux $ARG
OK
```

**push_swap com uma entrada grande:**

```
$> shuf -i 0-9999 -n 500 > args.txt ; ./push_swap $(cat args.txt) | wc -l
6784
$>
```

**Executar com benchmark ativado; ocultar as operações e mostrar apenas as métricas:**

```
$>shuf -i 0-9999 -n 500 > args.txt ; ./push_swap --bench $(cat args.txt) 2> bench.txt | ./checker_linux $(cat args.txt)
OK
$> cat bench.txt
[bench] disorder: 49.93%
[bench] strategy: Adaptive / O(n√n)
[bench] total_ops: 7997
[bench] sa: 0 sb: 0 ss: 0 pa: 500 pb: 500
[bench] ra: 4840 rb: 1098 rr: 0 rra: 0 rrb: 1059 rrr: 0
```

**Enviar as operações para o checker enquanto se guarda o benchmark num ficheiro:**

```
$> ARG="4 67 3 87 23"; ./push_swap --bench --adaptive $ARG 2> bench.txt | ./checker_linux $ARG
OK
$> cat bench.txt
[bench] disorder: 40.00%
[bench] strategy: Adaptive / O(n√n)
[bench] total_ops: 13
[bench] sa: 0 sb: 0 ss: 0 pa: 5 pb: 5
[bench] ra: 2 rb: 1 rr: 0 rra: 0 rrb: 0 rrr: 0
```

**Exemplos de gestão de erros:**

```
$> ./push_swap --adaptive 0 one 2 3
Error
$> ./push_swap --simple 3 2 3
Error
```

### VI.6 Benchmark de desempenho

Para validar este projeto, tens de atingir certos objetivos de desempenho com um número mínimo de operações:

- Para **100 números aleatórios**, o teu programa deve usar:
  - Menos de **2000 operações** para passar (requisito mínimo)
  - Menos de **1500 operações** para um bom desempenho
  - Menos de **700 operações** para um desempenho excelente
- Para **500 números aleatórios**, o teu programa deve usar:
  - Menos de **12000 operações** para passar (requisito mínimo)
  - Menos de **8000 operações** para um bom desempenho
  - Menos de **5500 operações** para um desempenho excelente

Tudo isto será verificado durante a tua avaliação, usando o checker fornecido.

---

## VII. Requisitos do README

Tem de ser fornecido um ficheiro `README.md` na raiz do teu repositório Git. O seu objetivo é permitir que qualquer pessoa que não conheça o projeto (pares, staff, recrutadores, etc.) perceba rapidamente do que se trata, como o executar e onde encontrar mais informação sobre o tema.

O `README.md` tem de incluir, no mínimo:

- A **primeira linha** tem de estar em itálico e ter o seguinte texto: *This project has been created as part of the 42 curriculum by \<login1\>[, \<login2\>[, \<login3\>[...]]].*
- Uma secção "**Description**" que apresente claramente o projeto, incluindo o seu objetivo e uma breve visão geral.
- Uma secção "**Instructions**" com qualquer informação relevante sobre compilação, instalação e/ou execução.
- Uma secção "**Resources**" que liste referências clássicas relacionadas com o tema (documentação, artigos, tutoriais, etc.), bem como uma descrição de como a IA foi utilizada — especificando para que tarefas e em que partes do projeto.

> ➠ **Podem ser exigidas secções adicionais consoante o projeto** (por exemplo, exemplos de utilização, lista de funcionalidades, escolhas técnicas, etc.).

*Quaisquer adições exigidas serão explicitamente listadas abaixo.*

- Tem também de ser incluída uma explicação detalhada e a justificação dos algoritmos selecionados para este projeto.

> ℹ️ O inglês é recomendado; em alternativa, podes usar a língua principal do teu campus.

---

## VIII. Parte bónus

Devido à sua simplicidade, este projeto oferece oportunidades limitadas para funcionalidades adicionais. No entanto, porque não criar o teu próprio checker?

> ℹ️ Graças ao programa checker, poderás verificar se a lista de operações gerada pelo programa `push_swap` ordena realmente a pilha de forma correta.

> ⚠️ **A parte bónus só será avaliada se a parte obrigatória for perfeita.** Perfeita significa que a parte obrigatória foi totalmente concluída e funciona sem erros. Neste projeto, isto implica validar todos os benchmarks sem exceção. Se não tiveres cumprido TODOS os requisitos obrigatórios, a tua parte bónus não será avaliada de todo.

### VIII.1 O programa "checker"

| | |
|---|---|
| **Nome do programa** | `checker` |
| **Ficheiros a submeter** | `*.h`, `*.c` |
| **Makefile** | `bonus` |
| **Argumentos** | pilha a: uma lista de inteiros |
| **Funções externas** | `read`, `write`, `malloc`, `free`, `exit`; `ft_printf` ou qualquer equivalente que TU tenhas codificado |
| **Libft autorizada** | Sim |
| **Descrição** | Executar as operações de ordenação |

- Escreve um programa chamado `checker` que recebe como argumento a pilha `a` formatada como uma lista de inteiros. O primeiro argumento deve estar no topo da pilha (cuidado com a ordem). Se nenhum argumento for dado, termina e não apresenta nada.
- Depois, vai aguardar e ler operações da entrada padrão, com cada instrução seguida de `'\n'`. Assim que todas as instruções tiverem sido lidas, o programa tem de as executar na pilha recebida como argumento.
- Se, após executar essas instruções, a pilha `a` estiver efetivamente ordenada e a pilha `b` estiver vazia, o programa tem de apresentar `"OK"` seguido de `'\n'` na saída padrão.
- Em qualquer outro caso, tem de apresentar `"KO"` seguido de `'\n'` na saída padrão.
- Em caso de erro, tens de apresentar `"Error"` seguido de `'\n'` no **erro padrão**. Os erros incluem, por exemplo: alguns argumentos não são inteiros, alguns argumentos são maiores do que um inteiro, existem duplicados, uma instrução não existe e/ou está incorretamente formatada.

```
$>./checker 3 2 1 0
rra
pb
sa
rra
pa
OK
$>./checker 3 2 1 0
sa
rra
pb
KO
$>./checker 3 2 one 0
Error
$>./checker "" 1
Error
$>
```

> ⚠️ NÃO tens de reproduzir exatamente o mesmo comportamento do binário fornecido. É obrigatório gerir erros, mas fica ao teu critério decidir como queres fazer o parsing dos argumentos.

---

## IX. Submissão e avaliação entre pares

Submete o teu trabalho no teu repositório Git como habitualmente. Apenas o trabalho dentro do teu repositório será avaliado durante a defesa. Não hesites em verificar duas vezes os nomes dos teus ficheiros para garantir que estão corretos.

**Requisitos de submissão do projeto de grupo:**

- Ambos os aprendizes têm de estar listados como contribuidores no repositório.
- O `README.md` tem de documentar claramente as contribuições de ambos os aprendizes.
- Ambos os aprendizes têm de estar presentes durante a defesa entre pares.
- Cada aprendiz tem de ser capaz de explicar e defender qualquer parte do código.

Durante a avaliação, pode ocasionalmente ser pedida uma breve **modificação do projeto**. Isto pode envolver uma pequena alteração de comportamento, algumas linhas de código a escrever ou reescrever, ou uma funcionalidade fácil de adicionar.

Embora este passo possa **não ser aplicável a todos os projetos**, deves estar preparado para ele se for mencionado nas diretrizes de avaliação.

Este passo destina-se a verificar a tua compreensão real de uma parte específica do projeto. A modificação pode ser feita em qualquer ambiente de desenvolvimento à tua escolha (por exemplo, a tua configuração habitual) e deve ser exequível em poucos minutos — a menos que um prazo específico seja definido como parte da avaliação.

Podes, por exemplo, ser convidado a fazer uma pequena atualização numa função ou script, modificar uma apresentação, ou ajustar uma estrutura de dados para armazenar nova informação, etc.

Os detalhes (âmbito, alvo, etc.) serão especificados nas **diretrizes de avaliação** e podem variar de uma avaliação para outra para o mesmo projeto.
