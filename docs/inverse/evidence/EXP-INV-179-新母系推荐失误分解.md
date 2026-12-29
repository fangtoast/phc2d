---
title: EXP-INV-179 新母系推荐失误分解
summary: 母体校正降低预测误差，未提高三项设计的最优选择次数。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-179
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
  - runs/20261219/EXP-INV-179_202612191441
---

# 新母系推荐失误分解

已测修改中经常有更好的方案。用母体的真实带宽和中点校正预测，带宽平均绝对误差从 0.008621 降至 0.005534，中点误差从 0.003015 降至 0.002062。误差先按母系内不同子体平均，再等权汇总。选到最优修改的次数没有增加。

| 任务 | 32 组中有更优修改 | 完整公式选到最优 | 完整公式优于原样 | 完整公式差于原样 | 校正后选到最优 |
|---|---:|---:|---:|---:|---:|
| 最大相对带隙 | 28 | 12 | 18 | 14 | 12 |
| 精准调频 | 32 | 15 | 26 | 6 | 13 |
| 指定频率最大带隙 | 10 | 6 | 6 | 7 | 5 |

只在各任务五种推荐的并集中判断机会和最优，未测候选仍未知。调频闭隙劣于任何开隙，校正前后均有 28 个开隙、3 个精准命中。指定频率按保守口径有 9 组机会，校正前后分别选到 5、4 组。母体校正对同组候选加相同偏移，无法改变带宽差的排序。下一步检验分带边观测对决策的影响。

M9 四核 42 秒，WSL Ubuntu 的 meep_env 复核 384 条决策、输入输出摘要和 177 基准。事后回放使用额外母体信息，未改变独立比较。

[方案](../../../experiments/research/EXP-INV-179-新母系推荐失误分解.md) · [逐组](../../../runs/20261219/EXP-INV-179_202612191441/cases.csv) · [汇总](../../../runs/20261219/EXP-INV-179_202612191441/metrics.json) · [核验](../../../runs/20261219/EXP-INV-179_202612191441/verification.log)
