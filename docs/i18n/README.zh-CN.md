# Trawl（简体中文）

[English](../../README.md) · [Tiếng Việt](README.vi.md) · [Español](README.es.md) · **简体中文** · [日本語](README.ja.md) · [Português (Brasil)](README.pt-BR.md) · [한국어](README.ko.md)

<!-- en-readme: 34c247af0d43cb39265c665425496f0a1d6ab27a -->

> 这是一份完整的翻译，借助 AI 完成，并通过回译成英文做过检查。如果有读起来不对的地方，欢迎提 issue 或 pull request。英文 README 是原文。

**一门在整数中寻找规律的小语言。** 反复套用一条规则，看它走向哪里，找出循环，搜索第一个具有某种性质的数。每个数都是任意大小的精确整数。循环会在卡住时给出证明，一个词就能检测状态何时重复，搜索可以猜测并回溯。原生编译器（经由 C）让长时间的搜索跑得很快。

<p align="center"><picture><source media="(max-width: 700px)" srcset="https://raw.githubusercontent.com/connabyss/trawl/main/media/search-phone.svg"><img src="https://raw.githubusercontent.com/connabyss/trawl/main/media/search.svg" width="760" alt="实时动画：trawl fast 逐个打印 OEIS A343507（来自 Erdős 第 727 号问题）的各项，大约 10 秒就到达第八项 159329607。a(10) 到 a(12) 于 2026 年 11 月被找到，现已收入 OEIS。"></picture></p>

