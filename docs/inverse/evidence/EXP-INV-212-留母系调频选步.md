---
title: EXP-INV-212 留母系调频选步
summary: 全更新留母系校准后，两档均有 15 组误差下降，双档达标仍为 18 组。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-212
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 留母系调频选步
dataset_scope: 209 的 18 个开发母系，同一八步轨迹，210 作为未校准对照
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-212_202612191753
---

# 留母系调频选步

**同一条轨迹里，校准后再选步能让中心更接近目标。** 全更新组在两档各有 15 组误差降低、3 组持平。192 档平均绝对误差下降 51.7%，160 档从 0.000578 降到 0.000273。两档降幅的分层配对区间分别为 [0.000216, 0.000376] 和 [0.000221, 0.000383]。全部推荐都开隙并覆盖目标。

| 场能更新 | MPB 192 中心平均绝对误差，校准前 → 后 | 双档达标，校准前 → 后 | 校准后加漂移仍达标 |
|---|---:|---:|---:|
| 冻结 | 0.000502 → 0.000306 | 16 → 17 | 17 |
| 步长 | 0.000552 → 0.000327 | 17 → 18 | 16 |
| 选址 | 0.000585 → 0.000229 | 16 → 16 | 16 |
| 两者 | 0.000579 → 0.000279 | 18 → 18 | 16 |

仅更新选址的均值最低，但仍漏掉 90、97。97 号全更新仍选第八步，冻结场改选第七步后误差降到 0.000148。当前收益支持校准选步，场更新的独立优势仍未确立。

每次校准依赖其余 17 个母系的 68 条历史推荐，来自 210 的 65 个不同结构。此次 65 个不同掩膜复用 15 个，新增 50 个。留出折共享训练数据，区间仅描述这批开发组。独立验证固定从 211 全部 72 条推荐得到的 FEM 128 中心减量 0.000511917256122876，保留冻结场与未校准对照。还需新母系全区 MPB。

[方案](../../../experiments/research/EXP-INV-212-留母系调频选步.md) · [逐例](../../../runs/20261219/EXP-INV-212_202612191753/cases.csv) · [留出选步](../../../runs/20261219/EXP-INV-212_202612191753/choices.json) · [统计](../../../runs/20261219/EXP-INV-212_202612191753/metrics.json) · [核验](../../../runs/20261219/EXP-INV-212_202612191753/verification.log)
