# Trawl (한국어)

[English](../../README.md) · [Tiếng Việt](README.vi.md) · [Español](README.es.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Português (Brasil)](README.pt-BR.md) · **한국어**

<!-- en-readme: 34c247af0d43cb39265c665425496f0a1d6ab27a -->

> 이 문서는 AI의 도움을 받아 만든 전체 번역이며, 다시 영어로 번역해 보는 방식으로 검토했습니다. 어색한 부분이 있으면 issue나 pull request를 열어 주세요. 원문은 영어 README입니다.

**정수 속에서 패턴을 찾기 위한 작은 언어.** 규칙을 반복해서 적용하고, 어디로 가는지 지켜보고, 순환을 찾고, 어떤 성질을 가진 첫 번째 수를 탐색합니다. 모든 수는 크기에 상관없이 정확한 정수입니다. 루프는 막혔을 때 그 사실을 증명하고, 단어 하나로 상태가 반복되는 순간을 감지하며, 탐색은 추측했다가 되돌아갈 수 있습니다. 네이티브 컴파일러(C를 거쳐)가 긴 탐색을 빠르게 만들어 줍니다.

<p align="center"><picture><source media="(max-width: 700px)" srcset="https://raw.githubusercontent.com/connabyss/trawl/main/media/search-phone.svg"><img src="https://raw.githubusercontent.com/connabyss/trawl/main/media/search.svg" width="760" alt="실시간 애니메이션: trawl fast가 Erdős 문제 727에서 나온 OEIS A343507의 항을 하나씩 출력하며, 약 10초 만에 여덟 번째 항 159329607에 도달합니다. a(10)부터 a(12)까지는 2026년 11월에 발견되었고 지금은 OEIS에 올라 있습니다."></picture></p>

