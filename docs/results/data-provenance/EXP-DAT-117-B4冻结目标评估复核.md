---
title: EXP-DAT-117 B4 冻结目标评估复核
summary: 独立验证和测试母体中补充可靠覆盖B4目标频率0.57的候选。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-117
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 1024个冻结候选81点MPB、71个目标粗覆盖候选密集复核
dataset_scope: B4目标0.57的预先分离验证与测试母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-117_202611220620
---

# EXP-DAT-117 B4 冻结目标评估复核

验证与测试各固定512个母体，通过筛重与81点 MPB 后分别选出37、34个粗覆盖0.57的 B4–B5 候选进行密集复核，分别确认28、27个可靠覆盖目标频率。[冻结划分与逐候选核验](../../../runs/20261122/EXP-DAT-117_202611220620/evaluation_split_validation.json)

| 划分 | 候选母体 | 粗覆盖并复核 | 稳定正带隙 | 可靠覆盖0.57 |
|---|---:|---:|---:|---:|
| 验证 | 512 | 37 | 36 | 28 |
| 测试 | 512 | 34 | 31 | 27 |

两侧67个稳定开隙结构的掩膜和记录母系与既有开发、评估候选无精确重合，母体及后代也执行1%像素周期对齐筛查。可靠目标覆盖数量属于评估候选，不等于最终在全局唯一晶胞约束下的可分配数。固定引导及粗筛影响分布，这些结果不是生成器筛选前命中率。[选样及复核输入](../../../runs/20261122/EXP-DAT-117_202611220620/refine_inputs/manifest.json) · [实验方案](../../../experiments/research/EXP-DAT-117-B4冻结目标评估补样.md)
