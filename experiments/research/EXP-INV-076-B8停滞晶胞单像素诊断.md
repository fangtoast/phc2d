---
title: EXP-INV-076 B8 停滞晶胞单像素诊断
summary: 检查替代排序的单像素代理增益是否带来真实带边改善。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-11
primary_layer: L3
---

<!--
  Freeze the stalled-mask single-flip diagnosis.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-076 B8 停滞晶胞单像素诊断

**问题：对现有引导停滞的晶胞，单独检查梯度前八个像素并选择代理裕量最佳者，能否带来真实物理改善？** 对 EXP-INV-075 四张未变化母本，已有 RTX 5090 代理检查显示其中三张存在正增益候选；各选代理增益最高的一张并冻结像素，第四张保留停滞事实。[代理检查](../../runs/20261211/EXP-INV-075_202612110700/stagnation_probe.json) · [配置](../../configs/research/exp_inv_076_b8_ranked_single_flip.yaml) · [母本结果](../../docs/results/inverse/EXP-INV-075-B8追加裕量引导成对诊断.md)

每个母本只翻转冻结的一个像素，核对哈希并复用母本频谱，在 M9 使用相同协议求解三张子代；选一张数值收敛的新增子代作 M9 独立重放。逐对比较物理目标裕量、状态与不确定度，改善需两端通过数值门且增幅大于两端不确定度之和的两倍。至少一对可分辨改善且原确认解保留，才支持独立设计后续方法试验；本定向检查不改写 EXP-INV-075 原门或证明纯噪声交付。若不满足，报告每对结果并探索其他方法。

最多新增三组密集频谱、一组独立重放、40 分配 CPU 小时，候选生成零 GPU；仅 M9 执行 MPB。掩膜身份失配、预计超限或求解失败时停止受影响环节。
