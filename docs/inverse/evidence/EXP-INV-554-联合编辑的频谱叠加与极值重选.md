---
title: EXP-INV-554 联合编辑的频谱叠加与极值重选
summary: 294 点上逐点叠加低估四分支的联合带宽，289 点敏感性检查未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-554
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 联合编辑的频谱叠加与极值重选
dataset_scope: 552 五轮组合共 128 个终点，按分支共享 294 或 289 个波矢位置
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-554_202612202105
---

# 联合编辑的频谱叠加与极值重选

在 294 个共同测点上，单轮频移相加后重选极值，四分支的联合增益都低于实算。下表为五轮合并相对单轮增益之和的差额分解，单位为归一化频率的百万分之一。

| 分支 | 叠加后重选极值 | 实算与叠加谱的带宽差 | 补至 330 点的影响 |
|---|---:|---:|---:|
| 36833 形状 | −660 | 2118 | −192 |
| 36833 完整 | −164 | 1990 | −331 |
| 59410 形状 | −501 | 1328 | −27 |
| 59410 交互 | −332 | 1355 | 37 |

实算与叠加谱的差主要来自第三带峰，分别贡献 1771、1701、1085、1368。59410 两分支在 32 种组合中分别有 6、2 次开隙符号误判。仅取 289 点时，59410 交互分支的实算与叠加谱差降至 342，低于总差额一半，未通过跨测点判据。下一步在各终点之间共享加密极值位置，检验带边误差来源。

[分解](../../../runs/20261220/EXP-INV-554_202612202105/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-554_202612202105/verified.sha256)

[方案](../../../experiments/research/EXP-INV-554-联合编辑的频谱叠加与极值重选.md) · [统计](../../../runs/20261220/EXP-INV-554_202612202105/metrics.json)
