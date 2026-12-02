# 2026-12-02 独立复核审计记录（Independent Verification）

> 审计对象：`main@181a95e2`（v0.5.2，2026-10-31 发版；此后一个月无提交）。
> 审计者：独立审计会话（与开发代理不同会话、不同模型/工具链）。**审计者仍是 AI**——
> 因此本记录把「由第三方原始记录证实」（GitHub Actions 日志、GitHub API、库自身行为）
> 与「由本会话工具复现」分开标注，凡两者都做不到的一律写「未执行」。
> 方法依据：ISO 19011:2018 cl.4（独立性；"Audit evidence should be verifiable"）；
> ACM Artifact Review and Badging v1.1（"An experimental result is not fully established
> unless it can be independently reproduced"）；Inozemtseva & Holmes（ICSE 2014）与
> Just et al.（FSE 2014）（覆盖 ≠ 测试检测力）。
>
> 状态语义：**已独立验证** / **已修复并验证** / **已验证·未执行修复**（需维护者决策）/
> **未执行**（写明原因）/ **建议**。
>
> **同日续篇**：迭代 1 经 PR #513 合并进 main（`2858074a`）；迭代 2 的检测力 / 科学主张 / 证据可核
> 续篇与落地经过见 §11。§7、§8 中已处理的条目注明「见 §11」。

## 0. 基线、范围与任务改写

- 基线：commit `181a95e2`；GitHub CI run 41132055938（2026-10-30T21:34Z，5/5 success）；
  本机独立 worktree（main 的工作树零改动）。
- 计划语料：`docs/ROADMAP.md`（顶层 95 勾 / 5 未勾）、三份 LEARNING_* 证据文档、
  `docs/audit/` 两份既有基线。既有审计（10-22 / 10-23 / 10-24）署名均为开发智能体；
  1313 个提交中 653 个带 AI 协作署名——「自己写代码、自己出证据、自己审计」是事实。
- 原任务「继续全面审核所有计划的实现」改写为：**不扩大覆盖面**（不逐条重审约 300 条
  M14 运维条目、不加功能），只沿「主张 → 证据 → 第三方可复现」对承重主张做五条轨道：
  A 可复现、B 可核、C 检测力、D 科学主张、E 漂移。M14 条目按 ISO 19011 的风险导向
  抽样处理，未逐条重审（见 §7）。

## 1. 结论摘要

**站得住的**（已独立验证）：main HEAD 的五项 CI 在第三方通过；测试历史无作弊痕迹
（§4.4）；Murray 2025 的间隔效应 g = 0.28 引用准确。

**被推翻或需更正的**（已验证）：「假阳性 0.000 被客观验证」是模拟器构造产物；
「AUC 0.913」是单 seed 上沿点估计；FSRS「答对 1→2 天」无法由代码复现；证据表引用的
生产截图只存在于开发机；「g ≈ 0.5–0.7（Adesope 2017）」无法从一手来源核到。

**今天就会坏的**（已修复并验证）：一个随日历失效的测试自 2026-12-01 20:00（北京时间）
起让任何新 CI 运行变红，包括待合并的安全补丁 PR。

**检测力差距**（已修复并验证）：学习引擎核心域模块的专属测试变异分数 0.715 → 0.819；
三个模块补边界测试后剩余存活变异体全部为等价变异。

## 2. 轨道 A｜可复现

| 结论 | 状态 | 证据 |
|---|---|---|
| HEAD 本机全量门禁不是绿：ruff 通过，pytest `1 failed, 6623 passed, 36 skipped`（464 s） | 已独立验证 | 本机干净 worktree，2026-12-02 07:34–07:42 |
| 失败项 `services/api/tests/test_public_edge_preflight.py::test_tls_probe_formats_real_cert_dn_without_network`：证书 notAfter 硬编码为 2027-09-28，用真实时钟断言剩余 `> 300` 天 | 已独立验证 | 红色对照：暂存改动后原测试当天失败 |
| 自 2026-12-01 12:00Z 起任何 CI 运行都会红；最后一次有记录的绿色是 dependabot PR #512 的运行（2026-12-01T09:03Z） | 已独立验证（推断自上一行 + Actions 时间戳） | `gh run list` |
| 修复：`tools/ops/public_edge_preflight.py::tls_probe` 增加仅限关键字的 `now` 参数（生产调用方不变）；测试注入固定时钟并断言精确值 365 与到期边界（前 1 秒 = 0、到期 = 0、过期 1 秒 = −1） | 已修复并验证 | 该文件 109 passed；ruff 通过 |
| 本机 36 skipped 对 CI 10 skipped：差额 26 项是真实 PostgreSQL 门控测试，CI 以隔离库运行 | 已独立验证 | `docs/AGENTS.md` 说明 + CI 配置 |

