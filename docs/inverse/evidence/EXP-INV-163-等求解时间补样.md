---
title: EXP-INV-163 等求解时间补样
summary: 等最终求解进程时间回放中，定向生成在两个频率、三个种子均获得更多窗口样本。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-163
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 既有 MPB 带边的开发统计，未新增求解
dataset_scope: 034 的 B3–B4 全部 576 例
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-163_202612190328
---

# 等求解时间补样

按相同的最终求解进程时间预算回放，0.49 附近定向生成获得的开隙样本数是自由生成的 3.85 倍，0.44 附近为 2.85 倍。两项目标的三个训练种子均同向。这里统计带隙中点距目标不超过 0.01 的样本，倍数为三种子平均数之比。

| 目标 | 训练种子 | 每种方法预算（进程小时） | 定向平均数 | 自由平均数 |
|---|---:|---:|---:|---:|
| 0.49 | 20262381 | 19.88 | 7.10 | 1.01 |
| 0.49 | 20262382 | 18.26 | 7.46 | 3.58 |
| 0.49 | 20262383 | 19.91 | 6.86 | 0.97 |
| 0.44 | 20262381 | 14.24 | 9.36 | 2.77 |
| 0.44 | 20262382 | 14.77 | 16.71 | 5.26 |
| 0.44 | 20262383 | 19.91 | 14.82 | 6.35 |

[034 的候选](../../../runs/20261219/EXP-INV-163_202612190328/candidates.csv)复用了 027 自由生成和 032 的 0.49 求解记录。576 个掩膜和计时日志均唯一，全部匹配。每组 64 对候选按[实验设计](../../../experiments/research/EXP-INV-163-等求解时间补样.md)重排 2000 次。闭隙和未决均计入时间。不同历史批次的硬件负载可能影响计时，重排不能消除这种混杂。最终进程时间不含失败重试、排队、训练和预筛，无法推算完整获取成本。

本结果支持用定向生成补充指定频率附近的样本。[162](EXP-INV-162-稀缺区间补样.md)尚未证明这些样本稳定改善带宽预测。下一步核查 v51 可比计时，继续比较同预算下的规律学习效果。

[逐例计时来源](../../../runs/20261219/EXP-INV-163_202612190328/history.csv) · [预算与回放](../../../runs/20261219/EXP-INV-163_202612190328/metrics.json) · [复核](../../../runs/20261219/EXP-INV-163_202612190328/verification.log)
