---
title: EXP-INV-094 哪类几何能打开最宽的带隙
summary: 四族初筛中，带桥的环在两种介电常数下均领先，达到 23.77% 和 31.74%。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-14
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-094
evidence_level: solver_replay
evidence_date: 2026-12-14
evidence_scope: 每族 512 个参数样本，双材料各 12 个密集复核名额及 4 个优化后名额。
dataset_scope: 正方晶格 TE B2–B3，64×64 二值晶胞，检索限于 v51 开发集
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261214/EXP-INV-094_202612141632
---

# EXP-INV-094 哪类几何能打开最宽的带隙

**四族初筛中，带桥的环在两种介电常数下均领先，达到 23.77% 和 31.74%。**

| 参数族 | 1/8.9 | 1/11.4 |
|---|---:|---:|
| 加桥环 | 23.77% | 31.74% |
| 不加桥环 | 23.49% | 31.26% |
| 斜交网络 | 19.26% | 26.51% |
| 正交网络 | 19.05% | 27.76% |

每族 512 个位置，第一族包含一个固定参考，其余用 Sobol 采样。每种材料独立用 PWE 选 8 个，再用 MPB 选 3 个密集复核。各族冠军统一编辑后，最高值降至 23.71% 和 31.69%。保留编辑前的强基线。

1/8.9 下，参数扫描将手工参考的 23.53% 提到 23.77%，并使带隙覆盖 0.43。此前 EXP-INV-060 和 v51 的参考分别为 20.14% 与 19.92%。后续固定预算竞赛须用独立种子重新采样。

## 复核范围

两种材料分别排名。相对带隙 R = 2(U−L)/(U+L)，L、U 分别是第二带最大频率和第三带最小频率。全区离散网格与局部加密判断带边，有限采样无法证明连续全局最优。设置见[实验定义](../../../experiments/research/EXP-INV-094-经典几何双材料基准.md)，结果与共享原始谱的对应关系见 `runs/20261214/EXP-INV-094_202612141632/results.json`。
