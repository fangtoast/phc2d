---
title: EXP-DAT-009 参数化孔形与制造扰动
summary: 为 INV-GEN-001 建立文献孔族、制造扰动和固定槽位结构数据。
page_type: plan
status: config_ready
experiment_id: EXP-DAT-009
primary_layer: L3
---

# EXP-DAT-009 参数化孔形与制造扰动

## 问题

文献孔族和制造扰动能否形成可追溯的生成先验，并与 64×64 栅格、完整 10 条能带和 MPB 标签保持一致。

## 数据

主族为 `single_circle`、`single_ellipse`、`double_circle` 和 `ellipse_circle_double`。D1 为名义结构，D2 为膨胀、腐蚀和位置扰动，D3 作为外部压力测试。结构参数由固定两个孔槽位表示，缺失孔使用存在标记编码。

配置位于 [exp_dat_009_parametric_geometry_v1.yaml](../../configs/research/generative_inverse/exp_dat_009_parametric_geometry_v1.yaml)。生成器入口为 `phc2d.data.parametric_geometry.generate_parametric_dataset`。

## 验收

- 周期边界、孔间最小壁厚和孔形参数全部有限。
- 基础几何作为分组单位进入 train/validation/test。
- 周期平移和 D4 等价结构不跨 split。
- 栅格可由结构 JSON 逐样本重建。
- MPB 标签保存 81 点全布里渊区、10 条 TE 能带和 solver 元数据。

生成数据本身不升级为物理成功。正式标签和分辨率复核完成后再更新结果页。
