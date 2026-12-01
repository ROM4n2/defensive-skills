<div align="center">

# Defensive Skills (DFS v4.0)

**面向 AI 编码代理的 9 个正交 Markdown 技能 · 渐进式披露与确定性工程治理**

[![Version](https://img.shields.io/badge/version-v4.0.0-blue?style=flat-square)](https://github.com/ROM4n2/defensive-skills/releases/tag/v4.0.0)
![Skills](https://img.shields.io/badge/skills-9%20Orthogonal-teal?style=flat-square)
![Context Budget](https://img.shields.io/badge/context%20budget-%3C%3D%20120%20Lines-6e40c9?style=flat-square)
[![Runtime](https://img.shields.io/badge/runtime-defensive--cli-orange?style=flat-square)](https://github.com/ROM4n2/defensive-cli)
[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)

**简体中文** | [English](README.en.md)

</div>

> [!NOTE]
> **渐进式披露 + 确定性执行**：每个技能的 `SKILL.md` 严格控制在 120 行以内，仅在需要时按需加载 `references/` 与 `templates/`。搭配 [**`ROM4n2/defensive-cli`**](https://github.com/ROM4n2/defensive-cli)（`dfs-cli` v4.0+）使用时，所有工作流约束将从“软提示词引导”升级为退出码驱动的硬门禁。

---

## 架构与渐进式披露

```mermaid
flowchart TD
    L0["L0 意图路由 (&lt; 1,500 tokens)<br/>复合意图优先级: debug -&gt; spec -&gt; plan -&gt; exec -&gt; review"]

    L0 --> Auto["自动路由（日常研发闭环）<br/>dfs-spec · dfs-plan · dfs-exec · dfs-debug · dfs-review"]
    L0 --> Slash["显式/斜杠触发（治理与专项）<br/>dfs-repo · dfs-ship · dfs-handoff · dfs-interview"]

    Auto --> Lazy["按需懒加载<br/>references/ &amp; templates/"]
    Slash --> Lazy

    Lazy --> Runtime["defensive-cli (dfs-cli) 确定性执行<br/>.dfs/ledger.json · Scope Guard · Tree-Bound Gate · Fail-Closed Hooks"]
```

---

## 两种运行模式对比

| 对比维度 | 独立软治理模式（Standalone） | 完整联动模式（Paired with `dfs-cli` v4.0+） |
|---|---|---|
| **适用环境** | Claude Code / Codex / OpenCode / Antigravity，零外部二进制依赖 | 任意支持终端命令的编码代理 + 已安装 [`defensive-cli`](https://github.com/ROM4n2/defensive-cli) |
| **契约与状态追踪** | 通过技能指令与模板在会话内约束步骤 | `.dfs/ledger.json` 状态机（默认 `passes: false`），支持断点续传与归档 |
| **改动范围守卫** | 依赖代理自觉遵守计划白名单 | `dfs-cli gate` 基于 `<base_sha>..HEAD` 与工作区校验 `files_allow`，越界退出 `2` |
| **门禁与防假绿** | 要求代理执行测试并贴出原始输出 | `HEAD^{tree}` 内容绑定回执 + `eval-pass --commit` 可达性校验，`rework_limit` 超限退出 `3` |
| **防泄漏与 Git 钩子** | 提示词安全准则 | `dfs-cli repo init` 部署 Fail-Closed `overlay`/`owned` 钩子与 `leak-check` |

---

## 安装与验证

前置条件：Git、Python 3.11+。

### 使用 [`install.py`](install.py) 安装（推荐）

```bash
git clone https://github.com/ROM4n2/defensive-skills.git
cd defensive-skills

# 预览安装计划（不写入磁盘）
python install.py --target ~/.claude/skills --dry-run

# 安装到指定代理技能目录
python install.py --target ~/.claude/skills          # Claude Code
python install.py --target ~/.agents/skills          # Codex / OpenCode / 通用代理

# 常用参数：--mode copy|link（Windows 默认 copy，Unix 默认 link）、--force（覆盖已有目录）
```

### 手动复制安装

直接将仓库根目录下的 9 个 `dfs-*` 文件夹复制到目标目录：
- Claude Code：`.claude/skills/`（项目级）或 `~/.claude/skills/`（全局）
- Codex / 通用代理：`.agents/skills/`（项目级）或 `~/.agents/skills/`（全局）

### 运行仓库自检

```bash
python -m pytest tests/ -q
python scripts/check_repo_hygiene.py
python scripts/check_repo_structure.py
```

---

## 技能清单（9 个）

> [!IMPORTANT]
> 所有 9 个技能均为独立 Tier-A 技能，无外部硬依赖；安装 [`defensive-cli`](https://github.com/ROM4n2/defensive-cli) 后自动激活硬门禁命令。

| Skill | 用途 |
|---|---|
| `dfs-debug` | 诊断并修复可复现故障、堆栈跟踪、失败测试、性能瓶颈、SQL 慢查询、数据竞争与线上事故。 |
| `dfs-exec` | 按已锁定计划执行实现、契约优先测试（TDD）或纯结构重构，强制机械门禁。 |
| `dfs-handoff` | 核对 git 状态与 `.dfs/ledger.json`，轮转 `.dfs/handoff.md`，输出紧凑续接卡片。 |
| `dfs-interview` | 严格只读的 1v1 技术面试模拟与苏格拉底式系统设计答辩。 |
| `dfs-plan` | 只读审计仓库并在修改代码前锁定实现契约（文件白名单、接口、测试清单、验证命令）。 |
| `dfs-repo` | 初始化仓库治理与本地防泄漏钩子、代码库建档、清理遗留 worktree/分支、沉淀机械门禁。 |
| `dfs-review` | 严格只读的语义 diff 审查、物理证据核验与有界多域专家评审。 |
| `dfs-ship` | 零停机数据库迁移规划（Expand/Contract 与 DDL lint）、依赖升级风险评估与语义发布。 |
| `dfs-spec` | 澄清模糊需求、压测架构方案与权衡、外部库调研，以及在 `docs/adr/` 记录 ADR。 |

---

## 仓库门禁

- [`scripts/check_repo_hygiene.py`](scripts/check_repo_hygiene.py)：文件大小、模块行数、硬编码本机路径、合并冲突标记、纯 LF 换行与 AST 语法检查。
- [`scripts/check_repo_structure.py`](scripts/check_repo_structure.py)：循环依赖、扇出、函数长度、嵌套深度、类方法数与占位符检查。
- [`scripts/README.md`](scripts/README.md)：仓库内置门禁脚本说明。

---

## License

MIT，见 [`LICENSE`](LICENSE)。
