"""文獻雷達：讀 field.ini 的領域描述，從 OpenAlex 的資料挑出最近的論文，寫一份簡報到 outputs/literature-radar/。

只用 Python 標準函式庫。預設讀 data/ 裡最新存好的資料（不用網路）：有 data/live-日期.json 就用最新的那一份
（你的領域），沒有才用課程範例 data/openalex-sample.json。加 --live 才連 OpenAlex，查到的結果會存成
data/live-今天.json，下次不連網路也讀得到；連不上就改用存好的資料。連 OpenAlex 不用 key、不用 email，也不要去申請。
"""
from __future__ import annotations

import argparse
import configparser
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
DEFAULT_FIELD = HERE / "field.ini"
DATA = HERE / "data"
DEFAULT_SAMPLE = DATA / "openalex-sample.json"
LIVE_FILE = re.compile(r"^live-(\d{4}-\d{2}-\d{2})\.json$")
DEFAULT_OUT = REPO / "outputs" / "literature-radar"
API = "https://api.openalex.org/works"
FIELDS = "id,doi,title,publication_date,authorships,primary_location,abstract_inverted_index,cited_by_count,open_access,language"
ABSTRACT_CHARS = 300


def load_field(path: Path) -> dict:
    """讀領域描述：name、keywords（逗號分開）、since（YYYY-MM-DD）、max_papers。"""
    cp = configparser.ConfigParser()
    with open(path, encoding="utf-8") as f:
        cp.read_file(f)
    sec = cp["field"]
    keywords = [k.strip() for k in sec.get("keywords", "").split(",") if k.strip()]
    if not keywords:
        raise ValueError(f"{path}：keywords 至少要有一個關鍵字")
    return {
        "name": sec.get("name", "").strip() or "我的領域",
        "keywords": keywords,
        "since": dt.date.fromisoformat(sec.get("since", "2026-01-01").strip()),
        "max_papers": sec.getint("max_papers", 10),
    }


def rebuild_abstract(index: dict | None) -> str:
    """OpenAlex 把摘要存成「字 → 位置」的索引（abstract_inverted_index）。把字放回原本的順序，接成一段文字。"""
    # 還沒寫：先一律回傳空字串，所以簡報裡每一篇都寫「這篇沒有摘要」。
    # 練習：請 Claude Code 把這個函式寫完，讓 test_radar.py 全部通過。
    return ""


def matches(work: dict, keywords: list[str]) -> bool:
    """標題或摘要裡每一個關鍵字都出現（不分大小寫，從字首比對：agent 算到 agents、agentic，不算 reagent）。"""
    text = f"{work.get('title') or ''} {rebuild_abstract(work.get('abstract_inverted_index'))}"
    return all(re.search(r"\b" + re.escape(k), text, re.IGNORECASE) for k in keywords)


def select_papers(works: list[dict], field: dict, today: dt.date) -> list[dict]:
    """留下 since 到 today 之間、符合關鍵字的論文；新的在前，同一天的被引用多的在前；最多 max_papers 篇。"""
    picked = []
    for w in works:
        try:
            published = dt.date.fromisoformat(w.get("publication_date") or "")
        except ValueError:
            continue
        if field["since"] <= published <= today and matches(w, field["keywords"]):
            picked.append(w)
    picked.sort(key=lambda w: (w["publication_date"], w.get("cited_by_count") or 0), reverse=True)
    return picked[: field["max_papers"]]


def build_live_url(field: dict, today: dt.date) -> str:
    """OpenAlex 的查詢網址。沒有 api_key，沒有 mailto：不用 key，也不送 email。"""
    search = " ".join(f'"{k}"' if " " in k else k for k in field["keywords"])
    filters = ",".join([
        f"title_and_abstract.search:{search}",
        f"from_publication_date:{field['since'].isoformat()}",
        f"to_publication_date:{today.isoformat()}",
        "type:article",
        "has_abstract:true",
    ])
    query = {"filter": filters, "sort": "publication_date:desc", "per-page": "25", "select": FIELDS}
    return f"{API}?{urllib.parse.urlencode(query)}"


