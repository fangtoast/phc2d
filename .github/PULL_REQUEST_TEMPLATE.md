## 目标与主层级

说明解决的问题，并选择主要层级：L0 研究目标 / L1 科学论证 / L2 方法架构 / L3 实验证据 / L4 实现。

## 科学边界

说明本 PR 能和不能证明什么。实现、smoke、surrogate、solver replay 与物理验收不得混写；无科学结论变化时明确写“无”。

## 接口与兼容

- 公共 API、CLI、配置或 schema 是否变化：
- 模型身份、checkpoint、数据集和 Experiment ID 如何保持兼容：
- 是否需要 deprecation 或迁移说明：

## 数据与产物

列出新增数据、manifest、checkpoint、run 和图件的角色及存放位置。确认未提交本地数据集、权重、缓存、临时目录、密钥或普通运行输出。

## 验证

- [ ] 已运行与本改动对应的定向测试。
- [ ] 涉及逆向证据时已核对关联规划、已关闭待办的证据链接，并通过 `phc2d report evidence-index --domain inverse --check`。
- [ ] 文档改动已通过 `phc2d report docs-audit --root README.md --strict` 和 `mkdocs build --clean --strict`，或不适用。
- [ ] WSL `Ubuntu` + conda `meep_env` 全量回归已完成，或说明为何不适用。
- [ ] MPB/Meep 物理验收已单独记录，或明确未执行。

填写实际命令、结果和证据链接；不得只写“应该能通过”。

## 外部操作

说明是否新增远端计算、数据传输、取消/重试、发布或其他资源动作，以及对应授权。CI 通过本身不构成这些操作的授权。
