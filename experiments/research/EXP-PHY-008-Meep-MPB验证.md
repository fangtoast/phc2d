---
title: EXP-PHY-008 Meep 伴随与 MPB 验证
summary: 对生成候选执行少量 Meep adjoint 检查，并用 MPB 完成带隙验收。
page_type: plan
status: config_ready
experiment_id: EXP-PHY-008
primary_layer: L3
---

# EXP-PHY-008 Meep 伴随与 MPB 验证

M9 负责 MPB 和 Meep。MPB 计算完整 81 点频谱、加密 (k) 网格和多分辨率带边。Meep 对主实验中 3–10 个候选计算一个冻结的场或散射 FoM，并检查伴随梯度方向。

资源合同位于 [exp_phy_008_m9_resource_v1.yaml](../../configs/research/generative_inverse/exp_phy_008_m9_resource_v1.yaml)。M9 入口为 [bingxing_inv_gen_024_mpb.sh](../../jobs/bingxing_inv_gen_024_mpb.sh)。worker 内存和共享初始化余量必须来自 preflight，不能按 CPU 数量直接超配。

Meep 结果作为全波 FoM 和梯度方向证据。带隙最终判定读取 MPB 输出。
