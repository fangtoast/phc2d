---
title: EXP-INV-062 B8 中心梯度正反扰动
summary: 在三个种子目标两侧的六个已有开隙晶胞上检查代理中心梯度。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-10
primary_layer: L3
---

<!--
  Freeze signed local B8 center-gradient perturbations.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-062 B8 中心梯度正反扰动

**问题：高截断代理的局部带边中点梯度能否把真实开隙向目标移动，同时改善目标裕量？** EXP-INV-061 的双频配对中点变化方向一致，但仅为回顾性有限差异，不能直接推断局部梯度或目标命中。[代理筛查](../../docs/results/inverse/EXP-INV-061-B8双频代理中心方向诊断.md) · [冻结配置](../../configs/research/exp_inv_062_b8_center_perturb.yaml)

从已完成远端密集求解的 EXP-INV-058、059 输出中，对每个训练种子分别选一个目标低于带隙和一个目标高于带隙的确认开隙且确认未中母本；各类按目标裕量从大到小选择，平局按频率及编号升序。六个母本与其频率已冻结。母本频谱按哈希复用；截断 15、相同 9×9 波矢的代理中点梯度决定周期界面上各 8 个像素的朝向目标和反向扰动，保存梯度、坐标和代理重算。代理方向无效的扰动停止，不提交受影响样本。

最多 12 张新掩膜按既有密集 TE 协议在 M9 并行求解，并选至少一张通过数值门的代表在 WSL Ubuntu `meep_env` 独立复核。逐母本报告正反与母本的两侧带边、开闭隙、目标覆盖、裕量及不确定度；仅当中点变化大于两端总不确定度之和时计方向可分辨，目标裕量变化同样需超过该和。至少 4 对正反中点变化可分辨、其中不少于 80% 与预测同向，且至少两个不同训练种子的朝向目标扰动相对母本产生可分辨的正向裕量变化，才支持设计新的纯噪声条件引导小试。未通过、反向或未判定均保留；局部扰动不计纯噪声交付。

预留最多 12 张新增密集频谱、31 分配 CPU 小时（远端 25.33、WSL 4）和 0.25 GPU 卡时；无训练。EXP-INV-059 的 WSL 核验和 B2/B3 既有门继续独立执行，代理值不作为物理目标覆盖验收。