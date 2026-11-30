---
title: 逆向实验证据
summary: 按实验编号查逆向实验的结论、验证范围及运行产物，另列训练环境预检。
page_type: landing
status: draft
audience: 光子晶体研究者与实验复现者
owner: 研究生维护，导师审阅科学判断
last_reviewed: 2026-11-30
reading_time: 1 minute
primary_layer: L3
---

<!--
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 逆向实验证据

要查某次实验，先到[按编号排列的结果表](../results.md#inverse-evidence-index)选择对应记录。同一编号可以有校准、首轮采样和追加复核，候选数与通过条件以该行对应的记录为准。

| 复查的问题 | 原始证据 |
|---|---|
| 五个独立来源的终点各有多少个覆盖目标 | [EXP-INV-016 方法与物理终点比较表](../../../runs/20261105/EXP-INV-016_202611050714/figures/independent_comparison_table.csv) |
| 九带对中哪些通过，固定批次为何停止 | [EXP-INV-022 检查点、带对与预算审计](../../../runs/20261117/EXP-INV-022_multiband_202611172130/acceptance_audit.json) |
| 换输入频率后，原始生成的已确认命中如何变化 | [EXP-INV-026 按种子配对的交叉频率矩阵](../../../runs/20261123/EXP-INV-026_202611231442/frequency_switch_cross_matrix.json) |

## 环境与历史记录

[EXP-INV-024 远程 GPU 环境预检](../../results/inverse/EXP-INV-024-远程环境预检.md)记录了一轮训练的设备与软件环境。[旧逆向结果目录](../../results/inverse/README.md)保留 Test625、Stage-A 与其他早期协议。
