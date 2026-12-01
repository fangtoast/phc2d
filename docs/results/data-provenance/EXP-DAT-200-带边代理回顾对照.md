---
title: EXP-DAT-200 带边代理回顾对照
summary: 同预算历史 B4 开发池中，紧凑 Global–Local 与 ConvNeXt 各选 64 个，已有密集复核分别确认 2 与 5 个。
page_type: evidence
status: draft
audience: 正向模型与主动学习研究者
owner: fangxiao
last_reviewed: 2026-12-01
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-200
evidence_level: surrogate_held_out
evidence_date: 2026-12-01
evidence_scope: retrospective_development_selection_against_archived_mpb_labels
dataset_scope: EXP-DAT-188 抽样训练，EXP-DAT-198 B4–B5 / 0.57 开发池
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261201/EXP-DAT-200_202612012141
---

<!--
  Retrospective B4 edge-regressor comparison using archived physical labels.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-200 带边代理回顾对照

在 B4–B5 / 0.57 的历史开发池中，紧凑 Global–Local 的带边误差高于 ConvNeXt，每 64 个候选中已有密集复核确认的命中分别为 **2 个和 5 个**。同一设备上，紧凑模型的预热批量吞吐也较低。保留 ConvNeXt 为主动学习基线，下一步检验带边监督能否改善整谱 Global–Local，再到新候选池检验选样收益。[训练与选样结果](../../../runs/20261201/EXP-DAT-200_202612012141/summary.json) · [实验条件](../../../experiments/research/EXP-DAT-200-带边代理回顾对照.md)

## 候选排序与带边误差

两种模型各用同一批 384 个已标注晶胞训练 12 轮，各训练一组三成员。验证集含 128 个晶胞。外评使用历史开发池 256 个候选，所有候选都有 81 点 MPB 标签，其中 32 个另有密集复核。本次复用已有标签，没有新增求解。抽样子集与外评掩膜按原始字节核对，完全相同者为零；未重新审计母体谱系、周期平移或对称近重复。[开发池与复核规则](EXP-DAT-198-B4目标主动选样.md) · [采样及权重身份](../../../runs/20261201/EXP-DAT-200_202612012141/run.meta.json)

| 指标 | 紧凑 Global–Local | ConvNeXt | 共享随机 |
|---|---:|---:|---:|
| 验证集九带对上下边平均绝对误差 | 0.03354 | 0.01815 | — |
| 外评 B4 上端 / B5 下端 MAE | 0.03130 / 0.03175 | 0.02265 / 0.02408 | — |
| 外评目标裕量 MAE | 0.02208 | 0.01752 | — |
| 每 64 次查询的 81 点覆盖数 | 7 | 10 | 1 |
| 每 64 次查询的已确认密集覆盖数 | 2 | 5 | 1 |
| 64 个入选中尚无密核标签的数量 | 50 | 50 | 59 |

频率单位为 $\omega a/(2\pi c)$。带边误差取三成员各带边预测的均值；目标裕量先在每个成员上取两侧余量的较小值，再对成员求均值。密集覆盖数均为已确认下限。由于原池 256 个候选中有 16 个粗覆盖，均匀无放回选 64 个的粗覆盖期望为 4 个；表中随机臂是同一份实际名单。每个模型只有一个训练种子组，本池已用于历史开发。[紧凑模型名单](../../../runs/20261201/EXP-DAT-200_202612012141/global_local_edge_v1_selected/selection.json) · [ConvNeXt 名单](../../../runs/20261201/EXP-DAT-200_202612012141/convnext_selected/selection.json)

## 速度与历史权重

紧凑 Global–Local 的宽度为 32，含两个固定均值融合块、8×8 傅里叶模态、3×3 周期局部核及带边线性头。九带对设置下，两种模型分别有 190,674 和 194,106 个可训练实标量，复数参数按实部和虚部各计一个。表中预热测量在 WSL Ubuntu 的 `meep_env`、RTX 5090 上交替执行两臂，输入已驻留 GPU，每批顺序运行三个成员，3 次预热后计 20 次。[模型构造](../../../src/phc2d/models/band/edge_regression.py) · [预热计时](../../../runs/20261201/EXP-DAT-200_202612012141/timing_compatibility.json)

| 计时范围 | 紧凑 Global–Local | ConvNeXt |
|---|---:|---:|
| 单晶胞预热 p50 / p95 | 45.47 / 67.34 ms | 25.62 / 33.43 ms |
| 每批 64 晶胞预热 p50 / p95 | 37.00 / 46.11 ms | 21.97 / 36.09 ms |
| 每批 64 的中位吞吐 | 1,730 晶胞/s | 2,912 晶胞/s |
| 新进程完成 256 个候选选样 | 13.35 s | 14.17 s |

新进程时间包含 Python 和 GPU 初始化、三个权重加载、预处理、打分与名单写盘；每臂测一次，磁盘缓存未控制，差值不足以确定冷启动速度排序。同环境用原 DAT-198 读取脚本和新接口重载历史 ConvNeXt 权重，两者的预测和名单次序一致。与历史远端预测比较，最大频率差为 0.000267，随机与目标两臂入选集合均相同，目标臂有 6 个位置次序不同。[新进程计时与回放核对](../../../runs/20261201/EXP-DAT-200_202612012141/fresh_process_and_compatibility.json)
