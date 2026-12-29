---
title: EXP-INV-189 交换后带边复核
summary: MPB 复现六组场引导交换的竞争排序，仅 774 在两种交换间改变四点胜负。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-189
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 交换后带边复核
dataset_scope: 188 的 18 个子体，每个十个波矢，MPB 分辨率 192
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-189_202612191539
---

# 交换后带边复核

MPB 复现 FEM 的六组场引导排序。只有 774 的两种交换让原偏移点和四个高对称点之间的胜负翻转。以下正值表示 B3 在偏移点更高或 B4 在偏移点更低，比较对象取四个高对称点中最强者。

| 案例 | 场增强方案 | 场削弱方案 | 对角差最大方案 | 对角差最小方案 |
|---|---:|---:|---:|---:|
| 206 | +0.009639 | +0.007080 | +0.008546 | +0.007371 |
| 774 | +0.002111 | −0.005040 | −0.000991 | −0.001225 |
| 776 | +0.002562 | +0.001196 | +0.002407 | +0.001984 |

774 的增强方案从平直边界 (2,44) 移除介质，在 (55,24) 添入。削弱方案从 (3,8) 移除，在 (11,20) 添入。坐标按原始掩膜从零计行列，指向 2×2 块左上角。增强方案的对角差 0.02881 低于削弱方案的 0.03045，竞争值却更高。仅凭对角差大小无法给这两种编辑排序。还需在场响应相近时比较不同形状，分离几何与位置效应。

三组对照的场编辑均未让指定偏移点超过四点。206 的增强方案有邻点再高约 0.000710，说明固定偏移点不一定仍是极值。774 的削弱方案邻点最多补回 0.000022，仍落后 M。下一步检验全区是否存在其他竞争位置。

M9 分配 18 核 97 秒。WSL Ubuntu meep_env 核验输入输出摘要、18 个掩膜身份、波矢、反点与频率。结果限于指定位置，样本与 188 相同。

[方案](../../../experiments/research/EXP-INV-189-交换后带边复核.md) · [逐例](../../../runs/20261219/EXP-INV-189_202612191539/cases.csv) · [统计](../../../runs/20261219/EXP-INV-189_202612191539/metrics.json) · [核验](../../../runs/20261219/EXP-INV-189_202612191539/verification.log)
