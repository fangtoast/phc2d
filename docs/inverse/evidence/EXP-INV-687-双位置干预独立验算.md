---
title: EXP-INV-687 双位置干预独立验算
summary: 两个换位的 MPB 带宽均增加，未超过误差界，优劣与有限元相反。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-687
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 双位置干预独立验算
dataset_scope: 574974 六臂独立 MPB，基准 128，带边复算 160、192。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-687_202612210617
---

# 双位置干预独立验算

六臂通过数值检查且均保守开隙。原样带宽 0.002191。共同增加 (51,52) 时，撤销 (5,28) 后为 0.002631，撤销 (44,9) 后为 0.002545。两种改善均小于各自与原样的误差界之和，不能确认 686 的 11.9% 增幅。

MPB 只在第一种换位中找到偏离原峰的最高点。688 的有限元在单增和两种换位中都找到了偏移峰，且第二种换位带宽更大。须共享候选坐标并改变分辨率，分离搜索位置和频率求解的影响。

[六臂](../../../runs/20261221/EXP-INV-687_202612210617/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-687_202612210617/verified.sha256)

[方案](../../../experiments/research/EXP-INV-687-双位置干预独立验算.md) · [统计](../../../runs/20261221/EXP-INV-687_202612210617/metrics.json)
