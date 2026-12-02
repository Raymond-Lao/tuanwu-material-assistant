# 拿来说明 · ATTRIBUTION

> 原则：来源写清楚，贡献写明白，能署名就署名，能给链接就给链接。
> 本文件对应 C5「拿来主义原则」，与 `AI_LOG.md` 互为补充。

---

## 一、合作者（不是"借鉴"，是共同 authorship）

| 内容 | 来源 | 说明 |
|---|---|---|
| 推优规则 R1–R8、口径（365 自然日 / 24 学时 / 拟推荐 / 三个工作日） | **王思雨**（文法学院汉语言文学 2025 级，书院团总支组织部干事） | 领域原创。规则不是 AI 编写、不是李瑞翔编写，见 `references/团务材料规范.md` |
| 三份文档模板的公文措辞与验收清单 | **王思雨** | 文案主责；李瑞翔负责占位符结构 |
| 主程序 `tuanwu_assistant.py` | **李瑞翔** | 技术实现；王思雨提需求并逐项验收 |
| 规则模块 `tuanwu_rules.py` | **王思雨**（维护）/ 李瑞翔（陪跑实现） | 技能迁移的核心证据 |
| `docs/协作故事.md` 中的四次教学会话记录 | 王思雨 × 李瑞翔 | 原载于 C3C 提交包，本仓库整理后转载 |

本仓库 MIT 版权行同时署名两人。任何 fork 请保留双方署名。

---

## 二、上游项目

| 项目 | 用途 | 链接 |
|---|---|---|
| C3C「双人协作与技能迁移」联合产出 | 本仓库代码的直接上游（原始版本 1.0.0） | 本地：`挑战_C3C 双人协作与技能迁移_0vi5d1_完整资料/liruixiang-wangsiyu_C3C_提交/` |
| EduSeed C5 挑战说明 | 仓库结构与提交规范的依据（`README.md` 模板、必备文件清单、AI 日志/拿来说明要求） | 本地：`挑战_C5 GitHub Repository_ihozqu_完整资料/CHALLENGE.md` |

---

## 三、工具链与规范参考

| 借鉴对象 | 用在哪 | 链接 |
|---|---|---|
| Python 官方 `csv` / `argparse` / `pathlib` / `html` / `unittest` 文档 | 标准库用法、UTF-8 BOM 处理（`utf-8-sig`）、HTML 转义 | https://docs.python.org/3/ |
| GitHub Docs：About issue templates / Setting up a repository | `.github/ISSUE_TEMPLATE/`、PR 模板、仓库社区配置 | https://docs.github.com/ |
| GitHub Actions：`actions/checkout` / `actions/setup-python` | `.github/workflows/ci.yml` 多版本矩阵 | https://docs.github.com/actions |
| MIT License 标准文本 | `LICENSE`（版权行按本项目实际署名改写） | https://opensource.org/license/mit |
| SemVer 语义化版本 2.0.0 | `CHANGELOG.md` 版本号规则 | https://semver.org/lang/zh-CN/ |
| Contributor Covenant（简化中文化） | `CODE_OF_CONDUCT.md` 的结构与语气 | https://www.contributor-covenant.org/ |

---

## 四、明确声明

- **没有复制任何第三方项目的源代码**，所有 Python 代码均为原始协作产出的延续与本地修改。
- **没有使用真实团员个人信息**，仓库内 CSV 为按挑战要求构造的虚构样本；真实数据的处理约定见 `SECURITY.md`。
- **规则口径不是 AI 生成**：AI 只帮忙把领域搭档口述的自然语言整理成代码结构，最终口径由王思雨确认。
- **README、AI 日志、社区文件由 AI 生成初稿后人工审校**：项目结构、运行命令、测试数据、贡献划分均按仓库实际情况核对过，不是照模板空填。
- 若你在本仓库基础上二次开发并按本单位规范修改规则，欢迎在 fork 的 `ATTRIBUTION.md` 里追加一行，形成可追溯的贡献链。
