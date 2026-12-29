---
title: EXP-INV-049 B8 可行母系几何距离
summary: 复用密集频谱和开发集认证晶胞，比较不同训练种子的生成几何与可行母系的距离。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-09
primary_layer: L3
---

<!--
  Freeze a geometry-distance diagnostic on existing solver evidence.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-049 B8 可行母系几何距离

高曝光与带边引导都未在单种子开发批交付确认解。**检查这些原始输出和成功检查点的输出是否位于已认证可行母系附近**，为下一项训练或生成机制选择提供几何证据；距离与频谱可行性不等价。

固定 B8–B9 / 0.80 在开发集确认覆盖目标的母系，每个母系选认证目标裕量最大的晶胞作为代表。复用 EXP-INV-037/039 的两个训练检查点、两批噪声交叉结果，以及 EXP-INV-047 的高曝光 64 张原始输出；逐个验证掩膜、样本文件哈希及既有密集判定。对每张输出计算周期平移和 D4 对称下的最小像素 Hamming 距离，报告每格分布、确认解及同编号跨检查点配对。以现有 CPU 实现抽样核验加速算法，统计仅为回顾性描述，不选择最终测试样本，也不能推断距离导致覆盖。[冻结配置](../../configs/research/exp_inv_049_b8_geometry_distance.yaml) · [交叉证据](../../docs/results/inverse/EXP-INV-039-B8权重与噪声交叉对照.md) · [高曝光结果](../../docs/results/inverse/EXP-INV-047-B8子代曝光量对照.md)

仅复用已有频谱，零新增 MPB；计算预留 0.25 GPU 卡时和 2 分配 CPU 小时。几何与频谱身份不一致时停止该候选的比较。
