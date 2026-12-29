---
title: EXP-INV-053 B8 平面波方向交叉检查
summary: 新配对中平面波近似存在单带边和带宽方向反例，绝对误差仍大。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-053
evidence_level: solver_replay
evidence_date: 2026-12-09
evidence_scope: 单种子 64 对生成掩膜的平面波近似与已有 MPB 对照
dataset_scope: EXP-INV-052 四母系及七母系输出
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-053_202612092125
---

<!--
  Record a paired B8 physics-proxy direction check.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-053 B8 平面波方向交叉检查

**在新增的 64 对生成掩膜中，平面波近似对可分辨的密集 MPB 带边和带宽变化存在反向案例，暂不支持直接用它驱动 B8 开隙。** 这些是同一训练种子的一批开发配对，不是独立泛化评估。[实验规格](../../../experiments/research/EXP-INV-053-B8平面波方向交叉检查.md) · [逐候选预测](../../../runs/20261209/EXP-INV-053_202612092125/pwe_vs_mpb.csv)

| 截断 | B8 方向一致 | B9 方向一致 | 带宽方向一致 | B8 / B9 平均绝对误差 |
| --- | ---: | ---: | ---: | ---: |
| 3 | 39/49 | 38/48 | 26/43 | 0.1370 / 0.1321 |
| 5 | 39/49 | 41/48 | 29/43 | 0.0566 / 0.0579 |

方向比较使用 EXP-INV-052 的密集 MPB 带边，两端均通过数值门，单条带边变化超过两端不确定度之和；带宽变化须超过该和的两倍。平面波近似使用 9×9 波矢；表中绝对误差比较双方同一 9×9 波矢上的带边。按 9×9 MPB 带边计算的单边方向一致数在截断 5 时为 38/45 和 41/46，与密集带边口径不同。[密集带边方向](../../../runs/20261209/EXP-INV-053_202612092125/dense_edge_direction.json) · [带宽方向](../../../runs/20261209/EXP-INV-053_202612092125/width_analysis.json) · [同网格误差](../../../runs/20261209/EXP-INV-053_202612092125/results.json)

本次分析复用四母系与七母系各 64 张输出及其已有频谱，验证掩膜哈希与网格身份；没有新增 MPB 或训练。5090 进程内时间 13.6 秒，约 0.0038 GPU 卡时，不含启动开销。相比此前在另一批微扰上观察到的单边方向一致，新的反例说明不能把该局部结果外推为可靠宽度梯度。[此前核验](EXP-INV-050-B8平面波代理核验.md) · [原始物理批次](EXP-INV-052-B8母系多样性配对.md)

下一步应寻找能对闭隙结构提供更可信方向的物理信号，先用已有频谱或小规模独立复算核验。最终仍以纯噪声 64 张、三种子逐批覆盖和双向调频门为准。