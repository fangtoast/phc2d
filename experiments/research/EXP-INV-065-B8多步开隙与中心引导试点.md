---
title: EXP-INV-065 B8 多步开隙与中心引导试点
summary: 单种子配对检验多步宽度和中心引导的纯噪声效果。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-10
primary_layer: L3
---

<!--
  Freeze a paired pilot conditioned on the independent width gate.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-065 B8 多步开隙与中心引导试点

**问题：先重复增宽，再有限移动带隙中心，能否改善纯噪声生成的目标频率控制？** 仅在 [EXP-INV-064](EXP-INV-064-B8近闭隙多步开隙诊断.md) 的预设物理门及 WSL 独立复核均通过后执行。局部扰动证据不计纯噪声交付。[冻结配置](../../configs/research/exp_inv_065_b8_iterated_width_center_pilot.yaml)

使用训练种子 20262381、采样种子 20267901 和 EXP-INV-059 的固定随机流，对 0.76 与 0.80 各生成 64 张。末步按同一截断 15、9×9 代理执行四次宽度引导，每次最多翻转八个周期边界像素且代理重算增宽；再执行最多八像素中心引导，仅当代理中心更接近目标且目标裕量改善时保留。每条噪声输出一张，不筛选；同条件控制组复用 EXP-INV-059 与 EXP-INV-058 的已有频谱。核对噪声与后验流逐值一致。

按哈希和求解协议去重后，最多 128 张新增掩膜进行密集 TE 求解；两目标各选至少一张通过数值门的代表在 WSL Ubuntu `meep_env` 独立复核。报告两目标逐候选带边、开闭隙、确认命中和未判定，与控制组逐噪声比较，并按原保守 95% 区间对两目标交叉评分。两个方向的下界均为正才支持冻结方法进入新噪声三种子复验；否则保留失败结果并继续诊断。预留最多 128 组密集频谱、213 分配 CPU 小时和 1 GPU 卡时，无训练，不使用封存频率。
