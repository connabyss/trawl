# Trawl（日本語）

[English](../../README.md) · [Tiếng Việt](README.vi.md) · [Español](README.es.md) · [简体中文](README.zh-CN.md) · **日本語** · [Português (Brasil)](README.pt-BR.md) · [한국어](README.ko.md)

<!-- en-readme: 34c247af0d43cb39265c665425496f0a1d6ab27a -->

> これは AI の助けを借りて作った完全な翻訳で、英語に訳し戻して確認しています。おかしなところがあれば、issue か pull request で教えてください。原文は英語の README です。

**整数の中にパターンを探すための小さな言語。** ルールを繰り返し当てはめ、どこへ向かうかを見て、ループを見つけ、ある性質を持つ最初の数を探します。数はすべて、どんな大きさでも正確な整数です。ループは行き詰まったときにそれを証明し、ひとつのワードで状態の繰り返しを検出でき、探索は推測して巻き戻せます。ネイティブコンパイラ（C 経由）のおかげで、長い探索も速く走ります。

<p align="center"><picture><source media="(max-width: 700px)" srcset="https://raw.githubusercontent.com/connabyss/trawl/main/media/search-phone.svg"><img src="https://raw.githubusercontent.com/connabyss/trawl/main/media/search.svg" width="760" alt="実時間のアニメーション：trawl fast が Erdős の問題 727 に由来する OEIS A343507 の項をひとつずつ出力し、約 10 秒で 8 番目の項 159329607 に到達します。a(10) から a(12) は 2026 年 11 月に見つかり、現在は OEIS に載っています。"></picture></p>

