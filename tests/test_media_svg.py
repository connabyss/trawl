"""The README's search clip stays readable on a phone (CH 12-11: "no one should have to squint")."""
import re
import subprocess
import sys
from pathlib import Path

MEDIA = Path(__file__).resolve().parent.parent / "media"


def test_the_phone_clip_shows_text_at_12_px_or_more(tmp_path):
    # README shows the clip about 358 px wide on a phone; the 860-wide clip drew its 14 px text under 6 px there.
    out = tmp_path / "search-phone.svg"
    subprocess.run([sys.executable, str(MEDIA / "make_search_svg.py"), str(out), "--phone"], check=True,
                   capture_output=True)
    svg = out.read_text(encoding="utf-8")
    width = float(re.search(r'viewBox="0 0 ([\d.]+)', svg).group(1))
    assert 14 * 358 / width >= 12, f"14 px text shows at {14 * 358 / width:.1f} px"
    for line in re.findall(r'<text x="18"[^>]*xml:space="preserve">(.*?)<animate', svg):
        plain = re.sub(r"<[^>]+>", "", line).replace("&quot;", '"').replace("&#x27;", "'").replace("&amp;", "&")
        assert len(plain) <= 44, f"line too long for a phone: {plain!r}"
    # the committed clip is the generator's output (a Windows checkout may use CRLF line ends)
    assert svg == (MEDIA / "search-phone.svg").read_text(encoding="utf-8").replace("\r\n", "\n")
