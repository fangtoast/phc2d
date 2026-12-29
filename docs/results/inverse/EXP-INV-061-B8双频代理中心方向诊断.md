---
title: EXP-INV-061 B8 双频代理中心方向诊断
summary: 双频配对中高截断代理中心变化方向与可分辨 MPB 变化一致，绝对中心仍有偏差。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-10
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-061
evidence_level: solver_replay
evidence_date: 2026-12-10
evidence_scope: 三训练种子、192 对同噪声双频生成晶胞的代理与已有远端 MPB 频谱
dataset_scope: EXP-INV-058 与 EXP-INV-059 生成输出
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261210/EXP-INV-061_202612100429
---

<!--
  Record the retrospective B8 paired-frequency proxy audit.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-061 B8 双频代理中心方向诊断

**高截断平面波代理在 165 对可分辨的双频带边中点变化上均与远端密集 MPB 同向，但其绝对中点平均偏高 0.0140。** 这支持进一步验证局部中心梯度，不支持直接用代理绝对频率验收或推断频率命中收益。[冻结规格](../../../experiments/research/EXP-INV-061-B8双频代理中心方向诊断.md) · [逐对方向](../../../runs/20261210/EXP-INV-061_202612100429/paired_directions.csv)

| 比较项 | 可分辨对数 | 代理方向一致 |
| --- | ---: | ---: |
| 带边中点变化 | 165 | 165 |
| 有符号带宽变化 | 149 | 137 |

仅 10 对在两个输入频率下都确认开隙，按训练种子分别为 3、5、2 对；这 10 对的物理带隙中心均随 0.76 输入向低频移动。其他样本至少一端闭隙或开隙未判定，只能称其为带边中点，不能称为物理带隙中心。[已开隙配对](../../../runs/20261210/EXP-INV-061_202612100429/open_pair_analysis.json) · [逐对图](../../../runs/20261210/EXP-INV-061_202612100429/figures/paired_center_shift.png)

同 9×9 网格上，代理 B8/B9 平均绝对误差分别为 0.01338/0.01461，带宽平均绝对误差为 0.001865。方向比较以密集 MPB 为准，两端均通过数值门；中点变化须大于两端总不确定度之和，带宽须大于其两倍。样本和条件已用于开发，165/165 为回顾性描述，不是局部梯度或独立泛化保证。[逐晶胞预测](../../../runs/20261210/EXP-INV-061_202612100429/predictions.csv) · [指标](../../../runs/20261210/EXP-INV-061_202612100429/results.json)

诊断复用 384 张已有掩膜与远端频谱，零新增 MPB 和训练；5090 墙钟约 456.6 秒，保守计 0.127 GPU 卡时。EXP-INV-059 的三例 WSL 复核继续按其独立门处理。[资源账目](../../../runs/20261210/EXP-INV-061_202612100429/costs.json) · [双频规格](../../../experiments/research/EXP-INV-059-B8双频配对调节复验.md)

预设的中心方向筛查门通过；下一步可冻结少量正反界面扰动，以真实 MPB 验证局部中心梯度，再决定是否用于纯噪声生成。最终目标仍包含稳定交付、双向调频和 B2/B3 回退门。