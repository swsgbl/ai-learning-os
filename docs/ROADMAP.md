# 实施路线

> 顶层勾选状态经 **M14-245 能力真相审计**对账(基点 `748b522d`,2026-10-06):
> 勾选=对应能力已有代码+仓库内测试实现并满足 backlog 验收语义;**不等于
> production_ready / release_ready / public_ready**(生产/公网/真机/真实
> provider 证据边界不变,见 §M14-244 与 M14-242 权威口径)。逐项判定、证据
> 路径、测试计数与剩余缺口见
> `docs/evidence/m14-245-capability-roadmap-truth/README.md`。

## M0 工程基线

- [x] monorepo 与 Next.js/FastAPI 分层（packages/schemas 缺位、根脚本仅编排 web——M0-01 partial,边界见证据矩阵）
- [x] Grok 视觉资产迁移
- [x] 服务端权威考试 API 草案
- [x] Docker Compose 基础设施
- [x] Git 初始化
- [x] 远程仓库（origin=github.com/swsgbl/ai-learning-os,PR #331 merge 为本审计基点）
- [x] CI（ci.yml 五 job+release-candidate.yml;M14-243 钉定 ubuntu-24.04;M14-242 ci-main 5/5）
- [x] PostgreSQL repository（repositories/postgres.py 全量持久化,0001 起 27 迁移,部署默认 PG）

## M1 内容与来源

- [x] Source Registry（M1-01;robots/rate_limit 为快照落库,执行在 M5-03 web gate）
- [x] License State Machine（M1-02,12 项矩阵测试）
- [x] 文件上传与 hash 去重（M1-03,SHA-256+MinIO 真实 boto3）
- [x] OCR adapter（**M18-003 已交付 RapidOCR-onnxruntime 落地**（扫描书 0.987 置信批量解析进生产链路），覆盖 M1-04 的扫描解析验收语义；Docling JSON 框架并存。MinerU/Marker/olmOCR 特定引擎接入无产品需求方——按需再评估，不再计为缺口）
- [x] Evidence 与页码定位（M1-05/M1-06）

## M2 考试与评分

- [x] 内存版 ExamSession（与 PG 双实现并存,行为一致参数化测试）
- [x] 答案事件序列
- [x] 幂等提交
- [x] PostgreSQL FSM 持久化（exam_sessions/answer_events/submissions 自 alembic 0001 起;postgres repository 513 行）
- [ ] Redis timeout worker（未实现;由读时懒翻转 EXPIRED+提交时 min(now,end_at) 结算替代,M2-04 验收已满足;后台主动收卷语义仍是可选开发缺口）
- [x] 数学/主观题 grader（numeric 纲量换算+math sympy 恒等+rubric 双审/evidence gate;coding 题判分恒 False 为已知缺口）

## M3 学习模型

- [x] LearningEvent 标准化（M3-01,事件源投影可重放）
- [x] Concept DAG（M3-02,版本化不可变快照+环校验）
- [x] StudentConceptState 重放（M3-03,BKT-like+幂等重算,真 PG 集成测试）
- [x] FSRS-like scheduler（M3-05,提前/延迟策略专项测试;不落库为 ADR 29 设计）

## M4 语音

- [x] 浏览器本地语音过渡实现
- [x] LiveKit server/token（M4-01,livekit-api 签发/验签+web livekit-client;m14-38 LAN cutover 彩排栈实证;默认拓扑存在间歇性 ICE 失败受控 flag 规避）
- [x] FunASR/CosyVoice 本地 adapter（M4-02,LocalFunAsr/LocalCosyVoice 真实 HTTP+tools/voice bootstrap;生产栈曾 managed-running[m14-117/124];无 Whisper）
- [x] 在线 provider fallback（M4-02,cloud-openai ASR/TTS+三模式路由 fallback 透出不虚报）
- [x] VoiceSession FSM 与打断恢复（M4-03/06/07,8 状态×15 事件+resume 权威续接;**缺口 3 收窄中:Web 契约层已备[m14-248],voice-studio UI 已接入服务端权威 VoiceSession[m14-249:resume/commands/answers/report+读题回执时序+event_id 幂等+409 realign+权威报告],朗读已切服务端 TTS 通道[m14-250:POST /synthesize→WAV 播放真实完成才发读题回执,通道身份经 providers 视图透出,浏览器 speechSynthesis 退出朗读链],听写已切服务端 ASR 通道[m14-251:浏览器录音→本地 WAV(PCM/mono/16-bit)→multipart POST /transcribe,服务端 TranscriptionOut 为唯一 transcript 权威,浏览器 SpeechRecognition 整体移除,录音期麦克风按钮复用为停止并提交],语音输入传输已升级 LiveKit 管理[m14-252:首次语音作答懒连接(session 绑定确定性房间→token→connect→单音轨 publish),房间/音轨跨题复用,utterance 用已发布轨录音,完卷/unmount 幂等收尾,失败如实重试不回退直接录音;仅输入传输——服务端订阅/流式 ASR/VAD/barge-in/pause/resume 未接入,utterance 仍整段上送 /transcribe 非流式],M4-09 客户端时延埋点边界归零[m14-247→m14-250 R1 移除客户端 tts span→m14-251 移除客户端 asr span——asr/tts 时延均以服务端 /transcribe、/synthesize 内自动埋点(source=server)为唯一权威,避免 /trace/summary 同 stage 双计数],vad/llm/first_audio 仍无 Web 埋点——见证据矩阵缺口 3/4,M4-09 仍 partial**）

## M5 检索

- [x] 多源搜索（M5-01,local-corpus+cloud-web 可插拔;m14-66 本地 SearXNG live+m14-244 search 单步真实 pass;一等 provider 仅两源,广度依赖 SearXNG 上游）
- [x] 去重排序（M5-04,official>oer>platform>community+理由可审计）
- [ ] 受控抓取（**M5-03 门已达标**（backlog 本义）：SSRF/robots/rate-limit 预检门已实现为 fetch-check API 并验收。真实抓取管线（门的消费者）无产品需求方——当前搜索以元数据+外链呈现、私有导入走用户声明链路；**待产品决策是否抓取入库后再动工**，非工程欠账）
- [x] 课程/试卷导入审核（M5-05/M5-06,双人工审核队列+license 门禁;课程生成八阶段为零 LLM 确定性管线[M5-07]）

## M12 原生 Android

- [x] M12-01 App Shell + API/Auth 基础（Compose M3 壳、五屏、登录/会话、可配置 API 地址、Keystore 加密 token）
- [x] 考试/学习业务接入（M12-02 已随 PR #45 合并 main——学习试卷列表、考场状态机、审阅报告，PR CI 与 merge 后 main CI 全绿实证；仍未跑模拟器/真机）
- [x] 语音能力接入（M12-03 第一切片已随 PR #47 合并 main，merge commit `2bbeb072`——服务端权威语音陪练：创建/恢复会话、读题播报链、命令/意图作答、打断/暂停/跳过/结束、录音转写代理、全卷报告、trace 上报；PR CI run `34049713374` 与 merge 后 main CI run `34049946924` 四项全绿实证；仍未跑模拟器/真机、未接真实 provider）
- [x] 搜索接入（M12-04 第一切片已随 PR #49 合并 main，merge commit `64e26caeb83645e49a8f2db87dbcbfd97ea524e0`，PR CI run `34073874737` 与 merge 后 main CI run `34074112566` 四项全绿——服务端权威搜索 providers/plan/search/record、318 JVM 单测、lint 0 error；Android 16 emulator-5554 loopback mock 冒烟已通过；仍未验真机、真实 provider、非 https 禁用态模拟器交互与生产可用边界）
- [x] 治理与发布链路接入（只读第一切片）（M12-05 已随 PR #51 合并 main，merge commit `8c6fe6b6354c504e8e61beb078bfe2675b7f558a`——Android 只读消费 /version、/ops-snapshot、/audit 三端点、347 JVM 单测、lint 0 error；PR CI run `34085123408` 与 merge 后 main CI run `34085414607` 四项全绿（API/Android/Docker/Web）；Android 16 emulator-5554 loopback mock 冒烟通过（证据 `docs/evidence/m12-05-android-governance/`）；仍未验真机、真实 provider、生产后端/生产 DB、治理写操作与生产可用）
- [x] loopback 冒烟 harness（M12-06 已随 PR #53 合并 main，merge commit `4cbdfd2512891b36443c2caa5d967769567fcfac`——tools/android_smoke + tests/android_smoke（18 files / +4566），Python 单测 215 passed / 1 skipped；真实 emulator-5554 冒烟 15 stage passed、mock expected 18 / unexpected 0 / total 18、logcat 本包 FATAL/ANR/crash=0（AndroidRuntime 标签行 145 为 uiautomator 工具进程生命周期日志的仅诊断计数，非崩溃）；首提交引入的根 tests/__init__.py 由 `e505716` 删除以避免与 services/api 测试包冲突；PR CI run `34132047633` 与 merge 后 main CI run `34132434939` 四项全绿；仍未验真机、真实 provider 与生产链路，证据 .verify/m12-06-android-smoke-r8 为 gitignored 本地目录不入库）
- [ ] 治理与发布链路接入第二切片（待运维授权评估：真机验证、真实 provider 冒烟、治理写链路/生产接入——治理写操作与生产链路不随只读第一切片视为完成）

## M13 HarmonyOS

- [x] M13-01 只读壳 + API/Auth/设置（已随 PR #54 合并 main，merge commit `cedf862e4b940d7c637378eea40be2247ba4249d`——ArkTS 五 Tab 只读壳（com.ailearningos.app）、AiosApi 只读 GET 六端点（METHOD_GET 硬编码）、UrlPolicy base URL 白名单、Settings 仅存 base URL（preferences 唯一键 api_base_url，零 token/password/key）、仅 ohos.permission.INTERNET 权限；本地模拟器（hdc -t 127.0.0.1:5557）clean assembleHap / 未签名 HAP 安装 / 启动 / 五 Tab 真实点击 / 六张 1320x2856 非空截图验收通过（证据 `docs/evidence/m13-01-harmony-shell-api-auth/`，随 PR 入库）；PR CI run `34132471980` 与 merge 后 main CI run `34132893106` 四项全绿（API/Android/Docker/Web——CI 无 HarmonyOS job，HarmonyOS 构建验收为本地口径）；未验真机、未接真实 provider/生产 DB/生产后端/治理写链路，production_ready=false 不变）
- [x] M13-02 Home mock 数据与降级验收（已随 PR #56 合并 main，merge commit `0b125319f8b2ef4f05428d75925e8293c3e8d4a6` 本地 git 可验证，PR CI run 回填待后续状态切片——`tools/harmony_mock` 复用 Android 只读 mock 契约，仅暴露 Home 六个 GET 端点，非 GET/未支持 method（如 HEAD/OPTIONS/FOO）/未知路径/错误 audit query 均 404；契约测试实现时首验 18765 与 28765 均 15/15 passed，审查补齐未支持 method 负例并修复 fail-closed 501 缺口后最终两端口均 18/18 passed；Settings 真实 UI 保存并测试 `http://192.168.8.3:8765/` 成功，Home 六区 mock 渲染通过；停止 mock 后六区错误态保留重试、App 不崩溃且四 Tab 可切换。已知 HomePane 仅 aboutToAppear 读取一次 base URL，Settings 更新后已挂载 Home 不自动刷新，后续独立优化（该缺口已由 M13-03 修复）。证据 README 与 fixture 入库，`.verify/` 原始证据不入库；未验真机、真实 provider、生产后端/生产 DB，CI 无 HarmonyOS job，production_ready=false 不变）
- [x] M13-03 Home 地址变更自动刷新（已随 PR #57 合并 main，merge commit `529b4d4ade7d172cbc3c4d66bcf0720568bbb9a3`——修复 M13-02 记录的 HomePane 生命周期缺口：Settings 保存 base URL 成功后，已挂载 Home 无需重启即自动刷新。使用官方 `@kit.BasicServicesKit` `emitter` 进程内事件；事件 ID 集中由 SettingsStore 导出 `EVENT_ID_URL_CHANGED = 'aios://settings/url_changed'`；SettingsStore 仅在 UrlPolicy 校验 + preferences `put` + `flush` 全部成功后 emit，非法保存不写盘不发事件；HomePane 持单一稳定回调，`aboutToAppear` 先 off 再 on、`aboutToDisappear` 用带回调的 `emitter.off` 精确退订；回调不信任事件 payload，以 `loadBaseUrl(context)` 重读持久化为权威来源；`aboutToAppear` 仍仅一次初始加载与一次初始刷新。clean 构建通过（`hvigorw.bat clean --no-daemon` → `assembleHap --no-daemon` 均 BUILD SUCCESSFUL，HAP 197,338 bytes，SHA256 `C06327CED5973DD5A634E8A974C2DF9C26D6991CBF815F2BE9416BC8C1938960`）；本地模拟器 `127.0.0.1:5557` 正向流（默认地址真实错误态 → Settings 真实 UI 保存 `http://192.168.8.3:8766/` → 不重启 App，Home URL 与六区刷新为 mock 数据）与负向流（`javascript:alert` 被 URL policy 拒绝后 Home 保留旧数据不刷新为错误态，证明无事件发出）均通过；证据 README 入库，`.verify/` 原始证据不入库；PR head `b5a60a1` CI 四项 success，merge 后 main CI run `34157243447` 四项 success；未验真机、真实 provider、生产后端/生产 DB、治理写链路，CI 无 HarmonyOS job，production_ready=false 不变）
- [x] M13-04 Android USB 物理设备冒烟（已随 PR #58 合并 main，merge commit `029281639ba645742d9ea089b96f2493774b8b68`——M12-06 冒烟 harness 扩展到 USB 物理设备：`--device-type physical` 在 App 启动前 `adb reverse --no-rebind` 建立设备回环→宿主回环通道（mock 仍只绑宿主机 `127.0.0.1`，不暴露 LAN），首次启动后经真实 Settings UI 把 base URL 配成 `http://127.0.0.1:<port>/`，收尾 finally 中 `adb reverse --remove`（失败如实记 stage）；滚动坐标按 `wm size` 实测尺寸百分比换算（1080x2400 等价旧坐标、720x1600 落屏内），搜索流程执行后按需收起 IME（`dumpsys input_method` 判断）再滚结果卡进视口；finalize 韧性——dump logcat 失败（如 USB 掉线）时 dump-logcat 记 failed、stats 置零标 `unavailable`、summary 照常写出，不隐性通过；真机加固——uiautomator dump 零尺寸 bounds 节点跳过、ANR 词边界匹配（`fileCanRead` 子串不再误判）。Python 单测 285 passed / 1 skipped（canonical venv）、Gradle `testDebugUnitTest` 347/0 + `lintDebug` 0 error + `assembleDebug`、模拟器回归 15/15 stage；真机 Huawei MGA-AL00（720x1600，serial `EYFBB22923201473`）18/18 stage passed、mock 19 expected / 0 unexpected / 19 total、logcat FATAL/ANR/本包 crash 均 0、`adb reverse --list` 收尾为空；PR CI run `34160683530` 与 merge 后 main CI run `34176554925` 四项 success（证据 `docs/evidence/m13-04-android-physical-smoke/`）；mock only、无真实 provider/生产后端/生产 DB/凭据，production_ready=false 不变）
- [x] M13-05 Study 论文只读列表（✅ 2026-09-08 本地实现与本地模拟器验收——已随 PR #60 合并 main，merge commit `34d30ec4d9afee15dda037713ab9867f3e33d1f8`（merge 后 main CI 四项 job 全绿）：`AiosApi` 新增第 7 个只读端点 `GET /api/v1/papers` 与 `PaperOut` DTO（仍硬编码仅 GET）；`StudyPane` 静态占位升级为 LOADING/EMPTY/SUCCESS/ERROR 单一状态机（EMPTY=HTTP 成功零条、ERROR 原始错误+重试、SUCCESS 渲染存在字段+刷新、空可选字段省略渲染），订阅既有 `aios://settings/url_changed` 事件以重读持久化地址自动刷新；共享 mock 契约新增确定性 3 篇论文 fixture（paper-003 `origin_url: null`），GET 200 / POST 404；`tools/harmony_mock/test_contract.py` 20/20 passed、`pytest tests/android_smoke/test_mock_contract.py tests/android_smoke/test_server.py` 28 passed；hmharness 稳定性修复（元数据 Flex(Wrap) 换行、`disposed` 守卫、请求代际守卫）后最终复验构建 clean `assembleHap` 通过（最终 HAP 255674 bytes，SHA256 `3E3CF7CBB3160F15FE8A78240F24F4D1036AC6771E90C42E962DC532CB958E0D`；初始 Stage 3 HAP 240231 bytes、`E4255F488C06FAB755F0CA844F407E077533332485737E7EDE1D9DD50FD36B3A`；已知警告同基线：无显式 targetSdkVersion、无签名配置、SettingsStore may-throw）；模拟器 3A 默认地址真实错误态 / 3B Settings 保存后不重启刷新三篇论文 / 3C 停服错误→重启恢复全通过，最终 supervisor 复验（fresh install PID 15016）全流程再次通过（证据 `docs/evidence/m13-05-harmony-study-papers/`，`.verify/` 原始证据不入库）；空态与滚动未 UI 覆盖（mock 恒返 3 篇）、`[object Object]` 错误文案为 UX 跟进；未验真机、真实 provider、生产后端/生产 DB/写链路，CI 无 HarmonyOS job，production_ready=false 不变）
- [x] M13-06 Search providers 只读列表（✅ 2026-09-08 本地实现与本地模拟器验收——已随 PR #61 合并（PR head 902fbda，PR CI run 34218137511 四项 success；merge commit 8d4445a，merge 后 main CI run 34238561233 四项 success），基于 `origin/main@34d30ec4d9afee15dda037713ab9867f3e33d1f8`（PR #60 merge commit）：仅 `GET /api/v1/search/providers` 一个只读端点（M12-04 其余 search 端点 plan/queries/queries/{id} 对 Harmony 一律 404），`AiosApi` 新增第 8 只读端点与 `SearchProviderOut` DTO/`getSearchProviders`，`SearchPane` 占位升级为 LOADING/EMPTY/SUCCESS/ERROR 状态机（订阅 URL 变更自动刷新、`disposed`/请求代际守卫、`unavailable_reason` 非 null 才展示），mock 契约 fail-closed 收紧后 20→30 项；`tools/harmony_mock/test_contract.py` 30/30 passed（127.0.0.1:18765）、Android 冒烟单测 287 passed / 1 skipped；clean `assembleHap` 通过（未签名 HAP 298153 bytes、SHA256 `7D31E3F43F4A2547F2299184D64AA14ADC8735758963F362B1DA46643BF23297`；已知警告同基线：无显式 targetSdkVersion、SettingsStore may-throw、未签名）；模拟器 Stage A 默认地址真实网络错误态 / Stage B Settings 保存后不重启显示 local-corpus（启用）与 cloud-web（禁用+原因）/ Stage C 停服错误→重启恢复全通过，App PID 28168 全程稳定、收尾 8766 端口监听数 0（证据 `docs/evidence/m13-06-harmony-search-providers/`，`.verify/` 原始证据不入库）；已随 PR #61 合并（PR CI/main CI 两轮四项 success）；未验真机、真实 provider、生产后端/生产 DB/写链路，CI 无 HarmonyOS job，production_ready=false 不变）
- [x] M13-07 Voice providers 只读面板（✅ 2026-09-09 本地实现与本地模拟器验收——已随 PR #63 合并 main（merged_at `2026-09-08T16:45:25Z`，PR head `d201b062f86a2179fa5d8421053e4ece478971a7`、merge commit `6c72c75dc3f09e9aeb29f683554f00410102075d`，本地 git 可验证；PR CI run `34252437713` 与 merge 后 main CI run `34253004195` 四项 success）），基于 `origin/main@5ef95b29872bf5e50d839ef480f98093f8c195ec`（PR #62 merge commit）：仅 `GET /api/v1/voice/providers` 一个只读端点（其余 voice 端点 token/sessions/transcribe/synthesize/trace 对 Harmony 一律 404，含 GET 形式），`AiosApi` 新增第 9 只读端点与 `VoiceProviderViewOut`/`VoiceProvidersData` DTO/`getVoiceProviders`，`VoicePane` 占位升级为 LOADING/SUCCESS/ERROR 状态机（订阅 URL 变更自动刷新、`disposed`/请求代际守卫、响应字段类型校验、fallback「已回退」徽标、requested 非 null 才展示、隐私开关仅事实标签），mock 契约 30→42 项；`tools/harmony_mock/test_contract.py` 42/42 passed、`pytest tests/android_smoke/test_mock_contract.py tests/android_smoke/test_server.py` 32 passed；clean `assembleHap` 通过且重复声明行删除后 hmharness 与 Codex 双重独立复验 BUILD SUCCESSFUL（最终 HAP 348946 bytes、SHA256 `970241F92ECE4736D90D8A7ACE9025FD9D2548FA7991911172353DB54CC5C283`；初始 Stage A/B/C 产物 347823 bytes、`1BF9B0BC…`；已知警告同基线：无显式 targetSdkVersion、SettingsStore may-throw、未签名）；模拟器 Stage A 默认地址真实网络错误态（PID 19960）/ Stage B Settings 保存 `http://192.168.8.3:8766/` 后不重启显示 voice_mode=hybrid、ASR fake、TTS tone+cloud-openai-tts+「已回退」、隐私关/开 / Stage C 停服约 33 秒错误→重启恢复全通过（PID 19960 全程稳定），最终产物重装复验（PID 8444）正向渲染逐项一致，收尾 8766 端口监听数 0（证据 `docs/evidence/m13-07-harmony-voice-providers/`，`.verify/` 原始证据不入库）；停服约 33 秒错误时延与 `[object Object]` 错误文案记为非阻塞 UX 加固跟进项（不计为已通过的 UX 质量项）；未验真机、真实 provider、生产后端/生产 DB/写链路/任何真实语音能力（ASR/TTS 执行、麦克风），CI 无 HarmonyOS job，production_ready=false 不变）
- [x] M13-08 考试会话只读快照（✅ 2026-09-09 本地实现与本地模拟器验收——已随 PR #65 合并 main，PR head `9e1e64fe0c3bd89dbd3fc03f85a221d0a48fa9b9`、PR CI run `34284891184` 四项 success；merge commit `31b626926450618468dbe5c10064b6a6eb6f4506`，merge 后 main CI run `34285331863` 四项 success；远端功能分支已删除；本地提交 `47ad110`/`0d295fe` 的远端等价提交 `c0806267854fcddfc5a6084bae0342cb461b4a75`/`9e1e64fe0c3bd89dbd3fc03f85a221d0a48fa9b9` tree 逐字节一致（`da7dc8af2743a3beebd9fd64d8ba12aa64fa0b8a`/`d777ff02e206b3b1e359cfed43c99d12a7227190`，本地 git 可验证）），基于 PR #63 merge commit `6c72c75d` 之上的本地 M13-07 状态回填提交 `be97a72`（本地 git 可验证）：仅 `GET /api/v1/exams/{exam_id}` 一个只读**动态路径**端点（其余 exam 端点 POST 建考/PUT 作答/POST 提交/GET submission/report 对 Harmony 一律 404），`AiosApi` 新增第 10 只读端点与 `ExamSessionData`/`PublicQuestionOut`/`QuestionOptionOut` DTO/`getExamSession`（examId 白名单校验：trim/非空/≤128/拒控制字符/拒 `/?#`/仅 `[A-Za-z0-9._:-]`，不合法不发起请求，再 `encodeURIComponent` 编码；单次 GET、无重试/写入/凭据），`StudyPane` 论文区（M13-05）行为保持不变、新增完全独立考试只读区：独立 IDLE/LOADING/SUCCESS/ERROR 状态机（独立请求代次 + `disposed` 守卫、每次查询/重试恰一次请求、契约形状校验 fail-closed、公共元数据/题目/选项渲染、已保存作答明确标注非正确答案、无作答控件/提交/倒计时/正确答案/解析），URL 变更时考试区立即失效（清空旧数据回 IDLE）+ 中文重查提示、不自动重查，论文区照旧自动刷新；mock 契约 42→54 项；`tools/harmony_mock/test_contract.py` 54/54 passed、全量 tests/android_smoke 295 passed / 1 skipped；clean 与 assembleHap 双 exit 0（HAP 418261 bytes、SHA256 `E8E8E4B1C9D9DC85D8212386ACD4F2DF17373FCE47AD0B7FC702BB6047AB6A3A`；已知警告同基线：无显式 targetSdkVersion、SettingsStore may-throw、未签名）；模拟器 Settings 精确保存 `http://192.168.8.3:8766/` 后不重启：论文三篇照旧渲染，考试区缺省 `exam-m13-08-001` 查询显示 paper-001「Attention Is All You Need」/ mode=exam / status=active / remaining=900 / next_sequence=2、两道 mcq 全 8 选项、q1 已保存作答 A 标注非正确答案、q2 如实未作答；停 mock（listeners=0）后重试如实网络错误+数据清空，重启 mock 重试完整恢复；URL 改 8767 立即失效旧会话+中文提示不自动重查，改回 8766 论文自动恢复而考试保持 IDLE；App PID 27738 全程稳定，收尾 8766 监听数 0（证据 `docs/evidence/m13-08-harmony-exam-readonly/`，`.verify/` 原始证据不入库）；未验真机、真实考试会话、生产后端/生产 DB/写链路，CI 无 HarmonyOS job，production_ready=false 不变）
- [x] M13-09 HarmonyOS 生产加固（✅ 2026-09-09 本地实现与本地模拟器验收——基于 `main@de5f41a`（M13-08 状态回填提交）；交付前加固 4 文件 +62/−45：`apps/harmony/build-profile.json5` 显式 `targetSdkVersion: "6.1.1(24)"` 消除 Missing targetSdkVersion 告警（未引入任何签名配置/材料）；新增 `ErrorText.ets` 纯函数 `safeErrorText`（白名单提取 code/message、200 字符有界、兜底中文「未知错误」、绝不 JSON.stringify 整个异常）；`AiosApi.ets` 删除 errToString 根因 `[object Object]`、非 2xx 响应体不再透出（5xx/400 固定中文文案、其余仅状态码）；`SettingsStore.ets` 消除 may-throw 告警（可抛调用词法入 try/catch）、emit 单独包裹失败不回滚持久化成功；权限基线不变仅 `ohos.permission.INTERNET`。契约 54/54、全量 Android 回归 295 passed / 1 skipped 与基线一致、clean+assembleHap 双 exit 0、**最终警告仅 1 项**（未签名诚实边界，基线 3→1）；HAP 422721 bytes、SHA256 `D382D5969EF79513220E2741196EEEAAF920260268F4ED9E12CC9A311979B919`；运行时冒烟（hdc -t 127.0.0.1:5557，App PID 25301 全程稳定）：默认地址错误文案 `网络请求失败: 2300007 …`（M13-05 的 `[object Object]` 已消灭）、Settings 真实 UI 保存后不重启订阅者刷新三篇论文、停 mock 错误态 `网络请求失败: 2300028 Operation timeout` 数据清空不崩溃、重启 mock 重试完整恢复、收尾 8766 监听数 0（证据 `docs/evidence/m13-09-harmony-production-hardening/`，`.verify/` 原始证据不入库）；已随 **PR #67**「feat(harmony): harden production readiness」合并 main——PR head `998f701a6ccf8e4d2293807c892644266b8965b5`（tree `18bebe450952b9cf8598a260b7a31b4dcfb36abf`，本地 git 可验证），PR CI run `34293394598` 四项 job（API/Android/Docker/Web）全部 success；merge commit `4572551f8ce88b150c5cb9bf6a2d910af2ab18d6`，merge 后 main CI run `34293722342` 四项 job 全部 success（Web 1m15s、Docker 2m27s、API 3m49s、Android 3m26s）；远端功能分支 `feature/m13-09-harmony-production-hardening` 已删除；未验真机、真实 provider、生产后端/生产 DB，AGC 签名/HarmonyOS CI 仍缺位（CI 无 HarmonyOS job，两轮四项 CI 结果均不扩大为 HarmonyOS 远端验证），production_ready=false 不变）
- [x] M13-10 Harmony AGC 签名 readiness preflight（✅ 2026-09-09 本地实现——已随 **PR #69**「M13-10: Harmony AGC signing preflight」合并 main，feature commit `7342c519111893763d199c104aa3d22c403389d7`（chore: add harmony signing preflight，7 files +889：`tools/harmony_release/preflight.py` 签名前置 fail-closed 门禁 CLI、`json5lite.py` 最小 JSON5 兼容加载器、`tests/harmony_release/test_preflight.py` 35 项针对性测试、`.gitignore` 追加 `*.p12`/`*.p7b`/`*.cer`/`*.csr`/`*.jks` 材料防护、证据 README；`apps/harmony/**` 零改动），merge commit `bc41d6cf083191958ca9710ae5b71ba31e056aa5`（本地 git 可验证：parents 为 PR #68 merge commit `2fded00` 与 feature commit `7342c519`，merge 与 feature 的差异仅为 PR #68 的四份 M13-09 状态回填文档）；PR CI run `34296903848` 四项 job（API/Android/Docker/Web）全部 success（Web 1m25s、Docker 2m28s、API 3m49s、Android 3m36s），merge 后 main CI run `34297190550` 四项 job 全部 success（Web 1m26s、Docker 2m36s、API 3m45s、Android 3m25s）；远端功能分支已删除；本地验证 canonical venv `pytest tests/harmony_release` 35 passed、全量 tests/android_smoke 295 passed / 1 skipped 与基线一致、真实仓库 preflight `blocked_by_external_materials` exit 0；hmharness 复检（基于 feature commit `7342c519`，clean/release 两次构建均完成于 PR #69 合并之前；时点 worktree 相对远程跟踪分支 ahead 1 / behind 2）clean 与 release 构建均成功（0 ERROR、2 条预期 WARN；未签名 HAP 198569 bytes、SHA256 `D67FDA0B46018B30CD5F28A6D64BB320D592CE90246053E5102ABABF777490FD`，与首轮 hmharness 留存产物同字节数、不同哈希——符合 HAP zip 重建哈希不稳定的已知边界；两次 preflight 调用均 exit 0 `blocked_by_external_materials`；tracked 文件未变）（证据 `docs/evidence/m13-10-harmony-agc-signing-readiness/`，`.verify/` 原始证据不入库）；AGC 材料仍缺位、不存在已签名 HAP、未做真机/运行时验证，preflight 通过 ≠ 签名配置正确 ≠ 可发布，CI 无 HarmonyOS job（两轮四项 CI 结果不扩大为 HarmonyOS 远端验证），production_ready=false 不变）
- [x] M13-11/12/13/14 治理只读面板与运行时修正（已随 **PR #75** 合并 main——GovernancePane 只读视图：版本 / 运维快照 / 审计日志，无任何写操作；M13-14 结构性修正固定 header 于 Scroll 之外）
- [x] M13-15 Harmony 治理运行时验收（✅ 2026-09-13 本地模拟器验收，**mock-only**——`docs/evidence/m13-15-harmony-governance-runtime-acceptance/`：固定 header 在 load/reload/tab-return/error/recovery/deep-scroll 全状态可见；加载中刷新按钮可见但禁用（防重复刷新），加载/错误/恢复后重新启用；hilog 8538 行 0 FATAL/0 AppCrash/0 AppFreeze/0 JS_ERR；HAP 515871 bytes / SHA256 `a5829186e8c7f309f88d993db2b20ba5dfa02ce9db76e622183d849adff46095`；docs-only，零生产代码；production_ready=false 不变）
- [x] M13-16 Harmony 发布链五阶段 fail-closed 工具（✅ 已随 **PR #127** 合并 main（merge commit `6512987`）；feature commits：`a7553f4` preflight、`10b2c97` release build、`379f6c4` 签名包装、`5ae56e4` 签名校验、`9f86926` 设备冒烟、`38dca1a` layout 证据加固、`7c0f7c2` sign 路径收敛安全修正；PR CI run `35295051405` 五项 job（Docker/Release tools/API/Android/Web）全部 success；supervisor 门禁：tests/harmony_release 294 passed、compileall、ruff F/E9、git diff --check 全过；修正版模拟器冒烟（仅 `127.0.0.1:5555` + 未签名 HAP）：status ok/exit 0/mutation performed/6/6 commands/0 failures/cleanup ok/bundle uninstalled，layout node_count 2708/53798 bytes/SHA256 `D56825952B806EDDAC50F1AC794CD4C656C3354E60D91012CC5B883A76147E61`，HAP unsigned 452446 bytes/SHA256 `6389C7DF066635CCF274D27F918FC610963400AFD9871402D7EFE3DDABBC07E4`；M13-16a docs-only 证据回填 `docs/evidence/m13-16-harmony-release-chain/`；AGC 材料/真实签名/真机仍缺位，production_ready=false 不变）
- [ ] M13 后续切片（待评估：治理等其余业务域只读接入（学习域只读第一切片已由 M13-05 随 PR #60 合并交付、搜索域只读第一切片已由 M13-06 随 PR #61 合并交付、语音域只读第一切片已由 M13-07 随 PR #63 合并交付、考试域只读第一切片已由 M13-08 随 PR #65 合并交付，见上）、AGC 签名与发布流程（**发布链工具已交付**：readiness preflight 第一切片由 M13-10 随 PR #69 合并、完整五阶段链 preflight→release build→sign→verify→device smoke 已由 M13-16 随 PR #127 合并——fail-closed 工具、294 项测试与 `.gitignore` 材料防护；AGC 发布材料创建、真实签名接入与真机验证仍缺位，见上）、真机验证与真实 provider 冒烟——授权评估前不动工、不虚构进展）

## M14 生产语音与生产自愈（本机生产栈口径）
### M14-277 状态更新（鸿蒙端语音作答 MVP——hmharness 实现 + 模拟器端到端验收）

- 基于 current main `ded869b3` 实施（多智能体协作：hmharness 实现、
  Claude Code 审核验收）：PR #369 合并 `50c6781d`。R1 契约修正
  （answer + question_id）+ CI 权限白名单显式更新（+MICROPHONE）。
  模拟器端到端 PASS（录音→FunASR 真实中文转写回显→提交→
  ANSWER_COMMITTED）。**三端语音链路全部落地**（Web live 订阅 /
  Android 真机 / 鸿蒙模拟器原生录音）。
### M14-276 状态更新（live 会话后台 pump 调度 + Android 真机真语音端到端验收）

- 基于 current main `01f4b23b`（PR #366 merge）实施：pump 调度修复
  长会话通道溢出（PR #367 合并 `ded869b3`）；**Android 真机（华为
  MGA-AL00）真语音端到端 PASS**——麦克风权限弹窗授权 → 真机录音
  （扬声器回环真实中文样本）→ transcribe 200（FunASR 真实转写）→
  intents 200。真机 BLOCKED 登记解除（原生录音上传模式绕开浏览器
  WebRTC 限制）。生产 API `m14-276-production` 上线 7/7 healthy。
- 鸿蒙端开发待 hmharness 执行 M14-277 任务书。
### M14-275 状态更新（完卷收尾确定性修复 + 生产收口核查——真机验收 BLOCKED 登记）

- 基于 current main `1d441f5c`（PR #365 merge，即 M14-274）实施：
  finishFlow await 收尾（服务端 close 冲刷确定完成后再跳转）；
  生产收口三件全过（监控 critical=0 / recovery dry-run pin 9/9 /
  7-7 healthy）；真机验收 BLOCKED 登记（adb 空/hdc 不可用——
  M14-126 同口径；完整链路已由 M14-272f 真语音转写 + M14-274
  浏览器 UI 双实证覆盖）。Web 全量 334 passed；三 ready 标志均
  false 不变。
### M14-274 状态更新（Web 端接入服务端 live 会话——浏览器端到端实证）

- 基于 current main `f798f6a`（PR #364 merge，即 M14-272f）实施：
  Web 对齐 M14-272d live 契约（api.voiceLive 三方法 +
  live-session-flow 增强面容错编排 + voice-studio 接线——同房间
  open/close + 服务端 transcript 展示元素）。
- **浏览器端到端实证（Playwright + 隔离栈：dev LiveKit + 本地
  API（隔离 PG 测试库）+ FunASR + AIOS_ACCEPTANCE_API_PROXY 同源
  拓扑）**：麦克风授权 → LiveKit 发布 → live open 201 → **浏览器
  帧实时到达服务端（256 帧/245760 字节）** → close 冲刷 FunASR
  产出段（空文本 = fake 正弦音源正确输出）。Web 全量 334 passed。
- **浏览器 fake 麦克风无真语音——真机麦克风文本转写属 Android/
  Harmony 分批验收**；验收环境一次性清理；计数不变；三 ready
  标志均 false 不变。
### M14-272f 状态更新（服务端语音链路真实端到端验收——LiveKit+FunASR 实证 + 三处缺陷修复）

- 基于 current main `4a1f6db3`（PR #363 merge，即 M14-272e）
  实施：本机真实端到端两轮 PASS（SDK 发布者→dev LiveKit→服务端
  订阅者→有界通道→close 冲刷→FunASR 真实转写——256 帧/245760
  字节/中文文本）；修复三处 fake-only 盲区缺陷（AudioFrameEvent
  解包/int16 memoryview 计账/WAV 容器包装）+ live 路由前缀统一；
  新增可复现验收 harness `tools/voice/e2e_voice_pipeline_probe.py`。
- 十九文件合计 **494 passed**（+2 真实形态回归）；审计 93 passed
  1 skipped。**服务端链路验收 ≠ 浏览器端验收（Web UI 对齐与
  Android/Harmony 分批属后续）**；一次性环境验收后清理（生产
  演练栈零触碰）；计数不变；三 ready 标志均 false 不变。
### M14-272e 状态更新（部署入口升级为管线装配 + VOICE_ASR_ENDPOINT 槽位——fake-only 验证）

- 基于 current main `de630427`（PR #362 merge，即 M14-272d）
  实施：voice_entrypoint 内部升级为 create_app_with_voice_pipeline
  （M14-272a/c/d 组装器+lifespan+live 路由数据面）；新增
  VOICE_ASR_ENDPOINT 槽位（Settings.voice_asr_endpoint——与
  M4-02 provider 面 ASR_LOCAL_ENDPOINT 语义分离：provider 默认
  留空=降级替身契约原样保持；管线面 fail-closed 非空，compose
  默认宿主 FunASR 拓扑地址，transcriber 惰性零 HTTP）。
- rc-smoke parity 同步 + 生产 pin 第六次显式更新；compose
  command/镜像 CMD 零变化；entry 测试 20 项适配（含 ASR 端点
  缺失 fail-closed 三例 + lifespan 双注册断言）。
- focused 20 passed；十九文件合计 **492 passed**（零回归）；
  审计（含 M14-01 契约）93 passed 1 skipped；ruff/compileall/
  diff-check 全过。**入口装配管线 ≠ 端到端已验收（真实浏览器
  端到端属 M14-272 验收批）**；计数不变；三 ready 标志均 false。
### M14-272d 状态更新（Voice live 会话路由——服务端管线 HTTP 面，fake-only 验证）

- 基于 current main `7e6afb2f`（PR #361 merge，即 M14-272c）
  实施：`/voice/live-sessions` 六端点（open/get/events/vad/
  transcript/delete）——服务端权威（identity 服务端生成、
  revision 409、close 携带 final transcript）；管线未安装 503；
  三端零触碰（逐步对齐此契约）。domain 句柄 identity/closed
  投影 + submit_vad_session 薄扩展（零回归）。
- 新增 11 项 fake-only 契约测试；十九文件合计 **490 passed**
  （M14-272c 基线 479 零回归）；审计 93 passed 1 skipped；ruff/
  compileall/diff-check 全过。**HTTP 面就绪 ≠ 端到端已验收——
  三端接入与真实浏览器端到端属 M14-272 验收批**；计数不变；
  三 ready 标志均 false 不变。
### M14-272c 状态更新（语音管线 lifespan 接线 + 同步 FunASR transcriber——fake-only 验证）

- 基于 current main `32d629ac`（PR #360 merge，即 M14-272b）
  实施：最终接线——`create_app` 新增 `voice_pipeline_factory`
  显式可选注入（lifespan 在 manager 建立后安装
  `app.state.voice_pipeline`，共享同一 manager；关停先管线会话
  后 manager；缺省零回归）+ `voice_pipeline_entry.py`（恰五属性
  设置面 ASR endpoint fail-closed、同步 FunASR transcriber
  multipart 调用件 loopback trust_env=False、部署包装）+
  runtime 工厂 `event_sink_factory` 透传扩展。
- 新增 17 项 fake-only 契约测试（httpx MockTransport 拦截——
  零真实网络）；十八文件合计 **479 passed**（M14-272b 基线 462
  零回归）；审计 93 passed 1 skipped；ruff/compileall/diff-check
  全过。**接线就绪 ≠ 语音能力可用——HTTP 路由与部署入口切换属
  后续切片；本机端到端验收待路由后进行**；计数不变；三 ready
  标志均 false 不变。
### M14-272b 状态更新（FunASR 批式转写适配器——纯域层，fake-only 验证）

- 基于 current main `4dbecfa5`（PR #359 merge，即 M14-272a）
  实施：批式 FunASR → M14-270 流式协议的适配器（transcriber
  同步 callable 注入——真实 HTTP 包装属接线层）。
- **`domain/voice_funasr_adapter.py`（新增）**：`FunAsrBatchAdapter`
  （feed 零转写累积/finish 恰一次单 final 段/幂等；内存有界
  8 MiB——超界丢最旧、单 chunk 超预算丢弃；失败净化链抑制；
  state 计数投影）。
- 新增 14 项 fake-only 契约测试（含 M14-270 消费链全链集成）；
  十七文件合计 **462 passed**（M14-272a 基线 448 零回归）；
  审计 93 passed 1 skipped；ruff/compileall/diff-check 全过。
  **适配器协议就绪 ≠ FunASR 已接线——HTTP 包装与 lifespan/
  路由安装属最终接线切片、本机端到端属 M14-272c**；计数不变；
  三 ready 标志均 false 不变。
### M14-272a 状态更新（服务端语音会话管线组装器——工厂 sink 注入 + 纯域编排，fake-only 验证）

- 基于 current main `516fbfe9`（PR #358 merge，即 M14-271）实施：
  M14-272 第一子切片——五件纯域积木的组装器 + 工厂每订阅者
  event_sink 注入面（缺省零回归）。
- **`domain/voice_pipeline.py`（新增）**：`ServerVoicePipeline`
  （open_session 组装 split→受控工厂→订阅服务 acquire→ASR 会话
  +控制器；幂等 open；close_session 确定性四段关停——停帧源→
  消费残余→冲刷→终态审计面）+ `ServerVoiceSessionHandle`（pump/
  submit/submit_vad/快照组合投影）；会话隔离。
- 新增 15 项 fake-only 契约测试（全真实积木）；十六文件合计
  **448 passed**（M14-271 基线 433 零回归）；审计 93 passed
  1 skipped；ruff/compileall/diff-check 全过。**组装器 ≠ 真实
  语音能力：HTTP 接线与 FunASR adapter 属 M14-272b、本机端到端
  属 M14-272c**；计数不变；三 ready 标志均 false 不变。
### M14-271 状态更新（VAD/barge-in/pause-resume——服务端权威会话控制，fake-only 验证）

- 基于 current main `1c93d3b8`（PR #357 merge，即 M14-270）实施：
  M4-03 FSM 之上的服务端权威控制器（fake-only）。
- **`domain/voice_session_control.py`（新增）**：
  `VoiceSessionController`（submit 迁移判据复用 M4-03 transition
  零重复；revision 乐观并发；barge-in/pause/resume 服务端权威；
  VAD speech_start 播报期等价 barge_in、speech_end 恒零迁移只
  审计；审计有界净化白名单五字段；终态封闭）。
- **客户端只消费状态**（snapshot 投影）；三端对齐同一 API 契约
  属后续 HTTP 接线切片（本切片零触碰 Web/Android/Harmony）。
- 新增 35 项 fake-only 契约测试；十五文件合计 **433 passed**
  （M14-270 基线 398 零回归）；审计 93 passed 1 skipped；ruff/
  compileall/diff-check 全过。**控制协议 ≠ 真实 VAD/语音能力
  （检测器与接线属 M14-272）**；计数不变；三 ready 标志均
  false 不变。
### M14-270 状态更新（流式 ASR 消费链——纯域层、可替换 adapter，fake-only 验证）

- 基于 current main `72c0a800`（PR #356 merge，即 M14-269）实施：
  服务端订阅音频流 → 可替换 ASR adapter 的消费链（fake-only）。
- **`domain/voice_asr_stream.py`（新增）**：`VoiceAsrAdapterLike`/
  `AsrSegmentLike` 结构协议（本地 FunASR 为未来实现）+
  `VoiceAsrStreamSession`（pump drain→feed 顺序一致；transcript
  权威来源 = 服务端会话：seq 单调/有界环形/净化截断；单 chunk
  失败隔离不崩；idle 超时 expired；finish 冲刷终结幂等）。
- **不回退浏览器语音识别**（源码卫生断言：模块无 SpeechRecognition/
  Web Speech API 路径——服务端消费链是唯一 transcript 来源）。
- 新增 20 项 fake-only 契约测试；十四文件合计 **398 passed**
  （M14-269 基线 378 零回归）；审计 93 passed 1 skipped；ruff/
  compileall/diff-check 全过。**消费链协议 ≠ 真实 ASR 可用——
  FunASR 实现属 M14-272**；计数不变；三 ready 标志均 false 不变。
### M14-269 状态更新（有界音频帧管道——纯域层，fake-only 验证）

- 基于 current main `1f8b80b1`（PR #355 merge，即 M14-268）
  实施：把订阅者帧路径接入有界可消费管道（fake-only，零落盘）。
- **`domain/voice_frame_channel.py`（新增）**：
  `BoundedVoiceFrameChannel`（帧数/字节双上限缓冲 + drop_oldest/
  drop_newest 丢弃策略 + 有界环形审计事件 + `drain` FIFO 消费
  ——内存上界可证明）+ `SplitVoiceSink`（EventSinkLike 分流
  接线件：on_event → 计量汇，on_frame fan-out 计量+通道）。
- **内存/隐私边界**：任意时刻缓冲帧数 ≤ max_frames 且字节 ≤
  max_bytes；单帧超总预算拒绝入界；**零落盘代码面**（内存明文
  音频只在缓冲与 drain 交付物短暂驻留）；快照/审计无帧字节/
  凭据/token。
- 新增 31 项 fake-only 契约测试（含真实订阅者集成：帧字节与
  顺序逐字到达通道）；十三文件合计 **378 passed**（M14-268
  基线 347 零回归）；审计 93 passed 1 skipped；ruff/compileall/
  diff-check 全过。**帧管道 ≠ 语音能力——转写/VAD/打断属
  M14-270/271**；计数不变；production_ready/release_ready/
  public_ready 均 false 不变。
### M14-268 状态更新（服务端订阅生命周期编排——纯域服务，fake-only 验证）

- 基于 current main `a131494f`（PR #354 merge，即 M14-267）
  实施：voice session **显式申请/释放**服务端订阅者的纯域编排
  层（fake-only，不连真实 LiveKit）。
- **编排模块 `domain/voice_session_subscriptions.py`（新增）**：
  `session_key = "voice-session-" + canonical session_id`
  （session_id 保守边界与 room/identity 同口径，复用工厂公开
  正则；键总长 ≤77 < 管理器 128 上限）+
  `VoiceSessionSubscriptionService.acquire/release/snapshot`。
- **订阅者只能由 runtime manager 管理**：工厂 `create` 只作为
  `manager.start(key, factory)` 零参闭包进入——构造恰发生在
  管理器启动路径内、容量检查之后；编排服务绝不直接构造/启动/
  停止订阅者（AST 调用面白名单锚定）。
- **参数先行 + 单一事实源 + 错误零包装**：session/room/
  identity 任一非法在任何 manager 调用之前失败（不占容量
  预留、工厂零调用）；服务无自身 session→订阅者映射（snapshot
  纯透传 manager）；manager/工厂错误原样透传（本层仅参数/
  构造校验白名单文案）。
- 新增 32 项 fake-only 契约测试（真实 manager + 真实受控工厂 +
  fake 协作者三件套集成）；十二文件合计 **347 passed**
  （M14-267 基线 315 零回归）；m905+compose+rc-smoke 审计
  93 passed 1 skipped；ruff/compileall/diff-check 全过。
  **编排 ≠ 运行时能力：不连真实 LiveKit、不加 HTTP 路由、
  不进 lifespan、不做流式 ASR/VAD/barge-in**；计数不变
  implemented 60 / partial 3；production_ready=false /
  release_ready=false / public_ready=false 不变。
### M14-267 状态更新（显式语音部署入口与服务端 URL 拆分——部署接线，fake-only 验证）

- 基于 current main `bf46509e`（PR #353 merge，即 M14-266）
  实施：部署入口显式运行语音入口模块——设置拆分 + 入口 +
  主 compose API 切换（部署接线 only）。
- **设置拆分**：Settings 新增恰一字段 `livekit_server_url`
  （env `LIVEKIT_SERVER_URL`，服务端容器地址）——与浏览器面
  `livekit_url`/`public_livekit_url` 语义分离、互不回退、零
  改名零改义；无 validator/回落/secret 行为。
- **入口模块 `app/voice_entrypoint.py`**：
  `VoiceEntrypointSettingsLike` 恰三属性 +
  `_ServerUrlSettingsAdapter`（服务端 URL 映射进 M14-266
  设置面——浏览器面两字段结构性忽略）+
  `create_voice_entrypoint_app` 纯包装（复用 M14-266，零重复
  凭据/URL/token/净化；非法值先于任何 FastAPI app 创建失败）+
  模块级 app（`get_settings` 恰一次且仅此；fail-closed——
  server URL 缺失/非法导入即失败，绝不静默回退浏览器 URL）。
- **部署面**：主 compose API 显式
  `command: ["uvicorn", "app.voice_entrypoint:app", ...]` +
  `LIVEKIT_SERVER_URL: ${AIOS_LIVEKIT_SERVER_URL:-ws://livekit:7880}`
  注入；.env.example 补键与服务端/浏览器区分注释；既有
  LIVEKIT_URL/PUBLIC_LIVEKIT_URL/凭据/绑定/端口/profile/健康
  检查零变化；镜像默认 CMD（app.main:app）与 main.py 零改动。
- 新增 18 项 fake-only 契约测试（含模块级 app lifespan 注册≠
  启动断言与 compose yaml 渲染断言）；十一文件合计 **315
  passed**（M14-266 基线 297 零回归）；m905+compose 审计
  34 passed 1 skipped；ruff/compileall/diff-check 全过。
  **注册 ≠ 启动 ≠ 流式 ASR/VAD 可用：零真实连接、零签发、
  零订阅者创建/启动、零 LiveKit SDK 调用**（真实 compose
  入口冒烟属 Docker CI，本地不跑 Docker）；不声明缺口 3/
  M14-09 关闭，计数不变 implemented 60 / partial 3；
  production_ready=false / release_ready=false /
  public_ready=false 不变。
### M14-266 状态更新（显式语音应用接线——适配+包装，fake-only 验证）

- 基于 current main `e0950f98`（PR #352 merge，即 M14-265 含
  其 Codex R1 修正）实施：补上「已加载设置对象 → M14-265 配置
  → 工厂 → 既有 create_app 显式 keyword 注入」的窄接线路径。
- 新增 `app/voice_app.py`：`VoiceAppSettingsLike` 最小设置协议
  （恰三属性——服务端 livekit_url/key/secret，**故意不读
  public_livekit_url**）；`voice_app_factory_config(settings)`
  适配器（属性缺失/读取抛错转通用净化域错误，守卫后
  raise...from None；TTL 用 DEFAULT_TTL_SECONDS——不新增设置
  项）；`create_app_with_voice_subscriber(database_url, *,
  settings)` 包装器——复用 M14-265 构造工厂（零重复净化逻辑）、
  恰一次以 keyword 把同一实例传给既有 create_app，工厂失败先于
  任何 FastAPI app 返回。
- **零隐式接线**：main.py 零改动（模块级 `app = create_app()`
  原样、不导入/不调用新包装器）、create_app 签名/lifespan 零
  变化、M14-262 注入语义保持、注册 ≠ 启动（lifespan 集成断言
  零签发/零房间流构造/零订阅者）；新模块零全局设置读取/零
  env/环境变量（源码卫生 AST+文本锚定）。
- 新增 14 项 fake-only 契约测试；十文件合计 **297 passed**
  （M14-265 基线 283 零回归）；ruff/compileall/diff-check 全过。
  **fake-only：零真实凭据、零 LiveKit SDK 调用、零网络、无
  流式 ASR/VAD/barge-in/pause-resume**；不声明缺口 3/M4-09
  关闭、不声明已配置生产语音，计数不变 implemented 60 /
  partial 3；production_ready=false / release_ready=false /
  public_ready=false 不变。
### M14-265 状态更新（语音应用层工厂装配——纯域层，fake-only 验证）

- 基于 current main `34bc8e27`（PR #351 merge，即 M14-264）
  实施：补齐「显式受控凭据 → room-aware 服务端订阅者 token
  provider → ControlledVoiceSubscriberFactory」的纯域装配链。
- 新增 `voice_app_factory.py`：`VoiceAppFactoryConfig`
  frozen+slots 显式不可变配置（恰承载 URL/key/secret/TTL 四
  项，TTL 默认 voice_tokens.DEFAULT_TTL_SECONDS；凭据字段
  field(repr=False) 抑制——repr 绝不外泄 key/secret，Codex
  R1 修正）；
  `build_room_aware_token_provider_factory` 先行校验凭据与
  TTL 后构造零参 provider——构造期零签发/零 LiveKit/零日志/
  零持久化，调用时恰以 (room, identity) 签发
  ROLE_SERVER_SUBSCRIBER token 且只返回 .token，凭据只作闭包
  捕获局部；`build_voice_app_subscriber_factory` 纯组合——
  URL 校验**复用** M14-264 validate_livekit_url 同源净化、
  runtime 装配复用 build_room_aware_controlled_voice_subscriber
  _factory（绝不重复实现或放宽）；配置失败通用净化消息+
  守卫后 raise...from None；build_voice_token 运行期失败沿既有
  failed-start 净化路径流转（装配层不吞不改写）。
- 新增 39 项 fake-only 契约测试（含真实离线签发
  subscribe-only grants 断言、签发失败仅 start 期触达净化路径、
  秘密不进返回工厂公开面三面断言、config repr 凭据抑制）；九文件合计 **283 passed**
  （M14-264 基线 244 零回归）；ruff/compileall/diff-check 全过。
  **fake-only：不改 main.py/create_app、零 settings/环境/.env
  读取、零真实凭据、零真实 LiveKit 连接、无流式 ASR/VAD/
  barge-in/pause-resume**；不声明缺口 3/M4-09 关闭，计数不变
  implemented 60 / partial 3；production_ready=false /
  release_ready=false / public_ready=false 不变。
### M14-264 状态更新（room-aware 受控订阅者工厂——纯域层，fake-only 验证）

- 基于 current main `9248c42e`（PR #350 merge，即 M14-263）
  实施：补上「token 必须由恰确 room/identity 派生」的 provider
  路径——零参直注入会有为错误房间签发 token 的风险。
- `voice_subscriber_factory.py`：token 协作者二选一——零参
  `token_provider`（源/语义兼容保持）或 room-aware
  `token_provider_factory: Callable[[str, str], str]`（都缺/都
  给确定性拒绝；None 为未提供哨兵）；room-aware 以捕获已校验
  canonical room/identity 的零参闭包适配订阅者——provider
  factory 仅在订阅者启动时收到恰确 room/identity，返回 token
  只进订阅者启动局部、绝不存于工厂/句柄/投影。
- `voice_runtime_factory.py`：增补
  `build_room_aware_controlled_voice_subscriber_factory(url,
  token_provider_factory)`——URL 校验（M14-263 语义复用）→
  provider factory callable 校验 → runtime 工厂恰一次 → 引用
  透传；装配零调用；异常链彻底抑制（共享工厂对助手）。
- 新增 26 项 fake-only 测试（双文件；含 Codex R1 修正——
  `_runtime_factory_pair` 解包与 callable/None 形状验证移入
  守卫路径，两个 builder 各 4 例畸形 runtime 返回形状全转
  净化错误且链抑制，已 amend 回本提交）；八文件合计 **244
  passed**（M14-263 基线 218 零回归）；ruff/compileall/
  diff-check 全过。**fake-only：不改 create_app/lifespan/
  app.state、零 settings/环境/凭据读取、不实现/不调用真实
  build_voice_token、零真实 LiveKit 连接、无流式 ASR/VAD/
  barge-in/pause-resume**；不声明缺口 3/M4-09 关闭，计数不变
  implemented 60 / partial 3；production_ready=false /
  release_ready=false / public_ready=false 不变。
### M14-263 状态更新（真实 LiveKit 工厂受控装配——纯域函数，fake-only 验证）

- 基于 current main `d7ee1806`（PR #349 merge，即 M14-262）
  实施：为 M14-262 打开的注入面补一个受控装配函数——把真实
  runtime 工厂装进 M14-261 受控工厂（装配即返回，零连接）。
- 新增 `voice_runtime_factory.py`
  `build_controlled_voice_subscriber_factory(url, token_provider)`：
  URL 先行确定性校验（非空字符串、仅 ws/wss、主机名必在、
  userinfo/query/fragment 缺席、端口 1–65535；URL 原文绝不进
  错误消息）→ token-provider callable 校验（绝不调用）→
  `livekit_runtime_factories(validated_url)` 恰一次 → 三个
  callable 以引用透传 `ControlledVoiceSubscriberFactory`；绝不
  触发订阅者创建/启动；runtime 工厂失败转通用净化错误且异常
  链彻底抑制（`__cause__`/`__context__`/traceback 均无协作者
  文本）。
- 新增 37 项 fake-only 契约测试（monkeypatch
  livekit_runtime_factories，零真实连接）；八文件合计
  **218 passed**（37+58+14+21+26+44+6+12，M14-262 基线 181
  零回归）；ruff/compileall/diff-check 全过。
  **fake-only：不改 create_app/lifespan/app.state、零
  settings/环境/凭据读取、零真实 LiveKit 连接、零网络、无
  流式 ASR/VAD/barge-in/pause-resume**；不声明缺口 3/M4-09
  关闭，计数不变 implemented 60 / partial 3；
  production_ready=false / release_ready=false /
  public_ready=false 不变。
### M14-262 状态更新（受控订阅者工厂 lifespan 注册——显式可选注入，fake-only 验证）

- 基于 current main `c1956f81`（PR #348 merge，即 M14-261）
  实施：把 M14-261 的受控工厂以显式可选注入接进
  `create_app`——不构造默认生产工厂、不连真实 LiveKit。
- `main.py` 保守扩展：`create_app` 新增 keyword-only 可选参数
  `voice_subscriber_factory: ControlledVoiceSubscriberFactory |
  None = None`——非 None 必须为该类型实例，在返回 app 之前
  确定性抛 `ValueError`（lifespan 绝不半启动）；注入时 lifespan
  启动期把同一实例挂到 `app.state.voice_subscriber_factory`
  （未注入不安装属性；退出后属性保留同实例供诊断、管理器照常
  关闭）；`create_app(None)` 继续只暴露管理器（无隐式生产
  工厂）；管理器构造容量/关停顺序（close 即排空、先于 worker
  stop 与 engine dispose、幂等）/HTTP/readiness/settings 零变化；
  注册 ≠ 启动。
- 新增 12 项 fake-only 契约测试（双集成：注册工厂+管理器
  start+帧到有界汇+净化投影+显式 stop 移除条目+close 幂等；
  关停时活跃订阅者恰被排空一次）；七文件合计 **181 passed**
  （12+58+14+21+26+44+6，M14-261 基线 169 零回归）。
  **fake-only：零 LiveKit 导入/调用、零 livekit_runtime_
  factories、零新增环境/凭据读取、零真实网络、无流式 ASR/
  VAD/barge-in/pause-resume**；不声明缺口 3/M4-09 关闭，
  计数不变 implemented 60 / partial 3；production_ready=false /
  release_ready=false / public_ready=false 不变。
### M14-261 状态更新（受控语音订阅者工厂——纯域装配层，fake-only 验证）

- 基于 current main `6a9fca8b`（PR #347 merge，即 M14-260）
  实施：把注入协作者（token provider / room factory /
  audio-stream factory）装配成订阅者 + 独立汇的受控工厂。
- 新增 `voice_subscriber_factory.py`
  `ControlledVoiceSubscriberFactory` + `ControlledVoiceSubscriber
  Handle`：构造零副作用（不调用任何注入 callable、零 I/O，
  测试锚定）；`create(room, identity)` 参数先行校验（room 与
  既有公开边界 `^[A-Za-z0-9_-]{3,64}$` 同口径；identity 采用
  同一保守正则——不放宽 room 语义、与 new_identity 形态兼容），
  无效参数在任何协作者调用之前确定性失败；每次装配一个
  `ServerVoiceSubscriber` + 一个独立 `BoundedVoiceFrameSink`
  （token 只经 token-provider callable 与订阅者启动局部流动，
  绝不进工厂/句柄状态）；句柄结构满足
  `ManagedSubscriberLike`（start/stop/state 委托）+
  `sink_snapshot()` 有界净化汇快照 + state JWT 形态递归净化
  纵深防御；协作者失败统一通用净化错误且异常链彻底抑制
  （`__cause__`/`__context__`/序列化 traceback 均无原始文本）；
  fake-only 与 `VoiceRuntimeManager.start()` 零参工厂闭包集成。
- 新增 58 项 fake-only 契约测试（TDD 先 RED 后 GREEN）；六文件
  合计 **169 passed**（58+14+21+26+44+6，M14-260 基线 111 零
  回归）。**fake-only：零 LiveKit 导入/零
  livekit_runtime_factories 调用、无 lifespan/app.state/HTTP/
  readiness 变更、零真实网络、无流式 ASR/VAD/barge-in/
  pause-resume**；不声明缺口 3/M4-09 关闭，计数不变
  implemented 60 / partial 3；production_ready=false /
  release_ready=false / public_ready=false 不变。
### M14-260 状态更新（有界语音帧计量汇——纯域层，fake-only 验证）

- 基于 current main `e81d1b7b`（PR #346 merge，即 M14-259）
  实施：为 `EventSinkLike` 补第一个生产归宿——有界、净化、
  确定性的事件/帧计量汇。
- 新增 `voice_frame_sink.py` `BoundedVoiceFrameSink`：事件白名单
  五字段净化投影 + 环形最新-N（默认 64 与订阅域同约定）+ 全量
  计数含被淘汰者 + 已知字段仅接受 str/None（其他类型统一固定
  占位 [INVALID-FIELD]，绝不 str() 化 bytes）+ str 净化后确定性
  截断 512 字符 + JWT 形态正则纵深脱敏 + 原始事件对象绝不
  保留；帧仅 bytes/bytearray/memoryview 有效、只读 len(data)
  计数计量（绝不复制/保留字节），无效/缺失/非有效类型帧一律
  计数不抛出；snapshot 恰六个有界字段、每次全新拷贝；运行时
  导入严格限定 re/collections/typing（AST 级源码卫生锚定），
  零网络/磁盘/进程/线程/定时器/事件循环。
- 新增 14 项 fake-only 契约测试（含 ServerVoiceSubscriber
  集成契约——订阅者行为与清理顺序零变化；TDD 先 RED 后 GREEN；
  supervisor R1 三项修正——帧类型白名单/字段占位/512 截断——
  已 amend）；五文件合计 **111 passed**（14+21+26+44+6，基线
  97 零回归）。**fake-only：零接线（无生产订阅者工厂、无
  lifespan/app.state/HTTP/readiness 变更）、零真实网络、无
  流式 ASR/VAD/barge-in/pause-resume**；不声明缺口 3/M4-09
  关闭，计数不变 implemented 60 / partial 3；
  production_ready=false / release_ready=false /
  public_ready=false 不变。
### M14-259 状态更新（FastAPI lifespan 拥有 VoiceRuntimeManager——fake-only 接线）

- 基于 current main `981c40c8`（PR #345 merge，即 M14-258）实施：
  把 M14-258 的管理器接进既有 FastAPI lifespan——显式所有权与
  确定性关停。
- `main.py` 保守修改（+14/−1）：lifespan 内构造恰一个
  `VoiceRuntimeManager` 赋值 `app.state.voice_runtime_manager`
  （快照状态经管理器自身 snapshot() 透出，无包装状态）；`yield`
  包 try/finally——`await manager.close()` 关停时总是执行，
  **先于** parse worker stop 与数据库 engine dispose；不另调
  `stop_all()`（双排空）；每 create_app()/lifespan 恰一实例，
  无模块级单例/线程/嵌套循环/asyncio.run/进程池/调度器/后台任务。
- 新增 6 项 fake-only 契约测试（进入前未接线/活跃期 open 退出后
  同一实例 closed/SQLite 模式/两 app 实例独立/订阅者恰停一次/
  再 close 幂等 + 源码卫生）；四文件合计 **75 passed**
  （6+44+21+4，M14-258 基线 44 零回归）。**fake-only：零生产
  订阅者工厂、无 voice HTTP 路由与 readiness 契约变更、零真实
  LiveKit 连接/流式 ASR/VAD/barge-in/pause-resume**；不声明缺口
  3/M4-09 关闭，计数不变 implemented 60 / partial 3；
  production_ready=false / release_ready=false /
  public_ready=false 不变。
### M14-258 状态更新（语音运行时管理器关闭/排空边界——fake-only 验证）

- 基于 current main `32c8715a`（PR #344 merge，即 M14-257）实施：
  为未来 lifespan 关停预置安全关闭/排空边界。
- `voice_runtime_manager.py` 保守扩展：显式 open/draining/closed
  状态；start() 排空/关闭屏障（构造之前拒绝，closed 永拒）；
  stop_all() 排空屏障（共享排空任务并发去重、含 pending、finally
  恢复、完成回 open）；close() 永久终态（即刻生效、幂等、并发
  去重、确定性排空、无重开）。订阅者/适配层/路由零触碰。
- 新增 8 项聚焦测试（44 项合计，36 基线零回归；三项 RED 抽查）；
  五文件合计 136 passed。**fake-only：无 FastAPI/lifespan/HTTP/
  settings/容器/调度器变更，零真实网络**；不声明缺口 3/M4-09
  关闭，计数不变；production_ready=false / release_ready=false /
  public_ready=false 不变。
### M14-257 状态更新（FastAPI 独立语音运行时管理器——fake-only 验证）

- 基于 current main `31d67a65`（PR #343 merge，即 M14-256）实施：
  为未来 API lifespan 预置显式所有者——有界管理订阅者生命周期。
- 新增 `voice_runtime_manager.py`：ManagedSubscriberLike async
  协议（start/stop/state）、validate_key 不透明键校验、
  VoiceRuntimeManager 显式构造注册表（容量前置、并发同键恰一
  实例、失败零残留、stop 幂等确定性容错、fail-closed、白名单+
  截断+JWT 正则净化的有界 snapshot；零全局态/零线程桥）。
- 新增 36 项 fake-only 契约测试（含四项 RED 抽查与真实
  ServerVoiceSubscriber 集成式；supervisor R1 四项修正——容量
  预留含 pending、stop/stop_all 覆盖 pending 键、任务归属去重
  （取消不破坏）+ shield、异常链 from None 抑制——amend 回原
  提交）；五文件合计 128 passed 零回归。
  **fake-only：无 FastAPI startup/lifespan/HTTP 路由/启动钩子/
  settings/容器/调度器变更，零真实网络**；不声明缺口 3/M4-09
  关闭，计数不变；production_ready=false / release_ready=false /
  public_ready=false 不变。
### M14-256 状态更新（LiveKit Python runtime 适配层——async-native，fake-only 验证）

- 基于 current main `b3e66222`（PR #342 merge，即 M14-255）实施：
  同步协议的订阅控制器 → 对齐 livekit realtime SDK 真实 async 形态。
- 依赖声明 `livekit>=1.1,<1.2`（realtime 发行版；与 livekit-api
  并列）；voice_subscription async-native 演进（connect/disconnect/
  close Awaitable、事件 ensure_future dispatch、stop 清理顺序
  任务→流→房、零 asyncio.run/嵌套循环/线程桥；M14-255 安全/生命
  周期语义零回归）；新增 voice_runtime.py（URL 留适配器 token 单参
  入控制器、AudioStream async 迭代消费任务帧直转不保留、TrackKind
  归一化、track 视图属性代理直通、close 先 cancel 后 aclose）。
- 新增 test_voice_runtime.py 26 项 + 订阅测试 21 项 async 迁移
  （含三项 RED 抽查；supervisor R1 两项修正——事件处理异常与
  流消费异常均改 fail-closed 清资源进 failed 终态，新增
  set_error_handler 错误回调契约（异常文本不入回调）——amend 回
  原提交）；四文件合计 92 passed 零回归。**fake-only：零
  真实网络/服务、无 FastAPI startup/lifespan 接线、无流式 ASR/
  VAD/barge-in/pause-resume、无公开端点变更**；不声明缺口 3/
  M4-09 关闭，计数不变；production_ready=false / release_ready=
  false / public_ready=false 不变。
### M14-255 状态更新（服务端 LiveKit 订阅基础——域层 foundation，fake-only 行为覆盖；非流式 ASR、非运行时集成）

- 基于 current main `0f89567b`（PR #341 merge，即 M14-254）实施：
  服务端对学习者已发布音轨零订阅能力——本切片补第一个窄基础件。
- `voice_tokens.py`：新增 subscribe-only 内部角色
  `ROLE_SERVER_SUBSCRIBER`（恰好 join+subscribe，无发布/数据/
  管理/录制/agent/hidden）；公开 /token 端点经新
  `PUBLIC_VOICE_ROLES` 依旧只接受 student（行为零变化）。
- 新增域层 `voice_subscription.py` `ServerVoiceSubscriber`（注入
  token provider/Room 工厂/AudioStream 工厂/事件汇；start/stop
  幂等、确定顺序清理、失败零活资源+安全类别+通用净化消息、
  token 只在内存、帧直转不缓存、仅 audio 轨）；零 FastAPI 接线、
  零端点变更。
- 新增 20 项 fake-only 契约测试（含两项 RED 抽查；supervisor
  三项修正——轨退订 close 失败 fail-closed、死房间引用清理、恒真
  断言修正——amend 回原提交）；邻居 token/
  providers 65 passed 零回归。**未交付**：运行时 LiveKit 连接、
  流式 ASR、VAD、barge-in、pause/resume、缺口 3/M4-09 关闭；
  production_ready=false / release_ready=false / public_ready=
  false 不变。

### M14-254 状态更新（VoiceStudio LiveKit 输入真实浏览器验收 harness——仅交付 harness 与 mock 契约验证，真实栈运行保留给 supervisor）

- 基于 current main `47c39043`（PR #339 merge，即 M14-252；main CI
  38103803209 5/5 绿）实施：M14-252 证据明确说真实 LiveKit 服务 +
  真实浏览器麦克风 E2E 覆盖缺位。本切片交付 supervisor 运维的可
  重复 harness，对既有 live 栈验证真实 M14-252 路径（登录真实
  UI → /voice/<paperId> → 点语音作答 → recording（必经
  token→connect→mic→publish）→ 停止 → 非空 WAV multipart 到达
  /transcribe → token room 恰为 voice-<session_id> → DOM/报告零
  JWT）。**不新增任何用户可见语音功能，不声明 M4-09 或缺口 3
  关闭；本提交不预声明任何真实运行结果。**
- `apps/web/src/components/voice-studio.tsx`：非敏感 DOM 契约属性
  （data-voice-studio / data-mic-phase 四态 / data-voice-session-id
  权威 UUID），只绑定非凭据值；hygiene 新断言钉住（data-* 绑定零
  token/jwt/identity）。
- 新增 `infra/verify_voice_studio_livekit_input.py`：importlib 复用
  m14-35 harness 全部加固模式（只读 preflight + 契约派生 LiveKit
  探测、既有验收用户 login-only 认证（零注册零播种）、真实 node
  直启 + 精确 PID 树回收、Chromium
  fake 麦克风、LOOPBACK 严格开关、JWT 脱敏 + 分窗 console）；
  网络监听先于语音链安装且只记净化元数据（token room、transcribe
  字节数/顶层类型、内存子串断言 audio/wav part 与 answer.wav 文件
  名——原始音频字节与 token 响应体绝不保留）；空 transcript/诚实
  clarify 可接受（仅当 transcribe HTTP 链成功）；报告递归脱敏 +
  JWT 自检命中改判 failed；证据落 gitignored .verify/。
- 新增 `services/api/tests/test_verify_voice_studio_livekit_input.py`
  44 项零网络契约测试（选卷五路径/房间派生/摘要净化/fail-closed
  十路径/JWT 防线/phase 契约/DOM 属性零凭据/PID 树复用与零扫杀
  模式/监听先于导航等文本契约）。
- 验证：Python focused 44 + 邻居 145 passed；Web 全套 18 files/326
  passed、typecheck/lint 0、build 路由与基点一致；ruff All checks
  passed。**真实栈运行（live API/LiveKit + 真浏览器 + 真麦克风）
  保留给 supervisor 显式执行**；未启停任何运行时服务；零真实
  secret/JWT 入库。

### M14-252 状态更新（Web VoiceStudio LiveKit 管理语音输入——输入传输切片，非流式）

- 基于 current main `f8259b07`（PR #338 merge，即 M14-251）实施：
  M14-251 的浏览器录音桥接每次作答独立开关麦克风，LiveKit 房间/
  轨道零接入。本切片把语音输入传输升级为 LiveKit 管理：首次语音
  作答懒获取一条本地音轨、连接房间、发布该轨，同一已发布轨贯穿
  整场练习的每段 utterance 录音与既有 /transcribe 上送。**这是
  Web 输入传输集成切片，刻意不声明服务端订阅、流式 ASR、VAD、
  barge-in、pause/resume 或 M4-09/缺口 3 关闭。**
- 新增 `apps/web/src/lib/livekit-voice-input.ts`：`voiceRoomName`
  （session 绑定确定性房间 + 服务端 URL-safe 契约前置校验）、
  `connectVoiceInput`（token → connect → 单音轨 publish；token
  只作 connect 局部参数，错误 sanitizeError 脱敏；失败先释放
  资源再抛；withTimeout 兜底）、控制器（recordWav/state/
  disconnect——recordWav 用已发布轨不再 republish，disconnect
  幂等恰一次停麦克风+断房间）、`getOrCreateVoiceInput`（复用或
  显式重建，不静默复用 stale 控制器）；createRoom/
  createLocalAudioTrack 注入点支撑零真实服务的单元测试。
- `wav-recorder.ts` 重构：拆出共享核心与提供流入口
  `recordAndEncodeWavFromStream`（音轨所有权显式化——LiveKit 轨
  utterance 完不停轨）；直接路径 M14-251 行为零改动。
- voice-studio 集成：语音按钮懒连接/复用控制器（页面加载零
  麦克风请求），micPhase 扩四态（connecting 有超时兜底绝不永久
  禁用；recording 期按钮仍可停止并提交），失败如实重试不回退
  直接录音；完卷/unmount 双路径幂等收尾；权威 /answers/TTS/
  重试/报告零改动；语音索引页文案如实更新。
- 新增 livekit-voice-input.test.ts 19 项 + wav-recorder.test.ts
  +6 项行为测试；hygiene 等价更新（effect 集恰两个 + M14-252
  三项）。全套 18 files/325 passed；真实 LiveKit 服务/真实浏览器
  麦克风冒烟仍缺位（stub + 注入点口径）；零服务端/生产变更，
  production_ready=false / release_ready=false / public_ready=
  false 不变。

### M14-251 状态更新（Web voice-studio 服务端 ASR 听写通道——浏览器录音→WAV 上送 /transcribe，浏览器 SpeechRecognition 移除）

- 基于 current main `3c941558`（PR #337 merge，即 M14-250）实施：
  M14-250 后 voice-studio 朗读已走服务端 TTS，但听写链仍是浏览器
  SpeechRecognition 本地设备；服务端 ASR adapter（M4-02/M14-01
  `POST /api/v1/voice/transcribe`）在 Web 侧零消费者。本切片把
  听写切换为服务端 ASR 通道——首个消费该端点的 Web 代码，与
  Android 语音链同构。**这是浏览器录音上送桥接，刻意不是
  LiveKit**：流式 VAD/barge-in/pause/resume 仍为后续切片。
- 新增 `apps/web/src/lib/server-asr.ts` 通道模块：
  `transcribeAudioWav`（multipart FormData POST /transcribe——
  file part 名 `audio`、filename `answer.wav`、MIME `audio/wav`、
  credentials include、cache no-store、不手写 Content-Type 让
  浏览器生成 multipart boundary；错误语义与 request() 一致——
  401 跳登录、非 2xx → ApiError 携服务端 detail（非字符串落
  安全通用文案）；服务端 TranscriptionOut（id/text/confidence/
  provider/latency_ms/audio_bytes/audio_stored/audio_object_key）
  忠实映射 + X-Voice-Provider/X-Voice-Fallback 头原样透出
  （缺席不猜：unknown/false））。
- 新增 `apps/web/src/lib/wav-recorder.ts` 录音/编码模块：
  `recordAndEncodeWav`（getUserMedia audio-only → MediaRecorder →
  Web Audio 解码容器 → 本地重编码 RIFF/WAV：PCM、多声道均值
  混缩 mono、16-bit 小端；默认 60s 上限到点自动停止并产出有效
  WAV；不支持 API/权限被拒/设备缺失/零数据/解码失败/超 20MB
  （与服务端 413 上限同口径）均如实 reject，绝不静默回退浏览器
  识别）、`stopActiveRecording`（活跃录音手动停止面，幂等）、
  `encodeWavMono16`（纯函数编码器）。资源诚实回收：定时器/
  recorder 监听/音轨流/AudioContext 在成功/失败/手动停止/超时
  四路恒清理。
- `voice-session-flow.ts`：新增 `recordTranscriptViaServerAsr`
  （录音 → WAV → /transcribe → 服务端 text 唯一权威；onRecorded
  阶段回调供 UI 观察 recording → transcribing 转换）；
  **`tracedListen` 删除**——asr 时延以服务端 /transcribe 内自动
  埋点（_record_trace stage="asr"）为唯一权威，客户端听写链零
  /voice/trace 请求（M14-250 R1 的 tts 同口径，避免 /trace/
  summary 同 stage 双计数）。`browser-speech.ts`（工具产物，不入库） 整体删除
  （listenOnce 无消费者，不留死回退）；`voice-trace.ts` 注释同步
  （客户端可上报边界归零，通用模块为未来 vad/llm/first_audio
  保留，行为零改动）。
- `voice-studio.tsx`：busy 单态改 micPhase 三态（idle/recording/
  transcribing）——录音期间麦克风按钮复用为「停止并提交」
  （stopActiveRecording，保持可用不被禁用；仅识别阶段禁用），
  录音/识别/权限失败/不支持/服务端失败状态可辨、错误如实提示；
  既有权威 /answers、event_id 重试、409 realign、澄清、文字
  作答、选项点击流零改动。M14-189 约束保持（唯一 effect 启动
  链、零 set-state-in-effect、朗读全程事件化）。
- 新增 server-asr.test.ts 12 项 + wav-recorder.test.ts 22 项
  行为测试（stub fetch/getUserMedia/MediaRecorder/AudioContext
  实证 HTTP 契约、multipart 字段、WAV 头/格式/样本映射/混缩、
  手动停止/超时/资源四路清理、诚实拒绝、零 /voice/trace）；
  voice-session-flow.test.ts 更新（tracedListen 两项废除、
  recordTranscriptViaServerAsr 四项新增）；react-hooks-hygiene
  voice-studio 段新增三项等价约束；voice-session-api.test.ts
  零改动全绿。
- **supervisor review 修正（两项缺陷 amend 回原提交）**：①
  MediaRecorder 构造失败时 getUserMedia 已授予的音轨原先不会被
  停止（麦克风占用泄漏）——构造调用纳入独立 try/catch，失败先
  track.stop() 再抛「无法启动录音：…」，活跃录音引用不残留；
  ② multipart 上送原先继承入参 Blob 的 MIME——无类型 Blob 的
  File MIME 为空串，违反恒 audio/wav 契约——以显式类型重新
  装包，MIME 恒定不依赖入参、字节原样。两项各补一项行为测试
  （11+21 → 12+22，均 RED→GREEN 实证），全套 17 files/297
  passed。
- 不声明 M4-09 或缺口 3 关闭：缺口 3 进一步收窄为「读与写均
  已走服务端 ASR/TTS（浏览器录音→WAV 上送桥接）、LiveKit 流式
  链（VAD/barge-in/pause/resume）未进 Web UI」；M4-09 维持
  partial（客户端已无可上报边界；vad/llm/first_audio 无 Web
  埋点），计数不变 implemented 60 / partial 3。真实 provider/
  真实浏览器麦克风端到端冒烟仍缺位（仓库测试口径：vitest node
  环境 stub 行为断言）；零服务端变更，生产口径不变
  （production_ready=false / release_ready=false /
  public_ready=false）。

### M14-250 状态更新（Web voice-studio 服务端 TTS 通道——朗读走服务端合成播报，听写仍浏览器原生；R1 修正后定稿）

- 基于 current main `7c7912e3`（PR #336 merge，即 M14-249）实施：
  M14-249 后 voice-studio 朗读链仍为浏览器 speechSynthesis（本地
  输出设备）。本切片把朗读切换为服务端 TTS 通道——首个消费
  services/api 既有 `POST /api/v1/voice/synthesize`（M4-02/M14-01
  adapter 链）与 `GET /api/v1/voice/providers` 视图的 Web 代码，
  与 Android M12-03 announce 链同构。
- 新增 `apps/web/src/lib/server-tts.ts` 通道模块：
  `synthesizeSpeech`（POST synthesize，credentials/401 跳登录/
  ApiError 语义与 request() 一致；音频为 WAV 字节非 JSON；
  X-Voice-Provider/X-Voice-Fallback 头原样透出，空字节如实拒绝）、
  `playWavAudio`（object URL + HTMLAudioElement，ended 才 resolve、
  error/play 拒绝如实 reject，URL 无论成败恒回收；新播放切断上一段
  未完成播放——被放弃链的 promise 不再结算，不谎报完成）、
  `stopServerTtsPlayback`（收尾停止，替代 speechSynthesis.cancel）、
  `speakWithServerTts`（合成→播放组合，播放真实完成才 resolve）。
  读题回执事件时序（各段真实完成才发 question_read/options_read）
  语义零改动。browser-speech.ts 移除已无消费者的
  speakUtterance，保留 listenOnce（ASR 仍浏览器原生）。
- **R1 修正（supervisor Round 1）**：移除客户端 tts 埋点——
  `tracedSpeak`（withVoiceTrace("tts") 包装）整个删除，voice-studio
  speakPhase 直连 `speakWithServerTts`；成功/失败的服务端 TTS 朗读
  只发 `/synthesize`、零 `/voice/trace` 请求（tts 时延以服务端
  /synthesize 内自动埋点 source=server 仅合成耗时为唯一权威，
  避免 /trace/summary 同 stage 双计数）；`tracedListen`（asr span）
  原样保留；voice-trace.ts 头注释同步（客户端可观测边界收窄为
  asr 一处；TRACE_STAGES 仍完整镜像服务端白名单）。
- voice-studio 接入：启动链 promise 回调内尽力而为拉取
  providers 视图，进度卡透出 TTS 通道徽标（tone 降级如实标注
  「降级替身，非真实语音」，不谎报）；completeExam 改
  stopServerTtsPlayback。M14-189 约束保持（唯一 effect 启动链、
  零 set-state-in-effect、朗读全程事件化）。
- 新增 server-tts.test.ts 17 项 vitest 行为测试（stub
  fetch/Audio/URL 实证 HTTP 契约/错误映射/播放真实完成语义/资源
  回收/通道停止/providers 契约/R1 零客户端 tts 埋点——成功/失败
  均只发 /synthesize 零 /voice/trace）；react-hooks-hygiene
  voice-studio 段更新为等价约束（38→40）；
  voice-session-api.test.ts 零改动（30 项全绿）；
  voice-session-flow.test.ts 随 R1 更新（27→26：删除 tts span
  两项、补听写失败零上报一项——M14-249 钉住的客户端 tts span
  行为由 R1 判定废除，服务端埋点为唯一权威）。
- **边界**：不声明 M4-09 或缺口 3 关闭——缺口 3 进一步收窄为
  「朗读已走服务端 TTS、听写仍浏览器原生（服务端 ASR/LiveKit 未进
  Web UI）」；服务端 TTS 在 local 未配置引擎时降级 tone 替身
  （headers/徽标如实透出，照播不静默换回浏览器 TTS——通道事实不
  虚报）；M4-09 维持 partial（客户端埋点边界仅 asr；vad/llm/
  first_audio 无 Web 埋点），矩阵计数不变 implemented 60 /
  partial 3；零服务端/生产变更（未重跑 pytest；未启停容器/服务、
  未触碰 DB/LiveKit/凭据；production_ready=false /
  release_ready=false / public_ready=false 不变）。验证（focused
  17+26+30+40 passed、全套 15 files/258 passed、typecheck/lint
  0 error、build 编译成功 13 路由与基点一致、git diff --check
  干净、新增行 0 secret/0 绝对路径/0 U+FFFD）见
  `docs/evidence/m14-250-web-voice-server-tts/README.md`。单本地
  commit（supervisor R1 修正 amend 回原提交，仍恰一个），不 push、
  不开 PR、不合并。

### M14-249 状态更新（Web voice-studio 接入权威 VoiceSession——权威链已接，IO 仍浏览器原生）

- 基于 current main `25bebb6c`（PR #335 merge，即 M14-248）实施：
  M14-248 契约层（types + api.voiceSessions 八方法）的第一个消费者
  ——voice-studio 从本地自主流程（saveAnswer 直提 + 本地 answers
  record + parseSpokenAnswer 猜答案）改为消费服务端权威
  VoiceSession；浏览器 SpeechRecognition/speechSynthesis 降格为纯
  输入输出设备。
- 新增 `apps/web/src/lib/voice-session-flow.ts` 编排层：
  startExam 成功 → create → resume 启动链（404 如实不可用）；
  朗读拆题面/选项两段、各段真实完成才发 question_read/options_read
  （失败/中断不发不谎报）；语音/文字/选项点击统一走 /answers
  （transcript 原文上送服务端解析规范化，event_id 一次逻辑答案恰
  一键、网络重试同键）；409 后 resume 重新对齐（不本地覆盖 FSM）；
  REPORT_READY → submitExam + 权威语音报告（不自行评分）；asr/tts
  trace 携带真实 session_id。客户端不复制 FSM 转移表、不推演新
  状态——status 分支只用于选择「还欠哪些读题回执/哪个推进命令」，
  目标状态一律取自服务端响应。
- voice-studio 重写接入（权威 VoiceFlowView 驱动渲染；M14-189
  约束保持：唯一 effect 启动链、朗读全程事件化、零
  set-state-in-effect）；parse-answer 删除客户端猜答案
  （parseSpokenAnswer/KEY_WORDS）与整段 speakableQuestion，新增
  分段朗读文案与 optionClickTranscript；新增 browser-speech.ts
  IO 薄封装。新增 voice-session-flow.test.ts 27 项行为测试；
  react-hooks-hygiene voice-studio 段更新为等价约束（37→38）；
  voice-session-api.test.ts 零改动全绿。
- **边界**：不声明 M4-09 或缺口 3 关闭——缺口 3 进一步收窄为
  「权威链已接、IO 仍浏览器原生（服务端 ASR/TTS/LiveKit 未进
  Web UI）」；播报期提交/跳过按服务端 409 边界如实提示并 realign
  （barge_in/pause/resume UI 入口、语音报告完整分层播报为后续
  空间）；M4-09 维持 partial，矩阵计数不变 implemented 60 /
  partial 3；零服务端/生产变更（未重跑 pytest；未启停容器/服务、
  未触碰 DB/LiveKit/凭据；production_ready=false /
  release_ready=false / public_ready=false 不变）。验证（focused
  27+30+38 passed、全套 14 files/240 passed、typecheck/lint 0
  error、build 编译成功、git diff --check 干净、新增行 0 secret/
  0 绝对路径/0 U+FFFD）见
  `docs/evidence/m14-249-web-voice-session-ui/README.md`。单本地
  commit，不 push、不开 PR、不合并。

### M14-248 状态更新（Web authoritative VoiceSession API contract / adapter——契约层就位，UI 不接入）

- 基于 current main `9cdffa5`（PR #334 merge，即 M14-247）实施
  M14-245 矩阵缺口 3 的前置件：服务端 VoiceSession 契约
  （sessions/commands/intents/answers/resume/report，voice.py）
  真实存在且 Android 已接（M12-03），但 apps/web 零客户端契约面。
  本切片补齐 Web 契约层——**不接入、不替换 voice-studio UI 流程**
  （voice-studio.tsx 零改动）。
- `apps/web/src/lib/types.ts`：新增与 Pydantic snake_case 一一对应的
  contract types（create/list/get/resume/command/intent/answer/
  report 全链）；`status: string` 保留服务端原词，客户端不定义状态
  集合、不推演转移，未知状态按 string 原样接收（契约测试用非白名单
  原词实证透传）；请求可空字段与服务端 `str | None = None` 一一
  对应。
- `apps/web/src/lib/api.ts`：新增 `api.voiceSessions` 八方法（路径/
  method/payload 与 voice.py 逐端点一致、不增服务端不存在的字段，
  均经既有 request() 继承 credentials/headers/ApiError 语义）与
  `newVoiceAnswerEventId()` 幂等键 helper（UUID v4 ∈ 服务端 [4,64]
  界内；event_id 必由调用方传入，API 层绝不隐式生成——重试复用
  同一键，契约测试实证失败后重试 body 逐字节不变）。**R1 修正**：
  六个动态路径统一经 `voiceSessionPath` helper（encodeURIComponent
  恒单 segment，`sess/1?x#y` 类危险字符不拆 route/不注入 query/
  fragment）；helper 改运行时安全降级链（randomUUID →
  getRandomValues+版本/变体位置位 → Math.random，非安全上下文
  LAN/公网 HTTP 与 SSR 不崩溃）。
- 新增 `voice-session-api.test.ts` 30 项 vitest 契约测试（TDD RED
  先行：首轮 26/26 失败实证缺失、R1 追加 4 项先 4/4 失败实证缺陷
  后转绿）；零 UI 伪测试。**边界**：不声明
  M4-09 或缺口 3 关闭——缺口 3 仅收窄为「Web 契约层已备、UI 未
  接入」，M4-09 维持 partial，矩阵计数不变 implemented 60 /
  partial 3；零服务端/生产变更（未重跑 pytest，服务端语义以既有
  契约为准；未启停容器/服务、未触碰 DB/LiveKit/凭据；
  production_ready=false / release_ready=false / public_ready=false
  不变）。验证（focused 30 passed、全套 13 files/212 passed、
  typecheck/lint 0 error、build 12 路由、git diff --check 干净、
  新增行 0 secret/0 绝对路径/0 U+FFFD）见
  `docs/evidence/m14-248-web-voice-session-client/README.md`。单本地
  commit（supervisor R1 修正 amend 回原提交，仍恰一个），不 push、
  不开 PR、不合并。

### M14-246 状态更新（API 可观测性——M0-03 三项缺项关闭：/readyz + 结构化 JSON 日志 + 全局异常处理）

- 基于 current main `0d96991`（PR #332 merge，即 M14-245）实施
  M14-245 矩阵切片候选 6（api-readiness-logging），关闭 §5 缺口 6；
  M14-245 矩阵 M0-03 行同步改判 ✅（现行口径 implemented 60 /
  partial 3，审计基点原判定以注记保留）。
- `/readyz`（新 `app/ops/readiness.py` + main.py 端点）：与 `/health`
  liveness 语义分离的 readiness——默认检查=启动装配完成（repository
  已接线，内存/DB 模式皆可判），部署级依赖检查经
  `app.state.readiness_checks` 注入（同步/异步均可，单测用假检查，
  绝不依赖真实 DB/Redis/voice/LiveKit）；检查全过 200 / 任一失败
  503，单项检查异常按 not_ready 记账、reason 只取异常类名（不透出
  异常文本/连接串）；**reason 安全面**（复审追加）：`sanitize_reason`
  净化一切 reason——安全文案与异常类名保留，控制字符/URL/连接串形态
  （`://` 或 user:pass@host）/敏感标记/超长/不透明长串（无空白且
  >48 字符，终审追加——随机凭据形态保守拒绝，含空白长文案保留）
  一律固定安全回退，部署检查误写凭据不会经未认证的 `/readyz` 泄出；
  **空注册表 fail-closed**（终审追加）：`{}`/None → 503 + 固定安全
  诊断条目，绝不 `all([])` 恒真虚报 ready；认证开启时与 `/health`
  同为豁免路径。
- 结构化 JSON 日志（新 `app/core/logging.py`，bootstrap 路径
  `create_app` 幂等安装）：单行 JSON 固定字段 ts/level/logger/
  message + request_id 请求关联（record 属性优先，request-id 中间件
  写入的 ContextVar 兜底）；extra_fields 敏感键脱敏 `***`；**异常不落
  原始形态**（复审追加）：exc_info 只结构化为异常类型 + 净化栈位置
  （函数名/文件 basename/行号，栈帧上限 64）——原始异常消息、完整
  traceback 文本、源码行与完整路径不进序列化输出；不记录请求头/
  请求体/响应体；新 Settings 字段 `LOG_LEVEL`（env）未配置 = 不改变
  既有 logger 级别（零漂移）、非法值拒绝启动；uvicorn 自身 logger
  （uvicorn/uvicorn.error/uvicorn.access）不在本切片范围。
- 全局异常处理（新 `app/api/error_handlers.py`，create_app 注册）：
  DomainError 族 HTTP 映射（NotFoundError→404、ConflictError→409、
  其余→400，响应体与 HTTPException 同形 `{"detail":...}`）；未捕获
  异常 500 固定脱敏 detail，服务端结构化日志只落异常类型与净化栈
  位置（原始异常消息/traceback 不落日志）并带 request_id 关联 +
  X-Request-ID 回填（ServerErrorMiddleware 层响应不经内层中间件）；
  HTTPException / RequestValidationError（422）不重新注册——既有
  契约不变；处理后异常继续上抛。
- 新增契约测试 `services/api/tests/test_api_observability.py`
  （21 项，含复审追加的 reason 净化与异常日志脱敏契约、终审追加的
  空注册表 fail-closed 与不透明长串拒绝契约；测试凭据
  形态字符串均为自造无效哨兵）。**边界**：仅为代码+仓库内测试口径，
  不等于 production_ready / release_ready / public_ready；未做生产/
  部署级验证，未启停容器/服务，未触碰 DB/Redis/voice/LiveKit/凭据；
  生产口径（provider-smoke 门 blocked 等）不变。验证命令与结果、
  source-to-test 映射见
  `docs/evidence/m14-246-api-observability/README.md`。单本地
  commit（复审修正 amend 原提交），不 push、不开 PR、不合并。

### M14-244 状态更新（current main provider-smoke 新鲜刷新——search 首次真实 pass，门整体仍 blocked）

- 基于 current main `6756ba9b`（PR #330 merge）执行 M14-242 遗留
  provider-smoke 阻塞面的新鲜刷新：preflight（exit 1，blocked）报告
  voice `not_ready/endpoint_absent`、search `ready`（200/9，上游
  brave/duckduckgo/google cse unresponsive，错误类 CAPTCHA/timeout）、
  llm `not_ready/transport_error`（11434 `/api/ps` 传输层失败、模型
  不驻留——相对 M14-222 的 llm ready 为环境回退）。
- 按预检选择性执行：search export 真实 **pass**（exit 0，11037ms，
  5 条合法 http 结果，单次零重试）——**M14-207 以来 search 冒烟首次
  真实 pass**，验证 M14-223 探针界对齐（10s→30s）消除工具性假阴性
  后上游部分恢复即可通过；llm 与 local-voice 诚实未执行（预检
  not_ready；边界禁启 Ollama/ASR/TTS/WSL/voice 服务）；aggregate
  诚实未执行（契约要求恰好三份单步证据，缺两份），failure-closeout
  如实落盘。
- 门结论不变：**provider-smoke 仍 blocked**；M14-209 聚合（voice
  pass / search fail / llm fail）仍是最近完整聚合与权威结论；本轮
  无新 `provider-smoke.json`（工具产物，不入库）。聚合解锁前置：voice（ASR/TTS 端点）
  与 llm（Ollama 端点/模型驻留）预检同时就绪后由显式切片全新三输入
  重跑。
- 零代码/脚本/配置变更（docs-only）；未复用旧 JSON、未重试、未调
  预算/超时；真实 provider 请求只经仓库 provider-smoke 工具（search
  恰一次）。验证：聚焦契约套件 **202 passed**（基线精确吻合）、
  ruff 0 个变更 .py 文件、`git diff --check` 干净、新增行卫生扫描
  credential 形态 1 命中（变量名占位符）/U+FFFD 0/本地绝对路径 0。
  单本地 commit，不 push、不开 PR、不合并。证据：
  `docs/evidence/m14-244-current-provider-smoke/README.md`。

### M14-243 状态更新（CI runner/action 稳定性钉定——ubuntu-24.04 + wrapper-validation v6）

- 防漂移钉定：GitHub 已公告 ubuntu-latest 于 2026-10-19 起向 Ubuntu
  26.04 迁移（actions/runner-images #14748 与 GitHub Blog 2026-09-17）。
  ci.yml 五个 job（web/api/docker/android/release-tools）与
  release-candidate.yml 单 job 的 runs-on 全部钉定 ubuntu-24.04；
  gradle/actions/wrapper-validation 升钉 v6（v4 为旧 node20 runtime
  主版本）。
- 契约测试同步扩展：test_workflow_actions_runtime.py 新增
  test_all_jobs_pin_ubuntu_24_04（参数化两 workflow，断言 job 集合与
  全部 runs-on 恒为 ubuntu-24.04，防新增 job 绕过钉定），
  WRAPPER_VALIDATION_MAJOR 升 6。
- 验证：全文件 **17 passed**（聚焦 3 passed）；ruff、compileall、
  `git diff --check` 通过；`rg "runs-on: ubuntu-latest" .github/workflows`
  与 `rg "wrapper-validation@v4" .github/workflows` 零命中；敏感值扫描
  0 命中。单本地 commit，不 push、不开 PR、不合并。证据：
  `docs/evidence/m14-243-ci-runner-pin/README.md`。

### M14-242 状态更新（current main release evidence——M14-241 后代码绑定门刷新，docs-only，非生产就绪声明）

- 基于 current main
  `82a8d02a6fe0c45785c9464fdf394cdcb05061d0`（PR #328 merge）刷新
  M14-219 之后已 stale 的代码绑定发布证据：M14-241 修改发布工具与测试，
  docs-only 例外不适用于该 runtime/test 变更。
- ci-main 换绑 main push run **37380086771**（5/5 success），并归档
  PR #328 head run **37379245926**（5/5 success）与 raw GitHub API
  身份链；release-check 在从零 Python 3.12 + Node 隔离环境真实重跑，
  **10/10 pass**，canonical 与工具产物逐字节一致。
- provider-smoke / long-soak / production-state 不重跑、不改写：provider
  仍为 M14-209 真实失败聚合，long-soak 仍为历史 pass 窗口，六个
  production-state 源按 bytes+SHA-256 原样 staging；复用校验 61/61。
- evidence-cockpit 在 tracked docs 修改前运行，代码绑定门 current；
  诚实结论 `cockpit_ready=false`、唯一 blocker
  `provider-smoke:blocked`、readiness pass=8 / blocked=1 / missing=2。
  `release_ready=false` / `production_ready=false` 不变，本切片不部署、
  不发布、不声明公网移动就绪。
- 验证：raw CI 26/26、复用证据 61/61、cockpit 14/14、最终契约 34/34、
  SHA 索引 57 文件 rehash bad=0 / coverage_delta=0、敏感值扫描 0 命中。
  证据：`docs/evidence/m14-242-current-main-release-evidence/README.md`。

### M14-241 状态更新（public device smoke HTTP 错误分类修复——最小闭环）

- 修复 `tools/android_release/public_device_smoke.py` 的错误分类：`HTTPError`
  继承 `OSError`，原先会被误归为 blocked 的
  `{stage}_network_unavailable`；现在请求返回与响应读取路径均优先映射
  既有稳定码 `{stage}_http_error`，普通 `OSError`/URI 错误/`ValueError`
  仍映射 blocked 的 `{stage}_network_unavailable`。
- 新增两个纯离线 transport 注入测试分别锁定 `HTTPError -> http_error`
  （404/503）与 `OSError -> network_unavailable`；零网络、零设备、
  零生产触碰。
- 验证：聚焦注入 3 passed / 36 deselected；目标测试文件 39 passed；
  ruff、compileall、`git diff --check` 通过。单本地 commit，不 push、
  不开 PR、不合并；本切片不声明公网移动发布就绪。证据：
  `docs/evidence/m14-241-public-device-http-error-classification/README.md`。

### M14-240 状态更新（当前公网移动证据缺口报告——M14-238 planner × 真实清单，docs-only，非就绪声明）

- 证据/缺口切片（worktree
  `ai-learning-os-worktrees/m14-240-public-mobile-evidence-gap`，分支
  `ops/m14-240-public-mobile-evidence-gap`，基于 current main
  `2005412c1be2085422196e3ad4f00ac6e33dd49c`，即 PR #326 merge/M14-239）：
  把已合并的 M14-238 计划器跑在**真实当前证据清单**上（gitignored
  `.verify/m14-240-public-mobile-evidence-gap/`（本机证据，不入库），源文件逐字节拷贝 +
  双侧独立 SHA-256 核验，manifest 只用相对 POSIX 路径），对 M14-237
  公网移动发布聚合门的六个证据角色出**文件面**缺口报告。
- 角色盘点结果：restore_preflight / edge_preflight / device_smoke /
  release_evidence 四角色 **present**（分别取 M14-236 快照
  verdict=blocked、2026-10-04 边缘 preflight exit 1 partial【仓库级
  出处锚点缺失，歧义如实报告】、M14-229 run 2 status=blocked、
  M14-219 release-check all_green=true 隔离环境）；cloudflare_preflight
  **null**（可选角色，工具从未真实 execute）；attestation **MISSING**
  （受约束人工签认从未产生，目录保持为空、无占位内容）。计划器
  **exit 1 / complete=false / blockers 恰
  `['missing-file:attestation']`**；出口语义复跑等价（同 blocker 集、
  角色事实与 replay 命令逐字段一致）。
- 边界：计划器只做文件面盘点（present/basename/bytes/SHA-256），
  **绝不解析子报告语义**；权威语义门仍是 M14-237——README 已如实
  列出各在场角色的语义事实（restore blocked、edge exit 1 +
  mobile_attestation pending、smoke blocked 且无 generated_at 字段、
  attestation 缺席），M14-237 回放时它们均会 blocker。本切片不声称
  任何公网移动就绪，不授权任何生产/设备/发布动作。
- 下一步闭合形式四组：(a) 外部 Docker 数据面恢复（他处所有）+
  新只读 preflight 至 healthy；(b) 仅健康生产后可再生的证据
  （edge preflight 至 exit 0/failed=0/attested、provider-smoke 完整
  聚合或 release-check 重导、公网 API 面部署后 device smoke 至
  passed）；(c) 真机/公网/语音/TURN/APK 人工 attestation（五项必需
  覆盖 + (basename, SHA-256) 锚定，不得代拟）；(d) 可选 Cloudflare
  真实 execute（凭据永不经 agent）。
- 验证（docs-only）：13 拷贝文件字节同一 + 哈希双侧一致；生成 JSON
  37 项断言全过（含复跑等价与报告脱敏）；`git diff --check` 干净；
  变更行 secret/本地绝对路径/Windows 用户名/U+FFFD 扫描零命中；
  docs-only 不跑 pytest。变更面恰 4 个 Markdown 文件（新证据 README
  `docs/evidence/m14-240-public-mobile-evidence-gap/README.md` +
  PROJECT_STATUS / ROADMAP / CHANGELOG 三台账）。

### M14-239 状态更新（Harmony 公开发布缺口证据回填——docs-only，非生产就绪声明）

- 纯文档证据回填：把 2026-10-05 M14-238H Harmony 公开发布缺口审计
  （基 `d41c9bf`）的权威 HMHarness 审计事实落入
  `docs/evidence/m14-239-harmony-public-gap-audit/README.md`，分级
  原样保持、不得弱化：**P0** AGC 证书/profile/密钥库缺失、无已签名
  HAP、`signing_configs_count=0`；**P1** Harmony HAP 公共分发 / AGC
  通道未验证；**P2** 真实设备与公共分发证据缺失。
- 先前审计观察到模拟器 `127.0.0.1:15566` 在线仅作上下文，本轮未
  安装、未验证任何应用；M14-237 门禁面向 Android APK，不能替代
  Harmony HAP 发布链路。
- 五份源工件（REPORT.md / summary.json / preflight_default.json /
  preflight_req.json / agc_gap.json）只读锚定 bytes+SHA-256；
  `production_ready=false`（reason `gap_report_is_not_release_readiness`）
  不变，不授权任何签名/上传/分发/发布动作。
- 验证（docs-only）：源工件哈希独立重算逐项核对；`git diff --check`
  干净；变更行 secret/绝对路径/用户名/U+FFFD 扫描零命中；仓库无既有
  docs/markdown 校验命令，如实注明未运行；不跑 pytest。

### M14-238 状态更新（公网移动证据编排计划器，plan-only 缺口报告）

- 新增 `tools/android_release/public_mobile_evidence_plan.py`：读一份
  manifest v1（角色路径相对清单目录），对 M14-237 六证据角色做文件面
  盘点（present/basename/bytes/SHA-256），产出脱敏 JSON+Markdown 缺口
  报告与精确引用（shlex.quote）的 M14-237 回放命令。
- 边界：不解析子报告语义（角色文件只读字节，垃圾内容零 blocker）、
  零子进程/网络/真机/容器/环境/凭据（ast 守卫）、报告零绝对路径；
  exit 0 complete / 1 blockers（missing/symlink/reparse/directory/
  empty/unreadable；可选 cloudflare 缺席不算）/ 2 invalid（shape/
  freshness/重复键/绝对或遍历路径/角色同目标，零报告写入）。
- 验证：聚焦 56 passed（固定时间+Store 注入）；`tests/android_release`
  354 passed / 4 skipped；ruff/compileall/`git diff --check`/敏感扫描
  通过。真实 CLI 演示（合成数据）：complete exit 0、缺 attestation →
  `missing-file:attestation` exit 1。证据：
  `docs/evidence/m14-238-public-mobile-evidence-orchestrator/README.md`。

### M14-237 状态更新（Public mobile release gate：公网移动发布聚合门——只读、fail-closed、聚合专用，把既有机器导出证据 + 受约束人工 attestation 合成为 public_mobile_ready 专门结论；绝不重复子工具探测语义，绝不伪造人工发布批准；含 supervisor Round-1 review 两项阻断缺陷修正）

- 工具+测试切片（worktree
  `ai-learning-os-worktrees/m14-237-public-mobile-release-gate`，分支
  `ops/m14-237-public-mobile-release-gate`，基于当前 main
  `e96640ab6d0780b07c5072c6db52c3cf62d1ec95`（PR #323 merge commit），
  本地 commit、不 push、不开 PR、不合并）：新增
  `tools/android_release/public_mobile_release_gate.py`——只读
  fail-closed 聚合门，显式消费六类输入并逐类校验：production
  restore preflight（`aios-production-restore-preflight/2`，
  `verdict=healthy` 才通过，`restore-required`/`blocked` 均 blocker）、
  public edge preflight（`aios-public-edge-preflight/1`，
  `exit_code=0 ∧ summary.failed=0 ∧ mobile_attestation=attested`）、
  Android public device smoke（`status=passed` + 其自带
  `evidence.files` 清单与同目录实际文件逐字节 SHA-256 复核，文件名
  拒绝路径穿越）、cloudflare ingress preflight 已脱敏报告（可选；
  `status=pass` + zone 与 edge 端点 host 归属域一致；本门绝不读
  凭据——可选凭据预检不变成秘密读取）、release evidence
  （**Round-1 缺陷修正：仓库既有权威导出器精确白名单**——①
  `provider-smoke-aggregate`（`services/api/app/ops/provider_smoke_evidence.py`）：
  tool `provider-smoke-evidence` + schema_version
  `provider-smoke-evidence-v1` + gate `provider-smoke`，voice/search/llm
  三槽位全部 executed=true 且 result=pass；② `release-check`
  （`services/api/app/ops/release_check.py`）：tool/gate `release-check`
  + all_green=true；任意其他 tool 字符串一律拒绝）、受约束人工
  attestation（版本/观察时间/有效期/观察者/结论/覆盖项/文件哈希
  七要素齐备；五项必需覆盖 4G/5G 实网、跨源 cookie、真实语音、TURN
  relay、APK 下载安装；`evidence_files` 至少与本门实际消费的输入
  (basename, SHA-256) 全等锚定——拒绝自声明）。时间语义
  （**Round-1 缺陷修正：评估时刻为锚**）：`evaluation_time` 可注入
  （CLI 真实当前 UTC、契约测试固定 UTC）；顶层 `generated_at` = 真实
  评估时间，`reference.evidence_frontier` = 机器报告 `generated_at`
  最大值（语义分离）；机器时间戳 > 评估时刻+300s 即 `future-timestamp`
  拒绝、`评估时刻−frontier > freshness` 即 `stale-frontier`（整批
  陈旧互相背书不放行）、每份机器输入距 frontier ≤ freshness、
  attestation observed_at ≤ 评估时刻+300s 且距评估时刻 ≤ freshness、
  valid_until ≥ 评估时刻；malformed/缺失时间戳的机器输入自带
  blocker 不放行。缺失/损坏/篡改/矛盾/过期/partial/blocked/白名单外
  一律 blocked（exit 1，blockers + 下一步只读命令逐条列出，命令参数
  取自既有报告；release-evidence 重建命令指向真实导出器）；
  symlink/reparse point/目录/零机器时间锚/naive 评估时刻/写出或重读
  校验失败一律拒绝（exit 2，零写入或清理半成品）。输出固定
  `human_release_approval="not-asserted"` 与
  `production_readiness="not-asserted"`（与 release authorization
  保守分离）。附带 `public_device_smoke.py` 最小增量（报告顶层
  `generated_at` 时间锚，+2 行零语义变化）。验证（修正轮全部重跑）：
  聚焦测试 39 passed；android_release 全包 298 passed+4 skipped；
  ops 全包 229 passed；全 tests 树 1621 passed+6 skipped；
  ruff/compileall/`git diff --check` 全过；pytest basetemp 置于
  仓库外。证据与完整验证矩阵：
  `docs/evidence/m14-237-public-mobile-release-gate/README.md`。
  未覆盖风险：真实六类证据的首次聚合运行尚未发生（工具本身零
  生产触碰，真实证据到位后由 operator 只读重放）；
  `mobile-exam-flow`/`mobile-harmony-pwa` 不在本门必需覆盖范围。

### M14-236 状态更新（当前生产 preflight 证据：PR #322 合并后 canonical checkout 上 supervisor 只读 preflight 快照——merged_at 后约 12m29s——verdict=blocked；仅证明 generated_at 时点状态，不授权恢复）

- docs-only 取证切片（worktree
  `ai-learning-os-worktrees/m14-236-current-production-preflight-evidence`，
  分支 `ops/m14-236-current-production-preflight-evidence`，基于当前
  main `7ab13940bede10a3971ee07a3ca2b878d5b5249c`（PR #322 merge
  commit，parents `eac1e09` + `72c424d`；本地 committer 时刻
  2026-10-05T04:03:19Z 与权威 GitHub merged_at 2026-10-05T04:03:20Z
  吻合），单本地 commit，不 push、不开 PR、不合并）：supervisor 以
  `tools/ops/production_restore_preflight.py` **只读模式**
  （`apply=False`）在 canonical checkout 新跑机器快照，时点锚定
  （UTC）：PR #322 merged_at 2026-10-05T04:03:20Z → 快照
  `generated_at` 2026-10-05T04:15:49Z（晚约 12m29s）——**合并后当前
  机器状态证据，且仅截至 generated_at 时点**。快照内容：schema
  `aios-production-restore-preflight/2`、Docker 29.8.1 可用、compose
  `config_ok=true` 零服务漂移、容器分类 **stack-absent**（必需在场
  0/6、`optional_services` 空）、api `127.0.0.1:8000` / web
  `127.0.0.1:3011` 均 closed、本地镜像缺
  `aios/minio:RELEASE.2025-10-15T17-29-55Z` /
  `aios/api:m14-211-production` / `aios/web:m14-193-production`、
  持久卷缺 postgres-data 与 minio-data、缓存卷缺 searxng-cache、
  **verdict=blocked**（blockers：local-image-missing、
  persistent-volume-missing:postgres-data / minio-data）。与 M14-235
  合并前快照逐字段一致（log 逐字节相同、JSON 仅 `generated_at` 一
  字段不同）——blocked 数据面状态跨 PR #321/#322 两次合并持续存在
  （仅就该时间区间的观察而言；两次合并均未触碰 Docker 数据面）；
  M14-235 仍是独立合并前快照，不改写、不弱化、不取代。
- 源工件只读锚定（canonical checkout gitignored
  `.verify/m14-236-current-machine-preflight/`（本机证据，不入库），本切片仅读取 + 独立
  重算哈希/字节数，未重跑 preflight；M14-235 归档工件只读重哈希核验
  与其记录一致、原样未动）：`machine-preflight.json`（工具产物，不入库） SHA-256
  `4f3f4be1c39750c1e44b31c0d525e04638e7d94da9b5c9bf368c516eccd15113`
  （3142 字节）；`machine-preflight.log`
  `96b5dec1d08704020be0d70ff4f898ba73aa936f5fae8f8eab2aa555ce1e9b85`
  （1607 字节）。本切片零 Docker 突变（未 pull/build、未 compose up、
  未做任何卷操作）、零生产动作、零 frpc/WSL/公网边缘触碰、零旧任务
  tracked evidence 改动、零代码/测试/workflow/infra/Docker 文件/
  `.gitignore` 改动；变更面恰四个 Markdown 文件。
- **当前生产阻塞边界**：本证据仅证明 2026-10-05T04:15:49Z 时点
  blocked——不授权恢复、不构成恢复进展、不证明 production
  readiness；此后任何时点机器状态须新一轮只读 preflight 重新确立、
  不得从本快照推断。生产恢复持续 blocked，直至外部 Docker 数据面
  恢复完成（经校验备份恢复 postgres-data/minio-data 持久卷，或完成
  显式全新安装决策并留证——绝不 compose up 静默建空卷；获准窗口
  重建 pin 自建镜像——工具与恢复路径绝不 pull/build）**且**新一轮
  只读 preflight 判 healthy；此前不得 compose up、不得生产恢复、
  不得做任何验收宣称。`production_ready=false` 不变。验证
  （docs-only）：源工件 SHA-256/字节独立重算并逐项核对 JSON/log
  事实；时间线锚点对照本地 git 与权威 merged_at；`git diff --check`
  干净；新增行敏感值/本机绝对路径/U+FFFD 扫描零命中。证据：
  `docs/evidence/m14-236-current-production-preflight/README.md`。

### M14-235 状态更新（生产状态漂移证据：M14-234 feature worktree 上 supervisor 只读 preflight 漂移快照——feature commit 后、PR 合并前——verdict=blocked；非代码回归，亦非合并后机器状态证明）

- docs-only 取证切片（worktree
  `ai-learning-os-worktrees/m14-235-production-state-drift`，分支
  `ops/m14-235-production-state-drift`，基于 PR #321 merge `eac1e09`
  （parents `2ad62a4` + `f5eea42`），单本地 commit，不 push、不开 PR、
  不合并）：supervisor 在 M14-234 feature worktree 上以
  `tools/ops/production_restore_preflight.py` **只读模式**
  （`apply=False`）复跑机器，时点锚定（UTC）：feature commit
  `f5eea42`（`f5eea421648d909aed010bfca6dd9d1283fc5905`，committer
  2026-10-04T12:19:18Z）→ 快照 `generated_at` 2026-10-04T17:17:45Z
  （晚约 4h58m）→ PR #321 merged_at 2026-10-05T03:29:01Z（权威 GitHub
  合并时刻，再晚约 10h11m）——**快照属合并前 PR 评审窗口观察，不证明
  合并后（当前）机器状态**。快照内容：schema
  `aios-production-restore-preflight/2`、Docker 29.8.1 可用、compose
  `config_ok=true` 零服务漂移、容器分类 **stack-absent**（必需在场
  0/6、`optional_services` 空）、api `127.0.0.1:8000` / web
  `127.0.0.1:3011` 均 closed、本地镜像缺
  `aios/minio:RELEASE.2025-10-15T17-29-55Z` /
  `aios/api:m14-211-production` / `aios/web:m14-193-production`、
  持久卷缺 postgres-data 与 minio-data、缓存卷缺 searxng-cache、
  **verdict=blocked**（blockers：local-image-missing、
  persistent-volume-missing:postgres-data / minio-data）——定性为
  **外部 Docker 数据面状态漂移，非 M14-234 或任何已合并切片的代码
  回归**（M14-234 健康 evidence 随 `f5eea42` 入库，快照晚于其入库
  时点，两次观察各自在其时点为真，不改写、不弱化）。
- 源工件只读锚定（M14-234 feature worktree gitignored
  `.verify/m14-234-supervisor/`（本机证据，不入库），本切片仅读取 + 独立重算哈希/字节数，
  未重跑 preflight）：`machine-preflight.json`（工具产物，不入库） SHA-256
  `5d59a343683a2bb24b95441746aa41881ccc35ca5333eca9868358bf14a6e91e`
  （3142 字节）；`machine-preflight.log`
  `96b5dec1d08704020be0d70ff4f898ba73aa936f5fae8f8eab2aa555ce1e9b85`
  （1607 字节）。本切片零 Docker 突变（未 pull/build、未 compose up、
  未做任何卷操作）、零生产动作、零旧任务 tracked evidence 改动、零
  代码/测试/workflow/infra/Docker 文件/`.gitignore` 改动；变更面恰
  四个 Markdown 文件。
- **当前生产阻塞边界**：本快照不确立合并后机器状态（当前状态须以
  新一轮只读 preflight 重新确立，不得从本快照推断）；生产恢复持续
  blocked，直至外部 Docker 数据面恢复完成（经校验备份恢复
  postgres-data/minio-data 持久卷，或完成显式全新安装决策并留证——
  绝不 compose up 静默建空卷；获准窗口重建 pin 自建镜像——工具与
  恢复路径绝不 pull/build）**且**新一轮只读 preflight 判 healthy；
  此前不得 compose up、不得生产恢复、不得做任何验收宣称。
  `production_ready=false` 不变。验证（docs-only）：源工件 SHA-256/
  字节独立重算并逐项核对 JSON/log 事实；时间线锚点对照本地 git 与
  权威 merged_at；`git diff --check` 干净；新增行敏感值/本机绝对
  路径/U+FFFD 扫描零命中。证据：
  `docs/evidence/m14-235-production-state-drift/README.md`。

### M14-234 状态更新（恢复 preflight 可选 search-profile 服务契约修复；真实机器七容器全健康复跑 verdict=healthy）

- 窄契约修复 `tools/ops/production_restore_preflight.py`（分支
  `ops/m14-234-restore-preflight-optional-search`，原基于 origin/main
  `9307918`，rebase 后基座为 M14-232 feature commit `c4dc3f4`——remote
  main merge `2ad62a4` 同树）：M14-231 五分类把每个 project label 容器计入必需集比对，
  线上七容器全健康（必需 `--profile local` 六服务 + 可选
  `--profile search` 的 searxng，同 project label）被误判
  `stack-partial` → `restore-required`，阻塞诚实生产验收。修复后五分类
  **只按必需六服务锚点**（`recovery.EXPECTED_STACK_SERVICES` 原样）
  判定：`OPTIONAL_PROFILE_SERVICES={"searxng"}`（与 compose
  `profiles: ["search"]` 声明源码契约双向锁定，绝不挂 local）单独上报
  于 `containers.optional_services`，任何形态不改变必需栈分类，未达
  健康仅提示 `optional-service-not-healthy:searxng`；未知多余服务照旧
  fail-closed `stack-partial`；必需缺失/不健康照旧 partial/degraded；
  空 optional 判定与 M14-231 逐分支等价（单测锁定）；`SCHEMA` 升
  `/1`→`/2`（containers 新增 optional_services/unknown_services）；
  只读面/阻塞集/`--apply` 守卫链/env/compose/镜像/卷/监听保护全部
  不变（源码契约照旧锁定零破坏性子命令、卷面唯一 ls）。
- 真实机器只读复跑（worktree 以相对路径引用 canonical env pin，原文件
  不复制、值不回显；本切片**零 Docker 突变**——运行前后 `docker ps -a`
  七容器 uptime 连续 38→39 min 无重启、三命名卷齐在，工具只发只读
  探测 + 客户端 compose config 渲染 + 回环 TCP/HTTP GET；`--apply` 未用、
  frpc/无关项目未触碰）：**exit 0 / verdict=healthy / blockers=[]**，
  必需 6/6 running-healthy、`optional_services={'searxng':
  'running-healthy'}`、api 8000 /health=200、web 3011 open、卷/镜像/env
  全就绪、公网边缘恒 uncertain（恢复后另走 §9 验收，`public_ready`
  口径不变）；报告 JSON 断言零 secret 零绝对路径。
- 验证：聚焦 `services/api/tests/test_production_restore_preflight.py`
  **47 passed**（M14-231 40 + 本轮 7：七容器全健康=healthy、可选停/
  不健康仍 healthy+显式提示、未知多余照旧 partial、必需缺失/不健康不
  放宽、纯函数边界与空 optional 等价性、searxng↔search profile 锁定）；
  ops/release 邻居 **719 passed / 1 skipped**（canonical venv Python
  3.11.15）；compileall、ruff、`git diff --check`、新增行（170 行）
  敏感值/本机路径/U+FFFD 扫描干净。证据：
  `docs/evidence/m14-234-restore-preflight-optional-search/README.md`
  （原始输出 gitignored `.verify/m14-234/`）（本机证据，不入库）。

### M14-232 状态更新（逻辑恢复前置检查：只读判定缺失持久卷能否安全由 M14-193 逻辑备份重建；真实机器实证 blocked 于持久卷已在场）

- 新增 `tools/ops/logical_restore_preflight.py`（分支
  `ops/m14-232-logical-restore-preflight`，基于 remote main merge
  `9307918`，worktree `m14-231-production-reuse`）：M14-231 实证两
  持久卷缺失后的**只读重建决策**工具——备份校验 fail-closed（位置仅限
  本/canonical checkout 的 gitignored artifacts/temp 且 canonical 根由
  `.git` gitdir 运行时推导、未批准 fail-fast 不遍历；symlink/junction
  全树拒绝；schema=`aios-backup-v1`、manifest 锚点 `381C4987…0612EC`
  与 M14-193 证据字面量交叉锁定、精确 30 表/41 行/4 文件/逐文件
  SHA256，env/compose 备份只做字节哈希永不解码）+ Docker 面仅
  version/volume ls/image inspect 三只读命令（复用 M14-231 probe）：
  任何查询失败 `docker-state-unreadable` 不下结论、任一持久卷在场
  `existing-data-must-not-be-overwritten`、必需镜像（aios/minio 自建
  锚点 + postgres:17-alpine，与 M14-231/compose 交叉锁定）缺失
  `required-image-missing` 绝不 pull/build、API/Web 就绪委托 M14-231；
  唯一放行形态 = 备份有效 + Docker 可读 + 两卷均缺 + 镜像齐备 =
  `ready-to-reconstruct`（exit 0）。输出 11 阶段 runbook（备份复核→
  镜像→卷缺失复核→显式且仅创建两命名卷→仅启 postgres/minio→alembic→
  `app.ops.cli restore`→完整性对账→既有恢复路径全栈→M14-231 preflight
  + 公网/语音验收）**永不执行**（无 --execute；源码契约测试锁定无
  破坏性子命令 token、无直接 subprocess）；日志/报告零 secret 零本机
  绝对路径（盘符/UNC 抹除）。
- 真实机器只读实证（本切片零 Docker/生产动作：未起停/创建/删除容器与
  卷、未 pull/build、未碰 frpc/无关项目）：备份侧有效（30 表/41 行/
  4 文件、锚点匹配、四文件哈希全过、位置批准，路径仅以仓库相对形式
  回显）；Docker 侧引擎可读（29.8.1）但**两持久卷现已重新在场**
  （`aios-m14-03-production-rehearsal_postgres-data`/`_minio-data` 均
  在 volume ls，searxng-cache 亦在场）、必需镜像均在场——终态
  **exit 1 / blocked / `[existing-data-must-not-be-overwritten]`**。
  任务书预期「backup-valid 但 Docker 不可用 → blocked」仅在实时状态
  仍如此时成立；M14-231 取证后机器状态已变化（Docker 恢复可用且卷被
  重建），本轮如实记录新状态，**绝不为凑 ready 而改动 Docker**——对
  在场数据的正确结论就是不要重建覆盖。
- 验证：聚焦 `services/api/tests/test_logical_restore_preflight.py`
  **41 passed**（合成备份 fixture + FakeRunner 全离线：放行形态/批准基
  边界/未批准 fail-fast/junction 与 symlink 三形态实测/备份校验全矩阵/
  Docker 三类失败 fail-closed/单双卷在场阻塞/镜像缺失/runbook 阶段
  覆盖/marker secret 全链路零泄漏/零绝对路径/源码契约/常量交叉锁定）；
  ops/release 邻居 **1010 passed / 1 skipped**（canonical venv Python
  3.11.15；3.12.13 聚焦亦通过）；compileall、ruff、
  `git diff --check`、新增行敏感值/本机路径/U+FFFD 扫描干净。证据：
  `docs/evidence/m14-232-logical-restore-preflight/README.md`（原始输出
  gitignored `.verify/m14-232/`）（本机证据，不入库）。诚实边界：本切片交付决策+分阶段计划
  能力，未重建任何东西；`ready-to-reconstruct` 仅离线测试覆盖（在本机
  制造该状态需删除现有数据卷，正是本工具禁止的变更）。

### M14-231 状态更新（生产恢复前置检查 + 守卫式 --apply；真实机器定位 stack-absent + 自建镜像全缺 + 持久数据卷全缺【Codex 评审修正轮】）

- 新增 `tools/ops/production_restore_preflight.py`（分支
  `ops/m14-231-production-restore`，基于 worktree 基座 `f814c101`，
  与 remote main merge `4b8ed1e0` 同树）：恢复前只读 fail-closed 分类
  ——env pin 九键形状（键名-only）、compose config + 六服务锚点漂移、
  镜像预检（自建锚点缺失阻塞 / registry 缺失仅提示）、**持久数据卷
  预检（Codex 评审修正轮）——`docker volume ls` 只读普查（绝不从容器
  状态推断）+ compose --volumes 声明核对，postgres-data/minio-data
  持久缺失即阻塞 `persistent-volume-missing:<key>`（up 会静默建空卷，
  空库绝不构成生产恢复；动作明确「不要执行 compose up/恢复：先经校验
  备份恢复数据卷或显式全新安装决策留证」，任何阻塞在场时恢复建议被
  抑制）、searxng-cache 缺失仅提示、volume ls/compose --volumes 查询
  失败与声明未分类/持久未声明均 fail-closed、命名约定 `<project>_<key>`
  与 M14-41 `minio_volume_adoption.VOLUME_NAME` 及 M14-46 证据卷名交叉
  锁定**、容器五分类（stack-absent/stopped/partial/degraded/healthy）、
  API/Web 监听交叉（listener-missing vs port-conflict，web stale 映射
  指向 M14-157 production_web_gateway）；公网边缘恒 uncertain（不阻塞
  不探测、绝不重启 frpc）；blocked/restore-required/healthy 三 verdict。
  守卫式 `--apply` 仅在 restore-required + 精确短语时纯委托既有
  `production_recovery.py`（dry-run 门 → enforce），本工具零 docker
  动作面（源码契约测试锁定，卷面唯一子命令 ls），绝不创建/删除卷或
  容器、绝不触碰无关项目。
- 真实机器只读 preflight（本切片未执行任何生产动作：零容器/零卷改动、
  frpc/uniterm-mysql 未触碰）：实证比「栈停了」更严重——AIOS 容器完全
  不在场（仅 uniterm-mysql）、全部 AIOS 镜像（自建 + registry）缺失、
  **全部 AIOS 命名卷缺失**（`aios-m14-03-production-rehearsal_postgres-
  data`/`_minio-data`/`_searxng-cache` 均不在 volume ls）、8000/3012 无
  监听、canonical env pin 九键齐全；终态结论 **blocked /
  `[local-image-missing, persistent-volume-missing:postgres-data,
  persistent-volume-missing:minio-data]` / exit 1**：若只重建镜像就
  up 会静默创建空生产数据卷（Codex 评审指出的缺口，已闭合）；恢复
  前置 = 数据卷决策（经校验备份恢复/显式全新安装留证）先行 → 获准
  窗口重建三自建镜像 → `restore-required` → 既有
  `production_recovery.py --dry-run` → enforce；公网 404 属公网边缘面，
  恢复后按 §9 `public_edge_preflight.py` + frpc status 独立验收，
  `public_ready` 口径不变。
- 验证：聚焦 `services/api/tests/test_production_restore_preflight.py`
  **40 passed**（首轮 31 + 修正轮 9：持久缺失阻塞且抑制恢复建议、
  缓存缺失仅提示、查询失败 fail-closed、既有卷放行 restore-required、
  未分类/持久未声明 fail-closed、local profile 缓存卷不声明为预期、
  命名约定、无破坏性卷命令、compose 卷名交叉锁定；FakeRunner/FakeProbe
  全离线）；ops/release 邻居 **712 passed / 1 skipped**（canonical venv
  Python 3.11.15）；compileall、ruff、`git diff --check`、新增行敏感值/
  本机路径扫描干净。证据：
  `docs/evidence/m14-231-production-restore-preflight/README.md`。

### M14-229 状态更新（Android 公网真机冒烟 focus 探针修复，launch 门真机实证通过）

- 修复 M14-214 链 focus 探针的两层 EMUI 10（HUAWEI MGA-AL00，Android
  10）取证缺陷：`dumpsys window windows` 完全省略
  `mCurrentFocus`/`mFocusedWindow` 行（windows 优先 + 仅焦点行全缺时回
  退一次完整 `dumpsys window`，外来包/null 焦点行在场不回退）；完整
  dump 焦点行带前导缩进（真机实测两/四空格）→ 两个正则 `^\s*` 容忍，
  归属过滤仍要求 `Window{…}` 载荷。fail-closed 门不变：3 个连续稳定
  非空 PID 采样 + 包名拥有焦点行，PID/UI-only 永不通过。
- 真机两轮验证（分支 `ops/m14-229-android-focus-probe`，基于
  content-current 基座 `7ef3d51`（PR #316 merge）；原基于 main
  `1746df06`）：run 1 过 install（stale debug 包已被外部清除）后
  launch 超时，只读诊断实证 PID 稳定、UI 全屏、焦点在本包，失败纯为
  缩进锚定；run 2 **launch 稳定门在 EMUI 回退路径真机通过**（3 采样
  package_window 全 true、PID 稳定、UI/screenshot/logcat 无阻塞），
  链最终 fail-closed **blocked / exit 2 / health_network_unavailable**
  ——只读探测证实公网主机只托管静态下载，AI Learning OS API 面未部署
  （`/aios/*` API 404，根 `/health` 为另一应用且 status 值不满足契约
  `"ok"`），外部缺失而非工具缺陷；`public_ready` 恒 false。完整 pass
  的剩余外部依赖：公网 API 面部署。
- 验证：聚焦 `tests/android_release/test_public_device_smoke.py`
  **36 passed**（M14-226 基线 28+8，TDD 先红后绿）；android 邻居回归
  **554 passed / 5 skipped**；compileall、ruff、`git diff --check`、
  新增行敏感值/本地路径扫描干净。证据：
  `docs/evidence/m14-229-android-public-device-focus-fallback/README.md`。

### M14-226 状态更新（Android 公网真机冒烟重试，install 阶段 blocked）

- 只读 adb 预检确认恰一台物理设备 `EYFBB22923201473`（HUAWEI
  MGA-AL00，authorized/online）在线后，零改动重跑 M14-214 公网冒烟链
  （分支 `ops/m14-226-android-public-device-retry`，基于 main
  `92c80ad`，默认有界/无重试/fail-closed 门与显式 serial 全部保持）。
- 相对 M14-214 offline 阻塞实质推进并全程留证：物理设备预检过 →
  公网 manifest 下载+契约校验过 → 公网 release APK（8029570B）单次
  下载 SHA256 匹配 → 完整 `verify_artifact` 门过（v2+v3、非 debug
  证书、badging 全等）→ 真机 replace-install 失败，最终报告
  **`device / adb_command_failed`（blocked）/ exit 2**；未 launch、
  未清 logcat、未做 UI/screenshot/logcat 证据与公共 API 探测。
- 只读根因（`pm path`+`adb pull`+apksigner 证书对比）：设备遗留
  2026-09-08 安装的 **debug 签名** `com.ailearningos.app`
  （`CN=Android Debug`）与公网 release 签名（`CN=AI Learning OS
  Release`）证书不同，同包名不同签名者 ⇒ `install -r` 被 Android
  确定性拒绝——外部设备状态而非 harness 缺陷，零代码改动，聚焦
  28 passed + Android 回归 546 passed / 5 skipped + compileall 通过。
- 边界保持：不 uninstall、不 pm clear、不重启 ADB、不触碰
  Docker/WSL/生产容器/代理；运行后设备 install 时间戳未变、仍在线；
  `public_ready=false` 为固定边界声明（非本次失败项）。证据：
  `docs/evidence/m14-226-android-public-device-retry/README.md`。
  剩余阻塞：需用户批准清除遗留 debug 安装（`adb uninstall
  com.ailearningos.app`）后重跑；设备连通性已不是阻塞。

### M14-233 状态更新（Harmony 可构建 unsigned 默认边界修复）

- 基于 `origin/main` `930791849...` 与 rebase 后 M14-230H
  `69d7a760...` 交付一个追加 commit：`apps/harmony/build-profile.json5` 恢复
  `signingConfigs: []` 且 default product 无绑定；preflight 默认 /
  `--expect-unsigned` 拒绝非空 `{name,type}` 半结构（该形状导致 hvigor
  clean 要求 `material`），同时保留额外键 fail-closed 秘密卫生；
  `--expect-signed` 与外部 `AIOS_HARMONY_*` 材料门不放宽；AGC gap
  当前 checkout 如实报告 `signing_configs_empty` +
  `product_binding_missing`。
- 验证：聚焦 preflight + AGC gap **85 passed**；全套
  `tests/harmony_release/` **799 passed, 1 skipped**；ruff `F,E9`、
  compileall、`git diff --check`、敏感行扫描干净。真实 preflight 为
  count=0 / `blocked_by_external_materials`；真实 clean release build
  通过，HAP 236292 bytes，SHA256
  `E49780730ED666C33BF47E0712EEED108363E1A8F60CD533E682331464489CB0`。
- R3 设备验证在安装门 blocked：`127.0.0.1:15566` 对 unsigned HAP 返回
  `no signature file`（hdc 进程 rc 0 但语义失败），未安装/未启动 UI、
  无请求计数或截图可声称；清理后 bundle 不存在、目标仍在线。未伪造
  签名或材料，不声称 signed HAP。证据：
  `docs/evidence/m14-233-harmony-unsigned-build-restore/README.md`。

### M14-230H 状态更新（Harmony Settings 一次性连接诊断）

- 基于 current main `7ef3d51c`（PR #316 merge）交付：SettingsPane
  「测试连接」从单端点 `/health` 文案直显改造为一次性双端点连接
  诊断——每次测试恰好一次 `getHealth` + 一次 `getAuthStatus`（各受
  AiosApi 既有 10s 超时约束，无重试/轮询），单端点三值判决
  （good/http_error/no_conn）映射四值闭集（ok/http_path_mismatch/
  network_unreachable/mixed），固定中文闭集文案展示（仅
  http_path_mismatch 可附加数字 HTTP 状态码）；URL 校验失败直接归入
  network_unreachable 且零网络请求。诊断仅由按钮显式触发（挂载/保存/
  改 URL 均不自动运行），运行期间两按钮禁用，`testing` 布尔防重入；
  绝不渲染响应体/异常对象/令牌/堆栈/内部路径，无 console/hilog。
- 新增源码契约测试 `test_harmony_settings_diag.py` **21 passed**
  （显式触发门/端点使用/闭集映射/无重试轮询/禁用态/泄漏边界七类）；
  邻居 `test_harmony_default_url.py` **6 passed** 零回归；全套
  `tests/harmony_release/` **798 passed, 1 skipped**（较 M14-228 净增
  21 = 新用例数）；新测试文件 ruff（默认规则 + `--select F,E9` 双
  口径）、py_compile、`git diff --check`、secret/本地路径/U+FFFD
  扫描干净。源码契约级验证，未做设备/模拟器运行；仍无 signed HAP，
  `production_ready=false` 不变。1 个本地 commit，不 push、不开 PR、
  不合并。证据：`docs/evidence/m14-230h-harmony-settings-diag/README.md`。

### M14-228 状态更新（Harmony 签名结构与 preflight value-free 契约）

- 基于 current main `1746df06`（PR #314 merge，rebase 后基座；原基于 b079692b）交付：`apps/harmony/
  build-profile.json5` 新增 value-free release signingConfig
  （仅 name/type 键，零材料/凭据）并绑定 default product；
  `tools/harmony_release/preflight.py` 默认模式从“空数组”收紧为 value-free
  契约：空数组或仅 name/type 的结构声明均合法，
  任何携带值/非对象条目 fail-closed 报
  `signing_config_carries_values`（只回显键名+索引，
  绝不回显值）；`--expect-signed` 语义与退出码不变，
  `signed_contract` 新增 `signing_configs_value_free`。
- 真实 checkout gap report 转变：`signing_structure` 维度
  failure→ok（exit 仍 2，blocked on 材料），首要
  next_action 前进为 `provide_external_signing_materials`；
  **明确声明：当前没有任何 signed HAP**，本切片
  未签名任何产物，未发明任何材料/凭据。
- 验证：聚焦 120 passed（preflight 59 + gap report 25 +
  agc_signing_preflight 36）、全套 tests/harmony_release
  777 passed + 1 skipped、ruff（`--select F,E9` 作用域；默认规则
  集存量 finding 非门禁）、compileall、
  `git diff --check`、secret/本地路径/U+FFFD 扫描干净。
  1 个本地 commit，不 push、不 PR、不合并。
  证据：`docs/evidence/m14-228-harmony-signing-structure/README.md`。

### M14-227 状态更新（Android 公共真机受控 remediation 重跑）

- 分支 `ops/m14-227-android-public-device-retry` rebase 至
  content-current 基座 `c3ca2ee6`（PR #315 parent，含 M14-226/M14-228
  条目；原基于本地 main `b079692b`），M14-226/M14-227/M14-228 台账
  条目全部保留。
- 在用户批准下执行 M14-226 Remaining Blocker 记载的窄范围修复：
  前置核验恰好一台授权物理设备 `EYFBB22923201473` 且其
  `com.ailearningos.app` 与 M14-226 诊断的 stale debug 安装逐字节一致
  （`CN=Android Debug` `740790e3...`、DEBUGGABLE、拉取 APK
  `da54763f...` 全等）后，`adb -s EYFBB22923201473 uninstall
  com.ailearningos.app` 为本切片唯一设备变更；其余包/设置/服务/ADB
  生命周期/Docker/WSL/代理零接触，before/after 包+证书证据全部留档。
- 原样重跑未改动的 M14-214 公共设备 smoke 链（同 serial、同 manifest）：
  下载/SHA-256/`verify_artifact`（v2+v3、非 debug 证书）复现通过，
  **真机 install 首次成功**（M14-226 blocker 清除；装后包与公共
  release APK 字节一致、证书 `CN=AI Learning OS Release`
  `b583ed9e...`），launch 45 秒稳定窗口未满足 → **failed/exit 1**
  （`launch / stable_process_window_timeout`），public API 探测未执行。
- 只读根因（harness 未改）：app 真实启动且无崩溃（proc 7724 存活、
  onResume、logcat 526KB 零 FATAL/ANR），完整 `dumpsys window` 的
  mCurrentFocus 即本 app，window-layout.xml 有 51 个本包节点与完整
  Compose UI；但 EMUI 10 固件的 `dumpsys window windows` 子命令不打印
  mCurrentFocus/mFocusedWindow 行，探针 package_window 条件结构性
  不可满足——固件 dumpsys 差异，非 artifact/签名/安装/应用缺陷；
  探针兼容性修复留待后续显式切片。
- 验证：聚焦 28 passed、邻居 `tests/android_release tests/android_smoke`
  546 passed / 5 skipped、compileall 通过（工具零改动）；`git diff
  --check` 与敏感值扫描干净。`public_ready=false` 恒定。1 个本地
  commit，不 push、不 PR、不合并。证据：
  `docs/evidence/m14-227-android-public-device-controlled/README.md`。

### M14-225H 状态更新（Harmony AGC 签名/分发 gap report）

- 交付只读 gap report 工具 `tools/harmony_release/agc_gap_report.py`
  （+25 项离线聚焦测试）：五维聚合（signing_structure /
  external_inputs / signature_evidence / agc_distribution /
  public_channel），闭集词汇（status/blocker code/next_action 常量表），
  `production_ready=false` 恒成立——gap report 不是发布就绪声明。
- **明确声明：当前没有任何 signed HAP**。签名证据维只做 lstat 存在性
  探测（symlink 拒认、零 HAP 字节读取），presence 不是签名判定；
  `signed_hap_generated=false`/`signing_performed=false` 恒成立。
- 真实 checkout 报告（exit 1）：结构失败（signing_configs_empty +
  product_binding_missing）为优先修复项；材料/凭据 env 全缺席；AGC
  分发与公开渠道为固定边界 blocker（upload/manifest/渠道演练均需运维
  真实凭据执行，agent 不代行）。
- 验证：聚焦 25 passed、全套 tests/harmony_release 773 passed +
  1 skipped、两个改动 Python 文件的 ruff/`git diff --check`/扫描干净。
  零材料读取、零子进程、
  零设备/生产/远端接触。1 个本地 commit，不 push、不 PR、不合并。
  证据：`docs/evidence/m14-225-harmony-agc-signing-gap/README.md`。

### M14-224 状态更新（local 语音恢复诊断切片）

- M14-224 基于 current main `465326d2`（PR #310 merge）交付
  `python -m app.ops.cli voice-recovery-diagnostic [--asr-endpoint]
  [--tts-endpoint] [--json]`：把 M14-222 实证的 preflight 输出缺口
  （voice not_ready 只给泛化建议 `start_externally_then_rerun`，操作者
  需人工翻文档拼恢复步骤）转换为 fail-closed 机器可读恢复指令——
  每引擎 listener 状态（复用 preflight `_voice_health_check`，测试交叉
  锁定输出全等，零第二套探测语义）+ manifest 事实源只读快照（引擎规格
  经 importlib 从 `voice_service_control.ENGINE_SPECS` 派生，工具缺席时
  builtin 回退如实声明 `engine_specs_source`）+ 选定恢复路径与必需动作
  （闭集：stopped→`controlled_start`（status 先行 + 受控 start，与
  `production_recovery.decide_voice_action` 唯一放行动作同轨）/ manifest
  在场→`status_verification_required`（不盲目 start）/ 其余失败→
  `external_investigation_required`（+service.log 指引）/ ready→重跑
  preflight）+ provider-smoke 阻塞固定因果链（预检 not_ready ⇒
  local-voice export 前置不满足 ⇒ 聚合要求三份全新证据 ⇒ 无新
  provider-smoke.json，M14-209 仍是最近完整聚合）+ 恢复后完整重跑序列
  （preflight → 三 export → aggregate，全新证据不复用旧 JSON）。
- 只读边界全部测试锁定：零子进程、零文件写入、零服务生命周期变更
  （不启动/停止 Docker/WSL/ASR/TTS/Ollama/CC Switch/代理/生产服务）、
  不读环境变量/secret（userinfo endpoint fail-closed 拒绝零泄漏）、
  不做 WSL `/proc` 探活（manifest PID 归属核验让渡给
  `voice_service_control status`）、stdout-only 非证据（报告恒带
  `production_ready=false`/`release_readiness_evidence=false` 自声明，
  release-readiness 门评估器拒收）；preflight/voice_service_control/
  production_recovery 与三个冒烟脚本判定逻辑零改动，不发明第二套生命
  周期管理器。
- 真实运行（2026-10-03T04:40Z，默认 loopback 端点，仅 `/health` 只读
  GET 非真实语音请求）：ASR 8010/TTS 8011 仍无监听、manifest 均不在场
  ——M14-222 阻塞形态仍在，双引擎 `controlled_start`、overall
  `voice_recovery_required`、exit 1 如实不通过；本工具不执行恢复。
- 验证：新契约测试 **31 passed**（零网络，含 ast 源码级只读守卫与
  socket 拨号禁令）；邻居测试 preflight+production_recovery **118
  passed**、evidence+两份 voice smoke 脚本 **136 passed** 零回归；
  ruff、`git diff --check`、敏感值扫描通过。证据：
  `docs/evidence/m14-224-voice-recovery-runbook/README.md`（11 工件
  bytes+SHA256，gitignored `.verify/artifacts/m14-224-voice-recovery-diagnostic/`（本机证据，不入库）
  含离线三形态演示与真实运行归档）。`release_ready=false`/
  `production_ready=false`/`public_ready=false` 不变。1 个本地 commit，
  不 push、不 PR、不合并。下一生产阻塞点不变：voice 引擎恢复后的完整
  三输入 provider-smoke 重跑聚合（后续显式切片）。

### M14-223 状态更新（provider-smoke search 预检/冒烟差异根因切片）

- M14-223 基于 current main `465326d2`（PR #310 merge）只读复核 M14-222
  tracked + raw 证据（gitignored 目录只读），定位「preflight search ready
  但真实 search 冒烟 fail（exit 1，11041ms）」差异根因：**代码侧探针
  超时契约不对称，由外部上游引擎劣化触发**——同端点同查询词下 preflight
  探针 30s 档（M14-115：聚合实测 10.3–18.5s）能等到慢聚合，冒烟路径
  `CloudWebProvider` 默认 10s 界必然超时（M14-209 10693ms/M14-222
  11041ms 两次同构真实失败；bing 引擎 timeout 20s、4 引擎 unresponsive
  构成 (10s,30s] 命中窗口；连接拒绝为亚秒级，已排除）。
- 最小修复：`infra/smoke_search.sh` 探针超时对齐 preflight search 档
  （import `SEARCH_PROBE_TIMEOUT_SECONDS`，单一事实源防字面量漂移），
  生产 `build_search_registry` 10s 默认不动（生产响应上限是独立决策）；
  新增契约测试锁定 import/传参形态并拒绝任何字面量硬编码。
- 任务边界许可的单次真实 search 冒烟（2026-10-03T01:14:45.578Z–
  01:15:06.142Z，20604ms，零重试）：30s 界内等到完整聚合（~19.6s——
  修复前同请求必 10s 超时，直接实证根因），失败形态变为「0 条合法结果」
  ——真实外部上游劣化，与 preflight `unresponsive_engines` 归因一致；
  剩余外部阻塞为 SearXNG 上游引擎健康（CAPTCHA/SSL/限流/超时）。
- 验证：聚焦+邻居 provider-smoke 契约 **202 passed**（M14-222 基线 201+1）、
  `test_search.py` 25 passed、ruff/`git diff --check`/新增行敏感值扫描
  全部干净。零服务 stop/start/recreate、零生产接触；无新的
  `provider-smoke.json`（工具产物，不入库），release-readiness 结论不变。1 个本地 commit，
  不 push、不 PR、不合并。证据：
  `docs/evidence/m14-223-provider-search-failure-root-cause/README.md`。

### M14-222 状态更新（current-main provider-smoke 新鲜刷新）

- M14-222 基于 current main `1971f2b7`（PR #309 merge，SSH fetch
  精确对齐，tracked-clean 起新 worktree）执行 M14-218 第 5 节预告的
  真实重跑；证据目录为 gitignored 新 UTC 目录
  `artifacts/temp/provider-smoke/m14-222/20261003T002318298Z/`
  （13 工件 bytes+SHA256 + SHA256SUMS，未复用任何旧 JSON）。
- preflight `--voice-mode local --json`（默认 loopback 端点 8878/
  8010/8011/11434，零 secret）overall **blocked**：voice
  `not_ready`/`endpoint_absent`（ASR/TTS health 无监听）；search
  `ready`（200/8 结果，上游 brave/duckduckgo/google cse/wikidata
  unresponsive）；llm `ready`（`aios-qwen3.5-9b-4096` 驻留）。
- 按预检就绪状态选择性执行：search export 真实 **fail**（exit 1，
  11041ms，「网络错误或超时」脱敏文案，单次未重试，与 M14-207/M14-209
  以来外部上游/网络根因口径一致）；llm export 真实 **pass**（exit 0，
  13043ms，12 chars + rubric achieved=[True,True]/confidence=1.0）——
  M14-218 预算修复（256→1024）后的首次真实端点验证，thinking-only
  误判未再现。
- 诚实未执行：local-voice export（voice 预检 not_ready，任务边界禁止
  启动 ASR/TTS/WSL/voice 服务）与 aggregate（聚合契约要求恰好三份
  单步输入）；blocked 原因与编排层两次调用笔误留档
  `failure-closeout.json`（工具产物，不入库）。无新的 `provider-smoke.json`（工具产物，不入库），M14-209
  聚合仍是最近一次完整聚合；voice 就绪后的完整三输入重跑聚合属于
  后续显式切片。
- 验证：聚焦离线契约测试（provider-smoke evidence/preflight + 三个
  smoke 脚本契约，basetemp 仓库外）**201 passed**；`git diff --check`
  通过；新增 tracked 行敏感值扫描干净。零服务 stop/start/recreate、
  零 secret 读取输出、零生产接触。`release_ready=false`/
  `production_ready=false`/`public_ready=false` 不变。1 个本地
  commit，不 push、不 PR、不合并。证据：
  `docs/evidence/m14-222-current-provider-smoke/README.md`。

### M14-221H 状态更新（Harmony current-main 无漂移证据收口，docs-only）

- M14-221H docs-only 收口：基于 current main `df3d9969`（PR #307
  merge），把 M14-220H verification-only 会话的结论固化为仓库证据。
  审计源为 gitignored `.verify/m14-220-harmony-current-main-no-drift/`（本机证据，不入库）
  （写入前独立复核 REPORT.md 与全部引用证据：锚点、空 diff、HAP 哈希
  `Get-FileHash` 复算、两份 preflight JSON 与退出码）。
- 核心结论：Harmony 面（apps/harmony、tools/harmony_release、
  tests/harmony_release）在 `b1f1a72..df3d9969` 区间 diff 为空——
  M14-213H 证据在 current main 代码等价；区间全部 30 个变更均在
  Harmony 面之外，故 748 测试套件与模拟器认证冒烟按规则不重跑。
- 固化的 M14-220H 运行时快照：unsigned release build exit 0、HAP
  235176 字节、SHA256
  `3019D5D0C457AFAA7DAC35E54184BDF902261F4D0E3471ACCADB16E35A2C3A45`；
  预检默认 exit 0 / `blocked_by_external_materials`（unsigned 边界），
  `--require-materials` exit 2 fail-closed；`hdc list targets` 只读
  `127.0.0.1:5555`。
- 边界：docs-only，不重跑构建/设备，不碰生产、Docker/WSL、ADB 生命
  周期、secrets、AGC 材料；不声称 `signedness_verified`、signed HAP、
  真机/公开发布、`release_ready`/`production_ready`/`public_ready`。
  1 个本地 commit，不 push、不 PR、不合并。证据：
  `docs/evidence/m14-221-harmony-current-main-no-drift/README.md`。

### M14-219 状态更新（current-main 发布证据刷新）

- 刷新面：区间 `dcb8d380..df3d9969`（8 commits / 23 files
  +1571/−63，M14-216 bash executor + M14-217 UTF-8 capture + M14-218
  smoke_llm 预算）使 M14-215 代码绑定证据 stale，基于 current main
  `df3d9969`（PR #307 merge）真实刷新。
- ci-main：远端 run **37070706211**（push@main@df3d9969，run_number
  753）5/5 jobs success；PR #307 身份链与 PR run 37053544037 5/5 一并
  raw 复核；`derive_ci_main.py`（工具产物，不入库） 24 断言全过。
- release-check：干净树从零隔离环境（uv venv CPython 3.12.14 +
  npm ci）真实重跑 `release-check-isolated`：**exit 0 /
  all_green=true / 10/10 pass**，api-test 5698 passed / 36 skipped /
  2 warnings，migration `0027_audit_chain`，local voice 17324 bytes，
  e2e 5 steps；canonical 与工具产物逐字节一致。
- 复用边界：provider-smoke 零重跑，保持 M14-209 真实失败聚合
  （voice pass、search/llm fail）；long-soak 历史窗口；production-state
  六源 hash 复核 61/61 checks。
- cockpit：exit 1 预期 fail-closed，cockpit_ready=false，唯一
  blocker provider-smoke:blocked，pass=8 / blocked=1 / missing=2；
  release_ready / production_ready / public_ready=false 不变。
- 边界：只入库 README 与三份台账，单 local commit，不 push/PR/合并；
  零生产/容器/设备/代理接触；canonical 在 gitignored `.verify`
  （SHA256SUMS 49 文件，ALL 34 CONTRACT CHECKS PASSED）。证据：
  `docs/evidence/m14-219-current-main-release-evidence/README.md`。

### M14-218 状态更新（provider-smoke LLM 默认预算修复，离线切片）

- 修复面：基于 current main `d689069`（PR #306 merge）把
  `infra/smoke_llm.sh` 简单探针默认 `max_tokens` 256 → 1024（仅在未
  显式设置 `LLM_SMOKE_MAX_TOKENS` 时生效）。256 有 M14-115 第 1 次与
  M14-209 两轮 thinking-only 空 content 误判实证；1024 是 rubric judge
  一直走的 gateway 生产默认（M14-115 显式 1024 得非空正文并通过
  rubric）；2048 有 M14-98 饱和 GPU >30s 超时实证，不采用。
- 语义边界：探针保持单轮请求——不新增 retry/fallback/预算自适应二次
  请求，空 content 一律 fail；显式覆写、timeout、num_ctx、错误脱敏与
  两段 probe 结构不变，gateway 生产 chat 默认不变。
- 验证（canonical venv，全部离线）：聚焦 `test_smoke_llm_script.py`
  **8 passed**（含新增禁止 retry/fallback 契约）；邻居 provider-smoke
  契约 **163 passed**；Ruff（`services/api/app services/api/tests`）
  全绿；`git diff --check` 与新增行敏感值扫描通过。
- 边界：本轮零真实 provider 请求、零生产接触；search 仍按 M14-209
  如实 blocked（根因在外部上游/网络/容器环境，本切片不处理
  Docker/SearXNG）；LLM 真实重跑必须等外部环境修复后由显式切片单独
  执行。不 push、不 PR、不合并，`production_ready=false` 不变。证据：
  `docs/evidence/m14-218-provider-smoke-recovery-readiness/README.md`。

### M14-217 状态更新（release-check UTF-8 capture）

- 修复面：基于 current main `4ac6988` 新增 `run_captured`，release-check
  子进程输出固定 UTF-8 + replacement 解码，避免 zh-CN Windows cp936 下
  reader 线程 `UnicodeDecodeError` 与输出退化为 `None`。
- 证据面：command、migration current、isolated migration 与 uvicorn log
  tail 检测 U+FFFD 并追加 replacement note；`redact_secrets` 仍为最终
  evidence/detail 边界，uvicorn 启动/关停语义不变。
- 验证：Ruff 全绿；新增契约 8 passed；release-check 三件套
  73 passed / 1 warning。第一次 full 8/10 的失败报告保留；修正两个测试
  子进程自身 UTF-8 I/O 声明后，第二次 full 在新工作区 exit 0、
  all_green=true、10/10 pass，api-test 5697 passed / 36 skipped /
  2 warnings。JSON 2489 bytes，SHA256
  `98a58ed4cb720b466767b086c25aa40a016688062a795f39b33ae3780943f990`。
- 边界：本地修复分支验证，未 push/PR/合并；不触碰 Docker、WSL、容器、
  生产、设备、代理。10/10 仍只是隔离本地门禁；provider-smoke
  search/llm、release-approval、turn-TLS 与 long-soak 历史窗口边界不变，
  `production_ready=false`。证据：
  `docs/evidence/m14-217-release-check-utf8-capture/README.md`。

### M14-216 状态更新（release-check bash executor 修复）

- 修复面：基于远端 current main `8d39772`（main CI run 36998129756
  五 job success 只读复核）新增 `app.ops.bash_executor`。`AIOS_BASH`
  显式优先且 fail-closed；Windows 排除 WSL launcher，扫描完整 PATH 的
  原生 bash 并可从 git 布局推导；POSIX/CI 保持 PATH 语义。
- 编排边界：`release-check-isolated` 在任何迁移、临时 API、10 项门禁前
  做 bash preflight；失败为单个明确 exit 2。解析结果注入 `api-test`
  的 `AIOS_BASH`，五个原失败测试模块统一复用。
- 验证：解析器/isolated/checklist **72 passed / 1 warning**；M14-215
  失败五模块 **180 passed / 2 skipped / 1 warning**；full isolated
  release-check exit 0，
  all_green=true，10/10 pass，api-test 5689 passed / 36 skipped /
  1 warning。报告 SHA256
  `8a1747edfc2789f664c3cd00bb98842afb97f509e0b65d5e5792192945446299`。
- 边界：本地修复分支验证，未 push/PR/合并；不触碰 WSL、Docker、容器、
  生产、设备、代理。release-check 本地 blocker 解除，但 provider-smoke
  search/llm、release-approval、turn-tls 与 long-soak 历史窗口边界不变，
  `production_ready=false`。证据：
  `docs/evidence/m14-216-release-check-bash-executor/README.md`。

### M14-215 状态更新（current-main 发布证据刷新，readiness fail-closed）

- M14-215 docs/evidence 切片：worktree
  `ai-learning-os-worktrees/m14-215-current-main-release-evidence`，分支
  `docs/evidence/m14-215-current-main-release-evidence`，基于 main
  `dcb8d380f761cadaada86bc6f1e6e3ee9cc45f2e`。因
  `e14d3f0..dcb8d380` 含 provider-smoke 工具/脚本/测试、API 运行时代码、
  Docker 打包面与 Android public-device smoke 工具/测试，代码绑定证据
  漂移，本轮真实刷新。
- ci-main：run **36989559053**（run_number 745，push@main@dcb8d380，
  completed/success）与五个 job API/Android/Docker/Release tools/Web 全部
  success；raw GitHub API 双响应与空 stderr 归档，11 项断言驱动派生
  canonical。
- release-check：干净 dcb8d380 树从零隔离环境 full 重跑，**exit 1 /
  all_green=false / 9/10 pass**；api-test 为唯一失败（25 failed / 5643
  passed / 47 skipped），其余九门通过。
  聚焦复现定位宿主 `C:\WINDOWS\system32\bash.EXE` 的 WSL relay 无法启动
  `/bin/bash`；按边界不修复 WSL/Docker Desktop/本机容器。
- 只读复用：M14-209 provider-smoke 真实失败聚合（voice pass、search/llm
  fail，M14-211 partial 无 aggregate 不 stage）、M14-106/M14-206 long-soak
  历史 pass、六源 production-state snapshot；54 项复用断言全过，gate JSON
  零手改。
- evidence-cockpit：exit 1 如实，`cockpit_ready=false`，blockers 恰
  `provider-smoke:blocked` 与 `release-check:blocked`；readiness
  pass=7/blocked=2/missing=2，`release_ready=false`、
  `production_ready=false`、`public_ready=false`。非 WSL 依赖聚焦契约测试 **444
  passed / 1 warning**。证据：
  `docs/evidence/m14-215-current-main-release-evidence/README.md`。

### M14-214 状态更新（Android public-device smoke，设备 blocked）

- 新增 fail-closed 公网 Android 物理设备冒烟工具与离线契约测试：物理
  serial 预检先于下载，manifest/APK/API 单次有界无重试，完整复用
  `verify_artifact` 语义后才安装，并收集包版本/签名、稳定进程窗口、UI、
  screenshot、logcat 与未认证 public API health/auth-status 证据；本地 APK
  删除仅显式 opt-in 且按 SHA256 精确匹配，报告恒为 `public_ready=false`。
- 离线验证：聚焦 28 passed；`tests/android_release tests/android_smoke`
  546 passed / 5 skipped；compileall 通过。
- 真实执行 blocked：目标物理设备 `EYFBB22923201473` 在 ADB 预检处保持
  offline，最终报告 `device / adb_command_failed`、exit 2；未下载/安装/
  启动/探测，移动真机清单保持未关闭。证据：
  `docs/evidence/m14-214-android-public-device-smoke/README.md`。

### M14-213H 状态更新（Harmony current-main 回归证据）

- docs-only 证据切片：分支
  `docs/m14-213-harmony-current-main-evidence`，基于 main `070b1f1`；
  HMHarness 实际执行 HEAD `b1f1a72`。两提交间 `apps/harmony` 零差异，
  当前 main 另有 local-voice 探针/测试/changelog 变更，因此只声称
  Harmony 代码树等价的 current-main 回归。
- 通过项：748/748 release suite（沿用前一会话，本轮未重跑）、unsigned
  HAP 573148 bytes、默认 unsigned preflight exit 0、签名材料门预期
  exit 2、模拟器/loopback auth smoke exit 0（11 ok / 1 expected skip /
  0 failure）。
- 早期续跑失败根因是 auth-smoke 子后端解释器缺少依赖，需要
  `AIOS_AUTH_SMOKE_PYTHON` 指向仓库 venv；不是产品回归。
- 边界：unsigned、模拟器/loopback-only、无 AGC 签名/真机/公网分发，
  不解除 release gate，`production_ready=false` 不变。证据：
  `docs/evidence/m14-213-harmony-current-main-regression/README.md`。

### M14-208 状态更新（provider recovery，preflight ready）

- M14-208 docs-only 证据收口（worktree
  `ai-learning-os-worktrees/m14-208-provider-recovery`，分支
  `ops/m14-208-provider-recovery`，base `9ffe723`，单 local commit，
  supervisor 审查与 remote 发布（push/PR/合并）在其后进行）。恢复前
  main CI run **36823521906** @ `9ffe723` 为 5/5 success；恢复序列备份
  canonical recovery env（SHA256 见证据），仅禁用第 12/13 行 HTTP/HTTPS
  代理槽位并保持九个 `PIN_KEYS`，复查无激活非空代理。一次漏 `-p` 的
  compose 尝试只产生从未启动的 `Created` 容器与同 project cache volume，
  已清理；正确 project 下仅 recreate searxng `8228aa70... → a2ebab6e...`
  并 healthy。Ollama alias `aios-qwen3.5-9b-4096`（num_ctx 4096）
  idempotent PASS 后以 24h keepalive 驻留（5.5 GB / 100% GPU）。
  Preflight 从 blocked（llm `model_absent`）到 pass 的两份 JSON 已按
  bytes+SHA256 锚定。preflight pass 不是 provider-smoke export/aggregate，
  `production_ready=false` / release readiness 语义不变；M14-209 必须
  fresh 执行三 export + aggregate。API/Web/DB/MinIO/voice 容器未被
  recreate 或 stopped。证据
  `docs/evidence/m14-208-provider-recovery/README.md`。

### M14-207 状态更新（current provider-smoke refresh，preflight blocked）

- M14-207 证据刷新切片（worktree
  `ai-learning-os-worktrees/m14-207-provider-smoke-refresh`，分支
  `ops/m14-207-current-provider-smoke-refresh`，base `32b15be6`，单 local
  commit，supervisor 审查与 remote 发布（push/PR/合并）在其后进行）。
  2026-10-01T05:41:59Z–05:42:19Z 只读
  preflight 结果 exit 1 / `blocked`：voice ready，search
  `upstream_failure`，llm `model_absent`。因此三 export 与 aggregate 均未
  执行，无新单步证据或 `provider-smoke.json`（工具产物，不入库），零 provider/生产生命周期
  变更。旧 M14-148 聚合（2026-09-26T01:12:09Z–01:14:14Z，三 pass）经
  schema/时间复核仅作历史对照，不复用为当前新鲜证据。离线契约测试
  306 passed；SHA256SUMS 全量复验与泄漏扫描见证据 README。未解决 blocker
  正是 search 上游网络修复与 llm 模型外部驻留，二者均超出本切片授权。
  证据 `docs/evidence/m14-207-current-provider-smoke-refresh/README.md`。

### M14-206 状态更新（current-main 发布证据刷新，PR #294/M14-205 后）

- M14-206 证据刷新切片（worktree `ai-learning-os-worktrees/
  m14-206-current-main-release-evidence`，分支 `docs/m14-206-current-
  main-release-evidence`，基于 main `e14d3f0`（PR #294 merge，执行前
  tracked-clean 三核验留痕），单 local commit，**不 push、不开 PR（任务
  书指令）**）。动因：M14-205 变更 release-tooling 代码与测试，自
  M14-185 基点 `8d52f00` 区间 **43 commits/58 文件**另含
  `services/api/tests/` 净增 19 测试与 web 变更——代码绑定门非
  docs-only 漂移，在当前 HEAD 真实重执行；**`services/api/app/`、
  requirements、alembic 区间零变更**（不声称运行时生产代码变化）。
  **ci-main**：只读 `gh api` 双查询归档 run **36814009797**
  （run_number 725，push@main@e14d3f0，success，五 job 精确集合 5/5
  全绿），断言驱动派生 canonical `8679c34b…`；**release-check**：从零
  隔离环境（uv CPython 3.12.14 + npm ci）干净 e14d3f0 full 重跑
  **all_green 10/10**，pytest **5650/36 in 296.11s**（较 M14-185/190 恰
  +19 的逐文件精确对账），canonical `3f60fbee…` 逐字节复核；
  **provider-smoke/long-soak 零重跑**只读复用（provider 同哈希
  `d589181e…` 且本轮原始输入在场逐份核验，复用时龄 5 天 3 小时如实
  披露、窗口早于 M14-193 滚动——滚动未触碰 provider 容器；long-soak
  同哈希 `d939c652…` 窗口早于切换与滚动）；六源 production-state 6/6
  MATCH 原样 staging。**cockpit：cockpit_ready=true、blockers=[]、
  pass=9/missing=2、staged 10/10 IDENTICAL**，两 code-bound 门 current
  （embedded/flag），not_pass_required 恰 [release-approval]（human-only
  缺席）、not_pass_optional 恰 [turn-tls]；**release_ready=false /
  production_ready=false 恒不变**。验证：聚焦九套件 444 passed（恰同
  M14-185/190）、契约断言 57 项全过、ruff + py_compile、秘密/U+FFFD
  扫描 0 命中、`git diff --check` 干净。零生产触碰（零容器/DB/MinIO/
  语音/secrets/Cloudflare/DNS/设备）；不是部署、不是审批、不是生产
  变更；no-infinite-refresh——仅下一个非 docs-only 合并触发下一轮。
  证据 `docs/evidence/m14-206-current-main-release-evidence/README.md`。

### M14-172 状态更新（Harmony install-gate 回归证据收口）

- M14-172 docs-only 证据收口（worktree
  `ai-learning-os-worktrees/m14-172-harmony-install-gate-evidence`，
  分支 `m14-172-harmony-install-gate-evidence`，基于 main
  `ea1f1cd`（PR #259 merge，精确基点））。PR #259（state
  MERGED，feature head `ea9e2ef`，merge-post main CI **5/5
  SUCCESS**）合入 `backend_smoke.py` install-gate 加固：install
  输出 fail-closed 解析（rc 0 一律不可信，未签名
  `no signature file` 命中 `install_output_error`）、post-install
  `bm dump` 存在性证明、纯前台守卫 `foreground_guard.py` +
  配套测试。supervisor 在 M14-170B 分支
  `verify/m14-170b-install-gate-regression`（**精确基于 merge
  commit `ea1f1cd`**）执行受控失败回归——本切片只落档事实：
  目标 `127.0.0.1:15566` 运行前后在线；未签名 HAP
  `entry-default-unsigned.hap` **220,008 bytes**、SHA256
  `402464CA37D2F697F9C043B5A6ACF863D2DCAAB4A016BAE0D197B8ADE59BA59F`；
  公共 API base `https://ndtool.cn/aios/`，host preflight **6/6
  matched**（health/auth_status/version 200，privacy/ops_snapshot/
  audit 401）；真实退出码 **1**、`status=failure`、failures 恰好
  一个 `install_output_error` detail `{signature: "no signature
  file"}`、`mutation_performed=false`、`verified_installed=null`、
  cleanup `not_required`、start/settings_ui/home_view/background/
  uninstall 全部 not_run、无 `settings_tab_not_found` 警告——
  未签名 HAP 被安装门禁 fail-closed 拦截，无伪造安装/启动成功；
  post-run `bm dump` 报 bundle 缺失（与拦截结论互证），tracked
  files 运行后 clean。交付：
  `docs/evidence/m14-170-harmony-install-gate/README.md` 唯一
  入库证据文件。验证：版本/措辞守卫（versioning sync、R1
  wording sweep）通过；`git diff --check` 干净；新增行
  secret/本地绝对路径/U+FFFD 扫描 **0 命中**。诚实边界：
  docs-only 证据收口——零生产/设备操作、零 secret 读写；本次
  只验证 smoke 门禁本身，**不创建 AGC 签名材料、不产出签名
  HAP、不声称 Harmony 生产分发就绪**（Harmony AGC 签名 HAP
  分发仍开放）；单次受控失败回归为时点证据。回滚 = 还原本
  commit。合并决策归 supervisor 审查（supervisor 审查与
  remote 发布在其后进行）。

### M14-167 状态更新（生产重启自愈证据回填）

- M14-167 docs-only 证据回填（worktree
  `ai-learning-os-worktrees/m14-167-reboot-selfheal-evidence`，
  分支 `m14-167-reboot-selfheal-evidence`，基于 main `9bbda837`
  （PR #256 merge = M14-166 证据收口合入，精确基点））。背景：
  M14-166 留下最大开放项「reboot 自愈尚未验证」；2026-09-28
  04:14 本地时间 supervisor 受控重启本机生产栈后全链自愈成立
  ——本切片只落档 supervisor 已验证事实，零生产触碰。落档事实：
  LastBootUpTime `2026-09-28 04:14:10`；恢复任务
  `AIOS-Production-Recovery` BootTrigger 自动触发（LastRunTime
  `04:14:27`、LastTaskResult `0`）；恢复日志
  `artifacts/recovery/recovery-20260928-041625.log` 记录镜像
  pin **9/9**、`compose up -d --no-build` 幂等、**6/6** profile
  服务 healthy、清理 stale voice manifest 并受控启动
  FunASR/CosyVoice、结果 OK（原文 gitignored 不入库）；重启后
  compose `aios-m14-03-production-rehearsal` **7 服务 healthy**
  （api/web/livekit/minio/postgres/redis/searxng），
  `127.0.0.1:8010/health` 与 `8011/health` 均 200；边缘自愈
  `AIOS-Edge-FRPC` LastRunTime `04:14:55`、State `Running`、
  LastTaskResult `267009`（`0x41301` 任务正在运行——长驻任务
  预期状态码，非失败），frpc PID `17324`（CreationDate
  `04:14:55`）全机**恰好 1 实例**且由计划任务持有，controller
  status `installed`——对照 M14-166 关闭条件（受控重启 + 恰好
  一个控制器持有实例 + 公网恢复）三项全满足，reboot 自愈验证
  **本项关闭**；公网回归 4 项全 200（`/aios/download` 20488
  bytes、`/aios/manifest.webmanifest` 669 bytes、`/aios/sw.js`
  7284 bytes、`/aios/health` 46 bytes，与 M14-166 逐一一致无
  漂移）。交付：`docs/evidence/m14-167-reboot-selfheal/README.md`
  唯一入库证据文件。验证：版本/措辞守卫（versioning sync、R1
  wording sweep）通过；`git diff --check` 干净；新增行
  secret/本地绝对路径/U+FFFD 扫描 **0 命中**。诚实边界：
  docs-only 证据回填——零生产变更、零 secret 读写，不重启/
  启动/停止任何生产服务；reboot 自愈为单次受控重启实证非持续
  保证；公网/健康检查为时点证据；**production_ready=false
  不变**——真实 4G/5G 清单、TURN/TLS+真实语音 E2E、Android
  签名 APK、Harmony AGC 签名 HAP、持续监控告警、长 soak 仍
  开放。回滚 = 还原本 commit。合并决策归 supervisor 审查
  （supervisor 审查与 remote 发布在其后进行）。

### M14-166 状态更新（公共 PWA + FRPC WSS 生产证据收口）

- M14-166 docs-only 证据收口（worktree
  `.claude/worktrees/m14-166-public-edge-evidence`（本机证据，不入库），分支
  `m14-166-public-edge-evidence`，基于 main `978efec`（PR #255
  merge = M14-165 合入，精确基点））。PR/CI 链：M14-164 通用
  PWA 下载/安装入口（PR #254 MERGED，final head `586dd629`，
  merge `f71796cf`，checks 5/5 SUCCESS）；M14-165 frpc WSS
  控制器（PR #255 MERGED，final head `eded4964`，merge
  `978efec`，checks 5/5 SUCCESS；merge-post main CI run
  `36345231051` head `978efec` conclusion SUCCESS，5/5 标准
  job SUCCESS）。落档事实（supervisor 复核）：M14-165 控制器
  direct/WSS 双窄 preflight 模式与 fail-closed 边界、token 只查
  元数据（内容不读不打印）、R2 中文 Windows schtasks 解码修复、
  R3 Windows 分支 pin、本地聚焦 59 passed + Ruff + py_compile；
  生产 preflight mode `wss`、server `ndtool.cn`、proxies
  `aios-public-web`/`aios-public-api`、输出无 token/secret；
  计划任务 `AIOS-Edge-FRPC` installed、Ready/Enabled、
  BootTrigger 短延迟、S4U、least privilege、marker
  `urn:aios:m14-155:edge-frpc-controller`、LastRunTime
  `1999/11/30`+LastTaskResult `267011`（boot 触发且安装后未
  重启，任务尚未运行——预期状态非故障）；既有 frpc 进程 PID
  `31256` 未被重启（启动 `2026-09-27 22:45:02` 本地时间）；
  公网回归 4 项全 200（`/aios/download` 20488 bytes、
  `/aios/manifest.webmanifest` 669 bytes、`/aios/sw.js`
  7284 bytes、`/aios/health` 46 bytes）——前三项即 M14-164
  PWA 入口公网实证。交付：
  `docs/evidence/m14-166-public-edge-persistence/README.md`
  唯一入库证据文件。验证：controller 套件 **59 passed**
  （canonical venv）+ 版本/措辞守卫（versioning sync、R1
  wording sweep）通过；`git diff --check` 干净；新增行
  secret/本地绝对路径/U+FFFD 扫描 **0 命中**。诚实边界：
  docs-only 证据收口——零生产变更、零 secret 读写，不启动/
  停止任何生产服务；**reboot 自愈尚未验证**（受控重启后恰好
  一个控制器持有 frpc 实例启动且公网恢复才关闭该项）；公网
  检查为时点证据非持续保证；真实 4G/5G 清单、TURN/TLS+真实
  语音 E2E、Android 签名 APK、Harmony AGC 签名 HAP、持续监控
  告警、长 soak 仍开放。回滚 = 还原本 commit。合并决策归
  supervisor 审查（supervisor 审查与 remote 发布在其后进行）。

### M14-163 生产激活证据回填状态更新

- M14-163 公共边缘安全头生产激活证据回填（docs-only 切片，
  worktree `m14-163-production-evidence`，分支
  `m14-163-production-evidence`，基于 main `e2a916a7`（PR #252
  merge = M14-163 契约切片合入，精确基点；PR #252 CI 5/5 绿））。
  事实（supervisor 于 2026-09-27 真实执行，本切片只落档）：
  远端 Nginx canonical 模板已部署（SHA256 `21d593cc…a660`，
  `nginx -t`/reload/active，回滚备份 SHA256 `359ac232…44f9`）；
  生产 API 镜像 `aios/api:m14-124-production` 不变、healthy，
  非敏感 env 键 `AIOS_CORS_ORIGINS`/
  `AIOS_AUTH_COOKIE_SAMESITE`/`AIOS_AUTH_COOKIE_SECURE` 生效
  （当前 env SHA256 `96fef7b1…0278`、备份 SHA256
  `02f5fc2d…9c5`，secret 值不回显）；公网复测 `/aios` 200、
  `/aios/` 301、`/aios/health` 200 三安全头全在，既有 `/`、
  `/health` 200 不受影响，边缘零 CORS；正式 preflight 终版
  （2026-09-27T12:49:21+00:00）自动检查 **6/6 pass**，`exit 3`
  仅因人工 mobile checklist pending；一次性验收账号已从生产
  PostgreSQL 删除（DELETE 1、复查 count=0），仓库外凭据文件
  清空（长度 0）。交付：`docs/evidence/m14-163-production-edge-hardening/README.md`
  唯一入库证据文件。验证：聚焦文档契约四套件（零网络）全过；
  `git diff --check` 干净；新增行秘密/本地绝对路径扫描 0 命中。
  诚实边界：docs-only 证据回填——零生产触碰；**生产已执行、
  自动验收通过、人工清单 pending**（不写 production ready）；
  生产纪律（compose 显式 `-p aios-m14-03-production-rehearsal`；
  Nginx 失败用备份回滚）落档证据 §7。回滚 = 还原本 commit。

### M14-163 状态更新

- M14-163 公共边缘安全响应头 + CORS allowlist 契约（模板/docs/tests
  对齐切片，worktree `m14-163-public-edge-hardening`，分支
  `m14-163-public-edge-hardening`，基于 main `63eb15a`（PR #251
  merge = M14-162 合入，精确基点））。问题（Codex 用 M14-162
  preflight 实测 `https://ndtool.cn/aios`）：app-https FAIL（`/aios`
  响应缺 HSTS/X-Content-Type-Options/Referrer-Policy——上游 Next
  未发、边缘未加）+ api-cors FAIL（预检缺 Access-Control-Allow-
  Origin，API 中间件已回 Methods/Credentials，根因 = 公共 origin
  未列入家机 `AIOS_CORS_ORIGINS`）。交付：边缘模板五个公共浏览器面
  location 各显式 `add_header ... always` 恒定三头（HSTS
  `max-age=31536000`、nosniff、strict-origin-when-cross-origin；
  按nginx add_header 继承规则逐 location 显式不依赖宿主、always
  覆盖 301/4xx；frp 隧道入口不加；不引入 CSP/框架策略头；**边缘
  零 CORS**）；runbook §3E 安全头契约段 + §8 公共拓扑 CORS
  allowlist 定版（`AIOS_CORS_ORIGINS` 显式含 `https://ndtool.cn`，
  运行时 env 重启生效，边缘只透传）+ Cookie 凭据纪律（受控
  credentials file 仓库外）+ §9 前置条件段。测试 +5 项全零网络
  （三头/覆盖完整性/frp 无头/零 CORS+无 CSP 逐行扫描/always 标志/
  runbook 关键句）。验证：nginx 套件 **23 passed** + 八套件合跑
  全绿；ruff（默认 + F,E9）全绿；py_compile 通过；
  `git diff --check` 干净；新增行秘密/本地绝对路径扫描 0 命中。
  诚实边界：模板/docs/tests 对齐——零生产变更、零凭据读写；生产
  生效待 Codex 执行（边缘 reload + 家机 env allowlist 落地重启
  API + 复跑正式 preflight）；回滚 = 还原本 commit。

### M14-162 状态更新

- M14-162 preflight 证书 DN 嵌套 tuple 格式化崩溃修复（工具/tests
  切片，worktree `m14-162-tls-cert-dn-format`，分支
  `m14-162-tls-cert-dn-format`，基于 main `630c228`（PR #250 merge =
  M14-161 合入，精确基点））。问题（Codex 实测）：新版 preflight 对
  `https://ndtool.cn/aios` 正式验收时 `tls_probe` 崩溃——
  `ssl.getpeercert()` 的 subject/issuer 是三层嵌套 tuple（DN（RDN
  集合）→ RDN → (key, value)），旧 `"=".join(part)` 对中层 RDN
  （元素为二元组非 str）抛 TypeError（实测 subject 单 RDN 单属性、
  issuer 三 RDN 含撇号值 `Let's Encrypt`）。交付：纯展示助手
  `_format_cert_dn`（单属性 `key=value`、RDN 间 `, `、多属性 RDN
  内部 `+`（RFC 4514）、空/缺失 → 空串、非二元组条目防御性跳过，
  任何证书形状不抛错）；`tls_probe` 与 `turn_tls_probe`（同款 bug）
  两处替换；TLS 验证与 fail-closed 语义零变更。测试 +4 项全零网络
  （真实嵌套形状/多属性/空/None/畸形/旧实现 TypeError 回归锚/
  tls_probe 端到端打桩——monkeypatch socket/ssl，零真实凭据）。
  验证：preflight 套件 **109 passed** + 邻域 edge/template 套件
  合跑全绿；ruff（默认 + F,E9）全绿；py_compile 通过；
  `git diff --check` 干净；新增行秘密/本地绝对路径扫描 0 命中。
  诚实边界：工具 bug 修复——零生产变更、零凭据读取；
  `https://ndtool.cn/aios` 正式 preflight 重跑仍待 Codex 执行；
  回滚 = 还原本 commit。

### M14-161 状态更新

- M14-161 公网 preflight 受控 base path 支持 + `/aios/health` 精确路由
  （工具/模板/docs/tests 对齐切片，worktree `m14-161-preflight-base-path`，
  分支 `m14-161-preflight-base-path`，基于 main `6d0f24f`（PR #249
  merge = M14-160 证据收口合入，精确基点；R2 落档的 basePath
  preflight 阻塞由本切片解除））。问题：对 M14-159/M14-160 同源路径制
  公共拓扑做正式 preflight 时 `--app-url https://ndtool.cn/aios
  --api-url https://ndtool.cn/aios/api` 在检查前即失败——工具是
  Round 4 origin-only 契约，无法验收生产实际拓扑；且工具探测
  `<api-origin>/health` 而公共拓扑只转发 `/aios/api/...` 到 API。
  交付：`public_edge_preflight.py` 端点解析升级 **origin + 受控
  base path**——白名单仅无 path/`/`/精确 `/aios`（canonical 无尾
  斜杠），白名单外 path（尾斜杠、深路径、dot segments、编码斜杠/
  反斜杠、双斜杠、任意前缀）与 userinfo/query/fragment 一律入口
  拒绝且不回显原文；`Endpoint.base_path`（默认空，根 origin 行为
  逐字不变）+ `origin` 永不含 base（CORS 语义）；探测契约——app
  base 拓扑探测精确 canonical `/aios`（非 `/`），api base 拓扑探测
  `/aios/health`、登录探测 `/aios/api/v1/auth/login`，CORS Origin
  恒为 endpoint origin；根 origin 端点行为不变。边缘模板新增
  `location = /aios/health` 精确路由（proxy_pass URI `/health` →
  frps API vhost + 本地 API `/health`，Host `api.internal.aios`，
  X-Forwarded-* 透传；精确匹配只接整串，不遮蔽 Web//aios/api//
  既有站点），location 清单五 → 六；runbook §3E/§9 落档公共
  preflight base path 契约与双形态验收命令。测试：preflight 套件
  **+26 项**、nginx 套件 **+2 项** + 清单六项锁 + runbook needle
  4 项。验证：两套件合跑 **123 passed** + 邻域 edge/template 套件
  合跑全绿；ruff（默认 + F,E9）全绿；py_compile 通过；
  `git diff --check` 干净；新增行秘密/本地绝对路径扫描 0 命中。
  诚实边界：工具/模板/docs/tests 对齐——零生产变更（不触碰 VPS/
  远程/Docker/env/secrets）；边缘 nginx 生产 reload 与
  `https://ndtool.cn/aios` 正式 preflight 执行均待 Codex 按分工
  执行；不构成 production_public_ready；回滚 = 还原本 commit。

### M14-160 状态更新（公网边缘生产证据收口）

- M14-160 公网边缘生产证据收口（docs-only 回填切片，worktree
  `m14-160-public-edge-closeout`，分支 `docs/m14-160-public-edge-closeout`，
  基于 main `25bba2cb8c6ab7a12a41014e74a8d139a951dd73`（PR #248
  merge = M14-160 healthcheck 配置切片合入，精确基点））：supervisor
  于 2026-09-27 真实完成公共边缘上线，本切片把证据落档并新增
  runbook §3F 与 tracked 证据
  `docs/evidence/m14-160-public-edge-closeout/README.md`。核心事实：
  生产 Web 镜像 `aios/web:m14-160-public-edge-beta`
  （`sha256:9f42d0e5…`）容器 `cb32feb1d386…` running+healthy（root
  与 `/aios` 构建双健康）；API 未变更 healthy（
  `aios/api:m14-124-production`，容器 `77bb87569d98…`）；恢复
  dry-run+enforce pin 9/9 六服务健康跳过 `up`；env 备份/当前
  SHA256 `211F95AB…`/`02F5FC2D…`（不回显）。frpc 14:29 启动
  （Web→3012、API→8000，内部标签 `app.internal.aios`/
  `api.internal.aios`）、远端 frps PID 335753（7000/8080 在线）；
  **部署源更正**：M14-159 目录 110 字节残片无效，部署源为仓库模板
  `infra/edge/nginx.public-base-path.example.conf`（SHA256
  `18B5DDE2…`，与远端逐字节同哈希）；远端切换 19:08 +08（ndtool
  `627ca884…`，双备份，`nginx -t` 过、reload 成功）。公网验收：
  `/aios`、`/aios/login` 200、斜杠 301 归一化、`/aios/_next/…`
  引用、woff2 200 `font/woff2`、privacy/providers 401 Bearer +
  `X-Request-Id`；既有站点前后不变。语音委派时点：FunASR running
  `/health` 200（SenseVoice CPU 已载入）；CosyVoice 模型加载中
  `/health` 503——**R2（supervisor followup，PR #249 审查轮）终态
  `/health` 200**（模型 `Fun-CosyVoice3-0.5B-2512` 加载完成，
  loopback 8011 只读复核一致；503 保留为历史快照）。验证：PR #248/
  main CI 五 job 全绿 +
  容器/端点/三处 SHA256 只读复核一致 + 聚焦文档契约测试四套全过 +
  `git diff --check` 干净 + 新增行秘密/绝对路径/U+FFFD 扫描 0 命中；
  R2 追加 basePath preflight 阻塞落档——`public_edge_preflight.py`
  端点解析 origin-only（Round 4 防凭据加固，带 path 入口即被拒，
  测试负例锁定）+ 探测路径固定 origin 相对，对 `/aios` 路径制入口
  结构性不可用（传裸 origin 只探测到既有站点自身，只读实测假阳性），
  解除需独立工具切片；四套件复跑 40 passed。
  诚实边界：docs-only 回填、零部署零生产触碰零 secret；§9 自动
  preflight 对路径制入口结构性被阻塞 + 人工 4G/5G 清单未执行，
  不宣称公共 Beta 公网生产可用；
  push 并开 PR 交 Codex 审查合并（本切片不合并）。

### M14-160 状态更新

- M14-160 Web 容器 healthcheck 对齐 basePath 构建（配置/docs/tests
  对齐切片，worktree `m14-156-edge-rehearsal`（目录名历史沿用），分支
  `m14-160-public-web-healthcheck`，基于 main
  `477f1d6a4c3028362e0685cd1170c2987f49b0ab`（PR #247 merge = M14-159
  合入，精确基点），单 local commit，不 push、不开 PR（任务书指令））。
  问题（supervisor 实证）：M14-159 生产切换后镜像
  `aios/web:m14-159-public-edge-beta` 的 `/aios` 与 `/aios/login` 均
  200、Next Ready，但 Docker health unhealthy——compose web healthcheck
  固定探测 `http://127.0.0.1:3000/`，basePath=/aios 构建下 `/` 是 404。
  交付：Dockerfile run stage 固化非敏感 runtime env
  `AIOS_WEB_HEALTH_PATH=${NEXT_PUBLIC_BASE_PATH:-/}`（构建期
  normalizeBasePath 白名单 fail-closed：空→`/`、恰 `/aios`→`/aios`、
  其他值构建期抛错镜像不产出）+ compose healthcheck
  `wget ...$${AIOS_WEB_HEALTH_PATH:-/}`（`$$` 转义由容器内 shell 展开
  镜像 ENV，宿主不插值无注入面；env 未设 shell 回落 `/`）；root 默认
  行为逐字不变；compose environment 无 override 入口。**R1（PR CI 审查
  修正，amend 同一 commit）**：rc-smoke compose web healthcheck 同步
  同一 `$$` 命令（逐字一致契约保持）；`PRODUCTION_FILE_PINS` 第四次
  显式更新 docker-compose.yml pin（`cc735ffc…` → `b003d0fe…`，
  pin-history 追加 M14-160 口径），修复 CI 三项失败（healthchecks
  逐字一致/pin 击穿/渲染 parity）。测试新增
  `test_web_healthcheck_base_path.py` 21 项（ENV 推导/`$$` 展开/root
  回归锚/basePath/非法值 fail-closed/纵深防御/无 secret）。验证：新
  套件 21 passed + rc-smoke 59 passed + 邻域七套件，九套件合跑
  334 passed + 4 skipped（渲染 parity 经 `docker compose config` 真渲染
  零容器启动；外部 basetemp
  `<仓库盘>/.pytest-tmp/m14-160-public-web-healthcheck`）；ruff +
  py_compile + `git diff --check` 全绿；新增行秘密/绝对路径扫描 0 命中。
  诚实边界：配置/docs/tests 对齐——不触碰生产容器（Beta 容器 unhealthy
  需 supervisor 按新机制重建后恢复）、零 Docker、零 secret、不构成
  production_public_ready；回滚 = 还原本 commit。

### M14-159 状态更新

- M14-159 公共 Web base path（配置/docs/tests 对齐切片，worktree
  `m14-156-edge-rehearsal`（目录名历史沿用），分支
  `m14-159-public-web-base-path`，基于 main
  `9af4087b61b62d5e586512dd67c7d24dd8264bbe`（PR #246 merge = M14-158
  合入，精确基点），逐 round 各一个 local commit（R1 实现 + R2 CI pin
  修复 + R3 重定向环修正），不 push、PR #247 由 supervisor 掌握）：
  supervisor
  云/网络外检实证 **8443 公网不可达、443 已有可达公共 HTTPS 服务**——
  公共 Beta 入口定为同域路径 `https://ndtool.cn/aios`（无尾斜杠
  canonical；斜杠形态 `/aios/` 由边缘 301 归一化；Web/API 同源，
  API 展开 `https://ndtool.cn/aios/api/v1/...`）。交付：web 构建期
  `NEXT_PUBLIC_BASE_PATH` 结构化校验（空 = 根路径构建不变；唯一非空值
  恰为 `/aios`，其余构建期 fail-closed）+ `basePath` 接线 + `api.ts`
  401 跳转 `LOGIN_PATH` 化（全仓导航审计：唯一绕过点）+ Dockerfile/compose
  构建期注入；边缘新增 Nginx **location 片段**模板
  `infra/edge/nginx.public-base-path.example.conf`（`= /~!frp` WS→frps
  7000 既有行为、`= /aios` canonical 入口直接代理零重定向、`= /aios/`
  301 归一化、`^~ /aios/api/` 尾斜杠 proxy_pass 剥
  `/aios` + Host `api.internal.aios`、`^~ /aios/` 无 URI 原样保留 +
  Host `app.internal.aios`；结构上不可遮蔽既有站点/`/api/v1/`/静态）；
  frpc 模板 customDomains 追加同名内部 vhost；runbook §3E 落档公共契约
  （精确 URL + 构建参数组合 + MSYS 路径转换坑提示）。测试：新增
  test_public_edge_nginx_base_path 16 项（nginx 匹配语义仿真/不遮蔽/
  跨工件对齐/构建契约锁定）；templates/prepare/controller 断言同步。
  验证：web vitest **38 passed**、tsc、eslint 0 errors（既有 warning
  基线不变）；`/aios` 生产构建产物引用 `/aios/_next/`（根 `/_next/`
  0 命中）+ API base 内联 + rewrite source 自动前缀；默认构建根路径
  不变；七套件合跑 **336 passed + 3 skipped**（外部 basetemp）；
  ruff（默认 + F,E9）全绿；`git diff --check` 干净；新增行秘密/绝对
  路径扫描 0 命中。**R3 修正（supervisor 阻断反馈）**：Codex 冒烟实证
  Next 16.3.4 对 `/aios/` 308 → `/aios`，与模板原 `= /aios` 301 →
  `/aios/` 互逆构成公共重定向环——canonical 入口改为无尾斜杠 `/aios`
  直接代理、`= /aios/` 单向 301 归一化（`^~ /aios/api/`、`^~ /aios/`
  前缀行为不变），模板/tests/runbook/台账同步（套件 16 项）。
  诚实边界：**非公网部署、非 production_public_ready、
  本地/彩排/Caddy vhost/回环网关行为不变**；回滚 = 还原本 commit。

### M14-158 状态更新

- M14-158 公网边缘 Web 目标对齐 3012（配置/docs/tests 对齐切片，分支
  `m14-158-public-edge-web-target`（复用 m14-156 worktree 目录，基于
  main `737d3fc103eebcc43283ba1fb8b55d9267681d0d`（PR #245 merge =
  M14-157 合入，精确基点），单 local commit，不 push、不开 PR）：
  M14-157 网关已验证 `127.0.0.1:3012` → 生产 web:3000 返回 200、既有
  3011 Docker Desktop host 转发 stale——本切片把全部**渲染/文档化未来
  公网 Web 目标**的路径统一为 3012：frpc.windows.toml.example
  localPort 3012 + 注释、prepare manifest 样板 web_port 3012、
  public_edge_rehearsal 默认 HOST_WEB_PORT 3012（--host-web-port 覆写
  保留）、彩排模板/注释、runbook §3C/§5.2、研究文档 frpc 骨架与当前
  边界（明确 3011 不再作为本机公网目标；M14-156 历史证据 39998 措辞
  原样）。测试锁定新默认（templates/prepare/package/controller/
  rehearsal 五套件）。验证：七套件合跑 **401 passed + 3 skipped**
  （含 gateway 79 + rehearsal 74，外部 basetemp）；ruff（默认 + F,E9）
  全绿；py_compile 通过；`git diff --check` 干净；新增行秘密/绝对
  路径扫描 0 命中。诚实边界：**非公网部署、非 production_public_ready、
  不改生产边缘设计**；监控域 3011 端点与 env.production-recovery
  AIOS_WEB_PORT=3011 未触碰（独立评估）；零 Docker 零生产变更。

### M14-157 状态更新

- M14-157 生产 Web 回环网关 controller（实现切片 Round 1，分支
  `m14-157-production-web-gateway`（复用 m14-156 worktree 目录，基于
  main `56004dda68d2daf051087df9d3fbadbddda86104`（PR #244 merge =
  M14-156 合入，精确基点），单 local commit，不 push、不开 PR）：
  supervisor 实证生产 Web 容器
  `aios-m14-03-production-rehearsal-web-1` 在
  `aios-m14-03-production-rehearsal_default` 网络健康，但既有 host
  映射 `127.0.0.1:3011` 对 Docker Desktop 呈 TCP 空应答（API 8000
  正常）——交付 `tools/ops/production_web_gateway.py`（纯标准库
  plan/status/install/uninstall，默认 plan 零写入零探测零 Docker）+
  `infra/edge/production-web-gateway/Caddyfile.example` + 63 项聚焦
  契约测试：pinned Caddy（与边缘模板同 digest）加入生产 compose 网络
  `Caddy :80 → web:3000`，唯一发布 `127.0.0.1:<host-port>:80`（默认
  3012，封锁 3011/8000/39443 与生产 compose 全部 host 位）；所有权
  标签 + restart unless-stopped；双要素确认门、preflight 五门
  fail-closed（docker/网络/Web healthy/端口/config-dir 契约）、同名
  容器绝不覆盖、装后 inspect 精确复核 + GET / 必须 200（失败不自动
  删除）、status 只读四分类、uninstall 只删精确自有容器（配置目录与
  证据保留）、docker argv 白名单（无 stop/restart/recreate 面）、
  证据 JSON+MD 原子写 `production_public_ready=false` 恒不变、
  Runner/Prober 注入（测试零真实 Docker 零网络）。**R1（supervisor 三项
  修正，amend 进同一 commit）**：bind mount 装后精确校验补齐（install
  source 精确核对、status 无 config-dir 时形状校验 + 明示未精确验证、
  证据只记脱敏事实）、evidence-dir 路径链符号链接防线（显式+默认）、
  docker argv 白名单 RealRunner 运行时强制（五前缀外 126 拒绝、超时
  124/缺省 127 无 traceback）。验证：新套件 63→**79 passed** + 邻域
  public_edge_rehearsal 74 passed；ruff/py_compile/`git diff --check`
  全净。诚实边界：本地回环恢复
  路径——不修复 Docker Desktop、不暴露公网流量、不改生产边缘设计；
  开发回合零真实执行；production_public_ready=false 不变。runbook
  新增 §3D。

### M14-156 状态更新

- M14-156 公网边缘本地彩排 supervisor（实现切片，分支
  `m14-156-edge-rehearsal`（独立 worktree，基于 main
  `b8db6ffa8c9f4ab858c846464b5a9990232d18e4`（PR #243 merge = M14-155
  R2 合入，精确基点），单 local commit，不 push、不开 PR）：新增
  `tools/ops/public_edge_rehearsal.py`（纯标准库；plan/execute/cleanup/
  status，默认 plan 零变更）+ `infra/edge/rehearsal/` 四模板 +
  `services/api/tests/test_public_edge_rehearsal.py`，把 M14-153/154/155
  的可渲染部署包推进为**可执行的本地回环彩排**（Caddy → frps → frpc →
  host.docker.internal 的家机 API/Web，Host 标签 .localhost 彩排域，
  唯一 host 发布 127.0.0.1:39443）。fail-closed：双要素确认门（短语 +
  --execute，缺一即零副作用非零退出）、只读 preflight（docker/compose/
  家机目标/端口/work-dir 契约五门）、一次性 token 0600 文件绝不打印、
  渲染自检（TLS force/token 文件/双标签精确集/回环高位发布/digest pin）、
  成败恒定 scoped 清理（只按本项目精确标签，绝不触碰生产彩排栈或任何
  其他项目）、证据 JSON+MD 原子写（public_ready 恒 false）、Docker/探测
  全部经注入 Runner/Prober（测试零真实 Docker 零网络）。验证：新套件
  52 passed + 邻域五套件合跑 300 passed + 3 skipped（外部 basetemp）；
  ruff/py_compile/`git diff --check` 全净；新增行秘密/绝对路径扫描
  0 命中。诚实边界：开发回合从未真实执行 Docker 彩排（全部为注入 fake
  的离线契约验证）；彩排 HTTP-only/loopback-only，通过 ≠ 公网生产可用。
  runbook 新增 §3C；研究文档快照刷新 2026-09-27（frp 109,639★ /
  pangolin 22,930★ AGPL-3 商业双许可 / newt 1.17.0 / chisel v1.12.0 /
  rathole v0.5.0-2023 / gost v3.3.0 / cloudflared 2026.9.3 / Headscale
  44,144★ v0.29.4——结论不变：frp+Caddy 生产主路径）。**R1 修正
  （同一 commit amend）**：mutated 提前至 mkdir 成功后（render 失败
  也进 scoped 清理）、status 对 network ls fail-closed、work-dir/
  evidence-dir 符号链接防线升级为路径链逐组件检查；R1 后验证：新套件
  58 passed + 六套件合跑 306 passed + 3 skipped，ruff/py_compile/
  `git diff --check` 全净。

### M14-152 状态更新

- M14-152 current-main 发布证据刷新（证据/docs-only 切片，分支
  `ops/m14-152-current-main-release-evidence`（复用 m14-151 worktree，
  基于 main `7438227ce1cd1a8059ef621293ba195e4896ce11`（PR #239 merge
  = M14-151 release-approval-draft 合入，精确基点 = 直连 fetch 核验的
  origin/main），单 local commit，不 push、不开 PR（任务书指令））：
  M14-151 引入真实运行时代码（release_approval_draft 工具 182 行 +
  `_eval_release_approval` DRAFT 保留字段防线 39 行 + CLI 子命令 110
  行）与 37 个测试，代码绑定门相对 M14-149 基点 c948931b 漂移不再
  docs-only，按契约真实重执行两门——**ci-main** run **36219558569**
  （run_number 601，push@main 唯一、completed success、5/5 jobs 精确
  集合全绿）断言驱动程序化派生（`a21a69ef…` 1269 bytes）；**
  release-check** 干净 7438227 隔离环境（uv venv 3.12.14 从零重建 +
  npm ci 411）full 重跑 all_green 10/10（pytest **5121 passed /
  33 skipped**，较 M14-149 的 5084 恰 +37 = M14-151 测试面精确对账；
  e2e 5 步 1253ms；alembic head 仍 0027_audit_chain；`bd57af64…`
  2491 bytes）。provider-smoke（`d589181e…`）与 long-soak
  （`d939c652…`）按任务边界零重跑，只读核验出处 + 任务书给定哈希
  逐字节一致后哈希锁定复用（provider-smoke 原始窗口 2026-09-26
  T01:12→01:14、long-soak 窗口 2026-09-22→23 原样保留，不制造新
  窗口）；production-state 六源 6/6 哈希 MATCH 原样 staging；
  evidence-cockpit 聚合 **cockpit_ready=true、blockers=[]、pass=9/
  missing=2**（release-approval not-staged human-only + turn-tls
  optional），两 code-bound 门 current@7438227（embedded/flag），
  staged 10/10 IDENTICAL；**release_ready=false /
  production_ready=false 恒不变**。M14-151 release-approval-draft
  工具首次真实运行演示（staging 上生成 DRAFT 至 artifacts/，证据
  目录零写入、零 release-approval.json 创建——DRAFT 不是审批记录）。
  **no-infinite-refresh 边界**：docs-only 入库不触发刷新，代码绑定门
  证据只对执行时点树成立，下一个非 docs-only 合并才需要新刷新切片，
  本切片不递归追新。验证：聚焦九套件 444 passed（= M14-149 的 407 +
  M14-151 的 37 恰对账）；契约断言 35 项全过；canonical 五类秘密
  扫描 0 命中；ruff 基线全过；`git diff --check` 干净；新增行秘密/
  本地绝对路径/U+FFFD 扫描 0 命中。零生产触碰（唯一网络访问 =
  GitHub 只读 API + git fetch，均直连）。证据
  `docs/evidence/m14-152-current-main-release-evidence/README.md`。

### M14-149 状态更新

- M14-149 current-main 发布证据刷新（证据/docs-only 切片，分支 `ops/m14-149-current-main-release-evidence`（独立 worktree，基于 main `c948931b890fd562dac4f53bd7b5d9add4b0f020`（PR #236 merge = M14-148 provider readiness recovery Round 1 合入，精确基点 = 任务执行时的 origin/main），任务执行期单 local commit，已随 **PR #237** 合并 main：head `440bc2b9b1329bebed1b7cca8b255b019f058e56`、merge/current main `f0647b3460957553e167c262aa66f494947b1ed5`，PR CI run **36215485023** 5/5 jobs success，post-merge main CI run **36215740760** 5/5 jobs success；**证据边界（M14-150 回填写入）**：code/test/hash 证据仍绑定任务基点 c948931b 与 head 440bc2b，f0647b3 相对 c948931b 仅引入 docs merge（5 文件全在 docs/），不触发证据重跑、不开启无限 docs-only 刷新）：M14-146 证据绑定 239b881，其后 7 提交（PR #234/#235/#236）**含真实代码/测试面变更**（M14-148 恢复 helper `tools/ops/searxng_egress_recovery.py` +336 行 + searxng egress 28 项离线契约测试 + compose profiles +2 渲染回归），本切片真实重执行刷新——**ci-main**：归档 head c948931b 唯一 push/main run **36213290023**（run_number 595，completed success，5/5 jobs 精确集合全绿），按 `_eval_ci_main` 契约断言驱动派生 canonical `ci-main.json`（工具产物，不入库；`da80ae9c…`，1201 bytes）；**release-check**：干净 c948931b 执行树从零隔离环境（uv venv CPython 3.12.14 + 59 packages + npm ci 411 packages，运行前 HEAD/porcelain 双核验留痕）full 重跑 **all_green 10/10**（pytest **5084 passed / 33 skipped** in 257.74s，较 M14-146 恰 +30——searxng egress recovery 28 + compose profiles 2 真实测试面增长精确对账；e2e 5 步 1210ms；alembic head 仍 0027_audit_chain；逐字节复制复核 IDENTICAL `2de5cbe4…`）；**provider-smoke 不重跑**，只读核验当前真实聚合 `artifacts/temp/provider-smoke/20260926T0106/`（M14-148 恢复轮按其 §6 序列真实重跑产物：三输入 schema/executed/pass/exit0/时间自洽逐份核验（search 7496ms / local-voice 18442ms / llm 12213ms，窗口 2026-09-26T01:12:09Z→01:13:56Z、聚合 01:14:14Z）+ 三份失败 attempt（envmiss 60ms / querymiss 769ms / timeout 10483ms）如实保留且核验未改写）后哈希锁定逐字节登记（`d589181e…`，564 bytes，取代 M14-146 复用的 M14-117 旧聚合 `029ee84f…`——新真实证据登记、非改写历史）；**long-soak 不重跑**，同哈希 `d939c652…` 只读复用（窗口 2026-09-22T02:00:01Z→2026-09-23T02:00:01Z 97 样本全 ok / max gap 17.25 / span 1440，早于 M14-117 切换且在 m14-70 栈，如实呈现、不制造新窗口）；**evidence-cockpit**：生产状态源 6/6 哈希 MATCH 后原样 staging，staged 10 文件 10/10 IDENTICAL，**cockpit_ready=true、blockers=[]、pass=9/missing=2（release-approval not-staged human-only + turn-tls optional）**，两 code-bound 门 current（current-head 与 release-check 声明头均 c948931b，generated_at 2026-09-26T03:22:15Z）。**诚实边界：`release_ready=false` / `production_ready=false` 恒不变——release-approval human-only 从未发生，不代拟；零生产触碰（零容器/DB/MinIO/语音/secrets、零部署、零 provider/soak 重跑、零代理/CC Switch 生命周期变更、不安装 M14-141 scheduler）。**验证：聚焦契约测试 407 passed（与 M14-146 恰一致，工具契约面区间零变更实证）+ ruff All checks passed + SHA256SUMS 28/28 OK + 契约断言 22 项全过 + 秘密/本地绝对路径/U+FFFD 新增行扫描 0 命中 + `git diff --check` 干净。证据 `docs/evidence/m14-149-current-main-release-evidence/README.md`。

### M14-148 状态更新

- M14-148 provider readiness recovery Round 1（实现切片，分支 `ops/m14-148-provider-readiness-recovery`（独立 worktree，基于 main `306f72a471aec2492a10140e5808c292d3363c5e`，树等价当前远端 main `a9b414bd`，精确基点），单 local commit，不 push、不开 PR）：M14-147 preflight 实证 search blocked 于容器出站被部署 env 代理槽位固定在坏 SOCKS 路径（宿主直连正常），本切片把「SearXNG 直连出网 = 可恢复的生产默认」落为三层仓库事实——**模板** `infra/env.production-recovery.example` 新增代理三槽位注释形态文档（非 PIN_KEYS、缺省/空/注释 = 直连、损坏恢复指向 helper）；**compose** searxng 服务注释补 M14-148 恢复口径（纯注释零行为变更，与模板双载防漂移）；**helper** 新增 `tools/ops/searxng_egress_recovery.py`（纯标准库、幂等、fail-closed、**零子进程** AST 源码契约锁定——键名 only 验证（importlib 复用 production_recovery.PIN_KEYS 单一事实源，九键缺一拒绝仅报键名）、激活非空代理槽位行转固定标记注释形态（值保留 gitignored 文件内绝不回显、NO_PROXY 刻意不动、其余行逐字节不变、写后重验）、`--dry-run` 只读计划、Round 1 无任何服务生命周期能力；**修正轮（amend 同一 commit）补三个写纪律契约**：严格 UTF-8 fail-closed（非 UTF-8 在任何写入之前 exit 1、文件字节不变零回显）、原子替换写（同目录临时文件 + fsync + `os.replace`、成功零 `.tmp` 残留）、失败保真（任一步失败 → 临时文件清理、原文件逐字节不变、可见 exit 1——secret 文件绝不承受半写状态））。真实只读 dry-run（gitignored 存档，各含 exit-code 行）：主 checkout 真实 env 九键齐全、两代理槽位非空（第 12/13 行）与 supervisor 诊断一致（修正轮重跑 exit 0），计划禁用即回直连；worktree 缺 env 场景实测 **exit 1**——修正轮更正 Round 1 证据误记的 exit 0；**enforce 未执行——live 生产在 Round 1 零修改（零容器/env 文件写入/模型加载/进程触碰），provider 门仍 blocked（search upstream_failure、llm model_absent），release_ready/production_ready 恒 false**。验证（修正轮全部重跑）：新离线套件 28 passed（Round 1 23 + 修正轮 5：非 UTF-8 两路径 fail-closed/诱导 os.replace 失败保真/成功零残留/权限位保留；basetemp 父目录按任务书指定路径预建）+ 渲染面 16 passed/1 skipped（env-file 通道禁用=直连/激活=透传两新回归）+ 相关 7 套件回归 165 passed/2 skipped（六套件口径对账 Round 1 144/1 + 5 = 149/1；PIN_KEYS/compose 服务集/smoke 脚本零回归）+ ruff + py_compile + `git diff --check` + 新增行扫描真实凭据/本地路径 0 命中（secret 赋值形态 3 行命中均为测试离线伪标记 fixture；U+FFFD 仅测试源码 2 行有意探针字面量）。Round 2 建议（待获准）：enforce → 获准窗口 recreate searxng → 宿主 search 复核 → preflight 复跑 → 三槽位 export/aggregate。证据 `docs/evidence/m14-148-provider-readiness-recovery/README.md`。

### M14-146 状态更新

- M14-146 current-main 发布证据刷新（证据/docs-only 切片，分支 `ops/m14-146-current-main-release-evidence`（独立 worktree，基于 main `239b881b02514f50d8ad6177b61bcb84fb908ac5`（PR #233 merge = M14-142 冒烟预热 R4 合入，精确基点 = 当前 HEAD），单 local commit，**不 push、不开 PR（任务书指令）**）：M14-125 证据绑定 e14be369，其后 47 提交（PR #215–#233）**含真实代码/测试面变更**（M14-129/133/135/136/140/141/142/144，`services/api/tests/` 新增 8 个 drift-watch 族测试文件），本切片真实重执行刷新——**ci-main**：归档 head 239b881 唯一 push/main run **36168686272**（run_number 588，completed success，5/5 jobs 精确集合全绿），按 `_eval_ci_main` 契约断言驱动派生 canonical `ci-main.json`（工具产物，不入库；`2883e0d6…`，1201 bytes）；**release-check**：干净 239b881 执行树从零隔离环境（uv venv 3.12.14 + npm ci 411 packages，运行前 HEAD/porcelain 双核验留痕）full 重跑 **all_green 10/10**（pytest **5054 passed / 33 skipped** in 296.14s，较 M14-125 恰 +499——真实测试面增长精确对账；e2e 5 步 1073ms；alembic head 仍 0027_audit_chain）；**provider-smoke 不重跑**，只读复用 M14-117 切换后聚合（同源同哈希 `029ee84f…`，原始时间边界 2026-09-23T23:29:35Z 显式保留，距本切片聚合约 45 小时）；**long-soak 不重跑**，同哈希 `d939c652…` 只读复用（窗口 2026-09-22→23 97 样本全 ok，早于切换且在 m14-70 栈，如实呈现、不制造新窗口）；**evidence-cockpit**：生产状态源 6/6 哈希 MATCH 后原样 staging，staged 10 文件 10/10 IDENTICAL，**cockpit_ready=true、blockers=[]、pass=9/missing=2（release-approval not-staged human-only + turn-tls optional）**，两 code-bound 门 current（current-head 与 release-check 声明头均 239b881）。**诚实边界：`release_ready=false` / `production_ready=false` 恒不变——release-approval human-only 从未发生，不代拟；零生产触碰（零容器/DB/MinIO/语音/secrets、零部署、零 provider/soak 重跑、零代理/CC Switch 生命周期变更）。**验证：聚焦契约测试 407 passed + ruff All checks passed + SHA256SUMS 25/25 OK + 契约断言 22 项全过 + 秘密/本地绝对路径/U+FFFD 新增行扫描 0 命中 + `git diff --check` 干净。证据 `docs/evidence/m14-146-current-main-release-evidence/README.md`。

### M14-145 状态更新

- M14-145 语音生产恢复证据切片（docs-only，分支 `docs/m14-145-voice-recovery-evidence`（独立 worktree），基于 `15bfab9`，单 local commit，不 push、不开 PR）：新增 `docs/evidence/m14-145-voice-recovery-evidence/README.md` 转录已发生验证回合的判定事实——enforce 恢复（2026-09-26 00:28 +08，`artifacts/recovery/recovery-20260926-002818.log`，gitignored 不入仓）发现 core compose **6/6 healthy/running 且健康栈无需 up（未 recreate 任何容器）**、pin 一致键 9/9（值不回显）、FunASR/CosyVoice 回合前 `stopped`（无 manifest 无监听）→ **仅经受控语音工具 start（rc=0）**→ `managed-starting`；follow-up dry-run（00:33，`recovery-20260926-003322.log`）OK——双引擎 `managed-running` 且 /health **200**（healthy untouched），快照如实含列表外 `searxng: healthy`；API `/health` 与 Web `/` 200、sidecar watchdog `running-healthy` 且 18010/18011 health 端点 200（任务书给定执行摘要，本切片未重放）；本地真实语音冒烟 `.verify/artifacts/m14-145-voice-recovery-verification/local-voice-smoke.json`（本机证据，不入库） **pass / exit 0，duration 17853ms**（2026-09-26 00:34:50–00:35:07 +08；执行摘要细分 ASR 1473ms、TTS 15921ms/241964 bytes RIFF WAV，算术自洽 17394 ≤ 17853），文件 SHA-256 本切片实测 `11c8d9d3ca7cc0e16c32401d51ff955328d7d0d18ee07fe9cdfb4d4291e6f9dc`（308 bytes，与任务书大写形式一致）；工具契约佐证只读核对 `tools/voice/smoke_local_voice.py`（真实 HTTP 无 mock、ASR 非空转写、TTS RIFF/WAV 头校验、任一 FAIL exit 1）。验证：`git diff --check` 干净；新增行秘密扫描 9 类模式 0 命中；新增行本地绝对路径扫描 0 命中；仓内相对引用路径存在性核对通过（无 docs 自动化校验工具，evidence 目录惯例单 README）。诚实边界：不声称长期稳定性/公网就绪/provider 完整性/release approval/M14-141 alert scheduler 安装；执行摘要值非本切片重放；本切片零服务/容器/代理/模拟器/引擎/调度器触碰、零含密钥 env 文件读取；`production_ready=false` 不变，release approval 仍 human-only。

### M14-144 状态更新

- M14-144 alert secret 模板 + 生产 pin 文档同步（模板/守卫测试/文档/账本切片，分支 `ops/m14-144-alert-secret-template`，基于 `e8a6285`，单 local commit，不 push）：新增 `infra/env.production-drift-watch-alert-secret.example.json`（占位模板 `{"url": "https://<webhook-endpoint>", "token": "<optional>"}`——键集恰 url/token，`url` 必填（生产恒 https）、`token` 真实文件可选；真实文件 gitignored 不随仓）；M14-119 共享实现 `tools/ops/monitoring_alert_dispatch.py` 的 `load_webhook_secret` 增模板占位值拒绝——值整体或 URL host 段 `<...>` 包裹恒拒（固定类别 `secret-placeholder-value`，值不回显；与 M14-06 production_recovery 占位语义同口径），新增守卫测试 5 项锁定（照抄模板原文被拒 + 占位形态矩阵逐项被拒 + 值不回显断言）；`tools/ops/README.md` 三处同步——M14-06 pin check 六键→九键（`AIOS_IMAGE_TAG/AIOS_WEB_IMAGE_TAG/AIOS_APP_ENV/AIOS_WEB_PORT/AIOS_AUTH_SECRET/AIOS_LIVEKIT_API_SECRET/AIOS_BIND_IP/AIOS_LIVEKIT_BIND_IP/AIOS_PUBLIC_LIVEKIT_URL` 与 `production_recovery.py` `PIN_KEYS` 精确一致；保留 M14-09 web tag 独立成键与 M14-38 三拓扑键溯源），M14-135/M14-141 secret 段补真实文件名/JSON 键集/token 可选语义/模板指向与占位拒绝（读者无需读源码）。验证：邻居回归 dispatch+scheduler 合跑 238 passed（基线 233 + 新 5，exit 0）；共享实现下游 M14-119/121 dispatch+runtime、M14-135 runtime、M14-137 task+runtime 合跑 115 passed（exit 0）；ruff（默认 + F,E9）/py_compile/`git diff --check` 干净；新增行秘密与本地绝对路径扫描 0 命中；example 路径不被 .gitignore 忽略（真实 secret 路径规则不变仍忽略）。诚实边界：真实 secret 文件 `infra/env.production-drift-watch-alert-secret.json`（本机证据，不入库） 仍未创建——M14-141 安装与 webhook 送达仍阻塞于该操作者 secret；本切片零 Task Scheduler/Docker/服务/代理/后端/生产状态改动；`production_ready=false` 不变，release approval 仍 human-only。

### M14-142 Stage 2 三周期真实执行证据

- M14-142 Harmony 后端冒烟重复周期包装器 Stage 2（三周期 Pura 90 模拟器真实执行证据，docs-only，分支 `harmony/m14-142-backend-smoke-stage2`，基于 `239b881`，单 local commit，不 push、不开 PR）：零 Python/工具/测试代码改动（复用 M14-142 Stage 1 已合并的 `tools/harmony_release/backend_smoke_repeat.py` + 预热加固后的 `backend_smoke.py`），Pura 90（HarmonyOS 6.1.1(24) Beta1）模拟器 + 既有运行中 FastAPI（`127.0.0.1:8000`，仅只读匿名 GET 预检）下执行 `backend_smoke_repeat.py --cycles 3 --confirm-mutation`：unsigned HAP（220008 bytes，SHA256 `0335E5BE…`，release_build exit 0）；计划模式 exit 0（零子进程）；执行模式 exit 0，`status=ok`、`cycles_executed=3`、`subprocesses_spawned=3`、`fail_stopped_at=null`；三周期 `child_status=ok`/`child_exit_code=0`/`child_mutation_performed=true`/`child_failures=[]`，耗时 26.062/25.031/24.922s；每周期布局立即复制入 `cycle_<n>/` 证据子目录（归属隔离）；每周期 uninstall 清理完成（运行时控制台日志口径；聚合 JSON 不保留 `convergence_retries`/cleanup/逐步明细字段——如实声明）。验证：`git diff --check` 干净；新增行秘密/本地绝对路径/U+FFFD 扫描 0 真实命中（`127.0.0.1` 字面量为任务书给定目标，非命中）；全量 `pytest tests\harmony_release -q` 完成。诚实边界：本切片纯 docs 收口（原始证据已存在于 gitignored `.verify/m14-142-harmony-backend-smoke-stage2/`（本机证据，不入库），不入仓）；unsigned HAP、模拟器非真机、loopback 后端非生产语义——不构成签名/真机/生产就绪声明；`production_ready=false` 不变；本 docs-only 收口回合未重跑模拟器/构建/后端/hdc/容器/设备命令。证据 `docs/evidence/m14-142-harmony-backend-smoke-stage2/README.md`。

### M14-142 冒烟预热加固（R4）

- M14-142 Harmony 冒烟预热加固（Settings 收敛 + 结构化输入选择，分支 `harmony/m14-142-smoke-warmup`，基 `6508619`（origin/main，M14-145 合入后 R6 rebase 收口；原基于 `e8a6285`），单 local commit，不 push）：修复 Stage 2 首跑冷启动竞态——`backend_smoke.py` 在捕获布局无 TextInput（仍在首页）时于每个有界尝试内重试「设置」tab 点击并重抓布局（非收敛尝试记 `convergence_retries`，全部耗尽才 failure）；输入选择改纯结构化（仅布局契约的 `TextInput` 节点，删除 URL 文本猜测的旧逻辑；首页「服务地址」Text 标签任何情况下不会被选为输入）。聚焦假布局升级为真实结构形态（每节点带 `type`）；新增回归：尝试 1 停留首页→尝试 2 重试成功；服务地址标签永不选中；无 TextInput 保持 failure 且每尝试重试 tab。验证：聚焦 29 passed；重复周期套件 38 passed；全量 `tests/harmony_release` 569 passed, 1 skipped；ruff F,E9、py_compile、`git diff --check`、新增行秘密值与本地绝对路径扫描（R6 rebase 后相对基线 `6508619`/origin/main 的全部新增行；R5 时基线为 `e8a6285`）0 命中。诚实边界：本切片零模拟器/后端/用户进程启停，不声明任何真机 Stage 2 运行。证据 `docs/evidence/m14-142-harmony-smoke-warmup/README.md`。

### M14-142 状态更新

- M14-142 Harmony 后端冒烟重复周期包装器 Stage 1（实现/测试/文档切片，分支 `harmony/m14-142-backend-smoke-repeat`，基于 `c2f0a27e`，单 local commit，不 push）：交付 `tools/harmony_release/backend_smoke_repeat.py`——既有 backend_smoke CLI（M14-84）的 fail-closed 重复周期包装器（子进程复用、零 UI 逻辑复制）：cycles 1..5（默认 1）、计划模式零子进程、突变模式顺序执行 + 首个非零结果 fail-stop（后续周期记 planned，部分运行绝不报成功）、每周期独立 cycle_<n> 证据子目录、聚合 JSON+Markdown 原子写、结构性白名单仅允许仓库内 backend_smoke.py（argv 列表无 shell）、脱敏 argv（仅选项名，未知 token → `<value>`）与 `<repo-root>` 路径占位、子结果 malformed 记 failure 绝不静默；退出码 0/1/2。新增聚焦契约测试 `tests/harmony_release/test_backend_smoke_repeat.py` 38 项（fake runner + 临时仓库：周期边界/计划零子进程/三周期成功/第二周期非零 fail-stop/malformed 子结果/白名单拒绝/报告原子性与写失败 fail-closed/路径与输出脱敏/聚合退出码）。验证：聚焦 38 passed；全量 `tests/harmony_release` 562 passed, 1 skipped；ruff F,E9,W605、py_compile、`git diff --check`、新增行秘密/本地路径扫描 0 命中。诚实边界：真实三周期模拟器执行属 Stage 2——本切片未启动模拟器/后端/构建，不构成任何运行时声明。证据 `docs/evidence/m14-142-harmony-backend-smoke-repeat/README.md`。

### M14-141 状态更新

- M14-141 Production Drift Watch 告警周期任务 readiness（工具/测试/文档切片，分支 `ops/m14-141-drift-watch-alert-scheduler`（独立 worktree `m14-141-drift-watch-alert-scheduler`，基于 supervisor 本地 sync-base `c2f0a27e5e84235e748b2c470c41fbe3aa7b73ca`——其 tree 与 merged remote main `220acd5485b01398b0b0cd0eb86b26e6d4a9ad77` 完全一致（任务书给定），实现者执行、Codex supervisor 监督，本地 commit 后 supervisor 审查与 remote 发布（push/PR/合并）在其后进行））：交付 `tools/ops/production_drift_watch_alert_scheduler.py` + `tools/ops/run_production_drift_watch_alert_silent.vbs` + 契约测试 `services/api/tests/test_production_drift_watch_alert_scheduler.py`（106 项）+ `.gitignore` secret 路径防护——把 M14-137 告警任务桥挂到隐藏周期计划任务 readiness 面的 readiness-only 管理器（**零 schtasks 执行、零注册、零自然调度、零生产执行、零真实 webhook、零 secret 值读取；M14-127/129/135/137 工具与 VBS/既有计划任务语义零触碰**）。独立任务 `AIOS-Production-Drift-Watch-Alert` / `urn:aios:m14-141:production-drift-watch-alert`（与 M14-129 watcher/M14-06/M14-14/M14-77 零身份冲突）；非重叠 PT15M 周期（StartBoundary 2026-01-01T00:05:00 与 watcher 恒差恰 300s——watcher :00/:15/:30/:45 先产出报告、告警桥 :05/:20/:35/:50 对已完整落盘最新报告判定；病态全超时下评估上一份完整报告，M14-137 fail-closed 选择语义不变）；预算交叉 pin 间隔 PT15M 900s > 时限 PT10M 600s > M14-137 子进程预算 CHILD_TIMEOUT_SECONDS 300s（常量模块加载单一事实源，漂移即测试失败）；**StartWhenAvailable=false（R1 supervisor 合并前修正：固定过去 StartBoundary + true 会在注册后立即产生不可控补跑——错失槽位绝不补跑，下一个固定 PT15M 节点运行；false 恰为 Windows 默认值，注册后归一化省略形态仅在其余字段全部精确时条件认可，显式 true 恒 malformed，专项测试锁定）**；GatedSchtasks 白名单对任何其它任务名（含 watcher）查询/建/删一律拒绝；install/uninstall 精确短语 `EXECUTE PRODUCTION DRIFT WATCH ALERT SCHEDULER CHANGE`（五短语交叉 pin，缺一/近似零 schtasks 调用）；wrapper 只调 M14-137 execute 形态（--secret-file 固定路径 + --execute + M14-137 自有短语交叉 pin）、零文件读写/网络/盘符面、预检退出码 2/3/4/5；wrapper 内容校验 fail-closed（八种篡改参数化拒绝，plan/generate/install 恒跑）；secret 纪律：secret JSON 固定路径 `infra/env.production-drift-watch-alert-secret.json`（gitignored；M14-06 固定路径 + 仅存在性检查先例）——scheduler/wrapper 绝不读值，XML/wrapper/日志只出现路径绝不出现值（sentinel 注入锁定）；generate UTF-16 with BOM 原子写 + 回读复核 + symlink（输出/祖先/身份）零写入拒绝；fail-fast 预检零调度器调用。验证：新测试 106 passed；邻居回归六套合跑 351 passed（M14-129 82 + M14-135 127 + M14-136 4 + M14-137 29 + M14-140 3 + 新 106，canonical venv）；ruff（默认 + F,E9）/py_compile/`git diff --check` 全过；新增行秘密与本地路径扫描 0 命中。开发期披露：一次冒烟误用默认 RealRunner 执行过一次真实只读 `schtasks /Query /FO CSV /NH` 列表查询（零写路径、任务名不在列；详见证据 §6），该次冒烟暴露并修复 preflight 真值缺陷（`not Preflight` 恒假 → `.ok` 判定 + fail-fast + 测试锁定）。R1 supervisor 合并前修正：StartWhenAvailable true→false（错失槽位绝不补跑），XML/严格校验/defaultable 条件认可/专项测试/文档全量同步并重跑全部验证。诚实边界：readiness ≠ 任务已安装 ≠ 告警自动触发已上线；实际注册 supervisor-only；`production_ready=false` 不变，release-approval 仍是 human-only 门。证据 `docs/evidence/m14-141-drift-watch-alert-scheduler/README.md`。

### M14-140 状态更新

- M14-140 Production Drift Watch 告警任务桥真实子进程运行时闭环（测试/docs-only 切片，分支 `ops/m14-140-drift-watch-alert-task-runtime`（独立 worktree `m14-140-drift-watch-alert-task-runtime`，基于 supervisor 本地 sync-base `49b67eaa95913da32a5509830e5096b4670fb40e`——其 tree 与 canonical remote main `98feae3006ec94bb8ecab21c90fbc9f03eb3c8fd` 完全一致（任务书给定；sync-base 为 supervisor 运维基座，本切片在其上恰好一笔任务 commit），实现者执行、Codex supervisor 监督，本地 commit 后 supervisor 审查与 remote 发布（push/PR/合并）在其后进行））：**零工具源码改动**（M14-137 任务桥 / M14-135 dispatcher fail-closed 语义零触碰），新增黑盒运行时集成测试 `services/api/tests/test_production_drift_watch_alert_task_runtime.py`（3 项，模板对齐 M14-136）闭合 M14-137「真实 M14-135 dispatch 子进程移交未实证（契约测试全部注入 FakeRunner）」边界。被测面为真实任务桥 CLI 子进程 + 本机 ephemeral 回环接收器（127.0.0.1 动态端口、用毕即关——三条路径期望结局全部零出站，接收器仅是「零请求」断言的可观测面）+ 合成 older/newest M14-127 execute 模式报告 + 临时 secret JSON，全部输入/工件只进 pytest 临时目录。实证三面：① drift=true execute——移交真实落到 M14-135 dispatch CLI 子进程（`scheme-not-https` 为 M14-135 族自有词汇经桥回显，即真实子进程已运行的运行时证据；FakeRunner 打不出来）；白名单刻意不转发 `--allow-loopback-http` → 子进程对 http webhook fail-closed、接收器零请求、退出码 2 原样透传、dispatch 工件目录零创建（拒绝发生在 URL 校验，先于 M14-135 任何目录/工件写入）；真实目录扫描 newest stem + 独立重算精确 SHA-256 + 候选计数如实上 stdout；token/完整 URL/127.0.0.1 字面量/接收器路径/绝对本地路径（正反斜杠双形态）/投毒 detail 绝不入 stdout/stderr。② drift=true plan——exit 3 + dispatch-would-be-required + 精确 SHA-256 + 接收器零请求 + 临时目录树快照不变（plan 零写入的运行时面）。③ drift=false execute——exit 0 + skipped-no-alerts + 「零 dispatch 子进程」+ older drift=true 报告零痕迹（drift 判定确实只依据最新报告布尔）+ 接收器零请求 + dispatch 工件目录不存在（M14-135 即便 skip 路径也会写 dispatch-*.json/.md——目录不存在即零子进程副作用的运行时证明）+ 任务桥自身零写入。全程零外部端点/DNS 主机名/生产服务/Docker/调度器/DB/MinIO/语音/设备/真实 secret 接触、不安装/修改任何计划任务；无法绑定回环的环境整套 skip 而非假通过。验证：新测试 3 passed；四套聚焦合跑 163 passed（M14-137 契约 29 + M14-136 运行时 4 + M14-135 契约 127 + 新 3，canonical venv）；ruff（默认 + F,E9）/py_compile/`git diff --check` 全过；新增行秘密扫描 0 命中。诚实边界：本切片不存在任何成功外发——「任务桥→M14-135 子进程→真实 webhook 2xx 送达」完整闭环未实证（白名单不转发回环豁免旗标，回环放行路径在任务桥形态上不可达，此为实证的 fail-closed 面而非缺口）、不证明调度集成（drift=true 自动触发分发仍缺位）或告警端到端送达；`production_ready=false` 不变，release-approval 仍是 human-only 门。

### M14-137 状态更新

- M14-137 Production Drift Watch 告警分发调度桥 readiness（工具/测试/文档切片，分支 `ops/m14-137-drift-watch-alert-readiness`（独立 worktree `m14-137-drift-watch-alert-readiness`，基于 main `f530ac385ca04d515bd40e903afa4814776a67a7`（PR #225 merge = M14-138 合入；R1 返工 rebase 同步基座，原实现基点 `5eba63bc`（PR #224 merge）），实现者执行、Codex supervisor 监督，本地 commit 后 supervisor 审查与 remote 发布（push/PR/合并）在其后进行））：交付 `tools/ops/production_drift_watch_alert_task.py`——既有 M14-127 drift-watch 报告目录与 M14-135 告警分发 CLI 之间的 fail-closed 调度桥 readiness 工具（单文件、纯标准库 + 兄弟模块复用；**零计划任务安装/改动、零生产执行、零真实 webhook；M14-127 watcher / M14-129 scheduler / M14-135 dispatcher / VBS wrapper / 既有计划任务语义零触碰**）。默认 plan 只读零网络零子进程零写入（零落盘工件，目录树快照锁定）：从 drift-watch 工件目录（默认 M14-133 单一事实源常量；`--report` 精确单份覆盖、与 `--artifacts-dir` 显式同给拒绝）**fail-closed 选中唯一最新**合法 execute 模式报告——校验**同一实现对象复用** M14-135 `load_drift_report`/`validate_drift_report`（`is` 锁定）、路径安全复用 M14-133 `reject_path_problems`；候选 stamp 非真实日历时刻拒绝；**最新候选 malformed/plan/schema 破损 → 拒绝且绝不回退更旧报告**；目录缺失/非目录/零候选/`..`/symlink 拒绝。drift 判定只依据报告布尔：drift=false → exit 0 + skipped-no-alerts（plan/execute 双路零网络零台账、execute 不构造子进程）；plan 且 drift=true → exit 3 + 精确 SHA-256 + dispatch-would-be-required（socket+subprocess 双阻断下照常）。execute 三重门禁（`--execute` + 精确短语 `EXECUTE PRODUCTION DRIFT WATCH ALERT TASK`（四工具短语互不通用交叉 pin）+ `--secret-file` 存在性预检；plan 带 secret 拒绝）先于一切读取与构造；移交经结构性白名单门（GatedDispatchRunner 9/11 token 逐项校验、M14-135 自有确认短语收尾）到既有 M14-135 CLI，退出码原样透传（duplicate-dispatch/分发失败透传 2；幂等与 sanitized 台账全由 M14-135 承担），墙钟 300s 超时 fail-closed；stdout `redact_secrets` 终防线 + 子进程回显逐行预脱敏，绝无 URL/token/绝对本地路径。同步交付聚焦契约测试 `services/api/tests/test_production_drift_watch_alert_task.py`（29 项：结构契约/白名单门 12 越界形态/最新选择·精确覆盖·缺失·malformed·plan·stamp·traversal·symlink·目录枚举 PermissionError（R1）拒绝且绝不回退/drift=false 双路跳过零写入/plan 双阻断/execute 六形态门禁/移交成功·失败·重复·RunnerError 传播/投毒脱敏与路径双检）+ 证据 `docs/evidence/m14-137-drift-watch-alert-readiness/README.md` + `tools/ops/README.md` M14-137 段与三台账条目。验证：新测试 29 passed；邻居回归六套合跑 385 passed（M14-127 96 + M14-129 82 + M14-133 47 + M14-135 127 + M14-136 4 + 新 29，canonical venv）；ruff（默认 + F,E9）/py_compile/`git diff --check` 全过；新增行秘密扫描 0 命中。诚实边界：零调度集成（drift=true 自动触发分发属后续 supervisor 获准切片）、真实 M14-135 子进程与真实 webhook（TLS 面）未在本切片实证、不证明 alert delivery 生产就绪或真实送达；`production_ready=false` 不变，release-approval 仍是 human-only 门；Harmony current-main 模拟器恢复与 auth/login 回归已由 M14-138 收口 PASS（auth smoke 12 stage = 11 ok / 0 failure / 1 设计性 not_run）；其未签名 HAP、模拟器非真机、AGC 签名与真机链路未决边界维持。R1 返工：基座同步 rebase 至 PR #225 merge（f530ac38），并补 scandir OSError/PermissionError → 固定 reason artifacts-dir-unreadable 的 fail-closed 收敛与回归测试（异常文本/本地路径零外泄；新套件 29 项）。

### M14-138 状态更新

- M14-138 Harmony current-main 模拟器恢复与 auth/login 回归收口（verification/docs-only 切片，分支 `harmony/m14-138-current-main-regression`（独立 worktree `m14-138-harmony-current-main-regression`，基于 main `5eba63bcb3fb1056a6c12764373ab197a21487e2`（PR #224 merge，fetch 后 origin/main 全 SHA 复核一致），实现者执行、Codex supervisor 监督，本地 commit，不 push、不开 PR）：闭合 M14-126 遗留的两项设备链路缺口（hdc 目标 127.0.0.1:5555 消失 BLOCKED + start 阶段 focus_window_unreadable）。① 模拟器恢复：只读侦察确认根因为本地既有实例 Pura 90（HarmonyOS 6.1.1(24) Beta1，phone_all_x86，1320x2856）停机（hdc [Empty]、无 Emulator 进程），以受支持启动器无头启动（Emulator.exe PID 53556），hdc 目标恢复且 `param get bootevent.boot.completed`=true；目标身份 model/name=emulator、API 24、emulator 6.1.0.117(SP37DEVC00E115R4P11)。② release 构建：`tools/harmony_release/release_build.py --quiet` exit 0（clean+assemble 均 BUILD SUCCESSFUL），unsigned HAP 220,008 bytes、SHA256 `8F5797869F1E3275B885E0B8C439A2483362850A6CD309A401235C900CF08A31`（certutil 独立复核一致；unsigned 边界：--require-materials 未启用、无签名材料参与）。③ auth smoke（真实 execute/mutation，一次性 loopback 后端 127.0.0.1:56747/PID 58804/合成用户 aiosstudent）：**attempt 1 一次性通过——12 stage = 11 ok / 0 failure / 1 not_run（唯一 auth_off_local 为 expect_auth=on 设计性 auth_phase_skip）**，主机侧 auth 契约 7/7 matched，request_failures=[] / warnings=[] / toolchain_failures=[]，cleanup_attempted=true + 收尾 uninstall ok；attempt 2 未消耗（attempt 1 已满足全部验收）；focus_window_unreadable 未复现——start/settings_ui/home_401_unauth/wrong_password/login_and_refresh/cold_restart/logout 全部 foreground stage ok，5 份布局 dump（22–35 节点文本、SHA256 各异）成功读取断言，断言零弱化；清理复核：后端进程无残留（端口仅 TIME_WAIT）、bm dump 无 bundle 残留、模拟器存活。④ 测试：pytest `tests/harmony_release` 524 passed / 1 skipped（canonical venv，Windows FIFO 既有 skip 与 M14-126 基线一致）+ `tools/harmony_mock/test_contract.py` 81/81；ruff/py_compile 未运行（零 Python 源码改动）。诚实边界：未签名 HAP、模拟器非真机、loopback 后端非生产后端——不构成签名/真机/生产就绪声明，不证明跨会话长期稳定性，AGC 签名与真机链路维持未决；未触碰 SDK 配置/签名材料/Android USB 设备/生产容器/DB/MinIO/语音/secrets；`production_ready=false` 不变，release-approval 仍是 human-only 门。证据 `docs/evidence/m14-138-harmony-current-main-regression/README.md`（gitignored 原始证据 `.verify/m14-138-harmony-current-main-regression/`）（本机证据，不入库）。

### M14-139 生产栈只读冒烟

- M14-139 Harmony current-main 生产栈只读后端冒烟（证据刷新切片，分支 `harmony/m14-139-production-readonly-smoke`）：零工具改动复用既有 backend_smoke 对当前运行的本地生产 API 容器栈（loopback 127.0.0.1:8000，M14-124 digest 零漂移核实）执行 current-main 冒烟，`status=ok` 7 步全 ok，Home 断言 "0.1.0":1 + "请求失败 (HTTP 401)":3（生产 API 未认证诚实答案）；unsigned HAP 533,946 bytes（SHA256 21BF5950…A970BB0）；测试 22+524 passed/1 skipped、ruff/py_compile/git diff --check 干净。只读证据刷新，非生产发布声明；冒烟实际执行于旧基座 f530ac38，rebase 至 8563717c 仅带入 M14-137 ops 工具/文档（零 Harmony 生产代码改动）；M14-138 结论不变、M14-137 已随 PR #226 合入（本切片零触碰）。证据 `docs/evidence/m14-139-harmony-production-readonly-smoke/README.md`。

### M14-136 状态更新

- M14-136 Production Drift Watch 告警分发回环运行时闭环（测试/docs-only 切片，分支 `ops/m14-136-drift-watch-alert-runtime`（独立 worktree `m14-136-drift-watch-alert-runtime`，基于 main `606d8239ad4ff1bdd48d447cbce700dd54b468db`（PR #223 merge = M14-135 合入），实现者执行、Codex supervisor 监督，本地 commit 后 supervisor 审查与 remote 发布（push/PR/合并）在其后进行））：**零工具源码改动**（M14-135 fail-closed 语义零触碰），新增黑盒运行时集成测试 `services/api/tests/test_production_drift_watch_alert_dispatch_runtime.py`（4 项，模板对齐 M14-121）闭合 M14-135「真实 HTTP 交换未实证（契约测试全部注入 FakeTransport/FakeClock）」边界。被测面为真实 CLI 子进程（`--allow-loopback-http --execute --confirm "EXECUTE PRODUCTION DRIFT WATCH ALERT DISPATCH"`）+ 本机 ephemeral 回环接收器（127.0.0.1 动态端口、用毕即关）+ 合成 drift=true/false M14-127 execute 模式报告（文件名 stamp 交叉校验自洽）+ 临时 secret JSON，全部输入/工件只进 pytest 临时目录。实证五面：① 真实 2xx 交换——恰一次 POST（零重试）、方法/路径/Bearer/Content-Type/Accept/User-Agent 头契约内存逐项核对、线上 body SHA-256/字节数与 dispatch 报告登记值逐字节对账、源报告 SHA-256 独立重算对账、payload 固定词汇键集精确、投毒 report detail 绝不上线；② sanitized 工件——drift-dispatch-ledger.jsonl 恰一行 16 键精确、dispatch-*.json/.md 恰各一份、token/完整 URL/127.0.0.1 字面量/接收器路径/绝对本地路径/投毒 detail 绝不入任何落盘工件与子进程 stdout/stderr；③ 幂等重复拒绝——同报告二次 execute → exit 2 + duplicate-dispatch + 接收器零重发 + 台账/工件零追加；④ fail-closed 回环门——不加 `--allow-loopback-http` → exit 2 + scheme-not-https + 零请求 + 零工件；⑤ drift=false 无告警路径——exit 0 + skipped-no-alerts + 接收器零请求 + 台账零触碰。全程零外部端点/DNS 主机名/生产服务/Docker/调度器/DB/MinIO/语音/设备/真实 secret 接触；无法绑定回环的环境整套 skip 而非假通过。验证：新测试 4 passed；邻居回归 M14-135 契约 127 + M14-119/121（76+3）+ M14-127/129/133（96+82+47），七套合跑 435 passed（canonical venv）；ruff（默认 + F,E9）/py_compile/`git diff --check` 全过；新增行秘密扫描 0 命中。诚实边界：回环 ≠ 生产 webhook——TLS 面（证书/代理/远端 3xx/限流）运行时行为仍未实证、首次真实外发仍留待 supervisor 获准窗口、drift=true 调度集成（自动触发分发）仍缺位；不构成 production readiness，`production_ready=false` 不变，release-approval 仍是 human-only 门；Harmony M14-126 attempt 2 继续 BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），不得虚构通过。

### M14-135 状态更新

- M14-135 Production Drift Watch 告警分发第一片（工具/测试/文档切片，分支 `ops/m14-135-drift-watch-alert-dispatch`（独立 worktree，基于 main `c55f915ffce8baf830f75d40ae9a83062bcc4917`（PR #222 merge = M14-134 证据合入），实现者执行、Codex supervisor 监督，本地 commit 后 supervisor 审查与 remote 发布（push/PR/合并）在其后进行））：交付 `tools/ops/production_drift_watch_alert_dispatch.py`——恰一份既有 M14-127 execute 模式 drift-watch JSON 报告 → 严格校验 → **只依据报告自身 drift 布尔的分发判定（绝不重判 Docker 状态或漂移）** → 单一通用 HTTPS webhook 分发 + sanitized 独立幂等台账（单文件、纯标准库、零子进程/零 Docker 采集/零 env 读取；默认 plan/validate 零网络零分发，Transport 绝不构造）。报告校验对齐 M14-133 历史审计器事实源：文件名白名单 drift-watch-YYYYMMDD-HHMMSS.json、schema/tool/milestone/mode=execute 精确匹配（**plan 源报告无权威 drift 结论恒拒绝，绝不猜测**）、UTC 时间戳形态且 ended>=started、文件名时间戳交叉校验 [stamp, stamp+2s]、config project/api-web 锚点形态、counts↔checks、drift↔(fail>0)、drift_reasons 固定词汇封闭集合（M14-127 evaluate_drift 全部 11 前缀 × 服务域逐项枚举，越域前缀/服务拒绝）+ 非空⟺drift + 条数硬顶；drift=true 才分发，drift=false → skipped-no-alerts（exit 0、零网络、零台账）。安全面**同一实现对象复用 M14-119**（validate_webhook_url/load_webhook_secret/RealTransport/RealStore/RealClock/write_report_files/ensure_output_dir_safe 直接 import，契约测试逐一 `is` 锁定）：execute 三重门禁（--execute + 精确短语 "EXECUTE PRODUCTION DRIFT WATCH ALERT DISPATCH" + --secret-file，缺一/近似 exit 2 且零 Transport 构造）、操作者 gitignored secret JSON 且 URL/token 绝不回显入档、SSRF fail-closed URL 校验（生产恒 https；http 仅显式 test-only 字面回环旗标）、payload 版本化固定词汇有界（仅报告身份/project/drift/counts/reason codes + 截断计数；绝无日志/env/URL/token/容器体/DB URL/绝对路径/detail 文本；16384 字节硬顶）、独立台账 drift-dispatch-ledger.jsonl（成功后原子追加；行 schema 全字段严格校验——16 键精确 + 类型/值域/固定词汇逐字段、bool 绝不冒充 int（supervisor R1 修正）；同报告 SHA-256 重复分发在发送之前拒绝；他工具台账行拒绝；失败恒 failed 绝不入台账绝不报 sent；成功后台账写失败 → sent-ledger-unrecorded 可见 + exit 2 绝不谎报）、工件防碰撞 + symlink 拒绝 + redact 终防线；单 sink 单次零重试零调度集成（调度属后续切片）。同步交付契约测试 `services/api/tests/test_production_drift_watch_alert_dispatch.py`（127 项，全部合成 fixtures + 注入 FakeTransport/FakeClock——零真实网络/零真实端点，含回环接收器也不运行；含 supervisor R1 修正的台账行全字段严格 schema 44 项聚焦测试）、`tools/ops/README.md` M14-135 段、证据 `docs/evidence/m14-135-drift-watch-alert-dispatch/README.md` 与三台账条目。本切片零 Docker、零调度器、零生产服务接触、零真实 secret、零外部端点接触（真实分发 supervisor-only）。验证：新契约测试 127 passed + 邻居回归（M14-119 双套 + M14-127 双套 + M14-133）304 passed（六套合跑 431，canonical venv）；ruff All checks passed（含 ISC/FURB）；py_compile 通过；`git diff --check` 干净；新增/修改行秘密扫描 0 命中。诚实边界：本切片只是 alert delivery 工具就绪第一片——不证明 alert delivery 已生产实证、不证明调度集成、不证明端到端告警闭环；`production_ready=false` 不变，release-approval 仍是 human-only 门；Harmony M14-126 attempt 2 继续 BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），不得虚构通过。

### M14-134 状态更新

- M14-134 M14-133 Production Drift Watch 历史审计 supervisor 真实执行结果回填（docs-only 切片，分支 `docs/m14-134-drift-watch-history-evidence`（独立 worktree，基于 M14-133 本地末 commit `e21b373f555ed071e015f309a9f0e866af8779a1`（tree `57de1a598917de75afe7efdd00aaa93034979545`，与远端 main PR #221 merge `f0cf6f379e25b6a93d6d46fe97786a559f58c27e` 内容一致；本地 parent 为 `a58e808`（PR #220 merge），不是 f0cf），实现者执行、Codex supervisor 监督，本地 commit 后 supervisor 审查与 remote 发布（push/PR/合并）在其后进行）：零代码、零测试语义、零生产/调度器/Docker/DB/MinIO/语音/secret/设备接触、不触网（远端与审计事实由 supervisor 提供、按事实引用）。仅修正 M14-133 evidence 与台账中「真实历史执行待 supervisor 完成 / 预估 4 on-slot + 1 manual」等过时表述（开发期事实不改写：实现者仅运行过 `--help`），以证据 README §7 dated addendum（Supervisor audit result）回填 supervisor 只读审计实测：**7 份 drift-watch JSON 7 valid / 0 invalid；1 份 03:57 UTC manual/off-slot 报告显式 excluded（reason=`manual-off-slot`，绝不静默丢弃）；入选 6 个连续自然 PT15M slot（2026-09-25 04:30/04:45/05:00/05:15/05:30/05:45 UTC）0 missing slot、0 duplicate、0 drift、全部 clean；API/Web digest 全部锚定 M14-124 批准值（API `sha256:c99e28c905208bffbc1576f0c5c9e042af18fd356881cee967078ee38323781f`、Web `sha256:d596f0c726ab690359b196a3c3911f9842b94218b4361ee452413d420a38194b`）；两次独立运行审计 JSON SHA256 完全一致（`C64CFE2C4697E21666B8B9CBA321ED72D2E735D84C6C592E3CB1E0B0ECCC2263`）**。PR #221 合并事实一并回填：merge `f0cf6f379e25b6a93d6d46fe97786a559f58c27e`（merged_at 2026-09-25T06:13:11Z）、PR head `670e5b5dd84bd3fdcb222176c3e34a6fde7becc4`、PR CI run `36101621067` 5/5 success、合并后 main CI run `36101886265` 5/5 success（总时长 4m53s）。修改文件（5）：证据 `docs/evidence/m14-133-drift-watch-history/README.md`（§7 addendum + 过时表述修正）、PROJECT_STATUS/ROADMAP/CHANGELOG（各 M14-134 条目 + M14-133 过时表述修正）、`tools/ops/README.md`（M14-133 段单句最小更新）。诚实边界不变：历史审计不证明 production readiness、长期稳定性、跨重启存活、无人值守可靠性或 drift=true 告警送达；`production_ready=false` 不变；Harmony M14-126 attempt 2 继续 BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），不得虚构通过。验证（docs-only）：pytest `test_r1_docs_commit_wording_sweep` + `test_workflow_actions_runtime.py` 14 passed（canonical venv）；`git diff --check` 干净；新增/修改行秘密扫描 0 命中。

### M14-133 状态更新

- M14-133 Production Drift Watch 历史审计器（工具/测试/文档切片，分支 `ops/m14-133-drift-watch-history`（独立 worktree，基于 main `a58e8086eb415de200cbfe2a2cb7cd8b410fdc54`（PR #220 merge = M14-132 证据合入；origin/main 同 SHA 复核一致），实现者执行、Codex supervisor 监督，本地 commit 后 supervisor 审查与 remote 发布（push/PR/合并）在其后进行——PR #221 已由 supervisor 合并 main `f0cf6f379e25b6a93d6d46fe97786a559f58c27e`（merged_at 2026-09-25T06:13:11Z，PR head `670e5b5dd84bd3fdcb222176c3e34a6fde7becc4`，PR CI run `36101621067` 与合并后 main CI run `36101886265` 均 5/5 success））：交付 `tools/ops/production_drift_watch_history.py` + 契约测试 `services/api/tests/test_production_drift_watch_history.py`（47 项）+ `tools/ops/README.md` M14-133 段 + 证据 `docs/evidence/m14-133-drift-watch-history/README.md`。功能：只读扫描 M14-127 drift-watch 报告目录（默认 gitignored `.verify/artifacts/m14-127-production-drift-watch/`）（本机证据，不入库），严格文件名白名单（伴生 .md/plan-*.json 只计数，traversal/symlink fail-closed）+ M14-127 execute schema 严格校验 + 文件名 UTC 时间戳交叉校验（+2s 容差）+ scheduled-run 选择（minute 00/15/30/45 且 second 00-30；manual off-slot 可见 excluded）+ PT15M slot 完整性审计（首末闭区间、缺失显式、绝不外推、10000 硬顶）+ 重复 started_at/同 slot 双跑/drift=true/API/Web digest 双通道跨报告一致性与锚定检测 + 最长连续 clean streak；输出确定性 JSON+MD 审计报告（零墙钟、同输入逐字节可复现、原子写、redact 终防线、runs 索引 5000 有界、绝无绝对路径）；exit 0 仅当选中报告全部 valid+clean、无重复、无缺失 slot、digest 锚点三重稳定（零 valid/零 selected 恒为发现）。零子进程/零网络/零 env 读取（AST+token 契约锁定）；本切片零 Docker/零调度器/零生产接触，真实历史执行开发期仅 --help（真实审计 supervisor-only——已由 supervisor 执行完毕：7 JSON 全 valid、6 个连续 PT15M slot 0 缺失 0 重复 0 drift 全 clean、digest 锚定 M14-124 批准值、两次运行 JSON SHA256 一致，结果由 M14-134 回填，见证据 README §7）。验证：47 + 178（邻居 drift-watch 双套件）passed；ruff / py_compile / `git diff --check` 全过；秘密扫描 0 命中。诚实边界：历史审计不证明 production readiness、长期稳定性、跨重启存活或 drift 告警送达；`production_ready=false` 不变；Harmony M14-126 attempt 2 继续 BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），不得虚构通过。

### M14-132 状态更新

- M14-132 M14-129 drift watch 三次连续自然调度轮证据回填（docs-only 切片，分支 `docs/m14-132-m129-drift-watch-natural-runs`（独立 worktree，基于 main `7f2a52863cea627a9e80c2dc9eabc41bfa40e63c`（PR #219 merge = M14-131 证据合入；canonical 与 origin/main 同 SHA 复核一致），实现者执行、Codex supervisor 监督）：零代码/测试/配置/CI/调度器/Docker/生产服务/DB/MinIO/语音/secret/设备变更，不运行 drift watcher 或 scheduler，不触发任务，仅把 2026-09-25 本地 12:30/12:45/13:00 三次连续自然调度轮回填为可审计证据并做只读核验。① 计划任务 `AIOS-Production-Drift-Watch` 只读查询（PowerShell `Get-ScheduledTask`/`Get-ScheduledTaskInfo`，零 `/Run`/`/Change`/`/End`）：State=Ready、LastRunTime=2026-09-25 13:00:01 +08:00（= 第三轮 started_at）、LastTaskResult=0、NumberOfMissedRuns=0、NextRunTime=13:15:00 +08:00。② 三轮自然性：零手动触发、零任务重装/卸载、零 Docker mutation、零容器/生产服务重启、零生产部署、零手动 execute；三份报告 `started_at_utc` 恰为三个 PT15M 槽位各 +1 秒（04:30:01Z/04:45:01Z/05:00:01Z），单轮历时约 1 秒。③ 三份自然轮报告（canonical gitignored `.verify/artifacts/m14-127-production-drift-watch/`（本机证据，不入库），`stat`+`sha256sum` 独立重算）：JSON 各 11023 bytes / SHA-256 `5A6FA1BA…A80E`（12:30，与 M14-131 回填值一致）/ `36EE9147…0934`（12:45）/ `543E091F…3BD7B`（13:00），伴生 MD 各 5762 bytes；三轮均 `drift=false`、`drift_reasons=[]`、28 pass / 0 fail、七服务 healthy/running；API/Web 镜像锚点三轮恒定且三重一致，digest 恰为 M14-124 批准值（`sha256:c99e…781f` / `sha256:d596…194b`）。诚实边界：三轮连续自然成功仅证明 installed + 45 分钟观测窗口内三个连续 PT15M 槽位自然调度 ok——不证明长期稳定性、不证明夜间无人值守可靠性、不证明跨日/跨重启持续调度可靠性、不证明 drift=true 告警路径，不构成 production readiness，不解除任何 release gate，`production_ready=false` 不变；Harmony M14-126 attempt 2 继续 BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），不得虚构通过。验证（docs-only）：markdown 结构 sanity + 秘密扫描 0 命中 + `git diff --check` 干净，不运行 pytest。证据 `docs/evidence/m14-132-m129-drift-watch-natural-runs/README.md`。

### M14-131 状态更新

- M14-131 M14-129 真实安装与首轮自然调度证据回填（docs-only 切片，分支 `docs/m14-131-m129-production-install-evidence`（独立 worktree，基于 main `a12b2acb69d8c8cb5cc91a3fc1a730f846f9516f`（PR #218 merge = M14-130 台账回填合入；canonical 与 origin/main 同 SHA 复核一致），单 local commit，不 push、不开 PR、不合并）：零代码/测试/配置/CI/调度器/Docker/生产服务/DB/MinIO/语音/secret/设备变更，不运行 drift watcher 或 scheduler，仅把 supervisor 已验证的生产观测事实回填为可审计证据并做只读核验。① M14-130 feature `f6e8c265cdbf0189ccc1090d312db0b48bec1492` 已随 PR #218 合并为 `a12b2acb`（本地 git parents 复核），PR CI run `36093021969` 与合并后 main CI run `36093610080` 五项 job 全部 success。② supervisor 于 2026-09-25 在 canonical 以**非提升** shell（`ElevatedAdministrator=False`）执行 `production_drift_watch_task.py install --confirm "EXECUTE PRODUCTION DRIFT WATCH SCHEDULER CHANGE"` exit 0，安装后 status=installed/exact-owned（Action/Arguments/cwd/Hidden/触发器/PT15M 间隔/PT10M 时限逐项匹配）。③ 首轮自然调度：安装后基线 LastRunTime 1999-11-30 / LastTaskResult 267011 / NextRunTime 2026-09-25 12:30:00 +08:00 / MissedRuns 0；零 /Run、/Change、/End、零 Docker/容器/生产服务重启、零手动 execute；2026-09-25 12:30:01 +08:00 自然执行 LastTaskResult=0、NextRunTime 12:45:00 +08:00、MissedRuns 0，事后只读 status 仍 installed/exact-owned。④ 自然轮报告（canonical gitignored `.verify/artifacts/m14-127-production-drift-watch/`）（本机证据，不入库）：JSON 11023 bytes / SHA-256 `5A6FA1BAC85772BA6B793BA3792E92FBF0D508C9A220FCF7623F853DEB53A80E`、MD 5762 bytes / SHA-256 `8405AA9391AE9F2788FC54794C679ED8885A2E869F733BF90CE4168ACA244AED`；started 2026-09-25T04:30:01Z / ended 04:30:02Z、drift=false、28 pass / 0 fail、七服务 healthy、API/Web digest 恰为 M14-124 批准值（`sha256:c99e…781f` / `sha256:d596…194b`）；本切片 `wc -c` + `sha256sum` 独立重算一致、30 项 JSON 断言全过。修正：M14-129/M14-130「安装需提升令牌」早期推论由本机非提升实测修正为后观测事实（不宣称普遍 Windows 行为；M14-06 LogonTrigger 实证不受影响）；`tools/ops/README.md` 已更新，M14-129 证据 README 以 §7 dated addendum 记录（开发期历史原文不动）。诚实边界：一轮自然成功仅证明 installed + 首轮自然运行——不证明长期稳定性/持续调度可靠性/重启重建覆盖，不构成 production readiness，不解除任何 release gate，`production_ready=false` 不变；Harmony M14-126 attempt 2 继续 BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），不得虚构通过。验证（docs-only）：markdown 结构 sanity + 秘密扫描 0 命中 + `git diff --check` 干净，不运行 pytest。证据 `docs/evidence/m14-131-m129-production-install-natural-run/README.md`。

### M14-130 状态更新

- M14-130 M14-129 进度台账回填（docs-only 切片，分支 `docs/m14-130-m129-ledger-backfill`（独立 worktree，基于 main `44a5a69ff59acf28cd68531943b8ec45fe8ea88e`（PR #217 merge = M14-129 合入，本地 git 全 SHA 复核一致），单 local commit，不 push、不开 PR、不合并）：M14-129（PR #217）功能切片已合并且 PR 与合并后 main 两轮 CI 五项全绿，但原任务书刻意禁改三本台账——本切片零代码、零测试变更、零生产/调度器/设备执行，仅把 M14-129 已验收事实回填 PROJECT_STATUS/ROADMAP/CHANGELOG，恢复 PROJECT_STATUS 唯一进度真相源地位。回填的 M14-129 事实——Production Drift Watch 计划任务 readiness 管理器（feature commit `0e596cea2e67ffac1be285fb84b0cc458ae77b21`，merge commit `44a5a69ff59acf28cd68531943b8ec45fe8ea88e`，本地 git 可验证；PR CI run `36091600466` 五项 job 全部 success，merge 后 main CI run `36091865061` 五项 job 全部 success）：交付 `tools/ops/production_drift_watch_task.py`、`tools/ops/run_production_drift_watch_silent.vbs`、契约测试 `services/api/tests/test_production_drift_watch_task.py`、证据 `docs/evidence/m14-129-production-drift-watch-task/README.md` 与 `tools/ops/README.md` M14-129 段；任务身份 `AIOS-Production-Drift-Watch`（URI `urn:aios:m14-129:production-drift-watch`）；就绪契约 PT15M 重复间隔 > PT10M 执行时限 > 330s 最坏情形只读 drift-watch 子进程预算、Hidden、StartWhenAvailable、IgnoreNew、电池启/不禁、InteractiveToken + LeastPrivilege；VBS 从自身位置解析 repo 路径并以 canonical .venv Python 调用 production_drift_watch.py --execute --confirm "EXECUTE READ-ONLY PRODUCTION DRIFT WATCH"；manager mutation 短语 `EXECUTE PRODUCTION DRIFT WATCH SCHEDULER CHANGE`；结构性 schtasks 白名单——仅全量列表查询、固定名 XML 查询、精确 /Create /TN 固定名 /XML 单临时文件、精确 /Delete /TN 固定名 /F，绝不 /Run、/Change、/End 或 force-create。验证（实现者与 supervisor 独立双复核）：五个相关套件合计 387 passed / 0 skipped（新任务 82、drift watch 96、监控管道任务 79、审计归档任务 53、语音 sidecar 看护 77）；ruff / py_compile / `git diff --check` 全过、秘密扫描零真实命中、post-commit worktree clean。诚实边界：M14-129 是 readiness only——未执行真实 schtasks、未安装/卸载/注册任务、未自然调度、未运行 drift watch、未接触生产、未证明持续监控；readiness 未安装、生产监控未在线；TimeTrigger/Repetition/StartBoundary 注册后规范化在真实安装前仍未验证。下一步：supervisor 应先运行 M14-129 canonical 只读 status/plan acceptance；真实 Task Scheduler 安装需提升令牌，仍是单独的显式受限步骤；Harmony M14-126 attempt 2 继续 BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），不得虚构通过。验证（docs-only）：markdown 结构 sanity + 新增文本秘密扫描 0 命中 + `git diff --check` 干净，不运行 pytest。

### M14-128 状态更新

- M14-128 M14-126/M14-127 进度台账回填（docs-only 切片，分支 `docs/m14-128-m126-m127-ledger-backfill`（独立 worktree，基于 main `cb0f683ee8bad6bc7b48a2e239c03a961ceb2ba6`（PR #215 merge = M14-126 证据合入，本地 git 全 SHA 复核一致），单 local commit，不 push、不开 PR、不合并）：M14-127（PR #214）与 M14-126（PR #215）功能/证据 PR 均已合并且两轮合并后 main CI 均五项全绿，但原任务书刻意禁改三本台账——本切片零代码、零测试变更、零生产/设备执行，仅把两切片已验收事实回填 PROJECT_STATUS/ROADMAP/CHANGELOG，恢复 PROJECT_STATUS 唯一进度真相源地位。下一步：M14-129 需先设计/评估将 production drift watch 从单轮快照接入周期只读监控的调度与预算边界（未设计未实施，不预宣称）；Harmony 设备链路继续等待模拟器目标恢复后重跑 attempt 2，不得虚构通过。验证（docs-only）：markdown 结构 sanity + 新增文本秘密扫描 0 命中 + `git diff --check` 干净，不运行 pytest。

### M14-127 状态更新

- M14-127 Production Drift Watch 只读工具与契约测试（工具/测试/文档切片）：新增 `tools/ops/production_drift_watch.py`——只读校验生产栈是否仍锚定 M14-124 已批准发布镜像：七 compose 服务存在性/健康 + 七容器 state/health + API/Web 运行 tag、运行 image ID、锚点 tag 本地解析三重比对（digest 逐字符精确比对，digest 取不到恒判 drift）；fail-closed（`--execute` + 精确确认短语 `EXECUTE READ-ONLY PRODUCTION DRIFT WATCH` 门禁、子进程三只读形态白名单、无 shell=True、零网络、零 env 读取，AST 契约锁定）；报告 JSON+MD 原子写 gitignored 目录、写盘前 redact_secrets 终防线。同步交付契约测试 `services/api/tests/test_production_drift_watch.py`、`tools/ops/README.md` M14-127 段与证据 `docs/evidence/m14-127-production-drift-watch/README.md`。真实只读 execute（2026-09-25T02:40:25Z）：drift=false，检查 28 pass / 0 fail，7/7 服务 healthy，API `aios/api:m14-124-production`（digest `sha256:c99e28c905208bffbc1576f0c5c9e042af18fd356881cee967078ee38323781f`）与 Web `aios/web:m14-124-production`（digest `sha256:d596f0c726ab690359b196a3c3911f9842b94218b4361ee452413d420a38194b`）运行 tag、运行 image ID、tag 本地解析三重匹配 M14-124 锚点。验证：新增契约测试 96 passed；聚焦回归 382 passed；ruff / py_compile / `git diff --check` 全过。合并收口：feature commit `27d284d4b0a006d6dd2cf129e96eb505df3d4185` 已随 PR #214 合并 main（merge commit `30f703ea50c50a9a4c9b459d4198cbff98442d43`，本地 git 可验证）；PR CI run `36087928019` 五项 job 全部 success，merge 后 main CI run `36088193876` 五项 job 全部 success。诚实边界：单轮快照（无持续调度、未接入 M14-14 监控管道）、只读检测器（发现漂移只产 exit 2 + drift_reasons，绝不修复/重启容器）、不解除任何 release gate、零生产容器 mutation，`production_ready=false` 不变。

### M14-126 状态更新

- M14-126 Harmony current-main 回归证据（verification/docs-only 切片；设备链路 BLOCKED，不得写成设备回归通过）：基于 main `308b2bc`（PR #213 merge = M14-124 生产切换证据合入）真实重跑 Harmony 发布链，tracked 改动仅 `docs/evidence/m14-126-harmony-current-main-regression/README.md`。release build 通过（exit 0，unsigned HAP 220,008 bytes，SHA256 `9EFC6F06CEBCD46374538DD5B7CD155CF21A53FFB5415AB78B457B0DAEF94172`，certutil 独立复核一致，无签名材料参与）；聚焦 pytest `tests/harmony_release` 524 passed / 1 skipped；auth smoke attempt 1（真实 execute/mutation）主机侧 auth 契约 7/7 matched、install/uninstall ok，但 `start` 两次 `focus_window_unreadable` 失败，12 stage = 3 ok / 1 failed / 8 not_run（后续 stage 按设计 previous_step_failed，收尾卸载清理成功）；attempt 2 未消耗——复核确认 `127.0.0.1:5555` 已不可达（hdc tconn Connect failed），按"目标不可达即 blocked"规则停止。最终口径：release build + 离线契约测试 PASS；设备 auth/login UI 链路 BLOCKED（外部模拟器目标离线），不构成设备回归通过；模拟器目标恢复后可重跑 attempt 2。未触碰生产 API/DB/MinIO/语音/容器/secrets；一次性 loopback 后端由 launcher finally 停止并确认结束。合并收口：feature commit `f8812934cd849648a44f834753776b62eb45de2f` 已随 PR #215 合并 main（merge commit `cb0f683ee8bad6bc7b48a2e239c03a961ceb2ba6`，本地 git 可验证）；PR CI run `36087999829` 五项 job 全部 success，merge 后 main CI run `36088372059` 五项 job 全部 success。

### M14-124 状态更新（生产切换与发布验收）

- M14-124 生产切换与发布验收证据回填（证据/docs-only 切片，分支 `ops/m14-124-production-cutover-evidence`，基于 main `97bbe3c77cbb83c1532cdedaeb9d952a89b1a531`）：用户明确批准 build base `684865d1212ca565182fd04edcb3f6a21c9ef88b`、docs-only main `e14be369a4a80267dcaafd41f7475cd44e2166ed`、API digest `c99e28c905208bffbc1576f0c5c9e042af18fd356881cee967078ee38323781f`、Web digest `d596f0c726ab690359b196a3c3911f9842b94218b4361ee452413d420a38194b` 与回滚锚 `m14-117-production` 后，最小范围切换仅重建 API/Web。生产栈 7/7 healthy，五个基础设施容器未重建，FunASR/CosyVoice health 200 且未触碰；端点矩阵 7/7 HTTP 200，Playwright desktop/mobile 验收 `OVERALL=PASS`，监控第二轮 34 ok / 0 warn / 0 critical，recovery dry-run 9/9 pin matched、6/6 healthy，API/Web tail 200 无错误样行且 `leaked_keys=NONE`。官方 `release-readiness` required gates 10/10 pass、`release_ready=true`；optional `turn-tls=missing`，只宣称本机/LAN 生产形态就绪，不宣称公网语音/TURN/TLS 就绪。既有 evidence-cockpit 的 `production_ready=false` 是策略恒定值且其契约永不接收 release-approval，本切片不修改、不绕过；权威发布收口以 `release-readiness` 为准。审批原文、机器转录审批与 55 个 canonical 安全证据均以 SHA256 入档，数据库/上传对象/生产 env 原文不入库。验证（docs-only）：markdown 结构/链接 sanity + 新增文本秘密扫描 0 命中 + canonical SHA256SUMS 55/55 OK + `git diff --check` 干净。证据 `docs/evidence/m14-124-production-cutover/README.md`。

### M14-125 状态更新

- M14-125 current-main 发布证据刷新（证据/docs-only 切片，分支 `ops/m14-125-current-main-release-evidence`（独立 worktree，基于 main `e14be369a4a80267dcaafd41f7475cd44e2166ed`（PR #211 merge = M14-124 证据合入，fetch 后 origin/main 全 SHA 复核一致，精确基点 = 当前 HEAD），单 local commit，push 分支并向 main 开 PR（任务书指令））：M14-123 证据绑定 d7072fd，其后两轮 docs-only 合并（PR #210/PR #211）构成代码绑定门漂移，本切片真实重执行刷新——**ci-main**：归档 head e14be369 唯一 push/main run **35992664886**（run_number 543，completed success，5/5 jobs 精确集合全绿），按 `_eval_ci_main` 契约断言驱动派生 canonical `ci-main.json`（工具产物，不入库；`10849244…`，1203 bytes）；**release-check**：干净 e14be369 执行树从零隔离环境（uv venv 3.12.14 + npm ci 411 packages，运行前 HEAD/porcelain 双核验留痕）full 重跑 **all_green 10/10**（pytest **4555 passed / 33 skipped**，与 M14-123 恰 +0 = docs-only 区间精确对账；e2e 5 步 1086ms）；**provider-smoke 不重跑**，只读复用 M14-117 切换后聚合（同源同哈希 `029ee84f…`，原始时间边界 2026-09-23T23:29:35Z 显式保留，距本切片聚合约 12 小时）；**long-soak 不重跑**，同哈希 `d939c652…` 只读复用（窗口 2026-09-22→23 97 样本全 ok，早于切换且在 m14-70 栈，如实呈现、不制造新窗口）；**evidence-cockpit**：生产状态源 6/6 哈希 MATCH 后原样 staging，staged 10 文件 10/10 IDENTICAL，**cockpit_ready=true、blockers=[]、pass=9/missing=2（release-approval not-staged human-only + turn-tls optional）**，两 code-bound 门 current。**诚实边界：`release_ready=false` / `production_ready=false` 恒不变——release-approval human-only 从未发生，不代拟；零生产触碰（零容器/DB/MinIO/语音/secrets、零部署、零 provider/soak 重跑）。**验证：聚焦契约测试 407 passed + ruff All checks passed + SHA256SUMS 24/24 OK + 契约断言 22 项全过 + 秘密扫描 0 命中 + `git diff --check` 干净。证据 `docs/evidence/m14-125-current-main-release-evidence/README.md`。

### M14-124 状态更新

- M14-124 预审批生产构建证据回填（证据/docs-only 切片，分支 `ops/m14-124-preapproval-build-evidence`（独立 worktree，基于 main `684865d1212ca565182fd04edcb3f6a21c9ef88b`（PR #210 merge = M14-123 证据合入，fetch 后 origin/main 全 SHA 复核一致），单 local commit，push 分支并向 main 开 PR（任务书指令））：回填 supervisor 在干净构建 worktree `D:\AI Learning OS\ai-learning-os-worktrees\m14-124-production-build`（detached @ `684865d`）完成的**审批前生产镜像构建**——API `aios/api:m14-124-production` = `sha256:c99e28c905208bffbc1576f0c5c9e042af18fd356881cee967078ee38323781f`、Web `aios/web:m14-124-production` = `sha256:d596f0c726ab690359b196a3c3911f9842b94218b4361ee452413d420a38194b`，Web build arg `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000`；构建零生产触碰（未启停容器、未接触 DB/MinIO/FunASR/CosyVoice/secrets，未推镜像仓库、未打 tag）。supervisor 独立对比 m14-117-production：每服务**运行时 Config/History/RootFS layers 逐项一致**，仅 BuildKit identity/build ref 元数据与 image descriptor 不同——运行时等价（`2619ea7..684865d` 17 文件全部在镜像输入面外）+ 全新构建 provenance 锚（image Id 实测不同，非 re-tag）同时成立。本切片只读复核：两镜像本地 Id 与登记 digest 逐一一致、生产栈 7 容器 healthy 且仍运行 `m14-117-production`；证据 README 附切换窗口检查单（8 步未执行）与回滚锚 `m14-117-production`（在库、未演练）。**诚实边界：切换未发生、审批未发生——release-approval hash-bound human-only 仍是唯一 required 发布门，零审批证据不代拟；`release_ready=false` / `production_ready=false` 恒不变。**验证（docs-only）：markdown 结构/链接 sanity + 新增文本秘密扫描 0 命中 + `git diff --check` 干净。证据 `docs/evidence/m14-124-preapproval-production-build/README.md`。

### M14-123 状态更新

- M14-123 final-current 发布证据刷新（证据/docs-only 切片，分支 `ops/m14-123-final-current-release-evidence`（独立 worktree，基于 main `d7072fdcd97b233a58386693e27bcd8288975cca`（PR #209 merge = M14-122 合入，精确基点 = 当前 HEAD——final-current 口径：证据基点即切片执行基点，无中间合并漂移），单 local commit，push 分支并向 main 开 PR（任务书指令））：M14-122 证据绑定执行基点 2b1c2dd，其 supervisor 合并轮引入 M14-121 真实测试文件（`test_monitoring_alert_dispatch_runtime.py` +3 测试）后代码绑定门相对合并头即 stale，本切片按既有契约真实重执行收口——ci-main 经 gh api（本地代理 127.0.0.1:7892）归档核验 head d7072fd 的唯一 push/main run **35972347264**（run_number 539，conclusion success，5/5 job 精确集合全绿，每 job head_sha==d7072fd，raw 双响应归档）并按 `_eval_ci_main` 契约断言驱动程序化派生 canonical `ci-main.json`（工具产物，不入库；`d2a38c92…`，1202 bytes，绝不手改 gate JSON）；release-check 在干净 d7072fd 执行树从零隔离环境（uv venv 3.12.14 + 59 packages + npm ci 411 packages，运行前 HEAD/porcelain 双核验留痕）full 重跑 **all_green=true 10/10**（pytest **4555 passed / 33 skipped** in 281.16s，+3 恰为 M14-121 回环运行时测试对账；一次性 SQLite + 回环动态端口 62936 临时 API 已收尾 terminated；e2e 5 步 1093ms）；provider-smoke **不重跑**，只读复用 M14-117 生产切换后真实三步冒烟聚合（**与 M14-122 同源同哈希** `029ee84f…`，564 bytes，generated 2026-09-23T23:29:35Z——生产仍运行 m14-117-production 栈、无新切换事件打破语义有效性，原始时间边界显式保留）；long-soak **不重跑**，同哈希 `d939c652…` 只读复用（817 bytes，窗口 2026-09-22→23 97 样本全 ok，**如实呈现该窗口早于生产切换且在 m14-70 栈，不制造新窗口**）；evidence-cockpit 在 docs 编辑前干净 HEAD 上聚合：6 个生产状态源 6/6 哈希 MATCH 原样 staging（M14-83/M14-85/M14-87 canonical 不改写；M14-117 切换后 preflight 5/5 作为语义支撑引用，其 JSON 缺 `gate` 自声明按契约不能 stage、绝不手改补字段），staged 10 文件 10/10 IDENTICAL 外部复核，**cockpit_ready=true / blockers=[] / evaluator pass=9 / pending=0 / blocked=0 / missing=2 / malformed=0 / tampered=0（release-approval not-staged human-only 不计 blocker + turn-tls optional）**，两 code-bound 门均 current（ci-main 内嵌头 / release-check flag 声明头）。**诚实边界：release_ready=false / production_ready=false 恒不变——release-approval human-only 从未发生，本切片不触碰不代拟；生产仍运行 m14-117-production，本切片零生产触碰零部署；代码绑定证据只对 d7072fd 时点成立，main 前移即再 stale。**验证：聚焦契约八套件 407 passed（canonical venv、专用 basetemp）+ ruff All checks passed + SHA256SUMS 23/23 + JSON 契约断言 22 项全过 + 秘密扫描 0 命中 + `git diff --check` 干净。证据 `docs/evidence/m14-123-final-current-release-evidence/README.md`。

### M14-122 状态更新

- M14-122 current-main 发布证据刷新（证据/docs-only 切片，分支 `ops/m14-122-current-main-release-evidence`（独立 worktree，基于 main `2b1c2dd4783166576f00faf5088e7391ab4cc173`（PR #206 merge = M14-119 合入，精确基点），单 local commit，不 push，待 supervisor 复核）：PR #205/#206 两轮真实代码/测试变更使 M14-116 @ 2619ea7 代码绑定证据 stale，本切片按既有契约真实重执行——ci-main 经 gh api 归档核验 head 2b1c2dd 的唯一 push/main run **35952447109**（run_number 533，conclusion success，5/5 job 精确集合全绿，raw 双响应归档）并按 `_eval_ci_main` 契约断言驱动程序化派生 canonical `ci-main.json`（工具产物，不入库；`e55e57f5…`，绝不手改 gate JSON）；release-check 在干净 2b1c2dd 执行树从零隔离环境 full 重跑 **all_green=true 10/10**（pytest **4552 passed / 33 skipped**，+119 恰为 M14-118 43 + M14-119 76 新增测试对账；一次性 SQLite + 回环动态端口 53843 临时 API 已收尾）；provider-smoke **不重跑**，只读复用 **M14-117 生产切换后**真实三步冒烟聚合（`029ee84f…`，generated 2026-09-23T23:29:35Z，m14-117-production 栈——按「源哈希与语义仍有效才复用」取代 M14-115 切换前聚合）；long-soak **不重跑**，同哈希 `d939c652…` 只读复用（97 样本全 ok 窗口，如实呈现窗口早于生产切换，切换后 24h soak 尚不存在）；evidence-cockpit 在 docs 编辑前干净 HEAD 上聚合：6 个生产状态源 6/6 哈希 MATCH 原样 staging（M14-83/M14-85/M14-87 canonical 不改写；M14-117 切换后 preflight 5/5 pass 作为语义支撑引用，其 JSON 缺 `gate` 自声明按契约不能 stage、绝不手改补字段），staged 10 文件 10/10 IDENTICAL 外部复核，**cockpit_ready=true / blockers=[] / evaluator pass=9 / missing=2（release-approval not-staged human-only 不计 blocker + turn-tls optional）**，两 code-bound 门均 current（ci-main 内嵌头 / release-check flag 声明头）。**诚实边界：release_ready=false / production_ready=false 恒不变——release-approval human-only 从未发生，本切片不触碰不代拟；生产仍运行 m14-117-production，本切片零生产触碰零部署；代码绑定证据只对 2b1c2dd 时点成立，main 前移即再 stale。**验证：聚焦契约测试 407 passed + ruff All checks passed + SHA256SUMS 23/23 + JSON 契约断言 22 项全过 + 秘密扫描 0 命中 + `git diff --check` 干净。证据 `docs/evidence/m14-122-current-main-release-evidence/README.md`。Supervisor 合并轮（2026-09-24）：按指令 fetch 并 merge current origin/main `f67cbe27a56d476fec2bdc23d51002b12c01219e`（PR #207/M14-121、PR #208/M14-120 已含），三本台账冲突按 M 号降序约定解决、三个切片条目全保留；**M14-122 证据不重跑、不迁移——ci-main/release-check 仍绑定执行基点 2b1c2dd，本条目不构成 f67cbe2 或合并头上的证据重跑、亦非 final-current 证据**（合并引入 M14-121 真实测试文件后，代码绑定门相对合并头即再 stale，刷新留待后续切片）；gitignored 原始证据原样保留；合并树上聚焦契约八套件复跑 **407 passed**（canonical venv、专用 basetemp）+ `git diff --check` 干净；分支按 supervisor 指令 push 并向 main 开 PR。

### M14-121 状态更新

- M14-121 监控告警分发回环运行时闭环（测试/文档切片，分支 `ops/m14-121-alert-dispatch-loopback-runtime`（独立 worktree，基于 main `2b1c2dd4`（PR #206 merge = M14-119 合入，精确基点），单 local commit，不 push）：新增黑盒集成测试 `services/api/tests/test_monitoring_alert_dispatch_runtime.py`，闭合 M14-119 契约测试（FakeTransport 注入）留下的「真实 Transport（http.client 直连）运行时行为未实证」边界——ephemeral 回环接收器（仅绑定 127.0.0.1 动态端口、用毕全清理、无法绑定即整套 skip 绝不假通过；头契约仅内存断言，记录面只留布尔/哈希/固定词汇，token/URL 绝不落盘）+ 真实 CLI 子进程（`--allow-loopback-http --execute --confirm "EXECUTE MONITOR ALERT DISPATCH"` + 临时 secret `http://127.0.0.1:<动态端口>/hook`）实证：**真实 2xx 交换**（接收器恰一次 POST＝零重试运行时面；Bearer Authorization/Content-Type/Accept/User-Agent/路径/方法头契约在真线上成立；线上 body 的 SHA-256/字节数与工具落盘 dispatch 报告登记的 payload.sha256/bytes 逐字节对账；报告 SHA-256 独立重算对账；payload 顶层/报告块键集精确）；**sanitized 报告/台账**（dispatch-ledger.jsonl 恰一行 15 键精确、值与实测一致；dispatch-*.json/.md 恰各一份 dispatch_status=sent；token/完整 URL/127.0.0.1 字面量/`/hook` 路径绝不出现在任何落盘工件与子进程 stdout/stderr）；**幂等重复拒绝**（同报告二次 execute → exit 2 + duplicate-dispatch + 接收器零重发 + 台账/工件零追加）；**fail-closed 豁免门运行时收紧**（同一回环 URL 不加旗标 → scheme-not-https 拒绝、零请求、零工件）。零工具源码改动（M14-119 fail-closed 语义零触碰——URL 校验/零重试/payload 界/台账/确认门全维持）。新测试 3 passed + 既有 76 项契约测试 + 监控家族 8 套件回归全绿 + ruff（默认+F,E9）+ py_compile + `git diff --check` + 新增行秘密扫描全净。诚实边界：**仅本机回环**（零外部端点/零 DNS 主机名/零生产服务容器 DB secret 接触）；TLS/证书/代理/远端 3xx/限流面运行时行为仍未实证，首次真实外发仍留待 supervisor 获准窗口；`release_ready=false` / `production_ready=false` 恒不变，不解除任何 release blocker。证据 `docs/evidence/m14-121-alert-dispatch-loopback-runtime/README.md`。

### M14-120 状态更新

- M14-120 Harmony current-main 模拟器回归（构建 + 真实 auth smoke 全链路，分支 `harmony/m14-120-current-main-regression`（独立 worktree，基于 main `2b1c2dd`（PR #206 merge，精确基点），单 local commit，不 push））：对 current main 真实重跑 Harmony 发布链两步——① 模拟器门禁复核（未 stop/restart；目标恒为 Pura 90 模拟器 `127.0.0.1:5555`，boot=true / API 24 / emulator 6.1.0.117；同刻 `127.0.0.1:15566` 为 Kaihong BotBook，从未用作目标）；② `release_build.py --quiet` 构建通过（exit 0，unsigned HAP `entry-default-unsigned.hap` 220,008 bytes，SHA256 `64F344BE0DAFC143EABCCD19B4CD51AF13278939C710268671DC324E4D51C4D1`，certutil 独立复核一致，无签名材料参与）；③ `auth_smoke_launcher.py --execute --confirm-mutation --target 127.0.0.1:5555` 真实执行通过（exit 0，status=executed）：一次性 loopback 后端 AuthSmokeServer 127.0.0.1:62849（pid 52360，OS 分配端口、隔离 SQLite、合成用户，stop_errors=[]），主机侧 auth 契约 7/7 matched，模拟器 UI 12 步 = 11 ok + 1 not_run（唯一 `auth_off_local` 为 expect_auth=on 时的设计性跳过），request_failures=[] / warnings=[] / toolchain_failures=[]，mutation/cleanup=true（收尾卸载还原）。诚实边界：未签名 HAP、模拟器非真机、loopback 后端非生产后端——不构成签名/真机/生产就绪声明；零生产容器/DB/MinIO/语音/secret 接触；`production_ready=false` 不变。证据 `docs/evidence/m14-120-harmony-current-main-regression/README.md`（前一轮 2026-09-18 部分执行的诚实 not_run 门禁历史原样保留）。

### M14-119 状态更新

- M14-119 监控告警外发分发最小闭环（实现/测试/文档切片，分支 `ops/m14-119-monitor-alert-dispatch`（独立 worktree，基于 main `3d2874b9`（PR #205 merge = M14-118 合入，精确基点），单 local commit，不 push）：新增 `tools/ops/monitoring_alert_dispatch.py` 为既有监控家族（monitor → history → insights → pipeline）补上缺失的最小外部告警分发路径——校验既有 production_monitor JSON 报告（schema/身份/时间戳/stem 复用 `monitoring_history` 单一事实源常量；counts ↔ alerts、overall ↔ counts/partial 重算对账——只对账不重判）后在**既有 alerts 之上**判定分发（warn/critical 告警或 incomplete 才发；ok 零告警 → skipped-no-alerts exit 0 零发送）。默认 plan/validate 零网络零分发（Transport 绝不构造，计数工厂测试锁定）；execute 需 `--execute` + `--confirm "EXECUTE MONITOR ALERT DISPATCH"`（一字不差）+ 操作者 secret 文件三者齐备。单一通用 HTTPS webhook sink：URL/token 恒来自操作者 secret JSON（允许键集合恰 {url, token}，未知键拒绝，大小硬顶双检，gitignored 由操作者负责），**绝不回显、绝不入任何输出**；URL fail-closed 校验——生产恒 https，http 仅经显式 `--allow-loopback-http` test-only 旗标放行且仅限字面回环 IP，字面私网/RFC1918/链路本地（含 169.254.169.254）/未指定/组播/保留 IP 与 localhost 名称一律拒绝，userinfo/query/fragment/坏端口拒绝。出站 payload 版本化 + 固定词汇 + 有界（schema/tool/milestone/event/报告身份 stem+SHA-256+canonical collected_at/counts/`check_id:subject:severity` alert codes ≤64 条超界截断计数显式；ASCII-safe 紧凑编码 + 16 KiB 硬顶复检）——绝无原始日志/env 值/端点/token/容器体/DB URL/绝对本地路径/阈值 detail。fail-closed 面：malformed 报告、缺失/oversize/invalid-JSON secret、unsafe URL、非 2xx（含 3xx 不跟随重定向）/超时/连接异常、输出目录 symlink（先于发送）、报告工件名防碰撞（CSPRNG 后缀+递增换名绝不覆盖）、台账 malformed/字段非法/重复记账；**失败的分发恒可见（dispatch_status=failed）且绝不入台账、绝不报告为 sent**；成功后台账写失败照实入档 sent-ledger-unrecorded exit 2。sanitized 分发台账 `dispatch-ledger.jsonl` 仅成功后原子追加（整读+追加+tmp+fsync+os.replace 重写），同报告 SHA-256 已 sent → duplicate-dispatch 拒绝且零 Transport 调用（幂等门先于发送）。首片刻意最小：单 sink、单次发送、零重试、无 SMTP/Alertmanager/UI/调度集成。契约测试 `services/api/tests/test_monitoring_alert_dispatch.py` **76 项全过**（结构契约/门禁/报告校验/SSRF×23/secret/成功/no-alert/HTTP 失败/幂等台账/原子写/symlink/脱敏/固定词汇——全部注入 FakeTransport/FakeClock 构造上零网络）+ 监控家族回归全绿 + ruff（默认+F,E9）+ py_compile + `git diff --check` + 新增行秘密扫描全净。**诚实边界：本切片未联系任何真实外部端点（含未起回环接收器做真实 HTTP 交换）——真实 Transport 运行时行为未实证，首次真实外发留待 supervisor 获准窗口；DNS 主机名不做解析 pin（解析后落私网的 TOCTOU 面不在本切片防护范围）；`release_ready=false` / `production_ready=false` 恒不变，不解除任何 release blocker。**证据 `docs/evidence/m14-119-monitor-alert-dispatch/README.md`。

### M14-118 状态更新

- M14-118 post-cutover evidence watch 只读工具与契约测试（工具/测试/文档切片，分支 `ops/m14-118-post-cutover-watch`（独立 worktree，基于 main `1a89559`（PR #204 merge = M14-117 合入，精确基点），单 local commit，不 push）：新增 `tools/ops/post_cutover_watch.py` 把 M14-117 切换后 canonical 证据完整性检查固化为单一 fail-closed 只读工具——默认 plan 零副作用（零读零写、stdout 不回显绝对路径/secret），显式 `--execute` 才读取证据；SHA256SUMS 严格解析（64 位小写 hex + 两空格 + 相对 POSIX 路径；恰一个行尾 `\r` 容忍——实测 canonical 索引即 Windows PowerShell 生成的 CRLF 文本，行中间 CR/控制字符仍拒绝；空索引/坏 hex/单空格/空行/首尾空白、`..` 穿越/绝对路径/反斜杠/盘符/`//` 空段、同路径重复、自引用一律固定词汇 fail-closed）；9 项分组/关键文件集合契约（provider-smoke 8 / monitor 4 / browser 5 / rc-smoke 2 / cutover 3 / endpoints 2 / recovery 1 具名文件集合精确匹配 + key-files 8 关键文件 + index-integrity 总条目恰 25 且集合 == 7 分组并集）；逐文件 symlink（目标+祖先）/缺失/读取/哈希复核（expected/actual 双指纹登记）；报告 JSON+MD 原子落盘全新目录，仅相对路径/字节数/SHA-256/固定词汇状态与原因——绝无文件内容/env 值/token/password/完整 DB URL/容器日志正文；零墙钟（报告无时间戳字段，同输入两次运行输出逐字节相同）。退出码 0 plan / 1 verified（仅证据清单完整）/ 2 可判定失败（诚实 failed 报告落盘）/ 3 结构性拒绝（零输出）。零网络/零子进程/零 env 读取/零生产接触，经源码 token 扫描 + AST import 白名单/禁动态执行/禁直接 open + socket/subprocess 双阻断端到端锁定。契约测试 `services/api/tests/test_post_cutover_watch.py` **43 项全过**（含 CRLF 容忍与行中 CR 拒绝、路径逃逸×10 参数化、脱敏标记 token 不进任何输出、零墙钟确定性）；ruff（默认+F,E9）+ py_compile + `git diff --check` + 新增文件秘密扫描全净。开发中对真实 canonical 证据树一次只读 `--execute` 冒烟：exit 1 verified、25 条目、9 检查全过、25 文件哈希一致（时点事实，临时输出未归档）。**诚实边界：本切片未执行生产巡检、未验证回滚、未解除 release-approval/human-only；`release_ready=false` / `production_ready=false` 恒不变——通过仅表示 evidence inventory verified。**证据 `docs/evidence/m14-118-post-cutover-watch/README.md`。

### M14-117 状态更新

- M14-117 生产切换与运行验收证据收口（真实生产切换 + 验收/docs-only 回填，分支 `ops/m14-117-production-cutover-evidence`，文档基点 main `6cc20dfe9656c20f6663433c72c5441a62c9b574`，生产发布源 `2619ea77f3db291901e48eacdeea064b6f9b6fdb`；两 commit 差异仅 M14-116 docs-only，运行时代码一致）：切换前只读 preflight 5/5（Alembic `0027_audit_chain`、审计链 valid、锚 up-to-date、治理计数全 0），备份 `aios-backup-v1` 30 表/2 文件并锚定 manifest SHA256 `09dd1d83…5716aa9`；env 仅改 API/Web image tag 两键、键集合不变、compose config pass。生产 API/Web 切至 `m14-117-production`：API 镜像 `sha256:a10b4b62…8db37b5` / 容器 `c240a736…16b8bfd`，Web 镜像 `sha256:95aff24f…aacd03c` / 容器 `11cb1203…0bf7b0`，双容器 healthy；Postgres/Redis/LiveKit/MinIO/SearXNG 未重建且 healthy，FunASR/CosyVoice managed-running 未触碰。切换后 provider smoke local 三槽位 pass（search 4783ms results=5；ASR 1312ms/42 bytes + TTS 3079ms/226604 bytes RIFF WAV；LLM 11854ms、正文 12 chars、rubric `[True,True]`、confidence 1.0；4 个失败 attempt 原样保留）；浏览器 desktop/mobile `/` 与 `/login` `OVERALL=PASS`（零 page error、零意外 console error、零横向溢出）；监控第二轮 34 ok/0 warn/0 critical、partial=false、monitoring_ready=true；端点正式复测 7/7 200（SearXNG 实际端口 8878，8888 错误端口 attempt 保留）；API/Web 日志扫描无错误/异常/密钥泄漏；canonical env recovery dry-run OK（compose config pass、9/9 pin、6/6 healthy、语音引擎 healthy untouched）。RC workflow run `35930556891` @ `release/2619ea7-rc` success，artifact `10780298803` digest `sha256:e86f9298…ab9727d`；本地隔离 RC 5 服务 healthy、8/8 probes pass、容器/卷 0 残留，报告 failed 仅因无关 `moneyprinterturbo-api` 状态文本漂移，不改写结论。诚实边界：`release-approval` human-only 从未发生，`release_ready=false` / `production_ready=false` 不变；时点证据不承诺窗口外状态；回滚材料齐备但回滚演练未执行。证据 `docs/evidence/m14-117-production-cutover/README.md`（gitignored canonical 25 文件 + SHA256SUMS）。

### M14-116 状态更新

- M14-116 current-main 发布证据刷新（ci-main + release-check 真实重跑 + provider-smoke 首次 stage + long-soak 只读复用 + cockpit 零 blocker 聚合）·证据刷新切片（分支 `ops/m14-116-current-main-release-evidence`（独立 worktree，基于 main `2619ea77f3db291901e48eacdeea064b6f9b6fdb`（PR #202 merge = M14-115 合入，精确基点），单 commit，push 分支并开 PR（任务书指令））：M14-107 证据 @ 22a9cbf 对 2619ea7 已 stale——刷新代码绑定两门、首次 stage provider-smoke 真实 pass 证据、long-soak 同哈希只读复用，以 M14-91 cockpit 重新聚合；绝不手改 gate JSON、绝不合成 pass、绝不搬运哈希不符旧 JSON。ci-main：gh api 归档 raw runs/jobs，断言全过（push/main 唯一 run、5/5 jobs 精确集合、run_number 525）后按 `_eval_ci_main` 契约程序化派生——run **35921247552**（2026-09-23T21:15:02Z）。release-check：worktree 从零 uv venv 3.12.14 + npm ci，运行前复核 HEAD==2619ea7 且 porcelain 空，`release-check-isolated --json` **exit 0 / all_green=true / 10/10 pass**（pytest **4433 passed**/33 skipped/1 warning in 269.80s，较 M14-107 的 4233 恰 +200 = 区间各切片新增测试累计对账；产物逐字节复制为 canonical）。provider-smoke：不重跑、零 provider/生产接触——M14-115 supervisor 恢复轮真实聚合产物（2026-09-23T18:57Z，local 拓扑三槽位 pass）SHA256 `899feecb…` 逐字节一致复用 stage（首次进入 cockpit 聚合）。long-soak：不重跑——M14-106 运维轮 24h 窗口 pass 审计同哈希 `d939c652…` 只读复用（97 ok/0 warn/0 critical，max gap 17.25m ≤ 20，span 恰 1440）。cockpit：docs 编辑前重新聚合，6 个生产状态源 staging 前 sha256 复核与 M14-91 登记值全 MATCH（6/6），显式声明 current-head 与 release-check head=2619ea7。结果：**pass=9 / pending=0 / blocked=0 / missing=2 / malformed=0 / tampered=0**，**cockpit_ready=true / cockpit_blockers=[] / required_not_staged=[] / exit 0——M14-91 cockpit 落地以来首次**（pass 7→8→9、blocker 2→1→0）；ci-main/release-check stale=**current**；**release_ready=false / production_ready=false 不变**——not_pass_required 恰为 `release-approval`（human-only 从未发生，cockpit 永不接受、不计 blocker——「无技术 blocker」与「不可放行」同时成立），not_pass_optional 为 `turn-tls`；staged 10 文件（9 门 + anchor companion）**10/10 IDENTICAL**（工具断言 + 外部复核，清单归档 canonical staged-inventory.txt）。验证：聚焦契约八套件 **407 passed, 1 warning**（6.83s；Windows 坑：pytest --basetemp 需先 mkdir -p 父目录链）+ ruff（services/api）全绿 + SHA256SUMS `tr -d '\r'` 后 **18/18 OK** + JSON 契约断言 **53 项全过** + canonical 18 文件秘密扫描 0 命中 + `git diff --check` 干净。证据 `docs/evidence/m14-116-current-main-release-evidence/README.md`（唯一入库证据文件；gitignored canonical 18 文件 + SHA256SUMS）。诚实边界：cockpit_ready=true ≠ 可发布（release-approval human-only 缺席即不放行）；provider-smoke/long-soak 为各运维轮时点证据不承诺窗口外状态；production-state 五门为历史 canonical 快照呈现、效力判断留 supervisor；生产仍运行 m14-70 镜像，零生产触碰、不授权任何部署；代码绑定门只对 2619ea7 成立、main 再前移即再 stale。同步更新 CHANGELOG（M14-116 条目）与 PROJECT_STATUS 顶部任务结构（M14-116 接替顶部、M14-115 移为次席）。

### M14-115 状态更新

- M14-115 provider-smoke 当前生产恢复固化与 preflight search 超时缺陷修复（恢复证据固化/缺陷修复/文档切片）·分支 `ops/m14-115-provider-smoke-current-recovery`（独立 worktree，基于 main `cf0a512`（PR #201 merge = M14-114 China Bing 直连引擎合入，精确基点），单 local commit，不 push）。背景：supervisor 生产恢复（只 recreate searxng 一个容器、API/Web/Postgres/Redis/MinIO/LiveKit 容器 ID 未变；China Bing `https://cn.bing.com` 直连启用；出站 `socks5h host-gateway:7892`，不回显 secret）后真实三步冒烟全 pass（search 10342ms results=5 query_len=21、local-voice ASR 2682ms/42 bytes + TTS 22490ms/241964 bytes RIFF WAV 25532ms、llm 11945ms 正文 12 chars rubric [True,True] conf=1.0，`provider-smoke-aggregate` 三项 pass 2026-09-23T18:57Z），失败 attempt 如实保留（search×3 = WSLENV 透传漏项非 provider 失败；llm×1 = thinking-only 空 content 脚本正确 fail，MAX_TOKENS 1024 后过）。同期暴露 preflight 工具缺陷：`provider-smoke-preflight` 单一 10s 探测超时对 search（唯一触发真实上游聚合的预检，实测聚合延迟 10.3s/12.6s/18.5s）误报 `endpoint_timeout`。修复：新常量 `SEARCH_PROBE_TIMEOUT_SECONDS = 30.0`（search 档）+ `_probe_json` keyword-only `timeout_seconds` 参数（voice/LLM 调用点零改动、10s 语义不变）+ 报告 search 槽位透出 `probe_timeout_seconds`（归因可检视）+ docstring/CLI help/DEVELOPMENT.md 分档文案；不新增配置面（两档固定常量不开放覆写）。验证：preflight 55 passed（基线 54+新增超时分档契约测试）+ searxng_local_provider 17 passed + provider_smoke_evidence 128 passed + ruff（默认与 F,E9）+ py_compile + git diff --check 全净。**诚实边界：不声称 release_ready/production_ready（long-soak/审批链/发布材料缺位）；本切片零生产触碰、零 secret 读取；preflight 修复后未对生产 searxng 重跑（30s 档正确性由契约测试+真实延迟样本论证）。**证据 `docs/evidence/m14-115-provider-smoke-current-recovery/README.md`（8 个 gitignored JSON SHA256+字节数锚定）。

### M14-112 状态更新

- M14-112 provider-smoke 前置只读预检与失败归因面（实现/测试/文档切片）·分支 `ops/m14-112-provider-smoke-preflight`（独立 worktree，基于 main `2b81ec841a9a9f30917961a2058f0f33688cd5b4`（PR #199 merge = M14-111 合入，精确基点），单 local commit，不 push）：新 ops 模块 `provider_smoke_preflight.py` + CLI `provider-smoke-preflight`——对 provider-smoke 门三 provider 做**有界只读 HTTP 预检**（10s 固定超时、GET-only、不追 redirects）：search/SearXNG `/search?format=json` 形状 + `unresponsive_engines` 上游归因、local 拓扑 ASR/TTS `/health` listener 就绪、LLM `/api/ps` 模型驻留（端点缺席/模型缺席/超时/HTTP 失败/响应畸形五类清晰区分）；cloud/hybrid 语音槽位不检凭据如实 not_probed。固定 status/reason/recommendation 闭集（建议全部指向外部动作）；provider 键与语音拓扑直接 import release-readiness/provider-smoke-evidence 权威常量防漂移；loopback 探测恒 trust_env=False + ambient 代理压力布尔观测（代理值绝不输出）；endpoint 含 userinfo（user-only/user:password）/query/fragment 一律先于探测 fail-closed 拒绝不回显（凭据绝不进入探测与报告），远端自报名单（unresponsive 引擎名/错误类、驻留模型名）逐项 128 码点截断 + 控制字符剔除——报告体量确定上界（supervisor 修正 Round 1/2）。只读护栏：stdout-only 零子进程/零文件写入/零服务变更/零 secret 读取（ast 守卫测试锁定）；不生成 provider-smoke.json、报告恒 production_ready=false/release_readiness_evidence=false 且被门评估器 MalformedEvidence 拒收（预检 pass 只代表前置可观测就绪）。当前 main 基点真实只读预检：voice ready、search not_ready/upstream_failure（五引擎全 HTTP connection error）、llm not_ready/endpoint_absent（11434 连接被拒）、overall blocked——M14-104 blocker 归因先于冒烟即得。验证：新契约测试 54 passed（零网络）+ 邻域十一套件 359 passed + CLI 依赖面六套件 234 passed/2 skipped + ruff（默认与 F,E9）+ py_compile + git diff --check 全净。**诚实边界：未运行任何冒烟、不解除任何 release gate；search/llm 解除是外部运维动作留 supervisor 决策；production_ready=false 不变。**证据 `docs/evidence/m14-112-provider-smoke-preflight/README.md`。

### M14-111 状态更新

- M14-111 监控管道四步序列自然调度验收（docs-only 回填）·分支 `ops/m14-111-monitoring-pipeline-natural-acceptance`（独立 worktree，基于 main `196da05a6e1e3c0971c1f93c84d9bcb1d46f6e62`（PR #198 merge = M14-110 合入，精确基点），单 local commit，不 push）：把 M14-110 四步管道合入后的**第一个自然调度轮**回填为可审计仓库证据——计划任务 `AIOS-Monitoring-Pipeline` 于 2026-09-23T13:00:01Z–13:00:03Z 自行执行（本切片零执行、零生产触碰，supervisor 独立验收 + canonical gitignored 工件只读复核一致）：`schema_version=1`、`config.sequence` 精确 `[monitor, history, insights, calibration]`、`overall_status=ok`；monitor ok/0/1.210s、history ok/0/0.297s、insights ok/0/0.146s、calibration ok/0/0.138s；锁 acquired+released；calibration 命令身份精确 `['<python>','tools/ops/monitoring_threshold_calibration.py','--format','json']`；`calibration.json`（工具产物，不入库） 8909 字节 SHA-256 `2b53fe9b…ed9f0`（persisted-from-stage-stdout、ASCII-safe）为第四步首次由真实调度轮产出；六个被引用工件哈希/尺寸独立重算全 MATCH（复核早于 13:15 后续自然轮；固定名工件为最新成功轮产物、后续成功轮按设计覆写——13:00 首轮权威绑定 = 13:00 报告内 SHA-256/bytes，当前固定名文件哈希随后续成功轮而异**属预期、非篡改**；后续 13:15 自然轮亦已全步 ok 并触发该预期覆写）；标定 scanned 500/取最新 200（ok=200/warn=0/critical=0），建议仅咨询性、零阈值变更；13:00 轮为该目录首个四步报告（12:45 及更早均三步）。**诚实边界：仅证明 M14-110 合入后第一个自然四步轮端到端 ok（单轮 ≠ 长期稳定性）；不解除 provider-smoke/release approval/任何 release gate；`production_ready=false` 不变。**证据 `docs/evidence/m14-111-monitoring-pipeline-natural-acceptance/README.md`。

### M14-110 状态更新

- M14-110 监控阈值标定管道集成（实现/测试/文档切片）·分支 `ops/m14-110-monitoring-calibration-pipeline`（独立 worktree，基于 main `abdde29c700dd15ea5ad15a703c2009e3962d579`（PR #197 merge = M14-109 合入，精确基点），单 local commit，不 push）：把 M14-109 阈值标定/评估工具集成为 `monitoring_pipeline.py` 的**显式可测试第四步**——monitor → history → insights → calibration。固定形态仅 `--format json`（输入面全部经校准工具既有默认值生效，管道 CLI 零校准注入面）；**唯一 stdout 捕获步**——JSON 产物契约校验（schema_version/tool 精确匹配、交叉 pin standalone 常量）→ 管道独占持久化固定名 `calibration.json`（工具产物，不入库；校准工具零文件写入契约不变，history.jsonl 绝不改动）；malformed/契约不匹配/非零退出/超时/写入拒绝均为可见失败，失败/跳过轮绝不写、绝不引用旧产物；超时 calibration 1–5s（默认 5s，supervisor Round 1 边界——四步硬顶之和 715s 对 PT12M=720s 恒留 ≥5s 管道自身开销，三步既有硬顶 710s pin 不变）；报告 schema 保持 v1（add-stage-keep-version，M14-21 先例）；`pipeline_incident_review` 消费面最小同步（四步报告与旧两步/三步同面可解析 + calibration 失败归因词汇）。**standalone 工具唯一调整**：json 模式恒 ASCII-safe（ensure_ascii 转义，JSON 语义逐键等值、M14-109 既有 57 项测试零改动全过）——根除 Windows ACP=cp936 调度链路下 GBK stdout 被 UTF-8 捕获的字节损坏（supervisor 无 PYTHONUTF8 真实冒烟：输出两轮 SHA-256 相同、9061 字节、零非 ASCII；输入 SHA-256 前后不变）。**诚实边界：本切片零真实管道 execute、零调度注册/改动——第四步真实调度轮尚未发生（切片时点快照；已由 M14-111 自然轮验收补齐：2026-09-23T13:00Z 首个自然四步轮全 ok）；不构成 production readiness 宣称，不解除任何 release gate；`production_ready=false` 不变。**验证：监控家族九套件全绿 + py_compile + ruff（默认与 `--select F,E9`）+ `git diff --check` 全净。证据 `docs/evidence/m14-110-monitoring-calibration-pipeline/README.md`。

### M14-109 状态更新

- M14-109 监控阈值标定/评估工具（实现/文档切片）·分支 `ops/m14-109-monitoring-threshold-calibration`（独立 worktree `m14-109-monitoring-threshold-calibration`，基于 main `ef95ab699f900c416850a62762521b69681a549f`（PR #196 merge = M14-108 合入，精确基点），单 local commit，不 push）：填补 monitoring 家族「阈值随时间的标定」工程缺口——新工具 `tools/ops/monitoring_threshold_calibration.py` + 契约测试 `services/api/tests/test_monitoring_threshold_calibration.py`，把 M14-13 canonical `history.jsonl` 变成**离线、只读、fail-closed 的阈值标定/评估面**。单一事实源（零平行 schema）：画像/schema 常量与行级加载复用同仓 `monitoring_history` + `monitoring_insights.parse_history_text` 已测语义（M14-108 同款）；**既有阈值基准与配置界复用同仓 `production_monitor` 常量**（1000/5000ms、5/20 及 MIN/MAX——仅导入常量定义，从不调用其采集/网络/子进程面）；M14-13/M14-15/M14-108 三既有工具零行为改动（监控家族回归 300 passed 实证）。标定面：`--samples` 有界窗口（默认 200、界 1–5000，窗口 = 最新 N 条 + 显式截断计数；全文件行级校验恒先行，不伪造时序/不填充缺失点）；分位数 min/p50/p90/p95/p99/max（**nearest-rank 明确口径**）；候选阈值建议 warn=窗口 p95/critical=窗口 p99（`applicable` 机械判定 + 固定词汇不适用原因 degenerate-window/below-minimum/above-maximum，建议值如实保留绝不抬升）；阈值评估（告警语义 `value >= warn`/`>= critical` 含边界与 production_monitor 同口径；coverage_rate/alarm_rate/critical_rate；**ok_status_conflict = 阈值评估结果与历史 overall_status==ok 样本的代理分歧**（不是误报率/真值标注），分母 = 窗口样本总数）；配置阈值（缺省即既有阈值）与建议阈值双评估并排 = 建议与既有阈值对比；restart 阈值为 M14-23 增量语义，累计 restart_counts 不作标定输入——诚实排除。只读纪律：零网络/零子进程/零 env 读取/零计划任务/零生产接触/**零文件写入**（只读 Store 协议层面即无写面，只写 stdout）；symlink/缺失/目录拒绝；malformed/乱序/重复/混档/超 5000 一律拒绝且零部分输出；零墙钟（同参数两次运行 stdout 逐字节相同）。**诚实边界：这是离线标定/评估工具，不改变生产阈值、不接外部告警、不解除 provider-smoke/long-soak/release gates，不授权任何部署；本切片从未对真实生产 history.jsonl 执行过标定/评估（全部验证基于合成 fixture）；production_ready=false 不变。**验证：聚焦契约测试 **57 passed** + 监控家族回归（calibration/history/insights/query 四套件）**357 passed** + ruff（默认规则与 `--select F,E9`）全绿 + py_compile + 真实 CLI 端到端 smoke（canonical venv 直跑，producer 函数生成 canonical 形状 fixture，summary/json 双形态 rc=0、nearest-rank 精确对账、建议与既有阈值对比完整可见）+ `git diff --check` 干净。证据 `docs/evidence/m14-109-monitoring-threshold-calibration/README.md`。同步更新 CHANGELOG（M14-109 条目）、PROJECT_STATUS 顶部任务结构（M14-109 接替顶部、M14-108 移为次席）与 tools/ops/README.md（M14-109 章节）。

### M14-108 状态更新

- M14-108 监控历史时序查询工具（实现/文档切片）·分支 `ops/m14-108-monitoring-history-query`（独立 worktree `m14-108-monitoring-history-query`，基于 main `9729fa5b1b5bddba1331ef599911e9d2c832c15a`（PR #195 merge = M14-107 合入，精确基点），单 local commit，不 push）：把 M14-13 `monitoring_history.py` 已产出的 canonical `history.jsonl` 固化为**安全、离线、可测试的只读查询面**——新工具 `tools/ops/monitoring_history_query.py` + 契约测试 `services/api/tests/test_monitoring_history_query.py`。单一事实源（零平行 schema）：画像/schema 常量复用同仓 `monitoring_history`（六服务/五端点/schema 版本/时间戳解析/nearest-rank percentile/退出码），canonical 行级校验**委托** `monitoring_insights.parse_history_text` 已测语义（行 schema 严格校验/行序严格递增/单一 project/样本量界 1–5000，固定词汇拒绝原因透传）——两既有工具零行为改动（监控家族回归 300 passed 实证）。有界参数全 fail-closed 且先于任何读取（参数拒绝路径 RealStore 零构造结构性证明）：`--start`/`--end` UTC 时间窗（**两端含边界**，start>end 拒绝）、`--status` 恒 ∈ {ok,warn,critical}、`--service`/`--endpoint` 维度选择（恒 ∈ 六服务/五端点画像，切片聚合与记录投影而非记录过滤）、`--limit` 默认 50 界 1–500（保留最新 N + 显式 truncated_older_count；**聚合恒全窗口口径**）。只读纪律：零网络/零子进程/零 env 读取/零计划任务/零生产容器·DB·对象存储接触/**零文件写入**（只读 Store 协议层面即无写面，只写 stdout）；symlink/缺失/目录形态拒绝；malformed/乱序/重复/混档/超 5000 一律拒绝且零部分输出；零墙钟（同参数两次运行 stdout 逐字节相同）。**诚实边界：这是查询工具切片，不是生产查询服务；本切片从未对真实生产 history.jsonl 执行过查询（全部验证基于合成 fixture——tmp_path/FakeStore/producer 函数生成）；不构成 provider-smoke 或任何 release blocker 的解除；production_ready=false 不变。**验证：聚焦契约测试 **57 passed** + 监控家族回归（query/history/insights 三套件）**300 passed** + ruff（新脚本+新测试）全绿 + py_compile + 真实 CLI 端到端 smoke（canonical venv 直跑，producer 函数生成 fixture，summary/json 双形态正确）+ `git diff --check` 干净。证据 `docs/evidence/m14-108-monitoring-history-query/README.md`。同步更新 CHANGELOG（M14-108 条目）、PROJECT_STATUS 顶部任务结构（M14-108 接替顶部、M14-107 移为次席）与 tools/ops/README.md（M14-108 章节）。

### M14-107 状态更新

- M14-107 current-main 发布证据刷新（ci-main + release-check + 首次 staged long-soak + cockpit 聚合）·证据刷新切片（分支 `ops/m14-107-current-main-evidence-refresh`（独立 worktree `m14-107-current-main-evidence-refresh`，基于 main `22a9cbf89472faf8cbcef3bbfc2fb2329371287e`（PR #194 merge = M14-106 合入，精确基点），单 local commit，不 push）：M14-105 证据 @ e5d5d3a 对 22a9cbf 已 stale（PR #193 证据 docs + PR #194 M14-106 真实代码变更——本地语音 provider 与冒烟健康探测 loopback `trust_env=False` 加固 + 新增 6 个契约测试）——刷新代码绑定两门、首次 stage supervisor 已复核的 24h long-soak pass 证据、以 M14-91 cockpit 重新聚合；绝不搬运旧 JSON、绝不手改 gate JSON、绝不合成 pass。ci-main：gh api 归档 raw runs/jobs，断言全过（push/main 唯一 run、conclusion=success、5/5 jobs 精确集合无重复）后按 `_eval_ci_main` 契约程序化派生——run **35811421324**（run_number 509，2026-09-23T02:42:25Z）。release-check：从零 uv venv 3.12.14 + api/dev requirements + npm ci，运行前复核 HEAD==22a9cbf 且 porcelain 空，`release-check-isolated --json` **exit 0 / all_green=true / 10/10 pass**（pytest **4233 passed**/33 skipped/1 warning in 296.02s，较 M14-105 的 4227 恰 +6 = M14-106 新增测试的预期对账；原始产物逐字节复制为 canonical、byte-identical=True）。long-soak：不重跑、零生产/计划任务接触——只读校验主仓 `.verify/tmp/m14-106-supervisor-long-soak-rerun/evidence/long-soak.json`（本机证据，不入库） 源 SHA256 `D939C652…56EC` 与任务指定值一致后逐字节复制为 canonical（817 bytes 同哈希 + JSON 契约断言）；窗口事实：**24h 2026-09-22T02:00:01Z → 2026-09-23T02:00:01Z，97 ok / 0 warn / 0 critical，max gap 17.25m ≤ 20**。cockpit：docs 编辑前重新聚合，显式声明 current-head 与 release-check head=22a9cbf，6 个生产状态源 staging 前 sha256 复核与 M14-91 登记值全 MATCH（6/6）；**provider-smoke 不 stage**（本基点最新真实执行 = M14-104 search/llm 失败轮、aggregate 未运行、无 provider-smoke.json，required 未 stage 按收紧语义如实阻断，不搬运 M14-88/M14-98 旧 JSON 冒充 current）。结果：**pass=8 / pending=0 / blocked=0 / missing=3 / malformed=0 / tampered=0**，**cockpit_blockers = `provider-smoke:not-staged-required`（唯一——较 M14-105 双 blocker 收窄，long-soak 缺口已由 supervisor 复核的 pass 证据闭合）**；ci-main/release-check stale=**current**、long-soak staged pass（真实 24h 稳定窗口经 `_eval_long_soak` 全语义校验）；release_ready=false / production_ready=false / cockpit_ready=false / exit 1（诚实预期）；staged 9 文件（8 门 + anchor companion）**9/9 IDENTICAL**（工具断言 + 外部复核，清单归档 canonical staged-inventory.txt）。验证：cockpit 三件套 **145 passed** + release-check 三件套 **137 passed** + ruff（断言/复核脚本 + services/api）全绿 + canonical 8 份 JSON 解析通过 + SHA256 复核 + `git diff --check` 干净。证据 `docs/evidence/m14-107-current-main-release-evidence/README.md`（唯一入库证据文件；gitignored canonical 13 文件 + SHA256SUMS）。诚实边界：long-soak pass 是 M14-106 运维轮时点证据（窗口外状态不承诺）；provider-smoke 解除是后续运维动作留 supervisor；release-approval human-only 从未发生；生产仍运行 m14-70 镜像，零生产触碰、不授权任何部署。同步更新 CHANGELOG（M14-107 条目）与 PROJECT_STATUS 顶部任务结构（M14-107 接替顶部、M14-105 移为次席）。

### M14-105 状态更新

- M14-105 current-main 代码绑定门证据刷新 + evidence-cockpit 聚合·证据刷新切片（分支 `ops/m14-105-current-main-release-evidence`（独立 worktree `m14-105-current-main-release-evidence`，基于 main `e5d5d3a9580d355458a8159e5fa936d30e0b2a73`（PR #192 merge = M14-104 合入，精确基点），单 local commit，不 push）：M14-97 证据 @ b374aa5 对 e5d5d3a 已 stale（9 个 PR merge、32 文件 +5049/−80、services/api 测试集大量新增）——对 current main 只刷新代码绑定两门（ci-main/release-check）并以 M14-91 cockpit 重新聚合；绝不复制 M14-97 产物、绝不手改 gate JSON、绝不搬运 M14-88/M14-98 旧 provider-smoke JSON 冒充 current。ci-main：gh api 归档 raw runs/jobs，断言全过（push/main 唯一 run、conclusion=success、5/5 jobs 精确集合无重复）后按 `_eval_ci_main` 契约程序化派生——run **35805140338**（run_number 505，2026-09-23T01:09:40Z）。release-check：从零 uv venv 3.12.14 + api/dev requirements + npm ci，运行前复核 HEAD==e5d5d3a 且 porcelain 空，`release-check-isolated --json` **exit 0 / all_green=true / 10/10 pass**（pytest **4227 passed**/33 skipped/1 warning in 313.06s，较 M14-97 的 4158 恰 +69 预期对账；e2e 1446 ms；原始产物逐字节复制为 canonical、byte-identical=True）。cockpit：docs 编辑前重新聚合，6 个生产状态源 staging 前后两次 sha256 复核与 M14-91 登记值全 MATCH（M14-87 两件/M14-83 三门/M14-85 一门）；**provider-smoke 不 stage**（本基点最新真实执行 = M14-104 search/llm 失败轮、aggregate 未运行、无 provider-smoke.json，required 未 stage 按收紧语义如实阻断）。结果：**pass=7 / missing=4 / blocked=0 / malformed=0 / tampered=0**，**blockers = `long-soak:not-staged-required` + `provider-smoke:not-staged-required`**（较 M14-97 单 blocker 多出 provider-smoke，诚实语义切换）；ci-main/release-check stale=**current**；release_ready=false / production_ready=false / cockpit_ready=false / exit 1（诚实预期）；staged 8 文件 **8/8 IDENTICAL**（工具断言 + 外部 cmp 复核）。验证：cockpit 三件套 **145 passed** + release-check 三件套 **137 passed** + ruff（services/api + 派生脚本）全绿 + canonical 7 份 JSON 解析通过 + `git diff --check` 干净。证据 `docs/evidence/m14-105-current-main-release-evidence/README.md`（唯一入库证据文件；gitignored canonical 13 文件 + SHA256SUMS）。零生产触碰；唯一网络访问 = GitHub 只读 API + 包安装。同步更新 CHANGELOG（M14-105 条目）与 PROJECT_STATUS 顶部任务结构（M14-105 接替顶部、M14-104 移为次席）。

### M14-104 状态更新

- M14-104 current-main provider-smoke 门证据刷新·证据刷新切片（分支 `ops/m14-104-current-main-provider-smoke`（独立 worktree `m14-104-current-main-provider-smoke`，基于 main `aa4bb55397dba7317f632cfae485867360b85d49`（PR #191 merge = M14-99 合入，精确基点），单 local commit，不 push）：以仓库既有 `provider-smoke-export` 按 M14-98 同拓扑对 current main 真实重跑三件套，llm 步显式套用 M14-100 控制（`LLM_TIMEOUT_SECONDS=300`/`LLM_SMOKE_MAX_TOKENS=256`）。结果：search **fail**（5407ms/0 条结果——SearXNG 在线但五上游引擎全 "HTTP connection error"，境外网络不可达、出站代理未运行且约束禁启，确定性复现不重试）；local-voice attempt1 **fail**（Windows 注册表系统代理 `127.0.0.1:7892`（未运行）经 `urllib.getproxies()` 回退劫持 httpx `trust_env` 回环调用——python 环境零代理变量、curl 同刻 200 的复现诊断 httpx 默认 3/3 ConnectError vs `trust_env=False` 3/3 200）→ attempt2 **pass**（29284ms，ASR 8926ms/42 字节真实转写、TTS 19769ms/226604 字节 RIFF WAV；仅 `NO_PROXY=127.0.0.1,localhost` 调用环境绕过 = M14-66/M14-100 既有控制类，理由先录后跑，零代码变更）；llm 单次尝试 **fail**（2575ms ConnectError——Ollama 11434 无监听无进程；M14-100 控制已回显但端点缺席未获实测；重试前置条件"模型驻留只读核验"不可满足（/api/ps 不可达）故无第二次，启动服务为约束所禁；GPU 100%/15837/16303 MiB 背景如实记录）。**aggregate 未运行、无 provider-smoke.json**；`release_ready=false`/`production_ready=false` 不变；ci-main/release-check 不在本切片范围。新记录工具面缺口：本地语音探针与 app/voice/providers.py 的 httpx 客户端未对 loopback 设 `trust_env=False`（M14-100 只加固 LLM gateway），Windows 注册表代理可劫持其回环调用——代码加固留待后续实现切片评估。验证：聚焦契约六件套 **226 passed**（5.14s）+ ruff 全绿 + `git diff --check` 干净。证据 `docs/evidence/m14-104-current-main-provider-smoke/README.md`（唯一入库证据文件；gitignored 原始证据 28 文件 + SHA256SUMS）。同步更新 CHANGELOG（M14-104 条目）与 PROJECT_STATUS 顶部任务结构（M14-104 接替顶部、M14-99 降级为前一任务）。

### M14-103 状态更新

- M14-103 CI-only Compose 断言回归修复·test-only 切片（分支 `fix/m14-103-ci-smoke-tag-assertion`（独立 worktree `m14-103-ci-smoke-tag-assertion`，基于 main `0c750aa9eb6a87c92606867d8bd1b142cbb62976`（PR #189 merge = M14-102 合入，精确基点），单 local commit，不 push）：GitHub main API job `106986557842` 中 `test_rc_smoke_rehearsal.py::test_smoke_compose_render_fails_closed_without_tag_env` 失败——断言硬编码 stderr 必含 `AIOS_RC_SMOKE_API_TAG`，而 CI 的 Docker Compose（2.337 时代）首个缺失变量报 `AIOS_RC_SMOKE_WEB_TAG`（本机 v5.5.0 两变量都报且 API 在前，本地恒过——CI-only 回归）。fail-closed 契约本身未被击穿（非零退出码成立），属测试过度耦合 compose 报错顺序。修复：`returncode != 0` 断言原样保留（不弱化），stderr 断言改为必点名 `AIOS_RC_SMOKE_API_TAG`/`AIOS_RC_SMOKE_WEB_TAG` 任一必填 tag 变量；零生产/compose/runner 改动（M14-96 生产文件 pin 未动）。验证：焦点 1 passed + 全文件 59 passed（3.58s）+ ruff + py_compile + `git diff --check` 全绿。同步更新 CHANGELOG（M14-103 条目）与 PROJECT_STATUS 顶部任务结构。

### M14-102 状态更新

- M14-102 监控自然窗口证据回填·docs-only 切片（分支 `docs/m14-102-monitoring-natural-evidence`（独立 worktree `m14-102-monitoring-natural-evidence`，基于 main `3bb95a17898d3e4aea71570deee9d173945b5f80`（PR #188 merge = M14-101 合入，精确基点），单 local commit，不 push）：M14-101 合入（2026-09-22T22:45:08Z）15 分钟后的第一次自然调度窗口（2026-09-22T23:00:01Z，本地 07:00:01 GMT+8）已自行运行——本切片只读回填其生产工件事实，**未触发任何运行、未触碰计划任务**（工件 mtime 与报告 ended_at 精确一致，由该轮自身写出）。canonical 工件 `pipeline-20260922-230004.json`（gitignored 只读核验：**5871 bytes / SHA-256 `F913CEE7078DC308F7E77DB8954011FC865B7C94C3933981B107DFDCE01BFC04`**，双轨复核一致）：`overall_status=ok`；monitor ok/exit 0/1.375s（预算 480s）、history ok/exit 0/**1.263s**（预算 90s 未超时，回到 M14-79 正常轮 0.3–7.2s 量级，~90s 冷缓存超时形态未再现）、insights ok/exit 0/0.208s（预算 15s）；lock acquired+released；全部产物带 SHA-256 引用（M14-101 同轮新鲜度语义下证明该轮自身写出）。该轮运行的是合入后代码（boundaries 含 M14-101 provenance 边界原文 + PR #188 早于运行 15 分钟）；超时数值未放宽（history 仍 90s）。诚实边界：被动观测回填零生产触碰；单轮 ok ≠ production readiness、不授权 cutover；`release_ready=false`/`production_ready=false` 不变，发布门状态不变（long-soak:not-staged-required 口径不变）；生产仍运行 m14-70 镜像；M14-101 本身未运行计划任务的历史事实保持（本切片是其合入后自然窗口观测，兑现其 §7 后续项）。验证：工件哈希/字节独立重算 + JSON 逐键断言全过 + `git diff --check` 干净。证据 `docs/evidence/m14-102-monitoring-natural-evidence/README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-102 条目）与 PROJECT_STATUS 顶部任务结构（M14-102 接替顶部、M14-101 移为次席）。

### M14-101 状态更新

- M14-101 监控历史聚合性能修复 + 管道固定名产物同轮新鲜度·实现/文档切片（分支 `ops/m14-101-monitoring-history-performance`（独立 worktree `m14-101-monitoring-history-performance`，原基于 main `a583f918fba4ea6223b08afc275d909fefef152b`，后受控 rebase 到 main `df24125f131de64c8c8d4b5c675b228646b9ea8a`（PR #187 / M14-100 已合入；rebase 仅解决三台账 docs 冲突，代码零变更），单 local commit，不 push）：修复计划任务 `AIOS-Monitoring-Pipeline` LastTaskResult=1 的两处代码级根因（monitor ok、history 聚合 ~90.202s 超时、源 ~946 份 monitor JSON）——① `tools/ops/monitoring_history.py` 逐候选重复祖先 symlink 检查消除（`PathSafetyCache` run 内缓存，fail-closed 语义逐项保留：正向结论才缓存、不存在路径永不缓存、mkdir 后 TOCTOU 复查恒无缓存、拒绝词汇与双层检查不变）：N=946 stat 代理调用 17,044→~1,900（−89%，与生产 90s 超时定量吻合的冗余消除）、祖先检查 `O(N·d)→O(N+d)`（ancestor_checks=8 与 N 无关）、N=1200 全程 0.172s 热缓存；**零超时数值变更**（history 默认 90s 保持）。② `tools/ops/monitoring_pipeline.py` history/insights 固定名产物同轮新鲜度：步骤前 `(size, mtime_ns)` 指纹基线（`Fs.stat_fingerprint` 注入点新增），步骤后仅新建/指纹变化者带 SHA-256 引用，预存未变文件记 `stale-preexisting-not-cited` 零引用——**超时/失败报告引用旧固定名产物的歧义不可能**（mtime 指纹可区分零墙钟工具「重写相同字节」与「没写」；超时半写如实分列；monitor 差集基线不变）。新增 `test_m14_101_monitoring_history_performance.py` **16 passed**（1000+ 合成文件规模端到端/排序/malformed/去重/冲突；N=300 vs N=900 操作计数断言——exists 调用次数完全相等、祖先检查不随候选重复；同轮 provenance 全场景；零子进程/零网络/零 env/零墙钟）。验证：聚焦回归六件套 **652 passed**（10.15s，含既有 symlink 契约与超时预算链 710s<720s pin）+ ruff + py_compile + `git diff --check` 全绿。诚实边界：**真实计划任务本切片未运行未触碰**（冷缓存推算为合成证据）；零生产触碰（容器/计划任务/DB/MinIO/语音/secrets/日志/代理零变更，canonical `.verify` 证据历史零接触）；后续由真实计划任务窗口观测 history 步回到秒级。证据 `docs/evidence/m14-101-monitoring-history-performance/README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-101 条目）与 PROJECT_STATUS 顶部任务结构（M14-100 降级为前一任务）。
### M14-100 状态更新

- M14-100 本地 LLM 冒烟超时与生成预算显式化·实现/测试/文档切片（分支 `ops/m14-100-local-llm-timeout-budget`（独立 worktree `m14-100-local-llm-timeout-budget`，基于 main `a583f918fba4ea6223b08afc275d909fefef152b`（PR #186 merge = M14-98 合入，本地全 SHA 复核一致），单 local commit，不 push）：把 M14-98 实证的 llm 冒烟失败边界（gateway 30s 超时硬编码、max_tokens=2048 在饱和 GPU 生成 >30s、loopback 请求可被环境代理劫持（attempt1 httpcore http_proxy 帧）、httpx.ReadTimeout 未映射 LlmUnavailable）修复为显式、可配、离线可测的契约面——**零 live provider/GPU 探测、零生产变更**。四项窄修复：① `LlmGateway(timeout_seconds=…)` + `Settings.llm_timeout_seconds`（env `LLM_TIMEOUT_SECONDS`，空 = 既有默认 30s，cloud 零漂移；compose/rc-smoke/.env.example 同槽位接线）+ main/build_llm_judge 装配全透传；② HttpxTransport 对 loopback URL（localhost/127.0.0.0/8/::1）强制 `trust_env=False`，云端 URL 保持 httpx 默认（语义零漂移）；③ httpx TimeoutException/HTTPError 统一映射 `LlmUnavailable`（消息不含 URL/key，redaction 测试锁定）；④ 冒烟简单探针有界预算默认 256（`LLM_SMOKE_MAX_TOKENS` 可覆写；2048 实证超时、32 有 thinking-only 空 content 风险——256 为未实测折中），rubric judge 探针保持生产默认 1024（冒烟不改变生产 chat 语义）。API 契约决策：留在 OpenAI 兼容 /v1 + 既有 max_tokens（已实证消费）；未实证的 reasoning 控制字段不进 payload（M14-71 options.num_ctx 教训）；native /api/chat think 适配器留待带 live 验证的后续切片。验证：新契约套件 27 passed（全 fake transport/monkeypatched httpx.Client，零网络）+ 脚本契约 7 passed + 聚焦回归全绿 + 全量离线 4211 passed/33 skipped + ruff + py_compile + `bash -n` + `git diff --check` 干净；M14-96 生产 pin（docker-compose.yml）按机制显式更新（空默认槽位，生产渲染零漂移）。证据 `docs/evidence/m14-100-local-llm-timeout-budget/README.md`，同步更新 CHANGELOG（M14-100 条目）与 PROJECT_STATUS 顶部任务结构（M14-100 降级为前一任务）。**边界：本切片未重跑任何 live LLM/provider/GPU 探测——llm provider-smoke 步仍为未验证状态**，真实重跑（GPU 空闲窗口 + 运维选定超时/预算值）是后续运维动作（M14-98 §4 纪律不变）。

### M14-99 状态更新

- M14-99 Harmony 登录回归·实现/文档切片（分支 `harmony/m14-99-post-login-regression`（独立 worktree `m14-99-harmony-post-login-regression`，原基于 main `841b36f`（PR #185 merge = M14-95 合入，精确基点），后受控 rebase 到 main `0982c24`（PR #190 / M14-103 已合入；rebase 仅解决三台账 docs 冲突，代码零变更），单 local commit，不 push）：post-login 回归修复——① `tools/harmony_release/auth_smoke.py` 新增 `_poll_home_zones_settled`（有界轮询布局 dump，判定 Home 六区是否加载完成，防止 post-login 回归路径持续 LOADING 状态误判）；② `tests/harmony_release/test_auth_smoke.py` 新增 6 个测试（4 个 `_poll_home_zones_settled` 场景 + 2 个默认工厂 wire mock 用例，49 → 55）。Harmony 模拟器 `127.0.0.1:5555` 真实执行：HAP 533946 bytes SHA256 `91596B12DA6871C41B8581B7B3D6D51549B352585B701DFB9C99FFA67701C21F`（未签名）；12 步 = 11 ok + 0 failure + 1 not_run（唯一 `auth_off_local`/`auth_phase_skip`），warnings=0、request_failures=0、mutation=true、cleanup=true；launcher status=executed；宿主后端 OS 动态 loopback 端口 57250、设备侧 `http://10.0.2.2:57250/`；首次 launcher 尝试 `server_start_failed` → 重跑成功。验证：`test_auth_smoke.py` **55 passed**（49+6）、`test_auth_smoke_launcher.py` **20 passed**、py_compile/ruff（F,E9,W605）/`git diff --check` 全绿。诚实边界：未签名 HAP；Harmony 模拟器 `127.0.0.1:5555`（非真机、未触碰 Android 真机）；零生产容器/DB/MinIO 接触；`production_ready=false` 不变。证据 `docs/evidence/m14-99-harmony-post-login-regression/README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-99 条目）与 PROJECT_STATUS 顶部任务结构（M14-95 降级为前一任务）。

### M14-98 状态更新

- M14-98 current-main provider-smoke 门证据刷新·实现/文档切片（分支 `ops/m14-98-current-provider-smoke`（独立 worktree `m14-98-current-provider-smoke`，基于 main `841b36f48378108a1dd51d39896922ab58c1eb82`（PR #185 merge = M14-95 合入，精确基点，fetch 后 origin/main 全 SHA 复核一致），单 local commit，不 push）：对 current main 重新真实执行易失 provider-smoke 三件套（worktree 从零 uv venv CPython 3.12.14 + api/dev requirements，canonical `.venv` 零触碰；绝不复用 M14-88 JSON 冒充当前、绝不手改 gate JSON、绝不合成 pass；零生产触碰，对既有端点只读使用）。执行窗口 2026-09-22T16:54:20Z–17:07:08Z，端点预检全绿。真实结果：**search PASS**（exit 0，6449ms，results=5，authorities=community，当前真实返回）；**local-voice PASS**（exit 0，97934ms，ASR 5102ms/42 bytes 真实转写 + TTS 92410ms/218924 bytes RIFF WAV）；**llm 两跑真实 FAIL**（exit 1，32402ms/30506ms `httpx.ReadTimeout`）：attempt1 冷加载 >300s（16GB GPU 与语音/训练/VMware 共存争抢）+ gateway 30s 超时 + shell NO_PROXY 参数展开异常致代理帧；attempt2 字面量直连（帧消失）模型已驻留仍超时（thinking 模型 max_tokens=2048 在 GPU 100% 争抢下生成 >30s；warm 旁证 8-token 200/6.4s）——判定本地资源/超时边界，非 provider 不可用/非工具缺陷/非代理阻断；未重启任何进程（blocker 不是重启理由）；吞吐测量被中止未完成（如实）。**provider-smoke-aggregate 未运行**（链未全 pass 按纪律停止，无 provider-smoke.json），门本轮未通过；不刷新 ci-main/release-check、不重聚 cockpit，`release_ready=false`/`production_ready=false` 不变。验证：聚焦契约六件套 **235 passed**（4.61s，全离线）+ ruff（services/api）全绿（零 Python 变更基线复核）+ `git diff --check` 干净。证据 worktree `.verify/artifacts/m14-98-current-provider-smoke/`（本机证据，不入库） 13 文件 sha256 锚定（含 2 份 llm 失败证据与脱敏诊断/预检），README `docs/evidence/m14-98-current-provider-smoke/README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-98 条目）与 PROJECT_STATUS 顶部任务结构（M14-95 降级为前一任务）。后续：GPU 空闲窗口重跑 llm 步 + 补 aggregate 是后续运维动作（留 supervisor 决策）。

### M14-97 状态更新

- M14-97 current-main 代码绑定门证据刷新 + evidence-cockpit 聚合·实现/文档切片（分支 `ops/m14-97-current-main-release-evidence`（独立 worktree，基于 main `b374aa5227aafbbbc94282fcb948dcf60223602a`（PR #183 merge = M14-96 RC 彩排冒烟合入，精确基点，fetch 后 origin/main 复核一致），单 local commit，不 push）：对 current main 只刷新**代码绑定门**（ci-main/release-check）并以 M14-91 evidence-cockpit 重新聚合发布证据；绝不手改 gate JSON、不合成结果、不复制 M14-94 产物、不搬运旧生产状态证据冒充新执行；零生产触碰（零容器/计划任务/DB/MinIO/语音/secrets/soak 历史/审批，零部署，零 VPN/代理状态操作）。基点增量（001af38→b374aa5，4 commits/9 文件 +2847/−1）：PR #182 M14-94 证据（docs）+ PR #183 M14-96 RC 彩排冒烟（**真实代码**：rc_smoke_rehearsal.py +957/tests +1126/compose.rc-smoke.yml +154）——services/api 测试集 +59，代码绑定门必须真实重新执行。刷新（canonical `.verify/artifacts/m14-97-current-main-release-evidence/`（本机证据，不入库） 6 文件 sha256 锚定）：① **ci-main** `gh api`（runs?head_sha=b374aa5… + runs/35738367558/jobs，raw 归档）命中真实 push/main run **35738367558**（该 SHA 唯一 run，run_number 486；created 2026-09-22T14:09:40Z，conclusion=success，**5/5 jobs success**，job 名集合精确断言），按 `_eval_ci_main` 契约由断言脚本（失败即非零退出不产出，ruff+py_compile 通过）从 raw 事实程序化派生（1123 bytes）；② **release-check** 从零重建环境（uv venv CPython 3.12.14 + npm ci 411 packages）新工作区跑 `release-check-isolated` full——运行前前置核验执行树 `git rev-parse HEAD`==b374aa5 且 porcelain 为空（declared-head 诚实性前提），**all_green=true 10/10 pass**（pytest **4158 passed/33 skipped** in 261.05s，较 M14-94 的 4099 恰 +59=PR #183 新增测试的预期对账；migration head==0027_audit_chain；backup/voice(17324 bytes)/license/e2e(5 步 3301 ms) 全过），产物逐字节复制改名（byte-identical=True）；③ **evidence-cockpit 聚合**（docs 编辑前、HEAD 仍为干净 b374aa5 时运行；canonical 源路径逐一取自 M14-91/M14-94 staged-inventory 登记，staging 前 7 个既有源文件 sha256 与登记值逐一 MATCH）：staged 本切片新 ci-main/release-check + 既有 M14-83/85/87/88 canonical 六门 + anchor companion，`--gate-declared-head release-check=b374aa5`（执行树核验成立）——**pass=8/pending=0/blocked=0/missing=3/malformed=0/tampered=0**，ci-main（embedded）/release-check（flag）stale=**current**，**blockers 仅剩 `long-soak:not-staged-required`**，`release_ready=false`/`production_ready=false`/cockpit_ready=false、**exit 1 如实**（不强制 exit 0）；staged 9 文件外部复核 **9/9 IDENTICAL**。验证：cockpit 三件套 **145 passed**（3.02s）+ release-check 三件套 **137 passed, 1 warning**（3.09s）；canonical 五文件 json.load 通过 + staged/canonical 哈希一致性复核；`git diff --check` 干净。诚实边界：long-soak 24h 审计未发生（M14-79 权威锚最早审计 2026-09-22T15:00:01Z 未届满，cockpit 生成于 14:39:55Z 早于该时点约 20 分钟；已合入的 M14-93 runner 到期后对真实 history 的执行是后续运维动作，本切片零 soak 接触）；release-approval human-only 从未发生；production-state 六门为各切片时点快照呈现不 block（效力判断留 supervisor + 声明通道）；turn-tls optional；生产仍运行 m14-70 镜像；M14-96 已随基点合入（CI/release-check 覆盖其合入后状态，镜像构建/起栈结论以 M14-96 canonical 为准）；代码绑定门只对执行时点树成立、main 再前移即再 stale。证据 `docs/evidence/m14-97-current-main-release-evidence/README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-97 条目）与 PROJECT_STATUS 顶部任务结构（M14-96 降级为前一任务）。

### M14-96 状态更新

- M14-96 RC 本地彩排冒烟·实现/文档切片（分支 `ops/m14-96-release-candidate-smoke`（独立 worktree `m14-96-release-candidate-smoke`，基于 main `c9de72214fbe07f41f5d6706e1c72ccb7e60cac3`（PR #182 merge = M14-94 证据合入，精确基点），单 local commit，不 push）：与运行中生产栈并存的隔离 RC 彩排机制 + 一次真实执行，**执行结论 build-failed:api（诚实失败）**。新增 `infra/docker-compose.rc-smoke.yml`（任务自有 compose：name `aios-m14-96-rc-smoke`、恰五服务、零 build 段 + `pull_policy: never`、api/web tag 必填变量注入、数据面零宿主端口、边缘仅 127.0.0.1:18096/13096（与生产 compose 端口全集零交集）、零 restart、卷仅项目级、api environment 逐键复制生产 compose；默认 no-op，生产文件零改动）+ `tools/ops/rc_smoke_rehearsal.py`（M14-93 同款 fail-closed runner：HEAD==--base-sha/脏文件在镜像构建输入面外/项目零残留/唯一 tag 不存在/infra 镜像在库绝不 pull/端口 bind 预检/compose config 渲染前置 → 唯一 tag 构建 → 隔离 up（剥离宿主 AIOS_*）→ 健康轮询 → loopback 端口证明 → 八项探针（含匿名 /papers 401 与匿名 /resources/upload 401 既有 require_user 契约）→ 恒拆本项目 + 残留复核 → 前后全机快照等价（零外部漂移即失败）→ 证据+SHA256SUMS；assert_safe_argv 运行期白名单护栏）。真实执行（2026-09-22T13:46:06–10Z）：前置校验全绿（HEAD==c9de722、porcelain 恰 3 个 tooling 文件且全部在镜像构建输入面外、真实 compose config 渲染通过、生产 7 容器 healthy before 快照），构建在 `FROM python:3.12-slim` metadata 解析失败（daemon mirror 经静态系统代理 127.0.0.1:7892 当时无监听不可达；本地镜像库无 python/node 基镜像，只读核查）→ 按 supervisor 纠正边界（禁启停 VPN/代理/daemon）诚实停止；fail-closed 按设计生效（compose 从未 up、零容器/零卷、生产零触碰）；执行暴露并已修复真实缺陷（env 完整 ref 注入致 compose 镜像名双重前缀 → 修复为纯 tag 后缀 + 回归锁定）。验证：聚焦契约 **59 passed** + 邻域回归 **176 passed, 3 skipped**（release_candidate/release_check_isolated/compose_profiles/compose_restart_policy 零回归）+ ruff（services/api + tools）+ py_compile + `git diff --check` 干净；生产面三文件 LF 归一化字节级 sha256 pin 基点 c9de722 blob。诚实边界：起栈/健康/探针/拆栈证明未发生（构建失败是前置）；运行时生产并存未被执行证明；`release_ready=false`/`production_ready=false` 不变，发布审批 human-only。证据 `docs/evidence/m14-96-release-candidate-smoke/README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-96 条目）、PROJECT_STATUS 顶部任务结构（M14-94 降级为前一任务）与 tools/ops/README.md 工具注册。

### M14-95 状态更新

- M14-95 Harmony 真实认证冒烟·实现/文档切片（分支 `harmony/m14-95-real-auth-smoke`（独立 worktree `m14-95-harmony-real-auth-smoke`，真实执行/代码基点 = main `001af38e8786c9578076143351978b96d0332874`（PR #181 merge = M14-89 合入）；单 local commit 后受控 rebase 至 current origin/main `c0610e9e2ed13864a0bd00df2e213ab13b4830d8`（PR #184 merge = M14-97 合入）——rebase 仅解三台账 docs 冲突零代码变更，不 push）：把 M14-89 认证会话冒烟的认证面从 mock 升级为仓库真实 FastAPI 后端——① `services/api/app/ops/auth_smoke_server.py`（`AuthSmokeServer`：复用 `create_app()` 零重复造认证、隔离 SQLite、`bind(0)` OS 分配任务端口、合成用户真实 bcrypt 登录、受保护 `/api/v1/smoke/protected` 门禁证明、AUTH_SECRET ≥32 字节 fail-closed、全输出脱敏、冷重启同库+同 secret）；② `tools/harmony_release/auth_smoke_launcher.py`（默认 plan-only 零副作用、`--execute` 才起后端、`finally` 只停自有后端、报告脱敏无口令/令牌/secret/绝对私有路径、直接脚本导入回退、`--help` 零副作用）；③ `auth_smoke.py` 增强 `device_api_base()`（动态端口派生 10.0.2.2 设备 URL，fail-closed 拒绝未验证形态，Settings 输入/断言改用派生值）。轮次史：B3 失败（相对 db_path 宿主种子 cwd 与 uvicorn 子进程 cwd 漂移→登录 401）→ B4 修复（相对 db_path 解析到 work_dir 下）→ B5 复跑仍失败（work_dir 本身可为相对路径仍漂移，`server_start_failed`/RuntimeError）→ B6 修复（work_dir `Path.resolve()` 绝对化 + sqlite URL `Path.as_posix()` + launcher 直接脚本导入回退 + 零副作用 `--help`）→ **B7 真实模拟器复跑通过**：exit 0，**12 步=11 ok+1 not_run**（唯一 `auth_off_local`/`auth_phase_skip`），install/start/settings/home/wrong-password/login/cold-restart/logout/background/uninstall 全 ok，宿主契约 7/7 matched（`login_200_token` 200 usable_token=True token_type_bearer=True），warnings=0、request_failures=0、mutation/cleanup=true；后端 127.0.0.1:52439 OS 动态端口、设备侧 `http://10.0.2.2:52439/`；HAP 533946 bytes SHA256 `A8348FDEF303A63F95F4C380F32F016B6F6F4E047624A3FB5736BBB5893F78BB`（未签名）；证据 SHA256 `auth_smoke_launcher.json`（工具产物，不入库） `6E9B300FC688D7649643155ABB4ED14ADFABB8C1CB65823122572F6C34F1B166`（5658 bytes）、`auth_smoke_on.json`（工具产物，不入库） `1E87FA99AAA08BFDBEF155570F9013629CAE0B1B449B0461A8B8E1E814E22818`（4573 bytes）；server log 0 字节如实记录、布局证据=摘要哈希+节点数（content_recorded=false 无截图不虚构）。边界：突变仅限目标 HAP 且收尾已卸载；Android 真机 EYFBB22923201473 未触碰；模拟器与生产服务未重启/停止/触碰；真实后端≠生产后端（loopback 一次性隔离 SQLite+合成凭据）；未签名 HAP 不构成发布授权；`production_ready=false` 不变。验证（canonical venv）：API 聚焦 **24 passed**、launcher 聚焦 **20 passed**、`test_auth_smoke.py` **49 passed**（基线 34+15）；py_compile/ruff（F,E9,W605）/`git diff --check` 全绿。证据 `docs/evidence/m14-95-harmony-real-auth-smoke/README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-95 条目）与 PROJECT_STATUS 顶部任务结构（前一任务降级）。

### M14-94 状态更新

- M14-94 current-main 代码绑定门证据刷新 + evidence-cockpit 聚合·实现/文档切片（分支 `ops/m14-94-current-main-release-evidence`（独立 worktree，基于 main `001af38e8786c9578076143351978b96d0332874`（PR #181 merge，精确基点，fetch 后 origin/main 复核一致），单 local commit，不 push）：对 current main 只刷新**代码绑定门**（ci-main/release-check）并以 M14-91 evidence-cockpit 重新聚合发布证据；绝不手改 gate JSON、不合成结果、不复制 M14-92 产物、不搬运旧生产状态证据冒充新执行；零生产触碰（零容器/计划任务/DB/MinIO/语音/secrets/soak 历史/审批，零部署）。基点增量（ddec7df→001af38，6 commits/18 文件 +5529/−43）：PR #179 M14-92 证据（docs）+ PR #180 M14-93 runner（**真实代码**：long_soak_release_window.py +554/tests +686）+ PR #181 M14-89 harmony auth session（**真实代码**：AuthPane/AuthSession/TokenVault + auth_smoke.py +1925/harmony_mock +465/test_auth_smoke +520）——services/api 测试集 +45，代码绑定门必须真实重新执行。刷新（canonical `.verify/artifacts/m14-94-current-main-release-evidence/`（本机证据，不入库） 6 文件 sha256 锚定）：① **ci-main** `gh api`（runs?head_sha=001af38… + runs/35719771321/jobs，raw 归档）命中真实 push/main run **35719771321**（该 SHA 唯一 run，run_number 482；created 2026-09-22T11:08:11Z，conclusion=success，**5/5 jobs success**，job 名集合精确断言），按 `_eval_ci_main` 契约由断言脚本（失败即非零退出不产出，ruff+py_compile 通过）从 raw 事实程序化派生（1120 bytes）；② **release-check** 从零重建环境（uv venv CPython 3.12.14 + npm ci 411 packages）新工作区跑 `release-check-isolated` full——运行前前置核验执行树 `git rev-parse HEAD`==001af38 且 porcelain 为空（declared-head 诚实性前提），**all_green=true 10/10 pass**（pytest **4099 passed/33 skipped** in 238.33s，较 M14-92 的 4054 恰 +45=PR #180 新增测试的预期对账；migration head==0027_audit_chain；backup/voice(17324 bytes)/license/e2e(5 步 1179 ms) 全过），产物逐字节复制改名（byte-identical=True）；③ **evidence-cockpit 聚合**（docs 编辑前、HEAD 仍为干净 001af38 时运行；canonical 源路径逐一取自 M14-91 README/staged-inventory/cockpit-smoke 登记，staging 前 7 个既有源文件 sha256 与 M14-91 登记值逐一 MATCH）：staged 本切片新 ci-main/release-check + 既有 M14-83/85/87/88 canonical 六门 + anchor companion，`--gate-declared-head release-check=001af38`（执行树核验成立）——**pass=8/pending=0/blocked=0/missing=3/malformed=0/tampered=0**，ci-main（embedded）/release-check（flag）stale=**current**，**blockers 仅剩 `long-soak:not-staged-required`**，`release_ready=false`/`production_ready=false`/cockpit_ready=false、**exit 1 如实**（不强制 exit 0）；staged 9 文件外部复核 **9/9 IDENTICAL**。验证：cockpit 三件套 **145 passed**（1.44s）+ release-check 三件套 **137 passed, 1 warning**（3.22s）；canonical 六文件 json.load 通过 + staged/canonical 哈希一致性复核；`git diff --check` 干净。诚实边界：long-soak 24h 审计未发生（M14-79 权威锚最早审计 2026-09-22T15:00:01Z 未届满，cockpit 生成于 11:30Z 早于该时点；已合入的 M14-93 runner 到期后对真实 history 的执行是后续运维动作，本切片零 soak 接触）；release-approval human-only 从未发生；production-state 六门为各切片时点快照呈现不 block（效力判断留 supervisor + 声明通道）；turn-tls optional；生产仍运行 m14-70 镜像；代码绑定门只对执行时点树成立、main 再前移即再 stale。证据 `docs/evidence/m14-94-current-main-release-evidence/README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-94 条目）与 PROJECT_STATUS 顶部任务结构（M14-93 降级为前一任务）。

### M14-93 状态更新

- M14-93 长稳到期审计/导出 runner·实现/文档切片（分支 `ops/m14-93-long-soak-window-runner`（独立 worktree `m14-93-long-soak-window-runner`，基于 main `0bfd560`（PR #179 merge = M14-92 证据合入，精确基点），单 local commit（含 supervisor correction R2 amend），不 push）：新工具 `tools/ops/long_soak_release_window.py` + 契约测试 `services/api/tests/test_long_soak_release_window.py`（45 项）——把 M14-79 权威锚定窗口（soak-window-anchor.json）到期后的「重跑 soak 审计 + 逐字节导出 long-soak 门证据」从人工命令拼装固化为单一 fail-closed 仓库工具：① 锚定记录严格校验（九键全集/schema_version/tool/follow_up_audit_tool 逐字匹配、window_minutes==审计策略窗口 1440、earliest_audit_collected_at 恰等于锚点+窗口、generated_at==锚点零墙钟产锚不变式、precondition 取值域（tail_non_ok_count==0）、boundaries 与产锚工具逐字一致——手改锚提前到期即拒绝）；② 到期判定零墙钟（最新历史样本对比 earliest_audit_collected_at，绝不读系统钟；未到期固定词汇 not-due 拒绝=零审计零证据 exit 1；样本早于锚点=history-before-anchor 拒绝）；③ 审计语义零重复实现（解析/校验/留存/分类全部直接调用既有 soak_stability_audit，策略固定 release-readiness 接受口径 1440/15/20/500、不暴露策略参数）；④ 导出纪律（pending 拒绝导出 exit 2；只有 pass/blocked 把 soak-audit-report.json **逐字节复制**为 `evidence/long-soak.json`（本机证据，不入库）——utf-8 往返预检+写后重读复核+双 sha256 相等+输入哈希后置断言，绝不改写/重序列化；blocked 照常导出诚实 blocked 证据 exit 3；pass exit 0）；⑤ 全新输出目录强制、symlink 拒绝、输出仅安全元数据、CLI stdout 与 argparse help 同纪律（R2：help 只作通用输入描述、绝不插值 DEFAULT_* 绝对路径值，stdout 只打印文件名/状态/时间戳/固定词汇原因、绝不回显 args 路径——默认路径行为不变、默认值仍注册并被测试断言）、生成时间戳取自最新样本（重跑逐字节相同）。测试锚定 fixture 由真实 `soak_window_gate --anchor` 产出后消费；R2 回归逐字扫描成功与拒绝路径 CLI stdout+stderr 及 parser help（无盘符/绝对路径形态、无 DEFAULT_* 插值、无 REPO_ROOT）。验证：聚焦 **45 passed**（0.96s）+ 邻域三件套（soak_window_gate/soak_stability_audit/release_readiness）**157 passed** 零回归（合计 202）；py_compile/ruff 双绿/`git diff --check` 干净。诚实边界：本 runner 不使 long-soak 通过（blocked 导出的就是 blocked 证据）；真实 24h 审计未发生（全部验证基于合成 fixture，M14-79 锚 2026-09-22T15:00:01Z 到期后的真实执行是后续运维动作）；`release_ready=false`/`production_ready=false` 不变；发布审批 human-only；零生产触碰（工具从未对真实生产 history/锚定记录执行）。证据 `docs/evidence/m14-93-long-soak-window-runner/README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-93 条目）与 PROJECT_STATUS 顶部任务结构（M14-92 降级为前一任务）。

### M14-92 状态更新

- M14-92 current-main 代码绑定门证据刷新 + evidence-cockpit 聚合·实现/文档切片（分支 `ops/m14-92-current-main-code-evidence`（独立 worktree，基于 main `ddec7df463d2ae7d751e82a0b4fd319c1439c391`（PR #178 merge，精确基点，fetch 后 origin/main 复核一致），单 local commit，不 push）：对新 main 只刷新**代码绑定门**（ci-main/release-check），并以新合入的 M14-91 evidence-cockpit 首次作为 current 刷新聚合器重新汇总发布证据；绝不手改 gate JSON、不合成结果、不复制 M14-90 产物、不搬运旧生产状态证据冒充新执行；零生产触碰（零容器/计划任务/DB/MinIO/语音/secrets/soak/审批，零部署）。基点增量（7cca73f→ddec7df，5 commits/8 文件 +1923）：PR #177 M14-90 证据（纯 docs）+ PR #178 M14-91 cockpit（**真实运行时改动**：evidence_cockpit.py +507/cli.py +155/tests +723）——services/api 有真实代码与测试集变更，代码绑定门必须真实重新执行。刷新（canonical `.verify/artifacts/m14-92-current-main-code-evidence/`（本机证据，不入库） 6 文件 sha256 锚定）：① **ci-main** `gh api`（runs?head_sha=ddec7df… + runs/35670971994/jobs，raw 归档）命中真实 push/main run **35670971994**（该 SHA 唯一 run；created 2026-09-22T00:12:27Z，conclusion=success，**5/5 jobs success**），按 `_eval_ci_main` 契约由断言脚本（失败即非零退出不产出，ruff+py_compile 通过）从 raw 事实程序化派生；② **release-check** 从零重建环境（uv venv CPython 3.12.14 + npm ci 411 packages）新工作区跑 `release-check-isolated` full——运行前前置核验执行树 `git rev-parse HEAD`==ddec7df 且 porcelain 为空（declared-head 诚实性前提），**all_green=true 10/10 pass**（pytest **4054 passed/33 skipped** in 238.32s，较 M14-90 的 4024 恰 +30=PR #178 新增 cockpit 测试的预期对账；migration head==0027_audit_chain；backup/voice(17324 bytes)/license/e2e(5 步 1259 ms) 全过），产物逐字节复制改名（byte-identical=True）；③ **evidence-cockpit 聚合**（docs 编辑前、HEAD 仍为干净 ddec7df 时运行；canonical 源路径逐一取自 M14-91 README/staged-inventory/cockpit-smoke 登记，staging 前 7 个既有源文件 sha256 与 M14-91 登记值逐一 MATCH）：staged 新 ci-main/release-check + 既有 M14-83/85/87/88 canonical 六门 + anchor companion，`--gate-declared-head release-check=ddec7df`（执行树核验成立）——**pass=8/missing=3/blocked=0/malformed=0/tampered=0**，ci-main/release-check stale=**current**（M14-91 冒烟的两项 stale blocker 消失），**blockers 仅剩 `long-soak:not-staged-required`**，`release_ready=false`/`production_ready=false`/cockpit_ready=false、**exit 1 如实**（不强制 exit 0）；staged 9 文件外部复核 **9/9 IDENTICAL**。验证：cockpit 三件套 **145 passed**（1.59s）+ release-check 三件套 **137 passed, 1 warning**（2.64s）；canonical 六文件 json.load 通过；`git diff --check` 干净。诚实边界：long-soak 24h 审计未发生（M14-79 权威锚最早审计 2026-09-22T15:00:01Z 未届满）；release-approval human-only 从未发生；production-state 六门为各切片时点快照呈现不 block（效力判断留 supervisor + 声明通道）；turn-tls optional；生产仍运行 m14-70 镜像；M14-89 无 PR 未合入不预判；代码绑定门只对执行时点树成立、main 再前移即再 stale。证据 `docs/evidence/m14-92-current-main-code-evidence/README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-92 条目）与 PROJECT_STATUS 顶部任务结构（M14-91 降级为前一任务）。

### M14-91 状态更新

- M14-91 release-evidence-cockpit 跨切片证据驾驶舱·实现/文档切片（分支 `ops/m14-91-release-evidence-cockpit`（独立 worktree，基于 main `650b02dbf2372afb4617fd6b77b01ecf0f46382f`（PR #177 merge，精确基点）），单 local commit，不 push）：降低发布门证据人工拼装风险——新模块 `services/api/app/ops/evidence_cockpit.py` + CLI 子命令 `evidence-cockpit`（零 Harmony 文件），把 M14-83/86/87 反复用一次性脚本控制的「跨切片 canonical 门证据聚合 + 组装」固化为确定性工具：① 显式 canonical 输入（`--gate-source GATE=PATH`，未知门/重复 fail-closed）；② 来源登记路径/字节/SHA-256 零改动（symlink 拒绝、gate 自声明错位拒绝）；③ 字节一致一次性 staging（evaluator gate→文件名映射，原子写 + 写后重读断言，目录必须不存在；`--anchor-companion` 同规则）；④ 复用 `run_release_readiness`（门语义零重复实现）；⑤ code-bound（ci-main/release-check）vs production-state 分类 + stale 判定（ci-main 内嵌 merge_commit 或 `--gate-declared-head` 旗标，冲突 fail-closed；stale 一律 blocker、code-bound undeclared 保守 blocker、production-state undeclared 呈现不 block）；⑥ **永不接受/stage/生成 release-approval**，`production_ready` 恒 false（supervisor rework 三项已并入：① 单次读盘纪律——source 字节恰好读一次，解析/自声明校验/登记/staging 消费同一 bytes（TOCTOU 防护，read_bytes 计数回归证明）；② staging 创建后任何失败（写入/evaluator/报告落盘）移除本次新建目录含 .tmp 残留，清理失败不虚称零产出（注入 IO 失败回归）；③ cockpit_ready 收紧——required 门未 stage 即阻断，release-approval 按策略例外、turn-tls optional 不阻断，报告 required_not_staged 列表 + 摘要三类区分显式呈现）。聚焦测试 23 项全绿（四态/双路 stale/来源零改动/字节一致/审批拒绝零产出/malformed/CLI 无 --yes）；回归 readiness+closure-manifest 138 passed；ruff 全绿；`git diff --check` 干净。真实 canonical 冒烟 @ current HEAD 650b02d：聚合 M14-90/87/83/85/88 五切片九文件——**pass=8/missing=3/blocked=0**，**ci-main:stale + release-check:stale 如实报出**（M14-90 证据 @ 7cca73f 对 650b02d stale + long-soak:not-staged-required）→ exit 1；staged 9 文件外部 cmp 复核 9/9 IDENTICAL、哈希与各切片 README 登记值交叉一致。诚实边界：cockpit 是编排/汇总器不重跑任何门、不连任何生产面；production-state undeclared 不 block 是呈现性选择（效力判断留 supervisor + 声明通道）；ci-main/release-check 对 650b02d 的真实重推导仍是独立 evidence-refresh 切片工作；零生产触碰（零容器/DB/MinIO/语音/secrets/部署/审批）；`production_ready=false` 恒成立，不授权任何部署。证据 `docs/evidence/m14-91-release-evidence-cockpit/README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-91 条目）与 PROJECT_STATUS 顶部任务结构（M14-90 降级为前一任务）。

### M14-90 状态更新

- M14-90 current-main 代码绑定门证据刷新·受控刷新 r2·实现/文档切片（分支 `ops/m14-90-current-main-code-evidence`（独立 worktree，基于 main `7cca73fa5b3ac8ec18846c39870657480ee1f455`（PR #176 merge，精确基点；首笔 r1 曾基于 f2a21a6 完成，审查判定 stale-based 后经受控 rebase 前移并全部重新真实执行，r1 canonical 五文件归档于 gitignored `.verify/artifacts/m14-90-f2a21a6-superseded-audit/`））（本机证据，不入库），单 local commit，不 push）：按 M14-86/M14-81 精确契约/流程对新 main 基点只刷新**代码绑定门**（ci-main / release-check）并重新聚合 readiness，绝不手改 gate JSON、不搬运旧生产状态证据冒充 current、不伪称 production readiness；零生产触碰（零容器/计划任务/DB/MinIO/语音/生产日志/secrets/soak 历史/审批接触，零部署；唯一网络访问=GitHub 只读 `gh api` + r2 fetch 经一次性代理参数 + worktree 从零包安装（r2 重建 .venv/node_modules））。基点增量（f1dfcbb→7cca73f，8 commits/10 文件 +2678/−1）：PR #173 M14-86 证据 + PR #174 M14-84 harmony 冒烟（真实运行时改动：backend_smoke.py +1142、tests +536（归 CI Release tools job）、AiosApi.ets 4 行）+ PR #175 M14-87 audit-chain 证据 + PR #176 M14-88 provider-smoke 恢复（4 文件 +276 纯 docs）；services/api 与 apps/web 零改动。刷新（r2 全部新执行，canonical `.verify/artifacts/m14-90-current-main-code-evidence/`（本机证据，不入库） 5 文件 sha256 锚定，不含任何 r1 文件）：① **ci-main** `gh api`（runs?head_sha=7cca73f… + runs/35642190403/jobs，raw 归档）命中真实 push/main run **35642190403**（该 SHA 唯一 run；created 2026-09-21T19:01:37Z，conclusion=success，**5/5 jobs success**——API/Docker/Release tools/Android/Web），按 `_eval_ci_main` 契约由断言脚本（失败即非零退出不产出，ruff 通过）从 raw 事实程序化派生（未复用 r1 run 35639993213 或其 raw）；② **release-check** 从零重建环境（uv venv CPython 3.12.14 + npm ci 411 packages）新工作区 r2 跑 `app.ops.cli release-check-isolated` full——**all_green=true 10/10 pass**（pytest **4024 passed/33 skipped** in 243.25s，与 M14-86/r1 完全一致——services/api 零改动的预期对账；migration head==0027_audit_chain；backup/voice/license/e2e（5 步 1198 ms）全过），产物逐字节复制改名（byte-identical=True）；③ **release-readiness** 聚合 M14-90 canonical 目录——**pass=2 / missing=9**（required 八项：preflight/backup-restore/audit-chain-anchor/legacy-papers/draft-ownership/long-soak/provider-smoke/release-approval；optional turn-tls），malformed=0/tampered=0，内嵌 sha256 与实际哈希交叉核验一致，**`release_ready=false`、exit_code=1 如实**。验证：聚焦契约三件套 **137 passed, 1 warning**（4.33s）；canonical 五 JSON 解析/契约消费通过、release-check 与 r2 隔离产物逐字节一致、manifest 与落盘产物逐字节一致；`git diff --check` 干净（docs-only，无 Python 改动）。诚实边界：八个生产状态门 + long-soak + release-approval 全部如实 missing（各门最新真实记录见 M14-83（@ 5829ad9，provider-smoke blocked）、M14-85（@ f47a1e4，backup-restore verified）、M14-87（audit-chain-anchor 门闭合）与 **M14-88（provider-smoke 三件套恢复——search results=5、ASR 真实转写、TTS WAV 226604 bytes、llm judge 通过；恢复依赖易失性宿主 sing-box/ollama 进程，发布窗口前需真实重推导）** 各自 canonical，不搬运冒充 current）；M14-79 权威 soak 锚最早审计时点 2026-09-22T15:00:01Z 未届满、24h 审计未发生，long-soak 不预宣称；M14-89 及更晚无 PR 未合入、不声称不预判；生产仍运行 m14-70 镜像（2026-09-19 切换后未变）；`release_ready=false`/`production_ready=false` 不变，不授权任何部署。证据 `docs/evidence/m14-90-current-main-code-evidence/README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-90 条目）与 PROJECT_STATUS 顶部任务结构（rebase 后 M14-88 降级为前一任务）。

### M14-88 状态更新

- M14-88 本地 provider-smoke 三件套恢复·运维恢复切片（分支
  `ops/m14-88-provider-smoke-recovery`（独立 worktree，基于 main
  `f2a21a6266ffde71d21303dbf357eae324394563`（PR #175 merge，精确基点；初始基点 `5ff1e68`/PR #174，独立验收后经受控 rebase 前移到 current main（仅解决三台账 docs 冲突，零代码变更、canonical raw 证据零改动））），
  单 local commit，不 push）：诊断并恢复 M14-83 记录为 blocked 的本地
  provider-smoke 三件套（search/local-voice/llm），以仓库既有工具真实重跑
  产出当前证据——绝不虚构通过、绝不复用旧证据冒充当前，零应用代码/配置
  改动。诊断（全部本机实证）：**search**——生产 searxng 容器 healthy 但
  results=0/全部上游引擎 `HTTP connection error`；容器 env 的
  `AIOS_SEARXNG_HTTP(S)_PROXY` 机制（M14-66）部署时已正确注入
  （`host.docker.internal:7892`），根因是宿主 sing-box 代理进程未运行
  （vpn-manager `on` 回退的 xray 节点已失效实测 HTTP 000）——直接启动
  sing-box 1.13.21 后 results=28，**零容器 stop/restart/rebuild/delete、零
  env 修改、零 secret 读取**；**llm**——WSL Ubuntu 从未安装 Ollama（干扰项），
  实际安装是 Windows 原生 0.33.2（OLLAMA_MODELS=G:\AI_MIGRATED\D\Ollama\.ollama，
  qwen3.5:9b 在场）但无进程——启动 `ollama serve`（11434 监听确认）后
  `infra/provision_ollama_model.ps1` **RESULT: PASS**（幂等：别名
  `aios-qwen3.5-9b-4096` 已存在且参数一致）；**local-voice**——FunASR 8010/
  CosyVoice 8011 本就在场（health 200），零触碰只冒烟。真实重跑（仓库工具链，
  2026-09-21T18:40–18:41Z 窗口）：`provider-smoke-export` 三步全 **pass**
  （search results=5；ASR 真实转写 42 bytes + TTS RIFF WAV 226,604 bytes；
  llm 12 chars + rubric judge `achieved=[True, True] confidence=1.0`），
  `provider-smoke-aggregate --voice-mode local` **voice/search/llm 全 pass**
  （provider-smoke.json 工具程序化生成零手改）。证据：canonical gitignored
  `.verify/artifacts/m14-88-provider-smoke-recovery/`（本机证据，不入库） 12 文件 sha256/bytes
  锚定 + 入库 `docs/evidence/m14-88-provider-smoke-recovery/README.md`（唯一
  入库证据文件）。验证：聚焦契约六件套 **235 passed**、ruff 通过、
  `git diff --check` 干净。诚实边界：宿主 sing-box 为易失性用户进程（停止则
  search 再断，容器/仓库机制无缺陷，长期方案留待运维）；`ollama serve` 未
  注册为服务（重启后需再启动，恢复手册在证据 README §7）；provider-smoke.json
  仅覆盖 local 拓扑、release-readiness 聚合未重跑（任务范围外）；前一任务 M14-87 已随 PR #175 合并 main `f2a21a6266ffde71d21303dbf357eae324394563`（本分支经受控 rebase 并入树内，其内容完整保留）；零生产容器生命周期变更。

### M14-87 状态更新

- M14-87 audit-chain-anchor current gate 闭合·实现/文档切片（分支 `ops/m14-87-audit-chain-current-gate`（独立 worktree，真实执行/代码基点 = main `ddcaa229d308a8e5a46e46dae3a9d7a10ac6640e`（PR #173 merge）；该提交后分支已 rebase 到 current main `5ff1e685c52f3111efa3d508b17ca16558e72171`（PR #174 merge，M14-84 harmony 切片合入后）——rebase 仅解决三台账与 M14-84 的 docs 冲突（倒序排序与前一任务结构），零代码变更、零生产/WORM/离线核验重跑、canonical raw 证据零改动），单 local commit，不 push）：按 M14-83 §6.2/§7.5 遗留计划，用仓库既有工具对 current main 诚实闭合 **audit-chain-anchor 发布门**（链/锚/WORM 三块证据），绝不手改 gate JSON、不合成 pass、不搬运 m14-75 旧证据冒充 current、不伪称 production readiness。零生产突变：零容器启停/重建/删除/部署（七容器 StartedAt 2026-09-21T04:29:17–22Z 全程未动）、零计划任务、零语音/WSL/代理进程触碰；生产 DB 只读、**MinIO 只读**（version 定向 head/get 零 put——锚定 head 无前进，既有 WORM 归档即 current）、零锚文件写入（verify-only `written=false`）、**未读取 `infra/env.production-recovery`（本机证据，不入库） 或任何 secret**（WORM 凭据取 compose 公开默认经环境变量注入，值不回显）。核验（全部真实执行，canonical `.verify/artifacts/m14-87-audit-chain-current-gate/`（本机证据，不入库） 13 文件 sha256 锚定）：① `audit-chain-verify --json`（生产 DB 只读）——`valid=true/entries=0/audit_rows=0/problems=[]`；② `audit-chain-anchor --verify-only`（canonical 锚文件 354 bytes sha256 `d2bfd877…73aa4e`）——`up-to-date`、`written=false`（首次缺 DATABASE_URL 被 fail-closed 拒绝后补 env 通过，如实记录）；③ **M14-43 WORM 在线核验**（既有 archive 成功报告（2026-09-17，sidecar 匹配）绑定）——`worm_verified=true`（对象 version `dc704b8d…` 定向 head/get 逐字节 SHA-256=锚文件、COMPLIANCE 至 2036-09-17、content-type/size 精确一致；新报告 2026-09-21T18:15:03Z）；④ **M14-49 离线副本核验**（G: 独立物理盘，与既有 manifest 确定性绑定的 2026-09-17 verify 报告字节 sha256 `ff2494a8…` 复核一致）——`offline_verified=true`、existing `state=matching`（新报告 2026-09-21T18:15:50Z；换任何其他报告会被 manifest 复算 fail-closed 拒绝——工具防跨参数设计）；⑤ **门证据程序化组装**：归档脚本 `assemble_audit_chain_anchor_gate.py`（工具产物，不入库） 从四份真实报告逐键提取（14 组成功断言 + 三方跨报告一致性断言，失败即非零退出不产出）产出 `evidence/audit-chain-anchor.json`（本机证据，不入库；1418 bytes，m14-75 同形，worm 块时间戳为本次真实核验时点）+ 伴生锚文件副本；⑥ **release-readiness** 聚合——**audit-chain-anchor 门 pass**（链 valid + 锚定 up-to-date + WORM 已归档 + 锚文件副本 1 锚点校验自洽），pass=1 / required missing=9 / optional missing=1，malformed=0/tampered=0，**`release_ready=false`、exit_code=1 如实**。验证：聚焦契约测试 **410 passed, 3 skipped**（13.33s，release_readiness/audit_chain/audit_chain_anchor/audit_anchor_archive/audit_worm_offline_copy）；canonical JSON 解析/契约消费通过、新报告 sidecar 逐一匹配复核；组装器 ruff 零告警（tracked Python 零改动）；`git diff --check` 干净。诚实边界：门证据是核验时点快照（head 前进后需重新锚定+归档+重跑本流程）；空链下零归档为合法形态；离线副本绑定 2026-09-17 报告字节（重绑新报告需获准窗口重跑 M14-49 copy，G: 零写入）；其余九门如实 missing（最新真实记录见 M14-83/M14-85/M14-86 canonical，对 ddcaa22 stale 如实不搬运）；provider-smoke 恢复/long-soak 届满审计/release-approval 为剩余运维与人工动作；生产仍运行 m14-70 镜像，`release_ready=false`/`production_ready=false` 不变，不授权任何部署。证据 `docs/evidence/m14-87-audit-chain-current-gate/README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-87 条目）与 PROJECT_STATUS 顶部任务结构（M14-84 降级为前一任务（rebase 调整））。

### M14-84 状态更新

- M14-84 Harmony 模拟器真实 API 后端冒烟（实现/文档切片；worktree
  `m14-84-harmony-real-api-smoke`，分支 `harmony/m14-84-emulator-real-api-smoke`，
  基于 main `ddcaa229d308a8e5a46e46dae3a9d7a10ac6640e`（PR #173 merge，精确
  基点），单 local commit，不 push）：新增设备驱动后端冒烟工具
  `tools/harmony_release/backend_smoke.py`（默认 dry-run 仅宿主预检零设备触碰，
  `--confirm-mutation` 才触设备；`--api-base` 仅接受 loopback 起点）+
  `tests/harmony_release/test_backend_smoke.py` 22 项全 fake 注入单测；真实
  confirm 于本地模拟器 `127.0.0.1:5555` 对**本机 loopback 开发后端**（宿主
  uvicorn 开发面，非生产容器栈）——**`status=ok exit=0`，7 步全部 ok**
  （host_preflight/install/start/settings_ui/home_view/background/uninstall；
  cleanup ok，bundle 已卸载）；Home 断言明细 **`"0.1.0": 1`、
  `"请求失败 (HTTP 401)": 3`**（真实后端诚实答案：`/api/v1/version` 渲染
  0.1.0，auth-gated 端点未认证态如实 401）；冒烟 HAP 为 unsigned（452,587
  bytes，sha256 `88E5427D…D593E`，signedness_verified=false 如实）。冒烟并
  真实抓出并修复应用侧 `AiosApi.ets getJson` 双斜杠 URL 拼接缺陷（base 尾
  `/` + endpoint 头 `/` → `//health` → FastAPI 404；首次 confirm
  home_assertion_missed 如实失败，重建 HAP 后全绿——证明断言非恒真）。已知
  失败模式（IME 遮挡底部 tab bar → home_view 采用冷重启 aa force-stop +
  start）记入工具注释与单测。验证：聚焦 `test_backend_smoke.py` **22 passed**
  （2026-09-22 复跑）；全量 `tests/harmony_release` **449 passed, 1 skipped**、
  ruff F,E9,W605 通过、`git diff --check` 干净（全量为 2026-09-21 执行窗口
  记录，验收轮未重跑，如实）。诚实边界：**未签名、仅本地模拟器、仅本机
  开发后端——不声明 Harmony 生产就绪、不构成发布/部署授权**；零生产容器/
  DB/MinIO/语音/secret 接触；真机模式未验证。证据
  `docs/evidence/m14-84-harmony-real-api-smoke/README.md`（唯一入库证据文件，
  原始证据 gitignored `.verify/m14-84-harmony-real-api-smoke/`（本机证据，不入库） sha256 锚定），
  同步更新 CHANGELOG（M14-84 条目）与 PROJECT_STATUS 顶部任务结构（M14-86
  降级为前一任务）。

### M14-89 状态更新

- M14-89 Harmony 认证会话闭环（实现/文档切片，worktree `m14-89-harmony-auth-session`，基于 main `5ff1e68`（PR #174 merge），单 local commit，不 push）：认证会话 UI 冒烟工具 tools/harmony_release/auth_smoke.py + mock --auth 认证契约 + 应用侧 AuthPane/AuthSession/TokenVault。验证：契约 79/79、android mock pytest 36 passed、全量 tests/harmony_release 通过、compileall/ruff 通过、release 构建 exit 0（unsigned HAP 219684 bytes SHA256 `D1FB2C30…EFC1`）；R12（auth-off ok=7/not_run=5）、R13（auth-on ok=11/12）、R14d（auth-on 新 HAP 复跑 exit 0，total=12 ok=11 failure=0 not_run=1（唯一 auth_off_local/auth_phase_skip），warnings=0，request_failures=0，mutation/cleanup=true）。诚实边界：未签名 HAP、mock 合成凭据认证（非生产）、production_ready=false。证据 docs/evidence/m14-89-harmony-auth-session/README.md。

### M14-86 状态更新

- M14-86 current-main 代码绑定门证据刷新·实现/文档切片（分支 `ops/m14-86-current-main-code-evidence`（独立 worktree，基于 main `f1dfcbbbb2a64746aebd89d10ce38d4c65539e82`（PR #172 merge，精确基点）），单 local commit，不 push）：按 M14-81 精确契约/流程对新 main 基点只刷新**代码绑定门**（ci-main / release-check）并重新聚合 readiness，绝不手改 gate JSON、不搬运旧生产状态证据冒充 current、不伪称 production readiness；零生产触碰（零容器/计划任务/DB/MinIO/语音/生产日志/secrets/soak 历史/审批接触，零部署；唯一网络访问=GitHub 只读 `gh api`（直连）+ worktree 从零包安装）。基点增量（e1f128b→f1dfcbb，7 commits/7 文件 +1127/−0）：PR #169 M14-81 证据 + PR #170 M14-82 harmony 冒烟 + PR #171 M14-83 生产只读证据 + PR #172 M14-85 backup-restore 演练——**全部为 docs**（台账+四份 evidence README），运行时服务面零改动；但代码绑定门证据只对执行时点的树成立，docs-only 增量同样如实重推导。刷新（全部真实执行，canonical `.verify/artifacts/m14-86-current-main-code-evidence/`（本机证据，不入库） 5 文件 sha256 锚定）：① **ci-main** `gh api`（runs?head_sha=f1dfcbb… + runs/35632399209/jobs，raw 归档）命中真实 push/main run **35632399209**（created 2026-09-21T17:30:05Z，conclusion=success，**5/5 jobs success**——API/Docker/Release tools/Android/Web），按 `_eval_ci_main` 契约由断言脚本（失败即非零退出不产出）从 raw 事实程序化派生；② **release-check** 于 f1dfcbb worktree 从零环境（uv venv CPython 3.12.14 + npm ci 411 packages）跑 `app.ops.cli release-check-isolated` full——**all_green=true 10/10 pass**（pytest **4024 passed/33 skipped** in 239.41s，与 M14-81 @ e1f128b 完全一致——纯 docs 增量零测试变更的预期对账；migration head==0027_audit_chain；backup/voice/license/e2e 全过），产物逐字节复制改名（byte-identical=True）；③ **release-readiness** 聚合 M14-86 canonical 目录——**pass=2 / missing=9**（required 八项：preflight/backup-restore/audit-chain-anchor/legacy-papers/draft-ownership/long-soak/provider-smoke/release-approval；optional turn-tls），malformed=0/tampered=0，内嵌 sha256 与实际哈希交叉核验一致，**`release_ready=false`、exit_code=1 如实**。验证：聚焦契约三件套 **137 passed, 1 warning**（2.63s）；canonical 五 JSON 解析/契约消费通过、release-check 与隔离产物逐字节一致；`git diff --check` 干净（docs-only，无 Python 改动）。诚实边界：八个生产状态门 + long-soak + release-approval 全部如实 missing（各门最新真实记录见 M14-83（@ 5829ad9，provider-smoke blocked 如实——search/llm 失败无恢复记录）与 M14-85（@ f47a1e4，backup-restore verified）各自 canonical，不搬运冒充 current）；M14-79 权威 soak 锚最早审计时点 2026-09-22T15:00:01Z 未届满、24h 审计未发生，long-soak 不预宣称；生产仍运行 m14-70 镜像（2026-09-19 切换后未变）；`release_ready=false`/`production_ready=false` 不变，不授权任何部署。证据 `docs/evidence/m14-86-current-main-code-evidence/README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-86 条目）与 PROJECT_STATUS 顶部任务结构（M14-85 降级为前一任务）。

### M14-85 状态更新

- M14-85 current-main backup-restore 发布门演练（实现/文档切片；worktree
  `m14-85-backup-restore-drill`，分支 `ops/m14-85-backup-restore-drill`，基于 main
  `f47a1e460db4a6aa06a815488300a2a4af200444`（PR #171 merge，精确基点），单 local
  commit，不 push）：按 M14-83 证据 README §7 精确安全计划，用仓库既有工具
  （M6-06 backup/restore CLI + M11-04 backup-restore-evidence + M10-11
  release-readiness）执行真实生产备份 → 一次性隔离恢复演练 → 门证据导出，只动
  backup-restore 一个门。生产边界全程遵守：生产 DB（ai_learning_os）只读
  （audit-chain-verify 演练前后 byte-identical=零写入佐证）；恢复只落一次性隔离库
  `ai_learning_os_drill_m14_85`（白名单前缀变体 + 恢复前三重隔离验证 + guarded DROP
  用后即删，pg_database 复原为演练前精确集合）；对象备份纯读（恢复侧零 S3 参数零
  put）；配置备份只取公开文件（真实 secret 文件 env.production-recovery 零接触，
  S3 凭据经 env 注入零回显）；零容器启停/重建（七容器 ID/镜像/StartedAt 演练前后
  逐项相同）；绝不覆盖 m14-75 既有备份。结果（全部真实，canonical
  `.verify/artifacts/m14-85-backup-restore/`（本机证据，不入库） 2 文件 sha256 锚定）：① 三件套备份
  exit 0——30 表/总行数 32（与 m14-75 演练一致，生产数据未变）/对象 1 件/公开配置
  2 件，manifest sha256 `3678f9d5…59459e4b4c`；② 恢复演练——首次对未迁移空目标
  plain restore 被 **fail-closed 拒绝**（目标库缺表，检查先于任何写入、目标零触碰，
  如实记录）；按契约 alembic upgrade head（0027_audit_chain）→ restore exit 0 回灌
  32 行，逐表 COUNT 对账 **30/30 表与 manifest 全等**；③ `backup-restore-evidence`
  exit 0——**verified=true、inserted_rows=32**（manifest_sha256 与备份 manifest 字节
  哈希绑定复核一致）；④ release-readiness 聚合 M14-85 canonical 目录——**pass=1
  （backup-restore）+ required missing=9 + optional missing=1**（其余门属独立切片
  scope，不搬运旧 canonical 冒充 current），malformed=0/tampered=0，
  **`release_ready=false`、exit_code=1 如实保留**。验证：聚焦契约测试 **108 passed,
  3 skipped**（三件套；3 skip=PG 门控项按设计跳过，真实 PG 全链路已由本切片在隔离库
  真跑）；canonical JSON 解析 + 交叉断言通过；`git diff --check` 干净（docs-only）。
  诚实边界：证据只覆盖演练时点备份（非持续可恢复）；恢复演练只回灌 DB（对象/配置
  完整性由 verify_manifest 哈希覆盖）；生产 PG 存在历史遗留隔离库（drill/
  drill_m14_75，未触碰）；备份三件套在 worktree gitignored 目录（长期归档需运维
  决策）；生产仍运行 m14-70 镜像，不授权任何部署。证据
  `docs/evidence/m14-85-backup-restore/README.md`（唯一入库证据文件），同步更新
  CHANGELOG（M14-85 条目）与 PROJECT_STATUS 顶部任务结构（M14-83 降级为前一任务）。

### M14-83 状态更新

- M14-83 current-main 生产只读证据刷新（实现/文档切片；worktree
  `m14-83-production-evidence-refresh`，分支 `ops/m14-83-production-evidence-refresh`，基于
  main `5829ad9c7dbdfbcf0fc71728dbc2ecec2012135d`（PR #170 merge，精确基点），单 local
  commit，不 push）：只刷新可在不改变生产状态前提下真实重推导的生产状态门——
  production-preflight post-migration、legacy-papers/draft-ownership 治理、audit-chain
  verify-only、本地拓扑 provider 冒烟（search+local-voice+llm）；**不运行 backup-restore、
  不创建/更新审计锚**（列入证据 README §7 独立窗口安全计划）。零生产突变：零容器启停/
  重建、零计划任务、零 Ollama/WSL/代理触碰（Ollama 发现 inactive 未代启，如实记失败）、
  零 DB 写入（只读 SELECT/inspector）、零锚写入（verify-only written=false）、零
  secrets/env 读取（DB 连接串取自 compose 仓库公开硬编码值 + 宿主 `127.0.0.1:5433`
  固定 loopback 映射；未打开 `infra/env.production-recovery`（本机证据，不入库）；零 key/token 回显）。刷新
  （全部真实执行，canonical `.verify/artifacts/m14-83-production-read-only-evidence/`（本机证据，不入库）
  17 文件 sha256 锚定）：① `production-preflight --phase post-migration`（current main
  worktree venv 代码 + 生产 DB 只读 + canonical m14-42 锚副本 354 bytes `d2bfd877…`
  verify-only 交叉校验）**5/5 pass、0 pending/fail/not_configured**——alembic
  current==head==`0027_audit_chain`、审计链 valid（0 entries/0 audit rows）、治理三项计数
  0、锚 up-to-date；证据按 M14-78 ci-main 同款程序化转录模式（tool/gate/step 头 + 与
  raw 工具报告逐键断言一致，不手工改值）；② 治理报告 total=0 → `governance-evidence`
  两门 **pending_count=0**（pass）；③ `audit-chain-verify` valid + `audit-chain-anchor
  --verify-only` up-to-date（零写入，raw 归档）——audit-chain-anchor **门**仍如实
  missing（完整 chain/anchor/worm 三块形态含 WORM 归档核验需运维窗口，不手工拼装 gate
  JSON）；④ provider 冒烟如实三态——local-voice **pass**（FunASR 真实转写 latency
  2911ms/transcript 42 bytes + CosyVoice RIFF WAV 241,964 bytes/latency 21817ms）、search
  **fail**（SearXNG /healthz 200 但上游引擎 brave/duckduckgo/google cse/wikidata/
  wikipedia 全部出站 HTTP connection error——容器出站当前断开，按边界不动代理/容器）、
  llm **fail**（`127.0.0.1:11434` 连接拒绝、WSL Ubuntu Ollama systemctl inactive）→
  `provider-smoke-aggregate --voice-mode local` 聚合门 **blocked**（exit 1，证据照常
  落盘）；⑤ `release-readiness` 聚合 M14-83 canonical 目录——**pass=3（production-
  preflight/legacy-papers/draft-ownership）+ blocked=1（provider-smoke）+ required
  missing=6（ci-main/release-check/backup-restore/audit-chain-anchor/long-soak/
  release-approval）**，malformed=0/tampered=0，**`release_ready=false`、exit_code=1 如实
  保留**（ci-main/release-check 对 `5829ad9` 未重推导属代码绑定门切片 scope，M14-81
  canonical（@ e1f128b）仍是其最新真实记录、对现 main 已 stale 如实；long-soak 的 M14-79
  权威 soak 锚最早审计时点 2026-09-22T15:00:01Z 未届满/未执行）。验证：聚焦契约测试
  **461 passed, 4 skipped**（release-readiness/governance-evidence/provider-smoke/
  production-preflight/audit-chain×2/legacy/draft 八文件）；`git diff --check` 干净
  （docs-only 零 Python 改动）。诚实边界：生产仍运行 m14-70 镜像（2026-09-19 切换后
  未变）；`release_ready=false`/`production_ready=false` 不变，不授权任何部署；README §7
  含 backup-restore 演练独立窗口精确安全计划（只读预检→备份→一次性恢复库回灌→
  backup_restore_evidence 导出→中止条件，可与 WORM 核验、SearXNG/Ollama 恢复共享同一
  窗口）。证据 `docs/evidence/m14-83-production-read-only-evidence/README.md`（唯一入库
  证据文件），同步更新 CHANGELOG（M14-83 条目）与 PROJECT_STATUS 顶部任务结构（M14-82
  降级为前一任务）。

### M14-82 状态更新

- M14-82 Harmony current-main 模拟器未签名发布链验证（verify-only 文档切片；worktree
  `m14-82-harmony-current-main-smoke`，分支 `harmony/m14-82-current-main-smoke`，基于 main
  `e1f128be80fee736d5326272bcecebc1c729f0fb`（PR #168 merge），单 local commit，不 push）：
  PR #167（M14-80 sign_hap claimed-signed fail-closed 收口）与 PR #168（M14-79 soak 恢复门）
  合并后真实重跑模拟器面未签名发布链，刷新 current-main 证据，不声明生产就绪。链路（全部
  真实执行，原始证据 gitignored `.verify/m14-82-harmony-current-main-smoke/`（本机证据，不入库） 16 文件
  SHA256SUMS 锚定）：模拟器选定 `127.0.0.1:5555`（`const.product.name=emulator`、API 24、
  `bootevent.boot.completed=true` + foundation/appspawn 进程佐证；`127.0.0.1:15566` 为
  Kaihong BotBook VM，不在范围）；preflight `--expect-unsigned` exit 0 /
  `blocked_by_external_materials`（`--require-materials` 变体 exit 2）——诚实未签名边界
  保持；release_build clean/assemble 双 exit 0，unsigned HAP 188,984 bytes / SHA-256
  `584E5D47…B341`（与 M14-76 大小相同、内容哈希不同——HAP zip 归档时间戳已知非确定性，
  不声称字节级一致）；device_smoke plan-only 后 `--confirm-mutation` **6/6 命令过**
  （install / aa start / dumpLayout / file recv / force-stop / uninstall），cleanup+卸载成功，
  layout 53,798 bytes 落盘；device_preflight plan-only exit 0（loopback 在 check 模式被拒绝
  语义保持，未跑 true-device）；pytest `tests/harmony_release` **427 passed, 1 skipped**
  （与 M14-80 持平）+ mock contract **54/54 passed**（installed UI 网络降级契约）。诚实边界：
  **未签名 / 无 AGC / 无已签名 HAP / 不声明生产就绪**（零 AIOS_HARMONY_* 材料变量、零签名
  材料接触、零发布链工具改动）；布局漂移如实（82 原始节点 vs M14-76 76 attr 节点——模拟器
  采样时点动态内容差异，两口径均真实）；模拟器 UI 网络降级态为预期（无后端）。证据
  `docs/evidence/m14-82-harmony-current-main-smoke/README.md`（唯一入库证据文件），同步更新
  CHANGELOG（M14-82 条目）与 PROJECT_STATUS 顶部任务结构（M14-81 降级为前一任务）。

### M14-81 状态更新

- M14-81 current-main release 证据刷新·实现/文档切片（分支 `ops/m14-81-current-main-release-evidence`（独立 worktree，基于 main `e1f128be80fee736d5326272bcecebc1c729f0fb`（PR #168 merge，精确基点）），单 local commit，不 push）：沿用 M14-78 模式对新 main 基点只刷新**代码绑定门**（ci-main / release-check）并重新聚合 readiness，绝不手改 gate JSON、不搬运旧生产状态证据冒充 current、不伪称 production readiness；零生产触碰（零容器/调度任务/DB/MinIO/语音/生产日志/secrets/soak 历史/审批接触，零部署；唯一网络访问 = GitHub 只读 `gh api`（直连）+ worktree 从零包安装）。基点增量（b7db88c→e1f128b，10 commits/20 文件 +4474/−51）：PR #165 M14-78 证据切片 + PR #166 M14-79 harmony gate-drift 审计与链哈希 fail-closed + PR #167 M14-80 sign_hap 未变更输出 fail-closed 加固 + PR #168 M14-79 soak 恢复门（事件复盘/窗口锚定门/log-error 时间界/history 超时 45→90s）——运行时服务面（services/api/app、apps/web）零改动，但代码绑定门证据只对执行时点的树成立，故如实重推导。刷新（全部真实执行）：① **ci-main** `gh api`（runs?head_sha=e1f128b… + runs/35589879598/jobs）命中真实 push/main run **35589879598**（created 2026-09-21T10:39:12Z，conclusion=success，**5/5 jobs success**——Web/API/Docker/Android/Release tools；raw 响应归档，断言由脚本复核 raw 数据），按 `_eval_ci_main` 契约新写；② **release-check** 于 e1f128b worktree 从零环境（uv venv 3.12 + npm ci）跑 `app.ops.cli release-check-isolated`（一次性 SQLite + 127.0.0.1 临时 API + 环境剥离，零生产面）——**all_green=true 10/10 pass**（pytest **4024 passed**/33 skipped 228.85s，较 M14-78 的 3939 +85 恰为 M14-79 ops 面新契约测试对账；migration head==0027_audit_chain；backup/voice/license/e2e 全过），产物逐字节复制改名（sha256 复核一致）；③ **release-readiness** 聚合 M14-81 canonical 证据目录（`.verify/artifacts/m14-81-current-main-release-evidence/`（本机证据，不入库），只放两个真实重推导的代码绑定门）——**pass=2 / missing=9**（required 八项：preflight/backup-restore/audit-chain-anchor/legacy-papers/draft-ownership/long-soak/provider-smoke/release-approval；optional turn-tls），malformed=0/tampered=0，**release_ready=false、exit_code=1 如实**。验证：聚焦契约三件套 **137 passed**（2.56s）；canonical 五 JSON 解析/契约消费通过、release-check 与隔离产物逐字节一致；`git diff --check` 干净（docs-only，无 Python 改动）。诚实边界：生产仍运行 m14-70 镜像；supervisor 已运行 `soak_window_gate --anchor` 完成**正式锚定**（权威锚点 2026-09-21T15:00:01Z、最早审计时点 2026-09-22T15:00:01Z、尾部 8 干净样本/tail_max_gap 15.0；锚定记录已存在即阻止重锚、后续样本不移动锚点——14:45:01Z 仅为锚定前检查显示值）——修复后干净尾部与 M14-79 预期恢复方向一致、非独立因果证明；**锚定 ≠ long-soak 通过、不授权 readiness**，24h 审计未发生故 long-soak 门仍如实 missing；history 超时上调与 M14-80 harmony 面尚无独立验收记录；八个生产状态门 + long-soak + release-approval 全部如实 missing（待生产运维窗口/人工审批）；`release_ready=false` / `production_ready=false` 不变，不授权任何部署。证据 `docs/evidence/m14-81-current-main-release-evidence/README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-81 条目）与 PROJECT_STATUS 顶部任务结构（M14-78 降级为前一任务）。
### M14-78 状态更新

- M14-78 current-main release 证据刷新·实现/文档切片（分支 `ops/m14-78-release-evidence-refresh`（独立 worktree，基于 main `b7db88c3401a6f0ce821a9777fb8b815bd4cf837`（PR #164 merge，精确基点）），单 local commit，不 push）：对 m14-75 生产收口证据（`.verify/artifacts/m14-75-production-closure/evidence/`（本机证据，不入库），14 文件逐文件 SHA-256 审计，与收口 manifest 内嵌哈希逐一互证无篡改）做 **current-main（b7db88c）staleness 审计与可真实推导面的刷新**，不伪称 production readiness。分类口径：**代码绑定门**（ci-main——锚定 merge_commit `2a0e911`（PR #162）；release-check——2a0e911 时代树 2026-09-20T23:53:59Z 隔离 full 10 门）随 main 前移 5 commits（PR #163 纯文档 + PR #164 watchdog 工具/测试，运行面零改动）即 stale；**生产状态绑定门**（production-preflight/backup-restore/audit-chain-anchor{,+jsonl,+verify}/legacy-papers/draft-ownership/provider-smoke{,+3 冒烟明细}）锚定生产系统而非 git commit——生产自 m14-70 切换后未再变更，快照仍是各维度最新真实记录，但重推导需生产/DB/语音访问，本切片零生产触碰约束下全部如实 **blocked**（不搬运旧文件冒充 current）。刷新（全部真实执行）：① **ci-main** 经代理 `gh api repos/swsgbl/ai-learning-os/actions/runs?head_sha=b7db88c…` + `…/runs/35548392898/jobs` 命中真实 push/main run **35548392898**（created 2026-09-21T00:39:37Z，conclusion=success，**5/5 jobs success**——Web/API/Docker/Android/Release tools；raw 响应归档），按 `_eval_ci_main` 契约新写 `ci-main.json`（工具产物，不入库；不改 m14-75 任何文件）；② **release-check** 于 b7db88c worktree 从零环境（uv venv + npm ci）跑 `app.ops.cli release-check-isolated`（一次性 SQLite + 127.0.0.1 临时 API + 环境剥离 AUTH_SECRET/DATABASE_URL，零生产面）——**all_green=true 10/10 pass**（pytest **3939 passed**/33 skipped 265.24s，较 m14-75 3863 增量含 PR #164 watchdog 77 项；migration head==0027_audit_chain；backup 演练/voice local 合成/license/e2e 全过），产物逐字节复制改名入库证据目录（sha256 复核一致）；③ **release-readiness** 聚合 canonical 证据目录（只放两个真实重推导的代码绑定门，生产状态门不搬运防过度宣称）——**pass=2 / missing=9**（required 八项：preflight/backup-restore/audit-chain-anchor/legacy-papers/draft-ownership/long-soak/provider-smoke/release-approval；optional turn-tls），malformed=0/tampered=0，**release_ready=false、exit_code=1 如实**。验证：聚焦契约三件套 **137 passed**（test_release_readiness + test_release_check_isolated + test_release_checklist，4.55s）；`git diff --check` 干净；canonical JSON 解析/契约消费通过。诚实边界：long-soak 仍无真实 24h 干净窗口（m14-75 起 missing，sidecar 看护注册未发生需新窗口起算）、release-approval 从未发生（本切片明确不触碰）、六类生产状态门待下次生产切换窗口统一重执行；`release_ready=false` / `production_ready=false` 不变，不授权任何部署。证据 `docs/evidence/m14-78-release-evidence-refresh/README.md`（唯一入库证据文件；canonical 证据 5 文件 SHA-256+bytes 锚定于 gitignored `.verify/artifacts/m14-78-release-evidence-refresh/`）（本机证据，不入库），同步更新 CHANGELOG（M14-78 条目）与 PROJECT_STATUS 顶部任务结构（M14-77 降级为前一任务）。

### M14-77 状态更新

- M14-77 语音健康 sidecar 看护计划任务 readiness（分支 `ops/m14-77-voice-sidecar-resilience`（独立 worktree，基于 main `2a0e911`（PR #162 merge）），单 local commit，不 push）：**韧性修复开发切片，全部加法式——零改动 production_monitor / monitoring_pipeline / monitoring_pipeline_task / voice_health_sidecar{,_control}.py / 既有 VBS 与任务契约；零生产触碰（零注册、零 wsl.exe、零 Docker/WSL/引擎/sidecar 启停）**。触发事实（2026-09-21 生产）：FunASR/CosyVoice 引擎均 managed-running、health 200，但 sidecar PID 6660 于 01:00 后静默退出——15 分钟监控管道（M14-27 起 monitor 固定 argv `--voice-health-source sidecar`，manifest 仅静态校验不核验进程存活）因 sidecar 端点不可达连续约 7 小时 monitor exit 2，history/insights 连锁 skipped，long-soak 被污染。根因缺陷＝**死亡后无自恢复**：sidecar 是生产拓扑中唯一「spawn 一次、无看护」的未托管组件（引擎属托管生命周期可恢复），控制器 `start` 幂等自愈早已存在（stale manifest → 清理 → 全新启动，113 项测试覆盖）但生产中无任何周期性调用者，唯一触发是人工（PID 漂移 701→6660 旁证历史已发生死亡-重启循环；01:00 直接诱因离线不可定证，H1 WSL VM/中继回收最可能、H2 OOM、H3 信号三假设如实列举，均收敛同一修复）。交付：① `tools/voice/voice_sidecar_watchdog_task.py`（M14-14 monitoring_pipeline_task 同款纪律：GatedSchtasks 四形态结构性白名单（`/Run`//`/Change`//`/End`/带 `/F` create 一律执行前拒绝）、install/uninstall 精确确认短语 `EXECUTE VOICE SIDECAR WATCHDOG SCHEDULER CHANGE`（与 M14-14 隔离）、绝不覆盖同名（前置 query + 二次列表复核）、归属判定 fail-closed（URI 两形态 + Description 持久标记 + 全字段精确 + 归一化省略默认值条件认可）、/XML 字节形态严格四形态解码、DOCTYPE/ENTITY 解析前拒绝、generate UTF-16 with BOM + 回读复核、supervisor-only 注册）；② `tools/voice/run_voice_sidecar_watchdog_silent.vbs`（与 M14-14 VBS diff 结构同构实证：静默幂等 ensure 调既有 controller `start`——活着跳过/死了以全部既有生产保护核验重启/WSL 不可用 rc 3 可见失败，退出码原样透传 Task Scheduler）。任务参数：`AIOS-Voice-Sidecar-Watchdog`（`urn:aios:m14-77:voice-sidecar-watchdog`）、TimeTrigger PT5M（死亡暴露窗收敛到一个看护周期且 < 监控管道 PT15M——15 分钟管道最多污染一轮）> ExecutionTimeLimit PT4M > 90s 单轮 ensure 预算（控制器 `start` 最坏推算 probe×2 + status 落档 + 双端口健康探测 + 启动余量，测试与控制器常量交叉 pin）；独立任务独立时限不挤占管道 PT12M/710s 预算链；IgnoreNew + ControlLock 双重防重叠。**production_monitor 只读/fail-closed/不伪造健康语义原样保留**——sidecar 死亡轮 monitor 照样如实 exit 2，本切片只把断档从「人工介入前无限」收敛到「注册后 ≤5 分钟」。测试：新增 `test_voice_sidecar_watchdog_task.py` **77 passed**（Task XML 关键字段/预算链交叉 pin/verify 四态含归一化/decode 四形态/白名单门含 POSIX tempfile 回归/plan/generate/status 五态/install-uninstall 短语门禁与精确形态/VBS 契约/与既有任务零身份冲突/源码契约）；聚焦回归五件套 **566 passed**（watchdog 77 + sidecar 113 + pipeline task 79 + pipeline 69 + production monitor 228——零破坏）；ruff/py_compile/`git diff --check` 全过。诚实边界：交付的是 readiness——真实注册（plan → generate → install --confirm → status，supervisor 获准窗口 + 提升令牌）、受控破坏-自愈演练与长期观察均未发生（看护当前不在生产运行，注册前断档风险仍在）；单轮如实失败仍会发生（fail-closed 设计）；`production_ready=false` 不变。证据 `docs/evidence/m14-77-voice-sidecar-watchdog/README.md`（根因假设/机制链/方案边界/真实测试结果/七步注册指引），同步更新 CHANGELOG（M14-77 条目）、PROJECT_STATUS 顶部任务结构（M14-74 降级为前一任务）与 tools/voice/README.md（M14-77 节）。

### M14-73 状态更新

- M14-73 long-soak 发布门（分支 `ops/m14-73-long-soak-release-gate`（基于 main@05c7aea），单 local commit，不 push）：把 M14-72 长稳审计接入 `release-readiness` 为 **fail-closed 必需门 `long-soak`**——证据文件 `long-soak.json`（工具产物，不入库；= 工具报告 `soak-audit-report.json`（工具产物，不入库） 逐字节复制/改名，不得手改/重新序列化），门序在 draft-ownership 之后、provider-smoke 之前。工具侧 `AUDIT_SCHEMA_VERSION` 升 2 并新增顶层 `gate="long-soak"` 自声明（v1 报告不再被门接受），确定性与 M14-72 其余语义零变更。评估器严格校验 gate 自标识/schema v2/tool 路径/策略四值恰为 1440/15/20/500/输入哈希与字节数/行数不变式/锚点−窗口起点恰 1440 分钟/状态计数恰 ok/warn/critical 且求和==selected/non_ok∈[warn+critical, selected]；分类映射 pass→pass / pending→pending / blocked→blocked 仅在全部语义检查后，语义外未知/矛盾（pass 带 reasons、pending 带非干净原因、blocked 声称 non-ok 但 non_ok=0、策略漂移、计数矛盾、96/97 边界不足等 30 例矩阵）一律 malformed；blocked 校验为单方向蕴含（与工具 if/elif 单原因发射一致）。GATE_IDS/审批哈希绑定/`not_pass_required` 自动扩展为**十一门**，`release_ready` 在 long-soak 真实 pass 前恒 false；`release-closure-manifest` 下一步指引扩为七条（新增离线审计后复制/改名命令），manifest 保持只读聚合器。canonical 真实历史只读干跑（主仓 M14-13 `history.jsonl`，396 行/578635 bytes/SHA-256 `65470fc6…783c`，锚点 2026-09-20T06:15:01Z）：**blocked（non-ok-status-in-window，exit 2，报告已落盘）**——窗口内 97 行 ok=94/warn=3/critical=0；干跑报告被 `_eval_long_soak` 直调消费判 blocked（非 malformed），真实工具输出与门语义闭环互证；绝不伪造 pass。测试三套件 **162 passed**（soak v2 gate 绑定契约 + release-readiness 6b 专节 + closure 十一门口径），ruff/py_compile/`git diff --check` 干净。诚实边界：本切片只是把长稳审计接入发布门——canonical 真实历史仍无连续 24h 干净窗口（blocked 如实），不构成真实 24h soak 的完成，也不构成 production readiness 宣称（`production_ready=false` 不变）。证据 `docs/evidence/m14-73-long-soak-release-gate/README.md`，同步更新 CHANGELOG（M14-73 条目）、PROJECT_STATUS 顶部任务结构（M14-72 降级为前一任务）、DEVELOPMENT.md 与 tools/ops/README.md。

### M14-72 状态更新

- M14-72 长稳审计（分支 `ops/m14-72-long-soak-audit`（基于 main@8559c24），单 local commit，不 push）：新增离线只读审计工具 `tools/ops/soak_stability_audit.py`——消费 M14-13 `history.jsonl`，判定真实连续 24h 稳定窗口：分类 pass（exit 0）/ pending（exit 1）/ blocked（exit 2），全程 fail-closed（固定词汇原因）；schema 复用 `monitoring_history` 单一事实源（常量/时间戳解析/project 白名单/Store/原子写/symlink 拒绝）；零子进程/零网络/零计划任务/零 env 读取/零墙钟（窗口起点与报告时间戳取自锚样本，两次运行输出逐字节相同）；输出确定性 JSON+Markdown 至 gitignored `.verify/m14-72-long-soak-audit/`（本机证据，不入库），绝无原始日志行/密钥/secret/env 值/URL/token/主机标识。**数据域 blocked（non-ok-status-in-window / excessive-gap-in-window）= 合法审计结论，照常写出报告后 exit 2；输入拒绝（缺失/symlink/解析/重复/非时序/项目冲突/行数/参数/写失败）= 零输出 exit 2。** 诚实边界：pass 仅源于窗口内逐样本 ok/partial=false + 覆盖自窗口起点 + 相邻间隔 ≤ max-gap + 样本数 ≥ 闭区间最小样本数（window//interval + 1，24h/15m = 97），绝不从总历史跨度/insights 聚合/合成 soak 时长/墙钟推导；canonical 真实历史干跑 = **blocked（non-ok-status-in-window，exit 2，报告已落盘）**（输入 391 行/571084 bytes/SHA-256 `4e416bbc…b0af4`，锚点 2026-09-20T05:00:01Z，窗口内 ok=94/warn=3，最后一次 warn 后仅 465 分钟干净）——绝不宣称 24h pass；本工具只是长稳审计门禁，不构成真实 24h soak 的完成，也不构成 production readiness 宣称（`production_ready=false` 不变）。测试 604 行契约测试 + 既有 monitoring_history 契约全绿（169 passed），ruff/py_compile/`git diff --check` 干净。证据 `docs/evidence/m14-72-long-soak-audit/README.md`（真实干跑输入以 SHA-256+字节数锚定，输出文件哈希/字节数如实记录），同步更新 CHANGELOG（M14-72 条目）与 PROJECT_STATUS 顶部任务结构（M14-71 降级为前一任务）。

### M14-71 状态更新

- M14-71 本地真实 provider 冒烟闭环（分支 `ops/m14-71-provider-smoke-local-trial`，单 local commit，不 push）：本地三槽位真实冒烟全过——search（SearXNG 真实端点 results=5）、local-voice（FunASR ASR + CosyVoice TTS RIFF WAV）、llm（固定别名 `aios-qwen3.5-9b-4096` 冷启动：content 非空守卫 + rubric judge 结构化 JSON 判定 achieved=[True,True]）；`provider-smoke-aggregate --voice-mode local` 三 providers 全 pass，`release-readiness` 消费后 provider-smoke 门禁 = pass（其余门禁 missing、`release_ready=false` 如实）。核心修复：LLM_NUM_CTX 语义全面纠正为「provider 特定可选请求 Hint，兼容性不保证（Ollama /v1 实证不可靠消费 options.num_ctx）」——本地可靠路径固化为仓库所有模型别名 `aios-qwen3.5-9b-4096`（FROM qwen3.5:9b + 模型层 PARAMETER num_ctx 4096），新增幂等 fail-closed 供给脚本 `infra/provision_ollama_model.ps1`（qwen3:4b 显式拒绝；本机已供给验证：幂等重跑 PASS、`ollama show --parameters` 确认 4096）；smoke_llm.sh 新增 thinking 模型空 content 守卫（0 字节不算通过）+ 简单探针 max_tokens 2048；新增供给脚本与 smoke 脚本离线文本契约测试 + gateway num_ctx payload/校验/Settings/build_llm_judge 透传扩展测试（全零网络）。诚实边界：仅本地轨道（voice 拓扑 local），cloud 语音冒烟与 turn-tls 未执行；生产容器/服务与 env 零触碰、密钥零回显。证据 `docs/evidence/m14-71-provider-smoke-local-trial/README.md`（README 为唯一入库证据文件，5 份 gitignored 源证据 sha256/bytes 锚定），同步更新 CHANGELOG（M14-71 条目）与 PROJECT_STATUS 顶部任务结构（M14-70 降级为前一任务）。

### M14-70 状态更新

- M14-70 只做 docs-only 回填（零生产触碰、零代码/测试/工作流改动、不 push、不建 PR；分支 `docs/m14-70-production-cutover` 基于 `main@976798f`（PR #156 merge，provider smoke voice topology 合入后 final main），单 local commit）：把 supervisor 完成的第三次生产 current-main 最小化切换转为可审计仓库证据（继 M14-61、M14-69 后）：切换前后 git HEAD `976798f2567018552b2e892bc334a66098cb951a`、tracked-clean 双锚，构建 `aios/api:m14-70-production`（digest `sha256:9a4e4e16…9179c8`）与 `aios/web:m14-70-production`（digest `sha256:083a525c…f19006`），compose 仅重建 api/web（api `3ddde9463a1f`→`95e45740cc08`、web `1dc9ec94435d`→`fcce394b1a56` healthy，api 先过健康门禁再放行 web），postgres/redis/livekit/minio/searxng 五容器 ID 未动且 healthy（七容器全绿）；匿名端点 6 GET 全 200 + `POST /api/v1/sources` 预期 401；真实 Chromium desktop 1440x900 + mobile 390x844 双视口验收 OVERALL=PASS（pageerror=0、意外 console error=0、overflow=0）；`production_recovery --dry-run` exit 0（pin 9/9、7 服务健康快照、6/6 healthy 跳过 up）；生产监控一轮 ok=34/warn=0/critical=0；源证据 MANIFEST 35 条目独立核验 35/35 哈希/大小一致。诚实边界：不声称真实 provider 冒烟、release/cutover 审批、soak 长稳；Web 镜像内容与 M14-69 字节等价（构建区间 `99bcd4fe..976798f2` `apps/web` 零改动、BuildKit 全层缓存命中，sha256 差异仅 tag/label 元数据），升级点仅在 api 侧（同区间 `services/api` 9 文件改动）；`production_ready=false` 不变。证据 `docs/evidence/m14-70-production-cutover/README.md`（README 为唯一入库证据文件，源证据 35 文件由 gitignored `artifacts/ops/m14-70-production-cutover/MANIFEST.txt`（本机证据，不入库） 逐文件 SHA-256 锚定），同步更新 CHANGELOG（M14-70 条目）与 PROJECT_STATUS 顶部任务结构（M14-69 降级为前一任务）。

### M14-69 状态更新

- M14-69 只做 docs-only 回填（零生产触碰、零代码/测试/工作流改动、不 push、不建 PR；分支 `docs/m14-69-production-current-main-cutover` 基于 `main@99bcd4fe`（PR #154 merge），单 local commit）：把 supervisor 完成的第二次生产 current-main 最小化切换转为可审计仓库证据（继 M14-61 后）：canonical main `99bcd4fe` tracked-clean 构建镜像 `aios/api:m14-69-production`（digest `sha256:8f509e22…c41d1`）与 `aios/web:m14-69-production`（digest `sha256:7e885836…d4347`），compose 仅重建 api/web（旧 `8bb0ade786a6`/`bb6ca07483f6` → 新 `3ddde9463a1f`/`1dc9ec94435d` healthy，api 先过健康门禁再放行 web），postgres/redis/livekit/minio/searxng 五容器 ID 未动且 healthy；切换前后 6 URL 端点全 200（API `/health`+`/api/v1/version`、Web `/`+`/login`、本地语音 8010、SearXNG 8878）+ 匿名 `POST /api/v1/sources` 401；真实 Chromium desktop 1440x900 + mobile 390x844 双路由验收 pageerror=0、unexpected console error=0、横向 overflow=0（匿名 401 资源预期容忍）；`production_recovery --dry-run` 只读 OK（pin 9/9、local-profile 6/6 healthy、FunASR/CosyVoice leave）；生产 env 仅 `AIOS_IMAGE_TAG`/`AIOS_WEB_IMAGE_TAG` 两键变更（gitignored 备份含密钥零读取、SHA-256 锚定）；运行时 `/api/v1/version` commit 为 `not_available`（`.git` 有意不入镜像）——源头证明=canonical 构建+digest。诚实边界：不声称真实 provider 冒烟、release readiness/cutover 审批、soak 长稳（单轮即时快照）；`production_ready=false` 不变。证据 `docs/evidence/m14-69-production-current-main-cutover/README.md`（README 为唯一入库证据文件，源证据 19 文件 / 200,453 bytes 由 gitignored `artifacts/ops/m14-69-production-cutover/MANIFEST.txt`（本机证据，不入库） 逐文件 SHA-256 锚定），同步更新 PROJECT_STATUS 顶部任务结构（M14-68 降级为前一任务）。

### M14-66 状态更新

- M14-66 本地 SearXNG provider 栈（开发切片完成，单 local commit 不 push；worktree `m14-66-searxng-local-provider` 分支 `feature/m14-66-searxng-local-provider` 基于 `origin/main@13fdcbe`）：给 CloudWebProvider 补生产安全的本地检索源——生产本地版一条 `--profile search` 拉起自有 SearXNG，云端搜索不再依赖外部公共服务。compose 新增 `searxng` 服务（官方镜像 digest 精确 pin、仓库 settings 只读挂载、命名缓存卷、`/healthz` 健康检查、宿主暴露恒 `127.0.0.1:8878:8080` loopback-only——本机 8080 被无关进程占用绝不映射、`unless-stopped`）挂独立 `search` profile（与语音 profile 相互独立，不挂不拉起，默认渲染零变化）；`infra/searxng/settings.yml` 最小覆盖（`use_default_settings: true` + `formats: [html, json]`——json 未启用 JSON API 即 403；`limiter/public_instance: false`）；secret 注入链 `AIOS_SEARXNG_SECRET:-SEARXNG_SECRET:-dev 占位` 嵌套插值，占位在 compose 与 settings.yml 是同一字面量（跨文件漂移锁强制成对修改），零真实 secret 入库；api 接线是部署侧显式注入（`AIOS_SEARCH_MODE=cloud` + `AIOS_SEARCH_CLOUD_ENDPOINT=http://searxng:8080`），fail-closed 三门判定与默认空槽位原样保留——非搜索路径零隐式出站；修复 `infra/smoke_search.sh` WSL 继承代理下 loopback 请求被发给系统代理的缺陷（NO_PROXY/no_proxy 双变量幂等追加回环条目，仅追加不删改、不触碰代理变量本体）。测试（主仓 canonical venv）：聚焦六件套 96 passed 2 skipped（新增静态契约 16 项 + 渲染面 6 项 + 冒烟契约 3 行为 + restart/minio 扩展）+ ruff / `git diff --check` / compose config 双形态全过。**监督修正轮（出站代理显式透传产品化）**：compose 新增 `AIOS_SEARXNG_HTTP_PROXY` / `AIOS_SEARXNG_HTTPS_PROXY` / `AIOS_SEARXNG_NO_PROXY` 三槽位——默认恒空 = 直连出站（空值被 urllib getproxies 忽略，不产生代理行为）；AIOS 单链、无通用回落（宿主 shell 代理 env 绝不隐式进容器）；仅大写单形（SearXNG 出站栈 httpx 经 urllib getproxies 大小写不敏感读取即全量生效；镜像 busybox wget 只读小写故容器内回环健康检查恒不经代理）；compose 零硬编码代理地址/端口（静态 + 渲染测试双锁）；`smoke_search.sh` 回环旁路原样未改。修正轮 compose 形态 live 验证（任务自有隔离 compose 项目 `--profile search` 只拉 searxng，gitignored `.verify/m14-66-searxng-local-provider-compose-live/`，真实代理值全程未回显）：默认直连渲染 healthy@20s + 容器代理 env 全空 + 全新查询 results=19（本机直连当前可通——与初始轮相反，边界随网络姿态漂移如实记录）；显式代理注入（部署 env 注入，容器内透传且无小写镜像）healthy@20s + healthz 200 + results=20 + 真实 CloudWebProvider 冒烟全过 EXIT=0；NO_PROXY 槽位原样透传实证；`down -v` 清理零残留、生产容器全程未动。诚实边界：初始轮 live 验证用任务自有隔离容器（非 compose 全栈真启动，后者是 `AIOS_COMPOSE_SMOKE` 门控测试本环境跳过）——`/healthz` 200、JSON API 未 403、真实 CloudWebProvider 冒烟两段如实（直连出站 engine timeout → 宿主代理形态重建后 `results=5` PASS）+ 假代理敌意环境复跑仍 PASS（绕过修复对抗性证明），容器/卷清理零残留；本机出站边界随系统级网络/代理姿态漂移（初始轮直连全引擎 timeout、修正轮同机直连可通）——**本机部署需要显式代理设置时，具体地址/端口只放部署 env/secret，绝不入库、不回显**；`production_ready=false` 不变。证据：`docs/evidence/m14-66-searxng-local-provider/README.md`（两轮 live 原始证据分别 gitignored `.verify/m14-66-searxng-local-provider-live/` 与 `.verify/m14-66-searxng-local-provider-compose-live/`）（本机证据，不入库）

### M14-65 状态更新

- M14-65 云端 TTS 音色配置（开发切片完成，单 local commit 不 push；worktree `m14-65-cloud-tts-voice` 分支 `feature/m14-65-cloud-tts-voice` 基于 `origin/main@cdd27ae`）：闭合 M4-02 云端 TTS 槽位缺口——OpenAI 兼容 `/audio/speech` 请求体此前不带 `voice` 字段，BigModel 官方端点无法按预置音色发音。新增端到端 `AIOS_TTS_CLOUD_VOICE`（默认 `tongtong`——BigModel 官方 `glm-tts` 预置音色，官方文档核实）：Settings 剥空白归一（空=请求不带 voice，端点侧默认音色）→ `CloudOpenAiTtsProvider` 纯透传（默认值单一来源在 Settings，provider 不内置）→ `_build_tts` 布线 → compose `TTS_CLOUD_VOICE: ${AIOS_TTS_CLOUD_VOICE:-tongtong}`（未设/置空均回落，容器形态无省略表示）→ `smoke_voice_cloud.sh` 第三个可选覆盖。本地 CosyVoice 请求体逐字节不变（共用实现 `voice=None` 省略键，云端音色绝不发给本地 provider，测试锁定）；失败文案脱敏与 RIFF/WAV 校验不变。测试：provider 聚焦 35 passed（+5 新增）、smoke 契约 + 隐私守卫 13 passed、compose 渲染 8 passed 1 skipped（`AIOS_COMPOSE_SMOKE` 门控真启动，环境性跳过）。诚实边界：本切片零真实 provider 调用（全部 MockTransport），真实 BigModel 端点冒烟留给运维显式执行；`TTS_CLOUD_MODEL` 默认 `tts-1` 不变（BigModel 部署按 runbook 显式注入 `glm-tts`）；PRIVACY_RELEVANT 不变（voice 非隐私边界，数据流向不变）。证据：`docs/evidence/m14-65-cloud-tts-voice/README.md`

### M14-63 状态更新

- M14-63 只做 docs-only 回填（零生产触碰、零代码/测试/工作流改动、不 push、不建 PR；分支 `docs/m14-63-release-candidate-evidence` 基于 `main@6ef12f8`（PR #145 merge `6ef12f878e1e3c774404478dc80099208edcbb57`，功能提交 `b5d458e`——RC builder 冒烟前按 compose 锚定构建本地 MinIO 镜像，MinIO 不入 API/Web 归档与 manifest；PR #145 checks 与合并后 main CI 两组五项 job 均 all-success），单 local commit）：把 supervisor 完成的 v0.1.0 Release Candidate 构建与独立文件级校验转为可审计仓库证据：RC workflow `Release Candidate (manual only)` run `35425921605`（head=main `6ef12f8…`、tag `v0.1.0`、2026-09-19T06:11:08Z→06:15:53Z）conclusion success，唯一 job `Build RC package (local scope, no publish)` 的构建、独立校验（no docker load）、上传 artifact 步骤全 success；artifact `10579069779` `release-candidate-v0.1.0` outer 197,012,661 bytes，GitHub API digest 与本地 gh API 原样下载实测 SHA-256 `097b324a…c46b0` 逐字节互证一致；包内恰 4 文件逐档哈希锚定（`aios-api-v0.1.0.tar` 331,864,576 B / `61881604…4402`、`aios-web-v0.1.0.tar` 239,172,096 B / `8adf4466…9f50`、`release-manifest.json`（工具产物，不入库） 2,022 B / `03d5113b…a4e5`、`SHA256SUMS` 260 B / `b7ea75b2…def93`；两个 `.tar` 未打开未解析，内容事实来自 manifest 与哈希互证）；manifest 自述 version 0.1.0 / tag v0.1.0 / git_commit `6ef12f8…` / scope `local-release-candidate`、compose smoke passed；独立校验（主仓 canonical venv，于 services/api）`python -m app.ops.cli release-candidate verify` exit 0、`ok=true`、`problems=[]`、6/6 checks pass（version_tag_consistency、version_file_consistency、checksums_coverage、archive_hash ×3），未加载任何 Docker 镜像（verify 设计即文件级校验；镜像可运行性以 RC workflow 内 compose 冒烟 smoke passed 为准）。诚实边界：RC 是 workflow artifact 而非 GitHub Release——无 registry push、无 git tag 创建、无 GitHub Release 发布、无发布审批；artifact 保留期 expires_at 2026-10-03T06:15:30Z，到期后需重新触发 RC workflow 再验收；local Release Candidate 口径不是 production readiness、不授权任何部署；真实 provider 凭证与冒烟、soak 长稳、release readiness / 发布审批与 Harmony 真机收口仍开放；`production_ready=false` 不变。证据 `docs/evidence/m14-63-release-candidate-verification/README.md`（README 为唯一入库证据文件，源证据 gitignored 不入库），同步更新 CHANGELOG（M14-63 条目）与 PROJECT_STATUS 顶部任务结构（M14-61 降级为前一任务）。

### M14-61 状态更新

- M14-61 只做 docs-only 回填（零生产触碰、零代码/测试/工作流改动、不 push、不建 PR；分支 `docs/m14-61-production-current-main-cutover` 基于 `main@44af53f`（PR #143 merge `44af53fa`），单 local commit）：把 supervisor 在 current main 完成的生产栈最小化切换转为可审计仓库证据：生产 API/Web 切至 `aios/api:m14-60-production`（digest `sha256:8e7e16e7…345c8`）与 `aios/web:m14-60-production`（digest `sha256:7cf12f0d…5eb99c`），新容器 `44076753e543` / `bb6ca07483f6` healthy（捕获时 Up 2 minutes），postgres/redis/livekit/minio 四容器未动（Up 30–45 hours、healthy）；合入后 main CI run `35417197684` 5 job 全 success（PR CI run `35416912719` 为 supervisor 交接口径）；9 URL 端点全 200（含 FunASR 直连 8010、CosyVoice 直连 8011、sidecar 18010/18011 与 `/health/live`）、未认证写路径 POST 401 ×2、真实浏览器验收通过；`production_recovery --dry-run` 只读 OK（pin 9/9、stack 6/6 healthy 健康栈跳过 up、FunASR/CosyVoice leave）；生产监控 34 ok / 0 warn / 0 critical（03:05 **固定源快照口径、非持续状态**——其后 11:15 自然轮 warn-only：仅 API/Web 容器重建预期差异、六服务五端点仍 healthy，supervisor 交接口径）；审计归档 readiness overall fresh；生产 env 仅改 `AIOS_IMAGE_TAG` 与 `AIOS_WEB_IMAGE_TAG` 两键（备份与更新后 env SHA-256 见证据 README；env 文件含密钥零读取零打开）。诚实边界：11 键 provider 凭证与端点全 UNSET——不声称真实 provider 冒烟；无 soak 长稳；release readiness / cutover 证据与 Harmony 真机收口仍开放；`production_ready=false` 不变。证据 `docs/evidence/m14-61-production-current-main-cutover/README.md`（README 为唯一入库证据文件，源证据 16 文件 / 52,203 bytes 逐文件 SHA-256 锚定），同步更新 CHANGELOG（M14-61 条目）与 PROJECT_STATUS 顶部任务结构（M14-60 降级为前一任务）。

### M14-60 状态更新

- M14-60 只做 docs-only 回填（零设备运行、零生产触碰、零代码/测试/工作流改动、不 push、不建 PR；分支 `docs/m14-60-harmony-current-main-preflight` 基于 `main@1233ef0`（PR #142 merge），单 local commit）：把 supervisor 在 current main 完成的 Harmony 设备预检（PR #139 引入的 `tools/harmony_release` 只读预检工具）只读干跑验证转为可审计仓库证据：plan 干跑（目标 `127.0.0.1:5555`）mode plan / status planned / exit 0、2 条命令 planned / 0 attempted / 0 executed、`hardware_touched=false`；带 bundle `com.ailearningos.app` 的 plan 干跑 3 planned / 0 attempted / 0 executed；check 门对同目标 blocked（exit 2，failures `signature_report_unreadable` + `target_loopback_forbidden`，0 条命令执行）——loopback 目标不可覆盖 fail-closed 拒绝的安全语义实证；`hdc list targets` 仅 `127.0.0.1:15566` 与 `127.0.0.1:5555`（本机无非 loopback 物理设备）；stderr 0 bytes。源码等价：`2839114..1233ef0` 恰 2 提交（`7e2d54f` docs(android) + `1233ef0` merge PR #142）对 `apps/harmony`/`tools/harmony_release` 区间 diff 为空——预检即 current-main 口径。回填前只读复核：5 个源证据文件逐文件 SHA-256 锚定（plan 5,067 bytes / `12bd5454…b496`、plan-with-bundle 5,075 bytes / `854ffa38…4a95`、check 3,100 bytes / `acaabc5b…8e0c`、hdc-list-targets 33 bytes / `091c7de8…e0f0`、stderr 0 bytes / 空串标准值；不设聚合清单哈希）。诚实边界：无 AGC / 签名 / 签名 HAP、无非 loopback 物理真机、零设备命令执行（plan 与 check 均 0 executed——无设备身份/日志采集、无安装/卸载、无运行时验收）、零生产访问；`production_ready=false` 不变。证据 `docs/evidence/m14-60-harmony-current-main-preflight/README.md`（README 为唯一入库证据文件），同步更新 CHANGELOG（M14-60 条目）与 PROJECT_STATUS 顶部任务结构（M14-59 降级为前一任务）。

### M14-59 状态更新

- M14-59 只做 docs-only 回填（零设备运行、零生产触碰、零代码/测试/工作流改动、不 push、不建 PR；分支 `docs/m14-59-android-current-main-physical-smoke` 基于 `main@028e4bb`（PR #140 merge），单 local commit）：把 supervisor 于 2026-09-19 04:03:13–04:05:34（GMT+8，duration 140.267316 s、exit_code 0）在同一验证 worktree（detached `main@38de33f`，PR #139 squash「Add Harmony device read-only preflight」，接手时 tracked-clean）完成的 Android **current-main 真机物理冒烟（第三次独立执行）**转为可审计仓库证据，判定 **PASS**：18/18 阶段全 passed、mock 契约 19 expected / 0 unexpected / 19 total（17 GET + 2 mock POST，零生产请求）、logcat FATAL/ANR/本包 crash 全 0、`has_blocking_issue=false`；设备 Huawei MGA-AL00（USB serial `EYFBB22923201473`）、APK 11,454,463 bytes / SHA-256 `da54763f…c570`（与 M13-04/M14-48/M14-50 归档同哈希，同可复现产物不同执行）；本 run mock 端口 **8110**（server.py 源码锁定仅绑 `127.0.0.1`，端口 8110 直接证据为 05-tab-settings.xml 中已配置 base URL）。回填前只读独立复核：源 gitignored `.verify/m14-59-android-current-main-physical-smoke/android-smoke-20260919-main-38de33f/`（本机证据，不入库） 19 文件 / 1,815,238 bytes 逐文件 SHA-256 + 确定性聚合清单 SHA-256 `74cc3883…a8708f`；summary.json（`b480c774…1dce`、3,455 bytes）`"passed"` 恰 18 处；logcat 4,744 行与 summary 一致（`androidruntime_crash_count=42` 全为 uiautomator 工具进程 I/D 级诊断行、E 级 0、0 行含本包名，口径与 M13-04/M14-48/M14-50 一致）；8 份布局 XML 中 7 份与 M14-50 已归档 run 逐字节相同（仅 05 因端口 8100→8110 不同，跨执行确定性再实证）；与 M14-50 run 区分事实在档（summary 哈希/logcat 行数/duration/执行窗口/端口五项互异，两组证据不可互换）；`38de33f..028e4bb` 区间 2 提交（783a383 test(harmony) 仅改 tests/harmony_release/test_verify_signature.py + 028e4bb merge PR #140）对 `apps/android`/`tools/android_smoke`/`tests/android_smoke` 区间 diff 为**空**——Android 源码等价，冒烟即 current-main 口径。诚实边界：仅 USB 真机 loopback mock 冒烟——不证明真实 provider、生产 API、生产 DB、云语音检索 LLM、长期稳定性/浸泡/跨设备；本 run 无 REPORT.md（summary.json 为唯一权威 runner 结果）、收尾 `adb reverse --list` 终态不在声称范围（remove-adb-reverse 阶段 passed 仅以 summary 为据）；不声称 Harmony 侧任何结论；`production_ready=false` 不变。证据 `docs/evidence/m14-59-android-current-main-physical-smoke/README.md`（README 为唯一入库证据文件），同步更新 CHANGELOG（M14-59 条目）与 PROJECT_STATUS 顶部任务结构（M14-54 降级为前一任务）。

### M14-54 状态更新

- M14-54 只做 docs-only 回填（零代码/测试/工作流改动、零生产触碰、本回填回合零调度器操作；分支 `docs/m14-54-audit-archive-scheduler-production` 基于 `main@5ab05c3`（PR #136 merge，merge 后 main CI run `35362172745` 五项 job 全部 success），单 local commit 不 push）：把 supervisor 于 2026-09-18 在 canonical main 检出完成的审计归档调度器真实 Task Scheduler 生产验收转为可审计仓库证据。验收事实：`plan` 全部 repo/VBS/venv/readiness 预检通过且初始 status `missing`；exact-owned `install` 携 `--confirm "EXECUTE AUDIT ARCHIVE READINESS SCHEDULER CHANGE"` 一字不差确认短语在**非提权** supervisor shell 成功注册 `AIOS-Audit-Archive-Readiness`（安装后 status=installed、State Ready、初始 LastTaskResult 267011、NextRunTime 2026-09-19T00:00:00+08:00）；真实调度**负路径**（2026-09-18T23:31:30+08:00，state/policy 缺席）LastTaskResult=2、仅创建 canonical gitignored 工件目录、无报告——fail-closed 缺输入行为验证；手工物化 canonical schema-v1 输入（state.json 896 bytes / policy.json 164 bytes，内容源自已验证的 M14-42/M14-43/M14-49 事实）后真实调度**正路径**（2026-09-18T23:32:07+08:00）LastTaskResult=0，readiness.json 955 bytes 与 sidecar 匹配、overall fresh、problems 空、全部任务 fresh；终态任务 installed/exact-owned、tracked main 树 clean。诚实边界：state/policy 为手工物化（自动维持输入的 updater 仍缺位，后续真实运维依赖）；不声称审计归档本身已执行；本验收与回填均未触碰 WORM/离线/S3/provider/Docker/生产数据；`production_ready=false` 不变。证据 `docs/evidence/m14-54-audit-archive-scheduler-production/README.md`（README 为唯一入库证据文件），同步更新 CHANGELOG（M14-54 条目）、PROJECT_STATUS 顶部任务结构（M14-53 降级为前一任务）与 `tools/ops/README.md`（M14-53 章节追加生产验收段）。

### M14-53 状态更新

- M14-53 交付审计归档调度面 readiness 管理器（开发切片，零真实 schtasks 读/写、零生产触碰、未运行真实 readiness/归档、未接触 WORM/离线/S3/provider/Docker；分支 `ops/m14-53-audit-archive-scheduling` 基于 `main@92c8abc`（PR #135 merge），本 Claude 开发回合独占 worktree 单 local commit 不 push，remote 发布/CI/合并由 Codex 负责）：新增 `tools/ops/audit_archive_task.py`（Windows Task Scheduler readiness 管理器，单文件纯标准库）、`tools/ops/run_audit_archive_readiness_silent.vbs`（隐藏调度 wrapper）与 `services/api/tests/test_audit_archive_task.py`（53 项聚焦契约测试，全部经注入 FakeSchtasks）。**只管理调度 readiness，不实现/不执行审计归档本身**：管理隐藏每日计划任务 `AIOS-Audit-Archive-Readiness`（URI `urn:aios:m14-53:audit-archive-readiness` + Description 精确归属标记；TimeTrigger 重复间隔 `P1D` 无限期；`Hidden=true`、`InteractiveToken`/`LeastPrivilege`、`IgnoreNew`、`StartWhenAvailable=true`、`ExecutionTimeLimit=PT30M`、电池不禁启不停；Action `wscript.exe //B //Nologo "<repo>\tools\ops\run_audit_archive_readiness_silent.vbs"`、cwd=仓库根），把 M14-51 就绪 CLI 经 VBS 挂到每日触发，恒用 repo venv Python + canonical gitignored state/policy/output、不传 `--now`。纪律：结构性白名单门仅放行四形态 schtasks 命令（`/Run`/`/Change`/`/End`/带 `/F` 的 `/Create` 等一律执行前拒绝）；plan/status/generate 恒只读门=零调度器改动；install/uninstall 各需 `--confirm "EXECUTE AUDIT ARCHIVE READINESS SCHEDULER CHANGE"` 一字不差否则零调用；绝不覆盖同名任务；uninstall 仅删精确拥有任务（五态 installed/missing/foreign/malformed/unknown）；exact-owned 校验含 URI 归一化条件认可 + 全字段逐项精确 + 结构收紧（Task 根元素精确、恰好一个 Exec/TimeTrigger/Principal）；XML 生成/导出/临时件均为 UTF-16 with BOM 字节且落盘回读复核；解析前拒 DOCTYPE/ENTITY；零 env/零网络/零 `--python` 覆盖。监督者（Codex）四项修正全部落实：① VBS canonical 工件目录逐级创建（`.verify` → `.verify\artifacts` → 叶子；专用退出码 5 + 专项测试）；② 测试文件去除 Windows 绝对路径字面量；③ exact-owned 结构收紧 + 专项 malformed 测试；④ 文档补齐并重跑全部验证；⑤ 真实 supervisor cscript 干净仓库语法探针修正（VBS 全 ASCII 重写 + `artifactsDir` 恰三级 stepwise `BuildPath`，新增 `isascii()` 与精确构建契约）。验证（canonical venv）：聚焦 **53 passed**、scheduler+readiness 联跑 **78 passed**（零回归）、`ruff check services/api tools/ops/audit_archive_task.py` 全过、双文件 `py_compile` 通过、`git diff --check` 干净。诚实边界：开发全程零真实调度器交互（全部 Fake 注入）、零安装/零卸载/零注册，实际注册 supervisor-only；`production_ready=false` 不变。证据 `docs/evidence/m14-53-audit-archive-scheduling/README.md`，同步更新 `tools/ops/README.md`（标题行 + 新工具章节）、CHANGELOG（M14-53 长条目）与 PROJECT_STATUS 顶部任务结构（M14-52 降级为前一任务）。

### M14-52 状态更新

- M14-52 只做 docs-only 回填（上下文损坏恢复回合），零设备运行、零生产触碰、零代码改动；分支 `docs/m14-52-mobile-harmony-evidence-backfill` 基于 `main@fba3bb1`（PR #134 merge），单 local commit 不 push。两组验证证据入库：**Harmony Stage C 模拟器终验**（验证 worktree detached `main@b9e8cc8`，源 gitignored `.verify/m14-50-harmony-emulator-stage-c/`）（本机证据，不入库）六项 phase 全 PASS——真实 UI 保存 `http://10.0.2.2:8765/`、五 pane（Home/Study/Search/Voice/Governance）对 task-owned mock 正向渲染、受控 mock 故障→应用内「重试」恢复（三篇论文 ≤10 s 恢复、无 App 重启）、hilog `cppcrash`/`jscrash`/`appfreeze`/`FaultLog` 全 0、卸载证明 + mock 树三 PID 清理且 `:8765` 监听归零、模拟器保持运行；PID 30005 全程稳定；HAP 188,984 bytes、SHA-256 `9d1b9609…34acb`（未签名）。**Android current-main 真机第二次物理冒烟**（源 gitignored `.verify/android-smoke-20260918-main-d613667/`）（本机证据，不入库）12:22:43–12:25:01 GMT+8：serial `EYFBB22923201473`、18/18 阶段、mock 契约 19/0/19、logcat 阻塞计数全 0（`androidruntime_crash_count=49` 为工具噪音）、`adb reverse --list` 空、App 保留；APK 11,454,463 bytes、SHA-256 `da54763f…c570`（与首次冒烟同哈希不同执行，summary 哈希/logcat 行数/duration/执行窗口四项区分事实在档）。回填前独立复核：Android 源 20 文件 / 1,885,407 bytes 逐文件 SHA-256 + 确定性聚合清单 SHA-256 `a7a35fcd…e393`、summary.json 3,455 bytes / `"passed"` 恰 18 处；`b9e8cc8..fba3bb1` 10 提交对移动端路径区间 diff 为空。诚实边界：Harmony mock-only 未签名模拟器路径（无 AGC/签名/真机）、Android USB 真机 loopback mock 口径——不证明真实 provider / 生产 API / 长稳；`production_ready=false` 不变。证据：`docs/evidence/m14-50-harmony-emulator-stage-c/README.md` 与 `docs/evidence/m14-50-android-current-main-physical-smoke/README.md`（README 为唯一入库证据文件）。

### M14-51 状态更新

- M14-51 交付审计归档就绪报告 CLI（开发切片，零生产触碰、零调度器读改、零 WORM/离线访问；分支 `ops/m14-51-audit-readiness-input` 基于 `main@965eb91`，单 local commit 不 push）：`tools/ops/audit_archive_readiness.py` 是 M14-50 已合并纯评估器 `audit_archive_scheduler.evaluate_readiness`（PR #132）的薄 CLI 封装（评估语义零新增零改动），补上「就绪评估只有库入口、无文件输入/报告输出命令」的可执行缺口。**local-only**：读两个本地 schema-v1 文档（fail-closed 只读——仅普通文件、1 MiB 上限读前后双检、严格 UTF-8 + 严格 JSON 拒重复键/`NaN`/非 object、输入绝不变异），就 `--now`（tz-aware ISO 8601，缺省当前 UTC）逐任务确定性分类，原子写 canonical 报告 + `<output>.sha256` sidecar（temp + `os.replace` 原子替换；输出、sidecar 及其 tmp 中间路径绝不覆盖任一输入；绝不创建目录；报告只记 role + basename + 字节数 + SHA-256，绝不记绝对本地路径）。退出码 `0` 成功生成报告（含 `due`/`overdue`/`blocked`）/ `2` 一切拒绝；零网络、零 env、零子进程、零 DB/S3（源码契约测试锁定）；FS 与时钟全注入。验证：聚焦 **44 passed**（FakeFS + `tmp_path` 双轨）、scheduler+readiness 联跑 **78 passed**、worm 邻居回归 **270 passed**、`ruff check services/api` 全过、`py_compile` 通过、`git diff --check` 干净、staged secret 扫描 0 命中。诚实边界：全部验证为合成文档 + 临时文件，未跑真实调度链路/真实锚链状态；不自动发现证据、不集成 Windows Task Scheduler、不接触 WORM/离线存储、不执行生产、不访问任何 provider；`production_ready=false` 不变。证据：`docs/evidence/m14-51-audit-readiness-input/README.md`（README 为唯一入库证据文件，原始验证不留产物）。

### M14-50 状态更新

- M14-50 Stage B（Harmony 模拟器交互验证）同样只做 docs-only 回填，零设备运行、零生产触碰、零代码改动；它把 supervisor 于 2026-09-18 11:54–12:01（GMT+8）在同一验证 worktree（detached `main@b9e8cc8`，起始 clean）完成的 Stage B 判定 **PASS** 转为可审计仓库证据：预构建未签名 HAP（188,984 bytes、SHA-256 `9d1b9609…34acb`，与 Stage A 冒烟同一产物）普通 `hdc install -r` 即成功（无签名、无绕行）；全程唯一目标 `127.0.0.1:5555`；PID 3198 单进程稳定无重启；六个 tab 经 `uinput -T -c` 真实点击、7 份 dumpLayout 哈希互异；治理「重试」触发全新 `GET /api/v1/version`（hilog 中 URL 以 netstack CHR 脱敏骨架呈现、明文 0 次出现，掩码逐位还原 + 时间戳/PID/GET 方法互证）；`127.0.0.1:8000` 在模拟器内解析到模拟器自身 → 全程预期 `2300007` 连接拒绝（只读失败态，未改 API base URL）；cppcrash/jscrash/appfreeze/FaultLog 全 0；卸载后 `bm dump` 与安装前逐字节相同（bundle 不存在验证）；模拟器保持运行。回填基线 `main@d613667`（PR #131 merge）；`b9e8cc8..d613667` 6 提交全为 docs + 归档调度器，对 `apps/harmony`/`tools/harmony_release` 区间 diff 为空。回填前独立复核：HAP certutil 重哈希一致；源证据 44 文件 / 4,190,967 bytes 逐文件 SHA-256 全锚定 + 聚合清单 SHA-256 `3ff6f7b5…9f09` 重derive 一致。诚实边界：无成功 API 数据渲染、无动画验证、无深层流程、无签名/AGC/Harmony 真机；`production_ready=false` 不变。证据：`docs/evidence/m14-50-harmony-emulator-stage-b/README.md`（原始转储/截屏/日志 gitignored 不入库，README 为唯一入库证据文件）。

- M14-50 只做 docs-only 回填，零设备运行、零生产触碰、零代码改动；它把 supervisor 于 2026-09-18 在两个独立验证 worktree（均 detached `main@b9e8cc8ec7a5e158f1e99468b60b24a27a648c19`，PR #129 merge）完成的移动端 current-main 双冒烟转为可审计仓库证据：Harmony 模拟器冒烟（HAP 188,984 bytes、SHA-256 `9d1b9609…34acb`、未签名；device smoke 6/6、cppcrash/jscrash/appfreeze/FaultLog 全 0、卸载后 bundle 不存在、模拟器保持运行；layout 与 M13-16 语义对比结构一致、仅时钟变化）与 Android USB 真机冒烟（Huawei MGA-AL00 serial `EYFBB22923201473`；APK 11,454,463 bytes、SHA-256 `da54763f…c570`；18/18 阶段、mock 契约 19 expected/0 unexpected/19 total、FATAL/ANR/本包 crash 全 0、`adb reverse --list` 空、App 保留）。回填基线 `main@15580f2`（PR #130 merge）；`b9e8cc8..15580f2` 为 docs-only（对 `apps/harmony`/`apps/android`/`tools/harmony_release` 区间 diff 为空），移动端源码与验证基线一致。回填前独立复核：HAP/APK 哈希与字节数实测一致，Harmony 清单 11/11、Android 清单 19/19 逐条重验全 OK。诚实边界：不声称 Harmony 签名/真机、真实 provider、生产就绪或 Android 真实 provider；单次冒烟 ≠ 长稳；`production_ready=false` 不变。证据：`docs/evidence/m14-50-current-main-mobile-smoke/README.md`（原始报告/截图/日志 gitignored 不入库，README 为唯一入库证据文件）。

### M14-49 状态更新

- M14-49 只做 docs-only 回填，零生产触碰、零工具重跑、零 G: 访问；它把 supervisor 已于 2026-09-18T02:51:22Z–02:52:06Z（UTC）完成的真实审计锚点 WORM 离线第二副本执行（源证据为主仓 gitignored `.verify/artifacts/m14-49-audit-worm-offline-copy/` 三份报告与 `.verify/m14-49-audit-worm-offline-execution/raw/`（本机证据，不入库） 原始快照）转为可审计仓库证据。工具 `tools/ops/audit_worm_offline_copy.py` 已随 **PR #129** 合并 main（merge commit `b9e8cc8ec7a5e158f1e99468b60b24a27a648c19`、feature commit `2461306`），执行基点即 `main@b9e8cc8`。三步闭环：preflight **pass**/problems=[]/existing absent → copy **pass**/problems=[]/`offline_verified=true`/`created=true` → verify **pass**/problems=[]/`offline_verified=true`/existing matching。离线根 `G:\AI-LearningOS-Audit-Offline\worm-root-v1`（根 marker `AIOS-OFFLINE-COPY-ROOT.marker`，SHA-256 `0fabda6d…15fa`，内容 + 单个尾随 `0A` 字节经 hexdump 证实）；布局 `audit-anchor/d2bfd877…73aa/` 下三文件哈希与源逐字节一致：`audit-anchor.jsonl` `d2bfd877…73aa`、`verify-report.json`（工具产物，不入库） `ff2494a8…cddd`、`manifest.json`（工具产物，不入库） `fc8886237ea7fb0045aba37bf177cf51167f419937b57e3fdab9d8139cf105f7`。原始快照 MANIFEST.txt 经独立核验：16 条目、0 哈希失配（MANIFEST 自身 SHA-256 `dca39fa2…be83`），secret 扫描通过。诚实边界：磁盘拓扑实证 G: 为**独立物理 Disk 1**（NVMe UNIS SSD S3 1TB，Healthy，Fixed NTFS）而 D:/E: 同属 Disk 0、F: 为 Ventoy 可移动介质（health warning，未用于本副本）——本副本是**独立物理磁盘上的、仓库之外的在线（online）第二副本**，不是真正断开（disconnected）/可移动轮换/离站（offsite）介质，不满足严格 3-2-1 口径的「1 份离线/离站」；单次复制 + 单次核验 ≠ 长期介质健康保障；真正离线/离站副本、定期审计锚定与归档调度（当前锚链仅 sequence 0 一条锚）、provider 冒烟、release-readiness/cutover 审批、长稳剩余面、AGC 签名发布链仍开放，`production_ready=false` 不变。证据：`docs/evidence/m14-49-audit-worm-offline-execution/README.md`（原始快照与报告本体 gitignored 不入库，README 为唯一入库证据文件）。

### M14-48 状态更新

- M14-48 只做 docs-only 回填，零代码改动、零设备操作、零生产触碰；它把 2026-09-17T23:51Z–23:56Z（UTC）完成的 Android USB 真机回归验证（验证-only，源证据为另一验证 worktree gitignored `.verify/m14-48-android-physical-regression/`）（本机证据，不入库）转为可审计仓库证据。回填分支基于 `main@1b35145`（PR #125 merge），验证基点 `main@c817ade`（验证分支头 = 基线、零新 commit），两基点间仅 docs 变更、Android 代码面一致——`gradlew.bat assembleDebug` exit 0，APK 11,454,463 bytes、SHA-256 `da54763fd63454aaa80f3d00dac1f1bffeec6d534070cd1d9a34bbb89687c570`，与 M13-04 归档 APK 逐字节一致（构建可复现）。设备：Huawei MGA-AL00（Android 10，720x1600，USB serial `EYFBB22923201473`）。r1 `--port 8000` 失败安全：宿主回环 8000 被用户进程占用（`WinError 10013`，按边界未停止该进程）→ exit 1、证据保留，bind 失败发生于 server 构造期，wait-device / adb reverse / install 均未执行——零设备副作用、无需清理；换 `--port 8100` 后 r2 通过：`overall_status=passed`（142.5s）、18/18 stage 全 passed、mock 契约 19 expected / 0 unexpected / 19 total（与 M13-04 r3 请求形态一致、零写方法）、logcat FATAL 0 / ANR 0（词边界）/ 本包 crash 0——`androidruntime_crash_count=52` 为含 "AndroidRuntime" 行的 uiautomator 工具进程 D 级诊断计数、非 App 崩溃，与 M13-04 已归档口径一致；收尾 `adb reverse --list` 为空、`pm clear` 已执行、App 保留设备。最终判定 PASS（8/8 判定维度，#6 error/recovery 附条件——直接验证的仅环境层：r1 端口冲突失败安全 + 换端口恢复，App 内异常分支未触发、仅由 M13-04 历史证据与单测基线间接覆盖）。诚实边界：本验证仅为 **USB 真机 loopback mock 回归口径**——mock 只绑宿主 `127.0.0.1` + `adb reverse` 通道，不构成真实 provider / 生产 API / 生产 DB / 云语音检索 LLM 的通过证明；真机 USB 有掉线史（M13-04 r1），本轮 r2 未发生；单次验证 ≠ 长期稳定，`production_ready=false` 不变。证据：`docs/evidence/m14-48-android-physical-regression/README.md`（截图、XML dump、原始日志与 mock 日志不入 git，README 为唯一入库文件）。

### M14-47 状态更新

- M14-47 只做 docs-only 回填，零生产触碰；它收口 M14-46 记录的「生产 web 容器未经浏览器验收」诚实边界，把 supervisor 已于 2026-09-18 04:56–05:02（+08:00）完成的生产 web 容器只读浏览器验收（源证据 `.verify/m14-47-production-web-container-acceptance/`（本机证据，不入库），4 截图 + ACCEPTANCE-REPORT.md + MANIFEST.txt，全部 5 文件 SHA-256 回填前逐文件复核一致）转为可审计仓库证据。验收对象为已在运行的 web 容器 `aios-m14-03-production-rehearsal-web-1`（ID `5be2e19db2e7…94e3`，与 M14-46 时点同 ID；image `aios/web:m14-05-security`，Docker image `sha256:793060d…`，healthy）——未重建、未重启、未重配置。结果：HTTP `GET /` 200（17759 bytes）、`GET /login` 200（16170 bytes）；API 健康端点 `http://127.0.0.1:8000/health` 200（是 `/health`，不是 `/api/v1/health`）；真实 Chromium 桌面 `/`/`/login` 完整渲染且 pageerror 双 0；匿名 `GET /api/v1/auth/me` 两次 401（预期，无会话）；单次冷加载 404 资源消息未复现、不计入判定；mobile 390×844 双页均 200、渲染、pageerror 0、无水平溢出。诚实边界：仅覆盖 desktop+390px 匿名 `/`/`/login` 直接渲染——不含认证后流程/其他移动宽度/跨浏览器/真实用户负载；web 有意绑定 loopback `127.0.0.1:3011`，`192.168.8.3` 是 LiveKit media 绑定而非 web 绑定，LAN-public web endpoint 未开放未验收；不隐含任何 provider smoke pass；WORM 离线第二副本/定期归档/长稳就绪开放；休眠并行 compose 项目未删除；LAN IP 静态假设；release/cutover 未批；单次只读验收 ≠ 长期稳定，`production_ready=false` 不变。证据：`docs/evidence/m14-47-production-web-container-acceptance/README.md`（原始证据 gitignored 不入库，MANIFEST.txt 全量 SHA-256 锚定）。

### M14-46 状态更新

- M14-46 只做 docs-only 回填，零生产触碰；它收口 M14-45 记录的「postgres/redis label drift 未解决」诚实边界。根因：生产 postgres/redis 容器的 config-file/working-dir 不可变 compose 标签指向已删除 m14-06 worktree 的 infra 路径——但无行为/配置漂移（变更前 `up -d --dry-run` 六容器零 Recreate，config hash 与主仓 compose 对齐；区别于 M14-45 的 livekit bind-mount 实失效）。调和（2026-09-18 04:45–04:46 +08:00 两次连续受控操作，先 postgres 后 redis）：变更前 PostgreSQL 自定义备份 70861 bytes / SHA-256 `8E4F27EA…`；主仓 compose 受控最小范围重建 `-p aios-m14-03-production-rehearsal -f infra/docker-compose.yml --env-file infra/env.production-recovery --profile local up -d --no-build --no-deps --force-recreate`（不加 `--renew-anon-volumes`）→ postgres `d17d5a93a079…`→`f928410e404e…`（04:46:07 healthy）、redis `89f3ed0fd02a…`→`6006a4c551e1…`（04:46:38 healthy），标签均改指主仓；postgres 命名卷与 redis 匿名卷 `2d88095b8c2e…` 前后同 ID（数据保留）；api/web/minio/livekit 容器 ID 逐一不变；六容器终态 healthy、最终 dry-run 零 Recreate、compose ls 仅主仓 compose 在列。应用面回归：API /health 200 前后一致、unknown-user login probe 预期 401、临时表事务 create/insert/select/rollback 全过（ROLLBACK 不留数据）、redis PING→PONG、livekit LAN IP `192.168.8.3` 13 条端口拓扑不变。诚实边界：休眠并行 compose 项目未删除；不隐含任何 provider smoke pass；生产 web 容器未经浏览器验收；WORM 离线第二副本/定期归档/长稳就绪开放；LAN IP 静态假设；release/cutover 未批；`production_ready=false` 不变。证据：`docs/evidence/m14-46-compose-label-reconcile/README.md`（原始证据 gitignored 不入库，26 文件 MANIFEST SHA-256 `501edd6b…` 锚定）。

### M14-45 状态更新

- M14-45 只做 docs-only 回填，零生产触碰；它把 supervisor 已于 2026-09-18 完成的 LiveKit 主仓库受控恢复（源证据树 `.verify/m14-44-livekit-main-recovery/`）（本机证据，不入库）转为可审计仓库证据。根因：旧 livekit 容器 `49935f127ca0…` bind-mount 指向已删除的 M14-38 worktree YAML 路径（源路径变目录）→ OCI runtime "not a directory" ExitCode 127、7880/7881 无监听（API /health 200，其余面正常）。恢复（2026-09-18 04:25:09–04:25:10 +08:00 单次受控操作）：主仓库 compose 受控最小范围重建 `-p aios-m14-03-production-rehearsal -f infra/docker-compose.yml --env-file infra/env.production-recovery --profile local up -d --no-deps --force-recreate livekit` → 新容器 `4aa604546c80…` healthy、挂载改指主仓库 regular file、LAN IP `192.168.8.3` 上 TCP 7880/7881 + UDP 7882-7892 全 13 条发布（docker port + netstat 双确认），api/web/postgres/redis/minio 容器 ID 逐一不变。真实浏览器 default 模式验收 verdict=passed 13/13（token/connect/data/mic/cleanup、DOM 无 JWT、console 零错误、`ws://192.168.8.3:7880`）。诚实边界：生产 web 容器未重建未直接测试；LAN IP 静态、DHCP 变更仍是风险；postgres/redis label drift（指向已删除 m14-06 worktree 的 compose config-file/working-dir 标签）未解决；不隐含任何 provider smoke pass；单次恢复 + 单次验收 ≠ 长期稳定，`production_ready=false` 不变。证据：`docs/evidence/m14-45-livekit-main-recovery/README.md`（原始证据 gitignored 不入库，15 文件 SHA-256 锚定）。

### M14-44 状态更新

- M14-44 只做 docs-only 回填，零生产触碰；它收口 M14-43 旧清单中的「真实 WORM 归档执行」事实。supervisor 已于 2026-09-17 在真实 MinIO Object Lock 桶 `aios-audit-worm` 完成 `preflight -> archive -> verify`：源锚 `.verify/artifacts/m14-42-audit-chain-anchor/audit-anchor.jsonl` 为 354 bytes、SHA-256 `d2bfd877aa94632e6f68932a4d4bef8d963a6eb61aca12de6429c5fb7873aa4e`；对象 key `audit-anchor/<sha256>/audit-anchor.jsonl`、version `dc704b8d-6ebd-4acb-adb2-2135f89bb703`、`COMPLIANCE` 保留至 `2036-09-17T19:10:00Z`；三步均 pass，archive 与 verify 的 `worm_verified=true`，verify `problems=[]`。业务桶 `aios-objects` 未修改。Windows 工作区 tracked 锚文件因 CRLF 显示 355 bytes / 另一 SHA-256；Git blob 与 `.verify` 源文件仍为 354 bytes / `d2bf…73aa`，与 WORM 对象一致，不是对象漂移。离线第二副本、定期归档调度、provider smoke、release/cutover 审批、长稳剩余面与 AGC 签名链仍开放，`production_ready=false` 不变。证据：`docs/evidence/m14-44-audit-worm-execution/README.md`。

- [x] M14-01 本地真实语音部署第一切片（`feadd75` + `6089eaa` + `0503213` + `66eb080`，已随 **aef48f6**「feat(ops): production resilience recovery」汇总合并 main——local FunASR/CosyVoice adapter + 可复现 bootstrap，主 API 不嵌模型 SDK；详见 PROJECT_STATUS M14-01/02 条目）
- [x] M14-02 部署验收轮（本机真实部署 + compose 容器内端到端冒烟全过；单机口径，`production_ready=false` 不变——边界详见 PROJECT_STATUS M14-01/02 条目）
- [x] M14-03 确定性离线 wetext 缓存零网络复用（`78ce29e`，随 aef48f6 合并 main——wetext snapshot_download 绑定 `local_files_only=True` + gitignored artifacts 缓存预热；提交信息记录实测：第二次复用重启零文件下载且零 ModelScope HTTP 请求）
- [x] M14-04 voice_service_control 受控生命周期 + fail-closed 二轮（`a2b542c` + `6319eb0`，随 aef48f6 合并 main——manifest 即事实源、start 幂等、stop 绝不误杀（无 pkill/killall/按端口杀）；二轮三关 fail-closed：回环健康探测零代理 / 端口不符拒绝 / 仓库外 service-dir 拒绝）
- [x] M14-05 Next 16.3.4 安全升级（`5e47fd2` 原实现于 `fix/m14-05-web-next-security`，2026-09-11 rebase 至 `main@cae7aa0` 后以 head `539dbe1` 提交 **PR #76** 合并 main（merge commit `ebbb700`，本地 git 可验证）——清 next@15.5.24 内嵌 postcss 生产审计 1 moderate + 1 high（GHSA-qx2v-qp2m-jg93 等），升级后生产 audit 0 漏洞；生产 web 面已由 **M14-10** 升级至 `aios/web:m14-05-security`（运行时 Next.js 16.3.4，单机生产栈口径）；详见 PROJECT_STATUS M14-05/M14-10 条目）
- [x] M14-06 生产恢复编排 + `restart: unless-stopped` + Windows 登录自愈任务（R1–R2.1 随 aef48f6；R3 真实 Task Scheduler 回环适配随 **PR #78** merge `5bd3db7`；**2026-09-11 本机生产栈自愈验收通过**——`Start-ScheduledTask` 触发 13:03:39→13:03:47 Ready、LastTaskResult=0、pin 5/5、up 幂等 no-op、6/6 healthy、引擎未触碰、四端点 200、status=installed；详见 PROJECT_STATUS M14-06 条目与 `docs/evidence/m14-06-production-resilience/`）
- [x] M14-07 schtasks XML 字节编码回环修复（**PR #79** merge `832e5eb`，feature commit `556b35c`——`run_raw` 字节面四形态严格解码（UTF-16LE 无 BOM / LE BOM / BE BOM / UTF-8 `<?xml` 起始）；PR CI run `34564346333` 为外部基础设施/billing 形态失败（约 5 秒、5 job、0 step），非代码回归）
- [x] M14-09 Web 镜像 tag 独立发布/回滚锚点（分支 `fix/m14-09-web-image-tag` 基于 `main@539dbe1`，已随 **PR #81** 合并 main（feature `321fb50`、merge `433d018`，本地 git 可验证）——compose web 镜像改读独立 `AIOS_WEB_IMAGE_TAG`（默认 local，不跟随 `AIOS_IMAGE_TAG`）；recovery pin 扩六键（新增 `AIOS_WEB_IMAGE_TAG`，web 容器镜像独立在线事实）；`build_release_candidate.sh` 同 tag 显式双变量；该切片**不改变当时生产容器，只解锁后续 Web-only 升级**——合并后真实 env 补 `AIOS_WEB_IMAGE_TAG` 键与首次 Web-only 升级演练已由 **M14-10** 完成；详见 `docs/evidence/m14-09-web-image-tag/` 与 `docs/evidence/m14-10-production-web-upgrade/`）
- [x] M14-10 生产 Web-only 升级（M14-05 安全镜像上产）+ 状态回填（✅ 2026-09-11——生产 env 补 `AIOS_WEB_IMAGE_TAG=m14-05-security`（`AIOS_IMAGE_TAG=m14-03-prod-rehearsal` 不变，supervisor 先仓库外备份 gitignored 真实 env，仅此一次非密钥键变更），canonical compose `up -d --no-build --no-deps web` 只重建 web：旧容器 `3a9a271f…`（m14-03-prod-rehearsal）→ 新容器 `5be2e19d…`（`aios/web:m14-05-security`，healthy，运行时自报 Next.js 16.3.4，预检容器 / 与 /login 双 200）；api/数据面/语音引擎零触碰——api 容器 ID/启动时间部署后与恢复触发后两次核对不变，FunASR/CosyVoice unmanaged-running healthy（owner PID 1183/2061 不变，两次恢复均 leave/untouched，未重启）；升级后 Web `/` 与 `/login`、API/FunASR/CosyVoice `/health` 全 200、compose 6/6 healthy；恢复 dry-run 与真实 `Start-ScheduledTask`（2026-09-11 17:09:55 本地，Ready、LastTaskResult=0）双绿（六键 pin 6/6、`up` 幂等 no-op、语音 untouched）；PR #81 CI run `34582538887` 五 job 全败 `step_count=0` 为已知外部 GitHub Actions/billing 形态失败（非代码回归，CI 未运行不隐藏）；回滚锚点=`AIOS_WEB_IMAGE_TAG` 改回 `m14-03-prod-rehearsal` 重跑同命令；单机生产栈口径，`production_ready=false` 不变；证据 `docs/evidence/m14-10-production-web-upgrade/`）
- [x] M14-11 生产 soak/并发彩排 harness + 有界只读生产 soak 执行（✅ 2026-09-11——交付分支 `feat/m14-11-production-soak` 基于 `main@3634d90`，开发回合交付 harness + 61 项契约测试（开发回合零生产流量），随 **PR #83** 合并 main（merge `14d7e2f`、feature `bc3b5ce`，本地 git 可验证）；supervisor 于获准窗口执行三轮有界只读 soak **全部零失败**：120/300/2000 请求（concurrency 2/4/4），p99 12.929–13.362ms，吞吐 18.462–36.644 rps，零 `completed_after_deadline`，每目标全 200（40/40/40、100/100/100、667/668/665）；前后基线逐项一致（compose 6/6 healthy、五端点 200、api/web 容器 ID 与 started 不变、voice PID 1183/2061 不变、**零恢复任务触发**）、语音面零负载；PR CI run `34612290177` 与合并后 main CI run `34612382356` 均为已知外部 0-step 形态失败（5 job 全败 `step_count=0`，非代码回归，CI 未运行不隐藏）。`tools/ops/soak_rehearsal.py`：默认 plan 零网络；execute 五要素门禁（旗标 + 精确确认短语 `EXECUTE READ-ONLY LOOPBACK SOAK` + duration≤120s + concurrency≤8 + 总请求≤2000，超顶 fail-closed 零请求）；固定目标画像（Web 3011 `/`+`/login`、API 8000 `/health`；`--include-voice` 才加 8010/8011 低频 GET `/health`）；GET-only/unauthenticated/仅字面 loopback IP/`http.client` 直连零代理面；报告落 gitignored `.verify/artifacts/m14-11-production-soak/` 绝不入库（仅文件名+指标入档）。**仅闭环「有界本地彩排 soak」证据——>60s 长稳、真实客户端负载形态、跨机等仍属未决；`production_ready=false` 不变**；结果回填分支 `docs/m14-11-production-soak-results`；详见 PROJECT_STATUS M14-11 条目与 `docs/evidence/m14-11-production-soak/`）
- [x] M14-12 生产监控/告警 readiness 开发切片 + 生产监控执行结果回填（只读采集 + 阈值判定 + 证据报告，✅ 2026-09-11 工具交付与首次真实只读生产监控 + 2026-09-12 supervisor 评审 R1 修正与结果回填——分支 `feat/m14-12-production-monitoring-readiness` 基于 `main@2a33ac5`，本 Claude 开发回合仅做本地 commit（交付 + R1 追加 commit），supervisor 审查与 remote 发布在其后进行；已随 **PR #85** 合并 main（merged_at **2026-09-11T17:34:05Z**，merge `52980c637f4e39fec196a6563dbab1875faa6a8f`、feature head `80e599d07fb448766d97a105c99d83275a50784a`，本地 git 可验证；远端 feature 分支已删除）；PR CI run `34627846208` 与合并后 main push CI run `34628419347` 均全部 5 job（Web/API/Docker/Android/Release tools）SUCCESS——与 PR #78–#83 多轮外部 0-step 形态失败不同，本轮 CI 真实运行且全绿；结果回填分支 `docs/m14-12-production-monitoring-results`（基于 main@52980c6，docs-only，本 Claude 回合仅做本地 commit）。`tools/ops/production_monitor.py`：默认 plan 零 subprocess/零网络/零生产读取；execute 需旗标 + 精确确认短语 `EXECUTE READ-ONLY PRODUCTION MONITORING` + 全部阈值在硬顶内（R1 起非有限浮点 nan/inf/-inf 拒绝 + `--project` 严格白名单——ASCII 字母数字开头、仅字母数字/连字符/下划线、≤64，被拒值不回显），缺一即 EXIT 2 零采集；只读采集面固定画像（compose project `aios-m14-03-production-rehearsal`：compose ps + 六容器 inspect 五事实 + 五默认端点 GET（3011 `/`+`/login`、8000/8010/8011 `/health`）+ `docker logs --tail` 安全错误摘要——只记计数/级别/类别，原文绝不持久化）；一切 docker 命令经只读白名单门（仅 compose ps / inspect --format / logs --tail，mutation/交互形态在任何执行前拒绝）；loopback/GET-only/`http.client` 直连零代理面与 M14-11 同款；部分失败 `partial=true` + 缺失≠healthy → `overall_status=incomplete`；阈值含边界（compose 6/6、五端点 200、容器 health、RestartCount、日志错误、延迟 warn/critical），warn 恒可见；schema v1 JSON+MD 原子写（拒 symlink/越界 stem）默认落 gitignored `.verify/artifacts/m14-12-production-monitoring/`（`--artifact-dir` 自定义路径为操作者显式自选覆盖，位置与 gitignore 状态由操作者负责）；189 项契约测试（含 R1 修正回归）+ 邻居回归 soak 61/recovery 45/startup 66 全绿。**生产监控执行结果（supervisor 获准窗口，2026-09-11T17:39:20Z–17:39:21Z，给定事实如实回填；原始报告 gitignored `monitor-20260911-173920.json`（14185B）/`.md`（3330B）不入库）**：compose 六服务全部 running healthy 且 restart_count 全 0、五端点 GET 全 200（延迟 ms 7.088/12.909/12.388/24.444/27.641）、逐容器日志 error_total 全 0、`partial=false`、ok=34/warn=0/critical=0、`overall_status=ok`、`monitoring_ready=true`——**单次只读快照全绿 ≠ production_ready；`production_ready=false` 不变**（持续/定时采集与调度、外部告警接入、指标历史与留存、阈值随时间的标定、跨机监控仍未开放）；详见 PROJECT_STATUS M14-12 条目与 `docs/evidence/m14-12-production-monitoring/`）
- [x] M14-13 监控历史索引 + 有界留存 + 趋势摘要（✅ 2026-09-12 工具交付 + 合并 + 首次真实历史构建——分支 `feat/m14-13-monitor-history-retention` 基于 `main@d1d5019`，本 Claude 开发回合仅做本地 commit，supervisor 审查与 remote 发布在其后进行；已随 **PR #87** 合并 main（merged_at **2026-09-12T08:13:50Z**，merge `d2ffc49b2770891227b52aea0307fb969969c7e2`、feature head `b1201d6d041ae3ea492ee918d4572584a6c47b02`，本地 git 可验证；远端 feature 分支已删除）；PR CI run `34682507203` 与合并后 main push CI run `34682734884` 均全部 5 job（Web/API/Docker/Android/Release tools）SUCCESS；结果回填分支 `docs/m14-13-history-results`（基于 main@d2ffc49，docs-only）。`tools/ops/monitoring_history.py`（单文件纯标准库、零子进程/零网络/零墙钟）：只读发现 M14-12 `monitor-*.json` 工件（stem 严格白名单含日历合法性，被拒名不回显），严格 schema 校验（incomplete/partial/非有限延迟/时间戳与计数类型违规一律 fail-closed 输出零写入，与 canonical 工件真实 schema 逐字段对齐）；SHA-256 去重（同哈希保留确定性代表，同 (project, collected_at) 不同哈希 = 冲突拒绝）；(collected_at, stem) 确定性排序；保留最新 N（默认 500、硬顶 5000）+ 显式 omitted_older_count 与 oldest/newest 边界，**源工件永不改动/删除**；输出原子 `history.jsonl`（紧凑记录，绝无原始日志行/密钥）+ `history-summary.md`（工具产物，不入库；状态计数/availability/degraded、逐端点延迟 min/p50/p95/max、逐服务 restart/error 总计），**生成时间戳取自最新源样本——零墙钟、逐字节可复现**；symlink 全路径拒绝；一切 I/O 经 Store 注入。73 项契约测试 + 组合回归 262 passed（M14-12 套件零回归）。**首次真实历史构建（2026-09-12，回填回合从 canonical main `d2ffc49` 独立执行，连跑两遍逐字节相同）**：源 `monitor-20260911-173920.json`（工具产物，不入库；SHA-256 `740c031e…4a458`，运行前后不变）→ 恰 1 行 `overall_status=ok`/`partial=false`/`artifact_sha256` 哈希链匹配；`history.jsonl` SHA-256 `a71ff7e2…ac5ae0`、`history-summary.md`（工具产物，不入库） SHA-256 `80535c3a…1a7be`（均与 supervisor 期望值一致）；ok=34/warn=0/critical=0、六服务 healthy+restart 0、五端点全 200、日志 error 全 0；输出 gitignored 不入库。**工具交付并合并；首次真实构建已执行（单样本全绿）；`production_ready=false` 不变**；详见 PROJECT_STATUS M14-13 条目与 `docs/evidence/m14-13-monitoring-history/`；同分支追加 M14-13 CI R2 commit（MinIO 社区镜像停发致 Docker CI 拉取失败 → 本地自建 pin 源码镜像 `infra/minio/Dockerfile`：codeload 官方不可变 commit URL + builder/runtime digest pin + 零 apk add + 非 root + compose 切换 + BusyBox wget 就绪探测 `/minio/health/cluster` + 21 项静态契约测试，零容器操作、镜像首次构建留给 CI（已随 PR #87 的 CI docker job 完成首次真实构建并转绿），production_ready=false 不变，详见 `docs/evidence/m14-13-minio-selfbuild/`））
- [x] M14-14 持续/定时监控采集 + 历史管道 readiness（✅ 2026-09-13 工具交付，**已随 PR #89 合并 main**（merged_at 2026-09-12T17:28:55Z，merge commit `f6f0356`，feature head `23a0390`；PR CI run `34708110486` 与合并后 main CI run `34708350434` 均全部 5 job SUCCESS；合并 = 代码入库 + CI 绿，零注册/零真实执行边界仍成立）——分支 `feat/m14-14-monitoring-scheduler` 基于 `main@1da4410`（PR #88 merge）。`tools/ops/monitoring_pipeline.py`：默认 plan 完全惰性（Runner 零构造）；execute 需 `--execute` + 精确短语 `EXECUTE READ-ONLY MONITORING PIPELINE`（缺一/近似 EXIT 2 零构造零调用）；**固定命令白名单门**——仅 monitor（`--execute --confirm "EXECUTE READ-ONLY PRODUCTION MONITORING"`，与 monitor 短语逐字一致回归锁定）与 history（全默认）两精确形态，无 shell=True/无用户注入面/子进程输出绝不持久化；序列 monitor → history（history 仅在 monitor exit 0 后运行，失败如实保留不遮蔽）；有界超时（monitor 60–540s 默认 480s、history 10–120s 默认 45s，硬顶和 660s < PT12M 时限 < PT15M 间隔——调度器绝不先杀整任务）；fail-closed 重叠锁 `pipeline.lock`（O_CREAT|O_EXCL，零 stale-lock 清理）；schema v1 原子报告仅安全事实（无绝对本机路径/脱敏错误类别类名/产物名+SHA-256+字节数）。`tools/ops/monitoring_pipeline_task.py` + `run_monitoring_pipeline_silent.vbs`：固定身份 `AIOS-Monitoring-Pipeline`（与 M14-06 任务零冲突）+ PT15M 保守重复间隔 + IgnoreNew/Hidden/InteractiveToken/LeastPrivilege；plan/generate/status/install/uninstall，**install/uninstall 各需精确短语 `EXECUTE MONITORING SCHEDULER CHANGE`**，结构性 schtasks 白名单门（读路径零 mutation；mutation 仅两精确 create/delete 形态、create 绝不 /F、绝不覆盖同名、uninstall 仅 exact-owned）；**实际注册 supervisor-only——开发回合零安装零注册零真实管道执行**。契约测试 52+79 项（FakeRunner/FakeSchtasks/临时目录，含 monitor/history/startup-task 既有契约回归 pin、VBS 契约与 generate 产物 UTF-16 BOM 字节级回归——supervisor R2 修正：旧实现 UTF-8 字节配 UTF-16 声明致 System.Xml 拒载，修正后与声明及 install 临时字节一致；PR #89 CI R3 修正回归：create 白名单 /XML 后唯一 token 是值位置——POSIX tempfile 绝对路径（Linux CI 形态）放行，旗标形态（-F//F/x.xml/F/非 .xml/多余/错位 token）仍逐项拒绝）；邻居回归 history 74/monitor 189/startup-task 66 全 passed（合并 460）。**readiness ≠ 持续运行证明；TimeTrigger/Repetition 归一化待首注册实证；`production_ready=false` 不变**；详见 PROJECT_STATUS M14-14 条目与 `docs/evidence/m14-14-monitoring-pipeline/`）
- [x] M14-15 监控历史洞察/告警摘要第 1 切片（✅ 2026-09-13 工具交付，**已随 PR #90 合并 main**（merged_at 2026-09-12T18:10:07Z，merge commit `ce10060`，feature head `acdbbb5`；PR CI run `34710154644` 与合并后 main CI run `34710372281` 均全部 5 job SUCCESS；合并 = 代码入库 + CI 绿，仍不接外部告警）——分支 `feat/m14-15-monitoring-insights` 基于 `main@f6f0356`（PR #89 merge）。`tools/ops/monitoring_insights.py`：M14-13 `history.jsonl`（或 M14-12 monitor 工件目录——校验/去重/排序**委托 M14-13 已测函数**，schema 单一事实源）→ 安全 `insights.json`（工具产物，不入库） + `insights-summary.md`（默认 gitignored `.verify/artifacts/m14-15-monitoring-insights/`（本机证据，不入库），默认源位 `.verify/artifacts/m14-13-monitor-history-retention/`（本机证据，不入库） 为本切片指定新输入位、仓库现有工具尚无写入者）；洞察最小集：时间范围/样本数/时长、overall_status 计数、availability（计数+比率）、degraded/critical 事件列表（非 healthy 服务+非 200 端点明细，有界保最新、截断计数显式）、逐端点延迟 min/p50/p95/max（nearest-rank）+非 200 计数、逐服务 restart/日志 error/非 healthy 汇总、连续失败/恢复（当前连胜/最长 non-ok 连败/失败恢复转移/逐端点当前连败）、最近样本状态；fail-closed（行序乱序/重复/混档/超 5000/非有限延迟/部分失败形态一律拒绝且输出零写入）；默认 plan 完全惰性（零读取零写入零 Store 构造），execute 需 `--execute --confirm "EXECUTE READ-ONLY MONITORING INSIGHTS"` 一字不差；零子进程/零网络/零墙钟（两遍逐字节相同）；**stdout/输出绝无绝对本机路径/原始日志/密钥/生产容器 ID**。开发回合零生产执行、零 canonical `.verify` 触碰；验证 = 聚焦契约测试 **90 passed** + M14-13 回归 **164** + 监控全家族五套件 **484** + ruff/py_compile/`git diff --check` 全过 + 合成数据端到端演示（plan+execute 全默认、确定性）。**诚实边界：仅本地只读工件洞察，不接外部告警，不构成 production readiness——`production_ready=false` 不变**。详见 PROJECT_STATUS M14-15 条目与 `docs/evidence/m14-15-monitoring-insights/`）
- [x] M14-16 CosyVoice bootstrap 依赖解析降级回归修复（✅ 2026-09-13 契约修复，**已随 PR #91 合并 main**（merged_at 2026-09-12T18:28:09Z，merge commit `d6d0635`，feature head `f65251f`；PR CI run `34711072494` 与合并后 main CI run `34711281622` 均全部 5 job SUCCESS；证据 `docs/evidence/m14-16-cosyvoice-runtime-consistency/`）——分支 `fix/m14-16-cosyvoice-runtime-consistency` 基于 `main@ce10060`（PR #90 merge）。真实生产冷启动实证：最小运行时清单（`lightning==2.2.4` 官方 pin 链）按 PyPI 解析把 torch 降级到 2.3.1 而留下预装 torchaudio 2.11.0+cu128——cu128 轮 METADATA 不声明 torch 约束，**`pip check` 对该混合 ABI 报「No broken requirements found」不可信**，`import cosyvoice` 在 torchaudio `_extension` 崩 `undefined symbol: aoti_torch_abi_version`。`bootstrap_cosyvoice_wsl.sh` 修法：清单分支后从同一 cu128 index `--no-deps` 回写已验证三件套 pin（torch/torchaudio `2.11.0+cu128` + torchcodec `0.11.1+cu128`，已满足即 no-op，不 force-reinstall）+ 回写后、import 探针前新增运行期一致性探针（torch/torchaudio 基础版本一致 + 双 `+cu128` + torchcodec 可导入，fail-closed）；契约测试新增顺序锁定（初始安装 → 清单 → 回写 → 探针 → import/WAV）。验证 = 聚焦 `test_voice_local_scripts.py` **31 passed** + `test_voice_service_control.py` **64 passed** + ruff + `bash -n` + `git diff --check` 全过。**本切片只修复可复现 bootstrap 契约：生产 venv 修复与冷启动复验由 supervisor 合并后受控执行，`production_ready=false` 不变**。详见 PROJECT_STATUS M14-16 条目）
- [x] M14-17 CosyVoice bootstrap CUDA 闭包终局修复（✅ 2026-09-13 契约修复，**已随 PR #92 合并 main**（merged_at 2026-09-12T19:12:05Z，merge commit `5fbeb22`，feature head `74d3988`；PR CI run `34713163316` 与合并后 main CI run `34713465954` 均全部 5 job SUCCESS；证据 `docs/evidence/m14-17-cosyvoice-cuda-closure/`）——分支 `fix/m14-17-cosyvoice-cuda-closure` 基于 `main@d6d0635`（PR #91 merge）。生产实证（2026-09-13，**只读**取证生产 venv）：M14-16 的 `--no-deps` 终局回写只恢复三个主轮——torch/torchaudio/torchcodec 均已 cu128，但 `pip check` 报 nvidia-cudnn-cu12 8.9.2.26（torch metadata 需 `==9.19.0.56`）、nvidia-nccl-cu12 2.20.5（需 `==2.28.9`）、triton 2.3.1（需 `==3.6.0`），多数 CUDA runtime 仍是 12.1 系列（清单分支装 torch 2.3.1 时连带降级的闭包），`import torch` 失败缺 `libcudnn.so.9`；根因 = `--no-deps` 不恢复 torch metadata 声明的 Linux CUDA 依赖闭包。`bootstrap_cosyvoice_wsl.sh` 修法：终局改为**精确 pin 三件套 + 真实 METADATA 导出的闭包成员**（`cuda-toolkit[cublas,cudart,cufft,cufile,cupti,curand,cusolver,cusparse,nvjitlink,nvrtc,nvtx]==12.8.1` / `cuda-bindings>=12.9.4,<13` / `nvidia-cudnn-cu12==9.19.0.56` / `nvidia-nccl-cu12==2.28.9` / `nvidia-cusparselt-cu12==0.7.1` / `nvidia-nvshmem-cu12==3.4.5` / `triton==3.6.0`）的完整依赖解析（同一 cu128 index，无 `--no-deps`——精确 pin 防 PyPI 清单分支再降级，成员 pin 不满足即强制解析，可自愈存量破损态）+ `pip check` **附加门禁**（fail-closed 指向「CUDA closure 未恢复」；注释/测试明确它只是附加门禁——实证两盲区：混合 ABI 报 No broken requirements、extras 门控的 12.8 系列 runtime 错配不报，不能替代 import 探针）+ 一致性探针扩展 **18 项 CUDA closure 契约表**（== pin 精确相等 / extras 通配前缀 / cuda-bindings 范围，逐项点名差异）；契约测试改写顺序与内容锁定并新增闭包契约测试，探针已在生产 venv 只读实跑验证 fail-closed 点名（cudnn 8.9.2.26 != 9.19.0.56，先于 torch import 触发）。验证 = 聚焦 `test_voice_local_scripts.py` **32 passed** + `test_voice_service_control.py` 回归 + ruff + `bash -n` + `git diff --check` 全过（canonical venv 解释器仅执行，零 canonical 检出改动）。**本切片只修复可复现 bootstrap 契约：生产 venv 实际修复（重跑 bootstrap）与冷启动复验由 supervisor 合并后受控执行，`production_ready=false` 不变**。详见 PROJECT_STATUS M14-17 条目）
- [x] M14-18 CosyVoice 最小运行时 openai-whisper triton 元数据冲突修复（✅ 2026-09-13 契约修复，**已随 PR #93 合并 main**（merged_at 2026-09-12T21:53:44Z，merge commit `cc782b0`，feature head `2185bdc`；PR CI run `34721050144` 与合并后 main CI run `34721233549` 均全部 5 job SUCCESS；其后 PR #73 合并产生 main `42653b7`、merge-main CI run `34726676218` 亦 5/5 SUCCESS；证据 `docs/evidence/m14-18-cosyvoice-whisper-triton/`）——分支 `fix/m14-18-cosyvoice-whisper-triton` 基于 `main@5fbeb22`（PR #92 merge）。生产实证（2026-09-13 `artifacts/voice/cosyvoice/service/service.log`）：M14-17 终局 CUDA 闭包恢复已成功（torch `2.11.0+cu128` / triton `3.6.0` 就位），但最小清单 `openai-whisper==20231117` METADATA 声明 `triton<3,>=2.0.0`（无环境标记）与闭包冲突——`pip check` 附加门禁被「openai-whisper 20231117 has requirement triton<3,>=2.0.0, but you have triton 3.6.0」卡死 FAIL；且清单分支装 20231117 时该约束触发 pip 回溯把 torch 一路降级（实证 2.14.0→…→2.3.1）。修法 = **升级 pin 而非绕过门禁**：`openai-whisper==20250625`（METADATA `triton>=2`（x86_64/linux 环境标记、无上界）与 cu128 闭包共存；运行时依赖集合与 20231117 完全一致，不替换 torch/CUDA 包——supervisor 只读 dry-run + 本回合 PyPI sdist PKG-INFO 直读复核）；CosyVoice 固定 commit `074ca6d` 用到的两个 API（`whisper.log_mel_spectrogram(audio, n_mels=128)` 与 `whisper.tokenizer.Tokenizer(encoding/num_languages/language/task)`）经 20231117 vs 20250625 逐字 diff **源码级不变** + 生产 venv 只读签名探针实跑通过；M14-17 门禁/闭包契约/一致性探针一字不动，反绕过路径（`--no-deps` 装清单 / 强制降级 triton / 改写 dist-info / 弱化 pip check）全被新契约测试锁定；官方 requirements 固定 commit 仍 pin 20231117——有意偏离并留档（20250625 PyPI 仅 sdist）。契约测试新增 3 项（pin + 证据锚点 / 全生效行反绕过 / whisper 可导入环境的两 API 签名回归，canonical venv 显式 skip）。验证 = 聚焦 `test_voice_local_scripts.py` **34 passed + 1 skipped** + `test_voice_service_control.py` 回归 **64 passed** + ruff + `bash -n` + `git diff --check` 全过（canonical venv 解释器仅执行，零 canonical 检出改动）。**本切片只修复可复现清单/bootstrap 契约：未重跑 bootstrap、未向任何 venv 装依赖、未启停任何进程/容器，生产实际升级与冷启动复验由 supervisor 合并后受控执行，`production_ready=false` 不变**。详见 PROJECT_STATUS M14-18 条目）
- [x] M14-19 CosyVoice bootstrap ModelScope 下载载荷过滤（✅ 2026-09-13 契约修复（本地 commit，待 supervisor 审查发布）——分支 `fix/m14-19-cosyvoice-download-filter` 基于 `main@cc782b0`（PR #93 merge），本 Claude 开发回合独占 worktree 仅一个本地 commit。根因（生产实证，2026-09-13）：模型下载为无过滤 `snapshot_download(model_id, local_dir=...)`——整仓 ≈9.85GB（ModelScope API 实测 19 文件），≈4.44GB 与所选运行时无关（`llm.rl.pt` 2.02GB 固定 commit `074ca6d` 全仓零引用 / `flow.decoder.estimator.fp32.onnx` 1.33GB 仅 `load_trt=True`（bridge 默认不启用）/ `speech_tokenizer_v3.batch.onnx` 0.97GB 仅 `online_feature` 训练单例（env `onnx_path` 未设）/ `asset/dingding.png`（外部模型仓库文件）+`README.md`+`.gitattributes`+`configuration.json`（工具产物，不入库） 运行时零引用）。修法 = 新增 `tools/voice/cosyvoice_model_payload.py` 载荷契约模块（仅标准库，py3.11 测试 venv 与 py3.10 生产 venv 双侧导入实证）：`RUNTIME_PAYLOADS` 按 model_id 注册 **12 精确路径白名单 + 11 项 strict 必需集**（`required ⊆ allow` 匹配集强校验），bootstrap 下载段经它 fail-closed 解析后以 `snapshot_download(..., allow_patterns=[...])` 下发（modelscope==1.20.0 受支持参数——hub/snapshot_download.py 允许列表对全路径 fnmatch，断点续传/缓存命中语义不变），下载后逐一存在性校验必需文件（上游布局变更即点名失败）。**fail-closed**：未注册 model_id / 空·畸形白名单（含 str 形态）/ 必需集为空 / 必需件未被白名单覆盖一律 `PayloadContractError`（modelscope 空列表语义 = 不过滤 = 整仓下载，绝不静默放行）；选白名单而非 ignore 列表——上游新增文件默认排除。**CosyVoice-BlankEN/\* 经源码+实证属真正必需**（cosyvoice.py:200 override `qwen_pretrain_path` → `!new:` 急切构造 `Qwen2Encoder`（llm.py:229 `Qwen2ForCausalLM.from_pretrained`）+ `!name:` partial → `AutoTokenizer.from_pretrained`；2026-09-13 WSL 生产 venv 探针实证 BlankEN 缺 `model.safetensors` 即 `OSError`——任务书 optional 假设被推翻，保留下载；未来不需它的运行时在注册表显式省略即排除）。bash 侧四文件载荷判定（`model_payload_ready`）/ ModelScope 缓存回落 / wetext 预热（M14-03）/ CUDA 闭包链（M14-16/17/18）全部零改动。契约测试新增 6 项（必需件放行且被选中 / 无关资产排除 + 19→12 净效果 / BlankEN 显式选择语义 / fail-closed 四路径 / fnmatch 语义镜像 / bootstrap 调用形态与旧无过滤调用移除），TDD RED 先行（6 项在实现前全失败）后 GREEN。验证 = 聚焦 `test_voice_local_scripts.py` **40 passed + 1 skipped** + `test_voice_service_control.py` 回归 **64 passed** + ruff 全过 + `bash -n` + `git diff --check` + 生产 venv (py3.10) 导入/fail-closed 冒烟全过（canonical venv 解释器仅执行，零 canonical 检出改动）。净效果 = 新冷机下载 ≈5.4GB（**-45%**）。**本切片只修复可复现 bootstrap 契约：未重跑 bootstrap（生产下载进程原样运行未触碰）、未启停任何进程/容器/代理，存量模型目录的已下载多余文件（llm.rl.pt 等）不主动删除——下次冷启动起白名单生效；生产冷启动复验由 supervisor 合并后受控执行，`production_ready=false` 不变**。详见 PROJECT_STATUS M14-19 条目与 `docs/evidence/m14-19-cosyvoice-download-filter/README.md`）
- [x] M14-20 监控历史索引历史 incomplete 工件修复（✅ 2026-09-13 契约修复（本地 commit，待 supervisor 审查发布）——分支 `fix/m14-20-monitoring-history-fix` 基于 `main@4c9458f`（PR #95 merge），本 Claude 开发回合独占 worktree 仅一个本地 commit。根因（真实工件面实证，2026-09-13）：M14-14 管道定时运行后 monitor 已随 M14-19 栈修复产出完整 warn 报告并 exit 0，但默认源目录混有 2026-09-12 栈修复期间 monitor 自产的 31 份 `partial=true + overall_status=incomplete` 工件（cosyvoice-health 端点 failed——采集器事实合法含 failed，无法经 M14-13 完整校验），旧「任何 incomplete 一律整体拒绝」语义令 `monitoring_history.py` 每轮 EXIT 2（`overall-status`）零输出——**监控历史永久零索引**。修法（最小 robust）= `tools/ops/monitoring_history.py` 新增纯谓词 `is_recognized_incomplete`：识别**窄类** = 完整 monitor 身份（schema_version==1 ∧ tool ∧ milestone==M14-12 ∧ mode==execute）+ `overall_status=incomplete` ∧ `partial is True` 共现对（monitor 契约中二者恒共现：任一采集器失败 → partial=true → incomplete；ok/warn/critical 恒 partial=false）→ **整件跳过不入档**（`skipped_incomplete_count` 显式于 summary dict/`history-summary.md`（工具产物，不入库）/stdout；源文件绝不改动/删除；跳过件内容绝不进入任何输出——仅计数）；完整 ok/warn/critical 样本照常走原样严格校验；其余任何 incomplete/partial 形态（身份不符、incomplete+partial=false、完整状态+partial=true 等矛盾组合）仍 fail-closed（输出零写入）；候选全为 incomplete → 新固定词汇 `no-complete-sources` 拒绝；`build_samples(store, source) -> list` 签名保持稳定（monitoring_insights monitor 工件目录形态委托面——单一 schema 事实源，跳过语义同样生效）；`history.jsonl` 记录 schema 零改动（`HISTORY_SCHEMA_VERSION` 不变）。契约测试新增 9 项（真实形状历史 incomplete + 完整样本混档入档/跳过计数/源逐字节不变 / 全 incomplete 拒绝 / 识别窄类 ×5 身份不符仍拒 / 跳过件不参与去重计数 / 留存仅作用完整样本）+ insights 委托回归 1 项，TDD RED 先行（4 项行为测试在实现前全失败于根因症状）后 GREEN。验证 = 聚焦 `test_monitoring_history.py` **83 passed** + 邻居四套件（insights/pipeline/pipeline_task/production_monitor）**411 passed** + ruff + `py_compile` + `git diff --check` 全过 + **真实 canonical 源目录端到端实证**（39 工件 = 31 历史 incomplete + 8 完整：exit 0、8 条完整记录（1 ok + 7 warn）入档、跳过 31 计数显式、39 源文件 SHA-256 逐字节不变、两遍输出逐字节相同——本回合仅运行 history 工具只读面，零管道执行/零生产触碰）。**本切片只修复索引契约：不删除/不改写任何历史源工件（跳过而非清理是有意设计——源工件是 M14-12 只读证据面），`production_ready=false` 不变**。详见 PROJECT_STATUS M14-20 条目与 `docs/evidence/m14-20-monitoring-history-historical-incomplete/README.md`）
- [x] M14-21 监控洞察接入持续管道（monitor → history → insights 三步组合 + insights 默认输入对齐 history canonical 输出，✅ 2026-09-13 契约扩展——**已随 PR #98 合并 main**（merge commit `1b89d9182566ba0ff4afe8f02893acefae94fb43`，feature head `1f131aa`，合并后 main CI run `34737912550` 5/5 job SUCCESS；本地 git 可验证）——分支 `feat/m14-21-monitoring-insights-pipeline` 基于 `main@9977ece`（PR #97 merge），本 Claude 开发回合独占 worktree 仅一个本地 commit。动机（双路径事实源实证）：M14-14 管道定时持续更新 history（canonical 输出 `.verify/artifacts/m14-13-monitoring-history/`）（本机证据，不入库），但 sequence 固定仅 monitor→history 不更新 insights；而 `monitoring_insights.py` 默认 source 是 M14-15 切片指定的 `.verify/artifacts/m14-13-monitor-history-retention/`（本机证据，不入库；仓库现有工具无写入者）——insights 永久无新鲜输入。修法 = ①`tools/ops/monitoring_insights.py` 默认 source 改为**直接引用同仓 `monitoring_history.DEFAULT_OUTPUT_DIR` 常量**（单一事实源，非平行定义；契约测试锁定 pipeline/history/insights 三方 resolve 全等）；②`tools/ops/monitoring_pipeline.py` 升级三步序列：insights 仅在 history status=ok 后运行，任何失败/跳过固定词汇原因入档（`<prev>-status-<status>`）且前置步骤退出码/类别如实保留绝不遮蔽（insights 失败不改变 monitor/history 事实）；③固定命令白名单新增**唯一** insights 精确形态 `--execute + "EXECUTE READ-ONLY MONITORING INSIGHTS"`（与 insights 自身门禁短语逐字一致，回归测试锁定）且**恒不带 --source**（canonical 输入经已修正默认值生效——无用户可注入 argv，`--source`/`--event-limit` 注入一律 CommandNotAllowedError）；④insights 有界超时 5–50s（默认 15s，纯本地只读工件处理秒级完成即兜底杀停），三步硬顶之和 540+120+50=710s < PT12M=720s 执行时限（monitor/history 界 60–540/10–120 与默认 480/45 不变——兼容面保留；`monitoring_pipeline_task.py` 注释与预算交叉 pin 测试同步三步口径）；⑤报告 config 增 `insights_tool`/`insights_timeout_seconds`/`insights_confirm_phrase`/三步 sequence，stages 增 insights 条目（产物两固定名 insights.json/insights-summary.md + SHA-256 + 字节数），schema_version 仍 1（加法演进）；安全面不变——无绝对本机路径/无子进程 stdout/stderr 原文/无 env/token、写前 redact_secrets 终防线。契约测试 TDD RED 先行（RED 实证：insights 默认源/预算链/README pin 4 项失败 + pipeline 套件 collection 即失败于缺失常量，全因功能缺失）后 GREEN：`test_monitoring_pipeline.py` 52→63（三步序列/白名单第三形态与注入拒绝/预算 710<720/短语 pin/路径三方一致/history 失败跳过 insights 原因可见/insights 失败不遮蔽/insights 产物发现与目录缺失如实/CLI 默认）+ `test_monitoring_insights.py` 91→93（默认源 == history canonical 输出 + README pin 更新）+ `test_monitoring_pipeline_task.py` 预算 pin 三步化（79 项）。验证 = 监控家族三套件 **238 passed**（RED→GREEN 全程）+ 监控全家族五套件 **510 passed** + 全量 services/api 套件 **2496 passed / 34 failed**（34 失败经主仓同 commit `9977ece` 基线对照（同 15 失败文件复跑 = 同样 34 failed/801 passed）确认为 main 既有失败——全部位于本切片零触碰的 evidence/release/governance/voice 环境敏感域，非本切片引入）+ ruff（`services/api` + 两工具 All checks passed）+ `py_compile` ×2 + `git diff --check` 全过 + **合成端到端 40/40 PASS**（fake-runner 四场景全 ok/monitor 失败/history 失败/insights 失败——退出码 0/1/1/1、skip 原因固定词汇、报告无绝对路径无子进程原文；真实只读 `monitoring_insights` 于 history canonical 目录形态（history.jsonl+history-summary.md 同目录）execute EXIT 0、输入逐字节零改动；`--source` 注入被白名单拒绝——全程临时目录，零生产管道执行）。**诚实边界：本切片开发回合零生产执行、零 scheduler mutation、零 canonical `.verify` 触碰；管道真实三步运行与计划任务下一轮观察由 supervisor 合并后在获准窗口进行（**已由 M14-22 于 2026-09-13 验收闭环**）；`production_ready=false` 不变**。详见 PROJECT_STATUS M14-21 条目与 `docs/evidence/m14-21-monitoring-insights-pipeline/README.md`）
- [x] M14-22 生产监控三步管道验收回填（✅ 2026-09-13 docs-only，零代码/零生产触碰——分支 `docs/m14-22-monitoring-pipeline-production-acceptance` 基于 `origin/main@1b89d91`（PR #98 merge），本 Claude 开发回合独占 worktree 仅一个本地 commit（含 supervisor R1 修正 amend）。Codex supervisor 真实生产验收事实回填入库：①PR #98 合并后 main CI run `34737912550` completed/success **5/5 job**（Web/Android/Release tools/Docker/API）；②计划任务 `AIOS-Monitoring-Pipeline` canonical 工具 status=**installed** 且 Action/参数/cwd/Hidden/触发器/间隔/时限逐项匹配，**两轮连续真实调度成功**——Last Run **12:30:01 与 12:45:01（+08:00）均 Last Result=0**、下一轮 13:00；③canonical 管道报告两轮（`pipeline-20260913-043007` 12:30 + `pipeline-20260913-044503` 12:45）overall_status 均 ok、**monitor→history→insights 三步全 ok exit 0**（第一轮 1.756/3.055/0.432s、第二轮 1.27/0.13/0.143s）、lock acquired/released=true，**insights 产物首次由真实计划任务产出（12:30）并在第二轮（12:45）刷新**（首轮 insights.json `d45c0bcc…b17b`/6112B、insights-summary.md `89e438d1…75b9`/2740B；第二轮 monitor-20260913-044501.json `6006ce2d…1d1d`/14346B、insights.json `8c82612d…1cea`/6277B、insights-summary.md `ac661d11…179c6`/2780B——两轮回填回合独立重算逐项一致；gitignored 不入库，仅安全摘要）；④monitor 工件两轮结论同构（12:30/12:45）：overall_status=warn/partial=false——**6/6 服务 healthy/running、5/5 端点 200 延迟全正常**，唯一 warn = api 容器 restart_count=1 达 restart_warn=1（两轮同一静态累计值；**静态累计阈值语义，非服务故障**），monitoring_ready=false；⑤insights-summary（12:45 刷新后）：**18 样本 ok=1/warn=17/critical=0、当前 warn 17 连**（最新样本 04:45:01Z 服务全 healthy/端点全 200、唯一阈值告警 restart_count=1）。**M14-21 遗留边界「管道真实三步运行与下一轮观察」闭环为已验收——两轮成功证明重复调度执行，不构成长期稳定性证明；仍未完成：外部告警接入、指标时序存储/查询、阈值随时间标定、真实客户端验收、>60s/真实负载/跨机长稳、AGC 发布、更长时间窗口的调度连续性观察；`production_ready=false` 不变**；证据 `docs/evidence/m14-22-monitoring-pipeline-production-acceptance/`）
- [x] M14-23 监控 restart 增量语义修复（✅ 2026-09-13 契约修复（含 supervisor R1 加固 amend）**+ 2026-09-13 真实计划任务验收闭环**——分支 `feat/m14-23-restart-delta-monitoring` 基于 `main@73d0443`（PR #99 merge），**已随 PR #100 合并 main**（merge `6efcdfdf46ff1638e41ee59f5329de544cdeb858`、feature head `5926172`（含 R1：milestone/canonical started_at_utc 基线身份 + symlink 防御 + history/insights baseline 元数据一致性），本地 git 可验证；PR CI run `34750025828` 与合并后 main CI run `34750207530` 均 5/5 job SUCCESS——supervisor 验收事实）。**真实调度验收（回填 2026-09-13）**：合并后 `AIOS-Monitoring-Pipeline` 自然调度两轮（18:00/18:15（+08:00）均 Last Result=0、monitor→history→insights 三步全 ok、零手动触发；durations monitor 4.068/4.947s、history 0.364/0.31s、insights 0.282/0.201s，lock true/true）——17:45 旧语义轮 overall warn（api 累计 restart_count=1、无 restart_evaluation）；18:00 新代码轮 overall **ok**/monitoring_ready true（同累计值、同容器实例 → state ok/reason stable/**delta 0**，基线取自 17:45 旧 v1 工件——向后兼容基线路径生产实证）；18:15 同构保持（滚动基线）；18:15 刷新后 history **40 样本 ok=3/warn=37**（最新行 ok，api 累计 1 与增量评估同档并存）、insights 当前 ok 连胜 ×2、**最长 non-ok 37 恰终止于旧语义最后一轮（09:45:02Z）**、恢复转移恰 1 次 @ 10:00:02Z、api 增量/事件/恢复计数全 0——**37 连 warn 首轮按设计恢复 ok 并保持**。修法要点：monitor 阈值改评**当轮新增增量**（当前累计 − 基线累计；基线 = 工件目录最新合法 prior 完整 monitor 工件，纯本地只读 fail-safe，零 shell=True/零网络/零额外生产读取，非法候选显式计数绝不静默当零基线，partial 恒布尔 False）；同实例增量 0 → ok，增量含边界 ≥1/≥5 判 warn/critical，started_at 变化=重建/累计下降=重置各一轮可见 warn（负增量绝不静默归零）后恢复，无基线 count>0 一次性 baseline-missing 告警后恢复；累计事实照实入档；报告加法字段 `threshold_results.restart_evaluation`，check_id 仍 `container-restarts`，v1 旧工件照常作基线；history 入档该可选字段（缺省=旧工件合法、在场即严格校验 fail-closed）+ 摘要 restart_delta_totals/restart_event_totals/restart_delta_sample_count（累计 restart_totals 口径不重定义）；insights 行级可选字段（旧行照常可读）+ service_summary 区分累计 restart_total 与当轮增量/事件/恢复计数 + Markdown 分列口径注记。TDD RED 先行；开发回合验证 = 监控家族五套件 **618 passed** + 全量 pytest（34 failed 与 main 既有失败同域）+ ruff + `git diff --check`（详见 PROJECT_STATUS M14-23 条目）。**诚实边界：两轮自然调度验证恢复语义正确性与短期（两轮窗口）稳定性——不构成外部告警、指标时序存储、长期稳定性、跨机监控的验证，更不构成 production readiness 宣称；重建/重置/baseline-missing 路径的真实生产触发尚未发生（仅契约测试覆盖）；`production_ready=false` 不变**。详见 PROJECT_STATUS M14-23 条目与 `docs/evidence/m14-23-restart-delta-production-acceptance/`）
- [x] M14-24 语音健康端点延迟/劣化生产阻塞修复（✅ 2026-09-13 契约修复，**已随 PR #102 合并 main + 受控生产验收闭环（回填 2026-09-14）**——merge commit `165ca5caff9b48e8514a741e77fe3420b12b5fee`、feature head `91da769`（本地 git 可验证）；PR CI 5/5 job SUCCESS、合并后 main CI run `34766519950` 5/5 job SUCCESS（supervisor 验收事实）；验收：受控重启后 PID 19132 于 2026-09-13T23:51:10+08:00 运行合并后代码（端口 8011、manifest managed-running）、真实 TTS 冒烟 18467ms/405164B/SHA-256 `C54E871D6FD12022085713D2A52DD3ED0483FF4C3A30A643D23958EC42E33DE3`、合成负载 28 并发探针零非 200（`/health` max 9.708ms、`/health/live` max 409.981ms）、自然监控 00:00/00:15 两轮 ok（各 34/0/0，CosyVoice 12.417/13.243ms——两轮自然观察不构成长期稳定性证明）；重启过程暴露 M14-25 阻塞点（模型缓存完整仍强制 pip 联网，PID 18447 离线 bootstrap 中止）——分支 `fix/m14-24-voice-health-latency` 基于 `main@c4bda69`（PR #101 merge），本 Claude 开发回合独占 worktree 仅一个本地 commit。生产触发：自然监控 14:00/14:45 轮 funasr-health 3619/4813ms + cosyvoice-health 1001ms（warn）、14:15/14:30 轮双 voice 端点 5s 超时（incomplete），容器面全程健康。根因（代码级）：①funasr（上游 `funasr==1.4.15`）转写与健康同跑单 uvicorn 事件循环、CPU 推理内联阻塞——第三方包不修改，**未修、记残余风险**（后续建议：跟踪上游或 8010 前轻量 health facade，需 supervisor 授权）；②cosyvoice bridge（本仓）合成在推理锁内整张量单次 `tolist` 非抢占独占 GIL 饿死健康线程 + 缺轻量 liveness。修法（`tools/voice/cosyvoice_openai_bridge.py`）：新增 `/health/live` 轻量 liveness（恒 200、零锁零模型工作、readiness 如实透出）；`/health` 既有 503/200 契约逐字节不变；`_tensor_to_samples` + `SAMPLE_CHUNK_SIZE=50_000` 分块转换 + 推理锁收窄到模型前向 + 转换移出锁外 + 块间 yield 释放 GIL（≤0 块大小 fail-closed）。新增 `test_voice_health_bridge.py` 14 项（liveness/冷启动/向后兼容逐字节/持锁并发探测/8 路并发/分块与 yield 边界/守卫/锚点；TDD RED 11 项实证后 GREEN）。验证 = 聚焦 14 passed + 邻居 `test_voice_local_scripts.py` 40 passed/1 skipped（合计 54）+ ruff + `py_compile` + `git diff --check`；零生产触碰、监控阈值零改动不遮蔽告警、合成/fake 测试、`production_ready=false` 不变。详见 PROJECT_STATUS M14-24 条目、`docs/evidence/m14-24-voice-health-latency/README.md` 与生产验收证据 `docs/evidence/m14-24-production-acceptance/README.md`）
- [x] M14-25 CosyVoice bootstrap 离线重启幂等修复（✅ 2026-09-14 开发完成，**已随 PR #104 合并 main + 受控生产验收闭环（回填 2026-09-14）**：merge commit `d54ad5b51ec7653c592786399f37a778f8c07e5d`、feature head `98a2d773c8e098e4a2ebf4328f82ccdcc25023b6`（本地 git 可验证），PR CI 5/5 job SUCCESS、合并后 main CI run `34803270943` rerun 后 5/5 job SUCCESS（首败为 Docker Hub redis 镜像拉取连接重置，外部基础设施侧；CI 为 supervisor 验收事实）；验收——重启前基线 CosyVoice PID 19132/FunASR PID 867 双健康（/health 各 200）、六容器 healthy；第一次 stop 因 WSL `/proc` 探测瞬时不可用 **fail-closed 拒绝且未动任何进程**（stop rc=3、未启动新实例）；默认环境重试 PID 19132 优雅退出、新 PID 26008 于 2026-09-14T11:52:45+08:00 启动；重启偏移日志硬证据：offline fast path 命中（pip check + CUDA closure + import + torchaudio WAV 探针全过、零网络安装命令）、模型 payload 跳过下载、wetext local-only/zero ModelScope traffic、禁用模式 grep `FORBIDDEN_INSTALL_DOWNLOAD_PATTERN_MATCHES=0`（无 pip install/upgrade、无 download.pytorch.org、无 Cloning into、无 FunAudioLLM/CosyVoice.git、无模型下载）；`/health` 与 `/health/live` 稳态 200 ready/alive；主 API 同款 provider TTS 成功 `local-cosyvoice` 21896ms/220844B/RIFF-WAV/SHA-256 `E78CC2FE0AB4D894160033F1B6975F9B802275CCD0ADE990EDAE34C688AA4ABD`（此前 smoke TTS 241964B/RIFF-WAV 亦成功，ASR health 因 WSL 转发层超时未通过）；12:00–13:30 共 7 轮自然监控 pipeline overall **failed 同构如实在案**（每轮六容器 compose ok、Web root/login 与 API health 200、仅 funasr/cosyvoice 两 Windows→WSL loopback 端点 5s TimeoutError；monitor incomplete/partial、history/insights skipped；CosyVoice 进程持续存活、WSL 内部探针曾 200——非引擎本体死亡；13:45 轮工件仍同签名）——**验收范围仅 offline fast path 重启幂等，不宣称 WSL localhost 转发长期稳定、不宣称全绿**。开发切片：分支 `fix/m14-25-cosyvoice-offline-restart` 基于 `origin/main@1f58800`（PR #103 merge，本地 git 可验证；开发中途按 supervisor R1 指令 rebase 自 `165ca5c`，与 M14-24 回填 docs 零冲突），本 Claude 开发回合独占 worktree 仅一个本地 commit。动机：M14-24 受控重启实证 PID 18447 在模型/venv/wetext 缓存完整时仍因脚本无条件 pip upgrade/install 与 CUDA closure 恢复联网而中止（PyPI 不可达）；最终 PID 19132 只是网络恢复后成功、非幂等修复。修法 = **offline fast path**：四道门禁（pip check / CUDA closure 运行期一致性 / import cosyvoice.cli.cosyvoice / torchaudio WAV 探针）原样函数化为单一事实源（`gate_pip_check`/`gate_consistency_probe`/`gate_import_probe`/`gate_wav_probe`，CUDA closure 契约表 18 项不动），venv 就绪后先以四道门禁判定——当且仅当全部通过即跳过整个依赖安装段（五类联网安装命令零执行）直达模型检查/启动；任一失败点名缺失项进既有安装路径、安装后门禁照常 fail-closed；判定只依据本地解释器/本地 metadata/本地探针，绝不先联网探测可用性；模型 payload/缓存回落/SKIP_DOWNLOAD fail-closed/wetext/bridge 段原样不动。测试 = TDD RED→GREEN 扩展 `test_voice_local_scripts.py` 5 项（文本契约 + fake venv 行为实证 hit/miss：hit 全程零 install/upgrade/index-url 只有只读 check/freeze、miss 走安装路径 + 门禁 fail-closed exit 1；含 R1 返工——初版 fake 布局少拼 `cosyvoice/` 层曾误触真实 clone，本轮数据对齐脚本拼接路径并加运行前防错位 assert）；验证 = `test_voice_local_scripts.py` 43 passed/1 skipped + `test_voice_service_control.py` 64 passed（voice_service_control.py 零改动）+ bash -n + py_compile + ruff + `git diff --check` 全过。**边界：开发验证是本地/契约验证（fake venv/payload/git）——真实离线生产重启已由 2026-09-14 受控生产验收闭环（见上）；`production_ready=false` 不变（验收范围仅 offline fast path 重启幂等；WSL loopback 转发层新生产阻塞见下方「M14 下一生产阻塞点」条目）**。详见 PROJECT_STATUS M14-25 条目与 `docs/evidence/m14-25-cosyvoice-offline-restart/README.md`（§8 生产验收回填））
- [x] M14-27 监控语音健康来源切换契约（基于 PR #106 merge `ec60a093`——monitor 新增 sidecar 来源：canonical manifest 严格校验 + RFC1918 bind +固定 18010/18011 `/health` + 64KiB 双检 + fail-closed 零回退；pipeline monitor argv 固定 sidecar；M14-27 测试 35 passed、聚焦 332 passed、监控家族六套件最终回归 635 passed。该里程碑仅为代码/契约切换，真实 sidecar 启动、生产监控切换与观察留 M14-28，`production_ready=false` 不变）
- [x] M14-29 sidecar status 路径契约修复（✅ 2026-09-15 已随 **PR #108 合并 main** 并经 M14-28 merge-commit 复验收口——feature head `527c454`、merge commit `1b6d862`（本地 git 可验证），PR CI run `34933123493` 与合并后 main CI run `34946366049` 均 5/5 job SUCCESS；分支 `fix/m14-29-sidecar-status-path` 基于 `d19c296`（PR #107 merge），2 文件窄改。M14-28 受控生产验收**止步于步骤 4 sidecar 启动**：控制器曾把 artifacts **目录**当 `--status-file` 传入，sidecar fail-closed 守卫正确拒绝目录目标（`unsafe-status-target`）于监听前退出、start 20s 落档等待超时 rc 1。修复只改调用契约、绝不绕过守卫：`--status-file` 与 start/stop/status 全部 probe 调用恒传精确文件 `.verify/artifacts/m14-26-voice-health-sidecar/sidecar-status.json`（本机证据，不入库；仓库内 repo-relative/仓库外绝对 posix），而 manifest.log 与控制日志提示路径仍锚定 artifacts 目录；信号语义/保护 PID/保护标记/sidecar 本体/引擎/relay/M14-27 monitor 零改动。`test_voice_health_sidecar.py` 113 passed（含 8 项新回归、既有 105 项零削弱）、M14-27 套件 35 passed、ruff/py_compile/`git diff --check` 全过。**真实 M14-28 验收已在合并后于 merge commit `1b6d862` 整体重跑闭环：2026-09-15 复跑 9/9 PASS**（sidecar 切换/生命周期/监控集成范围；窗口内语音引擎停机、两 voice 端点经 sidecar 502 如实透传，monitor 2 critical/exit 2、pipeline overall failed 为环境真实状态与 fail-closed 语义，非 M14-28/M14-29 失败——证据 `docs/evidence/m14-28-voice-health-production-cutover/README.md`）；`production_ready=false` 不变。证据 `docs/evidence/m14-29-sidecar-status-path/README.md`）
- [x] M14-31 语音引擎受控恢复（FunASR/CosyVoice start + sidecar 状态回升 + 单轮只读监控全绿）（✅ 2026-09-15 22:56–23:08 +08:00 于 main@`4d6e5c8` 执行并经 **Codex 独立验收 PASS（10/10，本任务验收口径）**——全程 tracked clean、零代码改动、`.verify` 证据 gitignored 不入库。基线：双引擎 stopped（8010/8011 无监听）、sidecar PID 701 running-degraded [502,502]、compose 六服务 healthy。恢复：仅经 `tools/voice/voice_service_control.py start` 受控启动——FunASR PID 3445/8010 /health 200（sensevoice，模型自本地 modelscope-cache 加载无重下载）**78s** 达健康；CosyVoice PID 3851/8011 /health 200（Fun-CosyVoice3-0.5B-2512）**279s** 达健康（中间 `managed-running` + health 503 为工具文档明示的启动期相位，终态 200）；sidecar PID 701 未重启/未停止，18010/18011 `/health` 200、18011 `/health/live` 200（alive+ready），state `running-degraded` → `running-healthy`。单次只读 pipeline 23:05:22–24 **rc=0** 三步 ok：**34/0/0**、alerts=[]、partial=false、funasr-health 200（13.4ms）、cosyvoice-health 200（3.2ms）；工件哈希链 monitor `81d6c283…`/history `9c1f2ee4…`/insights `3412dfe9…` 互相引用一致；secret 扫描 9 类 0 命中。如实披露：restart_evaluation 基线引用的 23:00:01 monitor 轮疑为周期性监控、非本任务动作。诚实边界：单轮恢复 + 单轮监控全绿不证明长期稳定性、不构成全局 `production_ready=true` 依据；本轮 monitor 报告 `monitoring_ready=true` 为单轮逐轮字段值（≠ production ready）。证据 `docs/evidence/m14-31-voice-engine-recovery/README.md`（M14-32 回填））
- [x] M14-33 真实本地语音 ASR/TTS 端到端冒烟验收（恢复后真实 adapter 链路，一次性执行）（✅ 2026-09-15 23:51:34–23:52:05 +08:00 于 main@`7eb7404`（PR #110 merge，本地 git 可验证；任务前后同一 HEAD、porcelain=0、tracked 全程 clean）一次性执行仓库既有 `tools/voice/smoke_local_voice.py`（主 API 同款 adapter 链路——`LocalFunAsrAsrProvider`/`LocalCosyVoiceTtsProvider`、真实 HTTP、无 mock、既有样例未下载）并经 **Codex 独立验收亦 PASS**——**PASS（5/5，本任务验收口径）**：rc=0、stderr 空、stdout 末行 `ALL LOCAL VOICE SMOKE CHECKS PASSED`；ASR provider=`local-funasr` latency 2900ms 非空真实中文转写 `'希望你以后能够做的比我还好哟'`（confidence=0.000 如实记录——bridge 不返回置信度，判据是非空真实转写而非置信度）；TTS provider=`local-cosyvoice` latency 27066ms（CPU 本轮观测值）241964 bytes RIFF/WAV yes；样例 `artifacts/voice/smoke/asr_sample_zh.wav` 334138 bytes SHA256 `c7b31d6d…c8ff6` 前后一致未下载；FunASR PID 3445（22:56:56）/CosyVoice PID 3851（22:59:24）/sidecar PID 701（16:50:38）前后不变且 started_at 不变；direct 8010/8011 与 sidecar 实际 bind `172.25.7.64` 的 18010/18011 `/health`、18011 `/health/live` 前后均 200（5/5）；前置自然监控连胜 4 轮 ok（23:05/23:15/23:30/23:45 均 34/0/0——非 M14-33 触发、未执行 monitoring_pipeline/未修改监控工件）。诚实边界：单次、单样例、单文本真实 adapter 冒烟——不覆盖真实客户端/LiveKit 会话、移动端录音播放、长稳（soak）、并发负载、真实客户端负载形态；TTS 27s 为 CPU 单轮观测值；全局 `production_ready=false` 不变。证据 `docs/evidence/m14-33-real-voice-e2e-smoke/README.md`（M14-34 回填；原始证据 gitignored `.verify/m14-33-real-voice-e2e-smoke/` 不入库））
- [x] M14-35 Web 真实 LiveKit 客户端连接验收第一切片（真实浏览器 + 当前部署栈）（✅ 2026-09-16 开发完成并于 Supervisor Review Round 1 八项返工 amend（唯一随机房间防并发互听、rounded-lg、CI vitest 门禁、proxy env 校验 fail-closed、console 分窗硬断言、首页准确文案、npm audit 0 漏洞、证据重跑同步）于分支 `feat/m14-35-web-livekit-client`（基于 `main@a109c973`（PR #111 merge，本地 git 可验证），本 Claude 开发回合独占 worktree 单 local commit，remote 发布/CI/合并由 Codex 负责——开发时点状态）。补上 M14-33 明示未覆盖的「真实浏览器客户端 + LiveKit」链路第一切片：apps/web voice 首页新增克制「LiveKit 连接检测」卡片（`livekit-client` `Room.connect` 直连当前部署 LiveKit + 数据通道 `publishData` + 权限可用时发布真实本地麦克风音轨 + 恒跑退出清理；token 只经局部变量喂 SDK 绝不进 state/DOM/日志）+ `livekit-check.ts` 检测状态机（五步/outcome 分级/麦克风降级分类/JWT 脱敏/超时；R1 唯一随机房间生成器——Web Crypto+拒绝采样，每次检测 `web-check-<16 位随机字符>`，消除固定房间并发互听）22 项 vitest TDD + `api.voiceToken` 对齐既有后端契约（零 API 改动）+ `next.config.ts` env 门控 `/api/*` 同源 rewrite（R1：`AIOS_ACCEPTANCE_API_PROXY` 经 `acceptance-proxy.ts` 结构化校验——仅 http/https、去尾斜杠、拒查询串，非法值构建期 fail-closed；+7 项 vitest；默认构建零变化——routes-manifest rewrites 为空实测）；`infra/verify_web_livekit_client.py` 可重复真实浏览器验收工具（复用生产 API/LiveKit/DB 零重启，本分支构建空闲端口自起自收，Playwright Chromium + fake 麦克风，DOM 级断言 + JWT 扫描，fail-closed 0/1/2）。R1 其余返工：检测卡片 rounded-lg、CI Web job 增 `npm run test --workspace apps/web` 门禁（job 更名 Web (test / typecheck / lint / build)）、首页文案改为准确状态。真实浏览器验收（R2 修订判定：R1 后重跑 13/13 为历史记录；R1 首跑 connect 失败并非「环境抖动」，根因为默认拓扑间歇性 ICE 失败——当前 LiveKit 以 --node-ip 127.0.0.1 通告媒体且 UDP 仅绑 loopback，Chromium/WebRTC 默认不收集 loopback ICE candidate，Codex 独立默认拓扑首跑 connect 失败 `could not establish pc connection`、同构建复跑 12/12——拓扑级不确定）：验收脚本 R2 起 Chromium 显式加 `--allow-loopback-in-peer-connection` 受控条件（生产用户浏览器默认不具备），gitignored `.verify/m14-35-web-livekit-client-r2/` 受控连跑 run1/run2 通过、run3 connect 步失败（受控 flag 未完全消除间歇性）、run4/5/6 复跑连续三次通过——**末段连续 3/3 为受控拓扑验收通过，非默认浏览器直连稳定性**；受控通过段五步 token/connect/data/mic/cleanup 全 passed（fake 麦克风音轨真实发布到生产 LiveKit，房间为运行时唯一随机名）、`ws_url=ws://127.0.0.1:7880`、DOM 不含 JWT 形态 token、检测窗口 console/pageerror 硬断言为 0（登录窗口预期 401 单独记录不计入）。本地验证：单测 RED→GREEN 29/29（22+7）、typecheck 0 error、lint 0 errors（11 warnings 全为既有文件）、build 成功（9 路由；默认 env 下 rewrites 为空）、`npm audit --omit=dev`（官方 registry）0 vulnerabilities、API 合约未改 pytest 不适用。诚实边界：**连接诊断切片**——只验证「浏览器到 LiveKit 的连接与麦克风发布」，不代表完整语音会话（ASR/TTS）已接入；单次单浏览器（唯一随机房间）不覆盖远端订阅/多人房间/重连恢复/长稳/并发；默认拓扑间歇性 ICE 失败未消除（受控 flag 下 run3 仍失败），默认拓扑稳定化（LAN/TURN/显式绑定设计）为独立生产阻塞项；不构成 `production_ready=true` 依据，全局 `production_ready=false` 不变。证据 `docs/evidence/m14-35-web-livekit-client/README.md`（原始证据 gitignored `.verify/m14-35-web-livekit-client/`（R1）与 `.verify/m14-35-web-livekit-client-r2/`（R2 受控连跑）不入库））
- [x] M14-36 Web 验收工具进程生命周期修复（Windows 孤儿进程树精确回收）（✅ 2026-09-16——分支 `fix/m14-36-acceptance-process-cleanup` 基于 `main@3a5c095`，本 Claude 开发回合独占 worktree 单 local commit 不 push。缺陷：`infra/verify_web_livekit_client.py` 旧版以 npm 包装链为 Popen 对象、结束时只 terminate 包装器单 PID，Windows 进程终止不级联子进程 → 跨次验收累计 26 个 node.exe/mise.exe `next start` 孤儿进程锁死 worktree（监督者盘点实证，开工前已清理）。修法：`node -p process.execPath` 解析真实 node 直启 `node_modules/next/dist/bin/next start -p <port>`（workspaces 根优先、惰性 fail-closed），Popen PID 即最终进程本身；`stop_process_tree` 有界精确树回收——Windows 恰 `taskkill /PID <Popen pid> /T /F`、POSIX 独立进程组 SIGTERM→SIGKILL，绝不按端口/宽进程名扫杀。TDD 20 项全 mock 契约测试（含文本锚点与禁词）。验证：聚焦 20 passed + 全量 services/api 2826 passed/0 failed/33 skipped + ruff/py_compile/`git diff --check`；真实受控浏览器验收一次 13/13 verdict=passed（生产栈零重启），**验收前后孤儿扫描（node/mise/cmd 命令行含本 worktree 路径）均 FOUND 0——旧形态退出必残留、修复后退出即零残留**。边界：POSIX 组杀仅 mock 契约验证；不构成 `production_ready=true` 依据。证据 `docs/evidence/m14-36-acceptance-process-cleanup/README.md`）
- [x] M14-37 LiveKit 默认拓扑稳定性（默认/受控浏览器模式开关 + 媒体面独立绑定）（✅ 2026-09-16——分支 `fix/m14-37-livekit-default-topology` 基于 `main@54e8005`（PR #113 merge），本 Claude 开发回合独占 worktree 单 local commit 不 push。M14-35 遗留生产阻塞：默认浏览器直连本机 loopback LiveKit 间歇性 ICE 失败（Chromium 默认不收集 loopback candidate）。修法双侧：① `infra/verify_web_livekit_client.py` 新 `AIOS_LIVEKIT_BROWSER_LOOPBACK` 严格开关——未设置/0 = default 模式**绝不注入 loopback flag**（真实生产拓扑口径，失败即如实计数）；1 = controlled 受控模式（M14-35 R2 口径保留）；非法值 10 变体 ENV-BLOCKED fail-closed 退出码 2；flag 字面量收敛 `LOOPBACK_FLAG` 常量唯一定义处（契约测试锁定源码恰好出现一次）；results.json browser 段记录 mode/flag present/argv 摘要（无凭据）。② `AIOS_LIVEKIT_BIND_IP` 媒体面独立绑定——livekit 端口回落链 LIVEKIT_BIND → BIND → 127.0.0.1（未设置存量零变化）、node-ip 回落链 EXTERNAL → LIVEKIT_BIND → 127.0.0.1、`HOST_LIVEKIT_BIND_IP` 透传 settings、`validate_exposure` 新增 LiveKit-only 公开分支 fail-closed（强 LIVEKIT_API_SECRET ≥32 字节非公开默认占位 + 可达 PUBLIC_LIVEKIT_URL，API/Web 仍 loopback 时 APP_ENV/CORS 门禁不适用；API 面公开时 M9-06/M9-07 原语义零改动）；文档 `.env.example` + `docs/DEVELOPMENT.md`。TDD 新增 13 测试函数（开关语义/argv 纯净性/browser 段脱敏/源码契约/暴露校验纯函数/compose 渲染矩阵——livekit 走 LAN 而 api/web 仍 loopback）。验证：聚焦 76 passed + ruff/py_compile/`git diff --check`/增行 secret 扫描 0 凭据；真实默认浏览器验收 **8/8 连跑 verdict=passed**（每轮 mode=default、flag absent、五步全 passed、生产栈零重启零 env 变更）；受控回归 1/1 passed（旧口径不破坏）；非法值探针 ENV-BLOCKED/2；8 连跑后 worktree 孤儿扫描 FOUND 0（M14-36 不回归）。边界：8/8 为间歇性失败未复现实证而非 loopback 拓扑已稳定（生产栈未动，风险仍在）；LAN 绑定以能力形态交付，实际切换与切换后默认拓扑验收留运维显式执行；不覆盖远程设备/跨 NAT（M10-05 TURN 后备域）/多人/重连/长稳；不构成 `production_ready=true` 依据。证据 `docs/evidence/m14-37-livekit-default-topology/README.md`）
- [x] M14-38 LiveKit LAN cutover 生产收口（执行事实回填 + 工具固化）（✅ 2026-09-16——分支 `ops/m14-38-livekit-lan-cutover` 基于 `main@902dca2`（PR #114 merge），本 Claude 开发回合独占 worktree 单 local commit 不 push。**生产执行事实（supervisor 执行，本回合零生产操作仅记录）**：生产彩排栈 LiveKit 信令/媒体面已切本机 LAN IP `192.168.8.3`——`infra/env.production-recovery`（gitignored）原子更新 `AIOS_LIVEKIT_BIND_IP=192.168.8.3` + `AIOS_PUBLIC_LIVEKIT_URL=ws://192.168.8.3:7880`（`AIOS_BIND_IP` 未动仍 `127.0.0.1`——信令/媒体面独立绑定即 M14-37 交付的能力）；切换前备份 `artifacts/ops/livekit-cutover/20260916-122542-env.backup`；最小范围重建仅 api（`b3e62b355703`）/livekit（`b21a1802e4ae`）两容器，web/redis/postgres/minio 未触碰，六容器 healthy；API 实测 `ws_url=ws://192.168.8.3:7880`；**真实默认浏览器 3/3 通过**（`AIOS_LIVEKIT_BROWSER_LOOPBACK` default 模式绝不注入 loopback flag——M14-35 遗留 loopback 媒体面间歇性 ICE 失败随之收口），证据 gitignored `.verify/m14-38-production-lan-default-run1..3`；切换后只读监控 `overall_status=ok` 34 ok/0 warn/0 critical（证据 `.verify/m14-38-production-monitor-post-cutover`）（本机证据，不入库）。**代码收口（worktree 交付，开发验证为 FakeRunner 契约测试；cutover 工具交付后经 supervisor 两阶段真实 Docker 验收——首轮 apply 缺 --no-deps 暴露依赖隔离缺陷（compose 连带重建 minio 因 aios/minio 镜像缺失失败，六容器原样 healthy；env 采纳第九键 AIOS_BIND_IP 后 plan 9/9），修复补 --no-deps 后 20260916-181457 apply 成功——api 与 web/redis/postgres/minio 容器 ID 不变、livekit 重建 `49935f127ca0` healthy、复核 pin 9/9，默认浏览器验收 `.verify/m14-38-production-lan-default-r4-post-nodeps`（本机证据，不入库） 通过）**：① `infra/verify_web_livekit_client.py` LiveKit 信令探测去硬编码——旧版 preflight 硬编码探测 `http://127.0.0.1:7880` 在 LAN 拓扑下必误报，现改「契约派生优先 + 显式 override 严格校验」：默认由登录后 `POST /api/v1/voice/token` 响应 ws_url 派生同源健康 URL（与浏览器实际地址同源，不重造第二事实源；loopback/LAN 两类拓扑零改动覆盖），`AIOS_PUBLIC_LIVEKIT_URL` override 仅 ws/wss + 非空主机名、空串/非法 ENV-BLOCKED fail-closed，契约测试 72/72；② 三拓扑键纳入 production recovery pin（`PIN_KEYS` 六→九键：`AIOS_BIND_IP`/`AIOS_LIVEKIT_BIND_IP`/`AIOS_PUBLIC_LIVEKIT_URL`——compose 缺省回落链会把 LAN 拓扑静默重建回 loopback，不 pin 即防漂移缺口；在线事实取 api 容器 env 与 `docker port livekit 7880` 宿主绑定段，空串也是事实；输出恒仅键名），`.example` 模板同步九键，契约测试 53/53；③ 新工具 `tools/ops/livekit_lan_cutover.py`（533 行）+ 契约测试 29/29——把 supervisor 手工切换固化为可重复 runbook：plan 只读 delta 预览（main 级恒零文件系统写）/ apply（gate→备份+sha256→原子更新仅拓扑键→compose config 校验失败即恢复零重建→up -d --no-build --no-deps 仅 api livekit（--no-deps 隔断 compose 依赖解析，绝不连带重建 depends_on 依赖）→九键复核必须全绿）/ rollback（伴生 sha256 校验先行——-env.backup→-env.sha256 推导，缺失/格式非法/文件名不匹配/哈希不匹配任一即拒绝且零副作用：不读 pin 值/不建 safety 备份/不调 Docker/不写 env→备份九键校验→回滚前快照→原子恢复→同样最小范围重建+复核）；执行门 `--confirm-rebuild rebuild-api-livekit` 精确值；源码契约锁定绝不 stop/rm/kill/down/restart/reset/--build、绝不触碰 web/redis/postgres/minio、secret 永不落日志。边界：`production_recovery --dry-run` 仍被 MinIO 缺镜像阻塞（M14-23 既有，未被本次改变）；`production_ready=false` 不变；远程设备/跨 NAT 仍属 M10-05 TURN 后备域。证据 `docs/evidence/m14-38-livekit-lan-cutover/README.md`）
- [x] M14-39 production_recovery 健康栈跳过 up + up 前本地镜像预检（恢复边界固化）（✅ 2026-09-16——分支 `fix/m14-39-recovery-minio-preflight` 基于 `main@7f1fe91`（PR #115 merge），本 Claude 开发回合独占 worktree 单 local commit 不 push。M14-38 记录在案的诚实边界「`production_recovery --dry-run` 仍被 MinIO 缺镜像阻塞」收口：生产栈六容器均 healthy，而本机缺 M14-13 自建镜像 `aios/minio:RELEASE.2025-10-15T17-29-55Z`（registry 不可拉取）——旧 dry-run 语义 pin 9/9 后无条件 `up -d --no-build --dry-run` 计划 Recreate api/livekit/minio 因缺镜像 rc=1，把「栈已健康」误报为恢复失败；手工验证 no-recreate+pull never 可 rc=0 但隐藏计划重建，不采纳。修法：① pin 通过后 up 前只读 stack health 快照——六服务全 healthy/running 时 dry-run 与 enforce **一致跳过 compose up**（输出「健康栈无需 up」，继续语音调和与最终判定；startup recovery 恢复健康、不做部署/config drift 收敛，拓扑变更由 M14-38 工具显式执行）；② 非全健康保留原唯一 up 语义 `up -d --no-build`（dry-run 加原生 `--dry-run`）——不加 `--no-deps`/`--no-recreate`、不隐藏漂移（与 M14-38 cutover 最小范围重建分工）；③ up 前只读本地镜像预检（仅 up 路径）：`LOCAL_BUILD_IMAGE_REFS`（与 compose `image:` 锚点契约测试交叉锁定）逐个 `docker image inspect`（零 pull/build/stop/restart）——缺失且栈非全健康 → 固定词汇 `minio-local-image-missing` fail-closed（enforce 立即退 1、dry-run 退出码镜像 enforce 拒绝，绝不 pull/build）；④ 健康栈跳过 up 即不触发预检。PIN_KEYS 九键/pin 语义/单文件纯标准库/Runner 注入/M14-38 复用面零改动。TDD 先 RED 后 GREEN：test_production_recovery.py +10 项（双模式健康跳过、唯一 up 语义、MinIO 缺镜像 fail-closed 双模式、健康栈+缺镜像仍 OK、快照/预检只读、常量与 compose 锚点交叉锁定、gaps 纯函数、M14-38 不回归），源码契约禁词扩展。真实验证全程只读：主仓 venv dry-run **exit 0**（pin 9/9、六服务健康快照、零 up 构造、funasr/cosyvoice leave、最终 OK——旧语义同栈将 rc=1）；前后 `docker ps` 六容器 ID/时长/状态完全不变；只读实证本机确缺 aios/minio 镜像；聚焦 92 passed（63+29）、全量 services/api **2929 passed/0 failed/33 skipped**（3:42）、ruff/py_compile/`git diff --check`/secret 扫描全过。诚实边界：minio 自建镜像仍未本机构建/采纳（栈真实非全健康需重建 minio 时仍 fail-closed，人工构建+数据卷属主迁移另办）；fail-closed 真实 Docker 路径与 enforce 真实执行未在本机触发（契约测试双模式覆盖）；`production_ready=false` 不变。证据 `docs/evidence/m14-39-recovery-healthy-skip/README.md`）
- [x] M14-40 MinIO 本地镜像采纳预检工具（build/smoke/preflight 三模式）（✅ 2026-09-16——分支 `ops/m14-40-minio-local-adoption` 基于 `main@0e4f5c5`（PR #116 merge），本 Claude 开发回合独占 worktree 单 local commit 不 push，零 Docker/生产操作。M14-39 遗留「minio 自建镜像仍未本机构建/采纳」的接续第一切片：交付 `tools/ops/minio_image_adoption.py`（纯标准库）+ `services/api/tests/test_minio_image_adoption.py` 120 项契约测试。三模式各默认 plan 零执行，真实执行需 `--execute` + 模式专属精确确认短语（EXECUTE MINIO IMAGE BUILD / EXECUTE MINIO IMAGE SMOKE / EXECUTE MINIO PREFLIGHT）：build=恰好一次 docker build（只构建 compose 锚定 `aios/minio:RELEASE.2025-10-15T17-29-55Z`，pin commit 四处交叉锁定；可选 `AIOS_MINIO_BUILD_HTTPS_PROXY`（socks5h/socks5/http/https + host[:port]，端口 1–65535 语义校验）只传 Docker 预定义 HTTPS_PROXY build arg——零 GOPROXY/Dockerfile/pin 改动）；smoke=严格 `aios-m14-40-` 前缀一次性容器/卷 + loopback 19000/19001 + uid 1000 探针 + finally 精确清理恰两名（清理失败即整体失败）+ 绝不读 env secret；preflight=只读生产盘点（镜像元数据与运行时 uid/版本、compose/Dockerfile 锚点、六容器健康、生产卷 driver/size/递归 UID 普查——卷探针恒 `:ro` 挂 `--network none` 一次性 `--rm` helper，绝不写生产卷），采纳判定 fail-closed：镜像缺失/user/entrypoint/version 不符/卷属主非 uid 1000 或普查不确定/栈非全健康 → adoption=blocked。生产面恒只读（`--project` 仅 aios-m14-03-production-rehearsal；零 compose mutation/pull/stop/restart/remove/exec/env-secret-read）；每个 docker argv 固定结构白名单，偏离执行前拒绝；报告 schema v1 JSON+MD 落 gitignored `.verify/artifacts/m14-40-minio-image-adoption/`（本机证据，不入库）；退出码 0 成功/2 一切失败（fail-closed 统一）。真实构建尝试如实入档：2026-09-16T12:51:06Z 无代理直接构建 468.7s 于 Go module 拉取阶段失败（proxy.golang.org connection refused，docker build rc=1——gitignored build-20260916-125106.json/.md），代理重试路径已备；真实代理构建、smoke、preflight、push/PR/CI 待 supervisor 执行，不宣称通过。验证：全量 services/api 3045 passed/33 skipped、聚焦 120 passed、邻居复验 91 passed/3 skipped、ruff/py_compile/`git diff --check`/secret 扫描/端口穷尽检查全过。边界：adoption=pass ≠ 生产就绪（`production_ready=false` 不变）；不把自建镜像采纳进生产、零数据迁移——minio-data 卷 root→uid 1000 一次性迁移 + `up -d --no-build` 固化为后续受控任务。证据 `docs/evidence/m14-40-minio-local-image/README.md`）
- [x] M14-41 MinIO 生产数据卷属主采纳工具（root → uid 1000，plan/execute/rollback）（2026-09-17——M14-40 记录的「minio-data 卷 root→uid 1000 一次性迁移」接续切片：交付 `tools/ops/minio_volume_adoption.py`（纯标准库）+ `services/api/tests/test_minio_volume_adoption.py` 契约测试。三阶段各产 JSON+MD 报告：execute/rollback 需精确确认短语；chown 前强制 tar + SHA-256 + manifest 备份；rollback 先校验备份工件与镜像 ID（不符即 image-id-mismatch 拒绝）再停止/恢复；仅 MinIO 容器被停止/重建，其余五容器只读基线采集；一次性 helper 容器 `--user 0:0` + 最小化挂载，完成后销毁；停止容器前 compose/env 元数据门禁（--env-file + --profile local）；一次性 helper 与工件路径全部 fail-closed（含符号链接组件检查）；argv token 白名单（未知参数一律拒绝）。验证：卷采纳套件 106 + 镜像采纳套件 127 + Codex 合并 233 passed，ruff/py_compile/`git diff --check` 干净。开发全程零 Docker/零生产（mock 契约测试）。**生产采纳已闭环（2026-09-17）**：已随 PR #118 合并 main `5bc74c4`（合并前跨平台测试修正，PR CI run `35172658746` 五 job 全部通过；本地 Windows 卷+镜像组合测试 233 passed）；合并后 main 真实 plan exit 0；真实 execute stamp `20260917-020446` 于 2026-09-17T02:05:03Z 判定 pass——root 普查迁移 uid 1000、备份 `minio-data-backup-20260917-020446.tar`（57344 bytes，SHA-256 `c56298300087f1493f59c257f9f65206231aca10c82a4c7f35a6f3806f8a38b8`）tar/.sha256/.manifest/report 工件齐备、MinIO 以容器 `8e4f3d855ffb` 重建（本地 pin 镜像 `sha256:0f1c79afdb0b5fcdd49e385c46bca065f97cdd89917522593b84436a2e61bcd6`）healthy、API `b3e62b355703`/Web `5be2e19db2e7`/LiveKit `49935f127ca0`/Postgres `d17d5a93a079`/Redis `89f3ed0fd02a` 容器 ID 不变 healthy；采纳后 M14-40 preflight stamp `20260917-020606` 全部检查通过（采纳边界解除）；采纳后 `production_recovery --dry-run` exit OK（compose config OK、pin 9/9、六服务 healthy、健康栈跳过 up、FunASR/CosyVoice managed-running health 200 未触碰）。rollback 未在真实生产演练；execute pass 与 preflight pass 不等于 production_ready，`production_ready=false` 不变。证据 `docs/evidence/m14-41-minio-volume-adoption/README.md`）
- [x] M14-42 生产审计链初始锚定记录（docs-only 回填）（✅ 2026-09-17——分支 `docs/m14-42-audit-anchor-record` 基于 `origin/main@8172229`（PR #119 merge），本 Claude 开发回合独占 worktree 单 local commit 不 push，零代码/零测试/零生产操作——只把 supervisor 已执行的生产审计链初始锚定事实入库（工具为已在 main 的 M10-06 `services/api/app/ops/audit_chain_anchor.py`，Alembic `0027_audit_chain` 生产 current==head）。supervisor 事实链（UTC）：02:28:14Z audit-chain-anchor dry-run valid（DB 链 0 entries / 0 audit rows 全零 genesis，提案 sequence 0 创世锚、未写入）；02:28:50Z `--yes` 写入库外锚文件（生产侧 `/tmp/aios-audit-anchor.jsonl`）——anchor_hash `59c672b9be0ea82dddd0d01e2f899b217674a4796b4f91f2381900e0af627c02`（anchored_at `2026-09-17T02:28:50.131481+00:00`，schema_version 1 / sha256，head 与 previous 均为 genesis 全零常量）；02:29:48Z production-preflight post-migration 只读复核 5/5 pass、0 fail / 0 pending / 0 not_configured（exit 0，工件 generated_at `2026-09-17T02:30:16.065512+00:00`），治理三项计数均为 0（unowned_non_seed_papers / course_generation_null_owner_drafts / variant_question_null_owner_drafts）；写入后 verify-only 复核 up-to-date、problems=[]。入库证据 `docs/evidence/m14-42-audit-chain-anchor/audit-anchor.jsonl` 原样复制（354 bytes，SHA-256 `d2bfd877aa94632e6f68932a4d4bef8d963a6eb61aca12de6429c5fb7873aa4e`，仅 schema/algorithm/sequence/hash/time 字段无敏感值）+ 同目录 README（verify-only.json 与 production-preflight.json 留 gitignored 不入库）。诚实边界：本回合零生产操作，只记录 supervisor 已执行事实；tracked anchor + merge commit 只能作为 Git 库外见证 / 哈希存证，不等同严格 WORM / 对象锁 / 离线介质，专项归档仍开放；provider 冒烟与发布审批仍未完成；`production_ready=false` 不变。证据 `docs/evidence/m14-42-audit-chain-anchor/README.md`）
- [x] M14-43 审计锚点 WORM 归档工具（✅ 2026-09-17 开发切片——分支 `ops/m14-43-audit-worm-archive` 基于 `35c0875`（M14-42 docs commit），本 Claude 开发回合独占 worktree 单 local commit 不 push，零真实 S3/零生产操作。M14-42 记录的「锚文件严格 WORM 归档仍开放」接续切片：交付 `tools/ops/audit_anchor_archive.py`（单文件纯标准库）+ `services/api/tests/test_audit_anchor_archive.py`。三命令 `preflight` / `archive` / `verify`，退出码统一 0 成功 / 2 一切拒绝（fail-closed）：preflight 零写——本地锚链完整校验与 M14-42 生产端 `audit_chain_anchor` 同契约（sequence 非负严格递增允许跳号、anchored_at ISO-8601、anchor_hash 重算、genesis 常量、symlink 拒绝）+ endpoint 公网必须 HTTPS / loopback+RFC1918 可 HTTP / userinfo 内嵌凭据拒绝 + bucket 存在/versioning `Enabled`/Object Lock enabled；archive 三道参数门（确认短语 `EXECUTE AUDIT ANCHOR WORM ARCHIVE` 一字不差 + 仅 COMPLIANCE 不实现可绕过的 GOVERNANCE + tz-aware 严格未来 retain-until，缺一零执行零报告）、对象 key 内容寻址 `audit-anchor/<sha256>/audit-anchor.jsonl`（已存在字节不符 fail-closed、字节相符核验 retention 后绝不覆盖；新对象恰一次 put_object（x-ndjson + SHA-256 checksum），put 后重读字节与元数据任何漂移 fail-closed）；verify 按归档报告 version 定向 head/get + `.json.sha256` sidecar 哈希核验 + 报告绑定当前调用事实（跨 bucket/endpoint 或失败归档报告一律拒绝）+ 逐字节 SHA-256/version ID/COMPLIANCE/retain-until/content-type/size 精确核验。安全纪律：S3 凭据只认 `AIOS_AUDIT_ARCHIVE_ACCESS_KEY` / `AIOS_AUDIT_ARCHIVE_SECRET_KEY` 环境变量（绝不接受 CLI 值、绝不记录其值）；S3 API 白名单仅 read/head/put 六方法（head_bucket / get_bucket_versioning / get_object_lock_configuration / head_object / get_object / put_object），零 delete/copy/create-bucket/put-bucket-config（源码契约测试锁定），绝不删除、绝不覆盖任何已归档对象；报告原子写 gitignored `.verify/artifacts/m14-43-audit-worm-archive/`（字节模式写盘防 Windows 行尾翻译破坏 sidecar 哈希、endpoint 只记 host、redact_secrets 终防线）；S3Client/FS/Clock/env 全注入零网络，boto3 仅真实适配器工厂内懒导入、hex SHA-256 → base64 只在 boto3 边界转换。验证（全零网络）：TDD RED 39 failures 先行，supervisor R1 11 项修正全落实；聚焦 **151 passed** + 邻居 audit_chain_anchor/release_readiness **90 passed / 3 skipped** + ruff（含 RUF059/UP012/BLE001 显式复核）/py_compile/`git diff --check`/diff secret 扫描全过。**诚实边界：纯开发验证（注入 Fake 契约测试）——零真实 WORM 归档执行（M14-42 创世锚未被归档动作触碰、未连接任何真实 S3）；真实 preflight/archive/verify 由 supervisor 在获准窗口执行；离线介质第二副本与定期归档调度仍属运维动作；`pass` ≠ production ready，`production_ready=false` 不变**。证据 `docs/evidence/m14-43-audit-worm-archive/README.md`）
- [ ] M14 下一生产阻塞点（**M14-23 restart 增量语义已合并 main 并经真实调度两轮验收闭环（PR #100 merge `6efcdfd`；18:00/18:15 自然调度 37 连 warn 首轮恢复 ok 并保持）——监控语义面收口，剩余为接入与长稳面**；**M14-24 已修 cosyvoice 健康面并经受控生产验收闭环（PR #102 merge `165ca5c`：受控重启 PID 19132 运行合并后代码、真实 TTS 冒烟、合成负载 28 并发探针零非 200、自然监控 00:00/00:15 两轮 ok）——funasr-health 上游事件循环阻塞未修为已知残余风险（ASR 负载期仍可能 warn/incomplete，属预期非回归），后续授权后评估上游跟踪或 health facade；验收重启过程暴露的功能切片 M14-25（CosyVoice bootstrap 离线重启不幂等——模型缓存完整仍强制 pip 联网，PyPI 不可达时新进程无法启动，PID 18447 实证）**已随 PR #104 合并 main 并经受控生产验收闭环（merge `d54ad5b`：offline fast path 重启命中、零网络安装/零模型下载、稳态健康、主 API TTS 成功——12:00 自然监控 failed 如实记录，验收范围仅重启幂等）**。**新生产阻塞（2026-09-14 12:00–13:30 七轮自然监控同构实证、13:45 轮仍同签名）：Windows→WSL loopback/relay 稳定性——Windows 侧 8010/8011 listener 由 wslrelay.exe PID 17936 持有（listener 启动 2026-09-12 20:44:46，同一实例跨 M14-24/M14-25 两次故障窗口在场），`wsl.exe` 管理面间歇 `WSL/Service/0x8007274c`/`TimeoutExpired`；funasr/cosyvoice 两 loopback 端点持续 5s 超时致 pipeline overall failed、history/insights 连续 skipped（每轮六容器与 Web/API 正常、WSL 内部 FunASR 探针曾 200、CosyVoice PID 26008 持续存活、Windows 侧曾短暂恢复 200——非引擎本体死亡；非 M14-25 回归，M14-24 时点已有同类先例）→ M14-26 已交付建议②的健康路径旁路（WSL 内双端口只读窄代理 18010/18011 + Windows 侧受控生命周期控制器——已随 PR #106 合并 main，merge `ec60a093`）；M14-27 监控语音健康来源切换已随 PR #107 合并 main（merge `d19c296`）；**M14-28 受控生产验收已在 PR #108 merge `1b6d862` 上整体复跑 9/9 PASS（2026-09-15：受控 start argv 恒传精确 status 文件、PID 703/复启 701、bind 172.25.7.64、18010/18011 单属主 listener、502 如实透传、幂等、精确回收 stop、伪造 PID 867 fail-closed 拒绝零信号、真实只读监控管道以 `voice_health_source=sidecar` 从 canonical manifest 派生端点完成完整采集——M14-26→28 链（sidecar→manifest→monitor）端到端 live 验证，③ 监控端点切换到 sidecar 旁路已收口；窗口内 FunASR/CosyVoice 停机、两 voice 端点 502 如实致 monitor 2 critical/exit 2、pipeline overall failed——环境真实状态与 fail-closed 语义，非 M14-28/M14-29 失败；证据 `docs/evidence/m14-28-voice-health-production-cutover/README.md`）**；funasr 上游事件循环阻塞残余风险仍未修，sidecar 有界透传上游状态。仍开放：① relay 稳定性（wslrelay/WSL management 面修复或替代转发路径——监控侧已由 sidecar 旁路绕开，不再阻塞 history/insights）；**语音引擎受控启动与监控全绿复验已闭环（M14-31：2026-09-15 受控 start 双引擎达健康、sidecar 回升 running-healthy、单轮只读监控 34/0/0 全绿、Codex 独立验收 PASS——证据 `docs/evidence/m14-31-voice-engine-recovery/README.md`；单轮全绿不证明长期稳定性）；真实端到端语音链路（ASR/TTS）adapter 冒烟已闭环（M14-33：2026-09-15 一次性真实 adapter 冒烟 PASS 5/5——ASR `local-funasr` 2900ms 非空中文转写、TTS `local-cosyvoice` 27066ms/241964B RIFF/WAV、三进程 PID 与健康前后不变、tracked clean、Codex 独立验收亦 PASS——证据 `docs/evidence/m14-33-real-voice-e2e-smoke/README.md`；单次/单样例/单文本口径）；下一方向：恢复后持续稳定性观察（更长时间窗口的调度连续性与增量语义观察）与真实客户端/LiveKit 会话剩余面、移动端录音播放、长稳（soak）/并发负载、真实客户端负载形态——其中「真实浏览器客户端 + LiveKit」连接第一切片已在受控条件下闭环（M14-35：2026-09-16 R2 修订——当前 LiveKit 以 --node-ip 127.0.0.1 通告媒体且 UDP 仅绑 loopback，Chromium/WebRTC 默认不收集 loopback ICE candidate，默认直连拓扑存在间歇性 ICE 失败：Codex 独立默认拓扑首跑 connect 失败 `could not establish pc connection`、同构建复跑 12/12——拓扑级不确定，非可忽略抖动；验收脚本 R2 起 Chromium 显式加 `--allow-loopback-in-peer-connection` 受控条件（生产用户浏览器默认不具备），gitignored `.verify/m14-35-web-livekit-client-r2/`（本机证据，不入库） 受控连跑 run1/run2 通过、run3 connect 步失败、run4/5/6 复跑连续三次通过——末段连续 3/3 为受控拓扑验收通过，非默认浏览器直连稳定性；通过时 token/Room.connect/数据通道/麦克风音轨发布/退出清理五步全 passed（每次检测唯一随机房间，消除固定房间并发互听）、ws_url=ws://127.0.0.1:7880、DOM 无 JWT、检测窗口 console 零错误硬断言；**新生产阻塞项：默认拓扑稳定化需 LAN/TURN/显式绑定（node-ip 与 UDP 绑定面）独立设计改造与验收——已由 M14-37 交付（2026-09-16：验收工具默认/受控模式严格开关 + `AIOS_LIVEKIT_BIND_IP` 媒体面独立绑定 + fail-closed 暴露校验 + 真实默认浏览器 8/8 连跑通过、受控回归 1/1、非法值 fail-closed 探针——证据 `docs/evidence/m14-37-livekit-default-topology/README.md`；剩余：运维显式执行 LAN 绑定切换与切换后默认拓扑复验——**已由 M14-38 于 2026-09-16 执行闭环**（LAN IP `192.168.8.3` 切换 + 最小范围重建 api/livekit + 真实默认浏览器 3/3 + 切换后监控 34 ok/0 warn/0 critical + 九键 pin 防漂移 + cutover/rollback runbook 工具固化——证据 `docs/evidence/m14-38-livekit-lan-cutover/README.md`），远程设备/跨 NAT 仍属 M10-05 TURN 后备域）**；连接诊断切片口径，完整 ASR/TTS 会话/远端订阅/多人/重连/长稳仍开放；证据 `docs/evidence/m14-35-web-livekit-client/README.md`；均既有未决项口径，单次 adapter 冒烟与单次连接切片不覆盖）**。GitHub Actions 外部故障恢复（PR #78/#79/#80/#81/#83 等多轮 0-step 形态失败——**PR #85 起 CI 已恢复真实运行且全绿**，持续观察）、长稳/并发 soak 的剩余面（M14-11 已闭环有界本地彩排：三轮零失败；**未决**：>60s 长稳、真实客户端负载形态、跨机）、真实客户端验收、监控/告警收口的剩余面（M14-12 已交付采集工具并完成首次单次真实只读监控；M14-13 已交付历史索引/有界留存/趋势摘要工具并完成**首次真实历史构建**（canonical 单工件、回填回合独立执行、两遍逐字节相同）；M14-14/M14-21 已交付 monitor→history→insights 三步组合管道 + 计划任务 readiness 管理器 + 静默入口，**M14-22 已验收：真实计划任务三步持续执行（12:30 与 12:45 两轮全 ok、Last Result=0）与 insights 两轮产出/刷新**；**M14-23 已合并并验收：restart 增量语义经 18:00/18:15 两轮自然调度验证（37 连 warn 首轮恢复 ok、增量/事件/恢复计数全 0）**；**未决**：外部告警接入、指标时序存储/查询、阈值随时间的标定、跨机监控、更长时间窗口的调度连续性与增量语义观察（重建/重置/baseline-missing 路径真实触发未发生））、MinIO 镜像停发后的长期替代评估（M14-13 CI R2 已改本地自建 pin 源码镜像；M14-38 记录的「恢复 dry-run 被本机缺自建镜像阻塞」已由 M14-39 于 2026-09-16 收口（健康栈跳过 up + up 前只读预检 fail-closed，真实只读 dry-run exit 0——证据 `docs/evidence/m14-39-recovery-healthy-skip/README.md`），本机自建镜像构建与生产采纳（minio-data 卷属主迁移）已由 M14-40/M14-41 于 2026-09-17 闭环（PR #118 merge `5bc74c4`、真实 execute pass、采纳后 preflight 全过与 recovery dry-run OK），**未决**：Garage/SeaweedFS/Ceph RGW/托管 S3 评估，见 `docs/evidence/m14-13-minio-selfbuild/README.md`）、治理审计链初始锚定缺口已由 M14-42 于 2026-09-17 收口（supervisor 执行 dry-run valid + `--yes` 写入 sequence 0 创世锚 anchor_hash `59c672b9…7c02` + preflight 5/5 只读复核，锚文件与事实入库 `docs/evidence/m14-42-audit-chain-anchor/`；锚文件 WORM 归档工具已由 M14-43 于 2026-09-17 交付（fail-closed 三命令 + S3 对象锁 API 白名单，纯开发验证零真实执行）；真实 WORM 归档执行已由 M14-44 于 2026-09-17 真实闭环（MinIO Object Lock 桶 `aios-audit-worm` COMPLIANCE 归档 + verify pass）；离线介质第二副本已由 M14-49 于 2026-09-18 以**独立物理盘在线副本**形态闭环（G: 独立 Disk 1、preflight/copy/verify 三步 pass——非真正断开/可移动/离站介质，证据 `docs/evidence/m14-49-audit-worm-offline-execution/README.md`）；**未决**：真正离线/离站介质副本与定期审计锚定/归档调度（锚链仅 sequence 0）仍开放；provider 冒烟与发布审批仍未完成）、真机/跨机复现、AGC 签名发布与真机发布链——授权评估前不动工；原列「M14-09 合并后生产 env 补键与首次 Web-only 升级演练」已由 M14-10 完成销项；production current-main 最小化切换已由 supervisor 于 2026-09-19 执行并由 M14-61 回填证据——生产 API/Web 切至 `m14-60-production` 镜像（tag+digest 双锚）、新容器 healthy、postgres/redis/livekit/minio 未动、端点 9 URL 全 200 与未认证 POST 401、真实浏览器验收、恢复编排只读干跑 OK（pin 9/9、stack 6/6）、生产监控 34/0/0（03:05 固定源快照口径、非持续状态）、审计归档 readiness fresh，证据 `docs/evidence/m14-61-production-current-main-cutover/README.md`（切换为运行时操作、非发布审批）；v0.1.0 local Release Candidate 已构建并经独立文件级验收回填（M14-63：RC workflow run `35425921605` success、artifact `release-candidate-v0.1.0` 197,012,661 bytes 逐档哈希锚定（外层 SHA-256 `097b324a…c46b0` 与 GitHub API digest 互证一致）、独立 verify 6/6 pass 未加载镜像——workflow artifact 非 GitHub Release、无 registry push / git tag / 发布审批，local RC 非 production readiness 不授权部署，证据 `docs/evidence/m14-63-release-candidate-verification/README.md`）；第二次 production current-main 最小化切换已由 supervisor 执行并由 M14-69 回填证据（canonical main `99bcd4fe`（PR #154 merge）tracked-clean 构建 `m14-69-production` API/Web 镜像 tag+digest 双锚、compose 仅重建 api/web 且新容器 healthy、postgres/redis/livekit/minio/searxng 容器 ID 未动、切换前后 6 URL 端点全 200 + 匿名写 401、真实 Chromium 双视口零错误零溢出、恢复编排只读干跑 pin 9/9 + 6/6 healthy，运行时 version `not_available` 为 `.git` 有意不入镜像的预期——源头证明=canonical 构建+digest，证据 `docs/evidence/m14-69-production-current-main-cutover/README.md`（切换为运行时操作、非发布审批））；第三次 production current-main 最小化切换已由 supervisor 执行并由 M14-70 回填证据（canonical main `976798f`（PR #156 merge）切换前后 git HEAD tracked-clean 双锚、构建 `m14-70-production` API/Web 镜像 tag+digest 双锚、compose 仅重建 api/web 且新容器 healthy、postgres/redis/livekit/minio/searxng 容器 ID 未动、七容器全绿、匿名 6 GET 200 + 写 401、真实 Chromium 双视口验收 PASS、恢复编排只读干跑 OK（pin 9/9、6/6 healthy 跳过 up）、生产监控一轮 34/0/0、源证据 MANIFEST 35 条目独立核验一致，Web 镜像内容与 M14-69 字节等价（构建区间 `99bcd4fe..976798f2` apps/web 零改动+BuildKit 缓存命中），证据 `docs/evidence/m14-70-production-cutover/README.md`（切换为运行时操作、非发布审批））；其余未决项全部保留——真实 provider 凭证与冒烟、soak 长稳证据、release readiness / cutover 正式证据、Harmony 真机收口（无签名 HAP、无可读签名验证报告、无非 loopback 物理目标——授权评估前不动工）；全局 `production_ready=false` 不变）


## M16 学习效果引擎（升级方案 2026-10-22）

> 主线：从工程成熟走向可验证学习效果。方案文档：`docs/audit/2026-10-baseline.md`
> §6；状态语义分离——「实现状态」（代码在）与「验证状态」（证据在）分开记录于
> `docs/LEARNING_EVIDENCE_STATUS.md`。

- [x] Phase 0 基线审计（M16-000,PR #429：功能矩阵/门禁取证/P1-P3 缺口）
- [x] Phase 1 学习合同与 Sprint 状态机（M16-001：LearningContract/Sprint/
      LearningEvent 三表迁移 0033；状态机 11 阶段单向链+暂停/恢复+幂等；
      API /api/v1/learning/*；域层穷举转换测试+API 契约测试 13 项）
- [x] Phase 2 诊断测验与掌握度 MVP（M16-002~004 已交付：Attempt 证据五元组/ConceptMastery 六态规则链/等值题库——掌握度模拟效度 AUC 0.913 进 CI 门禁）（Attempt 证据：信心/耗时/提示/独立/迁移；
      ConceptMastery 可重算证据状态机；等值题）
- [x] Phase 3 教学微循环与自适应练习（M17 微循环：最弱概念优先/定向练习单题流/迁移检验——App/Web/Harmony 三端作答闭环）（先尝试后解释/worked example/渐隐/
      交错/错误类型重教）
- [x] Phase 4 48 小时 Sprint 编排（M16-001 11 阶段状态机+暂停恢复+幂等+诚实报告；M15-018 任意主题 LLM 动态课程）（四模式/恢复/诚实报告）
- [x] Phase 5 来源 RAG 与概念图谱证据（M18 内容供给：私有导入分片/章节树/概念两态确认/DAG 桥；检索经 chunks.search_text）（复用 SearXNG/MinIO）
- [x] Phase 6 FSRS 间隔复习 adapter（py-fsrs 6.3：复习队列/到期调度/attempt 绑定真实作答；三端复习作答）（复习完成与真实作答绑定）
- [x] Phase 7 学习效果评测黄金集（M21 审计深度化：等值前后测黄金集/CTT r_pbis/元认知 gamma 0.19 基线/效应量对照检索练习 g≈0.5-0.7——docs/LEARNING_EFFECT_AUDIT.md）（等值前后测/迁移/校准指标）
- [x] Phase 8 语音学习闭环分层验收（分层落地：服务端链路 LiveKit+FunASR 真实转写实证/Android 真机真语音/Harmony 8 命令 FSM+恢复槽；弱网/NAT/设备切换分层验收为持续运维显式项）

## 开放内容与参考对标（2026-12-06）

> 背景：用户 2026-12-06 提出参考一批开源项目与 K12 开放课程资源来优化砚席。本节记录
> 核实后的结论、已落地的改动和待决事项。许可证与条款的事实依据见
> `docs/delivery/09_SOURCE_REGISTER.md` §5–§6；入库建议初值见
> `docs/delivery/10_COURSE_SOURCE_SEEDS.md` 附录 A。

**参考清单更正**（逐项核实，依据见登记表 §6）：

| 类别 | 项目 | 许可证 / 模式 | 处理 |
|---|---|---|---|
| 错题本 | 小马错题本（fork 为 MIT；原仓库没有 LICENSE 文件） | 开源 | 功能参考 |
| 学习工作台 | DeepStudent | AGPL-3.0 | 功能参考，不复用代码 |
| 离线 OCR | Umi-OCR | MIT | 引擎同源（都是 RapidOCR 家族） |
| 闪卡复习 | Anki；py-fsrs | AGPL-3.0-or-later；MIT | 互操作目标；砚席的 FSRS 适配层用 py-fsrs |
| 专注屏蔽 | LeechBlock NG | MPL-2.0 | 引导文档里作为组合推荐 |
| 编程启蒙 | Scratch 3.0；Python；VS Code 源码 | AGPL-3.0 / Apache-2.0；PSF License Version 2；MIT | 学习资源；Scratch 有商标限制 |
| 专注屏蔽 | Cold Turkey | 非开源：免费版加 Pro 一次性买断 | 更正为「免费增值商业软件」 |
| 桌面管控 | FocusOn | 找不到权威项目 | 从清单剔除 |
| 视频播放 | VLC；PotPlayer | GPLv2；闭源免费软件 | — |
| AI 助手 | 豆包、讯飞星火 PC 版 | 专有免费客户端 | — |
| 家长管控 | Windows 家庭安全 | 系统内置，免费 | — |
| 错题采集 | AIMistakeTracker | 只有商店页面，许可未确认 | 不列为参考 |

**差距分析与决定**：

| 能力 | 参考项目的做法 | 砚席现状 | 决定 |
|---|---|---|---|
| 错题本 | 小马错题本、DeepStudent 都有 | 已交付（PR #536）：跨考试汇总、状态流转、筛选、CSV 与 Anki 文本导出、打印 | 已完成 |
| 复习调度 | 小马错题本用固定的艾宾浩斯间隔（1、2、4、7、15、30 天） | FSRS 适配层与 FSRS-lite 重放 | 保持 FSRS，不改回固定间隔 |
| 组卷打印 | 小马错题本：错题组成 A/B 卷，答案页可分离，存 PDF | 只有整页打印 | P3 |
| 导出格式 | 小马错题本：JSON、Excel、Word，整库备份 | CSV、Anki 文本 | P3：Excel 与 `.apkg` 牌组包 |
| 拍照录题 | 小马错题本走云端多模态模型识题；Umi-OCR 离线 OCR | 有「上传文档 → 解析 → 分片」的私有导入链，没有拍照录题入口 | P3：图片 → OCR（沿用 RapidOCR）→ 题目草稿 → 人工确认；默认不出站 |
| 教材阅读 | DeepStudent：PDF / Word / EPUB 阅读器，五色标注，出处回跳 | 有章节树与证据页码，没有阅读器内的标注回跳 | P3 |
| 作文批改 | DeepStudent：10 种量规 | 有主观题量规判分，没有作文专项量规 | P3 |
| 练习题型 | DeepStudent：13 种题型、9 种练习模式 | 教学微循环与定向练习 | 待评估：对照补题型 |
| 思维导图 | DeepStudent 有 | 有概念图谱与先修关系，没有图视图 | P3：概念图谱可视化 |
| 学习 Agent | DeepStudent：Agent 直接操作 12 个内置应用 | 确定性学习引擎加受控 AI（动态课程、量规判分） | 不做：定位不同 |
| 多厂商模型 | DeepStudent：15 个渠道加本地 Ollama | 设置页已有多厂商密钥管理；LLM 走 OpenAI 兼容端点 | 保持 |
| 数据存放 | DeepStudent：本地优先单机 | 自托管服务端，多端访问 | 保持 |
| 专注与屏蔽 | LeechBlock NG、Cold Turkey | 无 | 不做进产品：浏览器扩展已足够 |

**待办**：

- [x] P1 错题本（PR #536）
- [x] P2 K12 开放课程来源逐项核验并写入文档（登记表 §5、种子附录 A）
- [ ] P3 拍照录题：图片 → OCR → 题目草稿 → 人工确认后入学习库
- [ ] P3 组卷打印：从错题本选题，A/B 卷，答案页分离
- [ ] P3 导出：Excel（xlsx）与 Anki `.apkg` 牌组包
- [ ] P3 教材阅读器内的标注与出处回跳；作文批改量规；概念图谱可视化
- [ ] 错题本补缺：没作答的题不产生学习事件，目前不进本；Android 与 HarmonyOS 客户端入口
- [ ] 导航归并：一级入口 9–10 个，移动端底栏两行。产品决策，未擅自改
- [ ] 来源登记入库：按种子附录 A 的建议初值落 `Source` 记录（tier、license_state、last_verified_at），导入前逐项复核

**边界**：

- 许可会变：PhET、Illustrative Mathematics、Open Up Resources 都在 2024–2026 年对新版本收紧过许可。国家中小学智慧教育平台与 Khan Academy 的条款禁止抓取，只能做入口。
- 上表「砚席现状」只核对了代码与路线图的对应关系，没有重新做端到端实测。
