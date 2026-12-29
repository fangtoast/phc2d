---
title: EXP-INV-639 直边改动幅度干预
summary: 直边两方向响应差在全幅显著大于微扰，增料早期未呈单调增强。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-639
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 直边改动幅度干预
dataset_scope: 87 个新起点中抽取 320 个直边位置，192 FEM 两处第三带波矢。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-639_202612210314
---

# 直边改动幅度干预

对同一位置固定两个第三带波矢，逐步改变介电常数对数。相对频移先按材料增减校正方向，再除以该处原始梯度能量占比和改动进度。增料取法向占比高减低，减料取低减高。正数表示增料在法向占比高时降频更强，减料在切向占比高时升频更强。

| 操作 | 1% | 25% | 50% | 75% | 100% |
|---|---:|---:|---:|---:|---:|
| 增料 | −0.00029 | −0.00279 | 0.00852 | 0.03605 | 0.07340 |
| 减料 | −0.00003 | 0.00329 | 0.01857 | 0.04773 | 0.08649 |

增料 85/87、减料 83/84 个起点全幅差大于 1% 时的差，配对 97.5% 区间分别为 [0.0627,0.0852] 和 [0.0722,0.1025]。全幅结果复现 638。1% 档的归一响应接近 log(8.9)/2，平均绝对偏差为 0.00255 和 0.00274。幅度对照支持方向差主要在有限改动中出现。增料 25% 档略反向，不支持逐档单调。离散同序频率未作模态跟踪，下一步用 256 网格复核。

[逐例原始方向差，减料需反号](../../../runs/20261221/EXP-INV-639_202612210314/contrast.csv) · [频率](../../../runs/20261221/EXP-INV-639_202612210314/response.npz) · [核验](../../../runs/20261221/EXP-INV-639_202612210314/verified.sha256)

[方案](../../../experiments/research/EXP-INV-639-直边改动幅度干预.md) · [统计](../../../runs/20261221/EXP-INV-639_202612210314/metrics.json)
