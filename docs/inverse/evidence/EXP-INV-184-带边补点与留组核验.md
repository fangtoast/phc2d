---
title: EXP-INV-184 带边补点与留组核验
summary: 直接间隔触发在开发组消除两次粗网格超差，留组无超差反例。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-184
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 带边补点与留组核验
dataset_scope: 1350 个可判开发样本与 174 固定顺序的 32 个验证样本
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-184_202612191459
---

# 带边补点与留组核验

开发组仅看带边变化时，9 方格没有触发后续加密，206 和 776 的漏差仍超出 0.0005。附加同点间隔缩小条件后，两例都触发加密，另有 363 例在粗网格已通过时也触发。以此代价换来较少遗漏是否划算，取决于实际求解开销和漏判后果。

| 开发组策略 | 触发数 | 超容差数 | 最大漏差 | 平均不同波矢数 |
|---|---:|---:|---:|---:|
| 四点 | 0 | 3 | 0.008533 | 4 |
| 四点加 9 方格 | 0 | 2 | 0.008247 | 84 |
| 只看带边改善 | 0 | 2 | 0.008247 | 84 |
| 加直接间隔触发 | 365 | 0 | 0.000132 | 337.98 |
| 始终局部细化 | 1350 | 0 | 0.000132 | 1022.76 |

在本轮选点未用的 32 个历史验证结构中，四点已经全通过。附加条件仍触发 8 次，平均使用 318.94 个波矢，没有新增纠错。各组各方法都未改变开闭隙判断。此处不能推断对新反例的灵敏度，也不能主张节时。验证组有历史使用可能，未按留组表现修改规则。

M9 四核 44 秒。WSL Ubuntu 的 meep_env 核对摘要、逐例和汇总。182 按坐标取所有重复点，184 只取当轮已见点，55 例粗网格漏差相差超过 1e−8，最大约 5.96e−8。逐例重建当轮结果后均吻合，阈值判断无变化。

[冻结方案](../../../experiments/research/EXP-INV-184-带边补点与留组核验.md) · [逐例](../../../runs/20261219/EXP-INV-184_202612191459/cases.csv) · [汇总](../../../runs/20261219/EXP-INV-184_202612191459/metrics.json) · [核验](../../../runs/20261219/EXP-INV-184_202612191459/verification.log)
