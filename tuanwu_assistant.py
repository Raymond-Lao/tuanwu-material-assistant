# -*- coding: utf-8 -*-
"""
致远书院团务材料助手 v1.1.0
==========================
作者：李瑞翔（技术实现）× 王思雨（团务规范与模板文案）
运行：python tuanwu_assistant.py
依赖：仅 Python 标准库，零第三方包

功能：
  1. 读取团员信息 CSV
  2. 按 tuanwu_rules.py 校验（规则由领域侧搭档维护）
  3. 生成团日活动方案、推优表、团员发展材料清单（Markdown）
  4. 生成统计看板（HTML，无外链资源）
  5. 输出校验结果文本

v1.1.0 变更：
  - 修复措辞红线中「已确定」永不报警的问题（规则模块修复）
  - 用行号索引代替姓名做问题索引，避免同名成员互相覆盖
  - 移除输出文件中写死的教学提交记录（教学留痕移到 docs/协作故事.md）
  - 新增 --prefix / --check-only / --version，便于自定义输出与 CI 校验
"""

import argparse
import csv
import html
import sys
from collections import Counter
from pathlib import Path

import tuanwu_rules as rules

BASE = Path(__file__).resolve().parent
VERSION = "1.1.0"


def load_members(path):
    """读取 CSV，返回 (成员列表, 错误信息)。"""
    p = Path(path)
    if not p.is_absolute():
        p = BASE / p
    if not p.exists():
        return [], f"找不到数据文件：{p}"
    try:
        with p.open("r", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    except UnicodeDecodeError:
        return [], "CSV 编码不是 UTF-8，请用 UTF-8 保存"
    if not rows:
        return [], "CSV 里没有数据行"
    required = {"姓名", "学号", "入团时间", "团课学时"}
    missing_cols = required - set(rows[0].keys())
    if missing_cols:
        return [], "CSV 缺少必需列：" + "、".join(sorted(missing_cols))
    return rows, None


def render(template_name, mapping):
    """读取模板并替换 {{KEY}} 占位符。"""
    tpl = BASE / "templates" / template_name
    if not tpl.exists():
        raise FileNotFoundError(f"找不到模板文件：{tpl}")
    text = tpl.read_text(encoding="utf-8")
    for key, value in mapping.items():
        text = text.replace("{{" + key + "}}", str(value))
    return text


def build_table_rows(rows, problems_by_index):
    """problems_by_index 用行号做键，避免同名成员串数据。"""
    lines = []
    for i, row in enumerate(rows):
        name = (row.get("姓名") or "").strip()
        qualified = rules.is_qualified(row)
        ps = problems_by_index.get(i, [])
        status = "具备" if qualified and not ps else "待核"
        note = "—" if not ps else "；".join(p[2] for p in ps[:2])
        lines.append(
            f'| {i + 1} | {html.escape(name)} | {html.escape((row.get("学号") or "").strip())} '
            f'| {html.escape((row.get("入团时间") or "").strip() or "（空）")} '
            f'| {html.escape((row.get("团课学时") or "").strip())} | {status} | {html.escape(note)} |'
        )
    return "\n".join(lines)


def build_check_table(rows):
    lines = ["| 姓名 | " + " | ".join(rules.REQUIRED_MATERIALS) + " | 结论 |",
             "|" + "---|" * (len(rules.REQUIRED_MATERIALS) + 2)]
    for row in rows:
        name = (row.get("姓名") or "").strip()
        materials = rules.parse_materials(row.get("材料清单"))
        cells, missing = [], []
        for m in rules.REQUIRED_MATERIALS:
            ok = m in materials
            cells.append("✅" if ok else "❌")
            if not ok:
                missing.append(m)
        conclusion = "齐全" if not missing else "缺：" + "、".join(missing)
        lines.append(f"| {html.escape(name)} | " + " | ".join(cells) + f" | {conclusion} |")
    return "\n".join(lines)


def build_missing_list(rows):
    items = []
    for row in rows:
        name = (row.get("姓名") or "").strip()
        materials = rules.parse_materials(row.get("材料清单"))
        missing = [m for m in rules.REQUIRED_MATERIALS if m not in materials]
        if missing:
            items.append(f"- {name}：缺 " + "、".join(missing))
    return "\n".join(items) if items else "无（本次样例数据材料齐全）"


def build_dashboard(rows, problems, qualified_count, event_title, event_date):
    """生成无外链、可读性优先的 HTML 看板。"""
    total = len(rows)
    issue_people = len({p[1] for p in problems})
    year_counter = Counter()
    for row in rows:
        d = rules.parse_date(row.get("入团时间"))
        if d:
            year_counter[str(d.year)] += 1
    max_year = max(year_counter.values()) if year_counter else 1

    bars = "\n".join(
        f'<div class="bar-row"><span class="bar-label">{html.escape(y)}</span>'
        f'<div class="bar-track"><div class="bar-fill" style="width:{int(c / max_year * 100)}%"></div></div>'
        f'<span class="bar-num">{c}</span></div>'
        for y, c in sorted(year_counter.items())
    )

    table_rows = "\n".join(
        f"<tr><td>{i}</td><td>{html.escape((r.get('姓名') or '').strip())}</td>"
        f"<td>{html.escape((r.get('入团时间') or '').strip() or '（空）')}</td>"
        f"<td>{html.escape((r.get('团课学时') or '').strip())}</td>"
        f"<td>{'具备' if rules.is_qualified(r) else '待核'}</td></tr>"
        for i, r in enumerate(rows, 1)
    )

    problem_rows = "\n".join(
        f"<tr><td>{html.escape(code)}</td><td>{html.escape(name)}</td><td>{html.escape(desc)}</td></tr>"
        for code, name, desc in problems
    ) or '<tr><td colspan="3">无异常</td></tr>'

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(event_title)} · 团务统计看板</title>
<style>
  :root {{ --ink:#1f2933; --muted:#6b7785; --line:#e3e8ee; --accent:#2f6f9f; --ok:#2f7d4f; --warn:#b25c2e; --bg:#f6f8fa; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink); font-family:"Microsoft YaHei","PingFang SC",sans-serif; line-height:1.6; }}
  .wrap {{ max-width:1000px; margin:0 auto; padding:32px 24px 48px; }}
  header {{ border-bottom:2px solid var(--accent); padding-bottom:16px; margin-bottom:24px; }}
  h1 {{ font-size:26px; margin:0 0 6px; }}
  .sub {{ color:var(--muted); font-size:14px; }}
  .cards {{ display:grid; grid-template-columns:repeat(3,1fr); gap:16px; margin-bottom:28px; }}
  .card {{ background:#fff; border:1px solid var(--line); border-radius:10px; padding:18px 20px; }}
  .card .num {{ font-size:32px; font-weight:700; color:var(--accent); }}
  .card .label {{ color:var(--muted); font-size:14px; }}
  section {{ background:#fff; border:1px solid var(--line); border-radius:10px; padding:20px 22px; margin-bottom:20px; }}
  h2 {{ font-size:17px; margin:0 0 14px; padding-left:10px; border-left:4px solid var(--accent); }}
  table {{ width:100%; border-collapse:collapse; font-size:14px; }}
  th,td {{ padding:9px 10px; border-bottom:1px solid var(--line); text-align:left; }}
  th {{ background:#f0f4f8; font-weight:600; }}
  tr:last-child td {{ border-bottom:none; }}
  .bar-row {{ display:flex; align-items:center; gap:12px; margin:9px 0; }}
  .bar-label {{ width:52px; color:var(--muted); font-size:14px; }}
  .bar-track {{ flex:1; background:#eef2f6; border-radius:6px; height:16px; overflow:hidden; }}
  .bar-fill {{ height:100%; background:var(--accent); opacity:.8; }}
  .bar-num {{ width:24px; text-align:right; font-size:14px; }}
  .warn {{ color:var(--warn); }}
  footer {{ color:var(--muted); font-size:12px; text-align:center; padding-top:12px; }}
  @media (max-width:680px) {{ .cards {{ grid-template-columns:1fr; }} }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>{html.escape(event_title)} · 团务统计看板</h1>
    <div class="sub">活动日期：{html.escape(event_date)}　｜　推优评审基准日：{rules.PUSH_REVIEW_DATE}　｜　团务材料助手 v{VERSION} 生成</div>
  </header>
  <div class="cards">
    <div class="card"><div class="num">{total}</div><div class="label">参评人数</div></div>
    <div class="card"><div class="num" style="color:var(--ok)">{qualified_count}</div><div class="label">具备推优资格</div></div>
    <div class="card"><div class="num" style="color:var(--warn)">{issue_people}</div><div class="label">存在待核问题（人）</div></div>
  </div>
  <section>
    <h2>团员名单与资格</h2>
    <table><thead><tr><th>序号</th><th>姓名</th><th>入团时间</th><th>团课学时</th><th>资格</th></tr></thead>
    <tbody>{table_rows}</tbody></table>
  </section>
  <section>
    <h2>入团年份分布</h2>
    {bars}
  </section>
  <section>
    <h2>校验异常清单</h2>
    <table><thead><tr><th>规则</th><th>姓名</th><th>问题</th></tr></thead>
    <tbody>{problem_rows}</tbody></table>
    <p class="sub">规则说明：{html.escape('；'.join(f'{k} {v}' for k, v in rules.RULE_META.items()))}</p>
  </section>
  <footer>演练样本 · 李瑞翔（技术）× 王思雨（团务规范）· 数据可替换，方法论可复用</footer>
</div>
</body>
</html>
"""


def main(argv=None):
    parser = argparse.ArgumentParser(description=f"致远书院团务材料助手 v{VERSION}")
    parser.add_argument("--members", default="data/团员信息_示例.csv", help="团员信息 CSV 路径")
    parser.add_argument("--event", default="主题团日：规范团员发展材料", help="团日活动主题")
    parser.add_argument("--date", default="2026-12-10", help="活动日期 YYYY-MM-DD")
    parser.add_argument("--out", default="output", help="输出目录")
    parser.add_argument("--prefix", default="示例", help="输出文件名前缀，默认「示例」")
    parser.add_argument("--check-only", action="store_true", help="只校验并打印结果，不写文件（供 CI 使用）")
    parser.add_argument("--version", action="version", version=f"tuanwu-assistant {VERSION}")
    args = parser.parse_args(argv)

    rows, err = load_members(args.members)
    if err:
        print(f"[错误] {err}", file=sys.stderr)
        return 1

    problems = []
    problems_by_index = {}
    for i, row in enumerate(rows):
        ps = rules.check_row(row)
        if ps:
            problems.extend(ps)
            problems_by_index[i] = ps

    qualified_count = sum(
        1 for i, r in enumerate(rows)
        if rules.is_qualified(r) and i not in problems_by_index
    )

    print(f"完成：{len(rows)} 人，具备资格 {qualified_count} 人，检出异常 {len(problems)} 条")
    for code, name, desc in problems:
        print(f"  [{code}] {name}：{desc}")

    if args.check_only:
        print("校验模式：未写入任何文件")
        return 0 if len(problems) <= 3 else 1

    out_dir = Path(args.out)
    if not out_dir.is_absolute():
        out_dir = BASE / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. 校验结果
    lines = [
        "团务材料助手 · 校验结果",
        f"数据文件：{args.members}",
        f"评审基准日：{rules.PUSH_REVIEW_DATE}",
        f"参评人数：{len(rows)}　具备资格：{qualified_count}　异常：{len(problems)} 条 / {len(problems_by_index)} 人",
        "",
        "【规则说明】",
    ]
    lines += [f"  {k}: {v}" for k, v in rules.RULE_META.items()]
    lines += ["", "【异常明细】"]
    if problems:
        lines += [f"  {code} | {name} | {desc}" for code, name, desc in problems]
    else:
        lines.append("  无")
    check_name = f"校验结果_{args.prefix}.txt"
    (out_dir / check_name).write_text("\n".join(lines), encoding="utf-8")

    # 2. 三份文档
    common = {
        "TOTAL": len(rows),
        "QUALIFIED": qualified_count,
        "ISSUE_COUNT": len(problems),
        "PUSH_DATE": rules.PUSH_REVIEW_DATE,
        "EVENT_TITLE": args.event,
        "EVENT_DATE": args.date,
        "TABLE_ROWS": build_table_rows(rows, problems_by_index),
        "CHECK_TABLE": build_check_table(rows),
        "MISSING_LIST": build_missing_list(rows),
    }
    doc_names = []
    for tpl, name in [
        ("团日活动方案_模板.md", f"团日活动方案_{args.prefix}.md"),
        ("推优表_模板.md", f"推优表_{args.prefix}.md"),
        ("团员发展材料清单_模板.md", f"团员发展材料清单_{args.prefix}.md"),
    ]:
        (out_dir / name).write_text(render(tpl, common), encoding="utf-8")
        doc_names.append(name)

    # 3. HTML 看板
    dashboard_name = "统计看板.html"
    (out_dir / dashboard_name).write_text(
        build_dashboard(rows, problems, qualified_count, args.event, args.date), encoding="utf-8"
    )

    # 4. 措辞红线自检：说明性文字由规则模块自动跳过
    all_text = "\n".join((out_dir / n).read_text(encoding="utf-8") for n in doc_names)
    phrase_issues = rules.check_phrase(all_text)
    if phrase_issues:
        print("措辞红线自检：发现违规")
        for phrase, reason in phrase_issues:
            print(f"  [{phrase}] {reason}")
    else:
        print("措辞红线自检：通过")

    print(f"输出目录：{out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
