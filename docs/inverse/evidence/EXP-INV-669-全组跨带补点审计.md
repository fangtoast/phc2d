---
title: EXP-INV-669 全组跨带补点审计
summary: 统一补点后单补峰相对 12 点子集从六胜零负变为五胜一负，同时补峰谷七胜三负。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-669
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 全组跨带补点审计
dataset_scope: 87 组八种固定设计，192 FEM，共享终点峰谷及原样双带窗口，补算 876 点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-669_202612210524
---

# 全组跨带补点审计

原 16 个共同位置加入各自窗口的目标极值后，441348 已经翻转。第四带窗口最低谷所在的坐标同时暴露第三带更高的峰。再补窗口内另一带的极值，未新增原样与 12 点子集间的方向翻转。

| 20 点共同补查 | 相对 12 点子集胜 / 负 | 平均差（百万分之一） | 低于原样 | 正宽 |
|---|---:|---:|---:|---:|
| 12 点子集 | 0 / 0 | 0 | 1 | 35 |
| 单补竞争峰 | 5 / 1 | +6.99 | 0 | 35 |
| 单补竞争谷 | 2 / 4 | −0.95 | 2 | 35 |
| 同时补竞争峰谷 | 7 / 3 | +9.89 | 0 | 35 |

原样正宽 31，全换位 34。补峰谷仍通过开发判据，但与单补峰的均值排序随测点改变。两者都没有提高 12 点子集的正宽数量。各臂沿用自身独立追踪的极值并共享补点。此次为事后审计，不能代替新的独立测试。下一步检查新峰位置跨求解器是否一致，并在新起点预先指定双带窗口。

[三阶段带宽](../../../runs/20261221/EXP-INV-669_202612210524/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-669_202612210524/verified.sha256)

[方案](../../../experiments/research/EXP-INV-669-全组跨带补点审计.md) · [统计](../../../runs/20261221/EXP-INV-669_202612210524/metrics.json)
