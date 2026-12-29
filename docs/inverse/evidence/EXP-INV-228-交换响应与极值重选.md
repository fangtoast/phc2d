---
title: EXP-INV-228 交换响应与极值重选
summary: 250 次已选交换中，先叠加各点频移再重选带边，32 个母系的平均带宽误差均降低。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-228
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 交换响应与极值重选
dataset_scope: 226 的 32 个开发母系，24 步完整策略，四点 FEM128
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-228_202612192038
---

# 交换响应与极值重选

直接相加两处局部修改造成的带宽变化，容易把不同波矢处的极值混在一起。先在相同波矢叠加频移，再计算第四带最低频率与第三带最高频率之差，母系等权绝对误差平均降低 0.000528，分层配对 95% 区间为 0.000405 至 0.000666。

在 250 次交换中，两种计算顺序导致的预测差有 90 次超过 0.0005，逐点合成后的带宽误差只有 6 次超过该值。仍有 34 次至少一个频率的残差超过该值。解释母系 26 时，需要把极值重选与同一波矢上的相互作用分开。

交换后有 228 次覆盖得分严格高于原样及两种单侧修改。策略已筛选这些动作，且单侧改动量更小。下一步用随机交叉组合检验预测和选择。

[方案](../../../experiments/research/EXP-INV-228-交换响应与极值重选.md) · [逐例](../../../runs/20261219/EXP-INV-228_202612192038/cases.csv) · [统计](../../../runs/20261219/EXP-INV-228_202612192038/metrics.json) · [核验](../../../runs/20261219/EXP-INV-228_202612192038/verification.log)
