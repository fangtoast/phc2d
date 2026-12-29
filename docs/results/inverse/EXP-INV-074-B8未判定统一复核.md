---
title: EXP-INV-074 B8 未判定统一复核
summary: 统一复核后六个调频区间中三个下界为负，三种子联合门未通过。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-11
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-074
evidence_level: solver_replay
evidence_date: 2026-12-11
evidence_scope: 三种子原批次全部涉及未判定评分的掩膜，M9 高分辨率密集 MPB
dataset_scope: EXP-INV-072 的 384 张生成晶胞
author: fangtoast
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261211/EXP-INV-074_202612110320
---

<!--
  Record the complete unresolved-mask resolution follow-up.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-074 B8 未判定统一复核

**统一复核后，六个双向调频保守 95% 区间中三个下界为负，三种子联合门仍未通过。** 原 0.80 输入的三批均有确认覆盖。此分析是原批次的事后补证，不能代替独立新噪声复验，也不改写原 EXP-INV-072 判定。[冻结规格](../../../experiments/research/EXP-INV-074-B8未判定统一复核.md) · [机器可读结果](../../../runs/20261211/EXP-INV-074_202612110320/results.json)

| 训练种子 | 0.76 命中／未中／未判定 | 0.80 命中／未中／未判定 | 0.76 调频区间下界 | 0.80 调频区间下界 |
| --- | --- | --- | ---: | ---: |
| 20262381 | 14／47／3 | 21／41／2 | 0.019057 | 0.080790 |
| 20262382 | 14／48／2 | 17／46／1 | −0.006320 | 0.030131 |
| 20262383 | 12／49／3 | 11／53／0 | −0.004094 | −0.051503 |

按冻结规则，选择三种子中任一目标未判定的全部 56 张掩膜：复用 EXP-INV-073 的 4 张同协议结果，新算 52 张；选中掩膜的两个目标均以高分辨率频谱重新评分，其他已确认评分沿用原协议。采用原配对和保守区间函数，未判定仍计入不确定范围。有限波矢采样不构成连续布里渊区认证。[逐候选交叉评分](../../../runs/20261211/EXP-INV-074_202612110320/cross_scored.csv) · [原三种子复验](EXP-INV-072-B8直接裕量三种子双频复验.md)

M9 实际分配 154.64 CPU 小时，零 GPU，低于 300 CPU 小时上限；七个分片均正常结束。[资源账目](../../../runs/20261211/EXP-INV-074_202612110320/costs.json) 下一步需增强双向调频，再用独立噪声复验三种子，并检验 B2/B3 能力。
