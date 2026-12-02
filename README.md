# AI Learning OS（砚席）

[![CI](https://github.com/swsgbl/ai-learning-os/actions/workflows/ci.yml/badge.svg)](../../actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![services/api: AGPL-3.0 组合](https://img.shields.io/badge/services%2Fapi-AGPL--3.0%20组合-orange.svg)](NOTICE.md)
[![Release](https://img.shields.io/github/v/release/swsgbl/ai-learning-os)](../../releases)

**自托管、服务端权威的学习操作系统**：等值前后测、错因驱动的学习冲刺
（掌握度规则链 + FSRS 间隔复习）、语音陪练考试、任意主题 LLM 定制课程、
教材私有导入与学习效果实证审计。学习效果的评估不靠感觉——内置 CTT
项目分析、掌握度模拟效度（AUC 0.913）、元认知校准（gamma）与前后测
效应量的审计管线。

> 产品名「砚席」：砚为练习之器，席为求学者之位。

## 核心特性

| 领域 | 能力 |
|---|---|
| 考试 | 服务端权威计时/判分/幂等提交；题目投影不含答案（答案隔离不变式） |
| 学习冲刺 | 11 阶段状态机：合同确认→等值前后测→概念地图→计划→核心学习→定向练习→迁移检验→后测→报告→间隔复测 |
| 掌握度 | 六态规则链（3 独立对 + 2 上下文 + 延迟/迁移对，宁缺勿滥）+ FSRS 间隔复习调度 |
| 语音陪练 | 8 命令 FSM 交互、断线会话恢复；本地 ASR/TTS 语音原文不出本机 |
| 定制课程 | 任意主题 LLM 动态生成（概念 DAG 匹配优先，LLM 兜底）→ 大纲 → 私有练习卷 |
| 内容供给 | ChinaTextbook 目录（仅元数据外链）；私有导入（权利声明 + 分片加密 SHA256）；PyMuPDF 解析 + RapidOCR 扫描书 |
| BYOK | 多厂商 LLM 密钥库（服务端加密、仅显后 4 位、SSRF 三层防线） |
| 效果审计 | 掌握度模拟研究门禁进 CI；元认知校准；增益基准对照（检索练习 g≈0.5-0.7） |

## 客户端矩阵

三端一比一对齐（服务端契约为唯一权威）：

| 端 | 目录 | 覆盖 |
|---|---|---|
| Web（PWA） | `apps/web` | 全功能 + 治理工作台 |
| Android | `apps/android` | 全功能（应用内更新检查） |
| HarmonyOS / 深开鸿 | `apps/harmony` | 六 Tab 全对齐 |

## 文档导航

| 文档 | 内容 |
|---|---|
| [README 本页](README.md) | 部署/回滚/发布门禁/运维 |
| [CHANGELOG](docs/CHANGELOG.md) | 版本演进 |
| [学习效果审计](docs/LEARNING_EFFECT_AUDIT.md) | 心理测量学证据 |
| [贡献指南](CONTRIBUTING.md) | 分支/CI 门/架构红线/证据文化 |
| [安全策略](SECURITY.md) | 安全设计基线 + 漏洞私密报告 |
| [隐私声明](PRIVACY.md) | 数据面清单（自托管=你是数据控制者） |
| [行为准则](CODE_OF_CONDUCT.md) | 社区公约 |
| [支持渠道](SUPPORT.md) | 按问题类型分流 |
| [第三方声明](NOTICE.md) | **许可证组合（含 AGPL 义务）** |

## 许可证

主体 **MIT**；`services/api` 因进程内链接 **PyMuPDF（AGPL-3.0）**
承担 AGPL-3.0 网络服务组合义务（向你服务的用户提供对应源码；本项目
仓库已完整开源满足该要求，声明意在告知下游部署者的义务）——细节与
完整第三方清单见 [NOTICE.md](NOTICE.md)。

学术引用请见 [CITATION.cff](CITATION.cff)（GitHub 会在此页右侧
渲染 "Cite this repository"）。

## 目录

```text
apps/web        Next.js Web App，保留 Grok 原型的界面风格
apps/android    Android 客户端（Kotlin/Compose）
apps/harmony    HarmonyOS/深开鸿客户端（ArkTS）
services/api    FastAPI Exam API 与领域状态机（AGPL 组合义务，见 NOTICE）
services/console 控制台服务
infra           Docker Compose 与部署环境
docs            工程决策、开发路线和迁移边界
docs/delivery   2026 定版调研、PRD、架构、开发计划和来源登记
```

---

以下为运维部署文档。

## 生产本地版（一条命令）

```bash
docker compose -f infra/docker-compose.yml --profile local up -d --build
```

等全部服务 healthy 后即可使用：API http://127.0.0.1:8000（/health、/docs）、Web http://127.0.0.1:3000。
基础服务（postgres/redis/minio/api/web）不挂 profile 恒启动；livekit（语音基础设施）
挂在 local/hybrid/cloud 三个命名 profile 下。

登录/注册由 API 提供（`POST /api/v1/auth/register` / `login`，compose 已注入 dev AUTH_SECRET）。
浏览器登录态走 HttpOnly cookie；CLI/API 客户端仍使用 Bearer token。生产部署覆盖
`AIOS_AUTH_SECRET`，HTTPS 反代同时设置 `AIOS_AUTH_COOKIE_SECURE=true`。

验证真实可用（全服务 healthy + 关键端点 + 认证 + 上传对象重启 API 后仍可读）：

```bash
bash infra/smoke_docker.sh
```

语音隐私路由按 profile 切换（`AIOS_VOICE_MODE` 插值注入 VOICE_MODE）：

```bash
# hybrid：ASR 本地（语音原文不出本机）+ TTS 云端（仅文本出站）
AIOS_VOICE_MODE=hybrid docker compose -f infra/docker-compose.yml --profile hybrid up -d
# cloud：语音云端处理（需 .env 提供云端凭据）
AIOS_VOICE_MODE=cloud docker compose -f infra/docker-compose.yml --profile cloud up -d
```

注意：hybrid/cloud 必须显式设置 `AIOS_VOICE_MODE`，未设置时 VOICE_MODE 回退 local
（服务照常启动但语音走本地，不会虚报云端能力；provider 视图会透出实际路由）。

## 版本与回滚（M7-06）

**版本真相源**：仓库根 `VERSION`（`web package.json` 与 `docs/CHANGELOG.md` 由测试守卫同步）。

```bash
cd services/api
python -m app.ops.cli version            # 版本 + git commit + alembic current/head
curl http://127.0.0.1:8000/api/v1/version
```

**数据库回滚**（默认 dry-run 不碰库，--yes 才执行）：

```bash
python -m app.ops.cli db-rollback --steps 1          # dry-run：打印计划
python -m app.ops.cli backup --out backup-dir/       # 回滚前先备份
python -m app.ops.cli db-rollback --steps 1 --yes    # 真正执行 alembic downgrade -1
```

**生产数据盘点与验收清理**（M10-03；inventory 只读；清理默认 dry-run，必须 `--yes`）：

```bash
python -m app.ops.cli data-inventory --db-url ...    # 只读：用户/试卷/资源/语音/草稿/审计风险盘点
python -m app.ops.cli acceptance-clean --db-url ...                # dry-run：按用户名前缀列出待删计划
python -m app.ops.cli acceptance-clean --db-url ... --yes          # 执行（learner 精确行 ID 单事务删除）
```

清理只按显式字面量前缀（默认 `smoke_` / `voice_smoke_`，拒绝 `*`/`%`）匹配 learner 账号；
admin 与普通用户、系统 seed 卷、无归属历史数据、append-only 审计不进入删除集；
对象存储只删「仅被待删行引用」的 key（共享 key 保留）。

**历史无归属试卷治理**（M10-04 第一切片；报告只读；迁移默认 dry-run，必须 `--yes`）：

```bash
python -m app.ops.cli legacy-paper-report --db-url ...                # 只读摘要（不含生产 ID）
python -m app.ops.cli legacy-paper-report --db-url ... --json         # 完整明细 JSON（stdout）
python -m app.ops.cli legacy-paper-report --db-url ... --output artifacts/legacy-report.json
python -m app.ops.cli legacy-paper-migrate keep-public --db-url ... --paper-id pap_xxx            # dry-run 计划
python -m app.ops.cli legacy-paper-migrate assign-owner --db-url ... --to <用户名或ID> --paper-id pap_xxx --yes
python -m app.ops.cli legacy-paper-migrate export-delete --db-url ... --paper-id pap_xxx --export artifacts/legacy-export.jsonl --yes
```

报告范围是 `owner_id IS NULL` 且非 seed 的历史公共卷；每卷给出题量/总分/是否被历史
考试引用/引用次数/最近引用时间与建议路径（keep_public/assign_owner/export_review）。
papers 表没有时间戳列，创建/更新时间如实为 null，时间证据以考试引用时间派生。
迁移只接受精确 paper ID（`--paper-id` 可重复或 `--ids-file`，拒绝 `*`/`%`），未知 ID
整体拒绝；assign-owner 只迁报告确认的行，事务内先锁定目标用户再复核行数与行状态，
不符即回滚；export-delete 排他创建导出档案（目标已存在，含 dangling symlink，一律
拒绝覆盖、不动 DB），回读做完整归档校验（与导出前内存快照逐字段确定性全等、paper
ID 精确集合、无缺行/重复/错行，IO 失败稳定退出码 1 不删库），删除事务内再次证明
即将删除的题目与已验证档案完全一致（同数量换内容也拒绝），被历史考试引用的卷一律
拒绝删除（人工处理，不级联删考试）；keep-public 在审计事务内复核行事实后才写决策，
不改试卷。报告/导出文件含生产 ID，只能写入 gitignore 的 `artifacts/`、`temp/`
目录（其他路径退出码 2）。

**应用回滚**：compose 镜像锚点 API/Web 独立（M14-09）——api 读 `AIOS_IMAGE_TAG`、
web 读 `AIOS_WEB_IMAGE_TAG`（各自默认 `local`，互不跟随）；发布时固化 tag，
回滚即旧 tag 重启（同 tag 发布/回滚 = 显式同时设置两个变量）：

```bash
# 发布：build 并固化版本 tag
docker compose -f infra/docker-compose.yml build
docker tag aios/api:local aios/api:v0.1.0
docker tag aios/web:local aios/web:v0.1.0
# 回滚：旧 tag + --no-build 重启（数据库先按上面 db-rollback/backup 流程处理）
AIOS_IMAGE_TAG=v0.1.0 AIOS_WEB_IMAGE_TAG=v0.1.0 docker compose -f infra/docker-compose.yml up -d --no-build
```

## 发布门禁 release-check（M7-05 / M11-03）

发布前九字面门禁的可执行汇总清单（lint / typecheck / test / build / E2E /
migration / backup / voice / license），命令与 CI 同构：

```bash
cd services/api
python -m app.ops.cli release-check --api-base http://127.0.0.1:8000   # 完整门禁（含 live 三项）
python -m app.ops.cli release-check --local-only                       # 只跑本地七项（不依赖运行中服务）
# M11-03 机器可读证据导出（可同用）：
python -m app.ops.cli release-check --local-only --json                # stdout 输出纯 JSON（可管道给 jq）
python -m app.ops.cli release-check --local-only --output artifacts/release-check.json
```

JSON 证据契约兼容 release-readiness / cutover-rehearsal（同时含 `gate` 与
`step` 自声明、`all_green` / `total` / `passed` / `failed_ids` /
`not_executed_ids` / `execution_scope` / `checks`），可直接作为
`release-check.json` 证据文件。诚实语义：`--local-only` 下 e2e/voice/license
三项如实 `not_executed`、`all_green=false`、`total` 覆盖本地 7 + live 3、
`passed` 只统计真实 pass——**local-only 证据只能作为本地过程证据，不能替代
完整 release-check / live 门禁；full 模式未执行不得记 pass**。CLI 退出码按
已执行门禁判定（local-only 本地七项全过=0），导出的证据不因此伪装全绿。
`--output` 只允许 gitignore 的 `artifacts/`、`temp/` 目录（其他路径 exit 2
且不执行门禁），原子落盘（同目录临时文件 + rename，失败保留旧报告、symlink
拒绝、无 `.tmp` 残留，写入失败 exit 2 且不打印门禁结论）。

## 备份恢复演练证据 backup-restore-evidence（M11-04）

为 release-readiness / cutover-rehearsal 的 `backup-restore` 门/步生成机器可读
演练证据（`backup-restore.json`（工具产物，不入库），同时自声明 `gate` 与 `step`，可直接作为两
侧证据文件）：对隔离恢复库执行 `alembic upgrade head` → 完整恢复（manifest
完整性校验先行，hash 不符拒绝恢复）→ 只读全量导出与备份 `database.json`（工具产物，不入库）
逻辑数据全等比对 + 回灌行数对账 manifest 计数总和——全部一致才
`verified=true`。

```bash
cd services/api
python -m app.ops.cli backup-restore-evidence \
    --backup-dir ../../temp/backup-2026-09-05 \
    --restore-db-url "postgresql+asyncpg://aios:<密码>@127.0.0.1:5433/ai_learning_os_drill" \
    --output ../../temp/backup-restore.json   # 可加 --json：stdout 纯 JSON
```

前置条件：备份已生成（`python -m app.ops.cli backup`，备份目录含
`manifest.json`（工具产物，不入库）/`database.json`）（工具产物，不入库）；restore 库是**已存在的隔离库**——URL 只允许
`ai_learning_os_test` / `ai_learning_os_drill` 及其下划线前缀变体（主库
`ai_learning_os`、维护库 `postgres`、缺库名、非 PG 一律在连接前拒绝）；工具
会升级目标 schema 并**覆盖恢复**该隔离库（它应是专用演练库，不是任何源库）。

安全边界：不读取/不修改备份源库、不写生产、备份目录字节保持不变；输出必须
位于 gitignore 的 `artifacts/`、`temp/` 且**不得写入备份目录内或等于备份
目录**（备份目录的精确文件集是 manifest 完整性校验面）；证据零敏感（无 DB
URL/凭据/备份内容/表名/业务 ID），`manifest_sha256` 绑定备份 manifest 文件
字节。退出码：`verified=true`=0 / `verified=false`（数据或行数不一致，证据
如实落盘、不伪装 pass）=1 / 输入或执行错误=2（不迁移、不恢复、不写输出）。

测试覆盖：`test_backup_restore_evidence.py` 第 9 节复用 `test_backup_drill`
的 `AIOS_PG_TEST_URL` 安全门控基础，但额外要求源库（业务造数 + `run_backup`
的对象）固定为隔离库 `ai_learning_os_test`；满足时在独立 `ai_learning_os_drill`
库（DROP+CREATE、用后即删、不碰源库）真实执行 alembic 迁移 + 恢复 + 只读
导出全等对账 + 证据导出。env 未设置，或指向 `ai_learning_os_drill` 等其他
白名单隔离库名（含前缀变体）时，本测试在建立任何连接前 skip——避免把
正在使用的源库当 drill 目标 DROP+CREATE；CI 的 API job（postgres service，
该 env 已指向 `ai_learning_os_test`）自动覆盖该路径。这只证明演练工具链
端到端可用，**不等于生产备份已演练**。

详见 docs/DEVELOPMENT.md「备份恢复演练证据导出（M11-04）」。

## 本地 Release Candidate 包（M10-17）

在干净 worktree 上打一个**本地** RC 包（镜像归档 + manifest + 校验和），一条命令：

```bash
# 前置：VERSION 已是目标版本、git worktree 干净（脚本会逐一 fail-closed 校验）
bash infra/build_release_candidate.sh --tag v0.1.0 --output-dir artifacts/rc-v0.1.0
```

脚本自动完成：tag/VERSION 逐字一致校验 → 记录干净 worktree 的完整 commit SHA →
同源构建 `aios/api:<tag>`、`aios/web:<tag>` → `AIOS_IMAGE_TAG=<tag>` +
`AIOS_WEB_IMAGE_TAG=<tag>`（同 tag 显式双变量，M14-09）+ `--no-build`
起 compose local profile 并跑 `infra/smoke_docker.sh`（结束/失败都
`down --remove-orphans`，绝不带 `-v` 删卷）→ `docker save` 两个独立归档 → 原子写
`release-manifest.json`（工具产物，不入库） + `SHA256SUMS` → 最后独立 verify。

对既有包做独立校验（不加载 Docker 镜像，只重算文件哈希）：

```bash
cd services/api
python -m app.ops.cli release-candidate verify --package-dir ../artifacts/rc-v0.1.0 \
    --version-file ../VERSION      # 退出码 0=通过 / 1=校验失败 / 2=输入问题
```

GitHub Actions 侧是手动 workflow：Actions →「Release Candidate (manual only)」→
Run workflow（tag 留空则取 VERSION）——仅 `workflow_dispatch` 触发（push/PR/schedule
永不触发），产物作为 workflow artifact 上传（保留 14 天）。

**边界**：产出是**本地** Release Candidate，不是 production readiness 声明，不授权
部署；不打 git 标签、不发 GitHub Release、不推镜像到任何 registry、不碰生产
DB/服务/主机。详见 docs/DEVELOPMENT.md「本地 Release Candidate 包（M10-17）」。

## 本地启动

```powershell
cd "D:\AI Learning OS\ai-learning-os"
copy .env.example .env
npm install

docker compose -f infra/docker-compose.yml up -d postgres

python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r services\api\requirements.txt -r services\api\requirements-dev.txt
uvicorn app.main:app --app-dir services/api --reload

npm run dev
```

API 启动时读取 `.env` 的 `DATABASE_URL`：已配置则自动执行 Alembic migration 并使用 PostgreSQL
仓储；未配置时回退内存仓储（仅用于契约调试）。数据随 Docker 卷持久化。

默认地址：

- Web: http://localhost:3000
- API: http://127.0.0.1:8000/docs

## 可选：LLM 主观题判分

`RUBRIC_JUDGE=llm` + `LLM_ENDPOINT/LLM_API_KEY/LLM_MODEL`（OpenAI 兼容，key 放 .env）
启用模型判分；模型不可用时 essay 自动进复核（fail-closed），默认 `keyword` 确定性判分。
详见 docs/DEVELOPMENT.md「LLM 接入」。

## 当前架构边界

- 考试开始和结束时间由 API 服务器写入，客户端只根据 `server_end_at` 显示倒计时。
- 正确答案、解析和评分规则只存在于 API 侧，交卷后才返回。
- 答案以事件序号写入仓储接口，重复事件幂等处理。
- 当前仓储已提供 PostgreSQL（SQLAlchemy async + Alembic）实现；无 `DATABASE_URL` 时回退内存实现。
- 语音先保留浏览器本地听写/朗读能力，LiveKit 与 FunASR/CosyVoice adapter 是后续里程碑。
