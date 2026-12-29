---
title: EXP-INV-158 开隙后的谐波筛选
summary: 额外筛选一个谐波特征在四组中均提高平均误差。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-158
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 既有 MPB 带边的开发统计，未新增求解
dataset_scope: 034 与 v51 开发数据中 B3–B4 已开隙的 1179 例
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-158_202612190057
---

# 开隙后的谐波筛选

在 0.49 组，加入两个对角方向幅值的绝对差，五次分组划分都使带宽 MAE 下降，平均仅降 0.78%。在 0.44 组五次均退步。现有结果不支持把对角不平衡作为通用扩隙规则。

相对[157](EXP-INV-157-近重复与开隙.md)的空气占比二次式加对角均值，分别加入预设幅值差，或在训练折内从一至四阶谐波的 27 个均值和极差特征中选一项（允许不加）。下表为五次划分的平均 MAE 相对降幅，负值表示误差增大。

| 条件 | 已开隙例数 | 预设幅值差 | 内层四折筛选 |
|---|---:|---:|---:|
| 0.49 | 115 | 0.78% | −2.55% |
| 0.44 | 138 | −1.22% | −6.01% |
| 自由 | 126 | 0.43% | −1.31% |
| v51 | 800 | 4.31% | −0.48% |

0.49 的 25 次外折中，最常入选的二阶轴向均值只出现 8 次。下一步考察方向间相位关系与连通性，保留同一分组基线。上述比较仅涉及加性单特征模型。

[求解身份核对](../../../runs/20261219/EXP-INV-158_202612190057/grid.json)覆盖全部 576 个生成样本和 785 个 v51 开发样本，网格边长均为 9、17、25、33，分辨率为 128、160、192，容差为 0.0005。EXP-DAT-057 的 15 例缺逐例身份文件，保留在组内分析，来源对照前需补证。

[实验设计](../../../experiments/research/EXP-INV-158-开隙后的谐波筛选.md) · [指标](../../../runs/20261219/EXP-INV-158_202612190057/metrics.json) · [折外预测](../../../runs/20261219/EXP-INV-158_202612190057/history.csv) · [复核](../../../runs/20261219/EXP-INV-158_202612190057/verification.log)
