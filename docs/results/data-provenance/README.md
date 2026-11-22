---
title: 数据实现、部署与历史环境记录
summary: 汇总数据实现/部署证据，以及已从正式结果导航移出的环境审计与云端预检记录。
page_type: landing
status: draft
audience: 数据生产者、复现执行者与证据审阅者
owner: 研究生维护
last_reviewed: 2026-08-14
reading_time: 3 minutes
primary_layer: L3
---

<!--
  Data provenance result landing page.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 数据实现、部署与历史环境记录

## 当前实现与部署

| 记录 | 证据角色 |
|---|---|
| [EXP-DAT-010 B7旧晶胞复核](EXP-DAT-010-B7旧晶胞复核.md) | 24个旧候选密采样，1个覆盖0.57，带边点经WSL交叉计算 |
| [EXP-DAT-158 B9多频历史库存续补](EXP-DAT-158-B9多频历史库存续补.md) | 79个候选复核得到61个稳定开隙 |
| [EXP-DAT-157 B8冻结粗开隙续补](EXP-DAT-157-B8冻结粗开隙续补.md) | 22个事后续补候选复核得到11个稳定开隙 |
| [EXP-DAT-156 B1B8冻结评估粗筛](EXP-DAT-156-B1B8冻结评估粗筛.md) | 188个冻结候选密集复核得到89个稳定开隙 |
| [EXP-DAT-160 B3回灌模型前瞻粗筛](EXP-DAT-160-B3回灌模型前瞻粗筛.md) | 210个冻结候选粗算，模型与随机的可靠命中仍待密集复核 |
| [EXP-DAT-159 B3前瞻标签回灌训练](EXP-DAT-159-B3前瞻标签回灌训练.md) | 回灌326例后目标前20粗覆盖数未变，误差和误报随种子变化 |
| [EXP-DAT-155 B3第二池前瞻粗筛](EXP-DAT-155-B3第二池前瞻粗筛.md) | 密集复核后，0.57模型与随机各2/64，0.59均0/64 |
| [EXP-DAT-154 B5与B8跨带对库存复核](EXP-DAT-154-B5B8跨带对库存复核.md) | 182个候选密集复核，B5与B8分别保留33个、112个稳定带隙 |
| [EXP-DAT-153 B1B5B6冻结评估粗筛](EXP-DAT-153-B1B5B6冻结评估粗筛.md) | 192个冻结评估粗开隙候选经密集复核，111个保持带隙 |
| [EXP-DAT-152 B1与B9库存多频复核](EXP-DAT-152-B1B9库存多频复核.md) | 160个粗覆盖候选密集复核，B1与B9分别保留55个、68个 |
| [EXP-DAT-151 B3适配后前瞻粗筛](EXP-DAT-151-B3适配后前瞻粗筛.md) | 新候选池的频率条件选样与随机组密集复核对照 |
| [EXP-DAT-148 B5与B6跨带对库存复核](EXP-DAT-148-B5B6跨带对库存复核.md) | B5与B6分别保留12个、43个稳定带隙晶胞 |
| [EXP-DAT-150 B3稀缺正例训练](EXP-DAT-150-B3稀缺正例训练.md) | 对比训练轮数与稀缺正例加权，留出开隙检出和误报随种子变化 |
| [EXP-DAT-147 B1与B9跨带对库存复核](EXP-DAT-147-B1B9跨带对库存复核.md) | 已有粗频谱候选各64个，密集复核分别保留62个、50个稳定带隙 |
| [EXP-DAT-149 B3带边预测适配](EXP-DAT-149-B3带边预测适配.md) | 领域标签与带对加权降低误差，留出样本仍未预测正带隙 |
| [EXP-DAT-146 B3前瞻选样粗筛](EXP-DAT-146-B3前瞻选样粗筛.md) | B3 / 0.57、0.59 条件选样与随机组的同预算密集复核对照 |
| [EXP-DAT-011与014 B3晶胞提案结果](EXP-DAT-011-B3晶胞提案结果.md) | 60个候选的B3粗标与7个密采样，3个覆盖0.49 |
| [EXP-DAT-015 B3主动搜索试点](EXP-DAT-015-B3主动搜索试点.md) | 相同候选池与查询数下比较目标选样和随机选样，密网格复核进行中 |
| [MPB形状数据计算耗时汇总](MPB形状数据计算耗时汇总.md) | EXP-DAT-007/008共36000结构的逐结构、18族累计与并行工期；不代表正式WSL复算验收通过 |
| [全胞 Fourier 数据重构与星仪部署](全胞Fourier数据重构与星仪部署_20260817.md) | L4 接口、配置、测试与固定 commit 部署；未提交 MPB 作业 |
| [全胞 MPB 分辨率收敛与耗时验证](全胞MPB分辨率收敛验证_20260817.md) | L3 双路线 100 结构、五档 resolution、星仪计算与 WSL 交叉验收；推荐 r64 待负责人冻结 |
| [全胞 Fourier 64+64 星仪试点](全胞Fourier_64加64星仪试点_20260817.md) | resolution 64 冻结后的 B/G 各 64 条真实 MPB 生成、下载审计、图件与剩余 WSL 交叉复算边界 |
| [全胞 Fourier 高频截断配对试验](全胞Fourier高频截断配对试验_20260817.md) | K=5–20 的 Binary/Graded 单样本配对结构、real-MPB 频带敏感性与蓝白图件 |

## 历史记录

!!! warning "历史证据"
    本索引中的 GPU、K 路径和云端预检不属于正式研究结果。全胞数据构建与验收已迁入[新全胞数据正式结果](../全胞数据正式结果.md)。

| 结果页面 | 证据角色 |
|---|---|
| [GPU 环境审计](gpu_environment_audit_20260618.md) | GPU 与软件环境审计；不是模型结果 |
| [K 路径物理验证](k_path_physical_validation_v2_1000_20260621.md) | physical-k 路径验证 |
| [Paracloud GPU 预检](paracloud_gpu_preflight_20260806.md) | 多卡分配、单卡训练、数据传输与阻塞项 |
| [M9 数据导入与同步](paracloud_m9_binary_import_and_code_sync_20260806.md) | binary 数据导入、hash 与代码同步；不代表已运行 MPB |

[查看正式全胞数据验收](full_cell_dual_lane_pilot_20260803.md) · [返回历史档案](../../历史档案.md)
