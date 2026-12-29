---
title: EXP-INV-196 保留原样与缺口复核
summary: 四点场预测保留了四个不宜修改的母体，MPB 复算中十二组提高，四组保持。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-196
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 保留原样与缺口复核
dataset_scope: 195 的 16 组与 59 个不同结构，MPB 192 有限网格
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-196_202612191605
---

# 保留原样与缺口复核

在 195 同一批结构中，允许保持原样后平均相对带隙从 7.1814% 提高至 7.3018%。预测首选与原样之差在 16 组上的方向与 FEM 全部一致。零阈值方案保留 65、67、71、78 四组，其余十二组均有改善。该方案是在看到 FEM 退步案例后提出的，属于换求解器复核。

| 策略 | 平均相对带隙 | 比原样退步 |
|---|---:|---:|
| 保留原样 | 7.1814% | 0 |
| 强制预测首选 | 7.2938% | 4 |
| 预测末选 | 7.0285% | 16 |
| 随机首例 | 7.1075% | 11 |
| 首选无正收益则保留 | 7.3018% | 0 |

允许保留相对原样平均提高 0.1203 个百分点，按母系重采样 95% 区间为 0.0661 至 0.1789。相对强制首选仅提高 0.0080 个百分点，区间为 0.0009 至 0.0190。相对随机提高 0.1943 个百分点，区间为 0.1129 至 0.2806。上述比较是同一批数据上的探索性估计。

MPB 对 59 个结构的 8×8 网格复算没有发现四点外更强的带边。全部方案均开隙。尚未单独证明重新选点、学习模块或计算成本上的优势。后续保留不修改选项，专门检验闭隙、临界与换位情形，再评估三项任务。

M9 59 核 217 秒。WSL 核验输入输出摘要、身份、网格覆盖、反点、选择规则与结果。未复算全部八个候选，未作连续极值保证。

[方案](../../../experiments/research/EXP-INV-196-保留原样与缺口复核.md) · [选择](../../../runs/20261219/EXP-INV-196_202612191605/locked.json) · [逐例](../../../runs/20261219/EXP-INV-196_202612191605/cases.csv) · [指标](../../../runs/20261219/EXP-INV-196_202612191605/metrics.json) · [核验](../../../runs/20261219/EXP-INV-196_202612191605/verification.log)
