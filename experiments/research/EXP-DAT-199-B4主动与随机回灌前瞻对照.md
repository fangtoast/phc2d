---
title: EXP-DAT-199 B4主动与随机回灌前瞻对照
summary: 等预算比较主动与随机标签回灌，使用独立候选及真实MPB检查后续选样效果。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
primary_layer: L3
plan_state: active
effective_date: 2026-11-23
related_results: [EXP-DAT-188, EXP-DAT-198]
---

<!--
  Prospective paired active-versus-random feedback study for B4.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-199 B4主动与随机回灌前瞻对照

检验同预算的主动选样标签是否比随机选样标签更有助于后续 B4–B5 / 0.57 查询。EXP-DAT-198 的前瞻对照中主动组已确认目标数高于随机组，但不能据此证明模型回灌后优于随机回灌。[既有对照](../../docs/results/data-provenance/EXP-DAT-198-B4目标主动选样.md) · [配置](../../configs/research/exp_dat_199_b4_paired_feedback.yaml)

以 EXP-DAT-188 的训练池及三个匹配种子为基线。对每个种子分别追加 EXP-DAT-198 该种子新模型主动名单的64个晶胞，或共享随机名单的64个晶胞，保留对应81点 MPB 的全部九带对带边与负样本。六组均从头训练，保持原架构、训练预算、原训练目标及权重；未修改的188模型作为第三条对照。训练前核查候选与基线全部数据的掩膜、谱系和1%周期对称近重复；有冲突则先隔离并记录，不利用物理命中更改名额。旧验证划分保持不变，探索性参考集不作为最终隐藏测试。

用新随机种子生成256个独立周期母体并以相同 PWE 设置提出 B4 / 0.57 二值候选；在新物理标签产生之前，对基线全部数据、198 候选及当前几何集检查近重复，冻结候选、九组模型、每组64个主动查询及共享随机名单。候选不足64时停止并记录。对全部合格候选运行81点十带 MPB，目标粗覆盖候选和事先确定的最多16个最接近目标的粗阴性做密集复核。报告每组查询成本、共享查询、粗覆盖、确认覆盖、负样本与求解失败；未全部密集复核的粗阴性使确认数为下限。候选一旦回灌，不再作为该模型的独立评估集。

本研究是单带对阶段对照，不能替代九带对连续条件生成的筛选前真实 MPB 命中率。PWE 仅负责生成候选，主动学习模型负责选择；排序代理、粗筛与密集物理验证分别报告。运行证据保存在 `runs/20261123/EXP-DAT-199_202611231730/`。

四份回灌数据已核对原5,618条记录不变，各自追加64个冻结查询及其81点九带边；256个198候选与基线数据、256个新母体和256个新候选与参考库的1%周期对称近重复检查均无隔离项。六个回灌模型已训练完成并核对数据及权重身份，前瞻物理粗筛完成，密集复核进行中。[回灌身份](../../runs/20261123/EXP-DAT-199_202611231730/feedback_data_audit.json) · [反馈去重](../../runs/20261123/EXP-DAT-199_202611231730/feedback_near_summary.json) · [新母体去重](../../runs/20261123/EXP-DAT-199_202611231730/parent_near_summary.json) · [新候选去重](../../runs/20261123/EXP-DAT-199_202611231730/child_near_summary.json) · [模型身份](../../runs/20261123/EXP-DAT-199_202611231730/training_identity_audit.json)

独立候选的10组查询名单在 MPB 前冻结，256个候选已完成81点粗筛。每组64次查询的目标粗覆盖：未回灌三个种子为7、8、7，主动回灌为6、7、8，随机回灌为8、7、8，共享随机查询为1。13个粗覆盖候选和16个最近粗阴性已提交密集复核；目前不能以粗筛断定可靠覆盖或回灌优势。[冻结名单](../../runs/20261123/EXP-DAT-199_202611231730/comparison/selection_frozen.json) · [粗筛对照](../../runs/20261123/EXP-DAT-199_202611231730/comparison/coarse_comparison.json)
