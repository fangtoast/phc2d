---
title: EXP-INV-819 随机锚点第四带选址验证
summary: 新锚点全区第四带排序准确率为 93.89% 和 88.06%，八项错序损失比较均通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-819
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 随机锚点第四带选址验证
dataset_scope: 360 个已知起点，1080 个新增介质方案，全区有限元。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-819_202612211337
---

# 随机锚点第四带选址验证

等接触、等界面两组的平均错序损失分别从总量法的 49.60、40.57 降至方向法的 1.11、3.41，单位为归一化频率百万分之一。校准总量法分别为 19.52、25.58。方向法还超过固定近点和固定远点。远点实际更高时方向法准确率只有 80.61%、67.86%。

834 核对全部方案的第四带谷都在 M，故结果与 830 相同。未检验移出 M 的情形，亦不能单凭排序推断设计达标。

[逐例](../../../runs/20261221/EXP-INV-819_202612211337/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-819_202612211337/verified.sha256)

[方案](../../../experiments/research/EXP-INV-819-随机锚点第四带选址验证.md) · [统计](../../../runs/20261221/EXP-INV-819_202612211337/metrics.json)
