---
title: EXP-INV-038 B8 局部边界成对扰动
summary: 复用两个母本频谱，检验四张局部正反扰动对 B9 和 0.80 目标裕量的影响。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-08
primary_layer: L3
---

<!--
  Freeze the paired B8 boundary perturbations.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-038 B8 局部边界成对扰动

复用 EXP-INV-037 独立批的 20262381 / #23 和 20262382 / #11 母本频谱。每个母本在固定界面做向外和向内两张掩膜，各翻转 8 像素。保持两相周期四邻域连通分量数。母本、坐标、求解参数与预算见配置。[配置](../../configs/research/exp_inv_038_b8_boundary_pair.yaml) · [母本证据](../../docs/results/inverse/EXP-INV-037-B8同噪声权重对照.md)

四张新掩膜使用 WSL Ubuntu 的 meep_env 和 EXP-INV-037 同一密集 TE MPB 协议。逐张报告 B9(Γ)、全区 min B9、max B8、极值波矢及目标裕量。比较频移时采用母本与扰动掩膜的误差和。通过数值门且 0.80 裕量大于新掩膜总不确定度时，记为确认覆盖。完成四张后结束本轮实验。

原预留为每张 90 分钟、合计 6 分配 CPU 小时。根据前两档网格的实测用时，执行时在最后一档网格开始时从已完成的阶段续算，续算阶段每张最多 75 分钟，合计上限更新为 11 分配 CPU 小时。掩膜和物理协议沿用冻结配置。计划内续算、求解失败、超时和未收敛分别记录。
