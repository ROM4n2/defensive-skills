---
title: "ADR-0002: Controlled Kanban Role Separation and DFS Microkernel Pilot"
created: 2026-10-28
updated: 2026-10-28
type: project
tags:
  - category/project
  - topic/adr
  - topic/architecture
  - topic/multi-agent
  - topic/skills
status: stable
audience: both
authority: synthetic
claim_risk: medium
review_status: unreviewed
---

# ADR-0002: Controlled Kanban Role Separation and DFS Microkernel Pilot

## 1. Context and Problem Statement

本决策同时覆盖三个相互依赖的问题：以强推理模型负责设计、以高性价比模型负责执行；验证 Hermes Kanban 能否承载长程、多角色异步工程；以 DFS 轻量化和微内核化作为首个真实试点。

截至 2026-10-28 的只读物理核查显示：

- 本机只有 `default` Profile；Gateway 正在运行；`default` Kanban board 为空。
- `kanban.dispatch_in_gateway=true`、`kanban.auto_decompose=true`、`kanban.default_assignee` 为空，全局及单 Profile 并发上限均未设置。
- `default` 主模型为 `auto/hy3`，Provider 为 `magpie`；MAGPIE 同时提供多个云端模型，OLLAMA 本地仅有 `qwen3.5:4b` 与嵌入模型。
- DFS 加载真值树 `~/.cc-switch/skills/` 实际含 29 个 `dfs-*` 技能；29 份 `SKILL.md` 合计 219,568 bytes。Vault 发布树 `skills/` 实际含 12 个 DFS 技能，因此两树不是字节镜像，注册表中的历史数量不能代替现场测量。
- Hermes 常态加载技能描述，技能正文按需加载；上述文件总量不是每轮对话的固定 Token 成本。

官方文档和本机源码确认：Kanban 原生提供持久 SQLite 队列、跨 Profile 分派、卡片级模型覆盖、父卡交接、独立 worktree、审查状态与运行记录；Profile 隔离配置、会话、记忆和技能，但不是文件系统沙箱。内置拆解器只使用 `auxiliary.kanban_decomposer` 和 Profile 名册/描述，不加载 `kanban.orchestrator_profile` 的角色提示词或技能。

因此，不能把“创建三个 Profile”误当成完整的权限隔离，也不能把“压缩全部技能文本”误当成行为升级。

## 2. Decision Drivers

- **人类控制权**：架构、任务 DAG、配置变更、执行投卡与正式发布必须存在显式人工闸门。
- **决策与执行解耦**：规格由 architect 统一决定；builder 不得重新发明兄弟卡共享契约；verifier 不得自验自修或直接发布。
- **原生能力优先**：复用 Kanban 的持久状态机、依赖门控、模型覆盖和审计记录，不新增编排协议或外部服务。
- **可复现模型分层**：试点期间固定 Provider 与具体模型 ID，避免 `auto/*` 路由变化污染前后对照。
- **行为优于篇幅**：DFS 2.0 必须同时证明行为无回归、结构契约完整、机械门禁有鉴别力；文本变短只是辅助指标。
- **单源与多树一致性**：私有加载树、Vault 发布树和各运行时投影不得各自漂移。
- **资源有界**：Windows 主机上的多 Agent 与重型验证必须限制并发，默认串行执行重型测试。

## 3. Considered Options

### 3.1 任务拆解与放行

- **Option A：显式 DAG，人工批准后建执行卡**
  - [NOTE] Pros：架构决策在并行施工前统一；保留人工审批；每张卡可携带完整契约。
  - [NOTE] Cons：比自动拆解多一次评审和建卡步骤。
- **Option B：内置 `triage` 自动拆解**
  - [NOTE] Pros：操作少，适合边界清楚的常规任务。
  - [NOTE] Cons：不加载 architect 的角色上下文；拆解与调度之间缺少本试点要求的强制人工闸门。

### 3.2 角色与模型拓扑

- **Option A：architect / builder / verifier 三个角色 Profile，模型按卡片覆盖**
  - [NOTE] Pros：角色权限、状态和审计边界清晰；模型可独立替换，无需按模型复制 Profile。
  - [NOTE] Cons：需要三份最小配置与凭据验证，增加初始设置成本。
- **Option B：单 Profile 或双 Profile**
  - [NOTE] Pros：设置较少。
  - [NOTE] Cons：决策、施工和验证容易重新混合，无法验证本试点的核心分工假设。

### 3.3 DFS 2.0 微内核边界

- **Option A：保留 29 个入口，收敛内部内核**
  - [NOTE] Pros：向下兼容；路由、共享契约和机械门禁成为内核，各技能作为按需能力包独立脱水。
  - [NOTE] Cons：仍需维护 29 个入口及其触发/反触发测试。
- **Option B：合并、重命名为少数大技能**
  - [NOTE] Pros：目录数量减少。
  - [NOTE] Cons：同时改变入口和内部结构，扩大回归面，并使试点无法隔离“脱水是否有效”这一变量。
