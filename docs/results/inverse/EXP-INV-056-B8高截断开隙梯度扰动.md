---
title: EXP-INV-056 B8 高截断开隙梯度扰动
summary: 三对通过数值门的正反扰动与代理带宽方向一致，尚无确认覆盖。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-056
evidence_level: solver_replay
evidence_date: 2026-12-09
evidence_scope: 四张闭隙母本及其 8 张固定界面扰动和 1 张 WSL 独立复核
dataset_scope: EXP-INV-052 七母系开发噪声输出
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-056_202612092142
---

<!--
  Record the signed B8 local gradient perturbation check.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-056 B8 高截断开隙梯度扰动

**四对界面扰动中，三对通过数值门且带宽差可分辨，三对均与代理预期方向一致；四张增宽扰动均未确认覆盖 0.80。** 第四对有一端未通过数值门，不计入方向一致数。这是四个选定生成晶胞的局部机制证据，不是纯噪声交付结果。[冻结规格](../../../experiments/research/EXP-INV-056-B8高截断开隙梯度扰动.md) · [逐张结果](../../../runs/20261209/EXP-INV-056_202612092142/candidate_results.csv)

| 母本编号 | 正向减反向带宽变化 | 保守不确定度 | 方向判定 | 正向扰动目标判定 |
| --- | ---: | ---: | --- | --- |
| 54 | +0.007447 | 0.001917 | 未判定：一端未过数值门 | 未判定 |
| 14 | +0.003211 | 0.000685 | 可分辨，同向 | 确认未中 |
| 28 | +0.003944 | 0.000770 | 可分辨，同向 | 确认未中 |
| 5 | +0.005106 | 0.000861 | 可分辨，同向 | 确认未中 |

四个母本按已知确认闭隙样本的有符号带宽排序选取；每种扰动翻转 8 个周期界面像素。带宽变化的保守不确定度取两端总不确定度之和的两倍。编号 14 和 5 的正向扰动相对母本也分别产生可分辨的正向带宽变化；编号 28 相对母本的变化不可分辨。三张通过数值门的正向结果仍确认闭隙。[晶胞与带边](../../../runs/20261209/EXP-INV-056_202612092142/figures/paired_cells_edges.png) · [物理对照](../../../runs/20261209/EXP-INV-056_202612092142/m9_summary.json)

编号 54 的反向扰动经 WSL Ubuntu `meep_env` 独立复核，与 M9 两侧带边逐值一致。M9 与 WSL 合计预留 16.67 分配 CPU 小时，实际分配 7.31 CPU 小时；5090 准备阶段保守计约 0.008 GPU 卡时。准备进程在完成掩膜和清单写入后因摘要打印错误退出，已独立核验身份与坐标，并保存更正脚本；没有重生成掩膜。[WSL 复核](../../../runs/20261209/EXP-INV-056_202612092142/wsl_crosscheck.json) · [预算](../../../runs/20261209/EXP-INV-056_202612092142/costs.json) · [输入核验](../../../runs/20261209/EXP-INV-056_202612092142/prepare_audit.json)

此前高截断在既有生成配对中仍有带宽方向反例；此处同向结果只支持进入冻结的单种子纯噪声小试，不证明一般梯度可靠或稳定交付。[高截断对照](EXP-INV-055-B8高截断剩余配对检查.md) · [末步引导试点](../../../experiments/research/EXP-INV-057-B8末步开隙引导配对试点.md)