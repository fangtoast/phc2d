---
title: EXP-INV-618 跨起点方向响应学习
summary: 方向能量降低单点频移误差，但在实算响应叠加复评中相对局部几何的优势尚未确认。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-618
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 跨起点方向响应学习
dataset_scope: 614 的 74 个起点、26,424 个修改位置，按起点五折交叉验证
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-618_202612210138
---

# 跨起点方向响应学习

按材料增减分别拟合比例、加入局部几何、再区分方向，三者的频移平均绝对误差分别为 11.53、7.96、6.40，选址后用实算单点响应叠加复评的平均有符号宽度分别为 −1570、−1528、−1519。单位为归一化频率百万分之一。相对几何模型，方向模型的误差下降 19.6%，但复评宽度差的配对 98.75% 区间为 [−9.8,30.1]，未通过联合判据。相对仅区分增减的模型，复评宽度差区间为 [25.2,80.1]。

三者使用相同的三个锚点及七步上限，实际换位总数为 500、499、511。方向法与几何法有 69 个不同终点。独立按周期窗口构造稀疏矩阵复算，系数差最大 1.81×10⁻¹⁴。训练仍依赖历史翻转标签，推断只需起点场与几何。未将获得锚点、训练和最终验证计作节省。619 检验真实组合带宽。

[逐组路径](../../../runs/20261221/EXP-INV-618_202612210138/contrast.csv) · [稀疏矩阵复算](../../../runs/20261221/EXP-INV-618_202612210138/audit.json) · [核验](../../../runs/20261221/EXP-INV-618_202612210138/verified.sha256)

[方案](../../../experiments/research/EXP-INV-618-跨起点方向响应学习.md) · [统计](../../../runs/20261221/EXP-INV-618_202612210138/metrics.json)
