---
title: EXP-DAT-058 稀缺带对引导粗筛
summary: B2两个目标在粗网格上有较多候选，B5和B6目标命中较少。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-058
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 768个开发候选的81点全BZ MPB
dataset_scope: 六组不同独立母体的物理引导二值后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-058_202611211950
---

# EXP-DAT-058 稀缺带对引导粗筛

六组各128个不同母体的目标引导后代均完成81点 MPB。B2 两个目标产生较多粗覆盖候选，B5 和 B6 四个目标均较少；所有粗覆盖候选已完成密集复核。[分组统计](../../../runs/20261121/EXP-DAT-058_202611211950/coverage.json)

| 相邻带对 | 指定频率 | 粗正带隙 | 粗覆盖频率 |
|---|---:|---:|---:|
| B2–B3 | 0.40 | 126 | 56 |
| B2–B3 | 0.42 | 128 | 86 |
| B5–B6 | 0.64 | 27 | 6 |
| B5–B6 | 0.66 | 28 | 3 |
| B6–B7 | 0.67 | 30 | 6 |
| B6–B7 | 0.70 | 35 | 6 |

母体和后代分别与冻结评估参考及批内对象按40像素周期对齐阈值筛查，均未发现近匹配。[母体筛查](../../../runs/20261121/EXP-DAT-058_202611211950/parent_near_summary.json) · [后代筛查](../../../runs/20261121/EXP-DAT-058_202611211950/near_summary.json) 粗覆盖不等于密集可靠覆盖；优化器的直接求解比例也不是生成器筛选前命中率。

已完成的小组复核中，B2 / 0.40 的56个粗覆盖候选全部保留稳定正带隙、42个可靠覆盖目标；B5 / 0.64 为6/6、B5 / 0.66 为2/3、B6 / 0.67 为6/6、B6 / 0.70 为5/6可靠覆盖。B2 / 0.42 的86个候选全部保留稳定正带隙，72个可靠覆盖目标。[B2 / 0.42](../../../runs/20261121/EXP-DAT-058_202611211950/b2_42_results.json)[B2 / 0.40](../../../runs/20261121/EXP-DAT-058_202611211950/b2_40_results.json) · [B5 / 0.64](../../../runs/20261121/EXP-DAT-058_202611211950/b5_64_results.json) · [B5 / 0.66](../../../runs/20261121/EXP-DAT-058_202611211950/b5_66_results.json) · [B6 / 0.67](../../../runs/20261121/EXP-DAT-058_202611211950/b6_67_results.json) · [B6 / 0.70](../../../runs/20261121/EXP-DAT-058_202611211950/b6_70_results.json)
