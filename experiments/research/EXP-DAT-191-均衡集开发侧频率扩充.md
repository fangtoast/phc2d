---
title: EXP-DAT-191 均衡集开发侧频率扩充
summary: 在不改变每带对数量和冻结划分的条件下纳入114个开发结构。
page_type: plan
status: draft
audience: 数据集负责人与条件生成研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-162, EXP-DAT-185, EXP-DAT-187, EXP-DAT-189]
---

<!--
  Frequency-preserving development update for the balanced gap dataset.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-191 均衡集开发侧频率扩充

将 EXP-DAT-183、185、187、189 的114个已验证开发晶胞加入 v49 候选库，保留既有晶胞的全部主带对和二次认证频谱。分别用89个 B7 与25个 B9 新晶胞替换均衡实体中相应主带对的开发晶胞，各划分九个带对仍为800 / 100 / 100；验证和测试实体、标签与分配保持不变。[既有均衡集](../../docs/results/data-provenance/EXP-DAT-162-混合集v49审计.md) · [配置](../../configs/research/exp_dat_191_frequency_balanced_update.yaml)

新晶胞已分别对 v49 验证、测试与其他新增批次执行1%周期对称近重复检查。扩充时再核对来源哈希、结构身份、谱系和全部认证带边，拒绝周期等价重复；冻结划分不得改变。替换方案约束每个开发主带对在0.00–1.50、步长0.01的全部网格点上，可靠覆盖晶胞数不得低于 v49，且保留已有频率预留。事先模拟中 B7 / 0.59 从49增至102，模拟不能代替成品审计。

交付候选库、均衡实体、源身份索引和逐频率前后比较；验证实际配额、频率约束、冻结划分、跨划分近重复与求解身份后，才把新版本作为可用数据候选。0.01网格不能证明连续频率全覆盖，也不能替代生成器筛选前命中率与正式物理验收。

运行证据保存在 `runs/20261123/EXP-DAT-191_202611231700/`。

候选库和均衡实体已构建，完成配额、逐网格覆盖、冻结划分、近重复检查链、求解身份追溯与条件抽样核验。[v50审计](../../docs/results/data-provenance/EXP-DAT-191-均衡集v50审计.md)
