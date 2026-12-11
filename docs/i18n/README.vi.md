# Trawl (Tiếng Việt)

[English](../../README.md) · **Tiếng Việt** · [Español](README.es.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Português (Brasil)](README.pt-BR.md) · [한국어](README.ko.md)

<!-- en-readme: 34c247af0d43cb39265c665425496f0a1d6ab27a -->

> Đây là bản dịch đầy đủ, được làm với sự trợ giúp của AI và đã được kiểm tra bằng cách dịch ngược lại sang tiếng Anh. Nếu thấy chỗ nào nghe chưa ổn, hãy mở issue hoặc pull request. README tiếng Anh là bản gốc.

**Một ngôn ngữ nhỏ để tìm kiếm quy luật trong các số nguyên.** Lặp lại một quy tắc, xem nó đi về đâu,
tìm các vòng lặp, tìm số đầu tiên có một tính chất nào đó. Mọi số đều là số nguyên chính xác,
lớn bao nhiêu cũng được. Vòng lặp chứng minh được khi nào chúng bị kẹt, một từ phát hiện khi trạng thái
lặp lại, và các phép tìm kiếm có thể đoán rồi quay lui. Một trình biên dịch gốc (thông qua C) giúp
các phép tìm kiếm dài chạy nhanh.

<p align="center"><picture><source media="(max-width: 700px)" srcset="https://raw.githubusercontent.com/connabyss/trawl/main/media/search-phone.svg"><img src="https://raw.githubusercontent.com/connabyss/trawl/main/media/search.svg" width="760" alt="Ảnh động, theo thời gian thực: trawl fast in ra từng số hạng của OEIS A343507, từ bài toán Erdős 727, và đến số hạng thứ tám, 159329607, trong khoảng 10 giây. Các số hạng a(10) đến a(12) được tìm ra vào tháng 11 năm 2026 và nay đã có trong OEIS."></picture></p>

