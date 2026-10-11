"""本地配置：SEC 请求头从环境变量或 .env.local 读取，不写进代码。"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


def sec_user_agent() -> str:
    ua = os.environ.get("SEC_USER_AGENT")
    if not ua:
        env = ROOT / ".env.local"
        if env.exists():
            for line in env.read_text().splitlines():
                if line.startswith("SEC_USER_AGENT="):
                    ua = line.split("=", 1)[1].strip().strip('"')
    if not ua or "@" not in ua:
        raise RuntimeError("需要设置 SEC_USER_AGENT（姓名 + 邮箱），否则 SEC 返回 403")
    return ua
