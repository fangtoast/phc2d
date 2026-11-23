---
title: EXP-DAT-069 已验证母体引导结果
summary: 比较已验证母体引导候选的相似性与密集复核留存。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-069
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: B5 与 B6 的64个候选及18个开隙候选的密集 MPB
dataset_scope: 开发侧已验证母体的 PWE 引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-069_202611212140
---

# EXP-DAT-069 已验证母体引导结果

64个后代中，40个因与已有参考或批内对象在1%像素周期对齐阈值内相近而隔离；余下24个做81点粗筛，18个粗开隙候选进入密集复核。复核后14个具有稳定正带隙，4个可靠覆盖各自目标。后代继承母体谱系，不能将14个后代计作14个新母体。[近重复筛查](../../../runs/20261121/EXP-DAT-069_202611212140/near_summary.json) · [粗筛汇总](../../../runs/20261121/EXP-DAT-069_202611212140/coverage.json)

| 带对 / 目标频率 | 去重后粗筛数 | 密集复核数 | 稳定开隙数 | 可靠覆盖目标数 |
|---|---:|---:|---:|---:|
| B5–B6 / 0.64 | 8 | 4 | 3 | 1 |
| B5–B6 / 0.66 | 6 | 6 | 5 | 2 |
| B6–B7 / 0.67 | 4 | 3 | 2 | 1 |
| B6–B7 / 0.70 | 6 | 5 | 4 | 0 |

密集复核只选择了粗开隙候选；隔离候选没有进行物理判断，不能算作目标失败。当前变形容易接近已有结构，需要继续探索更广的母体和形状。[逐组结果 g0](../../../runs/20261121/EXP-DAT-069_202611212140/g0_refined_results.json) · [g1](../../../runs/20261121/EXP-DAT-069_202611212140/g1_refined_results.json) · [g2](../../../runs/20261121/EXP-DAT-069_202611212140/g2_refined_results.json) · [g3](../../../runs/20261121/EXP-DAT-069_202611212140/g3_refined_results.json)
