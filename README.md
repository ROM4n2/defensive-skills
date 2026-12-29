<div align="center">

# Defensive Skills (DFS)

**面向 AI 编码代理的 9 个正交 Markdown 技能 · 语义决策 + 隐形机械门禁**

[![Version](https://img.shields.io/badge/version-v5.0.0-blue?style=flat-square)](https://github.com/ROM4n2/defensive-skills/releases)
![Skills](https://img.shields.io/badge/skills-9%20Orthogonal-teal?style=flat-square)
![Context Budget](https://img.shields.io/badge/context%20budget-%3C%3D%20120%20Lines-6e40c9?style=flat-square)
[![Runtime](https://img.shields.io/badge/runtime-defensive--cli-orange?style=flat-square)](https://github.com/ROM4n2/defensive-cli)
[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)

**简体中文** | [English](README.en.md)

</div>

> [!NOTE]
> v4.1 起技能只负责**语义层**：意图路由、问题拆解、根因推理、安全边界与不可逆操作确认。
> 测试回执、受保护路径、Diff 预算、跳测标记与泄漏扫描全部交给
> [**`defensive-cli`**](https://github.com/ROM4n2/defensive-cli)（Go 单二进制 `dfs-cli` v5.0+）的 Git / Stop 钩子在后台完成——
> 技能里不再有账本状态机、文件白名单，也没有需要背诵的退出码表。

---

## 架构与渐进式披露

```mermaid
flowchart TD
    L0["L0 意图路由 (&lt; 1,500 tokens)<br/>复合意图优先级: debug -&gt; spec -&gt; plan -&gt; exec -&gt; review"]

    L0 --> Auto["自动路由（日常研发闭环）<br/>dfs-spec · dfs-plan · dfs-exec · dfs-debug · dfs-review"]
    L0 --> Slash["显式/斜杠触发（治理与专项）<br/>dfs-repo · dfs-ship · dfs-handoff · dfs-interview"]

    Auto --> Lazy["按需懒加载<br/>references/ &amp; templates/"]
    Slash --> Lazy

    Lazy --> Runtime["dfs-cli 隐形门禁<br/>run · check · handoff · receipt · install · inspect"]
```

---

## 职责边界

| 层 | 负责 | 不负责 |
|---|---|---|
| **技能（本仓库）** | 意图路由、问题拆解、根因推理、安全边界、不可逆操作人工确认 | 维护运行态、声明文件白名单、记忆退出码分支 |
| **独立验收（CI / Verifier）** | 针对候选提交执行仓库明确的验收标准，报告实际测试的 SHA 与结果 | 用 Builder 的快速回执代替验收，或自行授权合并 |
| **`dfs-cli`** | `dfs-cli run`（含 `--filter` / `--fresh` / `--acceptance`）树哈希回执、`dfs-cli check` 渐进门禁、`dfs-cli receipt`、`dfs-cli inspect`、`dfs-cli handoff`、`dfs-cli install` | 语义判断、架构取舍、代码审查结论 |

**代理侧日常规则**：开发时用 `dfs-cli run <target>` 快速反馈；有改动的回合结束前运行无目标的 `dfs-cli run`，更新 Stop 门禁使用的树哈希回执。定向测试通过不保证写入该回执。红了就修，不要跳过测试，也不要改配置绕过门禁；达到当前宿主的重试上限时报告未通过。

---

普通 `dfs-cli run` 是本地反馈，不是验收或合并许可；语义审查结论与独立验收分开记录。CLI 是否支持验收选项以实际 `--help` 为准，旧版走仓库既有验收命令或可信 CI，不试跑未知参数。详见[验收证据](dfs-review/references/acceptance.md)。

## 安装与验证

前置条件：Git、Python 3.11+。

### 安装技能

```bash
git clone https://github.com/ROM4n2/defensive-skills.git
cd defensive-skills

# 预览安装计划（不写入磁盘）
python install.py --target ~/.claude/skills --dry-run

# 安装到指定代理技能目录
python install.py --target ~/.claude/skills          # Claude Code
python install.py --target ~/.agents/skills          # Codex / OpenCode / Pi / 通用代理

# 常用参数：--pack core|all（core 为 8 个工程交付技能，不含 dfs-interview；默认 all 为全部 9 个）、
#          --mode copy|link（Windows 默认 copy，Unix 默认 link）、--force（覆盖已有目录）
# 显式工作流技能（dfs-repo/dfs-ship/dfs-handoff/dfs-interview）建议通过 /slash 或明确请求触发；
# 不支持 disable-model-invocation 的客户端依赖各自精简后的 description 避免日常误触发。
```

**安装完整性。** 请先从可信来源检出已审查的版本或发布标签。安装与 `--dry-run`
均在写入目标前校验全部 9 个技能、完整文件清单和 SHA-256（包括未选入 core 的技能），
发现未知/缺失/被修改的文件、额外目录或链接（含 Windows junction）即拒绝。
`--force` 不绕过校验；安装器不会自动重建清单或执行技能所附脚本。
清单只证明本地文件与所选版本一致，不能认证攻击者同时控制的代码与清单。
`copy` 安装使用已校验的文件内容；`link` 指向可变的工作树，只保证安装时校验，
重视隔离时优先 copy。请勿把不可信仓库交给安装器，也不要为绕过错误而刷新清单。
维护者审查技能改动后运行 `python skill_integrity.py --refresh`，将清单与改动一起提交；
SSOT 同步会生成清单，CI 自检能发现陈旧清单。

### 安装门禁（可选但推荐）

从 [defensive-cli Releases](https://github.com/ROM4n2/defensive-cli/releases/latest) 下载对应平台 Go 单二进制并校验 `SHA256SUMS` 后放入 `PATH`（或用 Go 安装）：

```bash
go install github.com/ROM4n2/defensive-cli/cmd/dfs-cli@latest

dfs-cli install --dry-run          # 预览：overlay pre-commit 钩子 + 转发原有钩子
# 按宿主选择一条：
dfs-cli install --agent claude     # Claude Code Stop 钩子
dfs-cli install --agent pi         # Pi 项目扩展（dfs-cli v5.0+，dfs-stop/1 四态）
```

Pi 在确认信任该项目的扩展后，重新加载扩展或重启会话。技能与门禁分别安装；详见 [Pi 接入与结果判定](dfs-repo/references/bootstrap.md#pi-stop-integration)。

### 运行仓库自检

```bash
python -m pytest tests/ -q
dfs-cli check --mode ci
```

---

## 技能清单（9 个）

> [!IMPORTANT]
> 9 个技能均为独立 Tier-A 技能，无外部硬依赖；安装 `dfs-cli` 后机械门禁自动生效，未安装时技能仍可独立使用。

| Skill | 用途 |
|---|---|
| `dfs-debug` | 以物理证据定位根因：可复现故障、性能剖析、数据竞争、SQL 慢查询与线上事故处置。 |
| `dfs-exec` | 按已锁定契约实现功能、契约优先 TDD 或纯结构重构；最小改动，每轮结束前跑通验证。 |
| `dfs-handoff` | 核对 git 状态与测试回执，原子轮转 `.dfs/handoff.md`，输出紧凑续接卡片。 |
| `dfs-interview` | 严格只读的 1v1 技术面试模拟与苏格拉底式系统设计答辩。 |
| `dfs-plan` | 只读审计仓库，在改码前锁定接口契约、测试清单与每阶段验证目标。 |
| `dfs-repo` | 仓库治理：overlay 钩子安装、代码库建档、worktree 清理与机械门禁固化。 |
| `dfs-review` | 严格只读的语义 diff 审查、物理证据核验与测试真实性审计。 |
| `dfs-ship` | 零停机数据库迁移（5 条高危 DDL 自审）、依赖升级风险评估与语义发布。 |
| `dfs-spec` | 问题重塑与深度锐化、澄清模糊需求、压测架构权衡、外部库调研与 ADR 记录。 |

---

## 仓库结构

- [`install.py`](install.py)：把 9 个技能安装到任意 harness 技能目录（`link` / `copy`）。
- [`scripts/sync_from_ssot.py`](scripts/sync_from_ssot.py)：从上游 SSOT 单向同步技能、LF 归一化、泄漏扫描并执行 `dfs-cli check --mode ci`。
- [`scripts/README.md`](scripts/README.md)：脚本说明（本仓库不再随附任何门禁脚本副本）。
- [`tests/`](tests/)：README 与技能树一致性、文档链接、同步脚本等回归测试。

---

## License

MIT，见 [`LICENSE`](LICENSE)。
