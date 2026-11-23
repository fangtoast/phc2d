---
title: EXP-PHY-008 M9 资源与 MPB 预检
summary: M9 meep_env 下参数化结构 MPB 标签、worker 并发和内存门记录。
page_type: evidence
status: draft
owner: fangxiao
audience: 物理验证执行者与逆向设计研究者
last_reviewed: 2026-11-20
primary_layer: L3
experiment_id: EXP-PHY-008
evidence_level: solver_replay
evidence_scope: 40 parametric structures, 4 MPB workers, M9 meep_env
evidence_status: pilot
---

# EXP-PHY-008 M9 资源与 MPB 预检

## 结论

M9 `meep_env` 下 40 个参数化结构全部完成 MPB 标签计算。4 个 worker 并行运行，`completed_count=40`、`failed_count=0`。16 GB 节点内存足以完成该批次，MaxRSS 约 8.4 GB。8 GB 总内存配置触发过 OOM，失败证据保留在原 job 目录。

随后按同一资源配置完成了 EXP-INV-024 的 400 个参数化结构标签，四个孔形族各 100 个，400/400 个 MPB 任务完成，0 个失败。该批次使用 9×9 全布里渊区采样和 10 条能带，作为正式生成候选验证前的物理基线。

## 运行证据

| 项目 | 结果 |
|---|---|
| successful job | 7506419 |
| environment | Meep 1.33.0-beta, MPB 1.12.0 |
| worker backend | processpool |
| workers | 4 |
| sample_count | 40 |
| completed_count | 40 |
| failed_count | 0 |
| worker_wall_time_s | 116.70 |
| throughput | 0.3428 samples/s |
| MaxRSS | 8417064 KB |

结构族覆盖 `single_circle`、`single_ellipse`、`double_circle` 和 `ellipse_circle_double`。结果目录为 M9 `/publicfs10/fs10-m9/home/m9s005801/inv-gen-001-e74/smoke/mpb_16g_retry`，保存 `identity.json`、`labels.json` 和 `worker_summary.json`。

失败的 8 GB job `7506069` 触发 OOM，4 worker 的总内存请求不足。该结果用于确定资源门，不计入成功标签分母。

## EXP-INV-024 物理基线

| 项目 | 结果 |
|---|---:|
| M9 job | 7509180 |
| 结构数 | 400 |
| `single_circle` / `single_ellipse` / `double_circle` / `ellipse_circle_double` | 100 / 100 / 100 / 100 |
| MPB computed / failed | 400 / 0 |
| wall time | 00:18:50 |
| MaxRSS | 8,676,480 KB |
| dataset SHA-256 | `7d0c24ace27225908f6fb8152c3439ee0ed9159ffca69a092ce0a72b8c22a2e0` |

标签中 B4–B5 的采样带边包含负宽度 pseudo-gap 样本，说明该批次建立的是几何族 MPB 物理基线，不能解释为目标带隙已经满足。生成模型候选仍需在相同 MPB 流程中按目标频率筛选。

## 边界

本批是参数化数据和 MPB worker 的 smoke。它没有完成正式训练集规模、三带对目标、加密布里渊区稳定性或 Meep adjoint FoM。正式大批量 M9 任务应按实测内存余量扩展节点和 array 分片。
