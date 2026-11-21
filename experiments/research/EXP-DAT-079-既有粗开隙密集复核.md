---
title: EXP-DAT-079 既有粗开隙密集复核
summary: 复用已计算候选的九带对粗带边，补充 B5、B6 稳定开隙。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-067, EXP-DAT-075, EXP-DAT-079]
---

# EXP-DAT-079 既有粗开隙密集复核

EXP-DAT-067 的1024个不同记录母系已有九带对81点 MPB 带边；此前主要复核了覆盖指定频率的22个候选。排除已复核及已入库结构后，B5、B6 分别有88、115个候选的采样带隙大于0.002，其中5个同时满足两个带对。[盘点](../../runs/20261121/EXP-DAT-067_202611212120/unreplayed_open_gap_audit.json)

将同时满足两对的结构优先分给当前更稀缺的 B5，每个晶胞只选一次，对所有入选对象做密集全 BZ 及空间分辨率 MPB，保留来源母系、完整频谱与数值误差。[配置](../../configs/research/exp_dat_079_replay_existing_coarse_gaps.yaml)

0.002 是预选阈值，不能代替密集采样与分辨率误差门；0.65、0.68是复核时记录的参考频率，最终连续频率覆盖由各晶胞的认证带边决定。未超过阈值的结构不据此判为不可行。

复核结果见 [B5](../../docs/results/data-provenance/EXP-DAT-079-B5粗开隙复核结果.md) 和 [B6](../../docs/results/data-provenance/EXP-DAT-079-B6粗开隙复核结果.md)。
