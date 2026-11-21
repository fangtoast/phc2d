---
title: EXP-DAT-021 存量晶胞复核
summary: 四个带对的64个历史候选完成硬掩膜密集复核。
page_type: evidence
status: draft
audience: 数据与逆向设计研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-021
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 64个预选开发硬掩膜的M9密集MPB复核
dataset_scope: F10、F50及K5旧库中历史频谱覆盖目标的晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-021_202611211800
---

# EXP-DAT-021 存量晶胞复核

64个根据历史频谱预选的开发晶胞全部完成硬掩膜密集复核，46个保留稳定正带隙，30个可靠覆盖各自预选目标。不同带对与频率的保留率差异较大。

| 带对 | 目标频率 | 候选 | 稳定正带隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|
| B1–B2 | 0.29 | 8 | 2 | 1 |
| B1–B2 | 0.31 | 8 | 7 | 4 |
| B4–B5 | 0.56 | 8 | 8 | 8 |
| B4–B5 | 0.58 | 8 | 8 | 7 |
| B8–B9 | 0.77 | 8 | 6 | 3 |
| B8–B9 | 0.80 | 8 | 7 | 3 |
| B9–B10 | 0.82 | 8 | 5 | 1 |
| B9–B10 | 0.85 | 8 | 3 | 3 |

每条频谱按实际硬掩膜的全BZ密采样、局部带边和空间分辨率协议判定。历史标签来自原几何表示，因此预选后仍可能闭隙或不再覆盖目标。以上分母均为已按旧标签预选的样本，不是随机结构或生成器的命中率。八组[逐候选复核与输入清单](../../../runs/20261121/EXP-DAT-021_202611211800/)保留数值门、失败及来源；经筛选样本载入[开发数据清单](../../../data/catalog.yaml)。

下一步以EXP-DAT-027的256个额外候选扩大覆盖，并保留独立母系用于后续测试。现有数据全属开发侧，九对数量仍不均衡。
