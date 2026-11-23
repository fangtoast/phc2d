---
title: EXP-DAT-076 B6 前瞻粗筛
summary: 比较新母体候选上模型与随机选样的81点 MPB 粗开隙。
page_type: evidence
status: draft
audience: 主动学习与数据研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-076
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 新母体候选上两组各64次查询的81点 MPB
dataset_scope: 256个新开发母体的 PWE 引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-076_202611212310
---

# EXP-DAT-076 B6 前瞻粗筛

在新母体的前瞻比较中，模型组和随机组各64个候选均有16个 B6–B7 粗开隙；对粗开隙候选密集复核后，分别确认14个和11个稳定开隙。本批81点粗筛没有重现 EXP-DAT-075 回放中的开隙数量优势，密集确认数相差3个。[粗筛结果](../../../runs/20261121/EXP-DAT-076_202611212310/coarse_summary.json) · [密集复核对照](../../../runs/20261121/EXP-DAT-076_202611212310/dense_comparison.json)

| 选样 | 查询 | 81点粗开隙 | 确认稳定开隙 | 可靠覆盖0.67 |
|---|---:|---:|---:|---:|
| 随机 | 64 | 16 | 11 | 1 |
| 模型 | 64 | 16 | 14 | 2 |

两组重叠22个结构，查询并集106个均计算成功。256个候选在查询前经过近重复检查，13个与各自新母体相近并保留谱系；模型针对 B6 是否开隙训练，0.67覆盖是附加观察，不是模型学会指定频率的证据。[固定选样](../../../runs/20261121/EXP-DAT-076_202611212310/selection/selection.json) · [候选筛查](../../../runs/20261121/EXP-DAT-076_202611212310/child_near_summary.json)

两组粗开隙候选去重后25个，全部完成密集采样与分辨率复核，去重后确认19个稳定开隙、2个可靠覆盖0.67，已按开发谱系入库。没有粗开隙的候选未做密集复核；以上是单个候选池的确认数，不能据此认定方法具有稳定优势。
