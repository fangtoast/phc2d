---
title: EXP-DAT-198 B4目标频率主动补样
summary: 冻结独立候选和模型，在B4–B5的0.57目标比较主动选样和随机选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
primary_layer: L3
plan_state: active
effective_date: 2026-11-23
related_results: [EXP-DAT-189, EXP-INV-026]
---

<!--
  Prospective active acquisition for B4 target frequency.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-198 B4目标频率主动补样

针对 B4–B5 / 0.57 建立独立开发候选池，比较冻结的旧、新带边预测模型和随机选样能否找到更多可靠覆盖结构。已有扩充训练试点的 B4 命中偏低，增加的626个开发晶胞也未增加该带对认证样本。[生成对照](../../docs/results/inverse/EXP-INV-026-扩充开发数据对照.md) · [配置](../../configs/research/exp_dat_198_b4_frequency_active.yaml)

固定256个独立周期场母体，以有限阶 PWE 提出面向目标的二值候选，保留母体、种子、掩膜和提案身份；候选与现有库、冻结评估结构及其他候选按1%周期平移和正方晶格对称近重复检查，允许自己的母体关系并隔离跨谱系匹配。候选经过筛查后，固定 EXP-DAT-178、188 三个训练种子的预测与每组64个主动查询，以及同预算共享随机查询；物理查询前保存模型、数据、候选和选择的哈希。候选数不足64时停止并记录，不能更换对照条件。

对筛查候选执行81点十带 MPB，所有目标粗覆盖候选及预先按粗距离选出的最多16个粗阴性做波矢和分辨率密集复核。逐组报告查询数、共享候选、粗覆盖和确认覆盖数、独立母系及求解开销；粗阴性未全部复核时，确认数是下限。保留失败结果，所有新增样本仅进入开发侧候选；回灌前再次检查与评估集的近重复。

主动学习选样不等同于 PWE 提案或生成器的筛选前命中率。当前为单带对阶段试点，不能替代九带对连续调频验收。原始证据保存在 `runs/20261123/EXP-DAT-198_202611231620/`。

256个候选已完成81点粗筛。每组64次查询的粗目标覆盖，旧模型三个种子为8、10、8，新模型为9、9、9，共享随机组为1；全部16个粗覆盖候选和16个最近粗阴性已提交逐候选密集复核。粗筛并非可靠目标命中，组间共享候选。[冻结对照与粗筛](../../runs/20261123/EXP-DAT-198_202611231620/comparison/coarse_comparison.json)

对相同256个二值候选作事后比较，有限阶 PWE 预测6个覆盖0.57，81点 MPB 粗筛得到16个，两组没有重合。该差异说明本批 PWE 目标预测与粗 MPB 不一致；它们都不替代密集复核，也不能据此推断其他候选分布。[逐结构索引](../../runs/20261123/EXP-DAT-198_202611231620/proxy_vs_coarse.json)
