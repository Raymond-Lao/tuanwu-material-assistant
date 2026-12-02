# 团务材料助手 · tuanwu-material-assistant

> 致远住宿书院推优材料自动化工具 ｜ EduSeed C5 开源仓库
>
> 李瑞翔（自动化 2025 级，技术实现）× 王思雨（汉语言文学 2025 级，团务规范与模板文案）

**一句话描述**：输入一份团员信息 CSV，输出推优资格校验结果、三份规范文档和一张统计看板。

零第三方依赖，`git clone` 后一条命令即可运行——不需要配置环境、不需要 API Key、不需要联网。

---

## 解决什么问题

书院团总支每次推优都要手工核对材料：12 人约 20 分钟，40 人一下午还容易漏项。

| | 没有它之前 | 有了它之后 |
|---|---|---|
| 资格核对 | 人工翻表算"入团满一年"，容易把申请时间当入团时间 | 规则写死在 `tuanwu_rules.py`，自动算自然日 365 天 |
| 材料查漏 | 逐行肉眼看四项材料是否齐全 | 自动生成检查表和补正名单 |
| 公文措辞 | 靠记忆避开"已确定""公示三天"等错误 | 自动红线自检并定位违规词 |
| 汇报看板 | 手工做表、截图、拼图 | 自动生成无外链 HTML 看板，双击就能看 |

这个工具的特别之处：**规则由懂团务但不写代码的搭档维护**。规范变了只改 `tuanwu_rules.py` 顶部的几个变量，主程序一行不用动。这是 C3C「双人协作与技能迁移」challenge 的核心产出，现在按 C5 要求开源，欢迎其他书院/社团直接改规则复用。

---

## 快速开始

### 安装

```bash
git clone https://github.com/Raymond-Lao/tuanwu-material-assistant.git
cd tuanwu-material-assistant
# 无需 pip install：只用 Python 标准库
python --version   # 需要 3.9 或以上
```

### 使用

```bash
# 用自带样例跑一遍（约 1 秒）
python tuanwu_assistant.py

# 只校验、不写文件（CI / 快速检查）
python tuanwu_assistant.py --check-only

# 换成你自己的数据
python tuanwu_assistant.py \
  --members data/团员信息_示例.csv \
  --event "主题团日：规范团员发展材料" \
  --date 2026-12-10 \
  --out output \
  --prefix 2026秋
```

预期输出：

```
完成：12 人，具备资格 9 人，检出异常 3 条
  [R1] 陈昊：学号「20251090012」不是 10 位数字
  [R2] 刘敏：入团时间为空或格式不对，应为 YYYY-MM-DD
  [R3] 赵雪：入团时间 2026-06-01 晚于推优评审日 2026-05-10，时间矛盾
措辞红线自检：通过
```

---

## 示例

输入（`data/团员信息_示例.csv`，12 行模拟数据，预置 3 处异常）：

```csv
姓名,学号,入团时间,团课学时,违纪记录,培养联系人意见,材料清单
张伟,2025100001,2024-09-01,36,无,意见已填写,入团申请书|团课学习记录|培养联系人意见|思想汇报
陈昊,20251090012,2024-11-20,28,无,意见已填写,入团申请书|团课学习记录|培养联系人意见|思想汇报
```

输出（`output/` 下 5 个文件）：

```text
校验结果_示例.txt          规则说明 + 3 条异常明细
团日活动方案_示例.md       活动流程 + 材料要求
推优表_示例.md             拟推荐名单 + 待核说明
团员发展材料清单_示例.md   四项材料检查表 + 补正名单
统计看板.html              人数卡片 + 年份分布 + 异常清单
```

直接看渲染效果：[examples/output/统计看板.html](./examples/output/统计看板.html) ｜ [完整输入输出对照](./examples/示例输入输出.md)

> 数据为按挑战要求构建的模拟样本，人物与学号均为虚构，可安全替换。

---

## 项目结构

```text
tuanwu-material-assistant/
├── README.md                    ← 本文件
├── LICENSE                      ← MIT 开源协议
├── AI_LOG.md                    ← AI 辅助开发日志（可追溯）
├── ATTRIBUTION.md               ← 拿来说明（借鉴来源与署名）
├── CHANGELOG.md                 ← 版本记录
├── CONTRIBUTING.md              ← 贡献指南
├── CODE_OF_CONDUCT.md           ← 社区行为准则
├── SECURITY.md                  ← 数据安全与隐私约定
├── .gitignore
├── tuanwu_assistant.py          ← 主程序（李瑞翔）
├── tuanwu_rules.py              ← 规则模块（王思雨维护）★ 改这里就能复用
├── templates/                   ← 三份 Markdown 文档模板
├── data/                        ← 示例 CSV
├── references/
│   └── 团务材料规范.md           ← 规则的自然语言来源
├── docs/
│   ├── 协作故事.md               ← C3C 互教过程与 Git 教学留痕
│   ├── 规则速查.md               ← R1–R8 一条一眼看懂
│   └── ci-workflow.yml.example   ← CI 配置源文件（启用方法见下方）
├── examples/
│   ├── 示例输入输出.md
│   └── output/                  ← 随仓库提交的示例产物
├── tests/
│   └── test_tuanwu.py           ← 9 个回归测试
└── .github/
    ├── ISSUE_TEMPLATE/          ← Bug / 需求 / 提问三类模板
    └── PULL_REQUEST_TEMPLATE.md
```

