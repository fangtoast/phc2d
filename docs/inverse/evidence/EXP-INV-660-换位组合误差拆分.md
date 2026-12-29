---
title: EXP-INV-660 换位组合误差拆分
summary: 子集相对原样的两次退步均由第三带漏峰引起，直接核算原有十二点仍会误判。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-660
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 换位组合误差拆分
dataset_scope: 87 个开发起点及五臂的 192 FEM 同点和全区比较。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-660_202612210504
---

# 换位组合误差拆分

对 147 个非原样掩膜补算 1764 个位置。与 659 交叠的 17120 条频率对逐项一致。下表为自由子集相对原样的带宽差，单位为归一化频率百万分之一。

| 起点 | 12 点单对叠加 | 12 点组合实算 | 加入全区峰谷 |
|---|---:|---:|---:|
| 402834 | +505 | +315 | −124 |
| 441348 | +305 | +305 | −54 |

两例第四带漏谷量均为零，第三带漏峰量在换位后分别增加 439 和 358。441348 只做一次换位，同点叠加误差为零。由此提出在换位前精定位第三带峰，再测单对频移。两例的归因限于本轮离散求解。

对全换位的三次失利，一次从叠加到实算时发生，另两次加入全区峰谷后出现。对前缀也分别为一次和两次。在五个既定候选中用 12 点直接求解替换叠加评分，平均选择损失仅从 6.56 降至 6.04，仍有测点覆盖问题。

[分解](../../../runs/20261221/EXP-INV-660_202612210504/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-660_202612210504/verified.sha256)

[方案](../../../experiments/research/EXP-INV-660-换位组合误差拆分.md) · [统计](../../../runs/20261221/EXP-INV-660_202612210504/metrics.json)
