---
title: EXP-INV-284 同量选址补点回放
summary: 双方向 44 点减少虚假开隙，七种测量方案均未纠正 4 号选址。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-284
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 同量选址补点回放
dataset_scope: 275 全区频谱回放，已知反例，非独立验证
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-284_202612200027
---

# 同量选址补点回放

[283](EXP-INV-283-同量竞争损失分解.md) 的母系 4 在所有方案下都被误排。143 个掩膜中 139 个通过数值门。下表按不同掩膜统计，带宽高估以归一化频率的百万分之一计，超限指高估超过 500。重复波矢按 283 选取 25 网格附带的四点，重复频率最大差为 0.000000060。

| 测量方案 | 平均高估 | 超限数 | 虚假开隙 |
|---|---:|---:|---:|
| 四点 | 1956 | 48 | 10 |
| 加八个轴向点 | 1644 | 46 | 9 |
| 加八个对角点 | 1534 | 48 | 4 |
| 两组都加，共 20 点 | 1222 | 46 | 3 |
| 均匀 44 点 | 1222 | 46 | 3 |
| 轴向追踪 44 点 | 602 | 29 | 3 |
| 双方向追踪 44 点 | 425 | 27 | 1 |

每组面积限制下均有 31 个可判对。七种方案在固定法限定面积时均未选错，重选法限定时均错一对，平均损失 0.00002879。母系 4 双方向追踪仍估计重选领先 0.001179，实际落后 0.000893。全体带宽误差降低，配对选择没有改善。[285](EXP-INV-285-双带边等预算追踪.md) 检查两侧分配的影响。

[方案](../../../experiments/research/EXP-INV-284-同量选址补点回放.md) · [指标](../../../runs/20261220/EXP-INV-284_202612200027/metrics.json) · [配对结果](../../../runs/20261220/EXP-INV-284_202612200027/cases.csv) · [测点](../../../runs/20261220/EXP-INV-284_202612200027/indices.json)
