---
title: EXP-INV-084 编辑响应首轮对照
summary: 三种子有序响应的平均带边误差最低，方向准确率仍低于始终预测恶化的 66.46%。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-13
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-084
evidence_level: surrogate_held_out
evidence_date: 2026-12-13
evidence_scope: 081 历史形变，按母系划分，已知母体共同谱
dataset_scope: 081 历史形变，按母系划分，已知母体共同谱
author: fangtoast
validation_backend: surrogate_only
evidence_status: pilot
planning_ref: docs/inverse/planning/从几何编辑到可控逆向设计.md
planning_sync: completed
source_artifacts:
  - runs/20261213/EXP-INV-084_202612132214
---

# 编辑响应首轮对照

**三种子有序响应的平均带边误差最低，方向准确率仍低于始终预测恶化的 66.46%。**

1,042 对样本按固定母系划分为训练 833 对、验证 209 对。用 2,076 个共同点的频率变化、重建带边和原请求裕量训练 60 轮，每组按验证带边 MAE 选轮。下表给出三个初始化的均值。方向统计使用共同网格且变化超过原两端不确定度之和的 161 对，属于开发诊断。

| 模型 | 带边 MAE | 裕量 MAE | 方向准确率 |
|---|---:|---:|---:|
| 预测零变化 | 0.001783 | 0.001844 | 无方向 |
| 反对称，无局部编辑分支 | 0.001777 | 0.001821 | 57.35% |
| 反对称，含局部分支 | 0.001772 | 0.001799 | 59.63% |
| 有序母子输入，含局部分支 | 0.001750 | 0.001790 | 64.60% |

三次有序输入的带边误差均低于反对称版本。高裕量母体经形变容易恶化，在这些记录上预测方向的收益尚不充分。工程上同时保留两个响应头，下一步在[同母体双编辑](../../../experiments/research/EXP-INV-085-编辑选择对照.md)上直接比较选择遗憾。

[三种子汇总](../../../runs/20261213/EXP-INV-084_202612132214/comparison.json) · [训练协议](../../../experiments/research/EXP-INV-084-编辑响应.md)

[汇总证据](../../../runs/20261213/EXP-INV-084_202612132214/metrics.json) · [研究路线](../planning/从几何编辑到可控逆向设计.md)
