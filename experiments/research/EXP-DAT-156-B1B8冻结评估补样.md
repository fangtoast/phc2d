---
title: EXP-DAT-156 B1B8冻结评估补样
summary: 为B1与B8补充预先隔离的验证和测试候选。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-135, EXP-DAT-143, EXP-DAT-153, EXP-DAT-155]
---

# EXP-DAT-156 B1B8冻结评估补样

当前唯一晶胞分配中，B1 验证与测试分别缺8、27个，B8 测试缺4个；B8 / 0.80 的测试侧仅1个可靠覆盖结构。预先冻结验证和测试各512个新母体，每侧对 B1 / 0.29 与 B8 / 0.80各分配256个；频率为本批探索位置，不定义物理可行域。[当前配额](../../runs/20261122/EXP-DAT-153_202611221250/mixed_v31_validation.json) · [频率画像](../../runs/20261122/EXP-DAT-153_202611221250/evaluation_frequency_profile.json) · [配置](../../configs/research/exp_dat_156_frozen_b1_b8.yaml)

对固定参数引导的母体和后代筛查历史、并行开发与全部冻结评估参考的周期对称近重复；保留候选做81点十带 MPB，每个带对与划分按预定顺序最多选64个粗开隙候选密集复核全布里渊区和分辨率。后续开发批次须排除本批全部冻结母体与后代；合并前核验结构、母系和划分，记录可靠目标覆盖及失败结果。

候选经固定物理引导及粗开隙预选，结果不代表随机结构或生成器筛选前命中率；数量与频率配额均需实际审计。证据保存于 `runs/20261122/EXP-DAT-156_202611221320/`。

1024个冻结候选完成粗算，188个粗开隙候选按预定顺序进入密集复核。[粗筛结果](../../docs/results/data-provenance/EXP-DAT-156-B1B8冻结评估粗筛.md)

密集复核及逐结构隔离检查已完成。[复核结果](../../docs/results/data-provenance/EXP-DAT-156-B1B8冻结评估粗筛.md)
