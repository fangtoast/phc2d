---
title: EXP-INV-197 临界母系带边重选
summary: 24 个临界母系首选全部相同，重选未增加设计收益。774 压力编辑出现排序位置变化。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-197
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 临界母系带边重选
dataset_scope: 182 历史样本中三组各八个母系及三个已知案例，有限元
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-197_202612191612
---

# 临界母系带边重选

对生成闭隙、生成窄隙和 v51 窄隙各八个母系，固定原带边和重新比较四点都给出相同首选，带符号相对带隙配对差和区间均为零。这里检验的是同一场预测下的选点方式。每个母体先按预测排序，实际仅复算原样和入选方案。

| 历史类型 | 编辑池合计 | 原样开隙 | 首选开隙 | 随机开隙 |
|---|---:|---:|---:|---:|
| 生成闭隙 | 912 | 0 | 5 | 0 |
| 生成窄隙 | 896 | 8 | 8 | 5 |
| v51 窄隙 | 933 | 8 | 8 | 8 |

上表仅按有限元宽度正负计数。临界值需独立复核。24 组入选结构加密后均没有超过 0.0005 的四点外漏差。仅 768 的压力项为非原样，其余 23 组最大预测差与原样打平并按顺序回到原样，压力项不足以比较两种误差。

三个已知案例额外提供原偏移点。774 的压力编辑使限制位置改变，固定点误差为 0.005097，重选降到 0.000460，但首选相同。206、776 的压力项均为原样。选得更准能否改变实际推荐仍缺证据。

M9 64 核 63 秒，83 个结构。WSL Ubuntu meep_env 核验掩膜、预测、选择、网格与统计。仅隔离本轮干预，使用历史带隙选择临界组，不外推总体概率。

[方案](../../../experiments/research/EXP-INV-197-临界母系带边重选.md) · [逐例](../../../runs/20261219/EXP-INV-197_202612191612/cases.csv) · [指标](../../../runs/20261219/EXP-INV-197_202612191612/metrics.json) · [核验](../../../runs/20261219/EXP-INV-197_202612191612/verification.log)
