---
title: EXP-INV-072 B8 直接裕量三种子双频复验
summary: 三训练种子以独立新噪声复验 0.80 交付和双向调频。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-10
primary_layer: L3
---

<!--
  Freeze independent three-seed direct-margin verification.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-072 B8 直接裕量三种子双频复验

**问题：单种子双频试点的交付和调频能否在三个训练种子的新噪声批上重复？** 仅当 EXP-INV-071 的预设门和四张 M9 独立重放均通过时执行。[冻结配置](../../configs/research/exp_inv_072_b8_margin_three_seed.yaml) · [单种子规格](EXP-INV-071-B8直接裕量新噪声双频试点.md)

沿用三份冻结检查点和 EXP-INV-071 的四步宽度加四步直接裕量引导、偏差及采样协议；各训练种子分别使用 20270901、20270902、20270903 的新噪声。每种子、每频率各交付 64 张不筛选原始输出；同一训练种子两频率逐编号匹配并核对初始噪声与后验随机流。每张密集 MPB 频谱对两目标交叉评分，并按掩膜哈希和求解协议去重复用。每种子每输入频率选一张通过数值门的代表在 M9 独立重放。

逐种子报告确认命中、确认未中、未判定、去重解数与带边裕量。0.80 三批各至少一张确认解才通过稳定交付；0.76↔0.80 每个方向在三个种子的保守 95% 配对区间下界均为正才通过双向调频。两个门均通过后按原三种子双向判据复验 B2–B3 / 0.39↔0.43 和 B3–B4 / 0.44↔0.49；历史原方法回退证据不能替代本方法验证。不得用局部母本扰动代替纯噪声输出。

预算上限为 384 组新密集频谱、6 组独立重放、700 分配 CPU 小时和 4 GPU 卡时；无训练、不使用封存频率。CPU 求解仅在 M9，RTX 5090 负责采样；掩膜或随机流身份失配、预计超限及求解失败时停止受影响环节。