## 3. 轨道 B｜证据可核

工具：`services/api/scripts/check_evidence_pointers.py`（指针解析规则显式化 + 机检）与
门禁 `services/api/tests/test_evidence_pointers_resolve.py`。

| 结论 | 状态 | 证据 |
|---|---|---|
| HEAD 上 5 份证据文档 54 个路径/测试名指针中 7 个不可解析：3 个同名歧义（course_workflow.py 有路由/域层两份；student_state.py 有域层/仓储两份）、4 个悬空（1 个生产 env 文件 + 3 张截图） | 已独立验证 | 门禁在未改文档时为红 |
| `artifacts/`（不入库）整个目录被 .gitignore 排除，入库文件数为 0——证据表里所有「生产浏览器 E2E 截图」只存在于开发机；其中 `artifacts/qa/m17_03_review_item.png`（不入库）在开发机上也不存在 | 已独立验证 | `git ls-files artifacts` 为空；本机查找 |
| 修复：歧义路径补全为仓库根相对路径；本机证据在原位标注「不入库」；缺失截图改为「未留存」并指向同格的契约测试 | 已修复并验证 | 门禁转绿（本文件落地后） |
| 门禁只覆盖证据文档 + `docs/audit/`；更大的文档悬空率作为发现报告、未修 | 已验证·未执行修复 | 下表 |

更大文档的指针解析（HEAD，未纳入门禁）：

| 文档 | 指针 | 可解析 | 已声明本机 | 悬空 | 裸文件名未入库（多为工具生成产物） | 同名歧义 |
|---|---|---|---|---|---|---|
| `docs/ROADMAP.md` | 589 | 459 | 13 | 79 | 35 | 3 |
| `docs/PROJECT_STATUS.md` | 1273 | 992 | 13 | 181 | 72 | 15 |
| `docs/DEVELOPMENT.md` | 278 | 211 | 7 | 16 | 38 | 6 |
| `README.md` | 13 | 7 | 0 | 0 | 6 | 0 |

ROADMAP 的 79 个悬空：45 条指向 `.verify/…/`（本机目录，不入库）但所在行没有声明；
23 条是 `docs/…`（省略了 evidence 一层的简写）；其余为 infra/evidence/artifacts 路径。

| 结论 | 状态 | 证据 |
|---|---|---|
| 黄金集标注写「答案人工核验」，但没有标注人、日期、方法或复核一致性记录 | 已独立验证 | `services/api/eval/golden_sql_foundation.json` 的 note 字段；git 历史为代理 PR |
| `services/api/eval/attempts_sample.csv` 入库于公开仓库，含 6 个生产账号的 99 条作答与账号标识 | 已验证·未执行修复 | 文件本身；标识为 32 位十六进制 |

## 4. 轨道 C｜检测力

### 4.1 变异分数（专属单元测试，变异探针 `services/api/scripts/mutation_probe.py`）

探针四道自检：覆盖目录导入生效、阳性对照被判杀、基线为绿、存活者串行复核。

| 模块 | 变异体 | 修复前 | 修复后 | 剩余存活者 |
|---|---|---|---|---|
| mastery | 83 | 0.735 | **0.928** | 6（全部等价：L68 死分支 ×5、索引不可能相等的边界 ×1） |
| sprint_state | 66 | 0.742 | **1.000** | 0 |
| assessment_blueprint | 46 | 0.609 | **0.913** | 4（全部等价：截齐逻辑的防御性冗余） |
| review_schedule | 91 | 0.769 | 0.769 | 21（未分诊） |
| practice_loop | 84 | 0.679 | 0.679 | 27（未分诊） |
| concept_dag | 82 | 0.707 | 0.707 | 24（未分诊） |
| 合计 | 452 | 0.715 | **0.819** | 102 → 59 |

