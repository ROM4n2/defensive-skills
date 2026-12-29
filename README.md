# Defensive Skills (DFS)

**简体中文** · [English](README.en.md)

[![Latest release](https://img.shields.io/badge/version-v5.1.0-blue?style=flat-square)](https://github.com/ROM4n2/defensive-skills/releases)
[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)

DFS 为编码 Agent 提供七个按需加载的工程技能。**目标清楚、风险低、已有可靠验证方法的小改动，可以直接完成。** 宿主权限和仓库门禁始终适用。

本分支描述七技能候选包。上方徽章指向已发布版本。旧版全局规则可能仍要求加载技能或重复验证，安装本包不会修改这些规则。

## 哪些时候值得加载

- 两处界面文案换词，确认没有程序读取这些文字后，检查差异即可。
- 现有测试已精确复现局部错误，直接修复并验证同一行为。未覆盖的缺陷优先考虑先写回归测试。TDD 可按需要选用，项目和用户的明确要求优先。
- 想接入 ACP，先确认要驱动 Agent 还是直连模型。查现成适配器和可采用的 SDK，再决定哪些产品行为需要自己实现。
- 一行授权逻辑也可能影响所有用户。验证允许、拒绝和越权路径，并要求对应候选的独立验收。

## 技能清单（7 个）

| 技能 | 适用场景 |
|---|---|
| `dfs-spec` | 澄清目标、评估风险、选择技术方案，判断哪些工作可以复用。 |
| `dfs-exec` | 为已定目标安排实施顺序，或执行已批准的计划。只要计划就停在计划。 |
| `dfs-debug` | 定位故障、竞态和性能回退，选择能区分原因的证据。 |
| `dfs-review` | 只读审查已有实现或结论，识别空壳测试、虚假通过和验收缺口。 |
| `dfs-repo` | 按要求维护仓库、工作树、钩子和门禁。 |
| `dfs-ship` | 评估或实施依赖升级、数据迁移与发布。 |
| `dfs-handoff` | 按要求保存或恢复跨会话工作。 |

宿主可通过名称和描述发现技能。正文给出关键判断，专项材料从正文直接进入。没有固定加载顺序。旧版 `dfs-plan` 的设计取舍归入 spec，实施规划归入 exec，旧计划可以继续使用。遇到“战争迷雾”时，写清哪项观察能解开下游决策，先做不受影响的工作。[实施规划示例](dfs-exec/SKILL.md)展示了取消后重连的处理。`dfs-interview` 已移出工程包。

## 谁决定怎样验证

**全局规则与仓库策略**决定权限和门禁。**Skills** 判断哪些行为需要证据。可选的 [defensive-cli](https://github.com/ROM4n2/defensive-cli) 按配置执行检查、选测、复用或回退。技能可独立使用。安装技能不会自动安装钩子，另见[接入说明](dfs-repo/references/bootstrap.md)。

已有证据覆盖当前候选和条件时可以复用。定向通过不能签发 Stop 回执。需要回执且最终工作树缺少有效回执时，由执行者运行 `dfs-cli run`。范围不明或没有可信基线时，CLI 可能执行全量验证。高风险改动需要[独立验收](dfs-review/references/acceptance.md)，本地回执和只读审查各自只能证明其覆盖的部分。

## 安装和升级

从可信来源取得并核对所需版本后再执行代码。安装器需要 Python 3.11+。将示例目标替换为宿主的技能目录，例如 `~/.claude/skills`。目标的父目录需已存在。

```bash
git clone https://github.com/ROM4n2/defensive-skills.git
cd defensive-skills
python skill_integrity.py
python install.py --target ~/.agents/skills --mode copy --dry-run
python install.py --target ~/.agents/skills --mode copy
```

- 默认安装、`--pack core`、`--pack all` 和 `--tier A` 都提供相同七项。Windows 默认复制，其他平台默认链接。复制使用已校验字节，链接会随工作目录变化，仅安装时校验。
- 已有同名目标默认保留。`--force` 会替换同名目标，使用前先核对本地修改。旧版 plan 和 interview 目录只提示，不自动删除。升级后核对宿主实际发现的入口。
- 直接克隆由分发器加载时，选用同一已审提交，单独运行 `python skill_integrity.py`。克隆本身不会调用安装器。本仓库是技能维护源。

[安装器](install.py)在写入前检查全部入口、目录、文件和 [SHA-256 清单](skill-manifest.json)。缺失、额外、被改写的文件或源链接（包括 Windows 联接点）会导致拒绝。预览和强制覆盖都要校验。清单只能检查一致性，无法证明来源可信。

## 维护

审阅有意变更的技能文件后，用 `python skill_integrity.py --refresh` 重新生成清单，再用 `python skill_integrity.py` 复核。清单与技能一起提交。发现来源不明的差异时先调查。[仓库测试](tests/)与安装预览可独立运行。

```bash
python -m pytest tests/ -q
dfs-cli check --mode ci
```