### 关于 CI 工作流

`docs/ci-workflow.yml.example` 是一份已写好的 GitHub Actions 配置（Python 3.9–3.13 矩阵：跑 unittest → 生成样例 → 断言 5 个产物 → 校验看板无外链）。当前仓库的 OAuth 令牌没有 `workflow` 权限，GitHub 不允许自动写入 `.github/workflows/`，因此以示例文件分发。启用方法：

```bash
gh auth refresh -s workflow     # 给 gh 令牌补 workflow 权限
mkdir -p .github/workflows
cp docs/ci-workflow.yml.example .github/workflows/ci.yml
git add .github/workflows/ci.yml && git commit -m "ci: enable matrix workflow" && git push
```

令牌补权限后，CI 会在每次 push / PR 上自动运行。

---

## 技术栈

- 语言：Python 3.9+（本机实测 3.13.14）
- 依赖：**仅标准库**（csv / argparse / pathlib / html / collections / unittest）
- AI 集成：无（本工具确定性规则，不调用任何大模型，结果可复现）
- CI：GitHub Actions（Python 3.9 / 3.10 / 3.11 / 3.12 / 3.13 矩阵）

---

## 规则怎么改（给非技术的你）

打开 `tuanwu_rules.py`，顶部全是中文注释：

```python
PUSH_REVIEW_DATE = date(2026, 5, 10)   # 评审日改这里
STUDENT_ID_LENGTH = 10                 # 学号位数改这里
MIN_LETTER_HOURS = 24                  # 团课学时门槛改这里
MIN_MEMBER_DAYS = 365                  # 入团满一年天数改这里
REQUIRED_MATERIALS = [...]             # 必填材料改这里
FORBIDDEN_PHRASES = [...]              # 公文措辞红线改这里
```

改完重新运行，三份文档和看板自动更新。规范原文见 [`references/团务材料规范.md`](./references/团务材料规范.md)，字段口径与规则编号见 [`docs/规则速查.md`](./docs/规则速查.md)。

---

## 测试

```bash
python -m unittest discover -s tests -v
```

当前 9 个测试全部通过，覆盖：样例基线（12 人 / 3 异常）、R1–R8 规则、措辞红线回归（含 v1.0 的 bug）、同名成员不串数据、端到端 5 文件产出、看板无外链、HTML 转义、缺文件退出码、check-only 不写文件。

---

## 常见问题

| 问题 | 原因 | 解决 |
|---|---|---|
| 提示"找不到数据文件" | 不在仓库根目录运行，或路径写错 | 在仓库根目录运行，或给 `--members` 绝对路径 |
| 中文乱码 | CSV 不是 UTF-8 | 用记事本另存为 UTF-8（带 BOM 也支持） |
| 学号全报异常 | 位数与规则不符 | 检查 `STUDENT_ID_LENGTH` |
| 想看规则说明 | 规则都有中文注释 | 打开 `tuanwu_rules.py` 看 `RULE_META` |
| 想用于真实团员数据 | 涉及个人信息 | 先读 [`SECURITY.md`](./SECURITY.md)，不要把真实数据 commit 进仓库 |

---

## 社区

欢迎 star、fork、提 Issue 和 PR：

- 提 Bug / 改规则 / 加模板，先看 [`CONTRIBUTING.md`](./CONTRIBUTING.md)
- 新增书院模板时请同时补一份脱敏示例数据和测试
- 合作者与借鉴来源见 [`ATTRIBUTION.md`](./ATTRIBUTION.md)

---

## AI 生成说明

本项目使用 AI 辅助完成仓库化改造：代码审查、bug 定位、测试编写、README 与社区文件初稿由 AI 生成后人工审校；规则口径、模板文案、验收标准来自王思雨的领域知识，未由 AI 编造。多轮迭代与失败记录见 [`AI_LOG.md`](./AI_LOG.md)。

## 借鉴来源

规则与文案来源、工具链参考、Git 教学记录等见 [`ATTRIBUTION.md`](./ATTRIBUTION.md)。

## License

[MIT](./LICENSE) © 2026 李瑞翔、王思雨

> 本项目为 EduSeed Elite20 挑战演练样本，数据均为虚构，规则可按本单位实际规范自由修改后使用。
