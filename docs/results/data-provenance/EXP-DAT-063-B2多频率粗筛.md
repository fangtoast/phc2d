---
title: EXP-DAT-063 B2 多频率粗筛
summary: 1024 个独立母体的 B2 目标引导候选及 81 点 MPB 粗筛。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-063
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 1024 个开发候选的 81 点全 BZ MPB
dataset_scope: 四组不同独立母体的物理引导二值后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-063_202611212040
---

# EXP-DAT-063 B2 多频率粗筛

每组 256 个不同母体的 B2–B3 目标引导候选均完成 81 点 MPB；0.38 是探索频率，0.40、0.42、0.44 用来扩充已观察到的覆盖。[分组统计](../../../runs/20261121/EXP-DAT-063_202611212040/coverage.json)

| 目标频率 | 粗正带隙 | 粗覆盖目标 |
|---:|---:|---:|
| 0.38 | 224 | 75 |
| 0.40 | 251 | 95 |
| 0.42 | 251 | 155 |
| 0.44 | 253 | 194 |

母体和后代分别与 7,296 个既有参考及各自批内对象进行 40 像素周期对齐近重复筛查，均未发现匹配。[母体筛查](../../../runs/20261121/EXP-DAT-063_202611212040/parent_near_summary.json) · [后代筛查](../../../runs/20261121/EXP-DAT-063_202611212040/near_summary.json)

0.40 组的95个粗覆盖候选已完成密集复核，全部保持稳定正带隙，其中80个在计入数值误差后可靠覆盖0.40。[密集复核](../../../runs/20261121/EXP-DAT-063_202611212040/b2_40_results.json) 0.38 组的75个粗覆盖候选全部保持稳定正带隙，其中59个可靠覆盖0.38。[0.38 密集复核](../../../runs/20261121/EXP-DAT-063_202611212040/b2_38_results.json) 0.42 组的155个粗覆盖候选中154个保持稳定正带隙，130个可靠覆盖0.42。[0.42 密集复核](../../../runs/20261121/EXP-DAT-063_202611212040/b2_42_results.json) 0.44 组的194个粗覆盖候选全部保持稳定正带隙，174个可靠覆盖0.44。[0.44 密集复核](../../../runs/20261121/EXP-DAT-063_202611212040/b2_44_results.json)上表是粗筛结果，不能作为可靠覆盖数量或生成器筛选前命中率。
