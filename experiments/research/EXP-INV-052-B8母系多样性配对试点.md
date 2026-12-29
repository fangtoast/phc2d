---
title: EXP-INV-052 B8 母系多样性配对试点
summary: 保持子代条件总次数，比较四个与七个开发母系的纯噪声交付。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-09
primary_layer: L3
---

<!--
  Freeze the B8 fixed-exposure lineage-diversity comparison.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-052 B8 母系多样性配对试点

**问题：在相同子代抽样总量下，将四个母系扩充为七个，能否改善 B8–B9 / 0.80 的纯噪声交付？** EXP-INV-047 的四母系高曝光组 0/64；EXP-INV-051 的 M9 初步结果中三个额外母系有可训练子代，但代表晶胞的独立复核尚在进行。只有 EXP-INV-051 完成、WSL 结果与 M9 一致且至少两个新母系通过划分及物理门，才能开始本试点；若实际通过母系与配置不同，重新冻结配置后再运行。[基线](../../docs/results/inverse/EXP-INV-047-B8子代曝光量对照.md) · [新增母系规格](EXP-INV-051-B8扩充未曝光母系.md) · [冻结配置](../../configs/research/exp_inv_052_b8_lineage_diversity.yaml)

从同一初始检查点和训练种子重训 5000 步，固定第 4500 步读出；保持模型、优化器、验证条件、留出窗与原母系划分。固定 EXP-INV-047 的 8192 个 B8 子代抽样位置和总量，把四个原母系与通过门的三个新母系尽量等量分配，使用各自认证并误差收紧的窗外频段；其他位置逐值不变。子代来自开发集，母系依据 0.80 开发目标选取，不构成结构盲选。新子代必须通过评价集近重复审计与原母系划分核验，扩展数据时保留原始基线记录和身份。

以与 EXP-INV-047 相同的初始噪声与后验随机流生成 64 张未经筛选的原始掩膜；先逐值重放四母系基线，再按掩膜和求解协议复用既有频谱，其余候选用 M9 密集 MPB，选代表在 WSL Ubuntu `meep_env` 独立复核。逐组和逐编号报告确认命中、确认未中、未判定、开闭隙、几何去重与带边裕量。该开发噪声不用于独立成功率估计。

单种子若至少一张确认解且独立复核一致，冻结方法，进入三个训练种子各 64 张独立噪声复验，再检查 0.76↔0.80 和 B2/B3 双向调频原门；否则记录失败模式并结束试点。训练与采样最多 1.25 GPU 卡时；最多新增 64 张密集频谱，物理与划分审计预留 106 分配 CPU 小时，含 WSL 4 小时。身份、留出窗、划分或求解协议不符时停止相关环节。
