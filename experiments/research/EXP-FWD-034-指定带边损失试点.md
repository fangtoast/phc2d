---
title: EXP-FWD-034 指定带边损失试点
summary: 在紧凑 Global–Local 上配对比较标准化整谱 MSE 和 B4–B5 带边辅助损失。
page_type: research_experiment
status: draft
audience: 正向模型和逆向设计研究者
owner: fangtoast
last_reviewed: 2026-12-01
reading_time: 3 minutes
primary_layer: L3
---

<!--
  Paired validation-only target band-edge loss pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-FWD-034 指定带边损失试点

在相同模型、训练数据和训练预算下，加权监督 B4–B5 两侧带边，能否降低目标频率 0.57 的裕量误差，同时保持整谱精度？

| 冻结项 | 试点合同 |
|---|---|
| 来源 | K5 Binary 10k，使用 HDF5 原始 `idx_train` 与 `idx_val`。训练集按确定性 sample-ID 哈希选择嵌套子集 256，验证沿用完整 1,000 个晶胞。按选定训练标签拟合标准化器。测试标签全程封存 |
| 两组共有 | `global_local_band_operator_v1`，宽 16、深 2、频域 modes 4 × 4、GroupNorm 4 组、周期局部核 3 × 3。seed 0，AdamW，学习率 5 × 10⁻⁴，权重衰减 10⁻⁵，FP32，micro batch 32，effective batch 64，固定 20 epoch。两组均按验证 B2–B10 MRE 最低值取 checkpoint |
| 唯一变量 | 候选使用标准化整谱 MSE，加 0.1 倍 Smooth L1。先将谱还原到物理频率，再取全部既有波矢上 B4 最大值和 B5 最小值，带边残差除以训练集该两带的平均标准差。基线仅设 `training.loss: normalized_full_matrix_mse` |
| 计算环境 | 本地 WSL Ubuntu 的 `meep_env`，设置 `CUDA_DEVICE_ORDER=PCI_BUS_ID`，确认 `cuda:1` 对应 RTX 5090 后顺序运行两组。验证计时含数据传输、网络与指标计算 |

以 $L=\max_k \omega_4(k)$、$U=\min_k \omega_5(k)$ 计算归一化频率裕量 $m=\min(0.57-L,U-0.57)$。在全部验证样本上计算 $L$、$U$、$m$ 的 MAE，以 $m>0$ 交叉统计真实与预测命中。试点支持进一步确认需同时满足三项条件：

1. 上、下带边的 MAE **各自下降**。
2. 裕量 MAE 相对 MSE 基线至少下降 **5%**。
3. B2–B10 MRE 相对基线回退不超过 **5%**。

验证集没有目标正例时，命中召回与正例排序保持未评估。单种子验证仅决定此损失设定是否值得扩展。使用新 MPB 标签、独立测试集和主动学习的计算收益属于后续问题。

[候选配置](../../configs/research/full_cell_target_pair_exp_fwd_034_v1.yaml)由原生 `python -m phc2d.forward.full_cell` 接收，两个 run 均使用参数 `--model global_local_band_operator_v1 --seed 0` 和各自 `--run-dir`。基线复制同一配置后替换唯一损失字段。每组保留解析配置、训练记录、validation-best 权重、验证指标与运行耗时，配对结果另存 `comparison.json`。
