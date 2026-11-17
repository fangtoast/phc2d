<!--
  Conditional diffusion pilot and physical replay specification.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-020：邻域隔离的条件扩散 Pilot

**状态：Draft，Pilot 已完成，原分辨率 gate 未通过。** 问题是从参数邻域隔离的 MPB 硬像素标签训练条件扩散，并对生成的 B4–B5、0.57 候选执行 MPB replay。

数据为 160 个基础结构：Q01 目标区域 80、Q01 宽区域 40、圆孔和椭圆各 20。按形状参数、面积或角度的互不重叠邻域分为 96/32/32；周期平移及 D4 等价去重，跨 split 周期对齐 Hamming 距离下限为 0.005。由于 0.47–0.51 区间只有 16 个独特圆孔栅格，圆孔范围扩展至配置所列区间。

物理标签使用硬二值像素、TE、MPB r64、9×9 全 BZ、10 带及 4 guard；正带隙内频率构造条件，训练阶段只读取 train，val 用于选择 checkpoint，test 不参与训练和选择。81 点标签只作为训练近似，不等同收敛验收。配置见 [conditional pilot](../../configs/research/generative_inverse_conditional_pilot.yaml)。

模型使用周期条件 U-Net、epsilon DDPM，频率归一化条件，固定带与极化由实验配置约束。记录训练与验证损失，保存最佳 checkpoint 和固定种子的真实反向采样轨迹。对固定候选数执行确定性结构去重、多样性筛选及 MPB replay；目标命中必须在硬结构的密 BZ、局部极值与分辨率门下判定。

本实验属于单种子探索，不把噪声预测损失、81 点覆盖或轨迹可视化当作独立物理成功。随机基线、无条件模型及等预算比较仍需分别记录；计算资源约束沿用 EXP-INV-019 的 4 GPU 小时和 64 CPU 核小时上限。
