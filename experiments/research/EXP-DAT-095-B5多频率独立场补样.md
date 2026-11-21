---
title: EXP-DAT-095 B5 多频率独立场补样
summary: 从四个固定目标频率的独立周期场补充稀缺 B5 带隙。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-086, EXP-DAT-091, EXP-DAT-095]
---

# EXP-DAT-095 B5 多频率独立场补样

B5–B6 仍为最稀缺带对，单频0.65的256个独立母体后代经密集复核新增24个稳定开隙、其中4个覆盖目标。本批固定新种子生成1024个开发母体，各256个分别以0.62、0.64、0.66、0.68进行 PWE 引导，比较不同目标区域的覆盖与物理计算产出。[配置](../../configs/research/exp_dat_095_b5_multifrequency_fields.yaml) · [单频结果](../../docs/results/data-provenance/EXP-DAT-086-B5独立场粗筛.md)

母体与后代分别对已有开发、当前在算候选和全部冻结验证/测试母体与后代做周期平移、D4 和40像素近重复筛查；后代仅允许与自身母体匹配，其余匹配隔离。对筛查通过的后代全部执行81点十带 MPB；每个 B5 粗开隙者再独立执行密集全 BZ 与分辨率复核。记录各引导频率的查询数、稳定开隙、可靠目标覆盖、组间重叠和计算成本，失败不回填为成功。

参考频率是物理提案目标，最终连续条件由认证带边决定。候选的固定物理引导留存率不代表随机结构或生成器命中率；记录母系与近重复阈值不能证明独立形貌族。

复核结果见 [EXP-DAT-095 结果](../../docs/results/data-provenance/EXP-DAT-095-B5多频率粗筛.md)。
