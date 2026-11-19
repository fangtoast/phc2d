---
title: EXP-INV-024 物理引导生成模型比较
summary: 在三个相邻带对上比较弱条件 DDPM、参数化 DiT、PWE 引导和 Fourier 分支。
page_type: plan
status: config_ready
experiment_id: EXP-INV-024
primary_layer: L3
---

# EXP-INV-024 物理引导生成模型比较

## 对照

固定数据、训练更新数、采样预算、初始噪声和候选数量，比较周期 U-Net DDPM、U-Net 加 PWE、参数化 DiT、参数化 DiT 加 PWE 和 Fourier 分支。目标覆盖 B2–B3、B3–B4、B4–B5。

N56 负责训练和生成。配置位于 [inv_gen_001_remote_v1.yaml](../../configs/research/generative_inverse/inv_gen_001_remote_v1.yaml)，入口为 [paracloud_inv_gen_024_train.sh](../../jobs/paracloud_inv_gen_024_train.sh)。

正式训练将每个结构按 B2–B3、B3–B4、B4–B5 三个带对复制为平衡弱条件样本。四维条件编码带对索引、TE 偏振、最大带隙任务和 D1/D2 先验层。目标中心频率与目标带隙不写入制造先验，而在采样阶段通过 PWE 指导进入。

## 指标

- 目标中心频率误差。
- MPB 完整布里渊区带隙覆盖率。
- 两个目标频率之间的严格区分率。
- 连续 PWE 目标、二值化后目标和 MPB 目标的差异。
- 候选唯一率、结构多样性和制造扰动稳定性。
- GPU 利用率、显存峰值、主机内存峰值、吞吐和 MPB 调用成本。

连续代理目标改善而二值化后 MPB 不改善时，记录为代理级失败。模型晋级需要在三个带对中的至少两个带对改善真实物理指标。
