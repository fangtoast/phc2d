---
title: EXP-INV-156 自由形态带边关系
summary: 对角傅里叶幅值有助于预测有符号宽度，但在 0.49 已开隙组增益很小。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-18
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-156
evidence_level: solver_replay
evidence_date: 2026-12-18
evidence_scope: 既有 MPB 带边的开发统计，未新增求解
dataset_scope: 034 的 B3–B4 全部候选及 v51 主带对开发集
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261218/EXP-INV-156_202612182328
---

# 自由形态带边关系

**对角谐波能帮助区分有符号宽度，能否稳定拓宽已有带隙仍待验证。** [实验协议](../../../experiments/research/EXP-INV-156-自由形态带边关系.md)覆盖 576 个生成候选，其中 11 个未决单列。三组空气占比与带边中点的秩相关为 0.85 至 0.96。控制空气占比秩后，对角一阶幅值与带宽的偏秩相关为 0.58 至 0.67，限开隙后降到 0.31 至 0.43。v51 的 800 个开发晶胞为 0.37。

在空气占比二次式中加入两条对角一阶谐波幅值的均值，按采样流和行号分组做五折开发预测。表中是带宽平均绝对误差的相对降幅。最后一列另用 v51 开发集拟合，再预测生成开隙组。

| 生成条件 | 全部已判定 | 仅开隙 | 从 v51 迁移 |
|---|---:|---:|---:|
| 自由 | 29.2% | 10.3% | 9.9% |
| 0.44 | 25.0% | 10.6% | 12.5% |
| 0.49 | 19.0% | 0.5% | 5.2% |

0.49 的 115 个开隙样本中，组内模型的误差差值区间跨零。区间按固定折外预测重采样，不含重新拟合的不确定性。严格等价检查未见跨组重复，近重复与来源偏差仍待核查。下一步分解开隙判断与宽度回归，再决定干预目标。尚无独立盲测或因果证据。

[统计](../../../runs/20261218/EXP-INV-156_202612182328/metrics.json) · [分组误差](../../../runs/20261218/EXP-INV-156_202612182328/grouped_mae.json) · [数据与复算脚本](../../../runs/20261218/EXP-INV-156_202612182328/)
