---
title: EXP-INV-060 B2 与 B3 双向调频回退检验
summary: 检查冻结方法是否保留 B2、B3 在三个种子的双向配对调频能力。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-10
primary_layer: L3
---

<!--
  Freeze three-seed paired B2 and B3 frequency-control regression.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-060 B2 与 B3 双向调频回退检验

在 EXP-INV-058 的 B8 / 0.80 三批稳定交付及 EXP-INV-059 的 B8 双频交叉评分完成后，检验冻结方法是否保留 B2–B3 的 0.39↔0.43 和 B3–B4 的 0.44↔0.49 双向调频能力。B8 双频未通过时仍如实报告并检查已有能力，不将 B8 失败解释为回退检查成功。[冻结配置](../../configs/research/exp_inv_060_b2_b3_frequency_regression.yaml) · [原基线](../../docs/results/inverse/EXP-INV-034-九带对交付测试.md)

三个检查点保持不变。每种子、每带对的两个频率使用相同初始噪声和后验随机流，各生成 64 张未经筛选的原始输出；不同种子采用冻结的新噪声。末步引导参数不变，仅将平面波算子的下带索引随指定带对设为 2 或 3。逐对检查初始噪声与后验随机流终态、权重、掩膜哈希及方法身份。按掩膜、带对和求解协议去重，同一晶胞的密集带边对两个目标交叉评分。

每个带对、训练种子和目标方向采用 `paired_hit_gain` 的最不利未判定赋值与保守 95% 区间；每个方向在三个种子的区间下界均为正，才通过该方向的既有验收。逐批报告确认命中、未中、未判定、开闭隙、去重解和带边裕量；每种子每带对各选代表在 WSL 独立复核。非零点估计或单批命中不能替代区间门。

最多 768 张新增密集频谱，预留 1,250 分配 CPU 小时（远端 1,216、WSL 24、采样和汇总 10）与 3.5 GPU 卡时，零训练；保留原证据和实际用量。身份、预算或求解失败时停止受影响环节。两个 B8 目标的调频结论与 B2/B3 回退结论分开报告。