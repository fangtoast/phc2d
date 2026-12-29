---
title: EXP-INV-180 带边信息与推荐
summary: 已测子体的四点带边与加密谱相同，补入 B3 信息改善了最大带隙选择。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-180
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: MPB 谱事后回放
dataset_scope: 177 全部 276 个晶胞
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-180_202612191442
---

# 带边信息与推荐

244 个子体上，Γ、X、Y 三点给出的 B3 最高值与 M 点给出的 B4 最低值均精确复现加密谱极值。单独补入 B3 对最大带隙任务帮助更大。下表为各任务五法推荐并集内的事后回放。前三个计数只统计存在改善机会时选到最优的组数。

| 替换完整公式中的信息 | 最大带隙（28 组） | 调频（32 组） | 指定频率（10 组） | 平均最大相对带隙 | 调频开隙数 | 指定频率覆盖数 |
|---|---:|---:|---:|---:|---:|---:|
| 无 | 12 | 15 | 6 | 6.5115% | 28 | 11 |
| B3 三点 | 22 | 21 | 9 | 7.3856% | 32 | 13 |
| B4 单点 | 14 | 15 | 8 | 6.8556% | 28 | 12 |
| 两条带边 | 28 | 32 | 10 | 7.4708% | 32 | 14 |

两带边联合回放的调频精准命中从 3 升至 5。开隙样本从 28 增至 32，均值分母发生变化。指定频率按保守口径仅有 9 组可改善，联合选择得到全部 9 组，仍有 4 组劣于原样。选择时只在子体之间比较，后续应单独检查保留原样的价值。

由于这里从现成谱读出候选的实测频率，四点复现后就能直接按物理目标排序。结果不代表公式改进，也未测得求解加速。下一步查找四点失效条件。M9 四核 46 秒，WSL Ubuntu 的 meep_env 核对摘要与 1152 条决策。

[方案](../../../experiments/research/EXP-INV-180-带边信息与推荐.md) · [逐例漏差](../../../runs/20261219/EXP-INV-180_202612191442/edges.csv) · [逐组决策](../../../runs/20261219/EXP-INV-180_202612191442/cases.csv) · [汇总](../../../runs/20261219/EXP-INV-180_202612191442/metrics.json) · [核验](../../../runs/20261219/EXP-INV-180_202612191442/verification.log)
