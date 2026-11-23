---
title: EXP-DAT-148 B5与B6跨带对库存复核
summary: 复用开发侧已有粗频谱，补充B5与B6多频正带隙候选。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-119, EXP-DAT-122, EXP-DAT-141, EXP-DAT-143]
---

# EXP-DAT-148 B5与B6跨带对库存复核

开发侧 B5–B6 和 B6–B7 的唯一晶胞分配分别缺186和144个。复用已有81点十带 MPB 开发侧粗频谱，对 B5 的0.66、0.64、0.62及 B6 的0.61、0.63、0.65、0.67依次各选最多16个此前未入库的晶胞，进行密集全布里渊区与空间分辨率复核。[当前分配](../../runs/20261122/EXP-DAT-143_202611221110/mixed_v25_validation.json) · [配置](../../configs/research/exp_dat_148_b5_b6_existing_coarse.yaml)

只选粗带隙大于0.005且粗带边包含对应频率的候选，按目标裕量降序、掩膜哈希确定性打破平局，跨组排除重复晶胞及记录母系；排除 EXP-DAT-144、146、147 在途候选及母系。核验源池哈希、来源与频谱后，与最新开发、冻结评估参考及在途晶胞做周期对称近重复筛查，隔离冲突。所有保留对象按实际复核频谱、数值门和来源入库，统计正带隙与可靠频率覆盖，并核验混合集跨划分隔离。

结果受历史候选与粗频谱预选影响，不是随机结构命中率、主动学习对照或生成器筛选前命中率。每频最多16个是本批选择上限，不是最终配额；频率空白及最终均衡配额仍须单独检查。证据保存于 `runs/20261122/EXP-DAT-148_202611221200/`。

58个候选完成密集复核，B5保留12个、B6保留43个稳定正带隙。[复核结果](../../docs/results/data-provenance/EXP-DAT-148-B5B6跨带对库存复核.md)
