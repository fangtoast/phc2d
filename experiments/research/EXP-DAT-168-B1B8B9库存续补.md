---
title: EXP-DAT-168 B1B8B9库存续补
summary: 对历史开发粗频谱中剩余的三个缺口带对分频段选择候选并密集复核。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-161, EXP-DAT-162, EXP-DAT-163, EXP-DAT-165, EXP-DAT-166, EXP-DAT-167]
---

# EXP-DAT-168 B1B8B9库存续补

现有唯一分配中 B1–B2、B8–B9 和 B9–B10 的开发侧分别缺63、93、116个；在途结果可能改变后两项。复用历史81点开发频谱，为三个带对各选最多64个粗开隙大于0.005的候选：按粗带隙中心以0.02划分频段，轮流从各频段按带隙宽度降序、掩膜哈希升序选样，同一母系或掩膜只选一次。[现有分配](../../runs/20261122/EXP-DAT-162_202611221420/mixed_v38_validation.json) · [配置](../../configs/research/exp_dat_168_b1_b8_b9_inventory.yaml)

选样前排除已入库及在途母系与掩膜；核对来源频谱与哈希，对候选和开发、冻结评估及并行候选做周期对称近重复筛查。筛查通过者用更密全布里渊区和空间分辨率复核，按带对与粗中心区间报告稳定开隙和可靠覆盖；合并时再次验证来源与划分隔离。

中心频率只用于分布选样，并非最终可行频域。候选根据已有粗标签预选，复核比例不能解释为随机结构或生成器筛选前命中率；最终配额以完整合并审计为准。证据保存在 `runs/20261123/EXP-DAT-168_202611230100/`。

160个通过筛重的候选密集复核后，B1、B8、B9 分别有27、48、40个稳定开隙；已纳入混合集 v40。[复核结果](../../docs/results/data-provenance/EXP-DAT-168-B1B8B9库存复核.md) · [并库审计](../../docs/results/data-provenance/EXP-DAT-162-混合集v40审计.md)
