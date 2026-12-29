---
title: EXP-INV-199 同向等面积位置验证
summary: 固定增减方向和边界模板后，24 组首选均达到同池最高分，简单单带规则有 22 组选择相同。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-199
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 同向等面积位置验证
dataset_scope: 197 的 27 个母体共 461 个匹配位置，有限元
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-199_202612191616
---

# 同向等面积位置验证

24 组临界母体的 407 个匹配位置中，母体场推荐在每组都取得同类位置最高的有限元带符号相对带隙。各组等权，推荐比同池均值高 0.4133 个百分点，按母系分层重采样 95% 区间为 0.3607 至 0.4706 个百分点。相同模板的移位可以改变性能，匹配条件取自已选方案，不能推断全设计空间最优。

| 类型 | 匹配位置 | 推荐比同池均值高（百分点） | 单带规则同选 |
|---|---:|---:|---:|
| 生成闭隙 | 138 | 0.3161 | 6/8 |
| 生成窄隙 | 116 | 0.5261 | 8/8 |
| v51 窄隙 | 153 | 0.3976 | 8/8 |
| 已知压力案例 | 54 | 0.2345 | 2/3 |

添加时按下带边场能量选址，移除时按上带边场能量选址，已能复现大部分选择。两带预测相对该规则的 24 组平均提高仅 0.0062 个百分点，区间为 0 至 0.0177。只有 481 和 366 改选，366 仍未开隙。后续三项设计必须保留单带对照，不能把位置效应全部归于联合预测。

M9 首轮 64 核 163 秒，完成全部扫描后因变量重名中断。逐层复核 461 份网格后续算精细点，64 核 60 秒。WSL 核验摘要、全区覆盖、选址和首选复算一致性。有限元排序未逐一用 MPB 复算。

[方案](../../../experiments/research/EXP-INV-199-同向等面积位置验证.md) · [逐例](../../../runs/20261219/EXP-INV-199_202612191616/cases.csv) · [指标](../../../runs/20261219/EXP-INV-199_202612191616/metrics.json) · [核验](../../../runs/20261219/EXP-INV-199_202612191616/verification.log)
