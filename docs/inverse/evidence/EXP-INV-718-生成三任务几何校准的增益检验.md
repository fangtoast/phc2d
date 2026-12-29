---
title: EXP-INV-718 生成三任务几何校准的增益检验
summary: 局部几何校准相对多峰谷原始场能通过三项有限元比较，精准调频达标从 48 增至 70。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-718
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 生成三任务几何校准的增益检验
dataset_scope: 384 个已见定向生成起点，按 64 个共享噪声组重抽。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-718_202612210731
---

# 生成三任务几何校准的增益检验

相对多峰谷未校准场能，校准将平均相对带宽提高 0.00564 个百分点，开隙仍为 290。调频共同开隙 274 对，平均中心误差降低 0.00015455，99.1667% 区间 [0.00007993,0.00024336]。指定频率扩隙平均得分增加 0.00590 个百分点，严格覆盖由 194 到 195。三项均满足事前条件。

未校准的多峰谷场能相对单峰谷仅通过调频一项。713 使用实算单次频移的逐点法调频达标 81，仍须区分信息成本。新增 198 个掩膜，分配 45.62 核时。由 727 核验独立求解器迁移。

[逐例](../../../runs/20261221/EXP-INV-718_202612210731/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-718_202612210731/verified.sha256)

[方案](../../../experiments/research/EXP-INV-718-生成三任务几何校准的增益检验.md) · [统计](../../../runs/20261221/EXP-INV-718_202612210731/metrics.json)