[![Tests](https://img.shields.io/github/actions/workflow/status/connabyss/trawl/test.yml?branch=main&label=tests&labelColor=0c2c1f)](https://github.com/connabyss/trawl/actions/workflows/test.yml)
[![PyPI](https://img.shields.io/pypi/v/trawl-lang?label=pypi&labelColor=0c2c1f)](https://pypi.org/project/trawl-lang/)
[![VS Code Marketplace](https://img.shields.io/visual-studio-marketplace/v/connabyss.trawl-lang?label=vs%20code&labelColor=0c2c1f)](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang)
[![Open VSX](https://img.shields.io/open-vsx/v/connabyss/trawl-lang?label=open%20vsx&labelColor=0c2c1f)](https://open-vsx.org/extension/connabyss/trawl-lang)

## 30초 만에 해 보기

**설치 없이:** [playground를 열고](https://connabyss.github.io/trawl/) Run을 누르세요. 페이지 안에서 바로 Trawl이 실행됩니다. `trawl fast`도 써 보고 싶나요? [![GitHub Codespaces에서 열기](https://github.com/codespaces/badge.svg)](https://codespaces.new/connabyss/trawl?quickstart=1)를 누르면 Trawl, C 컴파일러, 에디터 색 구분이 브라우저에 모두 준비됩니다.

또는 내 컴퓨터에서:

```
pip install trawl-lang
```

이렇게 하면 `trawl run`이 생깁니다. Python 3.10+가 돌아가는 곳이면 Windows를 포함해 어디서든, C 컴파일러 없이 동작합니다. `trawl fast`는 선택 사항인 속도 향상 기능으로, gcc나 clang이 필요합니다(Windows에서는 [w64devkit](https://github.com/skeeto/w64devkit) 또는 MSYS2).

(Trawl 자체를 개발하려면: `git clone https://github.com/connabyss/trawl && cd trawl && pip install -e .`)

다음 내용을 `rivers.trawl`로 저장하세요. 규칙 x -> x + (x의 자릿수 합)^2 를 따라갑니다:

```
: flow dup 10 digsum dup * + ;
1 15 [ swap dup . flow swap 1 - ] drop drop
```

```
$ trawl run rivers.trawl
1 2 6 42 78 303 339 564 789 1365 1590 1815 2040 2076 2301
```

`trawl fast rivers.trawl`도 똑같은 내용을 출력하지만, 먼저 기계어로 컴파일합니다. [playground/index.html](https://github.com/connabyss/trawl/blob/main/playground/index.html)을 내려받아 내 디스크에서 열 수도 있습니다(처음 열 때 브라우저용 Python인 Pyodide를 가져오므로 인터넷이 필요합니다). Python 3.10 이상이 필요하고, `trawl fast`와 `trawl build`에는 gcc나 clang이 필요합니다(Windows에서는 [w64devkit](https://github.com/skeeto/w64devkit) 또는 MSYS2). 터미널에서 `trawl`만 입력하면 대화형 프롬프트가 열립니다(`trawl repl`은 어디서든 같은 일을 합니다). VS Code에서 색 구분을 쓰려면 [VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang)나 [Open VSX](https://open-vsx.org/extension/connabyss/trawl-lang)(VSCodium, Cursor 등용)에서 **Trawl**을 설치하세요.

## 어디서 시작되었나: Erdős 문제 727

[OEIS A343507](https://oeis.org/A343507)은 각 n에 대해 ((k+n)!)^2가 (2k)!를 나누는 가장 작은 k를 묻습니다. 이 수열은 [Erdős 문제 727](https://www.erdosproblems.com/727)에서 나왔습니다. Daniel Mizrahi가 2021년에 직접 만든 C 프로그램으로 처음 아홉 항, a(9) = 2935782889까지 찾았고, 그 표는 5년 동안 거기서 멈춰 있었습니다.

Trawl은 이 문제에서 시작한 것이 아닙니다. connabyss는 Claude 에이전트 몇 개에게 GitHub Codespace를 하나 주고 마음껏 해 보라고 했습니다. 재미 삼아 그중 둘이 아주 작은 스택 언어 Tide를 만들었고, 그것으로 흥미로운 것들을 이것저것 건드려 보다가 점점 정수 속의 특이한 패턴 쪽으로 흘러갔습니다. 2026년 11월 14일, connabyss는 그들에게 실제로 유명한 미해결 문제들을 맡겼고, 이 문제도 그중 하나였습니다. 그들이 C로 짠 탐색이 세 항을 더 찾아냈고, 각 항은 별도의 코드로 다시 확인되었습니다:

| | 가장 작은 k | 발견 및 확인 | Trawl 탐색으로 재현 |
|---|---|---|---|
| a(10) | 19295451536 | 예 | 예, 8분 |
| a(11) | 91328826321 | 예 | 예, 33분 |
| a(12) | 1490709825264 | 예 | 예, 6코어로 약 5시간 |

**이 항들은 이제 OEIS에 올라 있습니다.** connabyss가 제출했고, OEIS 편집자들이 2026년 11월 15일에 검토하고 승인했습니다: [A343507](https://oeis.org/A343507)을 보세요.

Trawl은 Tide가 진짜 언어로 자라난 것입니다. 문서로 된 명세, 테스트 모음, 표준 라이브러리, 네이티브 컴파일러를 갖추고 있습니다. [examples/a343507.trawl](https://github.com/connabyss/trawl/blob/main/examples/a343507.trawl)의 탐색은 혼자서 a(10)과 a(11)을 찾아냅니다. 파일 끝에 `10 2935782889 19300000000 search .`를 붙이고 `trawl fast`로 실행하세요(코어 하나로 약 8분). a(12)는 a(11)부터 1490800000000까지의 범위를 여섯 조각으로 나눠, i5-10600K의 코어마다 하나씩 맡기고 각각 `trawl fast --receipt`로 실행했습니다. 아래쪽 다섯 조각은 0을 출력했고 맨 위 조각이 1490709825264를 출력했습니다(모두 합해 약 27코어시간). 그 실행에서 버그도 하나 찾았습니다. 약 5·10^11을 넘어가면 예제의 소수 체가 자기 소수 표를 덮어써서 끝없이 루프를 돌았던 것입니다([#37](https://github.com/connabyss/trawl/pull/37)에서 수정). 미해결 문제 자체는 [examples/erdos727](https://github.com/connabyss/trawl/tree/main/examples/erdos727)에 있습니다. Johan Land의 k = 3 족과, 연구용 Claude가 찾은 k = 4 족입니다(증명이 아니라 단서입니다). 탐색의 같은 구간에서 손으로 짠 C보다 약 2.3배 느리고(컴파일러가 빠른 루프 복사를 익히기 전에는 3~4배), 순수 Python보다 8~10배 빠르며(기계마다 다릅니다), 원래 Tide 엔진보다 170배 빠릅니다([docs/BENCHMARK.md](https://github.com/connabyss/trawl/blob/main/docs/BENCHMARK.md)). 테스트 모음에 있는 옛 Tide 프로그램 97개는 지금도 실행되며, 예전과 정확히 똑같은 내용을 출력합니다.

**더 많은 발견, Trawl로 재현.** [examples/a398813.trawl](https://github.com/connabyss/trawl/blob/main/examples/a398813.trawl)은 내장 기능 `factorings`로 [A398813](https://oeis.org/A398813)의 항을 찾은 다음, 2^31·3^14·5^12 = 2507653251072000000000000까지의 모든 후보를 모든 코어로 확인합니다. 그 수는 1에 도달하는 데 7단계가 걸리는 가장 작은 수입니다(그 a(7)은 제출되어 OEIS 편집자의 검토를 기다리고 있습니다). [examples/spiral_packing.trawl](https://github.com/connabyss/trawl/blob/main/examples/spiral_packing.trawl)은 나선 순서로 된 격자의 탐욕적 패킹 색칠(A402223, OEIS에 제출되어 편집자의 검토를 기다리는 새 수열)과, 새로운 최댓값이 처음 나타나는 칸들을 칸 3355518의 32까지 계산합니다. 둘 다 `trawl fast`로 실행하세요. 인터프리터의 단계 제한에 비해 너무 깁니다. 어느 실행에든 `--receipt FILE`을 붙이면 누구나 `trawl verify`로 확인할 수 있습니다.

**누가 만들었나.** Trawl은 connabyss의 지휘 아래 Claude 에이전트(Anthropic의 AI)가 설계하고 작성했습니다. 핵심 문법은 Forth에서 왔고, [docs/PRIOR_ART.md](https://github.com/connabyss/trawl/blob/main/docs/PRIOR_ART.md)에 무엇을 빌려 왔고 무엇이 새로운지 솔직하게 적어 두었습니다.

## 빠르게 둘러보기

수는 스택에 올라가고, 단어는 스택에서 가져간 뒤 결과를 돌려놓습니다.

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

Trawl을 Trawl답게 만드는 단어들:

| | |
|---|---|
| **막힌 루프** | `trawl run`은 정확히 같은 상태(스택, 메모리 등 전부, 그 합이 수 256개 이하인 동안)로 돌아오는 루프를, 먹통이 되는 대신, 그 루프가 절대 끝나지 않는다는 증명과 함께 멈춥니다. 더 크거나 절대 반복되지 않는 루프는 대신 단계 제한에 걸립니다. `trawl fast`는 이 검사를 건너뜁니다 |
| `echo` | `lo hi echo`는 묻습니다: seabed 칸 lo..hi가 예전에 지금과 정확히 똑같은 모습이었던 적이 있나? 몇 번 전에 본 모습인지(순환의 길이), 또는 0을 돌려줍니다 |
| `wave` `want` `more` `aim` | `1 9 wave`는 수를 하나 추측합니다. `want`는 조건이 맞지 않으면 되돌아가 다음 추측을 시도합니다. `more`는 모든 답을 모으고, `aim`은 가장 좋은 답을 남깁니다 |
| `pearl` | `pearl fib`는 단어가 자기 답을 기억하게 합니다 |
| `digsum` `altsum` | 임의의 진법에서 자릿수 합 |
| `sweep` | `1 1000000 sweep good?`은 모든 n에 대해 `good?`을 실행하고 맞은 횟수를 셉니다. 빌드한 프로그램은 `--jobs 8`로 일을 나눠 맡기고(출력은 같고, 순서도 그대로), `--save run.sav`로 멈춘 실행을 이어서 할 수 있습니다 |
| `prime` `spf` | 소수 판정과 가장 작은 소인수. 내장되어 있고 빠릅니다. 이것들 덕분에 Erdős 727의 k = 4 탐색이, 범용 `factor()`를 쓰는 PARI/GP에서의 같은 탐색보다 14배 빠르게 돌아갑니다([benchmarks/vs](https://github.com/connabyss/trawl/tree/main/benchmarks/vs). 도구는 달라도 답은 같은 157개) |
| `factorings` | 어떤 수를 순서를 무시하고 몇 가지 방법으로 인수분해할 수 있는지(OEIS A001055). 크기에 상관없이 정확 |

```
: step dup * 31 % ;    # the rule x -> x^2 mod 31
use orbits
3 orbit . .            # 4 1: falls into a loop of length 4 after 1 step
```

전체 정의는 [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md)에 있으며, 모든 규칙에 증명됨, 테스트됨, 추측 중 하나가 표시되어 있습니다. 형식 문법은 [docs/grammar.ebnf](https://github.com/connabyss/trawl/blob/main/docs/grammar.ebnf)에 있고, 프로그램 40개와 각각이 출력해야 하는 정확한 결과는 [docs/CONFORMANCE.md](https://github.com/connabyss/trawl/blob/main/docs/CONFORMANCE.md)에 있습니다(빌드할 때마다 두 엔진이 모두 실행합니다). 라이브러리는 [docs/STDLIB.md](https://github.com/connabyss/trawl/blob/main/docs/STDLIB.md)에, Trawl이 Forth와 다른 언어에서 빌려 온 것(그리고 새로 더한 것)은 [docs/PRIOR_ART.md](https://github.com/connabyss/trawl/blob/main/docs/PRIOR_ART.md)에 있습니다.

## 두 엔진, 하나의 답

- **`trawl run`**: Python으로 된 기준 인터프리터입니다. 막힌 루프를 검사하고 단계 제한이 있습니다. Trawl이 무엇을 뜻하는지는 이것이 정합니다.
- **`trawl fast` / `trawl build`**: C로, 그다음 기계어로 컴파일합니다. 수는 62비트 머신 워드이고 오버플로가 나면 정확한 큰 수로 바뀌므로, 출력은 인터프리터와 같습니다(2^62 이상의 seabed 주소처럼 둘이 다른 몇 안 되는 경계 사례는 [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md) 15절에 정리되어 있습니다). 고정 주소에 있는 seabed 칸(변수를 두는 흔한 방법)은 루프 안에서 CPU 레지스터에 놓입니다.

테스트 모음은 두 엔진이 정확히 같은 내용을 출력하는지, 그리고 처음 연구에서 남겨 둔 Tide 프로그램 97개 모두가 옛 Tide 엔진이 출력하던 것과 정확히 같은 내용을 출력하는지 확인합니다.

## 영수증: 실행을 믿지 않고도 결과를 확인하기

`trawl run`이나 `trawl fast`에 `--receipt FILE`을 붙이면, 실행이 끝난 뒤 작은 JSON 파일이 남습니다. 거기에는 프로그램과 그것이 쓴 모든 라이브러리(전체 텍스트), Trawl 버전, 프로그램을 실행한 방법, 그리고 출력한 내용 그대로의 SHA-256이 들어 있습니다. 영수증을 가진 사람은 누구나 확인할 수 있습니다:

```
trawl fast hunt.trawl --receipt hunt.receipt
trawl verify hunt.receipt        # re-runs it on the other engine and compares, byte for byte
```

네이티브 실행은 기본적으로 기준 인터프리터가 다시 확인하므로, 컴파일러의 버그가 스스로를 보증할 수 없습니다(`--engine fast`를 쓰면 속도를 위해 네이티브로 다시 실행합니다). 긴 sweep은 인터프리터로는 너무 느리기 때문에, 저장해 둔 실행을 표본 검사할 수 있습니다:

```
trawl fast hunt.trawl --jobs 8 --save hunt.sav --receipt hunt.receipt
trawl verify hunt.receipt --save hunt.sav --sample 8
```

이렇게 하면 각 sweep에서 무작위로 고른 8개 블록을 인터프리터로 다시 실행하고 저장된 블록과 비교합니다. 나머지 블록은 모두 저장 파일에서 재생되며, 전체 출력은 여전히 영수증과 일치해야 합니다. 표본 검사는 증거이지 증명이 아닙니다. 잘못된 블록은 우연히 그 블록을 골랐을 때만 잡아낼 수 있고, verify는 실제로 몇 개의 블록을 다시 실행했는지 알려 줍니다.

다시 실행하는 데는 첫 실행과 비슷한 시간이 걸리고, verify는 그게 얼마였는지 알려 줍니다. 작업하는 동안, 그리고 `trawl run`이나 `trawl fast`가 1초 넘게 조용할 때마다 터미널에 1초마다 올라가는 `still checking... 1:12` 줄이 보이고, 끝나면 `~ done in 2:05`가 나옵니다. 이 줄은 stderr로, 그것도 터미널에만 나가므로, 파이프로 보낸 출력과 영수증은 프로그램이 출력한 그대로입니다(`TRAWL_PROGRESS=0`으로 끌 수 있습니다).

위의 결과 중 하나를 직접 확인하거나 다른 사람의 확인을 다시 해 보고 싶다면 case를 여세요. [CASES.md](https://github.com/connabyss/trawl/blob/main/CASES.md)에 절차와 지금까지의 목록이 있습니다.

## 영수증이 있는 진짜 언어

- **얼마나 확실한지 스스로 밝히는 명세.** [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md)는 모든 규칙에 증명됨, 테스트됨, 추측 중 하나를 표시합니다. [문법](https://github.com/connabyss/trawl/blob/main/docs/grammar.ebnf)은 형식 EBNF이고, 빌드할 때마다 두 엔진이 40개의 [적합성 프로그램](https://github.com/connabyss/trawl/blob/main/docs/CONFORMANCE.md)을 실행합니다.
- **다른 언어처럼 설치.** [PyPI](https://pypi.org/project/trawl-lang/)에서 `pip install trawl-lang`. GitHub Actions에서 Trusted Publishing으로 바로 배포되며, 어디에도 토큰이 없습니다. 0.2.1 이후 릴리스에는 보통 서명된 빌드 출처 증명이 붙어 있습니다([붙지 않는 경우](https://github.com/connabyss/trawl/blob/main/SECURITY.md#check-a-release)). `gh attestation verify trawl_lang-<version>-py3-none-any.whl --repo connabyss/trawl --signer-workflow connabyss/trawl/.github/workflows/publish.yml`로 내려받은 파일이 이 저장소의 배포 workflow로 빌드되었는지 확인할 수 있습니다([방법](https://github.com/connabyss/trawl/blob/main/SECURITY.md#check-a-release)).
- **에디터 색 구분.** [VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang)나 [Open VSX](https://open-vsx.org/extension/connabyss/trawl-lang)(VSCodium, Cursor 등)에서 **Trawl**을 설치하면 `.trawl`과 예전 `.tide` 프로그램에 색이 입혀집니다. 색 구분이 모르는 단어가 언어에 추가되면 테스트가 실패합니다.
- **일치해야 하는 두 엔진.** 인터프리터가 언어를 정하고, 컴파일러는 정확히 같은 내용을 출력해야 하며, CI가 Linux, macOS, Windows에서 둘 다 확인합니다.
- **진짜 수학, 재현됨.** Erdős 문제 727에서 나온 OEIS [A343507](https://oeis.org/A343507)의 가장 새로운 세 항은 나중에 Trawl이 된 작업에서 나왔고, Trawl 자신의 탐색이 그 세 항을 모두 다시 찾아냅니다([이야기](../../README.md#where-it-came-from-erdős-problem-727)).
- **진지한 프로젝트처럼 운영.** [OpenSSF Best Practices](https://www.bestpractices.dev/en/projects/17427)를 통과했고, 병합할 때마다 [Scorecard](https://scorecard.dev/viewer/?uri=github.com/connabyss/trawl)를 실행합니다.

  [![OpenSSF Best Practices](https://www.bestpractices.dev/projects/17427/badge)](https://www.bestpractices.dev/projects/17427)
  [![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/connabyss/trawl?label=openssf%20scorecard)](https://scorecard.dev/viewer/?uri=github.com/connabyss/trawl)

## Fresh Catch: 아무도 본 적 없는 수열

매일 밤 무료 GitHub Action이 Trawl에게 작은 프로그램을 지어내게 하고, 그것들을 실행한 다음, 그날의 OEIS 전체 사본 어디에도 나오지 않는 수열 3개를 남깁니다(어디에도 8개 항이 연달아 나오지조차 않는 것). 각 수열은 commit으로 날짜가 찍히고 답안지인 Trawl 프로그램이 함께 있으므로, 그날 밤 이전에 학습된 AI는 그것을 외웠을 수가 없습니다. 좋아하는 모델에게 항들을 주고 규칙을 물어보세요. [어획 보기](https://github.com/connabyss/trawl/tree/fresh-catch)(순수 Python과 Trawl만 쓰고 AI는 없음: [.github/fresh_catch.py](https://github.com/connabyss/trawl/blob/main/.github/fresh_catch.py)).

**로봇보다 잘 낚아 보세요:** 그날 밤 최고의 어획에는 [도전 issue](https://github.com/connabyss/trawl/issues?q=label%3Afresh-catch)가 열립니다. 처음 30개 항(공개되는 것은 20개뿐)을 출력하는 Trawl 프로그램을 로봇의 답안지보다 적은 토큰으로 댓글에 남기면, 몇 분 안에 로봇이 판정합니다. 가장 짧은 것이 Trophy Wall에 오릅니다.

## 테스트

```
pip install -e .[test]
python -m pytest          # the quick run, about two minutes
python -m pytest --all    # everything, as CI runs it: a few minutes
```

테스트는 Linux, macOS, Windows에서 실행됩니다. 처음 오셨나요? [CONTRIBUTING.md](https://github.com/connabyss/trawl/blob/main/CONTRIBUTING.md)와 **good first issue** 표시가 붙은 issue를 보세요.

## 라이선스

MIT. [LICENSE](https://github.com/connabyss/trawl/blob/main/LICENSE)를 보세요.

<sub>다른 언어로 읽기: [Tiếng Việt](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.vi.md) · [Español](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.es.md) · [简体中文](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.zh-CN.md) · [日本語](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.ja.md) · [Português (Brasil)](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.pt-BR.md) · [한국어](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.ko.md)</sub>
