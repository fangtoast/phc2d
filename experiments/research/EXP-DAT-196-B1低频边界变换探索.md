---
title: EXP-DAT-196 B1低频边界变换探索
summary: 从已有低频B1开隙母体探索能否得到覆盖0.23的结构。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-195]
---

<!--
  Periodic boundary-offset exploration of low-frequency B1 gaps.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-196 B1低频边界变换探索

v51 和既有库存中没有可靠带隙覆盖用户举例的0.23。库存 B1–B2 的81点正带隙最低边缘约0.2445，因此先选低频 B1 母体探索0.23；这不是其他带对不可能覆盖0.23的证明。[v51审计](../../docs/results/data-provenance/EXP-DAT-195-均衡集v51审计.md) · [配置](../../configs/research/exp_dat_196_b1_low_frequency_offsets.yaml)

从 F10、F50 等已有库存按 B1 带隙下边缘接近0.23排序，选择32个不同母系，排除与现有候选库共用母系和周期等价母体。对每个母体固定产生原图及高介电材料边界周期偏移 −2、−1、+1、+2、+3、+4、+5 像素的候选；这些变换只提出几何，不预设能带一定下移。冻结来源、母系、偏移和掩膜；剔除退化、重复及与既有候选或冻结评估池在1%周期对称阈值内近重复的结构，候选之间近重复时按偏移顺序0、+1、−1、+2、−2、+3、+4、+5及母体顺序贪心保留，记录全部剔除原因。

对保留结构运行正方晶格、TE、介电常数1和8.9的81点十带 MPB，分别报告偏移条件下的开隙与目标粗覆盖。所有 B1 / 0.23 粗覆盖候选及预先登记的最接近目标粗阴性样本进行密集波矢与分辨率复核；未抽查的粗阴性仍未知。对可靠覆盖样本检查划分和母系后，再作为开发候选；不覆盖既有评估集。零命中照实保留，不据此宣布频率不可实现。运行证据保存在 `runs/20261123/EXP-DAT-196_202611232200/`。

256个候选均已完成81点粗筛，目标粗覆盖为0；最接近目标的16个粗阴性密集复核均无可靠覆盖。[复核结果](../../docs/results/data-provenance/EXP-DAT-196-B1低频偏移粗筛.md)
