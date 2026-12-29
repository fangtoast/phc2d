---
title: EXP-INV-731 等量调频与位置校准实算
summary: 384 个起点上，调频改善同时来自选址和修改量。逐位置校准对晶胞内平均的优势未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-731
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 等量调频与位置校准实算
dataset_scope: B3–B4 TE，介电常数 1/8.9，已见生成起点，192 有限元。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-731_202612210804
---

# 等量调频与位置校准实算

原场能、只改选址、只改数量、同时改变的达标数依次为 48、61、52、70。在 274 个四法共同开隙的起点上，位置和数量对应的中心绝对误差平均降幅分别为 89.04 和 65.52 个归一化频率百万分之一，98.75% 区间分别为 [43.33,139.67] 与 [12.65,126.34]。这两个差值来自交叉对照，不能按达标数直接相加。

保留晶胞内总校准频移、同方向位置共用比例时，自由选量和固定校准数量分别达标 68 和 67 个。逐位置法与前者有 100 个选择不同，新增达标 10 个，失去 8 个。与后者相比新增 6 个，失去 3 个。两项误差改善区间都跨零。734 检验跨晶胞共享的比例能解释多少收益。

[逐例](../../../runs/20261221/EXP-INV-731_202612210804/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-731_202612210804/verified.sha256)

[方案](../../../experiments/research/EXP-INV-731-等量调频与位置校准实算.md) · [统计](../../../runs/20261221/EXP-INV-731_202612210804/metrics.json)
