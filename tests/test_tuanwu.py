# -*- coding: utf-8 -*-
"""回归测试：python -m unittest discover -s tests -v"""

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import tuanwu_assistant as app  # noqa: E402
import tuanwu_rules as rules  # noqa: E402

SAMPLE = ROOT / "data" / "团员信息_示例.csv"


def run_main(*args):
    """调用 CLI 并吞掉打印，返回退出码。"""
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = app.main(list(args))
    return code, buf.getvalue()


class RuleTests(unittest.TestCase):
    def test_baseline_sample(self):
        rows, err = app.load_members(str(SAMPLE))
        self.assertIsNone(err)
        self.assertEqual(len(rows), 12)
        codes = {c for row in rows for c, _, _ in rules.check_row(row)}
        self.assertEqual(codes, {"R1", "R2", "R3"})

    def test_all_rules(self):
        row = {
            "姓名": "测试", "学号": "123", "入团时间": "2026-04-01",
            "团课学时": "10", "违纪记录": "有", "培养联系人意见": "",
            "材料清单": "入团申请书",
        }
        codes = {c for c, _, _ in rules.check_row(row)}
        self.assertEqual(codes, {"R1", "R4", "R5", "R6", "R7", "R8"})

    def test_date_and_materials_helpers(self):
        self.assertIsNone(rules.parse_date(""))
        self.assertIsNone(rules.parse_date("2024/09/01"))
        self.assertEqual(str(rules.parse_date("2024-09-01")), "2024-09-01")
        self.assertEqual(rules.parse_materials("A|B, C,,B"), {"A", "B", "C"})

    def test_phrase_regression(self):
        # v1.0 的 bug：这一条永远不报警
        self.assertIn("已确定", [p[0] for p in rules.check_phrase("已确定推荐人选")])
        self.assertIn("三天", [p[0] for p in rules.check_phrase("公示期三天")])
        # 讲规则的句子不算违规
        self.assertEqual(rules.check_phrase("不得写「已确定」"), [])


class AppTests(unittest.TestCase):
    def test_duplicate_names_do_not_overwrite(self):
        rows = [
            {"姓名": "同名", "学号": "2025100001", "入团时间": "2024-09-01",
             "团课学时": "36", "材料清单": ""},
            {"姓名": "同名", "学号": "2025100002", "入团时间": "2024-09-01",
             "团课学时": "36", "材料清单": "入团申请书|团课学习记录|培养联系人意见|思想汇报"},
        ]
        table = app.build_table_rows(rows, {0: [("R8", "同名", "缺少材料")]})
        cells = [line.split("|") for line in table.splitlines()]
        self.assertEqual(cells[0][6].strip(), "待核")
        self.assertEqual(cells[1][6].strip(), "具备")

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "result"
            code, printed = run_main("--members", str(SAMPLE), "--out", str(out), "--prefix", "测试")
            self.assertEqual(code, 0)
            self.assertIn("检出异常 3 条", printed)
            self.assertIn("措辞红线自检：通过", printed)
            for name in ["校验结果_测试.txt", "团日活动方案_测试.md", "推优表_测试.md",
                         "团员发展材料清单_测试.md", "统计看板.html"]:
                self.assertTrue((out / name).is_file(), name)
            dashboard = (out / "统计看板.html").read_text(encoding="utf-8")
            self.assertNotIn("http://", dashboard)
            self.assertNotIn("https://", dashboard)
            self.assertNotIn("4c73a08", (out / "校验结果_测试.txt").read_text(encoding="utf-8"))

    def test_check_only_writes_nothing(self):
        with tempfile.TemporaryDirectory() as td:
            code, printed = run_main("--members", str(SAMPLE), "--out", td, "--check-only")
            self.assertEqual(code, 0)
            self.assertIn("未写入任何文件", printed)
            self.assertEqual(list(Path(td).iterdir()), [])

    def test_missing_csv_returns_one(self):
        code, _ = run_main("--members", "data/不存在.csv", "--check-only")
        self.assertEqual(code, 1)

    def test_html_escape(self):
        row = {"姓名": "<script>alert(1)</script>", "学号": "2025100001",
               "入团时间": "2024-09-01", "团课学时": "36"}
        table = app.build_table_rows([row], {})
        self.assertNotIn("<script>", table)


if __name__ == "__main__":
    unittest.main()
