# EXP-INV-939 现代强神经代理公平基准

Draft · L3 · [配置](../../configs/research/exp_inv_939_modern_baselines.yaml)。

检验在严格同标注预算（复用 [901 冻结资产](./EXP-INV-901-独立查询与幅值基线冻结.md) 锁定的 4 带对 × 800 晶胞 = 3,200 标注，2,724 训练 / 476 验证）与统一 `paired_guidance_update` 接口下，将 `PeriodicGapResNet` 替换为循环填充 `PeriodicConvNeXtHead`、频域神经算子 `PeriodicFNO2dGapHead` 与周期位置编码 `PeriodicViTGapHead` 后，是否仍落后于免训练 `PhysLaw-Diff`。

- **测试面板**：ID 复用 EXP-INV-906 锁定 8 主目标（3 种子 × 64 = 1,536 候选/法）；Unseen Frequency 复用 EXP-INV-938 预注册 8 独立新频（3 种子 × 64 = 1,536 候选/法）。`PhysLaw-Diff` 与 `PeriodicGapResNet` 直接复用 906 / 938 已有 MPB 求解结果，零重复计算。
- **公平性与验收**：固定 `schedule=[4..11]`、`step_l2=0.55`、`tv_l2=0.6`、`isolation_l2=1.0`、`tau=0.002`、`delta=0.008`，仅替换 `predict(u) -> (lo, hi)`；另报各神经基线在独立验证集上的最优配置（双口径）。指标为有效命中率（95% 分层配对 bootstrap CI）、有效拓扑类数、中心偏差、平均裕量及单有效解 GPU 卡秒与 MPB 核秒（含训练摊销）。
- **物理复核**：M9 执行 TE `r=64` 居中 `9×9` 全布里渊区 MPB；本地 WSL Ubuntu `meep_env` 独立抽验 12 例（门控：0 翻转、`max|ΔW| < 1e-6`）。
- **预算上限**：N40/N56 GPU ≤ 0.8 卡时；M9 CPU ≤ 25 核时。任一触顶或输入失配即停。
