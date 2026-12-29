---
title: EXP-INV-200 缺口开隙位置复核
summary: 575 上同形缺口在一个位置打开带隙，换到另一位置则加重重叠。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-200
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 缺口开隙位置复核
dataset_scope: 575 原样与两个缺口，MPB 192 全区网格和 256 四点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-200_202612191618
---

# 缺口开隙位置复核

575 的两个 2×2 缺口都保持局部朝向，移除等量介质。位于 (48,4) 的缺口主要抬升 B4 最低点，打开带隙。位于 (14,35) 的缺口主要抬升 B3 最高点，原有重叠加重。坐标按掩膜零基行列给出。

| 结构 | 192 下带边 Y | 192 上带边 M | 192 宽度 | 256 四点宽度 |
|---|---:|---:|---:|---:|
| 原样 | 0.420924 | 0.420069 | −0.000855 | −0.000828 |
| 推荐 73 | 0.420934 | 0.422161 | +0.001228 | +0.001254 |
| 同向对照 82 | 0.422144 | 0.420219 | −0.001925 | −0.001899 |

推荐区域的母体 B4 最低点能量占比约 0.494%，B3 最高点仅 0.00236%。对照区域相反，分别为 0.0301% 与 0.294%。两处极值仍位于 Y 和 M，说明开隙可以通过改变原有两个极值的间隔实现，不要求带边迁移。位置效应与 774 的带内竞争不同，575 涉及两条带。

这是按 198 结果选出的事后案例。MPB 192 覆盖 16×16 网格的 130 个反演代表点，256 仅复核四个高对称点。两档带边误差均小于 0.0005，未证明连续极值或制造容差。M9 33 核 127 秒，WSL 核验 33 个分片、掩膜、网格覆盖与重复点。

[方案](../../../experiments/research/EXP-INV-200-缺口开隙位置复核.md) · [指标](../../../runs/20261219/EXP-INV-200_202612191618/metrics.json) · [核验](../../../runs/20261219/EXP-INV-200_202612191618/verification.log)
