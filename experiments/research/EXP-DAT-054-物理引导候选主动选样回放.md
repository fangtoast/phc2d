---
title: EXP-DAT-054 物理引导候选主动选样回放
summary: 在独立母体产生的已标记引导候选上比较目标分类器与随机选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-040, EXP-DAT-043, EXP-DAT-048, EXP-DAT-049]
---

# EXP-DAT-054 物理引导候选主动选样回放

EXP-DAT-043 的新随机场没有 B3–B4 / 0.46 粗覆盖样本。此处检验当候选源本身含目标结构时，目标分类器是否比随机查询更有效：复用 EXP-DAT-048 和 EXP-DAT-049 的256个不同独立母体所生成的二值后代及81点 MPB 标签，按固定随机种子划分32个初始标记、32个留出开发验证和192个候选，母系不可跨划分。[配置](../../configs/research/exp_dat_054_guided_pool_active_replay.yaml)

随机和目标策略共享初始集、候选集及每轮64次预算；目标策略取半数预测概率最高、四分之一集成分歧最大及四分之一随机探索，两轮逐轮仅向训练器揭示已查询标签，保留64个未查询候选。比较三个随机种子的每轮粗目标命中、留出母系误报与检出；保存模型、选样及池哈希。整个候选池此前已求解，因此这是离线回放，不是前瞻主动学习或最终密集物理验收。留出组为开发验证，不使用 EXP-DAT-042、052 或 053 的冻结测试组。新池的实际查询和密集复核应另行开展。
