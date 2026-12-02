# 贡献指南 · CONTRIBUTING

谢谢你想让这个工具对更多书院/社团有用。这里给的是**能直接照做**的步骤，不假设你一定会写代码。

---

## 你最可能贡献的三类内容

| 你是 | 可以贡献 | 不用会写代码吗 |
|---|---|---|
| 团务老师 / 组织部干事 | 改规则口径、补模板文案、指出措辞错误 | 可以不会，改 `tuanwu_rules.py` 顶部常量或 `templates/*.md` 即可 |
| 同学 / 使用者 | 报 Bug、提需求、补示例数据（必须脱敏） | 可以不会，用 Issue 模板提交 |
| 开发者 | 加测试、优化输出、完善 CI | 会 Python 更好 |

---

## 本地跑起来

```bash
git clone https://github.com/Raymond-Lao/tuanwu-material-assistant.git
cd tuanwu-material-assistant
python tuanwu_assistant.py                       # 跑样例
python -m unittest discover -s tests -v          # 跑测试
```

只需要 Python 3.9+，**不用 pip install 任何包**。

---

## 提交改动的流程

```bash
git checkout -b feat/你的改动名
# 修改文件
python -m unittest discover -s tests -v          # 必须绿
python tuanwu_assistant.py --check-only          # 必须退出码 0
git add 改动的文件
git commit -m "feat: 一句话说明改了什么"
git push origin feat/你的改动名
```

然后到 GitHub 上开 Pull Request，按 PR 模板填完。

### Commit 命名

- `feat:` 新功能 / 新模板
- `fix:` 修 bug
- `docs:` 只改文档
- `test:` 加测试
- `chore:` 仓库配置、CI、依赖

---

## 特别约定（请务必遵守）

1. **改规则先改规范原文**：`references/团务材料规范.md` 是上游，改完它再改 `tuanwu_rules.py`，并在 PR 里说明依据。
2. **不要提交真实团员数据**：只用脱敏样例。真实姓名/学号一律不要写进 CSV、截图或 Issue。
3. **新模板要配测试**：新增 `templates/*.md` 时，至少补一个端到端测试断言它能被渲染且措辞自检通过。
4. **保留署名**：`tuanwu_rules.py`、模板、README 的合作者署名不要删。二次开发请在 `ATTRIBUTION.md` 追加，而不是覆盖。
5. **措辞红线**：任何 PR 都不得让生成的文档出现"已确定""公示三天"等越权表述。

---

## 评审会看什么

- 改动是否一句话说得清？
- 测试是否覆盖了你改的那条路径？
- README / CHANGELOG 是否同步更新？
- 非技术同事能不能看懂你写的规则注释？

维护人会在 1–2 天内回复； Bug 类 Issue 优先处理。

---

> 本项目为学习型开源仓库，欢迎"第一次提 PR"的同学。看不懂流程就直接在 Issue 里问，我们用中文答。
