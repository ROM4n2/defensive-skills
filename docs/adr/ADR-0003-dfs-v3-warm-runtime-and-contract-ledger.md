---
title: "ADR-0003: DFS 3.0 温热运行时、机械门禁下沉与超薄 JSON 契约账本"
created: 2026-11-21
updated: 2026-11-21
type: project
tags:
  - category/project
  - topic/adr
  - topic/architecture
  - topic/multi-agent
  - topic/skills
  - topic/harness-engineering
status: stable
audience: both
authority: synthetic
claim_risk: low
review_status: reviewed
---

# ADR-0003: DFS 3.0 温热运行时、机械门禁下沉与超薄 JSON 契约账本

## 1. Context and Problem Statement

DFS v2 运行时存在四重乘法 Token 税：
1. `dfs-plan` 强制 `2~5` 分钟微任务切片与大段复制粘贴的 `Subagent Prompt Scaffold`；
2. `dfs-exec` 的 `Hard Escalation Trigger` 将所有触碰生产源码的任务强制打入 Tier 2 Maker-Checker，导致每微步冷启动 Builder + Reviewer（销毁 90%+ Prefix Cache 复用并引入 3×–15× 多代理通信开销）；
3. `dfs-review`（Red Cards 1–5 / Yellow Cards 1–4）重复花费 LLM Token 审计已被 `dfs-bootstrap`（`check_repo_hygiene.py`、`check_repo_structure.py`）和项目门禁（如 `pr_gate.py`）在 0 Token 拦截的规则；`dfs-pipeline` 在 Stage 6 逐任务审查后于 Stage 8 再跑 `dfs-team`（实测 ~3.4x 读取放大）；
4. `dfs-tdd` 强制常规逻辑手工执行“改坏源码→复跑→还原”的变异体操，拉长推理轮次。

## 2. Decision Outcome

通过 `/dfs-grill`（`Q1=B, Q2=B, Q3=B, Q4=B, Q5`）锁定 DFS 3.0 核心架构：

1. **执行拓扑倒转（温热单主线 + 终点 1 次只读裁判）**：
   - 默认在单一隔离分支内由主线程保持 Prefix Cache 连续完成契约测试与实现；
   - 仅在里程碑/PR 终点派发 **1 次**冷上下文、物理只读的 Evaluator（`/dfs-review`）；
   - 仅当同一缺陷连续 `2` 轮未收敛、上下文接近劣化（`>60%`）或任务真正存在互斥文件并发子域时，才级联升级至 `/dfs-orchestrate`。
2. **契约前置与 0-Token 机械门禁下沉**：
   - 规划改为双轨制：`Track S/M`（`<= 5` 文件）走内联契约（跳过重型 `implementation_plan.md`），`Track L` 产出精简里程碑合同 + 超薄 JSON 契约账本；
   - 取消常规逻辑的手工改坏变异体操，将变异/反证探针精准聚焦于「首跑意外绿灯」及四类高危不变量（去重防重复、状态机转移、错误分类宽度、人类输入解析/SSOT 数值）；
   - 将 Red Cards 1–5 与 Yellow Card 1 下沉为本地脚本与 `verify-stop` 钩子（0 LLM Token），只读 Evaluator 专攻语义盲区（Red Cards 6–10）。
3. **超薄 JSON 契约账本（`.vault-exec-ledger.json` v3.0.0）**：
   - 保留已写入全局 `.gitignore` 的 `.vault-exec-ledger.json` 路径；
   - 采用 Anthropic `passes: false` 默认失败契约，只存 `schema_version`、`branch`、`gate_cmd`、`rework_limit` 及各里程碑的 `files_allow`、`test_cmd`、`risk_tags`、`eval_required`、`rework_count`、`gate_receipt`（`<= 200` 字符摘要 + `sha256`）与 `eval_verdict`；
   - `vault_exec_state.py` 新增 `gate`、`amend-scope`、`eval-pass` 与 `verify-stop`（`Stop`/`TaskCompleted` 钩子，脏工作区未过关返回 exit 2 硬阻断），并在 Windows `cmd.exe` 下归一化可执行命令正斜杠（`_normalize_windows_cmd`）。
4. **29 技能收敛与渐进披露红线**：
   - 核心引擎重编 4 个（`dfs-plan` / `dfs-exec` / `dfs-tdd` / `dfs-review`），过渡别名/降级 2 个（`dfs-pipeline` / `dfs-team`），接线瘦身 5 个（`dfs` / `dfs-orchestrate` / `dfs-handoff` / `dfs-bootstrap` / `dfs-gate`），轻量指针同步 7 个，其余 11 个垂直技能不动；
   - 删除冗余模板 `dfs-exec/templates/reviewer-prompt.md`，全系重构 `SKILL.md` 严守 `<= 120` 行 / `<= 8500` 字节。

## 3. Empirical Ablation Evidence (`coKernel` ADR-0027 Specimens, 2026-11-21)

在隔离临时 worktree 中剥离 `implementation_plan.md` 后见之明剧透后，对 `coKernel` 两项历史特性提交进行对照与双盲终审（4 位独立只读 Evaluator 盲审 `A-X/A-Y` 与 `B-X/B-Y`）：

| 度量项 | 样本 A (DFS 3.0, SQLite 795L) | 样本 A (历史 v2 `b6bf80b`, 542L) | 样本 B (DFS 3.0, Mobile/Kotlin 322L) | 样本 B (历史 v2 `18a201b`, 129L) |
|---|---|---|---|---|
| **实现轮次 / 工具调用** | 109 turns / 207 tools | `UNKNOWN`（按计划属 6-Task 多代理流程） | 61 turns / 104 tools | `UNKNOWN` |
| **实现期子代理派发** | **0 次**（Prefix Cache **98.25%**） | Tasks 1–5 均独立 Builder+Reviewer | **0 次**（Prefix Cache **97.25%**） | Tasks 1–5 均独立 Builder+Reviewer |
| **终点只读裁判** | 1 次（18 turns，未缓存 `154K`） | 同上 | 1 次（24 turns，未缓存 `226K`） | 同上 |
| **机械门禁 (`pr_gate.py`)** | `17/18 PASS`（仅 `test_baseline` 因跨区基线隔离未改） | — | **`18/18 PASS`**（含 AAR + Gradle） | `18/18 PASS` |
| **双盲终审 Red Cards** | **`APPROVED WITH NOTES` (0 Red)** | **`REJECTED` (5 Red Cards)** | **`REJECTED` (2 Red Cards)**（抓出剩余测试同义反复与 `EISDIR`） | **`REJECTED` (2 Red Cards)**（漏掉全部边界错误分类与负向测试） |

- **实证结论**：单次 18~24 轮冷启动子代理的未缓存输入（`154K–238K`）即可达整个 61 轮温热 Builder（`334K`）的 46%–71%；温热单主线守住了 97%+ 缓存命中率，而样本 B 中唯一终点冷裁判独立拦出 Builder 自欺盲区，验证了“实现温热化 + 门禁脚本化 + 终点 1 次只读裁判”为不可再省的最小闭环。

## 4. Related
- [[01-Rules/SKILL-AUTHORING-SPEC]] §7.2
- [[05-Tools/SKILL-REGISTRY]] §2.1
- [[06-Sources/Papers/HARNESS-ENGINEERING-ELEVEN-SYSTEMS]]
- [[01-Rules/CODING-AGENT-HARNESS-PIONEER-PRACTICES]]
