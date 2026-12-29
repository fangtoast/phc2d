---
title: EXP-INV-059 B8 双频配对调节复验
summary: 在稳定交付门通过后以同噪声切换 0.76 和 0.80 并交叉评分。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-10
primary_layer: L3
---

<!--
  Freeze the paired B8 frequency-control replay.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-059 B8 双频配对调节复验

仅当 EXP-INV-058 三个训练种子的 0.80 独立批均有密集 MPB 确认解、三个 WSL 独立复核一致且预算和身份门通过后开始。检验目标从 0.76 切到 0.80 时，同一噪声编号的输出是否更倾向覆盖新目标，并分别报告两方向。[稳定交付规格](EXP-INV-058-B8末步引导三种子复验.md) · [冻结配置](../../configs/research/exp_inv_059_b8_paired_frequency.yaml)

每个训练种子沿用其 EXP-INV-058 冻结检查点和该批 64 个独立噪声：两个频率使用相同初始噪声及后验随机流，检查点与引导保持不变。逐值重放 0.80 输出并复用其频谱；对 0.76 生成每编号一张未经筛选的原始输出，以相同密集 MPB 协议求解尚未缓存的掩膜。每个输出的两侧带边分别对 0.76 与 0.80 交叉评分，记录完整 2×2 命中和未判定表及逐编号裕量。

每个种子、每个方向使用 `paired_hit_gain` 对匹配目标与切换目标的命中差给出对未判定最不利赋值的保守 95% 区间。只有某方向三个种子的下界均为正才报告该方向可重复调频；未达到也如实列出各批交付、未判定和区间。每个种子的 0.76 输出选一例在 WSL 独立复核；0.80 已有三例独立复核。带宽引导的代理绝对值不用于验收。

零训练，最多 192 张新增密集频谱，预留 320 分配 CPU 小时（远端 304、WSL 12、采样进程 4）和 1 GPU 卡时。身份、随机流、数值、求解或预算门失败时停止受影响环节。稳定交付和该项调频不能代替 B2/B3 既有双向调频回退验收。