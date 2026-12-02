# 更新记录

本项目遵循 [语义化版本](https://semver.org/lang/zh-CN/)：`主版本.次版本.修订号`。

## [1.1.0] - 2026-12-02

### 修复
- 修复措辞红线中「已确定」永远不触发的 bug：原实现按"原因文字"过滤，恰好把该规则的说明文字也过滤掉了；改为逐行判断并跳过说明性文字。
- 修复同名成员共用姓名做索引导致的问题串数据：改用行号索引。
- 移除校验结果文件中写死的 Git 教学提交记录（教学留痕移至 `docs/协作故事.md`）。
- 修正模板中指向不存在的 `交付索引.md` 的引用。

### 新增
- `parse_materials()` 统一材料清单解析，消除三处重复代码。
- `--prefix` 自定义输出文件名前缀、`--check-only` 只校验不写文件、`--version`。
- CSV 必需列检查，缺列时给出明确提示而不是静默算错。
- `tests/test_tuanwu.py`：9 个回归测试。
- CI 配置源 `docs/ci-workflow.yml.example`：Python 3.9–3.13 矩阵自动测试；因 OAuth 令牌缺 `workflow` 权限，以示例文件分发，启用步骤见 README。
- 社区要素：Issue 三类模板、PR 模板、贡献指南、行为准则、安全约定、CHANGELOG。

## [1.0.0] - 2026-12-01

### 新增
- 从 C3C 双人协作产出迁移首个可用版本：CSV 校验、三份文档生成、HTML 统计看板。
- 规则与实现分离：`tuanwu_rules.py` 由团务搭档独立维护。
- 12 人模拟样例，预置 3 处异常用于回归验证。

[1.1.0]: https://github.com/Raymond-Lao/tuanwu-material-assistant/releases/tag/v1.1.0
[1.0.0]: https://github.com/Raymond-Lao/tuanwu-material-assistant/releases/tag/v1.0.0
