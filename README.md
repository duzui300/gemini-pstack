# gemini-pstack (Personal Adaptation)

本仓库是 [`klarkxy/gemini-pstack`](https://github.com/klarkxy/gemini-pstack)（基于 Lauren Tan 的 [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack) 适配 Gemini App）的**个人定制版（Personal Adaptation）**。

基础架构、24 条工程原则、常规命令（含上游 `review-loop` 等）、安装方式与完整英文/中文文档请直接参考上游 [`klarkxy/gemini-pstack`](https://github.com/klarkxy/gemini-pstack)。下文仅列出本仓库在上游基础上所做的定制改动。

## 个人定制改动清单（Delta vs. Upstream）

1. **云端沙盒高速拉取参考文档（`skills/pstack/SKILL.md`）**
   - 在 `Resource Loading Rules` 中将主加载路径改为从 `duzui300/gemini-pstack` 直接下载解压到沙盒 `/tmp/pstack-refs`，绕过 Gemini App 多文件技能存储的权限报错，保留 `get_skill_resources` 与 GitHub MCP 作为降级回退。
   - 保留多步任务以“通读 `references/principles.md`”作为 `task.md` 首项的约束，并在命令速查表与路由表中接入以下 2 个个人工程工作流。

2. **新增 `pstack my-poteto` / `/my-poteto`（`skills/pstack/references/workflows/my-poteto.md`）**
   - 完整 7 阶段端到端工程流水线：原则先行 `task.md` -> 问题界定 -> 调查 -> 测试契约 -> 逐单元验证实现 -> 强制并行 `no-comments` + 3 视角 `interrogate` 审查 -> 缺陷修复、文档更新与交接。

3. **新增 `pstack loopoteto` / `/loopoteto`（`skills/pstack/references/workflows/loopoteto.md`）**
   - 单命令自治“实现 -> 沙盒验证 -> 冷启动双子代理对抗审查 -> 自动唤醒修复再验证（最多 2 轮）”闭环，带强制 `Automated Review Receipt` 输出门禁。
   - 补充 `@Desktop Commander` 本地执行与云端 `invoke_subagent` 的中继协议（Relay Protocol），避免子代理回调卸载本地 MCP 工具。

> 注：原有的多轨学术文献调研工作流（`research`）已迁移至 [`duzui300/DuzuisResearchSkill`](https://github.com/duzui300/DuzuisResearchSkill)，作为独立技能 `prior-investigation` 维护，使本仓库保持纯粹的软件工程定位。

## 本地结构校验

```sh
python3 tools/validate.py
```

## 开源协议

MIT 许可证，承袭自 [`klarkxy/gemini-pstack`](https://github.com/klarkxy/gemini-pstack) 与 [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack)。详见 [`LICENSE`](LICENSE) 与 [`skills/pstack/references/NOTICE.md`](skills/pstack/references/NOTICE.md)。
