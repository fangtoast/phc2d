---
title: EXP-INV-026 扩充开发数据配对试点
summary: 比较保持训练预算和评估条件不变时扩充626个开发晶胞对条件生成的影响。
page_type: plan
status: draft
audience: 条件生成与数据研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 3 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-23
related_results: [EXP-DAT-195, EXP-INV-025]
---

<!--
  Matched-seed diffusion comparison with an expanded development set.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-026 扩充开发数据配对试点

比较 EXP-INV-025 的7,200个开发晶胞与扩充后的7,826个开发晶胞，检验新增已认证结构是否改善未筛选生成样本的 MPB 目标命中。验证和测试各900个原晶胞保持数组与记录不变；新增626个开发晶胞通过逐掩膜身份、母系和相对1,800个冻结评估晶胞的1%周期对称近重复检查。[扩充与抽样审计](../../runs/20261123/EXP-INV-025_202611232330/expanded_sampling_audit.json) · [近重复统计](../../runs/20261123/EXP-INV-025_202611232330/candidate_extra_near_summary.json) · [配置](../../configs/research/exp_inv_026_expanded_development_pilot.yaml)

新增晶胞没有 B4–B5 或 B6–B7 的认证标签；B7–B8 增加190个有可靠正带隙的结构，其中可靠覆盖0.57和0.59的分别增加5个和4个。B9 / 0.82和0.95均未增加可靠覆盖结构。一个结构可有多个带对标签；该对照衡量整体开发数据扩充，不能视作这些频率的充分定向补样。[逐带对及频率增量](../../runs/20261123/EXP-INV-025_202611232330/expanded_development_gain.json)

除开发数据外，保持架构、九带对条件、连续频率编码、留出区间、训练预算和评价协议不变：三个对应种子均训练7,000步，B4 / 0.565–0.575和 B7 / 0.585–0.595不进入训练与验证条件抽样。新增母系改变可抽样总体，因此同种子不表示每一步使用相同结构；固定的是随机种子、预算和抽样规则。评估仍使用相同噪声生成 B4 / 0.57、B4 / 0.60、B7 / 0.57、B7 / 0.59，每条件每种子64个，全部经过81点真实 MPB，粗命中及交叉条件粗命中进行密集复核。

逐种子报告全部原始生成结果为分母的已确认目标命中数、求解失败和未确认结果，并比较相同噪声切换频率后的响应；不得用筛选后的命中比例、训练损失或代理分数替代。粗阴性未全部密集复核，已确认比例是下界；两带对试点不能证明九带对或最大相对带宽能力。该比较在基线粗筛结果已知后提出，属于探索性数据消融，不能视作独立隐藏测试。

运行证据存入 `runs/20261123/EXP-INV-026_202611231442/`，记录配置、两套开发数据身份、训练采样种子、每个原始输出及 MPB 来源。完成密集复核后报告效果和下一步数据或模型调整，不以训练完成代替物理验收。
