---
title: EXP-INV-373 选址补算中点与终点
summary: 两次四点求解优先用于前两名终点，256 次回放中选对 253 次。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-373
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 选址补算中点与终点
dataset_scope: 364 后半、365、367 共 128 个起点，256 次八选一
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-373_202612200726
---

# 选址补算中点与终点

## 多两次求解，应该算哪里？

每个先减区从八个后减区中选一个，以四点带宽最大为目标。原样及十个单项的谱和场为共用输入。[369](EXP-INV-369-组合频移与局部场重分布.md) 的中点导数差需要两次求解，在排名前二中只更新预测分歧最大的候选。

| 补算方式 | 每请求额外四点谱 | 选中最优 / 256 | 平均损失 × 10⁶ |
|---|---:|---:|---:|
| 不补算 | 0 | 226 | 42.74 |
| 第一名终点 | 1 | 229 | 37.71 |
| 分歧最大的入围终点 | 1 | 237 | 17.98 |
| 分歧最大的入围候选两条路径中点 | 2 | 236 | 19.62 |
| 前两名终点择优 | 2 | 253 | 2.20 |

中点法相对不补算的损失差为 −23.12，97.5% 配对区间为 [−46.63, −4.98]。相对双终点则为 +17.42，区间为 [7.36, 29.78]，单位同表。未通过主判据。中点有助于解释机制，同成本选址优先验证终点。下一步检验哪些请求可以省去复核。

M9 作业 8839575 用 32 核 86 秒完成含训练区在内的 640 次中点求解。WSL 核验冻结选择、频率夹逼、42 个已有中点导数及原损失。终点为已有四点回放，未比较墙时或全区最优。

[方案](../../../experiments/research/EXP-INV-373-选址补算中点与终点.md) · [统计](../../../runs/20261220/EXP-INV-373_202612200726/metrics.json) · [逐例](../../../runs/20261220/EXP-INV-373_202612200726/choices.csv) · [核验](../../../runs/20261220/EXP-INV-373_202612200726/verified.sha256)
