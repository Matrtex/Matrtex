"""刷新个人主页统计卡；不需要令牌或 GitHub Actions。"""

from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET


BASE = "https://github-readme-stats.vercel.app/api"
ASSETS = Path(__file__).resolve().parents[1] / "assets"
SVG = "{http://www.w3.org/2000/svg}"
CARDS = {
    "github-stats.svg": (
        "?username=Matrtex&show_icons=true&theme=default&include_all_commits=true&count_private=true",
        ("Null's GitHub Stats", "Total Stars Earned:", "Total Commits:"),
    ),
    "top-langs.svg": (
        "/top-langs/?username=Matrtex&theme=default&layout=compact&langs_count=8",
        ("Most Used Languages", "%"),
    ),
}


def main():
    # 图源也可能用 HTTP 200 返回错误卡；两张均有实际统计内容才替换旧图。
    cards = {}
    for filename, (query, labels) in CARDS.items():
        with urlopen(BASE + query, timeout=30) as response:
            if response.headers.get_content_type() != "image/svg+xml":
                raise ValueError(f"{filename}: 图源没有返回 SVG")
            source = response.read().decode("utf-8")
        root = ET.fromstring(source)
        text = " ".join("".join(node.itertext()) for node in root.iter(SVG + "text"))
        if root.tag != SVG + "svg" or not all(label in text for label in labels):
            raise ValueError(f"{filename}: 缺少预期的统计内容")
        cards[filename] = "\n".join(line.rstrip() for line in source.strip().splitlines()) + "\n"

    ASSETS.mkdir(exist_ok=True)
    for filename, content in cards.items():
        (ASSETS / filename).write_bytes(content.encode("utf-8"))


if __name__ == "__main__":
    main()
