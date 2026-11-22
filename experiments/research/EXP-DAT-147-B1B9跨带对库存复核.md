---
title: EXP-DAT-147 B1与B9跨带对库存复核
summary: 复用开发侧已有粗频谱，补充B1与B9多频正带隙候选。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-116, EXP-DAT-126, EXP-DAT-129, EXP-DAT-143]
---

# EXP-DAT-147 B1与B9跨带对库存复核

开发侧 B1–B2 和 B9–B10 的唯一晶胞分配分别缺224和295个。复用已有81点十带 MPB 粗频谱，在 B1 的0.27、0.29、0.31、0.33及 B9 的0.80、0.84、0.88、0.92各选最多16个此前未入库的晶胞，进行密集全布里渊区与空间分辨率复核。[当前分配](../../runs/20261122/EXP-DAT-143_202611221110/mixed_v25_validation.json) · [配置](../../configs/research/exp_dat_147_b1_b9_existing_coarse.yaml)

只选开发侧粗带隙大于0.005且粗带边包含对应频率的候选，按目标裕量降序、掩膜哈希确定性打破平局，跨组排除重复晶胞及记录母系；排除仍在密集复核的 EXP-DAT-144、146 候选。核验源池哈希、来源与频谱后，与最新开发及冻结评估参考做周期对称近重复筛查，隔离冲突。所有保留对象按实际复核频谱、数值门和来源入库，统计正带隙与可靠频率覆盖，并核验混合集跨划分隔离。

结果受历史候选与粗频谱预选影响，不是随机结构命中率、主动学习对照或生成器筛选前命中率。按目标选择的数字只是本次补样批量，不是最终频率配额；频率空白及最终均衡配额仍须单独检查。证据保存于 `runs/20261122/EXP-DAT-147_202611221150/`。

两个带对各64个候选均完成密集复核，B1保留62个、B9保留50个稳定正带隙。[复核结果](../../docs/results/data-provenance/EXP-DAT-147-B1B9跨带对库存复核.md)
