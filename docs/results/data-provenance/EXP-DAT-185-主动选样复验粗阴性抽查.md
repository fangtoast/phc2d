---
title: EXP-DAT-185 主动选样复验粗阴性抽查
summary: 两个目标各32个粗阴性均未发现可靠目标漏判。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-185
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 两个目标各32个粗阴性候选的密集采样与分辨率复核
dataset_scope: EXP-DAT-183开发候选查询并集
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-185_202611231100
---

<!--
  Dense audit of coarse negatives in independent active selection replication.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-185 主动选样复验粗阴性抽查

从 EXP-DAT-183 的两个目标粗阴性查询并集中各随机抽查32个，密集复核均未发现可靠目标漏判。B7 / 0.59 中7个、B9 / 0.95 中4个保留稳定正带隙，但均不可靠覆盖对应目标。[抽样与复核汇总](../../../runs/20261123/EXP-DAT-185_202611231100/dense_comparison.json)

| 目标 | 可抽查粗阴性 | 抽查数 | 稳定正带隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|
| B7–B8 / 0.59 | 153 | 32 | 7 | 0 |
| B9–B10 / 0.95 | 166 | 32 | 4 | 0 |

因此，抽查未改变前一轮已确认的主动学习与随机组目标命中数量；未抽查的粗阴性仍未知。组间共用候选且有重叠，不能把这个结果解释为各组独立漏判率。抽样方案在粗阳性密集结果已知后提出，但名单在本批粗阴性密集求解前固定。[前瞻复验](EXP-DAT-183-多带对主动选样复验.md) · [实验方案](../../../experiments/research/EXP-DAT-185-主动选样复验粗阴性抽查.md)

将本批11个稳定正带隙晶胞与前一轮38个稳定正带隙晶胞合并检查，49个晶胞与 v49 的1,800个验证、测试晶胞之间，以及49个晶胞相互之间，均无1%周期对称近重复。它们尚未并入 v49 均衡实体；此检查不替代新版本的完整来源与跨划分审计。[近重复检查](../../../runs/20261123/EXP-DAT-187_202611231300/existing_additions_near/summary.json)

这49个晶胞已整理成单独的开发补充批次：B7有45个稳定正带隙，其中28个可靠覆盖0.59；B9有4个稳定正带隙。它们与 v49 候选库9,969个晶胞没有完全相同的掩膜或相同母系；补充批次仍不属于9,000结构的均衡实体。[补充数据](../../../data/generated/gap_verified_active_development_183_185_v1/manifest.json) · [来源与哈希](../../../runs/20261123/EXP-DAT-187_202611231300/existing_additions_near/development_extension_summary.json)

各抽取一个可靠覆盖 B7 / 0.59 与 B9 / 0.96 的补充晶胞，在 WSL `meep_env` 的 r128 下复算两个已定位带边波矢，2/2 与 M9 的差不超过0.0005；这只是固定波矢交叉检查，不是全布里渊区重算或正式验收。[交叉检查](../../../runs/20261123/EXP-DAT-187_202611231300/existing_additions_near/wsl_fixed_edges/results.json)
