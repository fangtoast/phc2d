---
title: EXP-INV-234 新动作距离复算验证
summary: 新动作中距离与误差仍呈负相关，按距离复算相对复算第一名 5 胜 4 负，未确认稳定优势。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-234
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 新动作距离复算验证
dataset_scope: 32 个开发母系各两组新动作，1024 个 FEM128 四点交换组合
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-234_202612192058
---

# 新动作距离复算验证

选取前两名中两处改动距离较近的候选复算，相比固定复算首名，平均遗憾减少 0.0000139，按母系配对的 95% 区间为 −0.0000129 至 0.0000533。两者在 55 组遗憾持平。保留首名基线，距离规则仍需验证。

| 查询方式 | 64 组未选到最优的次数 | 平均有符号带宽遗憾 |
|---|---:|---:|
| 不复算 | 14 | 0.0001100 |
| 首名 | 8 | 0.0000771 |
| 第二名 | 9 | 0.0000746 |
| 两处改动较近 | 7 | 0.0000632 |
| 同点频移乘积较高 | 7 | 0.0000649 |

64 组中有 46 组在扣除行列平均秩后，距离与最大逐点误差呈负相关，相关均值 −0.284。距离提示频率误差风险，但最大误差可能出现在不控制带宽的位置。下一步应检验误差能否改变带边或候选排序。

本次冻结查询后更换全部单侧动作，两轮无重复，仍沿用开发母系。四点最优仅在每组 16 个候选和原样中定义。

[方案](../../../experiments/research/EXP-INV-234-新动作距离复算验证.md) · [决策](../../../runs/20261219/EXP-INV-234_202612192058/cases.csv) · [统计](../../../runs/20261219/EXP-INV-234_202612192058/metrics.json) · [核验](../../../runs/20261219/EXP-INV-234_202612192058/verification.log)
