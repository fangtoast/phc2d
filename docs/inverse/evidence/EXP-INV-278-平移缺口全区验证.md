---
title: EXP-INV-278 平移缺口全区验证
summary: 同形缺口只换位置，母体场推荐在 32 个起点中有 30 个优于随机，23 个超过保守差值界。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-278
evidence_level: physical_validation
evidence_date: 2026-12-20
evidence_scope: 平移缺口全区验证
dataset_scope: 277 的 32 个起点，周期 2×2 介质移除
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-278_202612192334
---

# 平移缺口全区验证

在 [277](EXP-INV-277-平移缺口选址冻结.md) 的同形缺口池中，四点场预测重选相对随机的有符号带宽均差为 0.001466，母系配对 95% 区间 [0.001059, 0.001902]。全区 MPB 的 32 组均可判，主比较通过。对照为每个起点一次预定的随机位置。

| 对照 | 胜、负、同选 | 超过保守差值界的胜、负 | 两法开隙数 | 带宽均差 |
|---|---|---|---|---:|
| 随机 | 30、2、0 | 23、0 | 28、26 | 0.001466 |
| 固定带边 | 4、0、28 | 2、0 | 28、27 | 0.000174 |
| 原样 | 29、3、0 | 19、0 | 28、27 | 0.001142 |

母系 17 在零基坐标 (x=37, y=53) 移除方块时两带重叠 0.000858，移到 (15,55) 后打开 0.002446 的带隙。固定带边法也选到该位置。母系 25 和 26 输给随机，3、7、26 输给原样，差值均在保守界内。相对原样仅 31 从负带宽变为正，其原始带宽约 −0.000056，接近零。位置效应主要体现在带宽，不能由此推断大量闭隙结构可被修复。

复用 275 的原样和三个编辑，另算 65 个结构。WSL 核对新增 138882 个波矢点，并从合并后的 208 份谱重新提取带边与配对统计。[280](EXP-INV-280-缺口单带全区对照.md) 检查仅按 B4 能量选址能否解释收益。

[方案](../../../experiments/research/EXP-INV-278-平移缺口全区验证.md) · [逐对](../../../runs/20261219/EXP-INV-278_202612192334/cases.csv) · [汇总](../../../runs/20261219/EXP-INV-278_202612192334/metrics.json) · [复算](../../../runs/20261219/EXP-INV-278_202612192334/recheck.log)