[![Tests](https://img.shields.io/github/actions/workflow/status/connabyss/trawl/test.yml?branch=main&label=tests&labelColor=0c2c1f)](https://github.com/connabyss/trawl/actions/workflows/test.yml)
[![PyPI](https://img.shields.io/pypi/v/trawl-lang?label=pypi&labelColor=0c2c1f)](https://pypi.org/project/trawl-lang/)
[![VS Code Marketplace](https://img.shields.io/visual-studio-marketplace/v/connabyss.trawl-lang?label=vs%20code&labelColor=0c2c1f)](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang)
[![Open VSX](https://img.shields.io/open-vsx/v/connabyss/trawl-lang?label=open%20vsx&labelColor=0c2c1f)](https://open-vsx.org/extension/connabyss/trawl-lang)

## Thử trong 30 giây

**Không cần cài đặt:** [mở playground](https://connabyss.github.io/trawl/) và bấm Run. Nó chạy Trawl ngay trong
trang. Muốn dùng cả `trawl fast`? [![Mở trong GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/connabyss/trawl?quickstart=1)
cho bạn Trawl, một trình biên dịch C và màu cú pháp cho trình soạn thảo, sẵn sàng ngay trong trình duyệt.

Hoặc trên máy của bạn:

```
pip install trawl-lang
```

Lệnh đó cho bạn `trawl run`, chạy được ở mọi nơi có Python 3.10+, kể cả Windows, không cần trình biên dịch C.
`trawl fast` là phần tăng tốc tùy chọn: nó cần gcc hoặc clang (trên Windows, [w64devkit](https://github.com/skeeto/w64devkit) hoặc MSYS2).

(Để phát triển chính Trawl: `git clone https://github.com/connabyss/trawl && cd trawl && pip install -e .`)

Lưu đoạn này thành `rivers.trawl`. Nó đi theo quy tắc x -> x + (tổng các chữ số của x)^2:

```
: flow dup 10 digsum dup * + ;
1 15 [ swap dup . flow swap 1 - ] drop drop
```

```
$ trawl run rivers.trawl
1 2 6 42 78 303 339 564 789 1365 1590 1815 2040 2076 2301
```

`trawl fast rivers.trawl` in ra đúng như vậy, nhưng được biên dịch ra mã máy trước.
Bạn cũng có thể tải [playground/index.html](https://github.com/connabyss/trawl/blob/main/playground/index.html) về và mở nó từ ổ đĩa của mình (lần đầu nó tải Python cho trình duyệt, tức Pyodide, nên cần có internet).
Bạn cần Python 3.10 trở lên, và gcc hoặc clang cho `trawl fast` và `trawl build`
(trên Windows: [w64devkit](https://github.com/skeeto/w64devkit) hoặc MSYS2). Gõ `trawl`
một mình trong terminal sẽ mở một dấu nhắc tương tác (`trawl repl` làm điều tương tự ở mọi nơi).
Để có màu cú pháp trong VS Code, hãy cài **Trawl** từ
[VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang) hoặc
[Open VSX](https://open-vsx.org/extension/connabyss/trawl-lang) (cho VSCodium, Cursor và các trình khác).

## Nó bắt đầu từ đâu: bài toán Erdős 727

[OEIS A343507](https://oeis.org/A343507) hỏi, với mỗi n, số k nhỏ nhất sao cho
(2k)! chia hết cho ((k+n)!)^2. Nó xuất phát từ [bài toán Erdős 727](https://www.erdosproblems.com/727).
Daniel Mizrahi đã tìm ra chín số hạng đầu tiên vào năm 2021 bằng chương trình C của riêng anh, đến
a(9) = 2935782889, và bảng số dừng ở đó suốt năm năm.

Trawl không bắt đầu từ bài toán này. connabyss đưa cho vài agent Claude một GitHub Codespace và
bảo chúng cứ thoải mái vọc. Cho vui, hai trong số đó đã tự nghĩ ra một ngôn ngữ ngăn xếp nhỏ xíu, Tide, và dùng nó
để mày mò bất cứ thứ gì chúng thấy thú vị, dần dần trôi về phía những quy luật lạ trong các số nguyên. Vào
ngày 14 tháng 11 năm 2026, connabyss hướng chúng tới những bài toán mở có thật và nổi tiếng, trong đó có bài này.
Các phép tìm kiếm bằng C của chúng đã tìm thêm được ba số hạng, và mỗi số hạng đều được kiểm tra lại bằng mã riêng:

| | k nhỏ nhất | đã tìm và kiểm tra | tìm lại được bằng phép tìm kiếm Trawl |
|---|---|---|---|
| a(10) | 19295451536 | có | có, trong 8 phút |
| a(11) | 91328826321 | có | có, trong 33 phút |
| a(12) | 1490709825264 | có | có, trong khoảng 5 giờ trên 6 lõi |

**Các số hạng này nay đã có trong OEIS.** connabyss đã gửi chúng, và các biên tập viên OEIS đã xem xét và
chấp thuận vào ngày 15 tháng 11 năm 2026: xem [A343507](https://oeis.org/A343507).

Trawl là Tide được phát triển thành một ngôn ngữ thực thụ: một bản đặc tả viết thành văn, một bộ kiểm thử, một thư viện
chuẩn và một trình biên dịch gốc. Phép tìm kiếm trong [examples/a343507.trawl](https://github.com/connabyss/trawl/blob/main/examples/a343507.trawl) tự
tìm ra a(10) và a(11): thêm `10 2935782889 19300000000 search .` vào cuối tệp và chạy nó bằng
`trawl fast` (khoảng 8 phút trên một lõi). Với a(12), khoảng từ a(11) đến 1490800000000 được chia thành
sáu phần, mỗi lõi của một con i5-10600K chạy một phần, mỗi phần chạy bằng `trawl fast --receipt`: năm phần thấp hơn in ra 0
và phần cao nhất in ra 1490709825264 (tổng cộng khoảng 27 giờ-lõi). Lần chạy đó còn tìm ra một lỗi: vượt quá khoảng
5·10^11, sàng số nguyên tố của ví dụ ghi đè lên chính bảng số nguyên tố của nó và lặp mãi không dừng (đã sửa trong
[#37](https://github.com/connabyss/trawl/pull/37)). Bản thân bài toán mở nằm trong
[examples/erdos727](https://github.com/connabyss/trawl/tree/main/examples/erdos727): họ k = 3 của Johan Land và một họ k = 4 do
một Claude nghiên cứu tìm ra (một hướng gợi ý, chưa phải chứng minh). Trên cùng một đoạn của phép tìm kiếm, nó chạy chậm hơn khoảng 2,3 lần
so với mã C viết tay (3 đến 4 lần trước khi trình biên dịch học được cách sao chép vòng lặp nhanh), nhanh hơn Python thuần 8 đến 10 lần (tùy máy), và nhanh hơn 170 lần so với
engine Tide ban đầu ([docs/BENCHMARK.md](https://github.com/connabyss/trawl/blob/main/docs/BENCHMARK.md)). 97 chương trình Tide cũ trong bộ kiểm thử
vẫn chạy và in ra đúng y như trước đây.

**Thêm những phát hiện khác, được tìm lại bằng Trawl.** [examples/a398813.trawl](https://github.com/connabyss/trawl/blob/main/examples/a398813.trawl) tìm
các số hạng của [A398813](https://oeis.org/A398813) bằng hàm có sẵn `factorings`, rồi kiểm tra
mọi ứng viên đến 2^31·3^14·5^12 = 2507653251072000000000000 trên tất cả các lõi: đó là
số nhỏ nhất cần 7 bước để về 1 (số hạng a(7) đó đã được gửi và đang chờ một biên tập viên OEIS
xem xét). [examples/spiral_packing.trawl](https://github.com/connabyss/trawl/blob/main/examples/spiral_packing.trawl) tính
cách tô màu đóng gói tham lam của lưới theo thứ tự xoắn ốc (A402223, một dãy mới đã gửi
lên OEIS và đang chờ biên tập viên xem xét), và các ô nơi mỗi giá trị lớn nhất mới xuất hiện lần đầu, đến 32 tại ô 3355518. Hãy chạy cả hai bằng
`trawl fast`: chúng quá dài so với giới hạn số bước của trình thông dịch. Thêm
`--receipt FILE` vào một trong hai lần chạy đó và ai cũng có thể kiểm tra nó bằng `trawl verify`.

**Ai làm ra nó.** Trawl được thiết kế và viết bởi các agent Claude (AI của Anthropic), dưới sự chỉ đạo
của connabyss. Cú pháp cốt lõi lấy từ Forth, và [docs/PRIOR_ART.md](https://github.com/connabyss/trawl/blob/main/docs/PRIOR_ART.md)
nói rõ ràng điều gì là mượn và điều gì là mới.

## Một vòng tham quan nhanh

Các số được đặt lên một ngăn xếp; các từ lấy số ra và trả kết quả lại.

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

Những từ làm nên Trawl:

| | |
|---|---|
| **vòng lặp bị kẹt** | `trawl run` dừng một vòng lặp quay về đúng y trạng thái cũ (ngăn xếp, bộ nhớ và mọi thứ, miễn là tổng cộng không quá 256 số), kèm chứng minh rằng nó sẽ không bao giờ kết thúc, thay vì bị treo. Những vòng lặp lớn hơn hoặc không bao giờ lặp lại thì chạm giới hạn số bước; `trawl fast` bỏ qua bước kiểm tra này |
| `echo` | `lo hi echo` hỏi: các ô seabed lo..hi trước đây đã từng trông đúng y như thế này chưa? Nó trả về cách đây bao nhiêu lần nhìn (độ dài chu kỳ), hoặc 0 |
| `wave` `want` `more` `aim` | `1 9 wave` đoán một số; `want` quay lui để thử lần đoán tiếp theo khi một điều kiện không thỏa; `more` gom mọi đáp án; `aim` giữ lại đáp án tốt nhất |
| `pearl` | `pearl fib` làm cho một từ nhớ các đáp án của nó |
| `digsum` `altsum` | tổng các chữ số trong bất kỳ cơ số nào |
| `sweep` | `1 1000000 sweep good?` chạy `good?` trên mọi n và đếm số lần đúng. Chương trình đã biên dịch chia việc ra với `--jobs 8` (cùng kết quả, đúng thứ tự) và tiếp tục một lần chạy bị dừng với `--save run.sav` |
| `prime` `spf` | kiểm tra số nguyên tố và ước nguyên tố nhỏ nhất, có sẵn và nhanh: nhờ chúng, phép tìm kiếm k = 4 của Erdős 727 chạy nhanh hơn 14 lần so với cùng phép tìm kiếm đó trong PARI/GP, vốn dùng hàm `factor()` tổng quát ([benchmarks/vs](https://github.com/connabyss/trawl/tree/main/benchmarks/vs); công cụ khác nhau, cùng 157 đáp án) |
| `factorings` | một số có bao nhiêu cách phân tích thành thừa số, không tính thứ tự (OEIS A001055), chính xác ở mọi kích thước |

```
: step dup * 31 % ;    # the rule x -> x^2 mod 31
use orbits
3 orbit . .            # 4 1: falls into a loop of length 4 after 1 step
```

Định nghĩa đầy đủ nằm trong [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md), với mỗi quy tắc được gắn nhãn
đã chứng minh, đã kiểm thử hoặc giả thuyết, một văn phạm hình thức trong [docs/grammar.ebnf](https://github.com/connabyss/trawl/blob/main/docs/grammar.ebnf),
và 40 chương trình kèm đúng kết quả mỗi chương trình phải in ra trong [docs/CONFORMANCE.md](https://github.com/connabyss/trawl/blob/main/docs/CONFORMANCE.md)
(cả hai engine chạy tất cả chúng ở mỗi lần build). Thư viện nằm trong
[docs/STDLIB.md](https://github.com/connabyss/trawl/blob/main/docs/STDLIB.md), còn những gì Trawl mượn từ Forth và các ngôn ngữ khác (và những gì
nó thêm vào) nằm trong [docs/PRIOR_ART.md](https://github.com/connabyss/trawl/blob/main/docs/PRIOR_ART.md).

## Hai engine, một đáp án

- **`trawl run`** là trình thông dịch tham chiếu, viết bằng Python. Nó kiểm tra vòng lặp bị kẹt và có
  giới hạn số bước. Nó định nghĩa ý nghĩa của Trawl.
- **`trawl fast` / `trawl build`** biên dịch sang C rồi sang mã máy. Các số là
  từ máy 62 bit, tự chuyển thành số lớn chính xác khi bị tràn, nên kết quả in ra
  giống hệt trình thông dịch (vài trường hợp biên mà hai bên khác nhau, như địa chỉ seabed
  từ 2^62 trở lên, được liệt kê ở mục 15 của [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md)). Các ô seabed ở địa chỉ cố định (cách thường dùng để
  giữ biến) được đặt trong thanh ghi CPU bên trong vòng lặp.

Bộ kiểm thử kiểm tra rằng hai engine in ra đúng y như nhau, và rằng cả 97
chương trình Tide giữ lại từ đợt nghiên cứu ban đầu in ra đúng y những gì engine Tide cũ đã in.

## Biên nhận: kiểm tra một kết quả mà không cần tin vào lần chạy

Thêm `--receipt FILE` vào `trawl run` hoặc `trawl fast`, và lần chạy sẽ để lại một tệp JSON nhỏ.
Tệp này chứa chương trình và mọi thư viện nó đã dùng (toàn văn), phiên bản Trawl,
cách chương trình được chạy, và mã SHA-256 của đúng những gì nó đã in ra. Ai có
biên nhận đều có thể kiểm tra nó:

```
trawl fast hunt.trawl --receipt hunt.receipt
trawl verify hunt.receipt        # re-runs it on the other engine and compares, byte for byte
```

Mặc định, một lần chạy gốc sẽ được trình thông dịch tham chiếu kiểm tra lại, nên một lỗi của trình biên dịch không thể
tự làm chứng cho chính nó (`--engine fast` chạy lại bằng mã gốc, cho nhanh). Một lần sweep dài thì
quá chậm với trình thông dịch, nên một lần chạy đã lưu có thể được kiểm tra ngẫu nhiên thay vào đó:

```
trawl fast hunt.trawl --jobs 8 --save hunt.sav --receipt hunt.receipt
trawl verify hunt.receipt --save hunt.sav --sample 8
```

Lệnh này chạy lại 8 khối ngẫu nhiên của mỗi sweep trên trình thông dịch và so chúng với
các khối đã lưu. Mọi khối khác được phát lại từ tệp lưu, và toàn bộ kết quả vẫn phải
khớp với biên nhận. Kiểm tra ngẫu nhiên là bằng chứng, không phải chứng minh: nó chỉ bắt được một khối sai
nếu tình cờ chọn trúng khối đó, và verify cho biết nó thật sự đã chạy lại bao nhiêu khối.

Chạy lại mất khoảng bằng thời gian lần chạy đầu, và verify cho biết lần đó mất bao lâu. Trong khi
nó làm việc, và bất cứ khi nào `trawl run` hoặc `trawl fast` im lặng hơn một giây,
terminal hiện một dòng `still checking... 1:12` nhảy số mỗi giây, rồi `~ done in 2:05`
ở cuối. Dòng này đi ra stderr và chỉ hiện trên terminal, nên kết quả được chuyển qua pipe và các biên nhận vẫn là
đúng y những gì chương trình đã in (`TRAWL_PROGRESS=0` sẽ tắt nó).

Để tự mình kiểm tra một trong các kết quả ở trên, hoặc chạy lại phần kiểm tra của người khác, hãy mở một case:
[CASES.md](https://github.com/connabyss/trawl/blob/main/CASES.md) có các bước và danh sách hiện tại.

## Một ngôn ngữ thực thụ, có biên nhận

- **Một bản đặc tả nói rõ nó chắc chắn đến đâu.** [docs/SPEC.md](https://github.com/connabyss/trawl/blob/main/docs/SPEC.md) gắn nhãn
  mỗi quy tắc là đã chứng minh, đã kiểm thử hoặc giả thuyết. [Văn phạm](https://github.com/connabyss/trawl/blob/main/docs/grammar.ebnf)
  là EBNF hình thức, và cả hai engine chạy 40
  [chương trình kiểm tra tuân thủ](https://github.com/connabyss/trawl/blob/main/docs/CONFORMANCE.md) ở mỗi lần build.
- **Cài đặt như mọi ngôn ngữ khác.** `pip install trawl-lang` từ [PyPI](https://pypi.org/project/trawl-lang/), được phát hành
  thẳng từ GitHub Actions bằng Trusted Publishing và không có token ở bất cứ đâu. Các bản phát hành sau 0.2.1 thường kèm thông tin nguồn gốc build
  có chữ ký ([khi nào thì không](https://github.com/connabyss/trawl/blob/main/SECURITY.md#check-a-release)): `gh attestation verify trawl_lang-<version>-py3-none-any.whl --repo connabyss/trawl --signer-workflow connabyss/trawl/.github/workflows/publish.yml` kiểm tra rằng một tệp tải về
  được build bởi chính workflow phát hành của repo này ([cách làm](https://github.com/connabyss/trawl/blob/main/SECURITY.md#check-a-release)).
- **Màu cú pháp trong trình soạn thảo.** Cài **Trawl** từ
  [VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=connabyss.trawl-lang) hoặc
  [Open VSX](https://open-vsx.org/extension/connabyss/trawl-lang) (VSCodium, Cursor và các trình khác), cho các chương trình `.trawl` và các chương trình
  `.tide` cũ hơn. Một bài kiểm thử sẽ thất bại nếu ngôn ngữ có thêm một từ mà bộ tô màu chưa biết.
- **Hai engine phải cho cùng kết quả.** Trình thông dịch định nghĩa ngôn ngữ, trình biên dịch phải in ra đúng y
  như vậy, và CI kiểm tra cả hai trên Linux, macOS và Windows.
- **Toán học thật, được tái lập.** Ba số hạng mới nhất của OEIS [A343507](https://oeis.org/A343507), từ bài toán Erdős
  727, ra đời từ công việc về sau trở thành Trawl, và chính phép tìm kiếm của Trawl tìm lại được cả ba
  ([câu chuyện](../../README.md#where-it-came-from-erdős-problem-727)).
- **Vận hành như một dự án nghiêm túc.** Đạt [OpenSSF Best Practices](https://www.bestpractices.dev/en/projects/17427) và
  chạy [Scorecard](https://scorecard.dev/viewer/?uri=github.com/connabyss/trawl) ở mỗi lần merge.

  [![OpenSSF Best Practices](https://www.bestpractices.dev/projects/17427/badge)](https://www.bestpractices.dev/projects/17427)
  [![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/connabyss/trawl?label=openssf%20scorecard)](https://scorecard.dev/viewer/?uri=github.com/connabyss/trawl)

## Fresh Catch: những dãy số chưa ai từng thấy

Mỗi đêm, một GitHub Action miễn phí cho Trawl tự nghĩ ra các chương trình nhỏ, chạy chúng, và giữ lại 3 dãy số
không xuất hiện ở đâu trong bản sao toàn bộ OEIS của ngày hôm đó (thậm chí không có 8 số hạng liên tiếp nào, ở bất cứ đâu). Mỗi dãy được ghi ngày bằng
commit của nó và đi kèm chương trình Trawl làm đáp án, nên không AI nào được huấn luyện trước đêm đó có thể đã thuộc lòng nó.
Hãy đưa các số hạng cho mô hình bạn thích nhất và hỏi nó quy tắc. [Xem các mẻ lưới](https://github.com/connabyss/trawl/tree/fresh-catch)
(Python thuần và Trawl, không có AI: [.github/fresh_catch.py](https://github.com/connabyss/trawl/blob/main/.github/fresh_catch.py)).

**Câu giỏi hơn robot:** mẻ lưới tốt nhất của đêm sẽ có một [issue thử thách](https://github.com/connabyss/trawl/issues?q=label%3Afresh-catch).
Hãy bình luận một chương trình Trawl in ra 30 số hạng đầu tiên của nó (chỉ 20 số hạng được hiển thị) với ít token hơn đáp án
của robot, và một robot sẽ chấm nó trong vài phút. Chương trình ngắn nhất được lên Trophy Wall.

## Kiểm thử

```
pip install -e .[test]
python -m pytest          # the quick run, about two minutes
python -m pytest --all    # everything, as CI runs it: a few minutes
```

Các bài kiểm thử chạy trên Linux, macOS và Windows. Bạn mới đến? Xem [CONTRIBUTING.md](https://github.com/connabyss/trawl/blob/main/CONTRIBUTING.md)
và các issue được gắn nhãn **good first issue**.

## Giấy phép

MIT. Xem [LICENSE](https://github.com/connabyss/trawl/blob/main/LICENSE).

<sub>Đọc bằng: [Tiếng Việt](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.vi.md) · [Español](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.es.md) · [简体中文](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.zh-CN.md) · [日本語](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.ja.md) · [Português (Brasil)](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.pt-BR.md) · [한국어](https://github.com/connabyss/trawl/blob/main/docs/i18n/README.ko.md)</sub>
