---
title: EXP-INV-162 稀缺区间补样
summary: 定向生成比自由生成补到更多窗口内样本，0.49 的带宽改善未通过主比较。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-162
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 既有 MPB 带边的开发统计，未新增求解
dataset_scope: 034 的 B3–B4 全部 576 例与 v51 开发集 800 例
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-162_202612190257
---

# 稀缺区间补样

在每次追加 64 个候选的回放中，定向生成平均补到 15.39 个中点落在 0.49 ± 0.01 的开隙样本，自由生成只有 3.95 个。定向补样后的带宽 MAE 比自由补样低 4.1%，比随机追加已开隙 v51 样本低 4.4%，两项改善区间均跨零。

| 追加来源 | 0.49 窗口新增 | 0.49 带宽 MAE | 0.44 窗口新增 | 0.44 带宽 MAE |
|---|---:|---:|---:|---:|
| 不追加 | 0 | 0.009283 | 0 | 0.008467 |
| 定向生成 | 15.39 | 0.008281 | 30.09 | 0.008103 |
| 自由生成 | 3.95 | 0.008635 | 11.90 | 0.008389 |
| 随机 v51 | 14.95 | 0.008662 | 18.88 | 0.008101 |
| 定向与 v51 各半 | 15.28 | 0.008453 | 24.48 | 0.008108 |

从 96 个窗口外的 v51 样本起步，按[实验设计](../../../experiments/research/EXP-INV-162-稀缺区间补样.md)分组回放。0.49 的评价集含 136 组 158 例，定向相对自由、随机 v51 的带宽 MAE 绝对改善 95% 区间分别为 [−0.000128, 0.000742] 和 [−0.000026, 0.000757]。定向组中点误差 0.003567，高于随机 v51 的 0.003446。0.44 的 203 例中定向优于自由，与随机 v51 接近。窗口由真实中点界定，与带隙覆盖目标频率是两种判据。

这里模拟的是公式训练数据缺失。生成器可能见过评价结构，v51 已经筛选，候选次数也没有反映前序成本。下一步按物理求解资源比较补样效率，保留两类来源的失败成本和缺失记录。

[分组指标与带边误差](../../../runs/20261219/EXP-INV-162_202612190257/metrics.json) · [逐例预测](../../../runs/20261219/EXP-INV-162_202612190257/history.csv) · [复核](../../../runs/20261219/EXP-INV-162_202612190257/verification.log)
