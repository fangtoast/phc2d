---
title: EXP-INV-756 四换位重配与上带边响应
summary: 固定四次换位后，新增介质相邻的配对在 64 个起点中有 56 个频宽和更小。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-756
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 四换位重配与上带边响应
dataset_scope: 702 双换位的 14 点有限元回放。按四元组再按起点平均，频率差放大一百万倍。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-756_202612210915
---

# 四换位重配与上带边响应

新增接触有 951 个四元组，覆盖 64 个起点。比较一对相邻加一对无接触与两对均无接触，原样第四带最低位置的频率和在 59 个起点下降，均差 −72.27，双侧 98.75% 区间 [−90.58,−54.58]。相同四次换位的单独响应在两侧抵消。原第三带最高位置均差 −4.55，重新取极值贡献 +6.48，最终频宽和均差 −61.23，区间 [−86.22,−29.05]。

移除接触有 797 个四元组，覆盖 66 个起点。第四带与频宽和均差分别为 −24.87、−24.41，两项区间均跨零。两方向的显著性差异本身不能证明方向间差异。结果限于所选换位和测点，仍需排查距离与配对方向的作用，并检验对全区设计的帮助。

[逐例](../../../runs/20261221/EXP-INV-756_202612210915/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-756_202612210915/verified.sha256)

[方案](../../../experiments/research/EXP-INV-756-四换位重配与上带边响应.md) · [统计](../../../runs/20261221/EXP-INV-756_202612210915/metrics.json)