状态：三个分诊模块的分数提升**已修复并验证**（三个测试文件 26 → 48 个用例：新增 22 个，
含 1 个 strict xfail，全部通过）；三个未分诊模块**未执行**（范围取舍——深于广）。

### 4.2 分诊中确认的形态

- **行覆盖 100% ≠ 能抓错**：`assessment_blueprint` 与 `review_schedule` 的语句行覆盖均为
  100%，变异分数为 0.609 / 0.769（覆盖用标准库 tracer 单独测量：mastery 96.6%、
  sprint_state 91.1%、practice_loop 97.4%、concept_dag 75.4%）。
- **测试存在，但只在「变异前后结果相同」的区域断言**：
  - `services/api/tests/test_sprint_state.py::test_advance_rejects_unknown_phase` 用
    `pytest.raises(IllegalSprintTransition)` 断言，而「未知目标阶段」与「非法转换」抛同一个
    异常类——删掉未知目标的防御分支照样通过；
  - 同文件的窗口判定只探测接近到期的时间点，把 `now - started_at` 改成 `+` 结果不变；
    `SprintWindow.is_expired`（48 小时预算）在单元层此前没有可区分的断言。
- 最弱的算子族是边界比较符（ROR-boundary）与阈值常量（CR）。

### 4.3 边界测试顺带发现的真实缺陷（已验证·未执行修复）

`CandidateItem.question_type` 缺省为 `"single"`，而 `is_objective_type("single")` 为 False：
缺省构造的候选题被 `build_blueprint` 静默丢弃（0 个 plan、无 gaps）。生产路径显式传题型，
缺省值不会触发；但题型恰为 single / multiple 的题会被排除且**不计入 gaps**——与模块
「缺口如实报告」的承诺不一致。修复涉及产品语义（给 `normalize_type` 加别名会改变判分
行为），本次以 strict xfail 记录在
`services/api/tests/test_assessment_blueprint.py::test_default_constructed_candidate_can_enter_a_blueprint`。

### 4.4 测试弱化审计（git 历史，已独立验证）

无条件 `pytest.mark.skip` 在全部采样提交为 0；xfail 为 0；测试函数 +6174 / −56（删除占
0.9%）；仅改测试文件的提交 19 / 821（2.3%），其中 7 条是钉版/时钟/编码维护；仓库内无
`--no-verify`、`SkipTest(`、`assert True` 式空断言；平均每个测试 3.64 条断言。
**结论：没有「改测试让它过」的痕迹；差距在断言没打到边界。**

### 4.5 棘轮门禁

`services/api/tests/test_mutation_ratchet.py`：算子单元测试恒跑；探针本体在
`AIOS_MUTATION_RATCHET=1` 时运行（本机 121 s 通过），下限登记在文件内。
`.github/workflows/ci.yml` 新增并行 job `mutation-ratchet`（非必过检查）。状态：本地已验证；
**远端未验证**（本分支未推送）。

## 5. 轨道 D｜科学主张

重算脚本 `services/api/scripts/learning_effect_robustness.py`（每组 300 seeds；网格 144 点 ×
40 seeds），门禁 `services/api/tests/test_learning_effect_robustness.py`（与既有审计门禁合跑：
10 passed + 2 xfailed strict）。重实现与原脚本在审计 seed 下逐值对拍一致。