[![Tests](https://img.shields.io/github/actions/workflow/status/connabyss/trawl/test.yml?branch=main&label=tests&labelColor=0c2c1f)](https://github.com/connabyss/trawl/actions/workflows/test.yml)
[![PyPI](https://img.shields.io/pypi/v/trawl-lang?label=pypi&labelColor=0c2c1f)](https://pypi.org/project/trawl-lang/)
[![VS Code Marketplace](https://img.shields.io/visual-studio-marketplace/v/connabyss.trawl-lang?label=vs%20code&labelColor=0c2c1f)](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang)
[![Open VSX](https://img.shields.io/open-vsx/v/connabyss/trawl-lang?label=open%20vsx&labelColor=0c2c1f)](https://open-vsx.org/extension/connabyss/trawl-lang)

## 30 秒上手

**无需安装**：[打开 playground](https://connabyss.github.io/trawl/)，点 Run。它直接在网页里运行 Trawl。也想用 `trawl fast`？[![在 GitHub Codespaces 中打开](https://github.com/codespaces/badge.svg)](https://codespaces.new/connabyss/trawl?quickstart=1) 会在浏览器里为你备好 Trawl、C 编译器和编辑器配色。

或者在你自己的电脑上：

```
pip install trawl-lang
```

这样你就有了 `trawl run`，凡是能跑 Python 3.10+ 的地方都能用，包括 Windows，不需要 C 编译器。`trawl fast` 是可选的加速：它需要 gcc 或 clang（在 Windows 上用 [w64devkit](https://github.com/skeeto/w64devkit) 或 MSYS2）。

（想参与开发 Trawl 本身：`git clone https://github.com/connabyss/trawl && cd trawl && pip install -e .`）

把下面的内容保存为 `rivers.trawl`。它遵循规则 x -> x + (x 的各位数字之和)^2：

```
: flow dup 10 digsum dup * + ;
1 15 [ swap dup . flow swap 1 - ] drop drop
```

```
$ trawl run rivers.trawl
1 2 6 42 78 303 339 564 789 1365 1590 1815 2040 2076 2301
```

`trawl fast rivers.trawl` 打印的结果完全相同，只是先编译成机器码。你也可以下载 [playground/index.html](https://github.com/connabyss/trawl/blob/main/playground/index.html)，从自己的硬盘打开（第一次打开时它会下载浏览器版的 Python，即 Pyodide，所以需要联网）。你需要 Python 3.10 或更新版本，`trawl fast` 和 `trawl build` 还需要 gcc 或 clang（在 Windows 上：[w64devkit](https://github.com/skeeto/w64devkit) 或 MSYS2）。在终端里只输入 `trawl` 会打开一个交互式提示符（`trawl repl` 在任何地方都能做到同样的事）。想在 VS Code 里有语法配色，请从 [VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang) 或 [Open VSX](https://open-vsx.org/extension/connabyss/trawl-lang)（适用于 VSCodium、Cursor 等）安装 **Trawl**。

## 它从哪里来：Erdős 第 727 号问题

[OEIS A343507](https://oeis.org/A343507) 问的是：对每个 n，求最小的 k，使得 ((k+n)!)^2 整除 (2k)!。它来自 [Erdős 第 727 号问题](https://www.erdosproblems.com/727)。Daniel Mizrahi 在 2021 年用自己写的 C 程序找到了前九项，直到 a(9) = 2935782889，之后这张表停在那里整整五年。

Trawl 并不是从这个问题开始的。connabyss 给了几个 Claude agent 一个 GitHub Codespace，让它们放开去玩。出于好玩，其中两个发明了一门很小的栈语言 Tide，用它去摆弄自己感兴趣的东西，慢慢就转向了整数中的奇特规律。2026 年 11 月 14 日，connabyss 让它们去挑战真实而著名的未解问题，这个问题就在其中。它们用 C 写的搜索又找到了三项，每一项都用另外独立的代码重新验证过：

| | 最小的 k | 已找到并验证 | 由 Trawl 搜索重现 |
|---|---|---|---|
| a(10) | 19295451536 | 是 | 是，用时 8 分钟 |
| a(11) | 91328826321 | 是 | 是，用时 33 分钟 |
| a(12) | 1490709825264 | 是 | 是，6 个核心约 5 小时 |

**这些项现在已经收入 OEIS。** connabyss 提交了它们，OEIS 编辑于 2026 年 11 月 15 日审核并批准：见 [A343507](https://oeis.org/A343507)。

Trawl 是 Tide 成长为一门真正语言的样子：有成文的规范、测试套件、标准库和原生编译器。[examples/a343507.trawl](https://github.com/connabyss/trawl/blob/main/examples/a343507.trawl) 里的搜索能独立找到 a(10) 和 a(11)：在文件末尾加上 `10 2935782889 19300000000 search .`，然后用 `trawl fast` 运行（单核约 8 分钟）。对于 a(12)，从 a(11) 到 1490800000000 的范围被分成六段，i5-10600K 的每个核心跑一段，每段都用 `trawl fast --receipt` 运行：较低的五段打印 0，最高的一段打印 1490709825264（总共约 27 核心小时）。那次运行还发现了一个 bug：超过大约 5·10^11 之后，示例里的素数筛会覆盖自己的素数表，然后陷入死循环（已在 [#37](https://github.com/connabyss/trawl/pull/37) 修复）。这个未解问题本身在 [examples/erdos727](https://github.com/connabyss/trawl/tree/main/examples/erdos727)：Johan Land 的 k = 3 族，以及一个做研究的 Claude 找到的 k = 4 族（是线索，不是证明）。在同一段搜索上，它比手写的 C 慢约 2.3 倍（在编译器学会快速复制循环之前是 3 到 4 倍），比纯 Python 快 8 到 10 倍（因机器而异），比最初的 Tide 引擎快 170 倍（[docs/BENCHMARK.md](https://github.com/connabyss/trawl/blob/main/docs/BENCHMARK.md)）。测试套件里的 97 个旧 Tide 程序仍然能运行，并且打印的内容与以前完全一样。

**更多发现，在 Trawl 中重现。** [examples/a398813.trawl](https://github.com/connabyss/trawl/blob/main/examples/a398813.trawl) 用内置的 `factorings` 找出 [A398813](https://oeis.org/A398813) 的各项，然后在所有核心上检查直到 2^31·3^14·5^12 = 2507653251072000000000000 的每个候选数：它是需要 7 步才能到达 1 的最小的数（这个 a(7) 已经提交，正在等待 OEIS 编辑审核）。[examples/spiral_packing.trawl](https://github.com/connabyss/trawl/blob/main/examples/spiral_packing.trawl) 按螺旋顺序计算网格的贪心填装着色（A402223，一个已提交给 OEIS、正在等待编辑审核的新数列），以及每个新的最大值首次出现的格子，一直到格子 3355518 处的 32。两个都请用 `trawl fast` 运行：对解释器的步数限制来说它们太长了。给任一次运行加上 `--receipt FILE`，任何人都能用 `trawl verify` 检查它。

**谁做的。** Trawl 由 Claude agent（Anthropic 的 AI）在 connabyss 的指导下设计和编写。核心语法来自 Forth，[docs/PRIOR_ART.md](https://github.com/connabyss/trawl/blob/main/docs/PRIOR_ART.md) 坦白地说明了哪些是借来的、哪些是新的。

## 快速导览

数放在栈上；词从栈上取数，再把结果放回去。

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

让 Trawl 之所以成为 Trawl 的那些词：

| | |
|---|---|
| **卡住的循环** | 当一个循环回到完全相同的状态时（栈、内存等全部状态，只要总共不超过 256 个数），`trawl run` 会停下它，并给出它永远不会结束的证明，而不是一直挂着。更大的或永不重复的循环则会碰到步数限制；`trawl fast` 跳过这项检查 |
| `echo` | `lo hi echo` 问：seabed 单元 lo..hi 以前有没有出现过和现在一模一样的样子？它给出是多少次查看之前（即循环长度），或者 0 |
| `wave` `want` `more` `aim` | `1 9 wave` 猜一个数；条件不满足时 `want` 回溯去试下一个猜测；`more` 收集所有答案；`aim` 保留最好的那个 |
| `pearl` | `pearl fib` 让一个词记住它算过的答案 |
| `digsum` `altsum` | 任意进制下的数字和 |
| `sweep` | `1 1000000 sweep good?` 对每个 n 运行 `good?` 并统计命中次数。编译后的程序可以用 `--jobs 8` 分摊工作（输出相同，顺序不变），并用 `--save run.sav` 接着跑被中断的运行 |
| `prime` `spf` | 素性判断和最小素因子，内置且很快：有了它们，Erdős 727 的 k = 4 搜索比 PARI/GP 中同样的搜索快 14 倍，后者用的是通用的 `factor()`（[benchmarks/vs](https://github.com/connabyss/trawl/tree/main/benchmarks/vs)；工具不同，答案同样是那 157 个） |
| `factorings` | 一个数有多少种因数分解方式，不计顺序（OEIS A001055），任意大小都精确 |

```
: step dup * 31 % ;    # the rule x -> x^2 mod 31
use orbits
3 orbit . .            # 4 1: falls into a loop of length 4 after 1 step
```

完整的定义在 [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md)，每条规则都标明是已证明、已测试还是猜想；形式文法在 [docs/grammar.ebnf](https://github.com/connabyss/trawl/blob/main/docs/grammar.ebnf)；[docs/CONFORMANCE.md](https://github.com/connabyss/trawl/blob/main/docs/CONFORMANCE.md) 里有 40 个程序以及每个程序必须打印的精确输出（每次构建两个引擎都会把它们全部跑一遍）。库在 [docs/STDLIB.md](https://github.com/connabyss/trawl/blob/main/docs/STDLIB.md)，而 Trawl 从 Forth 和其他语言借了什么（以及它新增了什么）写在 [docs/PRIOR_ART.md](https://github.com/connabyss/trawl/blob/main/docs/PRIOR_ART.md)。

## 两个引擎，一个答案

- **`trawl run`** 是参考解释器，用 Python 写成。它会检查卡住的循环，并有步数限制。Trawl 的含义由它定义。
- **`trawl fast` / `trawl build`** 先编译成 C，再编译成机器码。数是 62 位的机器字，溢出时会变成精确的大数，所以输出和解释器完全一样（两者不同的少数边界情况，比如 2^62 及以上的 seabed 地址，列在 [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md) 第 15 节）。固定地址上的 seabed 单元（保存变量的常用方式）在循环内部放在 CPU 寄存器里。

测试套件会检查两个引擎打印的内容完全相同，并检查从最初研究中保留下来的全部 97 个 Tide 程序打印的内容与旧 Tide 引擎完全一致。

## 收据：不必信任那次运行，也能检查结果

给 `trawl run` 或 `trawl fast` 加上 `--receipt FILE`，运行结束后会留下一个小的 JSON 文件。里面有程序及其用到的每个库（完整文本）、Trawl 版本、程序的运行方式，以及它所打印内容的 SHA-256。任何拿到收据的人都能检查它：

```
trawl fast hunt.trawl --receipt hunt.receipt
trawl verify hunt.receipt        # re-runs it on the other engine and compares, byte for byte
```

默认情况下，原生运行会由参考解释器重新检查，所以编译器的 bug 没法为自己作证（`--engine fast` 则改为原生重跑，图个快）。很长的 sweep 对解释器来说太慢，所以可以改为对保存下来的运行做抽查：

```
trawl fast hunt.trawl --jobs 8 --save hunt.sav --receipt hunt.receipt
trawl verify hunt.receipt --save hunt.sav --sample 8
```

这会在解释器上重新运行每个 sweep 中随机的 8 个块，并与保存的块对比。其余所有块都从保存文件中重放，而且整个输出仍然必须与收据一致。抽查是证据，不是证明：只有恰好抽中错误的块时它才能发现问题，verify 会告诉你它实际重新运行了多少个块。

重跑大约需要和第一次运行一样长的时间，verify 会告诉你那次用了多久。在它工作期间，以及每当 `trawl run` 或 `trawl fast` 超过一秒没有输出时，终端会显示一行每秒跳动的 `still checking... 1:12`，最后显示 `~ done in 2:05`。这一行输出到 stderr，而且只在终端中显示，所以通过管道输出的内容和收据都与程序打印的内容完全一致（`TRAWL_PROGRESS=0` 可以关掉它）。

想自己检查上面的某个结果，或者重做别人的检查，就开一个 case：[CASES.md](https://github.com/connabyss/trawl/blob/main/CASES.md) 里有步骤和目前的列表。

## 一门真正的语言，带收据

- **一份说明自己有多确定的规范。** [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md) 把每条规则都标为已证明、已测试或猜想。[文法](https://github.com/connabyss/trawl/blob/main/docs/grammar.ebnf)是形式化的 EBNF，每次构建两个引擎都会运行那 40 个[一致性测试程序](https://github.com/connabyss/trawl/blob/main/docs/CONFORMANCE.md)。
- **像任何语言一样安装。** 从 [PyPI](https://pypi.org/project/trawl-lang/) `pip install trawl-lang`，它直接由 GitHub Actions 通过 Trusted Publishing 发布，任何地方都没有 token。0.2.1 之后的版本通常带有签名的构建来源证明（[例外情况](https://github.com/connabyss/trawl/blob/main/SECURITY.md#check-a-release)）：`gh attestation verify trawl_lang-<version>-py3-none-any.whl --repo connabyss/trawl --signer-workflow connabyss/trawl/.github/workflows/publish.yml` 可以检查下载的文件是否由本仓库自己的发布 workflow 构建（[方法](https://github.com/connabyss/trawl/blob/main/SECURITY.md#check-a-release)）。
- **编辑器配色。** 从 [VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang) 或 [Open VSX](https://open-vsx.org/extension/connabyss/trawl-lang)（VSCodium、Cursor 等）安装 **Trawl**，支持 `.trawl` 和较早的 `.tide` 程序。如果语言新增了一个配色不认识的词，就会有测试失败。
- **两个必须一致的引擎。** 解释器定义语言，编译器必须打印完全相同的内容，CI 在 Linux、macOS 和 Windows 上检查两者。
- **真正的数学，得到重现。** OEIS [A343507](https://oeis.org/A343507)（来自 Erdős 第 727 号问题）最新的三项，出自后来变成 Trawl 的那项工作，而 Trawl 自己的搜索又把这三项全都找了出来（[来龙去脉](../../README.md#where-it-came-from-erdős-problem-727)）。
- **像正经项目一样运作。** 通过 [OpenSSF Best Practices](https://www.bestpractices.dev/en/projects/17427)，每次合并都跑 [Scorecard](https://scorecard.dev/viewer/?uri=github.com/connabyss/trawl)。

  [![OpenSSF Best Practices](https://www.bestpractices.dev/projects/17427/badge)](https://www.bestpractices.dev/projects/17427)
  [![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/connabyss/trawl?label=openssf%20scorecard)](https://scorecard.dev/viewer/?uri=github.com/connabyss/trawl)

## Fresh Catch：没人见过的数列

每天晚上，一个免费的 GitHub Action 让 Trawl 自己编出一些小程序，运行它们，并留下 3 个在当天整个 OEIS 副本中哪里都没出现过的数列（任何地方连 8 个连续项都没有）。每个数列都由它的 commit 标注日期，并附带它的 Trawl 程序作为答案，所以在那晚之前训练的 AI 都不可能背过它。把这些项交给你最喜欢的模型，让它找出规则。[看看渔获](https://github.com/connabyss/trawl/tree/fresh-catch)（纯 Python 和 Trawl，没有 AI：[.github/fresh_catch.py](https://github.com/connabyss/trawl/blob/main/.github/fresh_catch.py)）。

**比机器人钓得更好**：当晚最好的渔获会有一个[挑战 issue](https://github.com/connabyss/trawl/issues?q=label%3Afresh-catch)。评论一个 Trawl 程序，用比机器人的答案更少的 token 打印出它的前 30 项（只公开 20 项），几分钟内就会有机器人来评判。最短的会登上 Trophy Wall。

## 测试

```
pip install -e .[test]
python -m pytest          # the quick run, about two minutes
python -m pytest --all    # everything, as CI runs it: a few minutes
```

测试在 Linux、macOS 和 Windows 上运行。新来的？请看 [CONTRIBUTING.md](https://github.com/connabyss/trawl/blob/main/CONTRIBUTING.md) 和标有 **good first issue** 的 issue。

## 许可证

MIT。见 [LICENSE](https://github.com/connabyss/trawl/blob/main/LICENSE)。

<sub>阅读其他语言版本：[Tiếng Việt](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.vi.md) · [Español](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.es.md) · [简体中文](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.zh-CN.md) · [日本語](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.ja.md) · [Português (Brasil)](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.pt-BR.md) · [한국어](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.ko.md)</sub>
