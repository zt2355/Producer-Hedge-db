"""在开发集金标准申报上运行 LLM 抽取（PREREG 附录 H）。测试集申报在开封前一律拒绝。

用法：
  python3 scripts/extract_llm.py --count            只数 token（count_tokens 接口，免费），给出一遍的输入费用
  python3 scripts/extract_llm.py [--run K] [--only N]   抽取；已有缓存的跳过，不重复花钱
      --run K   运行编号（默认 0）。测运行间差异时用 1、2 再各跑一遍独立调用
      --only N  只跑 manifest 序号 N（必须是开发集）
每份申报的原始响应缓存在 data/llm_cache/；评估用 scripts/evaluate.py llm（只读缓存，不调用接口）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cqlhedge import llm  # noqa: E402
from cqlhedge.gold import manifest  # noqa: E402


def arg(flag, default=None):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else default


def main():
    only, run = arg("--only"), int(arg("--run", 0))
    todo = [(n, e) for n, e in enumerate(manifest()) if e["set"] == "dev" and (only is None or n == int(only))]
    assert todo, "没有可处理的开发集申报"
    print(f"模型 {llm.MODEL}，effort {llm.EFFORT}，提示词哈希 {llm.prompt_hash()[:16]}，运行 {run}，申报 {len(todo)} 份")
    cl, total_in, total_cost = llm.client(), 0, 0.0
    for n, e in todo:
        if "--count" in sys.argv:
            req = llm.build_request(e, llm.filing_text(e))
            t = cl.messages.count_tokens(model=req["model"], system=req["system"], messages=req["messages"]).input_tokens
            total_in += t
            print(f"{n:>2} {e['company'][:22]:22} {e['form']:4} 输入 {t:>8,} token")
            continue
        ex = llm.extract(e, run, cl=cl)
        c = 0.0 if ex.cached else llm.cost_usd(ex.usage)
        total_cost += c
        print(f"{n:>2} {e['company'][:22]:22} {e['form']:4} 行 {len(ex.positions):>3} 问题 {len(ex.problems)} "
              f"输入 {ex.usage.get('input_tokens', 0):>8,} 输出 {ex.usage.get('output_tokens', 0):>7,} "
              f"{'缓存' if ex.cached else f'${c:.2f}'}")
        for p in ex.problems:
            print("      ", p)
    if "--count" in sys.argv:
        print(f"合计输入 {total_in:,} token；一遍的输入费用约 ${total_in * llm.PRICE_USD_PER_MTOK['input'] / 1e6:.2f}"
              f"（不含输出和思考 token，输出按 ${llm.PRICE_USD_PER_MTOK['output']:.0f}/百万计）")
    else:
        print(f"本次新花费约 ${total_cost:.2f}")


if __name__ == "__main__":
    main()
