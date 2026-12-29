---
title: EXP-INV-067 B8 偏差修正新噪声配对试点
summary: 在全新配对噪声上比较固定代理偏差修正与未修正引导。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-10
primary_layer: L3
---

<!--
  Freeze the new-noise bias-correction paired pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-067 B8 偏差修正新噪声配对试点

**问题：将已冻结的代理中点偏差用于中心引导，能否在全新噪声上改善 B8 双向频率控制？** [EXP-INV-066](../../docs/results/inverse/EXP-INV-066-B8多步引导代理偏差诊断.md) 在未参与校准的编号上通过误差改善门，但不证明物理目标命中。[冻结配置](../../configs/research/exp_inv_067_b8_bias_corrected_pilot.yaml)

使用训练种子 20262381 和新采样种子 20268901；两方法、两目标各 64 张，以编号匹配初始噪声及后验随机流。两组均先执行四次最多八像素的宽度引导和一次最多八像素中心引导；未修正组代理目标为输入频率，修正组分别在 0.76 和 0.80 输入时把代理目标提高 0.012008368968963623 和 0.013196736574172974。偏差只来自 EXP-INV-066 的 0–31 校准编号，不使用本试点物理结果调整。代理重算不满足目标靠近且裕量改善时保留原掩膜，每条噪声每方法只交付一张，不排序。

按掩膜哈希和协议去重后最多 256 张新增密集 TE 频谱；每方法每目标至少选一张通过数值门的代表在 WSL Ubuntu `meep_env` 独立复核。报告逐候选物理带边、确认命中、未中、未判定和去重解数，分别计算每方法双向频率切换的保守 95% 配对区间及修正对照的配对区间。修正组两个频率方向的保守区间下界均为正且 0.80 有确认解时，冻结方法并进入新噪声三训练种子复验；否则保留负结果并诊断。B2/B3 原方法证据不自动转移到新方法，三种子 B8 门通过后须按原判据复验。

预留最多 256 组新增密集频谱、430 分配 CPU 小时（远端 405.33、WSL 16 和工作进程余量）、2 GPU 卡时；无训练，不使用八个封存频率。
