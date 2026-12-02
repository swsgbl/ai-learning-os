# 合规 —— 许可证报告漏读 PEP 639（2026-12-03）

## 1. 怎么发现的

Dependabot 的 fastapi 升级（#488，0.118 → 0.165）在 CI 里被 `test_license_report` 挡下：
`license_of("fastapi")` 返回 `UNKNOWN`。查 PyPI 元数据：

| 版本 | `license_expression` | `License ::` 分类器 |
|---|---|---|
| fastapi 0.118.3 | 无 | `License :: OSI Approved :: MIT License` |
| fastapi 0.165.0 | `MIT` | **无** |

0.165 起改用 PEP 639 的 `License-Expression` 发布、去掉了分类器，而 `license_report._dist_license`
只读 `License` 字段和分类器。不是 fastapi 的问题，是工具少读了一个字段。

## 2. 影响早就在生产

同一原因对早就这样发布的包一直生效。在生产的 api 容器（`aios/api:m21-production-v1`）里用同一个函数
逐包核对（只读包元数据，不连数据库）：

| 包 | 版本 | 报告里的值 | 实际声明的 `License-Expression` |
|---|---|---|---|
| pydantic | 2.14.1 | UNKNOWN | MIT |
| sqlalchemy | 2.1.6 | UNKNOWN | MIT |
| asyncpg | 0.31.0 | UNKNOWN | Apache-2.0 |
| alembic | 1.20.1 | UNKNOWN | MIT |
| livekit-api | 1.2.2 | UNKNOWN | Apache-2.0 |
| livekit | 1.1.21 | UNKNOWN | Apache-2.0 |
| pyjwt | 2.15.1 | UNKNOWN | MIT |

**20 个声明的依赖里 7 个被记成 UNKNOWN**，从 M7-04 上线起一直如此。当时的状态记录写的是
「4 包元数据无 License 字段如实 UNKNOWN」——对旧字段来说没错，但这些包的元数据里一直有
`License-Expression`。原测试只断言 fastapi 一个包，其余把 UNKNOWN 当「如实标注」放过。

本地开发 venv 同一检查：6/20 UNKNOWN（pydantic、asyncpg、alembic、livekit-api、livekit、pyjwt）。

## 3. 修复

`_dist_license` 的读取顺序改为：`License-Expression`（须通过结构校验）→ `License` 字段 → `License ::`
分类器 → UNKNOWN。

结构校验（`_is_spdx_expression`）：标识符只含字母/数字/`._+-`，`AND`/`OR`/`WITH` 与括号必须按语法
排列，括号配平。自由文本（「see LICENSE file」「Dual licensed」）不算表达式，回落到旧字段——打包工具
把说明文字误写进 `License-Expression` 时，不会把它当成许可证上报。

副作用（预期内）：读到的 SPDX 表达式取代原先较粗的分类器文案，例如 uvicorn `BSD License` →
`BSD-3-Clause`，python-multipart `Apache Software License` → `Apache-2.0`。非 SPDX 的双许可文本
（pymupdf）不走表达式，仍取 `License` 字段第一行。

## 4. 验证

- `test_license_report.py` 9 → 46：合法性判断 31 例（合法 9 / 非法 22），裸 dist-info 元数据三种情形
  （只有表达式 / 表达式优先且折行还原 / 非法表达式回落到旧字段），以及新门禁
  `..._licenses_all_known`：声明的依赖许可证必须全部读得到（修复前本地 6 个 UNKNOWN，修复后 0）。
- 突变检查 8 项全部检出（不读表达式 / 校验恒真 / 恒假 / 不还原折行 / 旧字段优先 / 去掉运算符检查 /
  去掉非法字符判定 / 去掉括号配平）。第一轮「去掉非法字符判定」存活：反例里没有把非法字符放在
  标识符位置（开头、运算符之后、括号里）的用例；补了 4 个反例后检出。
- 生产核对脚本与两次本地扫描的输出留在提交说明与本文件第 2 节。

## 5. 边界

- 生产要等 api 镜像用修复后的代码重建并切换后才生效；本文件记录的是修复前的生产状态。
- 只读了已安装包的元数据；没有做许可证兼容性（如 AGPL 的 pymupdf 与整体分发方式）的评估——
  报告只负责如实列出，合规判断仍是人的事。
