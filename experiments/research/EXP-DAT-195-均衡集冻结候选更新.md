---
title: EXP-DAT-195 均衡集冻结候选更新
summary: 在保留现有九带对配额及频率覆盖的条件下更新开发与冻结评估候选。
page_type: plan
status: draft
audience: 数据集负责人、物理计算与条件生成研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-190, EXP-DAT-191, EXP-DAT-192, EXP-DAT-193]
---

<!--
  Frequency-preserving balanced update with independently frozen candidates.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-195 均衡集冻结候选更新

从 v50 候选库出发，将通过物理复核与划分检查的 EXP-DAT-190 开发候选和 EXP-DAT-192、193 冻结评估候选纳入新候选版本。新均衡实体目标仍是九带对各开发800、验证100、测试100；特别补足 B9 / 0.95 验证与 B9 / 0.82 测试的已确认缺口。[v50](../../docs/results/data-provenance/EXP-DAT-191-均衡集v50审计.md) · [EXP-DAT-192](../../docs/results/data-provenance/EXP-DAT-192-B9跨目标冻结评估复核.md) · [配置](../../configs/research/exp_dat_195_balanced_frozen_update.yaml)

保留 v50 原实体和文件。新版本通过显式冻结清单校验结构身份、母系和原划分；沿用并核对跨划分1%周期对称近重复检查链，对新增批次之间补足必要检查。新旧实体按每个主带对和划分在0.00–1.50、步长0.01的可靠频率覆盖数量逐点比较，任何下降都不得静默通过；无法同时满足时保留候选库和未完成状态，不改变配额或证据标准。逐项审计新分配、原验证与测试的移出记录、带隙求解溯源、频率分布和训练条件抽样。

这是新的探索性均衡版本：原冻结验证／测试实体不被覆盖，新版本记录其替换差异；因候选依据已观察结果选择，不将其视为最终隐藏测试。正式物理验收和生成器筛选前命中率仍需另行完成。运行证据保存在 `runs/20261123/EXP-DAT-195_202611232100/`。

v51 已完成构建、频率保持、评估替换与增量求解身份审计；原 v50 保留。[v51审计](../../docs/results/data-provenance/EXP-DAT-195-均衡集v51审计.md)
