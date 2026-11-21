"""EDGAR 下载：自定义 UA、限速、本地缓存。

- Archives 下的申报文件不可变，永久缓存；submissions JSON 会随新申报更新，按 max_age 过期重拉。
- 接收时间以申报头部的 ACCEPTANCE-DATETIME（美东时间）为准。submissions JSON 的
  acceptanceDateTime 虽带 "Z"，实测比真 UTC 多一个时差（夏令时 +4h、冬令时 +5h），
  证据见 HANDOFF 第 3 节；pit.check_acceptance 用申报日规则对每份申报做断言。
"""
import hashlib
import json
import re
import ssl
import time
import urllib.error
import urllib.request
from datetime import datetime

from .config import DATA, sec_user_agent
from .pit import ET

try:  # python.org 版 Python 不带系统根证书
    import certifi
    _SSL = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    _SSL = ssl.create_default_context()

CACHE = DATA / "edgar_cache"
MIN_INTERVAL = 0.15  # 秒；SEC 上限是每秒 10 次
SUBMISSIONS_MAX_AGE = 86400  # 秒
_last = 0.0


def fetch(url: str, max_age: float | None = None) -> bytes:
    """带缓存的 GET。max_age 为 None 表示永久缓存（只用于不可变的 Archives 文件）。"""
    global _last
    CACHE.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(url.encode()).hexdigest()
    path = CACHE / key
    if path.exists() and (max_age is None or time.time() - path.stat().st_mtime < max_age):
        return path.read_bytes()
    wait = MIN_INTERVAL - (time.time() - _last)
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": sec_user_agent()})
    for attempt in range(4):        # SEC 偶发 5xx 和超时：退避重试；4xx 不重试
        try:
            with urllib.request.urlopen(req, timeout=60, context=_SSL) as r:
                body = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code < 500 or attempt == 3:
                raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == 3:
                raise
        time.sleep(5 * (attempt + 1))
    _last = time.time()
    path.write_bytes(body)
    (CACHE / f"{key}.url").write_text(url)
    return body


def submissions(cik: int) -> dict:
    """公司申报列表（最近约 1000 份在 filings.recent，更早的在 filings.files 分页）。"""
    data = json.loads(fetch(f"https://data.sec.gov/submissions/CIK{cik:010d}.json",
                            max_age=SUBMISSIONS_MAX_AGE))
    pages = [data["filings"]["recent"]]
    for f in data["filings"].get("files", []):
        pages.append(json.loads(fetch(f"https://data.sec.gov/submissions/{f['name']}",
                                      max_age=SUBMISSIONS_MAX_AGE)))
    return {"name": data["name"], "pages": pages}


def filings(cik: int, forms=("10-Q", "10-K", "10-Q/A", "10-K/A")) -> list[dict]:
    """按表单类型筛选。accepted_et 尚未填充，需要时调用 acceptance_et()。"""
    sub = submissions(cik)
    out = []
    for page in sub["pages"]:
        for i, form in enumerate(page["form"]):
            if form not in forms:
                continue
            acc = page["accessionNumber"][i]
            base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}"
            out.append({
                "cik": cik,
                "company": sub["name"],
                "form": form,
                "accession": acc,
                "period_end": page["reportDate"][i],
                "filing_date": page["filingDate"][i],
                "acceptance_json_raw": page["acceptanceDateTime"][i],
                "is_inline_xbrl": bool(page["isInlineXBRL"][i]),
                "base": base,
                "url": f"{base}/{page['primaryDocument'][i]}",
            })
    return sorted(out, key=lambda r: r["acceptance_json_raw"])


def acceptance_et(f: dict) -> datetime:
    """从申报头部读 ACCEPTANCE-DATETIME，返回带美东时区的 datetime。"""
    acc = f["accession"]
    for url in (f"{f['base']}/{acc}-index-headers.html", f"{f['base']}/{acc}.hdr.sgml"):
        try:
            text = fetch(url).decode("latin1")
        except urllib.error.HTTPError:
            continue
        m = re.search(r"ACCEPTANCE-DATETIME(?:>|&gt;|:)\s*(\d{14})", text)
        if m:
            return datetime.strptime(m.group(1), "%Y%m%d%H%M%S").replace(tzinfo=ET)
    raise ValueError(f"{acc}: 申报头部里找不到 ACCEPTANCE-DATETIME")


def instance_url(f: dict) -> str | None:
    """XBRL 实例：inline 申报用 SEC 抽出的 *_htm.xml，旧申报用单独的实例 .xml。"""
    idx = json.loads(fetch(f"{f['base']}/index.json"))
    names = [i["name"] for i in idx["directory"]["item"]]
    inline = [n for n in names if n.endswith("_htm.xml")]
    if inline:
        return f"{f['base']}/{inline[0]}"
    plain = [n for n in names if n.endswith(".xml") and not re.search(
        r"_(cal|def|lab|pre)\.xml$|FilingSummary|MetaLinks", n)]
    return f"{f['base']}/{plain[0]}" if plain else None
