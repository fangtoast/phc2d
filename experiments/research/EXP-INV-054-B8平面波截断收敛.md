---
title: EXP-INV-054 B8 平面波截断收敛检查
summary: 复用已求解的配对掩膜检查较高平面波截断能否改善带边和带宽方向。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-09
primary_layer: L3
---

<!--
  Freeze the B8 finite-plane-wave convergence check.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-054 B8 平面波截断收敛检查

**问题：更高平面波截断能否改善生成晶胞上的带边误差和开隙变化方向？** EXP-INV-053 的截断 5 仍有较大误差和方向反例，故不能直接当成引导。本检查复用其四母系与七母系 64 对中的 8 对，按密集 MPB 两端均通过数值门、带宽变化可分辨后，依编号升序取前 8 对；这是一项利用既有标签的回顾性开发分析。[已有结果](../../docs/results/inverse/EXP-INV-053-B8平面波方向交叉检查.md) · [冻结配置](../../configs/research/exp_inv_054_b8_pwe_convergence.yaml)

在同一 9×9 波矢上比较截断 8、11、15 与已有截断 3、5，逐张核验掩膜哈希与 MPB 求解身份。报告同网格 B8、B9 绝对误差，密集带边和带宽可分辨配对的方向，以及相邻截断变化；截断间收敛不能替代物理真值。每档先检查首样本有限梯度并估算耗时，预计超剩余预算或求解异常停止该档与更高档，保留已完成档。

不新增 MPB 或训练，RTX 5090 预留至多 0.75 GPU 卡时、CPU 至多 2 小时；其他设备上的现有任务不受影响。仅当误差和方向结果支持进一步研究时，才设计跨样本物理引导验证；最终必须回到三个训练种子各 64 张纯噪声输出与原调频门。