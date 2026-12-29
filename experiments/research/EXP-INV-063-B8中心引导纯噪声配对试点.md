---
title: EXP-INV-063 B8 中心引导纯噪声配对试点
summary: 单种子复用双频噪声对照，评估末步中心引导。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-10
primary_layer: L3
---

<!--
  Freeze the paired development pilot for center guidance.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-063 B8 中心引导纯噪声配对试点

**问题：在既有末步开隙引导后，再按目标方向做最多八个边界像素的中心引导，能否改善纯噪声输出的物理目标覆盖和调频？** 局部梯度通过 [EXP-INV-062](../../docs/results/inverse/EXP-INV-062-B8中心梯度正反扰动.md) 门；局部扰动不等于纯噪声交付。[冻结配置](../../configs/research/exp_inv_063_b8_center_guidance_pilot.yaml)

使用训练种子 20262381、采样种子 20267901 和 EXP-INV-059 原始随机流，对 0.76 与 0.80 各生成 64 张；同条件控制组复用 EXP-INV-059 与 EXP-INV-058 的已有掩膜和密集频谱。每条噪声每种方法只交付一张，确认初始噪声与后验随机流逐值一致。中心引导使用截断 15 和相同 9×9 波矢，仅当代理重算的中心更接近目标且目标裕量严格改善时保留扰动。

按哈希和协议去重后，最多 128 张新增掩膜按既定密集 TE 协议计算；两个目标各选一张通过数值门的代表在 WSL Ubuntu `meep_env` 独立复核。逐目标、逐方法报告确认命中、未中、未判定、带边和目标裕量；配对交叉评分 0.76↔0.80，按原保守 95% 区间评价频率切换，并比较与控制组逐噪声的命中变化。两个目标方向下界均为正才支持冻结方法进入新噪声三种子复验；若不满足，保留结果并据物理带边诊断，不将单种子试点计作稳定交付。

预留最多 128 组新增密集频谱、213 分配 CPU 小时（远端 202.67、WSL 8 和工作进程余量）及 1 GPU 卡时；不训练，不使用封存频率。远端调度额度不足时等待，不改变输出或评价标准。