| 主张（原文档） | 重算结果 | 状态 |
|---|---|---|
| 假阳性 0.000，「宁缺勿滥被客观验证」 | 原设计只给真掌握者延迟证据且强制答对——恒等式。公平设计（机会均等、正确性由 θ 抽样）：假阳性率 **0.216 [0.170, 0.258]**（P=0.6）～ **0.359 [0.315, 0.415]**（P=1.0）；「学习中」学习者 45.7% 被判 mastered | 已验证；文档已更正 |
| AUC 0.913 / 敏感度 0.64，「分类学品质达标」 | 300 seeds：AUC 0.894 [0.867, 0.917]（min 0.855）；平衡正确率 0.800 [0.753, 0.842]；敏感度 0.599 [0.506, 0.683]。原值位于 97.5 分位附近 | 已验证；文档已更正 |
| （未声明）阈值对参数稳健 | θ × 延迟概率网格：3/144 个格点 min AUC < 0.7（掌握 θ=0.70 且学习中 θ ≥ 0.65，最差 0.667） | 已验证 |
| （隐含）规则链优于简单规则 | 平凡基线「只数答对条数」的 AUC **0.918 [0.889, 0.942]**，高于规则链在公平设计下的 0.756–0.789 | 已验证 |
| 「测试效应 g ≈ 0.5–0.7，Adesope 2017」 | 精确数值未能从一手来源核到（付费墙）。可核数值：Rowland 2014 g = 0.50 [0.42, 0.58]；Yang 2021 g = 0.499；Murray 2025 数学：间隔 g = 0.28、**测试 vs 重学 g = 0.18 且 95% CI 跨零**（试点学科为 SQL/Python/离散数学，领域匹配的是后者） | 已验证；脚本与文档已更正 |
| 「答对间隔 1→2 天滚动」 | 用实际安装的 py-fsrs 6.3.2 实测：Good×6 为 1d → 6d → 31d → 105d → 331d → 983d（单次）；且 `Scheduler()` 默认 `enable_fuzzing=True`、封装未关闭——同一序列 8 次运行得到 8 组结果（第二次复习 5–10 天）。**排期不可复现**，与模块 docstring「复习数据可重算」相抵触 | 已验证；文档已标注 |
| （隐含）信心 = FSRS 评分 | 封装把信心映射成 Again/Hard/Good/Easy；py-fsrs README 的评分语义是回忆困难度，默认参数拟合于 MaiMemo 语言学习日志（KDD 2022）与约 1 万名 Anki 用户（约 7.27 亿条复习）；官方基准里 FSRS-6 默认参数 LogLoss 0.3620 明显差于逐用户优化 0.3460。信心满格 → Easy → 23,817 天 | 已验证（库实测 + 一手来源） |

两条「想要成立」的性质（公平设计假阳性 ≤ 5%、规则链排序不劣于平凡基线）以 strict xfail
记录；阈值未事后移动。**规则链重校准与 FSRS 配置属产品决策：已验证·未执行修复。**

## 6. 轨道 E｜漂移

| 结论 | 状态 | 证据 |
|---|---|---|
| 开放 Dependabot 告警 15 个：1 高危（hydra-core < 1.3.8，2026-11-02 开启，一个月未合）+ 14 中危（next 16.4.1 的 7 个 CVE × 2 个清单）。发版说明曾写「告警清零」 | 已独立验证 | GitHub Dependabot API |
| 开放 Dependabot PR 19 个，14 个检查失败 | 已独立验证 | `gh pr list` |
| PR #509（高危补丁）失败根因：`services/api/tests/test_voice_local_scripts.py::test_runtime_requirements_contract` 硬钉 `hydra-core==1.3.7`（"1 failed, 6649 passed"）。测试里共 17 处 `包==版本` 字面量，全在该文件——每次安全升级都要手改钉子（提交历史已见「第八次显式更新」） | 已独立验证 | Actions 原始日志 |
| PR #510（apps/web 的 next）失败根因：lockfile 不同步（"Missing: next@16.4.5 from lock file"）；PR #511（根）5/5 通过 | 已独立验证 | Actions 原始日志 |
| CodeQL 代码扫描未启用；dependabot 安全更新、密钥扫描 + 推送保护已启用；分支保护 5 项必过检查、严格模式、未要求评审 | 已独立验证 | GitHub API |
| OpenSSF Scorecard | 未执行 | API 自本网络不可达（超时） |
| 三端（web / android / harmony）均无对 AI 生成内容的显式标识；《人工智能生成合成内容标识办法》第 3/4 条要求向公众提供的生成文本带可感知的显式标识（2025-09-01 施行，配套强制国标 GB 45438-2025） | 已独立验证（代码 grep）；法条经检索代理对照 cac.gov.cn 原文 | `apps/` 全量检索 |
| 应用代码与文档中无 ICP / App / 教育移动应用备案号；无监护人同意相关文案。是否适用取决于运营主体、托管地与用户年龄——仓库内无证据 | 已验证·未执行修复 | 全仓检索；`docs/PUBLIC_EDGE_DEPLOYMENT.md` 仅把 ICP 作为部署区域决策讨论 |
| 修复：未升级任何依赖版本、未改钉子 | 未执行 | 语音运行时依赖需在真实运行时验证，本会话无法执行 |
| CI release-tools job 有一个字节编译步骤指向 HEAD 上不存在的目录（tools/ops 下的 public_edge_stability_probe）——空操作步骤 | 已独立验证 | 本机 compileall 输出 "Can't list"；其余范围 1386 passed / 5 skipped |

