---
title: EXP-INV-052 B8 母系多样性配对试点
summary: 固定子代曝光总量时，四母系和七母系单种子组均未交付确认覆盖。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-052
evidence_level: solver_replay
evidence_date: 2026-12-09
evidence_scope: 单个训练种子两组各 64 张同噪声原始掩膜及一张 WSL 独立复算
dataset_scope: EXP-DAT-195/v51 开发集与认证子代
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-052_202612091917
---

<!--
  Record the paired B8 lineage-diversity pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-052 B8 母系多样性配对试点

**固定 8192 次子代曝光时，四母系和七母系组均为 0/64 确认覆盖 0.80，未达到三种子复验的进入门。** 这是训练种子 20262381 在一批开发噪声上的配对试点，不估计独立批次成功率。[实验规格](../../../experiments/research/EXP-INV-052-B8母系多样性配对试点.md) · [逐候选带边](../../../runs/20261209/EXP-INV-052_202612091917/dense_candidates.csv)

| 组别 | 确认命中 | 确认未中 | 目标未判定 | 确认开隙 | 确认闭合 | 开隙未判定 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 四母系 | 0 | 61 | 3 | 12 | 46 | 6 |
| 七母系 | 0 | 58 | 6 | 8 | 49 | 7 |

两组固定初始权重、训练种子、5000 步训练和第 4500 步读出。8192 个子代抽样位置保持相同，七个母系各分得 1170 或 1171 次；其他 311808 条训练条件和 576 条验证条件逐值不变，目标留出窗保持封存。[条件计划核验](../../../runs/20261209/EXP-INV-052_202612091917/independent_plan_audit.json) · [新增母系物理证据](EXP-INV-051-B8新增母系子代.md)

两组初始噪声与后验随机流终态一致；四母系组连续输出逐值重现既有结果，64 张的密集频谱全部复用。[采样核验](../../../runs/20261209/EXP-INV-052_202612091917/sampling_validation.json) 七母系组 64 张新增密集频谱。56 对两端均通过数值门；64 对的目标裕量变化中位数为 −0.002346。56 对确认未中保持确认未中，5 对由确认未中变为未判定，2 对由未判定变为确认未中，1 对仍未判定；这组统计为描述性结果。[配对表](../../../runs/20261209/EXP-INV-052_202612091917/paired_by_noise.csv) · [配对摘要](../../../runs/20261209/EXP-INV-052_202612091917/paired_analysis.json) · [代表晶胞](../../../runs/20261209/EXP-INV-052_202612091917/representative_cells.png)

七母系组编号 26 的 WSL Ubuntu `meep_env` 独立复算与 M9 带边逐值一致，B8 上沿 0.803545、B9 下沿 0.796184，确认闭合。M9 与 WSL 共预留 105.33 分配 CPU 小时，实际分配 37.63 CPU 小时；训练与采样合计 0.329 GPU 卡时，设备为 RTX 5090。[独立复核](../../../runs/20261209/EXP-INV-052_202612091917/wsl_crosscheck.json) · [算力账目](../../../runs/20261209/EXP-INV-052_202612091917/costs.json)

进一步增加母系数未在本批显示交付改善，下一步应优先针对大量闭隙设计有物理证据支持的干预。最终门仍为三个训练种子各 64 张纯噪声输出，逐批至少一张密集 MPB 确认覆盖，再验证 B8 双频和既有 B2、B3 调频能力。