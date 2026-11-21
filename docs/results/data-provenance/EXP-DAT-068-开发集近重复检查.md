---
title: EXP-DAT-068 开发集近重复检查
summary: 逐带对比较开发晶胞来源组与周期对齐后的近重复关系。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-068
evidence_level: data_acceptance
evidence_date: 2026-11-21
evidence_scope: 固定开发集版本 v55 的九个主带对
dataset_scope: 1844 个已复核硬二值晶胞
validation_backend: not_applicable
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-068_202611212130
---

# EXP-DAT-068 开发集近重复检查

对开发集 v55 的各主带对分别做周期平移和正方晶格旋转、镜像对齐后，统计差别不超过40像素（64×64 的约1%）的近似关系。[统计与逐结构匹配](../../../runs/20261121/EXP-DAT-068_202611212130/summary.json)

| 主带对 | 不同晶胞 | 记录来源组 | 近似连通组 | 最大连通组 |
|---|---:|---:|---:|---:|
| B1–B2 | 96 | 96 | 96 | 1 |
| B2–B3 | 550 | 528 | 548 | 2 |
| B3–B4 | 512 | 414 | 506 | 3 |
| B4–B5 | 133 | 133 | 133 | 1 |
| B5–B6 | 98 | 55 | 98 | 1 |
| B6–B7 | 105 | 67 | 104 | 2 |
| B7–B8 | 152 | 64 | 75 | 39 |
| B8–B9 | 106 | 106 | 106 | 1 |
| B9–B10 | 92 | 92 | 92 | 1 |

B7 的154对近似关系中，88对跨记录来源组；最大连通组的39个晶胞由近似关系链连接，并非每一对都必然在阈值以内。B7 / 0.57 的43个可靠覆盖晶胞落入27个上述连通组，其中最大组有12个目标晶胞。

这些分组只用于发现非常接近的几何，不能视为完整形貌分类；同一来源的较大变形可能落在多个连通组，形状看起来相近的晶胞也可能超出1%阈值。所有检查对象均属于开发侧，结果提示应扩大 B7 几何多样性，不构成跨训练／测试泄漏的证据。
