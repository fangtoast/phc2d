---
title: EXP-INV-275 独立同量干预全区验证
summary: 两种等量条件下，重选比固定带边的有符号带宽均差均为正，通过预设检验。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-275
evidence_level: physical_validation
evidence_date: 2026-12-20
evidence_scope: 独立同量干预全区验证
dataset_scope: 274 的 32 个随机新母系，TE B3–B4，介电常数 1/8.9
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-275_202612192324
---

# 独立同量干预全区验证

[274](EXP-INV-274-独立同量选址冻结.md) 每组先限定增加、移除的像素数，固定法按原带边位置预测，重选法重新比较四个波矢。全区 MPB 核验 143 个不同掩膜。两项预设配对均差的同时区间下界均大于零，支持在这一批起点上重选提高单步有符号带宽。

| 增减量取自 | 可判、同选 | 重选胜、负 | 超过保守界的胜、负 | 均差与 97.5% 区间 | 开隙数，重选与固定 |
|---|---|---|---|---|---|
| 固定法首选 | 31、20 | 8、3 | 8、2 | 0.002097 [0.000293, 0.004429] | 28、25 |
| 重选法首选 | 31、24 | 6、1 | 5、1 | 0.001216 [0.000079, 0.003049] | 29、29 |

两条件分别排除未决的 26 和 16。闭隙按零计的相对带隙均差分别为 0.099 和 0.139 个百分点。按重选法限定增减量时，重选相对原样在 31 个可判起点的带宽均增加，仍有两个未开隙。相对随机位置两条件各可判 30 对，分别 28 胜 2 同选和 29 胜 1 同选，另有 14 未决。

[276](EXP-INV-276-同量编辑轮廓核对.md) 已确认多数分歧也改变形状。两条件共享起点，检验的是单步选址策略。结论不外推到纯位置效应或多步目标覆盖。[283](EXP-INV-283-同量竞争损失分解.md) 分解收益与失败，[278](../../../experiments/research/EXP-INV-278-平移缺口全区验证.md) 固定方形缺口。

WSL 核验 1332 个求解阶段共 305605 个波矢点。从原始频谱重算带宽，再按母系重采样出现次数复算区间，六组比较均一致。

[方案](../../../experiments/research/EXP-INV-275-独立同量干预全区验证.md) · [统计](../../../runs/20261219/EXP-INV-275_202612192324/metrics.json) · [逐对](../../../runs/20261219/EXP-INV-275_202612192324/cases.csv) · [复算](../../../runs/20261219/EXP-INV-275_202612192324/recheck.log)
