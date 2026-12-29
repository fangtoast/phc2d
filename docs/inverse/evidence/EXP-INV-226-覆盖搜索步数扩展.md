---
title: EXP-INV-226 覆盖搜索步数扩展
summary: 24 步直接优化的四点覆盖由 17 组增至 31 组，单带单向对照由 17 组增至 22 组，待全区复核。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-226
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 覆盖搜索步数扩展
dataset_scope: 224 全部 32 个开发母系，两种策略各延长 16 步，FEM128 四点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-226_202612192031
---

# 覆盖搜索步数扩展

**同样延长至 24 步，完整方法在四点上新增 14 个覆盖，单带单向对照新增 5 个。** 完整方法在 0.44 和 0.49 两个目标上分别覆盖 15/16 和 16/16。唯一未覆盖的母系 30 最佳四点裕量约 −0.000492，仍需全区核查。

| 步数 | 完整覆盖数 | 单带单向覆盖数 | 完整平均得分 | 单带单向平均得分 |
|---|---:|---:|---:|---:|
| 8 | 17 | 17 | 6.208% | 3.950% |
| 12 | 25 | 22 | 9.511% | 5.382% |
| 16 | 29 | 22 | 11.464% | 5.829% |
| 20 | 29 | 22 | 12.582% | 5.963% |
| 24 | 31 | 22 | 13.566% | 6.098% |

按 [224](EXP-INV-224-覆盖搜索动作消融.md) 的两种规则继续，完整方法允许等量交换并使用两带场差，单带单向对照同时去掉这两项。每个母系计入起点共 100 个波矢点。恢复第八步场额外使用 4 个点。两种方法累计 24 步求场约 834 和 795 秒，恢复另耗 41 和 35 秒。历史最优得分按定义不会降低，表中比较的是同一步数下两种策略的差距。

开发组曾用于确定延长步数，且四点可能漏掉竞争位置。[227](../../../experiments/research/EXP-INV-227-长轨迹覆盖全区验证.md) 已锁定两组 24 步推荐，需与八步全区结果配对，尤其核对新增覆盖。当前证据仅支持进一步验证。

[方案](../../../experiments/research/EXP-INV-226-覆盖搜索步数扩展.md) · [分步得分](../../../runs/20261219/EXP-INV-226_202612192031/history.csv) · [推荐](../../../runs/20261219/EXP-INV-226_202612192031/choices.csv) · [复核](../../../runs/20261219/EXP-INV-226_202612192031/verification.log) · [续算轨迹](../../../runs/20261219/EXP-INV-226_202612192031/result.tgz)
