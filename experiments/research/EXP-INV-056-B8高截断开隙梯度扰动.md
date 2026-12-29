---
title: EXP-INV-056 B8 高截断开隙梯度扰动
summary: 对四个已求解闭隙晶胞做代理开隙梯度正反扰动并以密集 MPB 检查。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-09
primary_layer: L3
---

<!--
  Freeze B8 signed plane-wave gradient perturbations.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-056 B8 高截断开隙梯度扰动

**问题：在真实生成的闭隙结构上，截断 15 平面波近似的局部带宽梯度能否预测物理开隙变化方向？** EXP-INV-055 在既有生成配对上观察到方向一致数提高，但保留反例，不能据此直接引导生成。[先验结果](../../docs/results/inverse/EXP-INV-055-B8高截断剩余配对检查.md) · [冻结配置](../../configs/research/exp_inv_056_b8_pwe_paired_perturb.yaml)

从 EXP-INV-052 七母系组中，按通过数值门且确认闭隙的晶胞有符号带宽从大到小选前 4 张，编号 54、14、28、5。复用母本掩膜及频谱；以截断 15、相同 9×9 波矢对 B9 下沿减 B8 上沿求梯度，在原掩膜的周期四邻域界面上，分别选择使线性带宽变化最大和最小的 8 个可翻转像素，一次性生成正反两张。逐张保存哈希、像素坐标、梯度值、代理完整重算及预测变化；若梯度或代理方向无效则不提交受影响掩膜。

按掩膜与求解协议去重复用，最多 8 张新掩膜用既有 M9 密集 TE 协议求解；选一张有数值门的候选在 WSL Ubuntu `meep_env` 独立复核。逐对比较正、反扰动以及各自与母本的真实 B8、B9 和有符号带宽；只有变化超过两端总不确定度之和的两倍才计可分辨带宽变化。分别报告闭合、开隙、0.80 覆盖及未判定，反向和不可分辨案例均保留。这是固定开发候选上的局部机制检查，编辑后的晶胞不计纯噪声交付。

预留最多 8 张新增密集频谱、20 分配 CPU 小时（其中 M9 12.67、WSL 4），5090 最多 0.25 GPU 卡时。身份失配、求解失败、预算预计超限或无可验证梯度时停止相应环节。若方向或数值门不支持，则不进入生成引导；若有明确物理信号，再冻结纯噪声逐编号配对小试及原三种子和调频门。