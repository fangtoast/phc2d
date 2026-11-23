---
title: EXP-DAT-053 冻结周期场评估扩充
summary: 扩充先锁定谱系的九带对验证和测试候选。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-042, EXP-DAT-052]
---

# EXP-DAT-053 冻结周期场评估扩充

EXP-DAT-042 的独立评估候选经密集复核后尚未满足各带对配额。本实验沿用其随机周期场、二值化、分组和物理求解协议，增加验证与测试各512个新母体。任何本批物理计算前固定掩膜、种子和划分，排除既有参考、EXP-DAT-052 的母体和后代以及批内周期等价结构，保存排除集及候选清单的哈希。[配置](../../configs/research/exp_dat_053_frozen_fields_expansion.yaml)

固定选样规则：每个划分以81点粗开隙构造晶胞与带对的二部图，每个晶胞最多分配一次，每带对最多20个，按冻结清单顺序执行最大流；所选候选进行密集 k 网格和分辨率复核。保留失败及缺额，不从本批未选样候选自适应补抽。每条入库记录保留原始谱系、划分及求解证据；按周期平移和 D4 对齐的 40 像素近重复筛查及跨划分谱系检查通过后才能合并。

仅统计验证和测试数据构建的覆盖情况，测试样本不用于训练、模型选参或选样策略调整。该实验与 B3 目标条件评估互补，无法独立证明频率条件生成能力；不足的带对和频率仍需新的冻结候选。
