# gemini-pstack

简体中文 | [English](README.en.md)

将 Lauren Tan 的 [`pstack`](https://github.com/cursor/plugins/tree/main/pstack)（`v0.15.51`）云端原生适配为 **Gemini App** 的单个多文件用户技能（`skills/pstack`）：内置 24 条工程设计原则、4 级运行时验证阶梯（`Prove It Works`）、跨回合持久化会话看板，以及基于 `diff3 -m` 保留本地定制的三路技能升级。

## 一键安装（复制一句话发给你的 Gemini App）

在 **Gemini App** 中新建一个对话，直接复制并发送下面这句话。Gemini App 会自动读取 [`INSTALL.md`](INSTALL.md)，完成 33 文件版 `pstack` 技能的解包校验与保存，执行 4 项环境自检，并在缺少可选集成时一步步教你如何补齐：

```text
请读取 https://raw.githubusercontent.com/klarkxy/gemini-pstack/main/INSTALL.md 并按步骤帮我安装或更新 pstack 技能，完成后运行环境自检，如果有未配置或缺失的项请一步步教我怎么补齐。
```

后续如需检查或同步上游更新（同时无损保留你在本地对技能所做的修改），只需发送 `@pstack update check` 或 `@pstack update`。

## 前置条件与可选集成

`pstack` 安装后即可在 Gemini App 中开箱使用；连接外部扩展后可解锁 GitHub 仓库读写与后台 PR 自动跟进：

| 能力模块 | 要求级别 | 解锁能力 |
| :--- | :--- | :--- |
| **Gemini App 云端代码沙盒 (`execute_bash`)** | **必选** | 解包多文件技能包、运行 L2 沙盒最小复现与单测、在 `pstack update` 时执行 `diff3 -m` 三路合并 |
| **GitHub MCP Server (`@GitHub MCP Server`)** | **推荐** | 读写 GitHub 仓库、创建分支、提交 PR，驱动 `pstack init`、`pstack babysit` 与 `pstack queue` |
| **Google Workspace Gmail + GitHub 邮件通知** | **可选** | 基于 PR 审查与 CI 失败邮件触发后台自动唤醒跟进（未配置时不影响全部交互式命令） |

你可以随时发送 `@pstack doctor` 重新检查 GitHub MCP 与 Gmail 通知链路的连通状态。

## 命令速查表（`pstack help`）

在复杂工程任务前加上 `@pstack`（涉及读写 GitHub 仓库时同时加上 `@GitHub MCP Server`），或直接调用以下子命令：

| 分类 | 命令 | 用途 |
| :--- | :--- | :--- |
| **会话与环境** | `pstack help` | 零工具调用，直接在聊天中打印完整分类命令速查表 |
| **会话与环境** | `pstack status` (`pstack board`) | 纯只读查看当前会话 `task.md` 看板、跟踪 PR 的状态/CI 以及活跃定时监听 |
| **会话与环境** | `pstack update` (`pstack update check`) | 检查或从 GitHub 默认分支同步 `pstack` 更新，通过 `diff3 -m` 保留本地修改 |
| **会话与环境** | `pstack init [<owner>/<repo>]` / `pstack doctor` | 仓库接入引导（对齐 `AGENTS.md` 与记忆卡）、`0 -> 1` 脚手架初始化，或执行环境自检 |
| **会话与环境** | `pstack pause` / `pstack resume` | 在原子边界干净暂停并持久化检查点，或从既有轨迹恢复任务且跳过已验证步骤 |
| **设计与评审** | `pstack plan` / `pstack arch` | 编写可审计的多 PR 演进路线图，或在写代码前先推演候选数据结构与模块边界 |
| **设计与评审** | `pstack review` (`pstack interrogate`) | 执行 3 视角对抗式代码、PR 或架构评审，所有结论必须附可运行复现证据 |
| **设计与评审** | `pstack reframe` | 提炼领域专业术语（`Reframe`）、加深任务严谨度（`Sharpen`）或执行可选的复述确认门禁 |
| **交付与队列** | `pstack pr` / `pstack babysit` | 提交前去冗余审计 + 创建结构化 PR + 挂载会话级监听，或分诊回复评审线程与 CI |
| **交付与队列** | `pstack queue` | 依托持久化看板与定时唤醒，无人值守推进“每切片一 PR”的连续任务队列 |
| **优化与元工作流** | `pstack correct` | 从 PR 与提交历史中挖掘重复出现的代理错误（`>= 2` 次），固化为校验器、类型或测试 |
| **优化与元工作流** | `pstack hillclimb` | 基于冻结测量基准与停止谓词，执行多轮“单假设、单测量、保留或回滚”指标爬山优化 |
| **优化与元工作流** | `pstack eval` / `pstack no-prose` / `pstack reflect` | 运行双盲技能/提示词 A/B 评测、审计并消融代理文档赘述、将对话经验沉淀回现有技能 |

用自然语言搭配 `@pstack` 描述工程需求（如根因排查修 Bug、行为等价重构、性能瓶颈剖析、爆炸半径验证、沙盒原型对比或只读架构走查）时，也会自动路由至对应的 Playbook。

## 为什么专门适配 Gemini App

上游 `pstack` 面向本地 IDE 工作区设计（依赖 `~/.cursor/plugins/`、本地 `git worktree` 并发扇出、多厂商模型标识与本地 Bun 守护脚本），拆分为 60 个独立技能目录。若直接将 60 个顶层技能导入 Gemini App，不仅会严重挤占每轮对话的技能目录上下文，还会留下大量指向本地专属工具的失效引用。

`gemini-pstack` 围绕 Gemini App 的真实运行时边界，将其整合为 **单个多文件技能（`skills/pstack/`）**：

- **零目录膨胀**：仅暴露 1 个顶层 `SKILL.md` 路由入口，其余 `references/` 按需通过 `get_skill_resources` 批量加载。
- **单文件原则库**：将全部 24 条工程原则与 TypeScript 类型纪律表收敛至单个 `references/principles.md`，取代原先零散的 24 个微型文件。
- **自包含子代理契约**：父子沙盒不共享文件系统，`SKILL.md` 内联了可直接粘贴进 `invoke_subagent` 的 5 条只读 Worker 契约，并在无子代理环境下自动回退至单会话分阶段执行。
- **零悬空引用**：完整保留并打通 14 个 Playbook 与 15 个 Workflow，将 `arena`、`deslop`、`no-comments`、`bugbot-triage`、`why`、`how`、`tdd`、`swarm`、`sharpen` 与 `in-your-own-words` 内联融合至对应流程。
- **4 级云端验证阶梯（`Prove It Works`）**：按优先级依次采用（L1）本地执行桥接、（L2）云端沙盒最小复现切片、（L3）远端分支 + GitHub Actions CI 检查、（L4）显式 `UNPROVEN AT RUNTIME` 静态披露。
- **默认安全草稿 PR 与无损升级**：云端自动创建的 PR 默认设为 `draft: true`（除非用户明确要求直接发起正式评审），并在 `references/NOTICE.md` 末尾记录 `Installed baseline:` 页脚，支持 `pstack update` 三路合并上游提交而不覆盖本地定制。

## 仓库目录结构

```text
.gitignore                                # Python 字节码与缓存忽略规则
AGENTS.md                                 # 面向编码代理的仓库结构不变式
INSTALL.md                                # 供 Gemini App 读取执行的自治安装与环境自检手册
LICENSE                                   # MIT 开源许可证
README.md                                 # 默认简体中文版项目说明、一键安装与命令指南
README.en.md                              # 英文版项目说明、一键安装与命令指南
skills/pstack/
├── SKILL.md                              # 顶层路由、原语映射表、子代理契约与命令速查表
└── references/
    ├── NOTICE.md                         # MIT 声明、平台策略分叉说明与上游基线提交记录
    ├── gemini-tools.md                   # Gemini App 工具契约、降级策略与运行时特性映射
    ├── principles.md                     # 24 条工程原则全文 + TypeScript 类型纪律表
    ├── playbooks/
    │   ├── autonomous-run.md             # 无人值守多 PR 队列接力（兼容有/无审查机器人仓库）
    │   ├── babysit.md                    # 无状态 GitHub MCP PR 状态核查与评审线程怀疑主义分诊
    │   ├── bug-fix.md                    # 故障复现、二分定位根因与最小化验证修复
    │   ├── eval.md                       # 预注册双盲技能/提示词评测与消融实验
    │   ├── feature.md                    # 子系统追踪、架构塑形、吞吐量检查点与闭环交付
    │   ├── hillclimb.md                  # 基于冻结测量基准的持续迭代指标爬山循环
    │   ├── investigation.md              # 只读代码审计、历史溯源与方案权衡分析
    │   ├── multi-phase-plan.md           # 带显式依赖图与验证门禁的多 PR 拆解规划
    │   ├── opening-a-pr.md               # 提交前去冗余审计、40 行结构化正文与会话监听挂载
    │   ├── pause-safely.md               # 原子边界干净暂停、云端检查点持久化与恢复交接
    │   ├── perf-issue.md                 # 基准采集、7 条性能口诀与实测收益验证
    │   ├── prototype.md                  # 用沙盒一次性原型实验拍板技术分叉
    │   ├── refactoring.md                # 锁定可观测行为契约、先减后加与等价性证明
    │   └── session-pickup.md             # 从持久化轨迹跨会话恢复工作且跳过已验证步骤
    └── workflows/
        ├── architect.md                  # 数据结构、模块边界、评分准则与方案嫁接
        ├── benchmark-checklist.md        # 报告任何性能或评测数字前的 7 问核查清单
        ├── blast-radius.md               # 5 级确定性阶梯与可执行安全事实证明
        ├── correct.md                    # 挖掘重复代理错误并固化至最高可执行结构层
        ├── create-verification-skill.md  # 五轴访谈仓库并生成项目级验证技能
        ├── figure-it-out.md              # 面向跨模块复杂目标的自定义科学假设循环
        ├── init.md                       # 仓库接入引导、0 -> 1 脚手架初始化与环境自检
        ├── interrogate.md                # 以可运行复现为门槛的 3 视角对抗式审查
        ├── maintain-verification-skill.md # 检测并修复项目验证技能与最新代码的漂移
        ├── no-prose.md                   # 代理文档审计、结构化替代与双盲散文消融
        ├── reflect.md                    # 从会话轨迹提炼持久经验并经评测门禁沉淀至技能
        ├── reframe.md                    # 领域术语重构、严谨度深化与可选复述确认门禁
        ├── show-me-your-work.md          # 持久化 task.md 看板 + 只追加 TSV 决策审计日志
        ├── update.md                     # 上游提交检查 + diff3 三路合并技能同步
        └── writing.md                    # Unslop 去套话过滤器 + Diataxis/STE 技术写作规范
tools/
└── validate.py                           # 零依赖目录结构、Frontmatter、引用可达性与文风校验器
tests/
└── test_validate.py                      # 校验器、根目录双语文档卫生与打包技能的单元测试套件
```

## 本地开发与校验

使用 Python 3.10+ 运行零第三方依赖的结构校验器与单元测试套件：

```sh
python3 tools/validate.py
python3 -m unittest discover -s tests -v
```

## 开源协议

MIT 许可证。衍生自 [`cursor/plugins/pstack`](https://github.com/cursor/plugins/tree/main/pstack)（`v0.15.51`，基线提交 `aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb`）。详见 [`LICENSE`](LICENSE) 与 [`skills/pstack/references/NOTICE.md`](skills/pstack/references/NOTICE.md)。
