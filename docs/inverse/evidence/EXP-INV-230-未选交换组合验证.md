---
title: EXP-INV-230 未选交换组合验证
summary: 512 个随机组合的四点带宽误差降低约 52%，32 个母系中选址改善 6 个、退步 2 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-230
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 未选交换组合验证
dataset_scope: 218 的 32 个开发母系，随机交叉组合，四点 FEM128
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-230_202612192040
---

# 未选交换组合验证

先按波矢合并加、减介质的频移，再重选带边，比直接加带宽变化更准确。每个原胞有 16 个新组合，选择时也可保留原样。两种方法都在组合求解前完成选择。

| 母系等权均值 | 直接相加 | 逐点合成 | 改善量的校正区间 |
|---|---:|---:|---:|
| 有符号带宽绝对误差 | 0.000836 | 0.000400 | 0.000288 至 0.000592 |
| 距最佳带宽的损失 | 0.000398 | 0.000104 | 0.000004 至 0.000705 |

两项各取 97.5% 配对自助区间。预测误差在 27 组下降、2 组上升、3 组持平。选中结构仅有 8 组不同，逐点法 6 胜 2 负，四点开隙从 31 组变为 32 组。选择收益区间下端接近零，仍需全区复核。组合按摘要排重，母系已见，未排除对称等价。此处目标为带宽，指定频率覆盖另行评价。

两例退步的原因不同。[事后分解](../../../runs/20261219/EXP-INV-230_202612192040/diagnose.log)显示，母系 16 的两项候选都找对了极值点，但低估了候选 1 的带宽约 0.000799，错选候选 5。母系 29 的候选 14 将第三带最高点从实际的 (−0.5, 0) 误判为 (0, −0.5)，结果放弃了更好的原样。后续需要同时检查逐点频移误差和极值竞争。

[方案](../../../experiments/research/EXP-INV-230-未选交换组合验证.md) · [逐例](../../../runs/20261219/EXP-INV-230_202612192040/cases.csv) · [统计](../../../runs/20261219/EXP-INV-230_202612192040/metrics.json) · [核验](../../../runs/20261219/EXP-INV-230_202612192040/verification.log)
