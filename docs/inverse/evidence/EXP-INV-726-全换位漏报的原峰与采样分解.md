---
title: EXP-INV-726 全换位漏报的原峰与采样分解
summary: 四次显著漏报均由 14 点未覆盖新的限制位置主导。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-726
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 全换位漏报的原峰与采样分解
dataset_scope: 120 个全换位终点，192 FEM 统一复算。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-726_202612210752
---

# 全换位漏报的原峰与采样分解

486928、553008、558243、574682 的 14 点带宽分别比 1606 点高估 622、578、922、2620 个归一化频率百万分之一。前两种预测在四例的固定 14 点接替损失误差都为零，574682 另有 −596 的原峰谷位置差。这里比较接替损失，不能推断逐点频率没有误差。

全组中，单对叠加到双对校正使接替损失预测的同点绝对误差从 37.17 降到 2.68，采样项仍达 76.10。14 点对并集漏差超过 0.0005 的恰有四组，1606 点无此超限。下一步从原样预测四个漏峰的候选位置。

[逐例](../../../runs/20261221/EXP-INV-726_202612210752/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-726_202612210752/verified.sha256)

[方案](../../../experiments/research/EXP-INV-726-全换位漏报的原峰与采样分解.md) · [统计](../../../runs/20261221/EXP-INV-726_202612210752/metrics.json)
