---
title: EXP-INV-376 排序与补算交叉验证
summary: 复核四分之一请求时双向修正两批均降低四点带宽损失，后批单换排序的区间跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-376
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 排序与补算交叉验证
dataset_scope: 373 开发组 128 起点及 375 已揭盲的 22 个起点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-376_202612200738
---

# 排序与补算交叉验证

在 [373](EXP-INV-373-选址补算中点与终点.md) 和 [375](EXP-INV-375-保留起点补算分配.md) 的已知结果上，先比较两个候选排序，再互换补算名单。每组选四分之一请求实算前两名，其余采用首选。表内为选对数与平均四点带宽损失，损失单位为归一化频率的百万分之一。

| 排序 | 用于挑选差距最小请求的预测 | 开发 256 次 | 后批 44 次 |
|---|---|---:|---:|
| 单项相加 | 单项相加 | 213 / 253.87 | 38 / 124.21 |
| 单项相加 | 双向修正 | 207 / 280.86 | 39 / 120.41 |
| 双向修正 | 单项相加 | 236 / 30.99 | 39 / 46.24 |
| 双向修正 | 双向修正 | 244 / 17.98 | 43 / 3.54 |

双向修正考虑先改一处后另一处场能量的变化。两环节一起替换时，损失差的起点配对自助法 95% 区间分别为 [−344.08, −142.89]、[−272.15, −14.66]。沿用相加名单只换排序，后批区间 [−245.76, 49.74] 跨零。固定双向排序再换名单，后批区间 [−96.80, −5.20]。两环节存在交互，不能按固定比例分摊收益。

全部复核前两名时，最优位置入选数从 232 增至 253、43 增至 44。后批无补算时两法均为 38 次。区间仅描述事后回放。下一步用全区谱检查四点排序变化，另计单项场获取成本。

[方案](../../../experiments/research/EXP-INV-376-排序与补算交叉验证.md) · [结果](../../../runs/20261220/EXP-INV-376_202612200738/metrics.json) · [逐例](../../../runs/20261220/EXP-INV-376_202612200738/cases.csv) · [核验](../../../runs/20261220/EXP-INV-376_202612200738/verified.sha256)
