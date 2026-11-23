---
title: EXP-DAT-193 B9同条件冻结候选复核
summary: 对EXP-DAT-192中同条件频率粗覆盖的冻结评估晶胞进行事后密集复核。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-191, EXP-DAT-192]
---

<!--
  Retrospective replay of same-condition B9 evaluation candidates.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-193 B9同条件冻结候选复核

对 [EXP-DAT-192](EXP-DAT-192-B9跨目标冻结评估补样.md) 的同一批冻结候选，事后检查 PWE 提案频率对应的 B9–B10 81点粗带隙。验证侧使用0.82、测试侧使用0.95，分别出现3个和4个粗覆盖候选；全部进行密集波矢与分辨率复核。该选择在粗频谱已知后提出，不是预注册的独立前瞻比较，也不改变 EXP-DAT-192 的主要目标或结果。

保留原候选、母体、验证／测试划分和近重复证据，记录原冻结清单、粗计算结果及复核清单哈希；不得回灌开发训练。逐结构报告数值门、可靠覆盖、带边、求解耗时及谱系。密集求解失败或无可靠覆盖均照实记录；未选结构和粗阴性未知。形成新版本前应检查它们与全部在途数据的划分关系。配置见 [exp_dat_193_b9_same_condition_replay.yaml](../../configs/research/exp_dat_193_b9_same_condition_replay.yaml)。

运行证据保存在 `runs/20261123/EXP-DAT-193_202611231900/`。验证、测试候选用于探索性补样，不能作为最终隐藏测试。

七个候选均已完成密集复核，6个稳定开隙；验证0.82和测试0.95各有1个可靠目标覆盖。[复核结果](../../docs/results/data-provenance/EXP-DAT-193-B9同条件候选复核.md)