def fetch_live(field: dict, today: dt.date, timeout: float = 20) -> list[dict]:
    """向 OpenAlex 要一頁結果（一次請求）。回應裡如果建議用 email 申請 key，不理它。"""
    req = urllib.request.Request(build_live_url(field, today), headers={"User-Agent": "workshop-literature-radar/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.load(resp)
    return data.get("results") or []


def load_sample(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["results"]


def newest_saved(data_dir: Path) -> Path:
    """data/ 裡最新的 live-YYYY-MM-DD.json（你為自己的領域存的資料）；一份都沒有，就用課程範例。"""
    saved = sorted(p for p in data_dir.glob("live-*.json") if LIVE_FILE.match(p.name))
    return saved[-1] if saved else data_dir / DEFAULT_SAMPLE.name


def save_live(works: list[dict], data_dir: Path, today: dt.date) -> Path:
    """把 --live 查到的結果存成 data/live-今天.json，格式和 openalex-sample.json 一樣。"""
    data_dir.mkdir(parents=True, exist_ok=True)
    path = data_dir / f"live-{today.isoformat()}.json"
    path.write_text(json.dumps({"results": works}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


def saved_note(path: Path) -> str:
    m = LIVE_FILE.match(path.name)
    if m:
        return f"存好的 OpenAlex 資料（{path.name}，{m.group(1)} 存的）"
    return f"存好的 OpenAlex 資料（{path.name}，課程範例，2026-11-28 下載）"


def _authors(work: dict) -> str:
    names = [((a.get("author") or {}).get("display_name") or "") for a in work.get("authorships") or []]
    names = [n for n in names if n]
    if not names:
        return "（沒有作者資料）"
    return "、".join(names[:3]) + ("等" if len(names) > 3 else "")


def write_brief(field: dict, papers: list[dict], source_note: str, out_dir: Path, today: dt.date) -> Path:
    """把挑出來的論文寫成一份 Markdown 簡報，回傳檔案路徑。"""
    lines = [
        f"# 文獻雷達：{field['name']}",
        "",
        f"- 日期：{today.isoformat()}",
        f"- 資料：{source_note}",
        f"- 條件：{field['since'].isoformat()} 以後，標題或摘要同時有「{'、'.join(field['keywords'])}」",
        "",
        f"## 本期 {len(papers)} 篇",
        "",
    ]
    if not papers:
        lines += ["沒有符合條件的論文。可以放寬 field.ini 的 keywords 或 since。", ""]
    for i, w in enumerate(papers, 1):
        loc = w.get("primary_location") or {}
        venue = ((loc.get("source") or {}).get("display_name")) or "（沒有來源資料）"
        link = w.get("doi") or loc.get("landing_page_url") or w.get("id") or ""
        abstract = rebuild_abstract(w.get("abstract_inverted_index"))
        if len(abstract) > ABSTRACT_CHARS:
            abstract = abstract[:ABSTRACT_CHARS].rstrip() + "…"
        lines += [
            f"### {i}. {w.get('title') or '（沒有標題）'}",
            "",
            f"- 作者：{_authors(w)}",
            f"- 來源：{venue}，{w.get('publication_date')}，被引用 {w.get('cited_by_count') or 0} 次",
            f"- 連結：{link}",
            f"- 摘要：{abstract or '（這篇沒有摘要）'}",
            "",
        ]
    lines += ["---", "", "資料來自 OpenAlex（https://openalex.org），CC0。"]
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"brief-{today.isoformat()}.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="文獻雷達：寫一份最近論文的簡報")
    p.add_argument("--field", type=Path, default=DEFAULT_FIELD, help="領域描述檔（預設 field.ini）")
    p.add_argument("--sample", type=Path, default=None, help="指定一份存好的資料（預設：data/ 裡最新的 live-日期.json，沒有就用課程範例）")
    p.add_argument("--data", type=Path, default=DATA, help="存好的資料放在哪個資料夾（預設 data/）")
    p.add_argument("--out", type=Path, default=DEFAULT_OUT, help="簡報寫到哪個資料夾")
    p.add_argument("--live", action="store_true", help="連 OpenAlex 拿最新資料；連不上就用存好的資料")
    p.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today(), help="當作今天的日期（YYYY-MM-DD）")
    args = p.parse_args(argv)

    field = load_field(args.field)
    works, source_note = None, ""
    if args.live:
        try:
            works = fetch_live(field, args.today)
            source_note = f"OpenAlex 即時查詢（{args.today.isoformat()}）"
            saved = save_live(works, args.data, args.today)
            print(f"查到的資料存好了：{saved}（下次不連網路也讀得到）")
        except (urllib.error.URLError, OSError, ValueError) as e:
            print(f"連不上 OpenAlex（{e}），改用存好的資料。", file=sys.stderr)
    sample = None
    if works is None:
        sample = args.sample or newest_saved(args.data)
        works = load_sample(sample)
        source_note = saved_note(sample)

    papers = select_papers(works, field, args.today)
    path = write_brief(field, papers, source_note, args.out, args.today)
    print(f"簡報寫好了：{path}（{len(papers)} 篇，資料來源：{source_note}）")
    if not papers and sample is not None and not LIVE_FILE.match(sample.name):
        print("0 篇：存好的只有課程範例的資料，不是你的領域。先存一份你領域的資料：加 --live 跑一次，"
              "或請 Claude 用 OpenAlex connector 存成 data/live-今天的日期.json。", file=sys.stderr)
    return 0


if __name__ == "__main__":
    # Windows 上舊版 Python 不一定用 UTF-8 印中文，這兩行讓 Claude Code 讀得懂。
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
