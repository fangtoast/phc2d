---
title: EXP-INV-060 B2 与 B3 双向调频回退检验
summary: 既有宽度引导方法在两个带对的双向调频三种子回退门均通过。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-10
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-060
evidence_level: solver_replay
evidence_date: 2026-12-10
evidence_scope: 两带对各三训练种子、每目标 64 张配对输出与六次独立复核
dataset_scope: EXP-DAT-195/v51 开发集与七个认证子代母系
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261210/EXP-INV-060_202612100526
---

<!--
  Record paired frequency-control regression for the earlier bands.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-060 B2 与 B3 双向调频回退检验

**既有末步宽度引导方法通过两个带对的三种子双向调频回退门：12 个保守 95% 配对命中收益区间的下界均为正。** 六个代表晶胞在 WSL Ubuntu `meep_env` 独立复核，物理带边与远端逐值一致。[冻结规格](../../../experiments/research/EXP-INV-060-B2与B3双向调频回退检验.md) · [逐晶胞交叉评分](../../../runs/20261210/EXP-INV-060_202612100526/cross_scored.csv)

| 带对与目标 | 20262381 下界 | 20262382 下界 | 20262383 下界 |
| --- | ---: | ---: | ---: |
| B2–B3 / 0.39 | 0.4920 | 0.2561 | 0.3342 |
| B2–B3 / 0.43 | 0.3977 | 0.2455 | 0.1913 |
| B3–B4 / 0.44 | 0.1494 | 0.3192 | 0.2348 |
| B3–B4 / 0.49 | 0.0301 | 0.2898 | 0.2178 |

每个带对、种子和输入频率各保留 64 张纯噪声原始输出，同一编号的初始噪声及后验随机流在两个输入下逐值一致。收益是同一目标下匹配输入相对切换输入的配对确认命中差，未判定按保守方式计入区间。[逐批命中与去重](../../../runs/20261210/EXP-INV-060_202612100526/by_seed.csv) · [区间与判据](../../../runs/20261210/EXP-INV-060_202612100526/results.json)

两个带对共提交最多 768 个输出的密集重放，按掩膜和协议去重；远端预留 1,216 分配 CPU 小时。连同六次 WSL 复核和采样工作进程，实际约 511.70 分配 CPU 小时及 0.837 GPU 卡时。[独立复核](../../../runs/20261210/EXP-INV-060_202612100526/wsl_crosscheck.json) · [成本](../../../runs/20261210/EXP-INV-060_202612100526/costs.json)

本结果验证 [EXP-INV-058](EXP-INV-058-B8末步引导三种子复验.md) 的宽度引导及检查点没有损伤上述两个既有调频门；它不能替代 B8 双频门，也不能证明新中心引导保住这些能力。[B8 双频结果](EXP-INV-059-B8双频配对调节复验.md) · [中心引导试点](../../../experiments/research/EXP-INV-063-B8中心引导纯噪声配对试点.md)
