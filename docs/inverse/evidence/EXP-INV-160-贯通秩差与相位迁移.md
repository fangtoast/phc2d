---
title: EXP-INV-160 贯通秩差与相位迁移
summary: 贯通秩差消除秩不足，三项次要迁移对照通过，0.49 主比较区间跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-160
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
  - runs/20261219/EXP-INV-160_202612190157
---

# 贯通秩差与相位迁移

用 v51 的 800 个开隙样本拟合后，联合模型在 0.49 组的带宽 MAE 比幅值模型降低 14.08%，但区间跨零。主比较未通过。另三个方向的区间均支持改善。

| 训练 → 评价 | 评价例数 | 相对幅值降幅及 95% 区间 | 相对幅值加秩差降幅及 95% 区间 |
|---|---:|---:|---:|
| v51 → 0.49 | 115 | 14.08% [−3.06, 27.05] | 12.32% [−3.81, 24.61] |
| v51 → 0.44 | 138 | 16.29% [5.56, 25.97] | 13.80% [2.66, 23.76] |
| v51 → 自由 | 126 | 22.31% [9.50, 33.36] | 15.33% [2.76, 26.19] |
| 三组合并 → v51 | 800 | 20.19% [13.88, 25.70] | 16.45% [11.62, 20.80] |

沿用[159 的幅值和三频实部](EXP-INV-159-相位与贯通性.md)，把介质和空气贯通秩换成两者之差，全部预设回归均满秩。各组五次组内划分中，联合模型均优于两个对照。剔除两秩和不等于 2 的七例并重拟合后，迁移判定不变。每个迁移方向的 199 次同来源同拓扑相角交换均未优于原始相角。交换只构造描述符负对照。

区间按评价组重采样 2000 次，固定训练集，次比较未校正多重性。数据已用于探索，v51 中 15 例的网格身份仍待补证。下一步在共同覆盖范围内控制样本量和成本，定位 0.49 的失效组，验证相位关系能否预测实际结构变化。

[实验设计](../../../experiments/research/EXP-INV-160-贯通秩差与相位迁移.md) · [指标](../../../runs/20261219/EXP-INV-160_202612190157/metrics.json) · [系数和秩](../../../runs/20261219/EXP-INV-160_202612190157/results.json) · [逐例预测](../../../runs/20261219/EXP-INV-160_202612190157/history.csv) · [复核](../../../runs/20261219/EXP-INV-160_202612190157/verification.log)
