<!--
  EXP-INV-017 generative inverse physical feasibility pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-017：生成式逆向物理可行性 Pilot

**状态：Draft，未运行。** 本实验登记生成式逆向研究的首个物理可行性问题，不承诺正式数据规模、生成模型性能或论文结论。

## 研究问题

在固定正方晶格、64×64 学习表示、二值材料、TE 和 MPB 周期求解的底座下，候选几何族是否能够覆盖由 target manifest 指定的完整带隙任务？

## 输入与边界

- 几何候选由 C01 的文献矩阵提出，C02 只实现已批准的少量候选。
- 每个候选族先生成约 50–100 个结构。
- MPB 先完成小规模标签和完整 BZ 带边统计。
- 具体目标读取 `configs/research/target_manifests/inv_gen_001_pilot_target_v1.json`。
- 不生成正式万级数据，不启动长时间训练，不把 diffusion smoke 当成科学证据。

## 标签和指标

保存完整频率矩阵、k 点坐标、带数、极化、solver 配置、geometry hash 和运行状态。派生指标包括下带最大频率、上带最小频率、带隙宽度、归一化带隙、目标频率覆盖和几何失败率。

## Gate

| Gate | 条件 |
|---|---|
| G1 | 生成器可复现，几何合法性和 hash 检查通过 |
| G2 | MPB 标签保存完整 provenance，k 点和带序可追溯 |
| G3 | 各候选族的目标覆盖和失败率可比较 |
| G4 | 形成保留/淘汰几何族的明确决定，未通过者不扩展数据 |

## 预期产物

标准 run 目录、几何 manifest、MPB label manifest、`metrics.json`、候选图集和一页 Draft 结果说明。实际执行前须完成 C01/C03 的合同冻结和资源计划。
