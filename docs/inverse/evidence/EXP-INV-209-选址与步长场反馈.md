---
title: EXP-INV-209 选址与步长场反馈
summary: 同量修改可改变调频幅度，冻结场与全更新四点均为 18 组达标。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-209
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 选址与步长场反馈
dataset_scope: 207 已揭盲的 18 个开发母系
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-209_202612191743
---

# 选址与步长场反馈

在 B3–B4 TE 四点 FEM 128 下，沿用初始场和每步更新场均有 18/18 组开隙且中心误差不超过 0.001。两者每步都更新频率与可选边界。仅更新步长在 90 号失准，仅更新选址在 97 号失准。四种方案首步相同，全更新复现 207 的全部轨迹。

97 号第四步均累计移除 256 格，其中 210 格重合。按当前场选址时，下带边比按初始场选址高 0.000655，上带边高 0.003118，中心从 0.467334 提至 0.469221。两组限制点均为 Γ 和 M。这里的差异来自相同限制点上的频移，不能用带边换位解释。全更新最终用 382 格达到 0.489993，冻结场用 421 格达到 0.490305。这一例支持检查调频效率，整体比较见 [210](EXP-INV-210-冻结场双档对照.md)。

[方案](../../../experiments/research/EXP-INV-209-选址与步长场反馈.md) · [轨迹](../../../runs/20261219/EXP-INV-209_202612191743/path.csv) · [逐例](../../../runs/20261219/EXP-INV-209_202612191743/cases.csv) · [核验](../../../runs/20261219/EXP-INV-209_202612191743/verification.log)
