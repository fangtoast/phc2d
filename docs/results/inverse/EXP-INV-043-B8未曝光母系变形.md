---
title: EXP-INV-043 B8 未曝光母系变形
summary: 四个母系的八张子代完成划分审计及 25×25 网格，预算停止时最终频谱均未完成。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-043
evidence_level: solver_replay
evidence_date: 2026-12-09
evidence_scope: 四个开发母系的八张固定正反变形，划分审计及未完成的 WSL 密集频谱
dataset_scope: EXP-DAT-195/v51，B8–B9，保留频率封存窗
validation_backend: wsl_mpb
evidence_status: blocked
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-043_202612090448
---

<!--
  Record the budget-limited B8 lineage deformation feasibility test.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-043 B8 未曝光母系变形

**八张子代均未完成密集频谱，是否存在窗口外可训练区间仍未判定。** 达到本轮 16 分配 CPU 小时的预定上限前，八个 WSL 求解进程按预算停止；这不是 MPB 确认闭隙或求解器失败。按冻结条件，训练对照尚不能启动。[实验规格](../../../experiments/research/EXP-INV-043-B8未曝光母系窗口外变形.md) · [状态与账目](../../../runs/20261209/EXP-INV-043_202612090448/results.json)

| 母系 | 向外变形 | 向内变形 | 最终物理判定 |
| --- | --- | --- | --- |
| field:1385091805 | 32 像素 | 32 像素 | 两张均未判定 |
| F10:8047 | 32 像素 | 32 像素 | 两张均未判定 |
| F50:20319 | 32 像素 | 32 像素 | 两张均未判定 |
| K5:2232 | 32 像素 | 32 像素 | 两张均未判定 |

八张均保留母本两相周期连通分量数；WSL 周期平移、D4 和 1% 像素近重复审计与 1,800 张验证及测试掩膜均无匹配。八张的 9×9、17×17、25×25 网格已完成且身份核对通过，33×33 及最终分辨率检查未完成。已有粗网格不能替代冻结的密集数值门。[掩膜与身份](../../../runs/20261209/EXP-INV-043_202612090448/manifest.json) · [晶胞图](../../../runs/20261209/EXP-INV-043_202612090448/candidate_cells.png) · [划分审计](../../../runs/20261209/EXP-INV-043_202612090448/split_audit/result.json) · [网格盘点](../../../runs/20261209/EXP-INV-043_202612090448/partial_grid_audit.json)

WSL 实际分配 **15.83/16 CPU 小时**，含划分审计；Windows 只读预检另用约 0.002 CPU 小时，训练和 GPU 用量为零。[算力账目](../../../runs/20261209/EXP-INV-043_202612090448/costs.json)

**后续结果：** 已单独冻结预算并复用已完成网格，八张子代续算后均确认开隙，四个母系均有窗口外可训练子代，达到训练设计前置条件。本页保留原预算停点的证据状态。[EXP-INV-044 结果](EXP-INV-044-B8子代窗口外频段.md)
