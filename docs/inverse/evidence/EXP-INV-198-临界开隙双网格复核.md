---
title: EXP-INV-198 临界开隙双网格复核
summary: 八个历史闭隙案例中四个在 192 档为正，575 一例从稳定闭隙转为稳定开隙。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-198
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 临界开隙双网格复核
dataset_scope: 197 冻结选择，83 个结构，两档 MPB 候选点复核
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-198_202612191614
---

# 临界开隙双网格复核

对 24 个母体，场推荐在 192 分辨率下均改善带符号相对带隙。相比随机平均提高 0.4250 个百分点，按三组分层配对重采样的 95% 区间为 0.3398 至 0.5165 个百分点。带符号值提高也可能只是减轻重叠。

| 历史类型 | 原样正宽度 | 首选正宽度 | 随机正宽度 | 首选双档稳定开隙 |
|---|---:|---:|---:|---:|
| 生成闭隙 | 0 | 4 | 0 | 3 |
| 生成窄隙 | 8 | 8 | 5 | 8 |
| v51 窄隙 | 8 | 8 | 7 | 8 |

历史闭隙的八例中，575 原先两档宽度都小于 −0.0005，编辑后两档都大于 0.0005。122、463 从临界变为稳定开隙，481 仍然临界。其余四例在 192 档仍为负。三个压力案例单列，206 仍闭隙，774 保持开隙，776 从临界转为刚超过阈值的开隙。没有带边跨分辨率变化超过阈值的未决结构。

M9 48 核 138 秒，166 份频谱。WSL 核验结构摘要、候选点、反演、带序和物理指标。MPB 复用了有限元选出的波矢，不能视作独立全区搜索。后续比较同向同形编辑，并加密核查 575。

[方案](../../../experiments/research/EXP-INV-198-临界开隙双网格复核.md) · [逐例](../../../runs/20261219/EXP-INV-198_202612191614/cases.csv) · [带边](../../../runs/20261219/EXP-INV-198_202612191614/edges.csv) · [指标](../../../runs/20261219/EXP-INV-198_202612191614/metrics.json) · [核验](../../../runs/20261219/EXP-INV-198_202612191614/verification.log)
