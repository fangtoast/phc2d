---
title: EXP-INV-310 两步编辑的场变化位置
summary: 更新场能改善第二步带边预测，近邻贡献是否大于远处仍不确定。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-310
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 两步编辑的场变化位置
dataset_scope: 302 的 32 个母系、256 个状态、768 个动作
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-310_202612200208
---

# 两步编辑的场变化位置

固定第一次修改后的频谱，更新场使四点带边平均绝对误差从 0.0018986 降至 0.0017478，降幅区间为 [0.00003045, 0.00026715]。含保留原样的覆盖选择命中从 230 增至 231 次。

将第一次修改区、周期八邻域和其余区域逐一替换，对六种顺序平均，误差下降贡献分别为 −0.00000245、0.00012888、0.00002430。近邻减远处区间为 [−0.00000717, 0.00021156]。近邻贡献集中在 64 像素档。仅 206 个动作与上次区域重叠，分区总贡献不能解释单像素敏感性。下一步比较几何特征。

[方案](../../../experiments/research/EXP-INV-310-两步编辑的场变化位置.md) · [汇总](../../../runs/20261220/EXP-INV-310_202612200208/metrics.json) · [逐例](../../../runs/20261220/EXP-INV-310_202612200208/choices.csv)
