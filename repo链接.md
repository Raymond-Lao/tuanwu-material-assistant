# C5 提交 · Repo 链接

**GitHub 仓库**：https://github.com/Raymond-Lao/tuanwu-material-assistant

**一句话项目说明**：输入一份团员信息 CSV，自动校验推优规则，输出校验结果、三份规范文档和一张统计看板——零依赖、clone 后一条命令就能跑。

---

## 仓库状态

| 项目 | 状态 |
|---|---|
| 可见性 | Public（公开可验证） |
| 默认分支 | main |
| 提交数 | 7 次（初始导入 → bug 修复+测试 → 文档 → 社区/CI → 换行配置 → CI 示例化 → 日志校正） |
| 测试 | 9 个回归测试，全部通过 |
| CI | 配置源 `docs/ci-workflow.yml.example`（Python 3.9–3.13 五版本矩阵），启用步骤见 README |
| License | MIT（李瑞翔、王思雨共同署名） |
| 核心文件 | README.md / AI_LOG.md / ATTRIBUTION.md / CONTRIBUTING.md / CHANGELOG.md / .gitignore / LICENSE |

---

## 群内分享话术（可直接复制）

> 这是我的 C5 GitHub repo：https://github.com/Raymond-Lao/tuanwu-material-assistant —— 输入团员信息 CSV 就能得到推优资格校验、三份规范文档和统计看板，零依赖、clone 下来 1 分钟跑通，欢迎 star、fork、提 Issue！

---

## 5 分钟复现步骤（评审可直接照做）

```bash
git clone https://github.com/Raymond-Lao/tuanwu-material-assistant.git
cd tuanwu-material-assistant
python tuanwu_assistant.py
python -m unittest discover -s tests -v
```

预期：`完成：12 人，具备资格 9 人，检出异常 3 条`、`措辞红线自检：通过`、测试 `Ran 9 tests ... OK`。

---

## 本次 C5 的评分证据索引

| 评分维度 | 证据文件 | 位置 |
|---|---|---|
| 仓库质量 25 | README、LICENSE、.gitignore、清晰目录 | 仓库根目录 |
| 社区要素 20 | CONTRIBUTING、Issue 三类模板、PR 模板、行为准则、CODE_OF_CONDUCT、5 次 commit、CHANGELOG | `.github/`、`CONTRIBUTING.md` |
| 产物完整性 15 | 可运行主程序、模板、样例数据、9 个测试、5 个示例产物 | `tuanwu_assistant.py`、`examples/` |
| AI 使用 20 | 7 轮迭代、prompt 优化对照、失败记录、人工反向举证 | `AI_LOG.md` |
| 复盘质量 20 | AAR：具体问题、根因、改进方案、失败经验 | `李瑞翔_C5_AAR.md` |