[![Tests](https://img.shields.io/github/actions/workflow/status/connabyss/trawl/test.yml?branch=main&label=tests&labelColor=0c2c1f)](https://github.com/connabyss/trawl/actions/workflows/test.yml)
[![PyPI](https://img.shields.io/pypi/v/trawl-lang?label=pypi&labelColor=0c2c1f)](https://pypi.org/project/trawl-lang/)
[![VS Code Marketplace](https://img.shields.io/visual-studio-marketplace/v/connabyss.trawl-lang?label=vs%20code&labelColor=0c2c1f)](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang)
[![Open VSX](https://img.shields.io/open-vsx/v/connabyss/trawl-lang?label=open%20vsx&labelColor=0c2c1f)](https://open-vsx.org/extension/connabyss/trawl-lang)

## 30 秒で試す

**インストール不要**：[playground を開いて](https://connabyss.github.io/trawl/) Run を押してください。ページの中でそのまま Trawl が動きます。`trawl fast` も使いたいですか？ [![GitHub Codespaces で開く](https://github.com/codespaces/badge.svg)](https://codespaces.new/connabyss/trawl?quickstart=1) なら、Trawl、C コンパイラ、エディタの色分けがブラウザの中ですぐ使える状態で手に入ります。

自分のマシンで使うなら：

```
pip install trawl-lang
```

これで `trawl run` が使えるようになります。Python 3.10+ が動く場所ならどこでも、Windows でも、C コンパイラなしで動きます。`trawl fast` はオプションの高速化で、gcc か clang が必要です（Windows では [w64devkit](https://github.com/skeeto/w64devkit) か MSYS2）。

（Trawl 自体の開発をするなら：`git clone https://github.com/connabyss/trawl && cd trawl && pip install -e .`）

次の内容を `rivers.trawl` として保存してください。ルール x -> x + (x の各桁の和)^2 をたどります：

```
: flow dup 10 digsum dup * + ;
1 15 [ swap dup . flow swap 1 - ] drop drop
```

```
$ trawl run rivers.trawl
1 2 6 42 78 303 339 564 789 1365 1590 1815 2040 2076 2301
```

`trawl fast rivers.trawl` も同じものを出力しますが、先に機械語へコンパイルします。[playground/index.html](https://github.com/connabyss/trawl/blob/main/playground/index.html) をダウンロードして自分のディスクから開くこともできます（初回はブラウザ用の Python である Pyodide を取得するので、インターネット接続が必要です）。Python 3.10 以降が必要で、`trawl fast` と `trawl build` には gcc か clang も必要です（Windows では [w64devkit](https://github.com/skeeto/w64devkit) か MSYS2）。ターミナルで `trawl` だけを入力すると対話型のプロンプトが開きます（`trawl repl` ならどこでも同じことができます）。VS Code で色分けしたい場合は、[VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang) か [Open VSX](https://open-vsx.org/extension/connabyss/trawl-lang)（VSCodium、Cursor など向け）から **Trawl** をインストールしてください。

## 生まれたきっかけ：Erdős の問題 727

[OEIS A343507](https://oeis.org/A343507) は、各 n について ((k+n)!)^2 が (2k)! を割り切るような最小の k を求める数列です。[Erdős の問題 727](https://www.erdosproblems.com/727) に由来します。Daniel Mizrahi が 2021 年に自作の C プログラムで最初の 9 項、a(9) = 2935782889 までを見つけ、その表は 5 年間そこで止まっていました。

Trawl はこの問題から始まったわけではありません。connabyss は何体かの Claude エージェントに GitHub Codespace を渡し、好きにやっていいと伝えました。遊びで、そのうちの 2 体が小さなスタック言語 Tide を作り、それを使って興味のあることをいろいろ調べているうちに、整数の中の奇妙なパターンへと関心が移っていきました。2026 年 11 月 14 日、connabyss は彼らを実際の有名な未解決問題に向かわせ、この問題もその中にありました。彼らの C による探索でさらに 3 項が見つかり、それぞれ別のコードで改めて確認されました：

| | 最小の k | 発見と確認 | Trawl の探索での再現 |
|---|---|---|---|
| a(10) | 19295451536 | 済 | 済、8 分 |
| a(11) | 91328826321 | 済 | 済、33 分 |
| a(12) | 1490709825264 | 済 | 済、6 コアで約 5 時間 |

**これらの項は現在 OEIS に載っています。** connabyss が投稿し、OEIS の編集者が 2026 年 11 月 15 日に審査して承認しました：[A343507](https://oeis.org/A343507) を見てください。

Trawl は、Tide が本物の言語に育ったものです。書かれた仕様、テストスイート、標準ライブラリ、ネイティブコンパイラがあります。[examples/a343507.trawl](https://github.com/connabyss/trawl/blob/main/examples/a343507.trawl) の探索は、それだけで a(10) と a(11) を見つけます。末尾に `10 2935782889 19300000000 search .` を加え、`trawl fast` で実行してください（1 コアで約 8 分）。a(12) では、a(11) から 1490800000000 までの範囲を 6 つに分け、i5-10600K の 1 コアに 1 つずつ割り当てて、それぞれ `trawl fast --receipt` で実行しました。下の 5 つは 0 を出力し、いちばん上の 1 つが 1490709825264 を出力しました（合計で約 27 コア時間）。この実行ではバグも見つかりました。約 5·10^11 を超えると、例題の素数のふるいが自分の素数表を上書きして無限ループに陥っていたのです（[#37](https://github.com/connabyss/trawl/pull/37) で修正済み）。未解決問題そのものは [examples/erdos727](https://github.com/connabyss/trawl/tree/main/examples/erdos727) にあります。Johan Land の k = 3 の族と、研究用の Claude が見つけた k = 4 の族です（手がかりであって、証明ではありません）。探索の同じ区間では、手書きの C より約 2.3 倍遅く（コンパイラがループの高速なコピーを覚える前は 3〜4 倍）、素の Python より 8〜10 倍速く（マシンによって変わります）、元の Tide エンジンより 170 倍速く動きます（[docs/BENCHMARK.md](https://github.com/connabyss/trawl/blob/main/docs/BENCHMARK.md)）。テストスイートにある 97 個の古い Tide プログラムは今でも動き、以前とまったく同じものを出力します。

**ほかの発見も Trawl で再現。** [examples/a398813.trawl](https://github.com/connabyss/trawl/blob/main/examples/a398813.trawl) は組み込みの `factorings` を使って [A398813](https://oeis.org/A398813) の項を見つけ、そのあと 2^31·3^14·5^12 = 2507653251072000000000000 までのすべての候補を全コアで確認します。それは 1 に到達するのに 7 ステップかかる最小の数です（この a(7) は投稿済みで、OEIS の編集者による審査待ちです）。[examples/spiral_packing.trawl](https://github.com/connabyss/trawl/blob/main/examples/spiral_packing.trawl) は、らせん順に並べた格子の貪欲なパッキング彩色（A402223、OEIS に投稿済みで編集者の審査待ちの新しい数列）と、新しい最大値が初めて現れるマスを、マス 3355518 での 32 まで計算します。どちらも `trawl fast` で実行してください。インタプリタのステップ制限には長すぎます。どちらの実行にも `--receipt FILE` を付ければ、誰でも `trawl verify` で確認できます。

**誰が作ったか。** Trawl は connabyss の指揮のもと、Claude エージェント（Anthropic の AI）が設計し、書きました。中心となる構文は Forth から来ており、[docs/PRIOR_ART.md](https://github.com/connabyss/trawl/blob/main/docs/PRIOR_ART.md) に何を借りて何が新しいのかをはっきり書いています。

## ざっと見てみる

数はスタックに積まれ、ワードはそこから取り出して結果を戻します。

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

Trawl を Trawl たらしめているワード：

| | |
|---|---|
| **行き詰まったループ** | `trawl run` は、まったく同じ状態（スタックもメモリも全部含めて、その合計が 256 個の数以下である間）に戻ってきたループを、固まってしまう代わりに、決して終わらないという証明付きで止めます。もっと大きいループや決して繰り返さないループは、代わりにステップ制限に引っかかります。`trawl fast` はこのチェックを省きます |
| `echo` | `lo hi echo` は「seabed のセル lo..hi は、以前にもこれとまったく同じ見た目だったか？」と問います。何回前に見たときか（ループの長さ）か、0 を返します |
| `wave` `want` `more` `aim` | `1 9 wave` は数を推測します。`want` は条件が満たされないときに巻き戻して次の候補を試します。`more` はすべての答えを集め、`aim` は最良のものを残します |
| `pearl` | `pearl fib` はワードに自分の答えを覚えさせます |
| `digsum` `altsum` | 任意の基数での各桁の和 |
| `sweep` | `1 1000000 sweep good?` はすべての n で `good?` を実行し、当たりの数を数えます。ビルドしたプログラムは `--jobs 8` で仕事を分担し（出力は同じで、順番どおり）、`--save run.sav` で止まった実行を再開できます |
| `prime` `spf` | 素数判定と最小の素因数。組み込みで高速です。これらを使うと、Erdős 727 の k = 4 の探索は、汎用の `factor()` を使う PARI/GP での同じ探索より 14 倍速く走ります（[benchmarks/vs](https://github.com/connabyss/trawl/tree/main/benchmarks/vs)。ツールは違っても、答えは同じ 157 個） |
| `factorings` | ある数を、順序を区別せずに何通りに因数分解できるか（OEIS A001055）。どんな大きさでも正確 |

```
: step dup * 31 % ;    # the rule x -> x^2 mod 31
use orbits
3 orbit . .            # 4 1: falls into a loop of length 4 after 1 step
```

完全な定義は [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md) にあり、すべての規則に「証明済み」「テスト済み」「予想」のタグが付いています。形式文法は [docs/grammar.ebnf](https://github.com/connabyss/trawl/blob/main/docs/grammar.ebnf) に、40 個のプログラムとそれぞれが出力すべき正確な出力は [docs/CONFORMANCE.md](https://github.com/connabyss/trawl/blob/main/docs/CONFORMANCE.md) にあります（ビルドのたびに両方のエンジンがすべてを実行します）。ライブラリは [docs/STDLIB.md](https://github.com/connabyss/trawl/blob/main/docs/STDLIB.md) に、Trawl が Forth などから借りたもの（と、付け加えたもの）は [docs/PRIOR_ART.md](https://github.com/connabyss/trawl/blob/main/docs/PRIOR_ART.md) にあります。

## 2 つのエンジン、1 つの答え

- **`trawl run`** は Python で書かれたリファレンスインタプリタです。行き詰まったループをチェックし、ステップ制限があります。Trawl の意味を定めるのはこちらです。
- **`trawl fast` / `trawl build`** は C に、そして機械語にコンパイルします。数は 62 ビットのマシンワードで、オーバーフローすると正確な多倍長整数に変わるので、出力はインタプリタと同じです（2^62 以上の seabed アドレスなど、両者が異なる数少ない境界ケースは [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md) の 15 節に挙げてあります）。固定アドレスの seabed セル（変数を置くよくあるやり方）は、ループの中では CPU レジスタに置かれます。

テストスイートは、2 つのエンジンがまったく同じものを出力すること、そして最初の研究から残してある 97 個すべての Tide プログラムが古い Tide エンジンの出力とまったく同じものを出力することを確認します。

## レシート：実行を信用しなくても結果を確認できる

`trawl run` か `trawl fast` に `--receipt FILE` を付けると、実行後に小さな JSON ファイルが残ります。そこには、プログラムと使ったすべてのライブラリ（全文）、Trawl のバージョン、プログラムの実行方法、そして出力内容そのものの SHA-256 が入っています。レシートを持っている人なら誰でも確認できます：

```
trawl fast hunt.trawl --receipt hunt.receipt
trawl verify hunt.receipt        # re-runs it on the other engine and compares, byte for byte
```

ネイティブの実行は、デフォルトでリファレンスインタプリタが確認し直すので、コンパイラのバグが自分で自分を保証することはできません（`--engine fast` を付けると、速さを優先してネイティブで再実行します）。長い sweep はインタプリタには遅すぎるので、保存した実行を抜き取りで確認できます：

```
trawl fast hunt.trawl --jobs 8 --save hunt.sav --receipt hunt.receipt
trawl verify hunt.receipt --save hunt.sav --sample 8
```

これは各 sweep からランダムに 8 ブロックをインタプリタで再実行し、保存されたものと照らし合わせます。それ以外のブロックはすべて保存ファイルから再生され、出力全体はやはりレシートと一致しなければなりません。抜き取り確認は証拠であって証明ではありません。間違ったブロックを見つけられるのは、たまたまそれを選んだときだけです。verify は実際にいくつのブロックを再実行したかを教えてくれます。

再実行には最初の実行とほぼ同じ時間がかかり、verify はそれがどれくらいだったかを表示します。作業中や、`trawl run` や `trawl fast` が 1 秒以上何も出力しないときには、ターミナルに 1 秒ごとに進む `still checking... 1:12` という行が表示され、最後に `~ done in 2:05` が出ます。この行は stderr に、しかもターミナルにだけ出るので、パイプした出力やレシートはプログラムが出力したものそのままです（`TRAWL_PROGRESS=0` で消せます）。

上の結果のどれかを自分で確認したいときや、ほかの人の確認をやり直したいときは、case を開いてください。[CASES.md](https://github.com/connabyss/trawl/blob/main/CASES.md) に手順とこれまでの一覧があります。

## レシート付きの、本物の言語

- **どれだけ確かかを自分で語る仕様。** [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md) はすべての規則に「証明済み」「テスト済み」「予想」のタグを付けています。[文法](https://github.com/connabyss/trawl/blob/main/docs/grammar.ebnf)は形式的な EBNF で、ビルドのたびに両方のエンジンが 40 個の[適合性テストプログラム](https://github.com/connabyss/trawl/blob/main/docs/CONFORMANCE.md)を実行します。
- **ほかの言語と同じようにインストール。** [PyPI](https://pypi.org/project/trawl-lang/) から `pip install trawl-lang`。GitHub Actions から Trusted Publishing で直接公開されていて、トークンはどこにもありません。0.2.1 より後のリリースには、通常は署名付きのビルド来歴が付いています（[付かない場合](https://github.com/connabyss/trawl/blob/main/SECURITY.md#check-a-release)）。`gh attestation verify trawl_lang-<version>-py3-none-any.whl --repo connabyss/trawl --signer-workflow connabyss/trawl/.github/workflows/publish.yml` で、ダウンロードしたものがこのリポジトリ自身の公開 workflow でビルドされたかを確認できます（[やり方](https://github.com/connabyss/trawl/blob/main/SECURITY.md#check-a-release)）。
- **エディタの色分け。** [VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang) か [Open VSX](https://open-vsx.org/extension/connabyss/trawl-lang)（VSCodium、Cursor など）から **Trawl** をインストールすると、`.trawl` と古い `.tide` のプログラムが色分けされます。言語に色分けが知らないワードが加わると、テストが失敗します。
- **一致しなければならない 2 つのエンジン。** インタプリタが言語を定め、コンパイラはまったく同じものを出力しなければなりません。CI は Linux、macOS、Windows で両方を確認します。
- **本物の数学を再現。** Erdős の問題 727 に由来する OEIS [A343507](https://oeis.org/A343507) の最新の 3 項は、のちに Trawl になった取り組みから生まれ、Trawl 自身の探索がその 3 項すべてをもう一度見つけます（[いきさつ](../../README.md#where-it-came-from-erdős-problem-727)）。
- **真剣なプロジェクトとして運営。** [OpenSSF Best Practices](https://www.bestpractices.dev/en/projects/17427) を満たしており、マージのたびに [Scorecard](https://scorecard.dev/viewer/?uri=github.com/connabyss/trawl) を実行しています。

  [![OpenSSF Best Practices](https://www.bestpractices.dev/projects/17427/badge)](https://www.bestpractices.dev/projects/17427)
  [![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/connabyss/trawl?label=openssf%20scorecard)](https://scorecard.dev/viewer/?uri=github.com/connabyss/trawl)

## Fresh Catch：誰も見たことのない数列

毎晩、無料の GitHub Action が Trawl に小さなプログラムを作らせて実行し、その日の OEIS 全体のコピーのどこにも現れない数列を 3 つ残します（どこにも 8 項続けて現れることすらないもの）。それぞれの数列は commit によって日付が記録され、答えとなる Trawl プログラムが付いているので、その夜より前に学習した AI がそれを覚えていることはありえません。お気に入りのモデルに項を渡して、ルールを当てさせてみてください。[釣果を見る](https://github.com/connabyss/trawl/tree/fresh-catch)（素の Python と Trawl だけで、AI は使っていません：[.github/fresh_catch.py](https://github.com/connabyss/trawl/blob/main/.github/fresh_catch.py)）。

**ロボットより上手に釣ろう**：その夜いちばんの釣果には[チャレンジ issue](https://github.com/connabyss/trawl/issues?q=label%3Afresh-catch) が立ちます。最初の 30 項（公開されるのは 20 項だけ）を出力する Trawl プログラムを、ロボットの答えより少ないトークンでコメントすれば、数分以内にロボットが判定します。いちばん短いものが Trophy Wall に載ります。

## テスト

```
pip install -e .[test]
python -m pytest          # the quick run, about two minutes
python -m pytest --all    # everything, as CI runs it: a few minutes
```

テストは Linux、macOS、Windows で実行されます。初めての方は [CONTRIBUTING.md](https://github.com/connabyss/trawl/blob/main/CONTRIBUTING.md) と、**good first issue** の付いた issue を見てください。

## ライセンス

MIT。[LICENSE](https://github.com/connabyss/trawl/blob/main/LICENSE) を見てください。

<sub>ほかの言語で読む：[Tiếng Việt](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.vi.md) · [Español](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.es.md) · [简体中文](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.zh-CN.md) · [日本語](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.ja.md) · [Português (Brasil)](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.pt-BR.md) · [한국어](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.ko.md)</sub>
