---
title: EXP-INV-236 交叉动作带边复算
summary: 交叉组合下双候选复算的误选从 6 组降至 4 组，改善区间触零，余下四组最优编辑均排在第三或第四。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-236
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 交叉动作带边复算
dataset_scope: 32 个已见开发母系，64 组新配对，四点 FEM128
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-236_202612192104
---

# 交叉动作带边复算

给前两名各算两个带边点，平均遗憾由首名四点的 0.0000518 降至 0.0000443。64 组中 3 胜 61 平，32 个母系等权平均改善 0.00000753，95% 区间为 0 至 0.0000185。未通过稳定优势判据。无额外查询时有 7 次误选，选中结构在预测带边位置上代入实算频率均能恢复四点带宽，与 235 观察一致。

[事后检查](../../../runs/20261219/EXP-INV-236_202612192104/rank.log)发现，双候选方案仍选错的母系 1、7、14、30 中，四点最优编辑初始排名依次为 3、3、4、3。它们的带宽均被低估。只核对前两名无法直接纠正这些低估。

[探索性回放](../../../runs/20261219/EXP-INV-236_202612192104/coverage.csv)把同样四个点分给前四名，每个只测第三带预测最高点，误选反增至 7 次。若允许八点，给前四名各算两个带边点，本批误选为零。后者多用一倍预算，且根据已知失败选择了覆盖范围。[同等八点补充回放](../../../runs/20261219/EXP-INV-236_202612192104/eight.csv)中，前两名各测四点与前四名各测两点，在 234 的误选分别为 2 和 1 次，在 236 分别为 4 和 0 次。两批共用母系和单侧动作，不能当作独立复验。下一步冻结规则验证新母系。

[方案](../../../experiments/research/EXP-INV-236-交叉动作带边复算.md) · [逐例](../../../runs/20261219/EXP-INV-236_202612192104/cases.csv) · [统计](../../../runs/20261219/EXP-INV-236_202612192104/metrics.json) · [核验](../../../runs/20261219/EXP-INV-236_202612192104/verification.log)
