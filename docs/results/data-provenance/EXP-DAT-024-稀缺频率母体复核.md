---
title: EXP-DAT-024 稀缺频率母体复核
summary: 六个目标的48个历史母体完成硬掩膜密集复核。
page_type: evidence
status: draft
audience: 数据与逆向设计研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-024
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 48个历史标签预选的开发硬掩膜，M9密集MPB复核
dataset_scope: B2、B5、B6目标频率的旧库母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-024_202611211900
---

# EXP-DAT-024 稀缺频率母体复核

48个历史频谱预选的母体硬掩膜完成密集MPB复核，41个保留稳定正带隙，28个可靠覆盖各自目标。B5 / 0.64、0.66 和 B6 / 0.67 均得到可靠开发样本。

| 带对 | 目标频率 | 候选 | 稳定正带隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|
| B2–B3 | 0.40 | 8 | 7 | 6 |
| B2–B3 | 0.42 | 8 | 8 | 6 |
| B5–B6 | 0.64 | 8 | 5 | 3 |
| B5–B6 | 0.66 | 8 | 6 | 4 |
| B6–B7 | 0.67 | 8 | 8 | 6 |
| B6–B7 | 0.70 | 8 | 7 | 3 |

EXP-DAT-016 对另一批母体实施周期偏移时，96个候选按各自原定目标的81点粗筛仅命中1个。[偏移试点](EXP-DAT-016-稀缺带对补采结果.md) 两批母体选择与处理不同，不能把差异直接归因于某一种变换；直接复核旧母体是可继续扩充目标覆盖的路径。上述分母是按历史标签预选的结构，不代表随机或生成器命中率。

各组[逐候选结果](../../../runs/20261121/EXP-DAT-024_202611211900/)保留来源、带边及数值门，正例纳入[开发集清单](../../../data/catalog.yaml)。后续按母系和频率补足配额，并对独立母体做冻结划分。
