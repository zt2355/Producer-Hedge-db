"""EDGAR 下载：自定义 UA、限速、本地缓存（同一 URL 只下载一次）。"""
import hashlib
import json
import ssl
import time
import urllib.request
from pathlib import Path

from .config import DATA, sec_user_agent

try:  # python.org 版 Python 不带系统根证书
    import certifi
    _SSL = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    _SSL = ssl.create_default_context()

CACHE = DATA / "edgar_cache"
MIN_INTERVAL = 0.15  # 秒；SEC 上限是每秒 10 次
_last = 0.0


def fetch(url: str) -> bytes:
    global _last
    CACHE.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(url.encode()).hexdigest()
    path = CACHE / key
    if path.exists():
        return path.read_bytes()
    wait = MIN_INTERVAL - (time.time() - _last)
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": sec_user_agent()})
    with urllib.request.urlopen(req, timeout=60, context=_SSL) as r:
        body = r.read()
    _last = time.time()
    path.write_bytes(body)
    (CACHE / f"{key}.url").write_text(url)
    return body


def submissions(cik: int) -> dict:
    """公司申报列表（最近约 1000 份在 filings.recent，更早的在 filings.files 分页）。"""
    data = json.loads(fetch(f"https://data.sec.gov/submissions/CIK{cik:010d}.json"))
    pages = [data["filings"]["recent"]]
    for f in data["filings"].get("files", []):
        pages.append(json.loads(fetch(f"https://data.sec.gov/submissions/{f['name']}")))
    return {"name": data["name"], "pages": pages}


def filings(cik: int, forms=("10-Q", "10-K")) -> list[dict]:
    """按表单类型筛选，返回 accession、form、报告期、SEC 接收时间、主文档 URL。"""
    sub = submissions(cik)
    out = []
    for page in sub["pages"]:
        for i, form in enumerate(page["form"]):
            if form not in forms:
                continue
            acc = page["accessionNumber"][i]
            out.append({
                "cik": cik,
                "company": sub["name"],
                "form": form,
                "accession": acc,
                "period_end": page["reportDate"][i],
                "accepted_datetime": page["acceptanceDateTime"][i],
                "is_inline_xbrl": bool(page["isInlineXBRL"][i]),
                "url": (f"https://www.sec.gov/Archives/edgar/data/{cik}/"
                        f"{acc.replace('-', '')}/{page['primaryDocument'][i]}"),
            })
    return sorted(out, key=lambda r: r["accepted_datetime"])
