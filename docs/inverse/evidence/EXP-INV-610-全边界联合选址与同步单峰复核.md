---
title: EXP-INV-610 全边界联合选址与同步单峰复核
summary: 269260 联合七步按原 MPB 判据开隙，补入内部峰后仍为正宽，未确认优于更短的联合路径。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-610
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 全边界联合选址与同步单峰复核
dataset_scope: 269260 的四个冻结终点，B3–B4 TE，MPB 全区采样与补点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-610_202612210050
---

# 全边界联合选址与同步单峰复核

原样在 593 的有符号宽度为 −4011。以下单位均为归一化频率百万分之一。四个终点均通过数值门，原协议仅联合七步超过正宽阈值。它与两条 X 路径的差值都超过对应误差阈值之和，但与联合一步、605 联合四步的差值均未超过，整组稳定改善判据未通过。

| 路径 | 原协议宽度 | 判定阈值 | 补入 611 共同点后宽度 |
|---|---:|---:|---:|
| X 七步 | −786 | 266 | −804 |
| X 二十八步 | −4051 | 879 | −4077 |
| 联合一步 | 213 | 350 | 213 |
| 联合七步 | 755 | 399 | 554 |

联合七步第三带最高点从 X 改为 (−0.03493, 0.10846)，第四带最低点仍在 M。补点使带宽下降 201，余量仍超过原阈值 155。原阈值由原网格和原极值位置的分辨率差估计，不能视作新峰的严格误差界。611 在共同点的三档宽度为 554、569、526，612 的局部 384 FEM 为 477，均支持本例正宽。后续在其他起点检验可重复性，并保留内部候选峰。

[四个终点](../../../runs/20261221/EXP-INV-610_202612210050/design.csv) · [合并测点](../../../runs/20261221/EXP-INV-610_202612210050/union.json) · [核验](../../../runs/20261221/EXP-INV-610_202612210050/design.sha256)

[方案](../../../experiments/research/EXP-INV-610-全边界联合选址与同步单峰复核.md) · [统计](../../../runs/20261221/EXP-INV-610_202612210050/metrics.json)