## 7. 明确未做的事与原因

- 未逐条重审 M14 约 300 条运维条目（风险导向取舍；其证据多在 `.verify/`（不入库））。
- 未在本机运行 web / android / harmony 门禁：本次未改这些端的代码；由 PR 的远端 CI 验证（见 §11）。
- 迭代 1 未分诊 review_schedule / practice_loop / concept_dag 的 72 个存活变异体——迭代 2 已完成（见 §11）。
- 未运行 OpenSSF Scorecard、未启用 CodeQL（需仓库管理员操作）。
- 未验证任何依赖升级在真实语音运行时上的表现。
- 迭代 1 未提交、未推送、未合并；经维护者指示「继续推进所有计划」后于迭代 2 落地（见 §11）。

## 8. 待维护者决策（按风险排序）

1. ~~**今天的 CI 是红的**~~——已处理：PR #513 合并进 main（见 §11.1）。
2. **安全债**：合并 PR #511（关闭 7 个 next CVE）；PR #509 已同步钉子并通过 CI，合并前仍需
   一次语音运行时冒烟；评估把 17 处硬钉改为范围约束（进展见 §11.2）。
3. **掌握度规则链**：公平设计下对「学习中」学习者的假阳性约 46%。重校准阈值前先用
   `services/api/scripts/learning_effect_robustness.py` 做参数扫描，并让两条 strict xfail 转绿。
4. **FSRS 配置**：是否关闭 fuzz（或落库扰动种子）以兑现「可重算」；是否设最大间隔上限；
   信心→评分的映射是否保留；是否用本产品数据重拟合参数。
5. **证据入库**：生产截图/录屏要么入库（放 `docs/evidence/`）要么在证据表降级为
   「本机证据」（已在证据表与本记录中标注，入库仍待决策）；~~补齐 ROADMAP / PROJECT_STATUS
   的 260 个悬空指针~~——迭代 2 已清零并纳入门禁（见 §11.4）。
6. **合规**：AI 生成内容显式标识 + 隐式元数据；备案事项核实；不满 14 周岁用户的监护人同意。
7. **真实学习者**：预注册的对照试点（假设、主结局、样本量由功效分析给出）——这是把
   「学习效果」从管线健全性变成效果证据的唯一途径。
8. 是否把 `mutation-ratchet` 列入必过检查；是否启用 CodeQL 默认配置。
9. `CandidateItem` 缺省题型与「非客观题不计入 gaps」的处理。

## 9. 变更清单（本分支，均未提交）

新增：`services/api/scripts/check_evidence_pointers.py`、
`services/api/scripts/learning_effect_robustness.py`、`services/api/scripts/mutation_probe.py`、
`services/api/tests/test_evidence_pointers_resolve.py`、
`services/api/tests/test_learning_effect_robustness.py`、
`services/api/tests/test_mutation_ratchet.py`、本文件。
修改：`tools/ops/public_edge_preflight.py`、`services/api/scripts/learning_effect_audit.py`、
4 个测试文件（边界用例 + 时钟注入）、3 份证据文档 + `docs/audit/2026-10-baseline.md`、
`.github/workflows/ci.yml`，以及工作流契约
`services/api/tests/test_workflow_actions_runtime.py`（新增 job 后同步 action 计数与 job 集合）。

全量门禁（本分支，与 CI 同命令：`ruff check services/api` +
`DATABASE_URL=""` 下 `python -m pytest services/api`）：

- 第一次全量：**2 failed** / 6657 passed / 37 skipped / 3 xfailed——两条失败是工作流契约
  （action 出现次数、job 集合）对新增 job 的显式拦截；契约同步后该文件 17 passed。
  记录在此是为了说明：本分支的 CI 改动同样要过仓库自己的契约门禁，没有例外。
- 第二次全量（契约同步后，2026-12-02 08:35–08:42）：ruff 通过；pytest **6659 passed /
  37 skipped / 3 xfailed，0 failed**（408 s）。对照 HEAD 基线 `1 failed / 6623 passed /
  36 skipped`：新增 35 passed、3 xfailed（strict）、1 skipped（棘轮探针，仅专用 job 运行）。

