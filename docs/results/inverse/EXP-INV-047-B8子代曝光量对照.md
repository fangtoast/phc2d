---
title: EXP-INV-047 B8 子代曝光量对照
summary: 固定噪声下高曝光 64 张未出现确认解，代表晶胞经 WSL 独立复核。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-047
evidence_level: solver_replay
evidence_date: 2026-12-09
evidence_scope: 单训练种子在一批固定噪声上的子代曝光量对照
dataset_scope: EXP-DAT-195/v51 与四个开发母系的八张子代，保留原划分及留出窗
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-047_202612091115
---

<!--
  Record the B8 nested exposure pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-047 B8 子代曝光量对照

**固定训练种子 20262381 和一批 64 个噪声时，高曝光组未出现确认覆盖 0.80 的晶胞。** 64 张高曝光频谱完成 M9 密集计算，代表晶胞经 WSL 独立复核；低曝光频谱按掩膜哈希和协议复用。[实验规格](../../../experiments/research/EXP-INV-047-B8子代曝光量配对试点.md) · [逐候选频谱](../../../runs/20261209/EXP-INV-047_202612091115/dense_candidates.csv)

| 组别 | 确认命中 | 确认未中 | 目标未判定 | 确认开隙 | 确认闭隙 | 开闭隙未判定 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 低曝光 | 0 | 59 | 5 | 8 | 50 | 6 |
| 高曝光 | 0 | 61 | 3 | 12 | 46 | 6 |

低曝光的 1,024 个条件全部保留，高曝光新增 7,168 个条件，其他训练位置及验证条件逐值一致。在第 4,500 步前实际分别使用 927 和 6,432 个子代条件；新增条件按四个开发母系均分，保留留出窗和划分。[嵌套条件审计](../../../runs/20261209/EXP-INV-047_202612091115/independent_nested_audit.json) · [频率曝光审计](../../../runs/20261209/EXP-INV-047_202612091115/frequency_exposure_audit.json)

低曝光输出逐值重放，两个采样组的初始噪声和后验随机流终态一致。64 对中 56 对均通过数值门，高曝光相对低曝光的目标裕量变化中位数为 +0.002071；其中 35 对的裕量上升、16 对下降，变化量超过两端不确定度之和。掩膜差异中位数为 2.33% 像素；该开发批仍无确认覆盖，不能用中位数变化替代交付门。[采样核验](../../../runs/20261209/EXP-INV-047_202612091115/sampling_validation.json) · [逐编号对照](../../../runs/20261209/EXP-INV-047_202612091115/paired_by_noise.csv) · [代表晶胞](../../../runs/20261209/EXP-INV-047_202612091115/representative_cells.png)

高曝光 #4 的 M9 带隙为 0.793483–0.798270，目标裕量 -0.001730，总不确定度 0.000424，确认未覆盖；WSL 独立复核的上下带边与 M9 逐值一致。单种子使用已参与开发的噪声批，不能作为独立成功率估计或三种子稳定交付证据。[独立复核](../../../runs/20261209/EXP-INV-047_202612091115/wsl_crosscheck.json)

训练和采样使用 RTX 5090；两次设备检查在训练前失败并单独保留。新增 64 张频谱的 M9 实际分配 38.26 CPU 小时，WSL 独立复核 1.02，物理计算总计 39.28；低曝光 64 张频谱全部复用。训练及采样合计按保守上界计 0.246 GPU 卡时，包含此前设备检查的进程耗时。[资源账目](../../../runs/20261209/EXP-INV-047_202612091115/costs.json) · [训练账目](../../../runs/20261209/EXP-INV-047_202612091115/train_retry2_cost.json)

本次高曝光小试未达到进入三种子复验的门槛；保留全部未判定样本和既定调频门，不能据此否定其他训练方法。
