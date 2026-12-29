---
title: EXP-INV-058 B8 末步引导三种子复验
summary: 三个独立训练种子的纯噪声批次均交付 0.80 确认覆盖。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-10
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-058
evidence_level: solver_replay
evidence_date: 2026-12-10
evidence_scope: 三个训练种子、每种子 64 张独立噪声输出及三次 WSL 独立复核
dataset_scope: EXP-DAT-195/v51 开发集与七个认证子代母系
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261210/EXP-INV-058_202612100101
---

<!--
  Record the independent B8 three-seed delivery replay.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-058 B8 末步引导三种子复验

**B8–B9 / 0.80 在三个训练种子的独立噪声批中均有密集 MPB 确认解，达到每批 64 张至少交付一张的阶段门。** 每条噪声输出一张晶胞，未经候选筛选；末步使用高截断平面波的局部开隙引导。这不代表已通过频率切换和既有带对调频门。[冻结规格](../../../experiments/research/EXP-INV-058-B8末步引导三种子复验.md) · [逐候选结果](../../../runs/20261210/EXP-INV-058_202612100101/dense_candidates.csv)

| 训练种子 | 独立采样种子 | 确认命中 | 确认未中 | 未判定 | 去重确认解 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20262381 | 20267901 | 1 | 57 | 6 | 1 |
| 20262382 | 20267902 | 4 | 53 | 7 | 4 |
| 20262383 | 20267903 | 1 | 59 | 4 | 1 |

所示代表晶胞分别为编号 5、21、22，其目标裕量与总不确定度分别为 0.002170/0.000416、0.001331/0.000449、0.001154/0.000168。[代表晶胞与带边](../../../runs/20261210/EXP-INV-058_202612100101/figures/three_seed_representatives.png) · [逐批结果](../../../runs/20261210/EXP-INV-058_202612100101/by_seed.csv)

20262381 沿用 EXP-INV-052 冻结检查点；另外两份检查点从各自原始种子续训 5,000 步、使用第 4,500 步。每份计划均有 8,192 个七母系子代条件位置，其他位置与各自基准计划一致；这些种子的条件序列独立，并非逐步配对训练。0.80 留出窗保持封存。[条件计划审计](../../../runs/20261210/EXP-INV-058_202612100101/plan_summary.json) · [单种子试点](EXP-INV-057-B8末步开隙引导配对.md)

三个代表晶胞在 WSL Ubuntu `meep_env` 中独立复核，均确认覆盖且带边与远端逐值一致。三批共新增 192 组密集频谱，远端预留 304 分配 CPU 小时；计入 WSL、条件计划、训练与采样进程后实际约 119.24 分配 CPU 小时，训练及采样保守计 0.793 GPU 卡时。[独立复核](../../../runs/20261210/EXP-INV-058_202612100101/wsl_crosscheck.json) · [成本](../../../runs/20261210/EXP-INV-058_202612100101/costs.json)

下一步保持检查点、引导和噪声配对，交叉评分 B8 / 0.76 与 0.80；再以既有保守配对区间验证 B2–B3 和 B3–B4 的双向调频。单一目标的稳定交付不能替代这些条件控制门。[B8 双频规格](../../../experiments/research/EXP-INV-059-B8双频配对调节复验.md)