# EXP-INV-103 同样的 84 个测量点能否支持更好的编辑决策

Draft · L3 · [配置](../../configs/research/exp_inv_103_spectrum.yaml)

使用 085 的冻结切分，从 086 复算包 pairs.npz 的前 n 对取母谱，按掩膜和带对去重。训练不使用子体标签和验证母系。以 84 点最近邻反距离平方插值为基础，学习周期邻域残差，保留实测点，最小化共同网格谱值和两带边的平滑 L1 误差。固定三种子、60 轮末权重，按谱值平均。开发侧验证用后 16 个母系。086、102 均已揭盲，限回放，不重新选模。

固定普通正向差分、双路差分和反对称响应的原始及重训两组权重，均比较纯代理、只用 84 点中心平移、反距离插值、学习重建、重建后还原 84 点中心、完整共同网格。102 使用原独立求解的 84 点。主对比为 102 首套反对称响应的重建减中心平移遗憾，负为改善。按母系配对重采样一万次，B8 两频等权，沿用原始细化带边、未判定、保留与修复口径。报告中心和谱形误差，区分完整母谱可纠正与仍选错的请求。B2、B3 只在 102 同组共同网格作迁移诊断。保留封存频率。

本地 RTX 5090 限 30 分钟训练，不新增远端作业。网格、切分、标签身份错配或非有限损失时停止。保存配置、输入摘要、逐轮损失、权重、决策分数和配对统计。

补充[生成结构迁移](../../configs/research/exp_inv_103_generated.yaml)在主回放后加入，固定全部已有权重。使用 092 中两个完成种子的原动作池、标签和 84 点母谱子集。以共享噪声编号而非单个请求为单位重采样。第三个生成种子不参与本次探索。

从仓库根目录在 WSL Ubuntu 的 meep_env 运行，令 R 为新建的合规运行目录，将两份配置分别保存为 config.resolved.yaml 和 generated.resolved.yaml。开发复算包、102 分片及 092 的已完成面板须保留原路径。

```bash
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
timeout 1800 python -m phc2d.workflows.inverse.design_diagnostics.spectral_replay "$R"
python -m phc2d.workflows.inverse.design_diagnostics.spectral_decisions "$R"
python -m phc2d.workflows.inverse.design_diagnostics.generated_spectra "$R"
```
