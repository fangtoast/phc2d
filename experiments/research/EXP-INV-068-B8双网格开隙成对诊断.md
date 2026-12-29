---
title: EXP-INV-068 B8 双网格开隙成对诊断
summary: 对相同闭隙母本比较两种代理网格的宽度引导和物理效果。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-10
primary_layer: L3
---

<!--
  Freeze paired proxy-grid guidance on closed B8 cells.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-068 B8 双网格开隙成对诊断

**问题：加密代理波矢网格能否让相同闭隙母本的宽度引导取得更可靠的物理增宽？** EXP-INV-067 的固定开发样本中，17×17 代理减少了部分 9×9 假开隙，仍有假开隙存在。该诊断使用已生成母本，不计为新的纯噪声交付。[前项结果](../../docs/results/inverse/EXP-INV-067-B8偏差修正配对试点.md) · [冻结配置](../../configs/research/exp_inv_068_b8_paired_grid_guidance.yaml)

从前项修正组 0.80 的十张代理与密集 MPB 均闭隙样本中，按已保存的 17×17 代理宽度由大到小选前八张；编号 11、5、49、44、63、9、3、55。每个母本分别使用截断 15 的 9×9 和 17×17 代理，执行四步相同的周期边界宽度引导，每步最多翻转八像素，代理重算宽度未增加则拒绝。每个方法每母本只交付最终一张；按掩膜哈希和求解协议复用已有频谱，不对输出排序。

用 M9 密集 TE 频谱计算最多 16 张新掩膜，选两张通过数值门的代表在 M9 独立重放；复用母本频谱。逐对报告物理带宽、0.80 裕量、开闭隙、像素变化和数值不确定度。宽度差须超过两端不确定度之和的两倍才称可分辨。若至少四对中 17×17 比 9×9 可分辨增宽，且至少一张确认开隙，支持冻结该方法进入纯噪声配对试点；否则保留负结果并检查代理误差和引导停滞。该门仅决定下一项试验，不替代双向调频的三种子验收。

预留最多 16 组新密集频谱、两组独立重放、60 分配 CPU 小时和 1 GPU 卡时，无训练。CPU 求解与独立重放仅使用 M9；本机仅执行 RTX 5090 代理计算。掩膜身份不一致、预计超限或求解失败时停在受影响环节。
