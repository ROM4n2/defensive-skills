# Defensive Skills (DFS v4.0)

[English](README.en.md)

9 个面向编码代理的正交 Markdown 技能，支持独立软治理与 `dfs-cli` 确定性硬门禁两种运行模式。

## 运行模式

1. **独立软治理模式（Standalone）**：直接通过 `install.py` 或手动复制将 9 个 `dfs-*` 目录安装到 `.claude/skills/` 或 `.agents/skills/`，无需任何外部二进制即可提供完整工作流规范与模板。
2. **完整确定性门禁模式（`dfs-cli` v4.0+ 联动）**：搭配 `dfs-cli` v4.0+ 使用时，启用状态机账本（`.dfs/ledger.json`）、`<base>..HEAD` 作用域守卫、树哈希绑定的门禁回执（receipt）、fail-closed Git 钩子以及 `leak-check` 防泄漏检查。

## 安装与验证

前置条件：Git、Python 3.11+。

```bash
git clone https://github.com/ROM4n2/defensive-skills.git
cd defensive-skills
python install.py --target <你的技能目录>   # 例如 ~/.claude/skills 或 .agents/skills
python -m pytest tests/ -q
python scripts/check_repo_hygiene.py
python scripts/check_repo_structure.py
```

安装器参数：`--mode copy|link`、`--force`、`--dry-run`。

## 技能清单（9 个）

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

## 仓库门禁

- [`scripts/check_repo_hygiene.py`](scripts/check_repo_hygiene.py)：文件大小、模块行数、硬编码本机路径、合并冲突标记与 AST 语法检查。
- [`scripts/check_repo_structure.py`](scripts/check_repo_structure.py)：循环依赖、扇出、函数长度、嵌套深度、类方法数与占位符检查。
- [`scripts/README.md`](scripts/README.md)：仓库内置门禁脚本说明。

## License

MIT，见 [`LICENSE`](LICENSE)。
