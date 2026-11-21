---
title: EXP-DAT-062 扩充标签主动选样粗筛
summary: 重训分类器在新开发母体候选的粗筛中超过随机，密集验证进行中。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-062
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 先冻结模型与选样后的新候选81点MPB对照
dataset_scope: 256个不同开发母体的B3 / 0.46引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-062_202611212030
---

# EXP-DAT-062 扩充标签主动选样粗筛

利用 EXP-DAT-055 新增开发标签重训分类器，在另一批新开发母体上、MPB 标签产生前固定每组64次查询。81点 MPB 粗目标覆盖为随机组 **7/64**、模型选样组 **28/64**，两组重叠14个晶胞，粗覆盖并集32个。[冻结选样](../../../runs/20261121/EXP-DAT-062_202611212030/selection/selection.json) · [查询结果](../../../runs/20261121/EXP-DAT-062_202611212030/results.json)

三个训练运行各以三成员集成在32个留出开发母体上检出6、5、6个真阳性，共有8个正例；误报分别为4、5、8个。前瞻查询按预先固定规则取三个运行各自的第一成员，故这里的验证统计与查询时组成的集成并非同一组合。全候选池的256个后代中有51个粗覆盖，32个在两组查询并集，另19个未被两组选中。[全池覆盖](../../../runs/20261121/EXP-DAT-062_202611212030/coverage.json)

本次模型组的粗命中高于本次随机组；EXP-DAT-057 使用了不同候选池，不能直接将两次差异归因于重训。密集可靠命中优势尚未确定：32个查询命中和19个其余粗命中均已分别安排密集复核。单次选样、同类随机场和固定频率的结果不能证明跨形貌族或连续频率泛化，也不是生成器筛选前命中率。
