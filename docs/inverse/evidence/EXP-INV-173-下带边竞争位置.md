---
title: EXP-INV-173 下带边竞争位置
summary: 三点有限元降低了八个换位样本的下带边位移误差，未换位组没有改善。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-INV-173
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: M9 双网格有限元与 169 加密 MPB 对照，事后选点
dataset_scope: 169 固定检验组的 32 个母体、96 个编辑
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-173_202612190859
---

# EXP-INV-173 下带边竞争位置

在[169 固定检验](EXP-INV-169-相位干预固定检验.md)中，若修改后第三条能带的最高点移到别处，只复算原位置会低估新的最高频率。对 8 个明确换位的编辑，分别计算 Γ、X、Y 再取最大值，显著缩小了与加密 MPB 的差距。三点依据本批结果选定，尚需独立检验。

## 下带边位移的平均绝对误差

128 网格，单位为归一化频率。母体场用于一阶预测，子体有限元需要重新求解。

| 分组 | 样本 | 母体场单点 | 母体场三点 | 子体单点 | 子体三点 |
|---|---:|---:|---:|---:|---:|
| 全部 | 96 | 0.001493 | 0.001381 | 0.000228 | 0.000045 |
| 未换位 | 87 | 0.001360 | 0.001373 | 0.000032 | 0.000034 |
| 换位 | 8 | 0.003064 | 0.001461 | 0.002371 | 0.000170 |
| 未决 | 1 | 0.000469 | 0.001408 | 0.000132 | 0.000066 |

母体场三点预测在两级网格都识别出全部 8 次明确换位。128 网格对 87 个未换位样本误报 1 次。64 网格全组一阶误差从 0.001496 降到 0.001370。未换位组没有改善，母体 13 的反向结果仍需保留。下一步固定三点规则，在新母系同时检查三点以外的极值。

M9 复用原位置结果，6 个单线程进程补算 512 项，用时 47 秒。WSL Ubuntu 的 meep_env 核查明细和分组结果。

[方案](../../../experiments/research/EXP-INV-173-下带边竞争位置.md) · [逐例对照](../../../runs/20261219/EXP-INV-173_202612190859/comparison.csv) · [分组核查](../../../runs/20261219/EXP-INV-173_202612190859/verification.log)
