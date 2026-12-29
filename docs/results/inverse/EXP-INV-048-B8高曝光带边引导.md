---
title: EXP-INV-048 B8 高曝光带边引导
summary: 高曝光检查点配合既有带边引导后，64 张仍无确认覆盖 0.80。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-048
evidence_level: solver_replay
evidence_date: 2026-12-09
evidence_scope: 单训练种子及一批固定噪声的高曝光与带边引导组合对照
dataset_scope: EXP-DAT-195/v51 与四个开发母系的八张认证子代
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-048_202612091652
---

<!--
  Record the B8 exposure and guidance pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-048 B8 高曝光带边引导

**高曝光检查点叠加固定 0.20 带边引导后，64 张原始输出仍无确认覆盖 0.80 的晶胞。** 其中 62 张确认未中、2 张未判定；12 张确认开隙、48 张确认闭隙，另 4 张开闭隙未判定。无引导高曝光对照同批为 0 命中、61 未中、3 未判定。[实验规格](../../../experiments/research/EXP-INV-048-B8高曝光带边引导试点.md) · [逐候选带边](../../../runs/20261209/EXP-INV-048_202612091652/dense_candidates.csv) · [高曝光基线](EXP-INV-047-B8子代曝光量对照.md)

两个方法使用相同的训练种子、检查点、初始噪声和后验随机流，零引导输出逐值重放。19 张引导掩膜与基线完全相同；其余每张改变 1–9 像素。61 对两端通过数值门，目标裕量变化中位数为 +0.000080；其中 13 对上升、2 对下降且变化超过两端不确定度之和。该批已参与开发，不是独立成功率估计。[采样核验](../../../runs/20261209/EXP-INV-048_202612091652/sampling_validation.json) · [逐编号配对](../../../runs/20261209/EXP-INV-048_202612091652/paired_by_noise.csv) · [配对摘要](../../../runs/20261209/EXP-INV-048_202612091652/paired_summary.json)

最接近目标的 #4 与 EXP-INV-047 的 #4 掩膜和求解协议完全一致，复用当时的 WSL 独立频谱，上下带边与 M9 逐值一致，确认未覆盖 0.80。开始重复复核后发现该一致性，及时停止重复计算，已发生用量计入本轮。[复核对照](../../../runs/20261209/EXP-INV-048_202612091652/wsl_crosscheck.json) · [原 WSL 复核](../../../runs/20261209/EXP-INV-047_202612091115/wsl_crosscheck.json)

按哈希和协议复用 19 张频谱，新增 45 张 M9 频谱；本轮分配 CPU 约 26.05 小时，采样约 0.041 GPU 卡时。停止条件为单种子无确认解，故结束该组合试点；三种子稳定交付和 B8、B2/B3 双向调频目标仍未完成。[资源账目](../../../runs/20261209/EXP-INV-048_202612091652/costs.json)
