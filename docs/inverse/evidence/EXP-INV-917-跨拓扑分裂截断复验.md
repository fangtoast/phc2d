---
title: EXP-INV-917 跨拓扑分裂截断复验
summary: 113 波未提高物理引导组的平均跨拓扑分裂关联，CNN 组有所提高。
page_type: evidence
status: draft
audience: 光子晶体逆向设计研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-28
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-917
evidence_level: solver_replay
evidence_date: 2026-12-28
evidence_scope: 复用 914 配对的截断敏感性复验
dataset_scope: 八个冻结查询，两个生成组，3258 条匹配记录
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261228/EXP-INV-917_202612280320
---

# 同幅对上的截断收益能否迁移到跨拓扑配对

**物理引导组未通过迁移判据。** 增加到 113 波后，跨拓扑命中伙伴比分配给它的未命中参照更接近锚点的平均比例从 64.38% 降到 63.18%。两个原反例只改善了一个。保留 29 波生成配置。

|候选来源与范围|29 波分裂曲线|113 波分裂曲线|113 波超过一半的频率数|
|---|---:|---:|---:|
|物理引导，全体|64.38%|63.18%|6/8|
|物理引导，加密后标签稳定|69.44%|68.27%|7/8|
|CNN 引导，全体|62.57%|68.47%|8/8|
|CNN 引导，加密后标签稳定|62.15%|69.12%|7/8|

物理引导组中，0.58627 从 48.2% 提升到 57.2%，0.42627 从 46.6% 升至 49.0%，0.62373 从 67.6% 降至 39.2%。后一个目标在稳定子集上为 52.1%。各组匹配池不同，不能据此为生成器排名。[逐频率分裂与中心曲线](../../../runs/20261228/EXP-INV-917_202612280320/results.json)

[916 同幅对](EXP-INV-916-同幅对的截断误差.md)测量相位变化后的裕量方向，这里测量成功结构的跨拓扑相似性。两者表现不同，现有证据不支持用单一分裂距离解释全部目标。WSL Ubuntu meep_env 对 1,568 个晶胞复算，旋转平移检查通过。[914](EXP-INV-914-多波分裂与同幅对照.md) 的原始距离差和分层均值均已重现。

[实验设计](../../../experiments/research/EXP-INV-917-跨拓扑分裂截断复验.md) · [统计结果](../../../runs/20261228/EXP-INV-917_202612280320/metrics.json) · [逐例记录](../../../runs/20261228/EXP-INV-917_202612280320/history.csv)
