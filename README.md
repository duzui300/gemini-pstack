# gemini-pstack (Personal Adaptation)

本仓库是 [`klarkxy/gemini-pstack`](https://github.com/klarkxy/gemini-pstack)（基于 Lauren Tan 的 [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack) 适配 Gemini App）的**个人定制版（Personal Adaptation）**。

基础架构、24 条工程原则、常规命令、安装方式与完整英文/中文文档请直接参考上游 [`klarkxy/gemini-pstack`](https://github.com/klarkxy/gemini-pstack)。下文仅列出本仓库在上游基础上所做的定制改动。

## 个人定制改动清单（Delta vs. Upstream）

1. **云端沙盒高速拉取参考文档（`skills/pstack/SKILL.md`）**
   - 在 `Resource Loading Rules` 中将主加载路径改为从 `duzui300/gemini-pstack` 直接下载解压到沙盒 `/tmp/pstack-refs`，绕过 Gemini App 多文件技能存储的权限报错，保留 `get_skill_resources` 与 GitHub MCP 作为降级回退。
   - 在命令速查表与路由表中接入以下 3 个个人工作流。

2. **新增 `pstack my-poteto` / `/my-poteto`（`skills/pstack/references/workflows/my-poteto.md`）**
   - 完整 7 阶段端到端工程流水线：原则先行 `task.md` -> 问题界定 -> 调查 -> 测试契约 -> 逐单元验证实现 -> 强制并行 `no-comments` + 3 视角 `interrogate` 审查 -> 缺陷修复、文档更新与交接。

3. **新增 `pstack loopoteto` / `/loopoteto`（`skills/pstack/references/workflows/loopoteto.md`）**
   - 单命令自治“实现 -> 沙盒验证 -> 冷启动双子代理对抗审查 -> 自动唤醒修复再验证（最多 2 轮）”闭环，带强制 `Automated Review Receipt` 输出门禁。
   - 补充 `@Desktop Commander` 本地执行与云端 `invoke_subagent` 的中继协议（Relay Protocol），避免子代理回调卸载本地 MCP 工具。

4. **新增并升级 `pstack research` / `/research`（`skills/pstack/references/workflows/research.md`）**
   - 多轨科研与技术文献深度调研工作流：Phase 0 串行术语对齐与互斥分轨 -> Phase 1 并行派发 `A1..An` + 独立红队 `B` + 开源工程 `C` 只读子代理返回结构化证据卡 -> Phase 2 冲突审计与可选 1 轮补漏 -> Phase 3 输出标准化的 **4 文件研究套件**：
     - `00_README.md`：目录导航与阅读顺序；
     - `01_<topic>_report.md`：9 节主研究报告（前提重构、研究切入点地图、分轨机制详述、红队三向混淆解耦、实验蓝图摘要、高价值选题、表格化 `Research Coverage Receipt` 与核心文献索引）；
     - `02_literature_evidence_matrix.md`：按轨道整理的完整一手文献与开源工具证据矩阵；
     - `03_experiment_protocol_and_probes.md`：单卡可复现实验协议、防泄漏受控模板、探针指标、2x2x2 解耦矩阵与带止损门控的递进实验（从 1 至 2 小时 MVP 起步）。
   - 强制所有论断按 `[Verified]` / `[Inferred]` 分级标注，未核对细节显式标为 `待核对原文`。

## 本地结构校验

```sh
python3 tools/validate.py
```

## 开源协议

MIT 许可证，承袭自 [`klarkxy/gemini-pstack`](https://github.com/klarkxy/gemini-pstack) 与 [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack)。详见 [`LICENSE`](LICENSE) 与 [`skills/pstack/references/NOTICE.md`](skills/pstack/references/NOTICE.md)。
