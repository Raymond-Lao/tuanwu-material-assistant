# -*- coding: utf-8 -*-
"""
团务校验规则模块 v1.1.0
=====================================
来源：王思雨（文法学院汉语言文学 2025 级，书院团总支组织部干事）
整理：2026-11-29 教学会话 2（团务规范）+ 2026-11-30 教学会话 4（需求分析法）
维护人：王思雨

【设计意图】
本模块把"搭档脑子里的领域知识"变成"代码里可复用、可维护的规则"。
规范变了，只改这个文件，不用改主程序 tuanwu_assistant.py —— 这是本次技能迁移的核心证据。
每条规则都写明中文说明与来源，非技术背景也能读懂和修改。

v1.1.0 变更：新增 parse_materials() 统一材料清单解析；修复 check_phrase()
对「已确定」永远不报警的问题（说明性文字与真实违规未分开判断）。
"""

from datetime import date, datetime

# ---------------- 可配置参数（改这里就能适配新规范） ----------------

PUSH_REVIEW_DATE = date(2026, 5, 10)   # 本次推优评审日
STUDENT_ID_LENGTH = 10                 # 学号位数
MIN_LETTER_HOURS = 24                  # 团课学时最低要求
MIN_MEMBER_DAYS = 365                  # 入团满一年：按自然日 365 天（不是学年）
REQUIRED_MATERIALS = [                 # 团员发展材料必填项（容易漏的后两项已列入）
    "入团申请书",
    "团课学习记录",
    "培养联系人意见",
    "思想汇报",
]

# 公文措辞红线：出现这些词即判为原则性错误
FORBIDDEN_PHRASES = [
    ("已确定", "未定稿前只能写「拟推荐」，写「已确定」在公示有异议时无回旋余地"),
    ("三天", "公示期应写「三个工作日」"),
]

# 说明性文字标记：含这些词的行是在"讲规则"，不是真的踩红线
META_MARKERS = ("不得写", "未定稿前只能", "未使用", "规则说明", "红线：", "错误写法")

# 规则说明表（用于输出报告，让非技术同事看得懂）
RULE_META = {
    "R1": "学号必须为 10 位数字",
    "R2": "入团时间必填且为合法日期",
    "R3": "入团时间不得晚于推优评审日（时间先后矛盾）",
    "R4": f"入团满一年：距评审日不少于 {MIN_MEMBER_DAYS} 个自然日",
    "R5": f"团课学时不少于 {MIN_LETTER_HOURS} 学时",
    "R6": "无违纪记录（字段为空或写「无」均视为通过）",
    "R7": "培养联系人意见必填",
    "R8": "团员发展材料必填项齐全：" + "、".join(REQUIRED_MATERIALS),
}

DATE_FORMAT = "%Y-%m-%d"


def parse_date(text):
    """把 '2024-09-01' 这样的字符串变成日期对象；空或非法返回 None。"""
    text = (text or "").strip()
    if not text:
        return None
    try:
        return datetime.strptime(text, DATE_FORMAT).date()
    except (ValueError, TypeError):
        return None


def parse_materials(text):
    """把 'A|B,C' 形式的材料清单解析成去空、去重的集合。"""
    parts = (text or "").replace("|", ",").split(",")
    return {p.strip() for p in parts if p.strip()}


def check_row(row, push_date=None):
    """
    检查一名团员的数据，返回问题列表。
    每条问题格式：(规则编号, 姓名, 问题描述)
    """
    push_date = push_date or PUSH_REVIEW_DATE
    name = (row.get("姓名") or "未知").strip()
    problems = []

    sid = (row.get("学号") or "").strip()
    if len(sid) != STUDENT_ID_LENGTH or not sid.isdigit():
        problems.append(("R1", name, f"学号「{sid}」不是 {STUDENT_ID_LENGTH} 位数字"))

    joined = parse_date(row.get("入团时间"))
    if joined is None:
        problems.append(("R2", name, "入团时间为空或格式不对，应为 YYYY-MM-DD"))

    if joined is not None and joined > push_date:
        problems.append(("R3", name, f"入团时间 {joined} 晚于推优评审日 {push_date}，时间矛盾"))

    # 时间矛盾（R3）已报时不重复报 R4，避免同一条数据被计成两条异常
    if joined is not None and joined <= push_date and (push_date - joined).days < MIN_MEMBER_DAYS:
        problems.append(("R4", name,
                         f"入团未满一年：仅 {(push_date - joined).days} 天（要求 {MIN_MEMBER_DAYS} 天）"))

    hours = (row.get("团课学时") or "").strip()
    try:
        if int(float(hours)) < MIN_LETTER_HOURS:
            problems.append(("R5", name, f"团课学时 {hours} 不足 {MIN_LETTER_HOURS} 学时"))
    except (ValueError, OverflowError):
        problems.append(("R5", name, f"团课学时「{hours}」不是数字"))

    discipline = (row.get("违纪记录") or "").strip()
    if discipline not in ("", "无", "无违纪", "none", "None"):
        problems.append(("R6", name, f"存在违纪记录：{discipline}"))

    if not (row.get("培养联系人意见") or "").strip():
        problems.append(("R7", name, "培养联系人意见为空"))

    missing = [m for m in REQUIRED_MATERIALS if m not in parse_materials(row.get("材料清单"))]
    if missing:
        problems.append(("R8", name, "缺少材料：" + "、".join(missing)))

    return problems


def check_phrase(text):
    """
    检查一段文档措辞是否踩公文红线，返回 [(违规词, 原因), ...]。

    说明性文字（例如模板里的「不得写『已确定』」）属于规则讲解，不算违规，
    否则规则说明本身会被自己的检查器判错。v1.0 曾把过滤条件写在"原因"上，
    导致「已确定」这条红线永远不触发，v1.1 改为逐行判断。
    """
    problems = []
    for line in (text or "").splitlines():
        if any(marker in line for marker in META_MARKERS):
            continue
        for phrase, reason in FORBIDDEN_PHRASES:
            if phrase in line:
                problems.append((phrase, reason))
    return problems


def is_qualified(row, push_date=None):
    """判断一个人是否具备推优资格（只看硬条件，不含材料缺项）。"""
    push_date = push_date or PUSH_REVIEW_DATE
    joined = parse_date(row.get("入团时间"))
    if joined is None or joined > push_date:
        return False
    if (push_date - joined).days < MIN_MEMBER_DAYS:
        return False
    hours = (row.get("团课学时") or "").strip()
    try:
        if int(float(hours)) < MIN_LETTER_HOURS:
            return False
    except (ValueError, OverflowError):
        return False
    discipline = (row.get("违纪记录") or "").strip()
    return discipline in ("", "无", "无违纪", "none", "None")


if __name__ == "__main__":
    print("团务规则模块 v1.1.0 —— 维护人：王思雨")
    for k, v in RULE_META.items():
        print(f"  {k}: {v}")
