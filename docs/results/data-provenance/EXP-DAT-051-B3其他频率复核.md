---
title: EXP-DAT-051 B3 其他频率复核
summary: 不覆盖指定频率的B3粗开隙结构中已有47个保留稳定带隙。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-051
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 60个引导后代的密集k网格与空间分辨率复核
dataset_scope: EXP-DAT-047与048开发侧引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-051_202611211826
---

# EXP-DAT-051 B3 其他频率复核

从两批物理引导后代中，选择81点 MPB 上 B3–B4 已开隙但不覆盖原指定频率0.46的结构密集复核。EXP-DAT-047 的15个候选中11个、EXP-DAT-048 的45个候选中36个保留稳定正带隙，共 **47个**；它们的带边可用于统计其他频率的覆盖，均未在密集结果中转为可靠覆盖0.46。[首批复核](../../../runs/20261121/EXP-DAT-051_202611211826/exp047_results.json) · [扩大批次复核](../../../runs/20261121/EXP-DAT-051_202611211826/exp048_results.json)

EXP-DAT-049 的另外32个不覆盖原指定频率0.49的粗开隙候选中，22个保留稳定正带隙，均未在密集结果中转为可靠覆盖0.49。[复核结果](../../../runs/20261121/EXP-DAT-051_202611211826/exp049_results.json) 密集正带隙并不等于所有频率条件均有足够数据；每条记录保留带边、数值误差和母系，不通过重复条件记录制造新的结构数量。