- **Option C：只压缩文字**
  - [NOTE] Pros：改动表面最小。
  - [NOTE] Cons：可能把说教转移到 references，无法修复共享契约、角色越界和多树漂移。

### 3.4 试点范围

- **Option A：`dfs-grill` + `dfs-gate` 两项纵向切片**
  - [NOTE] Pros：同时覆盖流程型与机械门禁型技能；可以先建立旧/新对照，再推广。
  - [NOTE] Cons：不能直接证明其余 27 个技能也会改善。
- **Option B：一次改写全部 29 个**
  - [NOTE] Pros：一次性覆盖全库。
  - [NOTE] Cons：行为回归、发布漂移和审查负载集中在末尾，失败时难以定位。

### 3.5 模型映射

- **Option A：固定 `provider=magpie` 和具体模型 ID，先做同题小型基准**
  - [NOTE] Pros：角色模型可复现；可用同一组任务比较质量、时延和成本；OLLAMA 可保留为离线对照。
  - [NOTE] Cons：需要一次基准测试和显式维护模型映射。
- **Option B：优先 `auto/*` 动态路由**
  - [NOTE] Pros：省去手工选择。
  - [NOTE] Cons：实际承接模型可能变化，削弱旧/新对照和故障归因。
- **Option C：主要角色使用本地 4B**
  - [NOTE] Pros：离线、低边际调用成本。
  - [NOTE] Cons：无法代表云端强弱模型分工，且本地资源约束会影响长程验证。

### 3.6 验收与发布

- **Option A：行为对照、结构/突变门禁、人工发布三重闸门**
  - [NOTE] Pros：防止“文本变短但能力退化”；防止 verifier 自批自发；保留最终回滚控制。
  - [NOTE] Cons：发布速度较慢，需要维护行为 fixtures 和证据。
- **Option B：字节下降且原测试通过即自动发布**
  - [NOTE] Pros：流程短。
  - [NOTE] Cons：原测试可能只覆盖结构，无法发现触发、推理和跨树行为回归。

## 4. Decision Outcome

选择各项 Option A，形成以下闭环：

```text
人工确认架构
  -> architect 提交模型基准、验收契约与显式 DAG
  -> 人工批准 DAG
  -> builder 在隔离工作区实施 dfs-grill / dfs-gate 纵向切片
  -> 下游 verifier 卡在干净副本独立复核
  -> 人工批准发布
  -> 同步各目标树并分别验证
  -> 另行评审是否推广到其余 27 个技能
```

### 4.1 Kanban 控制面

1. 使用独立试点 board；不改动现有 `default` board 的数据。
2. 保留全局 `kanban.auto_decompose` 现状；试点不使用 `triage` 自动拆解，而由 architect 先交付 DAG 文档，人工确认后创建普通任务与依赖边。
3. `kanban.default_assignee` 不作为试点路由依据；每张卡必须显式指定 `assignee`。模型通过卡片级 `--model` / `--provider` 固定。
4. 采用预先创建的下游 verifier 卡，不叠加同卡 `request-review`，避免两条审查流程重复或互相阻塞。
5. 正式投卡前必须设置有限并发上限；重型 Python/测试任务默认串行，总并发不得超过 2。DFS 首批保持单写者；每张执行卡声明允许写路径和独占文件清单，只有无写交集的只读任务才允许并行。
6. architect 只负责规格、DAG 和决策记录；builder 只在指定 worktree 实施；verifier 只在独立副本验证。任何角色都不拥有自动发布权。
7. 在人工批准前，不执行 `hermes profile create`、`hermes config set`、board/task 创建或正式技能树写入。
8. 用户拒绝或暂停 DAG 后不得产生后续执行卡；恢复后必须能辨认当前责任人、等待的人工闸门和下一步，且不得重复已经批准的阶段。
9. 普通卡片完成摘要不等于验收通过。执行卡必须在正文或 artifacts 中提供：允许变更面、真实命令及退出码、前后 diff/产物清单、负向或变异探针、verifier 独立复跑结果；`UNVERIFIED` 必须阻断验收。

### 4.2 权限边界与残余风险

- architect 的工具面以看板与只读知识检索为限，不提供实施所需的终端、代码执行或写入面。
- builder 获得指定 worktree 内的实施工具，但不负责验收结论和发布。
- verifier 获得运行测试所需的只读源与执行环境，但验收副本必须一次性或可丢弃；不得把 verifier 工作区作为发布源。
- Profile、worktree 和工具裁剪是协作边界，不是对抗任意代码的 OS 沙箱。verifier 即使缺少 `write_file` / `patch`，仍可能通过终端写文件，因此必须对受保护树做前后哈希核对，并单独审查发布 diff。

### 4.3 DFS 2.0 微内核契约

