---
title: EXP-DAT-099 B1 二值化惩罚对照
summary: 同一批母体的二值惩罚对比及硬晶胞 MPB 粗算。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-099
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 32个配对母体、四个惩罚设置及64个去重后81点 MPB
dataset_scope: EXP-DAT-098 的0.29组固定母体分片
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-099_202611220320
---

# EXP-DAT-099 B1 二值化惩罚对照

提高二值惩罚使更多 B1 硬晶胞改变，但在这32个母体上没有提高81点 MPB 的开隙数或0.29覆盖数。0.05基线的32个硬晶胞均与母体相同；惩罚100时有27个发生像素变化，粗开隙数从母体的4个变为3个，粗覆盖0.29仍为0个。[MPB配对结果](../../../runs/20261122/EXP-DAT-099_202611220320/coarse_summary.json)

| 二值惩罚 | 与母体完全相同 | 变化像素数中位数 | 硬晶胞粗开隙 | 粗覆盖0.29 |
|---|---:|---:|---:|---:|
| 母体 | 32 | 0 | 4 | 0 |
| 0.05 | 32 | 0 | 4 | 0 |
| 1 | 32 | 0 | 4 | 0 |
| 10 | 27 | 0 | 3 | 0 |
| 100 | 5 | 118.5 | 3 | 0 |

四组采用相同母体和其余优化参数，母体及后代去重后实际计算64个不同掩膜。惩罚100的有限 PWE 平均目标中点误差在软结构为0.00373、在二值结构为0.07636，仍存在明显落差。该批只有32个母体，且使用81点粗算，不能据此判断其他参数或其他母体的效果；暂不把提高惩罚当作已验证的补样改进。[代理诊断](../../../runs/20261122/EXP-DAT-099_202611220320/proxy_diagnostics.json) · [配对映射](../../../runs/20261122/EXP-DAT-099_202611220320/mapping.json) · [实验方案](../../../experiments/research/EXP-DAT-099-B1二值化引导对照.md)
