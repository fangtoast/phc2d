---
title: EXP-DAT-113 B3 冻结目标评估续建
summary: 使用固定物理引导和新的冻结母系补充 B3 验证与测试结构。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-052, EXP-DAT-112]
---

# EXP-DAT-113 B3 冻结目标评估续建

EXP-DAT-112 的独立周期场对 B3 粗开隙覆盖仍少。本实验沿用 EXP-DAT-052 已固定的 B3 PWE 引导参数，事先生成验证与测试各768个新独立母体；每个划分各384个分别指定0.46和0.49。母系、划分、频率和参考集在本批求解前固定；参考集包含 EXP-DAT-112 全部冻结候选。母体与后代均做1%像素周期对齐近重复筛查，排除与其他母体、开发集、评估集及并行开发候选的近匹配；后代与自身母体的匹配允许。未来开发样本必须排除本批所有冻结母体和后代。[配置](../../configs/research/exp_dat_113_b3_frozen_guidance.yaml) · [原固定方法](EXP-DAT-052-冻结B3目标评估母体.md)

筛查后对全部后代做81点十带 MPB，各划分、各频率按照冻结顺序最多选择50个粗覆盖候选进行密集复核。保存所有失败及缺额，测试结构不用于训练、模型选参或依据测试结果调整策略。固定 PWE 引导和粗覆盖筛选影响样本分布，所得数据用于独立划分建设，不是生成器命中率；高分辨率可能使粗覆盖结果发生变化。
