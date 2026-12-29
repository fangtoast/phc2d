---
title: EXP-INV-579 分增去料接触代价的设计检验
summary: 分增去料设置接触代价没有改善全区设计，四组固定点均高估开隙数
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-579
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 分增去料接触代价的设计检验
dataset_scope: 97 个独立起点，每例四组 16 对等面积交换，192 FEM 427 点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-579_202612202230
---

# 分增去料接触代价的设计检验

用 573 的互补分组估计四邻代价，每个增料接触扣 36.7，去料扣 65.4，统一代价为 53.4，单位为归一化频率百万分之一。四组在原样峰谷都得到 37 个正宽，重新搜索带边后仅 22 至 24 个。

| 对照 | 增料与去料平均接触边数 | 全区正宽 | 分开扣分相对对照的平均宽度差和 98.33% 区间 |
|---|---|---:|---:|
| 无代价 | 3.92、5.35 | 24 | −76.0 [−190.7, 27.1] |
| 禁止同相四邻 | 0、0 | 22 | −4.4 [−88.1, 88.0] |
| 合并扣分 | 1.91、2.47 | 23 | −7.5 [−31.9, 15.8] |
| 分开扣分 | 2.30、2.14 | 23 | 参照 |

相对无代价，分开扣分改变 96/97 个掩膜，第四带谷平均升高 52.1，第三带峰却升高 128.0。没有新增正宽，丢失 214001109056 的正宽。三项区间均跨零，未通过设计判据。接触对同位置组合的影响不能直接换算成换位置的收益。

下一步对原样及四个终点交叉复算峰谷，区分原有测点遗漏与修改后竞争位置的次序反转。以上为有限网格结果，不等同于独立 MPB 确认。

[逐例](../../../runs/20261220/EXP-INV-579_202612202230/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-579_202612202230/verified.sha256)

[方案](../../../experiments/research/EXP-INV-579-分增去料接触代价的设计检验.md) · [统计](../../../runs/20261220/EXP-INV-579_202612202230/metrics.json)
