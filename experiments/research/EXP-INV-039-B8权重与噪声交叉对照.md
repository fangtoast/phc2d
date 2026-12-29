---
title: EXP-INV-039 B8 权重与噪声交叉对照
summary: 交换两个旧 U-Net 检查点的冻结噪声批，区分检查点、噪声批和交互对 0.80 交付的影响。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-08
primary_layer: L3
---

<!--
  Freeze the B8 checkpoint and noise crossover.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-039 B8 权重与噪声交叉对照

冻结旧 U-Net 的 20262381 与 20262382 检查点。复用 EXP-INV-037 的 20264211 与 20264311 两批噪声，构成四格。已有对角线各 64 张，重新生成核对连续输出后复用原频谱。补齐两个交叉格，每格 64 张原始晶胞。[配置](../../configs/research/exp_inv_039_b8_noise_cross.yaml) · [已有对角线](../../docs/results/inverse/EXP-INV-037-B8同噪声权重对照.md#三组独立新噪声)

保持初始噪声、随机后验、300 步余弦调度、子批大小 16 和零阈值。在相同噪声编号下比较确认命中、确认闭合、开隙但目标在带隙外、未判定与双带边。两批噪声是有限对照，可用于选择下一验证方向。按冻结的密集 TE MPB 口径执行，WSL Ubuntu meep_env 每个新增格独立复核一个代表。最多新增 128 张密集频谱，M9 预留 202.67 分配 CPU 小时，WSL 预留 4 小时。包括身份复验的采样上限 0.25 GPU 卡时。身份失配、求解失败或预计超限时停在受影响环节。
