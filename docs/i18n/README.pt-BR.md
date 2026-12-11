# Trawl (Português do Brasil)

[English](../../README.md) · [Tiếng Việt](README.vi.md) · [Español](README.es.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · **Português (Brasil)** · [한국어](README.ko.md)

<!-- en-readme: 34c247af0d43cb39265c665425496f0a1d6ab27a -->

> Esta é uma tradução completa feita com ajuda de IA e conferida traduzindo-a de volta para o inglês. Se algo soar estranho, abra uma issue ou um pull request. O README em inglês é o original.

**Uma linguagem pequena para procurar padrões nos números inteiros.** Aplique uma regra repetidas vezes, veja para
onde ela vai, encontre os ciclos, procure o primeiro número com uma propriedade. Todo número é um inteiro exato de
qualquer tamanho. Os laços provam quando estão presos, uma palavra detecta quando o estado se
repete, e as buscas podem chutar e voltar atrás. Um compilador nativo (via C) deixa as buscas longas
rápidas.

<p align="center"><picture><source media="(max-width: 700px)" srcset="https://raw.githubusercontent.com/connabyss/trawl/main/media/search-phone.svg"><img src="https://raw.githubusercontent.com/connabyss/trawl/main/media/search.svg" width="760" alt="Animação em tempo real: trawl fast imprime os termos da OEIS A343507, do problema 727 de Erdős, um de cada vez, e chega ao oitavo, 159329607, em cerca de 10 segundos. Os termos a(10) a a(12) foram encontrados em novembro de 2026 e já estão na OEIS."></picture></p>

[![Tests](https://img.shields.io/github/actions/workflow/status/connabyss/trawl/test.yml?branch=main&label=tests&labelColor=0c2c1f)](https://github.com/connabyss/trawl/actions/workflows/test.yml)
[![PyPI](https://img.shields.io/pypi/v/trawl-lang?label=pypi&labelColor=0c2c1f)](https://pypi.org/project/trawl-lang/)
[![VS Code Marketplace](https://img.shields.io/visual-studio-marketplace/v/connabyss.trawl-lang?label=vs%20code&labelColor=0c2c1f)](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang)
[![Open VSX](https://img.shields.io/open-vsx/v/connabyss/trawl-lang?label=open%20vsx&labelColor=0c2c1f)](https://open-vsx.org/extension/connabyss/trawl-lang)

## Experimente em 30 segundos

**Sem instalar nada:** [abra o playground](https://connabyss.github.io/trawl/) e aperte Run. Ele roda o Trawl direto na
página. Quer o `trawl fast` também? [![Abrir no GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/connabyss/trawl?quickstart=1)
te dá o Trawl, um compilador C e as cores do editor, prontos no navegador.

Ou na sua própria máquina:

```
pip install trawl-lang
```

Isso te dá o `trawl run`, que funciona em qualquer lugar onde o Python 3.10+ funciona, inclusive no Windows, sem compilador C.
O `trawl fast` é a aceleração opcional: ele precisa de gcc ou clang (no Windows, [w64devkit](https://github.com/skeeto/w64devkit) ou MSYS2).

(Para trabalhar no próprio Trawl: `git clone https://github.com/connabyss/trawl && cd trawl && pip install -e .`)

Salve isto como `rivers.trawl`. Ele segue a regra x -> x + (soma dos dígitos de x)^2:

```
: flow dup 10 digsum dup * + ;
1 15 [ swap dup . flow swap 1 - ] drop drop
```

```
$ trawl run rivers.trawl
1 2 6 42 78 303 339 564 789 1365 1590 1815 2040 2076 2301
```

`trawl fast rivers.trawl` imprime a mesma coisa, mas antes compila para código de máquina.
Você também pode baixar o [playground/index.html](https://github.com/connabyss/trawl/blob/main/playground/index.html) e abri-lo do seu próprio disco (na primeira vez ele baixa o Python para o navegador, o Pyodide, então precisa de internet).
Você precisa do Python 3.10 ou mais novo, e de gcc ou clang para `trawl fast` e `trawl build`
(no Windows: [w64devkit](https://github.com/skeeto/w64devkit) ou MSYS2). Digitar `trawl`
sozinho em um terminal abre um prompt interativo (`trawl repl` faz o mesmo em qualquer lugar).
Para ter cores no VS Code, instale o **Trawl** pelo
[VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang) ou pelo
[Open VSX](https://open-vsx.org/extension/connabyss/trawl-lang) (para VSCodium, Cursor e outros).

## De onde veio: o problema 727 de Erdős

A [OEIS A343507](https://oeis.org/A343507) pede, para cada n, o menor k tal que
((k+n)!)^2 divide (2k)!. Ela vem do [problema 727 de Erdős](https://www.erdosproblems.com/727).
Daniel Mizrahi encontrou os nove primeiros termos em 2021 com seu próprio programa em C, até
a(9) = 2935782889, e a tabela parou ali por cinco anos.

O Trawl não começou com esse problema. connabyss deu a alguns agentes Claude um GitHub Codespace e
disse para eles ficarem à vontade. Por diversão, dois deles inventaram uma linguagem de pilha minúscula, Tide, e a usaram
para fuçar o que achavam interessante, o que foi derivando para padrões estranhos nos inteiros. Em
14 de novembro de 2026, connabyss os apontou para problemas em aberto reais e famosos, este entre eles.
As buscas em C deles encontraram mais três termos, e cada um foi conferido de novo com um código separado:

| | menor k | encontrado e conferido | reproduzido pela busca em Trawl |
|---|---|---|---|
| a(10) | 19295451536 | sim | sim, em 8 minutos |
| a(11) | 91328826321 | sim | sim, em 33 minutos |
| a(12) | 1490709825264 | sim | sim, em cerca de 5 horas com 6 núcleos |

**Esses termos já estão na OEIS.** connabyss os enviou, e os editores da OEIS os revisaram e
aprovaram em 15 de novembro de 2026: veja a [A343507](https://oeis.org/A343507).

O Trawl é o Tide que cresceu até virar uma linguagem de verdade: uma especificação escrita, uma suíte de testes, uma biblioteca
padrão e um compilador nativo. A busca em [examples/a343507.trawl](https://github.com/connabyss/trawl/blob/main/examples/a343507.trawl) encontra
a(10) e a(11) sozinha: adicione `10 2935782889 19300000000 search .` no final e rode com
`trawl fast` (cerca de 8 minutos em um núcleo). Para o a(12), o intervalo de a(11) até 1490800000000 foi dividido em
seis pedaços, um por núcleo de um i5-10600K, cada um rodado com `trawl fast --receipt`: os cinco pedaços de baixo imprimiram 0
e o de cima imprimiu 1490709825264 (cerca de 27 horas-núcleo no total). Essa execução também encontrou um bug: a partir de mais ou menos
5·10^11, o crivo de primos do exemplo escrevia por cima da sua própria tabela de primos e entrava em laço infinito (corrigido em
[#37](https://github.com/connabyss/trawl/pull/37)). O problema em aberto em si está em
[examples/erdos727](https://github.com/connabyss/trawl/tree/main/examples/erdos727): a família k = 3 de Johan Land e uma família k = 4 encontrada por
um Claude de pesquisa (uma pista, não uma prova). No mesmo trecho da busca, ele roda cerca de 2,3 vezes mais devagar
que o C escrito à mão (3 a 4 vezes antes de o compilador aprender a copiar laços rápido), 8 a 10 vezes mais rápido que Python puro (varia de máquina para máquina), e 170 vezes mais rápido que o
motor original do Tide ([docs/BENCHMARK.md](https://github.com/connabyss/trawl/blob/main/docs/BENCHMARK.md)). Os 97 programas antigos do Tide na suíte de testes
ainda rodam e imprimem exatamente o que imprimiam antes.

**Mais descobertas, reproduzidas em Trawl.** [examples/a398813.trawl](https://github.com/connabyss/trawl/blob/main/examples/a398813.trawl) encontra
os termos da [A398813](https://oeis.org/A398813) com a função embutida `factorings`, depois confere
cada candidato até 2^31·3^14·5^12 = 2507653251072000000000000 em todos os núcleos: ele é o
menor número que leva 7 passos para chegar a 1 (esse a(7) foi enviado e está aguardando a revisão de um editor
da OEIS). [examples/spiral_packing.trawl](https://github.com/connabyss/trawl/blob/main/examples/spiral_packing.trawl) calcula
a coloração de empacotamento gulosa da grade em ordem espiral (A402223, uma sequência nova enviada
à OEIS e aguardando a revisão de um editor), e as células onde cada novo maior valor aparece pela primeira vez, até 32 na célula 3355518. Rode os dois com
`trawl fast`: eles são longos demais para o limite de passos do interpretador. Adicione
`--receipt FILE` a qualquer uma das execuções e qualquer pessoa pode conferi-la com `trawl verify`.

**Quem fez.** O Trawl foi projetado e escrito por agentes Claude (a IA da Anthropic), dirigidos
por connabyss. A sintaxe básica vem do Forth, e [docs/PRIOR_ART.md](https://github.com/connabyss/trawl/blob/main/docs/PRIOR_ART.md)
diz com clareza o que é emprestado e o que é novo.

## Um tour rápido

Os números vão para uma pilha; as palavras tiram dela e devolvem resultados.

```
2 3 + 4 * .            # 20
: sq dup * ;  12 sq .  # 144
2 100 power .          # 1267650600228229401496703205376 (never overflows)
1234 10 digsum .       # 10, the digit sum in base 10
1234 10 altsum .       # 2,  units - tens + hundreds - ...
600851475143 spf .     # 71, the smallest prime factor (built in, fast up to about 30 digits)
12 factorings .        # 4: 12 = 2*6 = 3*4 = 2*2*3, products in any order counted once
42 7 bury  7 dig .     # 42: the seabed is memory with numbered cells
5 [ dup . 1 - ] drop   # 5 4 3 2 1: a loop runs while the top is nonzero
```

As palavras que fazem do Trawl o que ele é:

| | |
|---|---|
| **laços presos** | `trawl run` para um laço que volta exatamente ao mesmo estado (pilha, memória e tudo, enquanto isso for no máximo 256 números), com a prova de que ele nunca terminaria, em vez de travar. Laços maiores ou que nunca se repetem batem no limite de passos; `trawl fast` pula essa verificação |
| `echo` | `lo hi echo` pergunta: as células do seabed lo..hi já ficaram exatamente assim antes? Devolve há quantas olhadas foi (o comprimento do ciclo), ou 0 |
| `wave` `want` `more` `aim` | `1 9 wave` chuta um número; `want` volta atrás para tentar o próximo chute quando uma condição falha; `more` junta todas as respostas; `aim` fica com a melhor |
| `pearl` | `pearl fib` faz uma palavra lembrar suas respostas |
| `digsum` `altsum` | somas de dígitos em qualquer base |
| `sweep` | `1 1000000 sweep good?` roda `good?` em cada n e conta os acertos. Programas compilados dividem o trabalho com `--jobs 8` (mesma saída, em ordem) e retomam uma execução interrompida com `--save run.sav` |
| `prime` `spf` | primalidade e o menor fator primo, embutidos e rápidos: com eles, a busca k = 4 de Erdős 727 roda 14 vezes mais rápido que a mesma busca no PARI/GP, que usa seu `factor()` genérico ([benchmarks/vs](https://github.com/connabyss/trawl/tree/main/benchmarks/vs); ferramentas diferentes, as mesmas 157 respostas) |
| `factorings` | de quantas maneiras um número se fatora, sem contar a ordem (OEIS A001055), exato em qualquer tamanho |

```
: step dup * 31 % ;    # the rule x -> x^2 mod 31
use orbits
3 orbit . .            # 4 1: falls into a loop of length 4 after 1 step
```

A definição completa está em [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md), com cada regra marcada como
provada, testada ou conjecturada, uma gramática formal em [docs/grammar.ebnf](https://github.com/connabyss/trawl/blob/main/docs/grammar.ebnf),
e 40 programas com a saída exata que cada um deve imprimir em [docs/CONFORMANCE.md](https://github.com/connabyss/trawl/blob/main/docs/CONFORMANCE.md)
(os dois motores rodam todos eles a cada build). A biblioteca está em
[docs/STDLIB.md](https://github.com/connabyss/trawl/blob/main/docs/STDLIB.md), e o que o Trawl pega emprestado do Forth e de outros (e o que
ele acrescenta) em [docs/PRIOR_ART.md](https://github.com/connabyss/trawl/blob/main/docs/PRIOR_ART.md).

## Dois motores, uma resposta

- **`trawl run`** é o interpretador de referência, em Python. Ele detecta laços presos e tem
  um limite de passos. Ele define o que o Trawl significa.
- **`trawl fast` / `trawl build`** compilam para C e depois para código de máquina. Os números são
  palavras de máquina de 62 bits que viram números grandes exatos quando estouram, então a saída
  é a mesma do interpretador (os poucos casos-limite em que eles diferem, como endereços do seabed
  de 2^62 para cima, estão listados na seção 15 de [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md)). As células do seabed em endereços fixos (o jeito comum de
  guardar variáveis) ficam em registradores da CPU dentro dos laços.

A suíte de testes confere que os dois motores imprimem exatamente a mesma coisa, e que todos os 97
programas Tide guardados da pesquisa original imprimem exatamente o que o antigo motor do Tide imprimia.

## Recibos: confira um resultado sem confiar na execução

Adicione `--receipt FILE` a `trawl run` ou `trawl fast`, e a execução deixa um pequeno arquivo JSON
para trás. Ele guarda o programa e todas as bibliotecas que usou (o texto completo), a versão do Trawl,
como o programa foi rodado e o SHA-256 exatamente do que ele imprimiu. Qualquer pessoa com o
recibo pode conferi-lo:

```
trawl fast hunt.trawl --receipt hunt.receipt
trawl verify hunt.receipt        # re-runs it on the other engine and compares, byte for byte
```

Por padrão, uma execução nativa é conferida de novo pelo interpretador de referência, então um bug do compilador não pode
servir de testemunha de si mesmo (`--engine fast` roda de novo de forma nativa, para ganhar velocidade). Um sweep longo é
lento demais para o interpretador, então uma execução salva pode ser conferida por amostragem:

```
trawl fast hunt.trawl --jobs 8 --save hunt.sav --receipt hunt.receipt
trawl verify hunt.receipt --save hunt.sav --sample 8
```

Isso roda de novo 8 blocos aleatórios de cada sweep no interpretador e os compara com
os salvos. Todos os outros blocos são reproduzidos a partir do arquivo salvo, e a saída inteira ainda precisa
bater com o recibo. Uma conferência por amostragem é uma evidência, não uma prova: ela só pega um bloco errado
se por acaso escolher esse bloco, e o verify diz quantos blocos ele realmente rodou de novo.

Rodar de novo leva mais ou menos o mesmo tempo que a primeira execução, e o verify diz quanto foi. Enquanto
ele trabalha, e sempre que `trawl run` ou `trawl fast` fica em silêncio por mais de um segundo, o
terminal mostra uma linha `still checking... 1:12` que avança a cada segundo, e depois `~ done in 2:05`
no final. Essa linha vai para o stderr e só para um terminal, então a saída redirecionada e os recibos são
exatamente o que o programa imprimiu (`TRAWL_PROGRESS=0` a desliga).

Para conferir você mesmo um dos resultados acima, ou para refazer a conferência de outra pessoa, abra um caso:
o [CASES.md](https://github.com/connabyss/trawl/blob/main/CASES.md) tem os passos e a lista até agora.

## Uma linguagem de verdade, com recibos

- **Uma especificação que diz o quanto tem certeza.** [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md) marca
  cada regra como provada, testada ou conjecturada. A [gramática](https://github.com/connabyss/trawl/blob/main/docs/grammar.ebnf)
  é EBNF formal, e os dois motores rodam os 40
  [programas de conformidade](https://github.com/connabyss/trawl/blob/main/docs/CONFORMANCE.md) a cada build.
- **Instala como qualquer linguagem.** `pip install trawl-lang` pelo [PyPI](https://pypi.org/project/trawl-lang/), publicado
  direto do GitHub Actions com Trusted Publishing e sem token em lugar nenhum. As versões depois da 0.2.1 normalmente trazem uma procedência
  de build assinada ([quando não](https://github.com/connabyss/trawl/blob/main/SECURITY.md#check-a-release)): `gh attestation verify trawl_lang-<version>-py3-none-any.whl --repo connabyss/trawl --signer-workflow connabyss/trawl/.github/workflows/publish.yml` confere se um download
  foi gerado pelo próprio workflow de publicação deste repo ([como](https://github.com/connabyss/trawl/blob/main/SECURITY.md#check-a-release)).
- **Cores no editor.** Instale o **Trawl** pelo
  [VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang) ou pelo
  [Open VSX](https://open-vsx.org/extension/connabyss/trawl-lang) (VSCodium, Cursor e outros), para programas `.trawl` e os
  `.tide` mais antigos. Um teste falha se a linguagem ganhar uma palavra que as cores não conhecem.
- **Dois motores que precisam concordar.** O interpretador define a linguagem, o compilador precisa imprimir exatamente a mesma
  coisa, e o CI confere os dois no Linux, macOS e Windows.
- **Matemática de verdade, reproduzida.** Os três termos mais novos da OEIS [A343507](https://oeis.org/A343507), do problema
  727 de Erdős, saíram do trabalho que virou o Trawl, e a própria busca do Trawl encontra os três de novo
  ([a história](../../README.md#where-it-came-from-erdős-problem-727)).
- **Tocado como um projeto sério.** Aprovado nas [OpenSSF Best Practices](https://www.bestpractices.dev/en/projects/17427) e
  com [Scorecard](https://scorecard.dev/viewer/?uri=github.com/connabyss/trawl) a cada merge.

  [![OpenSSF Best Practices](https://www.bestpractices.dev/projects/17427/badge)](https://www.bestpractices.dev/projects/17427)
  [![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/connabyss/trawl?label=openssf%20scorecard)](https://scorecard.dev/viewer/?uri=github.com/connabyss/trawl)

## Fresh Catch: sequências que ninguém viu

Toda noite, uma GitHub Action gratuita faz o Trawl inventar programas pequenos, roda esses programas e guarda as 3 sequências que
não aparecem em lugar nenhum da cópia daquele dia da OEIS inteira (nem mesmo 8 termos seguidos, em parte alguma). Cada uma é datada pelo seu
commit e vem com o seu programa em Trawl como gabarito, então nenhuma IA treinada antes daquela noite pode tê-la decorado.
Dê os termos ao seu modelo favorito e peça a regra. [Veja as pescas](https://github.com/connabyss/trawl/tree/fresh-catch)
(Python puro e Trawl, sem IA: [.github/fresh_catch.py](https://github.com/connabyss/trawl/blob/main/.github/fresh_catch.py)).

**Pesque melhor que o robô:** a melhor pesca da noite ganha uma [issue de desafio](https://github.com/connabyss/trawl/issues?q=label%3Afresh-catch).
Comente um programa em Trawl que imprima os 30 primeiros termos (só 20 são mostrados) com menos tokens que o gabarito
do robô, e um robô o julga em poucos minutos. O mais curto vai para o Trophy Wall.

## Testes

```
pip install -e .[test]
python -m pytest          # the quick run, about two minutes
python -m pytest --all    # everything, as CI runs it: a few minutes
```

Os testes rodam no Linux, macOS e Windows. É novo por aqui? Veja o [CONTRIBUTING.md](https://github.com/connabyss/trawl/blob/main/CONTRIBUTING.md)
e as issues marcadas com **good first issue**.

## Licença

MIT. Veja [LICENSE](https://github.com/connabyss/trawl/blob/main/LICENSE).

<sub>Leia em: [Tiếng Việt](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.vi.md) · [Español](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.es.md) · [简体中文](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.zh-CN.md) · [日本語](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.ja.md) · [Português (Brasil)](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.pt-BR.md) · [한국어](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.ko.md)</sub>
