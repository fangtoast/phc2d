---
title: EXP-INV-178 保带隙变形回放
summary: 244 对中有一对非等价变形在保守检查下保持两带边。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-178
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: MPB 谱事后回放
dataset_scope: 177 全部 276 个晶胞
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-178_202612191428
---

# 保带隙变形回放

母系 12 的候选 131 改动 16 个像素，在周期平移、旋转和镜像下与原样不等价。B3 最高频率增加 0.000103，B4 最低频率增加 0.000182。较大位移加双方误差指标为 0.000470，仍低于 0.0005。这是事后找到的近似保带边实例，不能据此推断全谱相同或定向生成的成功率。

| 两带边容差 | 名义命中对数（母系数） | 加入误差指标后（母系数） |
|---|---:|---:|
| 0.0005 | 1（1） | 1（1） |
| 0.001 | 4（4） | 2（2） |
| 0.002 | 25（20） | 21（17） |

全部 244 对均不等价。另按 177 方案检查 276 个晶胞，Γ、X、Y 三点的 B3 最大值都与加密采样最大值一致。该观察仅适用于这批样本及当前网格，不能替代整个布里渊区搜索或推出 B4 的极值位置。

首次 M9 单核启动在环境解压时内存不足，改分配四核、单线程完成回放，两次合计 0.053 核时。WSL Ubuntu 的 meep_env 核对摘要、计数，并对最严容差命中逐一枚举对称变换。若继续研究，需单独冻结变形目标和对照。

[方案](../../../experiments/research/EXP-INV-178-保带隙变形回放.md) · [位移](../../../runs/20261219/EXP-INV-178_202612191428/pairs.csv) · [三点检查](../../../runs/20261219/EXP-INV-178_202612191428/points.csv) · [统计](../../../runs/20261219/EXP-INV-178_202612191428/metrics.json) · [核验](../../../runs/20261219/EXP-INV-178_202612191428/verification.log)
