---
title: EXP-DAT-162 B1冻结测试粗筛
summary: 135个冻结测试候选密集复核后，56个保留稳定开隙。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-162
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 1006个预冻结候选81点粗筛及135个粗开隙候选密集复核
dataset_scope: 独立B1测试母体的四频率引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-162_202611221420
---

# EXP-DAT-162 B1冻结测试粗筛

1024个预冻结测试后代中，近重复检查隔离18个，余下1006个完成81点 MPB；其中135个在 B1–B2 粗开隙，已全部完成密集复核。[近重复筛查](../../../runs/20261122/EXP-DAT-162_202611221420/child_near_summary.json) · [复核清单](../../../runs/20261122/EXP-DAT-162_202611221420/refine_inputs/manifest.json)

| 引导频率 a/λ | 粗算候选 | 粗开隙 | 粗覆盖引导频率 | 密集复核数 |
|---:|---:|---:|---:|---:|
| 0.27 | 256 | 34 | 2 | 34 |
| 0.29 | 256 | 25 | 8 | 25 |
| 0.31 | 256 | 40 | 2 | 40 |
| 0.33 | 238 | 36 | 2 | 36 |

密集复核后四组分别有16、6、18、16个保留稳定开隙，共56个；可靠覆盖各自引导频率分别为1、3、0、1个。56个结构的掩膜及记录母系与既有开发、验证及测试候选没有交叉；能否满足唯一分配配额以合并审计为准。[密集复核及隔离检查](../../../runs/20261122/EXP-DAT-162_202611221420/evaluation_split_validation.json)

这批候选属于固定物理引导结果，粗筛和复核比例均不代表随机结构或生成器筛选前命中率。[逐候选粗算](../../../runs/20261122/EXP-DAT-162_202611221420/results.json) · [实验方案](../../../experiments/research/EXP-DAT-162-B1冻结测试续补.md)
