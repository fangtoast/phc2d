---
title: EXP-INV-919 旧查询等额复核
summary: 分轮复核在旧查询保留 32/36 批的全部有效类别，相比 CNN 的平均类别优势仍不确定。
page_type: evidence
status: draft
audience: 光子晶体逆向设计研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-28
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-919
evidence_level: solver_replay
evidence_date: 2026-12-28
evidence_scope: WSL 回放旧查询及核对新查询候选清单
dataset_scope: 12 个旧目标与 8 个冻结目标，分别使用 9×9 与 15×15 MPB
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261228/EXP-INV-919_202612280323
---

# 旧查询能否重现分轮复核的覆盖收益

**物理引导组将复核配额减半后，旧查询 32/36 批保留全验的全部有效类别，新查询为 22/24 批。** 旧查询分轮复核每批比 CNN 多 2.28 个有效解，95% 区间 [0.92, 3.61]。类别数差 +0.69，区间 [−0.25, 1.50]，未通过两项同时领先的判据。

|物理引导策略|旧查询有效解|旧查询类别 / 批|新查询有效解|新查询类别 / 批|
|---|---:|---:|---:|---:|
|全验 64 个|1,427|9.78|839|9.79|
|裕量前 32 个|964|7.72|596|7.75|
|分轮取 32 个|818|9.56|502|9.67|
|每类优先一次再按裕量补齐|905|9.25|568|9.42|

探索性的单轮优先方案比持续分轮保留更多有效解，完整保留类别的批数降至旧查询 23/36、新查询 15/24。分轮在最差批次分别损失 3 类和 2 类。CNN 分轮在旧查询得到 736 个有效解和每批 8.86 类。[新查询结果](../../../runs/20261228/EXP-INV-919_202612280323/new_metrics.json) · [逐批覆盖与成本](../../../runs/20261228/EXP-INV-919_202612280323/coverage.json)

按物理引导组自身全验作基准，每个批内有效类别分摊的复核与排序 CPU 核秒在旧、新查询分别减少 48.8% 和 49.2%，生成 GPU 时间分别增加 2.3% 和 1.3%。两组均仍生成 64 个候选。节省针对每个类别，不能外推为每个有效晶胞的全流程降幅。

[原有旧查询](EXP-INV-906-三先验旧任务比较.md)与[新查询](EXP-INV-918-等额复核与拓扑交付.md)共享先验与噪声，网格不同，分开报告。WSL Ubuntu meep_env 运行选择接口并逐索引复现 918 的全部清单，核验全量有效数，未新增 MPB。

[实验设计](../../../experiments/research/EXP-INV-919-旧查询等额复核.md) · [统计结果](../../../runs/20261228/EXP-INV-919_202612280323/metrics.json) · [逐例记录](../../../runs/20261228/EXP-INV-919_202612280323/history.csv)
