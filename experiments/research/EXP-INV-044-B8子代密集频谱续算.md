---
title: EXP-INV-044 B8 子代密集频谱续算
summary: 在独立预算内复用八张冻结子代的已完成网格，完成物理与训练区间判定。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-09
primary_layer: L3
---

<!--
  Resume the frozen B8 lineage spectra with a separate working budget.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-044 B8 子代密集频谱续算

续算 EXP-INV-043 的全部八张固定掩膜，不生成新掩膜。逐项校验掩膜哈希、波矢、分辨率、求解协议及已完成分片，复用 9×9、17×17、25×25 和已完成的局部细化，仅对未完成阶段继续求解。原运行的划分审计与母系身份保持不变。[前一阶段](../../docs/results/inverse/EXP-INV-043-B8未曝光母系变形.md) · [配置](../../configs/research/exp_inv_044_b8_lineage_resume.yaml)

在 WSL Ubuntu `meep_env` 沿用原 33×33、分辨率和不确定度门。只有通过数值门、带隙宽度大于两倍误差，且将认证区间按误差和 10% 内缘收紧后仍存在封存窗外正长度区间的子代才可训练；至少两个独立母系各有一张时，进入保持划分、步数和频率留出条件的训练对照设计。候选选择已使用 0.80 开发目标；八个最终封存频率继续留待方法冻结后评估。

本续算另行预留最多 24 分配 CPU 小时，八个进程并行、单次上限 10200 秒；按实际墙钟累计监控总预算，接近上限时停止未完成进程。GPU、训练与新掩膜均为零。分别记录上一轮已用 15.83 CPU 小时和本轮实际用量，超时、预算停止、数值未收敛和求解失败不计为确认闭隙。