## 10. 一手来源

- ISO 19011:2018 cl.4（独立性；证据可验证；抽样）— ISO 预览 PDF，经检索代理核对原文。
- IEEE Std 1012-2016 Annex C（内部 V&V 的独立性限制）。
- ACM, Artifact Review and Badging v1.1（2020-08-24）— 本会话直接打开 acm.org 原文。
- Inozemtseva & Holmes, ICSE 2014；Just et al., FSE 2014；Petrović & Ivanković, ICSE-SEIP 2018。
- Baker et al., arXiv:2503.11926（代理改写测试等奖励黑客行为）；OpenAI SWE-bench Verified。
- Murray, Horner & Göbel (2025), *Educational Psychology Review* 37:75, DOI 10.1007/s10648-025-10035-1
  — 本会话直接打开 Springer 原文摘要。
- Rowland (2014), *Psychological Bulletin* 140:1432；Yang et al. (2021), *Psychological Bulletin* 147:399。
- Ye, Su & Cao (2022), KDD, DOI 10.1145/3534678.3539081；py-fsrs README；Anki 手册；
  open-spaced-repetition/srs-benchmark。
- 《人工智能生成合成内容标识办法》、《教育移动应用备案管理办法》（教技厅〔2019〕3 号）、
  工信部信管〔2023〕105 号、《常见类型移动互联网应用程序必要个人信息范围规定》—
  经检索代理对照官方站点原文；Google Play / Android / 华为开发者页面本网络不可达，未逐字核对。

## 11. 迭代 2（同日续篇）

维护者指示「继续推进所有计划」后执行。原则不变：只落地根因在仓库内且可验证的改动；
产品语义、合规功能与仓库安全设置类事项仍留给维护者（见 §8）。

### 11.1 落地（PR #513，已合并进 main `2858074a`）

- 远端 CI 第一次运行：API job 52 秒失败——**Linux 上 ruff 对 3 个新建脚本报 EXE001
  （有 shebang 但文件不可执行）**。Windows 不跟踪文件模式，本机 lint 看不到；对照仓库既有脚本
  （100755）以 `git update-index --chmod=+x` 补齐后第二次运行 6/6 全绿。这是「本机绿 ≠ CI 绿」
  的实例，与迭代 1 的「CI 绿 ≠ 本机绿」互为镜像——两个方向的复现都是必要的。
- 新增的 `mutation-ratchet` job 首次远端运行通过（4 分 20 秒）。

### 11.2 安全债（已独立验证：Actions 原始运行）

- PR #511（next 16.4.1 → 16.4.5）：同步 main 后 6/6 全绿，**已合并**（main `4c873239`）。
- PR #509（hydra-core 1.3.7 → 1.3.8，高危）：钉子同步提交使契约测试由红转绿（1 failed → 1 passed），
  再次同步 main 后 6/6 全绿，**已合并**（main `71550fd8`）。**语音运行时真实冒烟未执行**——合并只改变
  下一次 bootstrap 安装的版本，不影响正在运行的语音栈；重新 bootstrap 前须由运维验证。
- 安全债的漂移仍在继续：合并期间 Dependabot 新发布 3 个 npm 传递依赖告警（cross-spawn 严重、
  minimatch 中危 ×2，均在 `package-lock.json`）——「一次清零」不等于持续安全，依赖更新需要常态化机制。

### 11.3 检测力续篇（已修复并验证；分诊由三个子代理并行完成，本会话重跑探针/测试/lint 复核）

| 模块 | 迭代 1 | 迭代 2 | 剩余存活者（全部等价） | 新增用例 |
|---|---|---|---|---|
| review_schedule | 0.769 | **0.967** | 3（缺省值殊途同归、不可达兜底） | 9 |
| practice_loop | 0.679 | **0.917** | 7（不可达防御分支，其一标注 pragma: no cover） | 8 |
| concept_dag | 0.707 | **1.000** | 0 | 8 |
| 六模块合计 | 0.819 | **0.956**（432/452） | 20 | +25 |

- 棘轮下限同步上调：review_schedule 0.94、practice_loop 0.89、concept_dag 0.98。
- 分诊中确认的形态：concept_dag 的域层校验（难度闭区间 1–5、空节点集、悬空父节点、自环、
  精确报错文案）此前只经 pydantic 层间接覆盖；practice_loop 的非法步骤校验只对「最后一步」生效。
