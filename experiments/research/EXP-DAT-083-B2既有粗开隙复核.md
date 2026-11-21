---
title: EXP-DAT-083 B2 既有粗开隙复核
summary: 利用已算 B2 粗带边扩展不同频率的开发晶胞。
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
related_results: [EXP-DAT-063, EXP-DAT-083]
---

# EXP-DAT-083 B2 既有粗开隙复核

EXP-DAT-063 已完成1024个开发候选的81点 MPB，并密集复核其中519个目标频率候选。排除已复核和已入库对象后，413个不同记录母系仍有大于0.005的 B2 采样带隙。[候选盘点](../../runs/20261121/EXP-DAT-063_202611212040/unreplayed_b2_audit.json)

按采样带隙中点均匀选取320个不同母系的晶胞，执行密集全 BZ 与空间分辨率复核。0.40为参考频率，连续条件由各晶胞经认证带边确定。[配置](../../configs/research/exp_dat_083_b2_existing_coarse_replay.yaml)

粗带隙阈值只用于预选；未选对象不据此判为不可行。保留谱系并跨批去重，复核结果不代表随机结构或生成器的命中率。

复核与合并结果见 [B2粗开隙复核结果](../../docs/results/data-provenance/EXP-DAT-083-B2粗开隙复核结果.md)。