1. 保留 29 个技能名称和调用入口，首批不重命名、不合并。
2. 微内核只承载路由、共享契约、结构一致性和机械门禁；具体技能保留项目特有增量、关键流程与故障陷阱，按需加载 references/scripts。
3. 删除通用教程、重复说教和运行时已强制执行的重复规则；不能机械执行的跨运行时行为边界仍须保留明确正文。
4. 首批只改 `dfs-grill` 和 `dfs-gate` 的试验副本，不直接改写正式加载树。
5. 每个试点技能至少建立 3 个必须触发样例、3 个近似但不应触发样例，以及覆盖关键失败路径的行为用例；旧版与新版使用同一固定模型和同一输入对照。
6. 分别记录常驻描述成本、实际加载的 `SKILL.md` 成本、按需 references 成本和行为结果；不得以全库文件总字节代替上下文测量。
7. 私有真值树、Vault 发布树和运行时投影按各自形式契约更新；禁止把字节复制等同于同步，禁止只验证其中一树便宣称全库一致。

### 4.4 模型与验收契约

- architect 与 verifier 的候选强模型、builder 的候选高性价比模型必须先经过同题小型基准，再冻结角色默认值；试点卡片不使用 `auto/*`。
- 基准同时记录验收结果、人工改动量、返工次数、时延与总成本；只有质量门槛不下降且包含返工在内的总成本改善，才认定模型分层有效。错误路由必须允许人工改派，且在进入下一阶段前暴露。
- OLLAMA `qwen3.5:4b` 只作为可选离线对照，不承担发布门禁。
- 试点成功的必要条件是：旧/新行为对照无回归；目标结构门禁通过；每个受改门禁规则有能使其变红的突变证据；未通过放宽阈值制造绿灯；人工核对最终 diff 后批准发布。
- Kanban 试点还需证明：三张角色卡的身份与模型映射正确；依赖门控有效；父卡交接可读；故障不会无界重试；verifier 无法直接把试验内容发布到正式树。
- 两项纵向切片通过只授权“评审是否推广”，不自动授权批量改写其余技能。

### 4.5 四类已知缺陷的针对性约束

| 缺陷类 | 本方案的落地约束 |
|---|---|
| 错误分类宽度 | 区分永久配置/能力错误与可重试基础设施错误；复用 Kanban 的退出与阻断分类，不把所有失败转换为盲目重试。 |
| 取消上下文清理 | 文件、提交和发布副作用不与 Kanban SQLite 状态同事务；每张执行卡定义幂等锚点（目标 diff、提交哈希或产物清单）。超时、取消和重跑先核对既有副作用；不可重入动作转人工 blocked，禁止盲重试，发布仅在人工闸门后发生。 |
| 进度语义 | 使用绝对覆盖口径：试点 `0/2`、`1/2`、`2/2`，全库推广另用 `N/29`；恢复和空跑不得重置覆盖数。 |
| 一规两实现 | 架构拆解只走显式 DAG；每类规则指定唯一宿主；各发布树分别运行自己的一致性门禁并测量归一化差异。 |

## 5. Consequences and Trade-offs

- [OK] **Positive**：架构决策、实施、验证和发布形成可审计闭环；模型成本与角色权限可以独立调整。
- [OK] **Positive**：不需要新编排服务或协议；Kanban 原生状态机、依赖门控、卡片交接与运行记录得到直接验证。
- [OK] **Positive**：DFS 入口保持兼容，首批回归面限制为两个代表技能，并能在推广前证伪“更短即更好”。
- [NOTE] **Negative**：三个 Profile、显式 DAG、模型基准和人工发布增加前置成本；这是用较低吞吐量换取可控性和可归因性。
- [NOTE] **Negative**：行为评测可能受模型采样波动影响；必须固定模型、保留原始结果，并用确定性结构/突变门禁承担最终硬判定。
- [NOTE] **Residual Risk**：本地方案不是恶意代码级安全沙箱；若未来需要防御不可信 worker，必须另行引入 OS/容器权限隔离，本 ADR 不声称已经解决该问题。
- [MUST] **Compliance Guardrail**：任何后续实施计划必须包含角色工具矩阵、显式 DAG、逐卡完成契约、绝对进度口径、旧/新行为 fixtures、结构/突变证据、多树验证清单和人工发布检查点。
- [MUST] **Scope Guardrail**：本 ADR 是决策记录，不代表 Profile、看板参数、卡片或 DFS 文件已经变更；这些动作仍需用户明确批准。

### 规范依据

- Hermes Kanban：https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban
- Hermes worker lanes：https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban-worker-lanes
- Hermes Profiles：https://hermes-agent.nousresearch.com/docs/user-guide/profiles
- Vault 根解析：`dfs/references/vault-root-resolution.md`
- 既有相关决策：[[08-Projects/skill-dev/01-ADR/ADR-0001-zero-leak-dynamic-knowledge-base-anchoring]]