- 待产品确认的一处文档/行为不一致（未改）：practice_loop 的交错排队把易混淆邻居移到**队尾**，
  docstring 却写「优先易混淆对相邻」——三个及以上就绪概念时会把无关概念插在二者之间。
- 缺陷修复：`CandidateItem` 缺省题型由 `single`（不在客观题白名单）改为 `mcq`，迭代 1 的 strict xfail
  转为正常通过测试。生产路径显式传题型，缺省值不参与生产判定。「非客观题不计入 gaps」未改（涉及 API 输出）。

### 11.4 证据可核续篇（已修复并验证）

| 文档 | 修复前不可解析（最终规则口径） | 迭代 2 |
|---|---|---|
| `docs/ROADMAP.md` | 69 | 0（567 个指针） |
| `docs/PROJECT_STATUS.md` | 174 | 0（1229 个指针） |
| `docs/DEVELOPMENT.md` | 53 | 0（276 个指针） |
| `README.md` | 5 | 0（13 个指针） |

（迭代 1 报告的 125 / 250 / 60 / 12 含后来判定为检查器误报的分支名与扩展名列表；上表用最终规则
对原始文档重测，前后同口径。）

- 处置：本机证据原位标注「（本机证据，不入库）」155 处；工具生成产物标注 98 处；
  `docs/…` 证据目录简写补全 15 处；同名歧义按上下文补全路径 19 处。
- 检查器修正的误报（改规则不改文档）：git 分支名（「分支 `docs/…`」及续行上下文）、扩展名列表
  （`.cer/.p7b/.p12`）、外部模型仓库路径；行内写明 gitignored 的视为已声明。
- 检查器自身的一个漏洞被单元测试拦下：声明原本按整行判断，超长行里一处声明会给同行其他指针
  「背书」——改为只认指针之后的括注或紧邻其前的引导词。
- 门禁范围由 3 份证据文档扩到 10 份（含 `docs/audit/` 全部记录）。

### 11.5 科学主张续篇（已独立验证：本机实测；只分析不改语义）

掌握度判定规则参数扫描（`services/api/scripts/mastery_rule_sweep.py`，公平设计，200 seeds × 400 学习者；
生成器与稳健性模拟器 30 个 seed 对拍一致）。目标：假阳性 ≤ 5%。

| 规则 | P(延迟)=0.6 敏感度 | 假阳性率 | P(延迟)=1.0 敏感度 | 假阳性率 |
|---|---|---|---|---|
| V0 现行 | 0.541 | 0.213 | 0.897 | 0.355 |
| V1 现行 + 独立正确率 ≥ 0.80 | 0.479 | 0.028 | 0.792 | 0.048 |
| V1 现行 + 独立正确率 ≥ 0.90 | 0.305 | 0.005 | 0.498 | 0.009 |
| B1 仅正确率 ≥ 0.90（≥5 条） | 0.498 | 0.010 | 0.506 | 0.009 |

解读（供重校准决策）：给现行规则加一条「独立作答总体正确率 ≥ 0.80」即可把假阳性压到 3%–5%，
代价是敏感度下降约 6 个点；要留足余量用 0.90。**但**模拟里「真掌握」被定义为稳定的答对率，
按构造偏向纯正确率规则（B1）——现行规则的上下文/延迟要求防的是「练熟原题」，模拟表达不了，
不能仅凭本表删减。θ 网格下所有规则在「掌握」与「学习中」答对率接近时都退化（最差假阳性 8%–38%）。

FSRS 特征化测试（`services/api/tests/test_review_schedule_characterization.py`，10 个，固定随机种子）
钉住现状并**纠正了本记录的一处错误**：Again / Hard / Good 的首轮是 1 天（日内学习步 1 / 5.5 / 10 分钟
被向下取整），但 Easy 跳过学习步、首轮即约 8–9 天——迭代 1 的 §6 写成「首轮固定 1 天」，漏了例外。

### 11.6 迭代 2 仍未做

- 语音运行时冒烟（需运维在真实环境执行）；其余 12 个检查失败的 dependabot PR 未处理。
- OpenSSF Scorecard、CodeQL 启用（需仓库管理员操作）。
- §8 的第 3–9 项产品/合规/设置类决策。
