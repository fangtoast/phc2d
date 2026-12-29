---
title: EXP-INV-215 随机场母系扩展
summary: 65536 个随机晶胞有 48 个四点正间隔且通过几何隔离，按顺序取前 32 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-215
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 随机场母系扩展
dataset_scope: 独立随机场 TE，B3–B4 四点 FEM 64
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-215_202612191802
---

# 随机场母系扩展

**48 个晶胞通过四点初筛和几何隔离。** 在 65536 个连续新种子中占 0.073%。原 4096 个结果逐值一致。对 10202 个参考及彼此的周期平移、旋转、镜像进行排查，未发现 2% 内的近重复。前 32 个由 WSL 再查一遍，按原序进入[三任务推荐](EXP-INV-216-独立随机母系三任务推荐.md)。后 16 个不用于调参。

本组来自随机场条件筛选，与 v51 和生成模型的分布不同。四点正间隔只决定入选，加密后闭隙仍保留。M9 作业按 16 片各 16 进程完成，用时 109 秒。

[方案](../../../experiments/research/EXP-INV-215-随机场母系扩展.md) · [顺序](../../../runs/20261219/EXP-INV-215_202612191802/order.json) · [排查](../../../runs/20261219/EXP-INV-215_202612191802/pairs.json) · [核验](../../../runs/20261219/EXP-INV-215_202612191802/verification.log)
