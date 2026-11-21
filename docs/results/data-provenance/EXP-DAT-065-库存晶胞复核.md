---
title: EXP-DAT-065 库存晶胞复核
summary: 统计按目标频率预选的历史晶胞密集复核留存。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-065
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: B1、B4、B8、B9 已完成组的密集 MPB
dataset_scope: 历史开发候选硬二值晶胞
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-065_202611212100
---

# EXP-DAT-065 库存晶胞复核

从历史频谱预选的 B9–B10 / 0.82 和0.85两组各64个晶胞已完成密集 MPB：分别有47和43个保留稳定正带隙，其中24和16个可靠覆盖对应目标。[0.82 复核](../../../runs/20261121/EXP-DAT-065_202611212100/b9_0_820_results.json) · [0.85 复核](../../../runs/20261121/EXP-DAT-065_202611212100/b9_0_850_results.json)

B1 / 0.29 组64个候选中37个稳定开隙、20个可靠覆盖；B8 / 0.77 与0.80两组分别有50、53个稳定开隙，其中23、21个可靠覆盖对应目标。[B1 复核](../../../runs/20261121/EXP-DAT-065_202611212100/b1_0_290_results.json) · [B8 / 0.77](../../../runs/20261121/EXP-DAT-065_202611212100/b8_0_770_results.json) · [B8 / 0.80](../../../runs/20261121/EXP-DAT-065_202611212100/b8_0_800_results.json)

B4 / 0.58 组64个候选中58个稳定开隙，其中44个可靠覆盖目标；B4 / 0.56 组64个中56个稳定开隙，37个可靠覆盖。B1 / 0.31 组64个中34个稳定开隙，15个可靠覆盖。[B4 / 0.58](../../../runs/20261121/EXP-DAT-065_202611212100/b4_0_580_results.json) · [B4 / 0.56](../../../runs/20261121/EXP-DAT-065_202611212100/b4_0_560_results.json) · [B1 / 0.31](../../../runs/20261121/EXP-DAT-065_202611212100/b1_0_310_results.json)

候选按旧标签预选，因此该比例描述旧标签到当前硬掩膜密集复核的留存，不是随机晶胞或生成器的命中率。各组均先经过已有冻结评估参考的近重复筛查。
