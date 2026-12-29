---
title: EXP-INV-256 带边漏差与目标裕量
summary: 四轮追踪新增的 13 个带边超限均发生在非限制侧，目标裕量误差均未超限。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-256
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 带边漏差与目标裕量
dataset_scope: 252 的 530 个开发终点及 44 点查询轨迹
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-256_202612192223
---

# 带边漏差与目标裕量

在 511 个可判结构中，四轮追踪比均匀采样少了 5 个最大带边漏差超限，却少了 19 个目标裕量误差超限。两项阈值均为 0.0005。目标裕量是目标频率到两条带边的较小有符号距离。

| 每个结构 44 点 | 最大带边漏差超限 | 裕量高估超限 | 平均裕量高估 | 虚假开隙 |
|---|---:|---:|---:|---:|
| 均匀 | 78 | 62 | 0.000370 | 11 |
| 单轮 | 85 | 57 | 0.000354 | 10 |
| 两轮 | 85 | 55 | 0.000271 | 9 |
| 四轮 | 73 | 43 | 0.000193 | 8 |

四轮追踪消除了均匀组的 18 个带边超限，又新增 13 个。新增的 13 个仅来自 4 个母系。每次追踪都选中了全区限制目标裕量的一侧，较大漏差全在另一侧。平均带隙宽度高估 0.003012，目标裕量平均高估不足 0.000000005。两轮分配给两侧测点仍漏掉这 13 个，追踪范围也值得检查。

事后查看[极值位置](../../../runs/20261219/EXP-INV-256_202612192223/locations.csv)，13 个新增漏差都出在第四条能带的最低点。取全区网格上首个最小值，其波矢较小的绝对分量最多约 0.010，较大分量为 0.171 至 0.319。这些点靠近 Γ–X 或 Γ–Y 线段内部。可用轴向补点检验追踪盲区，暂不外推至其他母系。

按 32 个母系等权，均匀与四轮的平均裕量高估分别为 0.000404 和 0.000200。四组都没有虚假目标覆盖，尚不能据此判断设计成功率提高。[独立复核](../../../experiments/research/EXP-INV-257-独立裕量误差复核.md)保留带宽与裕量两类误差。

[方案](../../../experiments/research/EXP-INV-256-带边漏差与目标裕量.md) · [逐例](../../../runs/20261219/EXP-INV-256_202612192223/cases.csv) · [统计](../../../runs/20261219/EXP-INV-256_202612192223/metrics.json) · [核验](../../../runs/20261219/EXP-INV-256_202612192223/verification.log)
