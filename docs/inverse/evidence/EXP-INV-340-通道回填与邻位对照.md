---
title: EXP-INV-340 通道回填与邻位对照
summary: 回填通道在 64 像素组改变一对波矢排序，另一对没有翻转，且邻位也能产生更强效应。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-340
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 通道回填与邻位对照
dataset_scope: 300 请求 8 的两档 UU，36 个掩膜，双分辨率六点 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-340_202612200436
---

# 通道回填与邻位对照

请求 8 两档 UU 在零基行列 (8,10) 填入一个介质像素后，规模 32 的大空气块从 1559 像素分为 254 和 1304，规模 64 从 1563 分为 257 和 1305。两档均找到八个邻位，填入同量介质仍保持连通。选点仅根据结构与距离，两档邻位集合有差异。

36 个掩膜已冻结。等量单点回填比较关键位置与邻位，共同回填检验相邻几何能否改变该点的频率响应。两档分别与本档邻位比较。作业 8837626 使用 12 核 169 秒。32 像素组回填关键点在 128、192 分辨率使 M 减 (0,3/33) 的 B4 频差分别下降 0.000916、0.000942，均超过八个邻位的降幅。64 像素组同一频差从正翻为负，但两档均存在降幅更大的邻位，未通过主判据。

64 像素组改用 (0.01,−0.09) 与 M 比较，回填后 M 仍高 0.000138、0.000085。两组在八种邻位背景中回填关键点均使第一对频差降低。连通变化无法单独解释影响强弱，固定两点换位也不能确定全区最低点。接续 [378](../../../experiments/research/EXP-INV-378-换位与调频全区干预.md)。

[逐例](../../../runs/20261220/EXP-INV-340_202612200436/details.csv) · [核验](../../../runs/20261220/EXP-INV-340_202612200436/verified.sha256)

[方案](../../../experiments/research/EXP-INV-340-通道回填与邻位对照.md) · [几何对照](../../../runs/20261220/EXP-INV-340_202612200436/prepare.log) · [冻结摘要](../../../runs/20261220/EXP-INV-340_202612200436/frozen.sha256)
