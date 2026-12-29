---
title: EXP-INV-540 两峰定向干预的全区复核
summary: 59410 的三点开隙未能在全区保持。几何定向干预在四个分支都改变了第三带全区峰的区域归属。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-540
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 两峰定向干预的全区复核
dataset_scope: 36833 和 59410 各两个分支，12 格等面积干预，16 个 MPB 终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-540_202612201958
---

# 两峰定向干预的全区复核

16 个终点均通过预设数值检查。59410 的场差提升组在三点 FEM 上出现正宽，但全区 MPB 的最高第三带频率出现在 (−0.045, 0.235)，两个终点仍为负宽，且幅度均超过保守误差。原结构的 [532 复核](EXP-INV-532-临界开隙的跨求解器带边互查.md)也确认负宽。因而这两次编辑均未实现开隙。

| 分支 | 增强几何方向差 | 削弱几何方向差 | 提升场差 | 压低场差 |
|---|---:|---:|---:|---:|
| 36833 禁止 | 0.006053 | 0.007227 | 0.004058 | 0.003934 |
| 36833 完整 | 0.006212 | 0.007435 | 0.003621 | 0.003974 |
| 59410 形状 | −0.001906 | −0.005641 | −0.005640 | −0.005758 |
| 59410 交互 | −0.001096 | −0.005320 | −0.005026 | −0.003691 |

表中为全区有符号带宽。几何增强组第三带峰全部在 X，削弱组全部位于各自远端参考的 1/12 范围内。两起点的带宽优劣方向相反。场差压低组均在 X，提升组只有 36833 满足远端区域判据。59410 的新峰与旧参考距离约 0.099，超过预设范围。548 将追踪沿途峰位，检查产生三点高估的原因。

[逐例](../../../runs/20261220/EXP-INV-540_202612201958/design.csv) · [核验](../../../runs/20261220/EXP-INV-540_202612201958/design.sha256)

[方案](../../../experiments/research/EXP-INV-540-两峰定向干预的全区复核.md) · [统计](../../../runs/20261220/EXP-INV-540_202612201958/metrics.json)
