---
title: EXP-INV-054 B8 平面波截断收敛检查
summary: 截断提高后误差下降，但所选八对的带宽方向仍有反例。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-054
evidence_level: solver_replay
evidence_date: 2026-12-09
evidence_scope: 8 对生成掩膜的平面波截断与已有 MPB 频谱对照
dataset_scope: EXP-INV-052 四母系及七母系输出
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-054_202612092132
---

<!--
  Record the B8 plane-wave convergence check.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-054 B8 平面波截断收敛检查

**提高截断可降低这 8 对晶胞的带边误差，但截断 15 的带宽变化方向仍有 2/8 个反例。** 同网格 B8/B9 平均绝对误差从截断 5 的 0.0507/0.0527 降至截断 15 的 0.0122/0.0126，仍大于目标附近的典型确认裕量。[冻结规格](../../../experiments/research/EXP-INV-054-B8平面波截断收敛.md) · [逐对结果](../../../runs/20261209/EXP-INV-054_202612092132/comparison.json)

| 截断 | B8 / B9 平均绝对误差 | 带宽平均绝对误差 | B8 方向一致 | B9 方向一致 | 带宽方向一致 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3 | 0.1210 / 0.1190 | 0.0117 | 7/8 | 6/7 | 5/8 |
| 5 | 0.0507 / 0.0527 | 0.0083 | 7/8 | 6/7 | 5/8 |
| 8 | 0.0273 / 0.0281 | 0.0056 | 8/8 | 7/7 | 6/8 |
| 11 | 0.0185 / 0.0189 | 0.0037 | 8/8 | 7/7 | 6/8 |
| 15 | 0.0122 / 0.0126 | 0.0026 | 8/8 | 7/7 | 6/8 |

绝对误差比较平面波近似和 MPB 在同一 9×9 网格上的带边；方向比较独立密集带边，单边变化超过两端不确定度之和、带宽变化超过该和的两倍才纳入。按既有密集结果选取前 8 对可分辨带宽变化，是回顾性开发检查，不代表独立总体性能。[逐掩膜预测](../../../runs/20261209/EXP-INV-054_202612092132/predictions.csv) · [原配对](EXP-INV-052-B8母系多样性配对.md)

三个新截断的首样本梯度均有限；RTX 5090 完整运行墙钟 41.17 秒，保守计约 0.0115 GPU 卡时，零新增 MPB。首次输入检查发现冻结编号与规则不符，修正后一次因同分钟目录重名退出，均在 GPU 求解前停止；两次记录保留。[首次输入门](../../../runs/20261209/EXP-INV-054_202612092131/preflight_failure.json) · [运行状态](../../../runs/20261209/EXP-INV-054_202612092132/results.json)

高截断值得在其余配对上进一步检验，但本次误差和反例不支持直接用于绝对目标或宣称可靠的开隙引导。最终仍以三种子每批 64 张纯噪声输出和密集 MPB 验收为准。