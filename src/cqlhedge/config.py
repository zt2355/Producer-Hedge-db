"""本地配置：SEC 请求头和 API 密钥从环境变量或 .env.local 读取，不写进代码，也不打印。"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


def env_value(name: str) -> str | None:
    """环境变量优先，其次 .env.local 里的 NAME=值。"""
    v = os.environ.get(name)
    env = ROOT / ".env.local"
    if not v and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith(name + "="):
                v = line.split("=", 1)[1].strip().strip('"').strip("'")
    return v or None


def sec_user_agent() -> str:
    ua = env_value("SEC_USER_AGENT")
    if not ua or "@" not in ua:
        raise RuntimeError("需要设置 SEC_USER_AGENT（姓名 + 邮箱），否则 SEC 返回 403")
    return ua
