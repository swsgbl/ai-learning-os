# 项目进度台账

唯一进度真相源。每完成一个任务立即更新本文件，再 commit + push。
验收依据：docs/delivery/ 定版文档与 docs/delivery/11_IMPLEMENTATION_BACKLOG.md。

## 当前里程碑

经 M14-245 能力真相审计对账（基点 `748b522d`，证据
`docs/evidence/m14-245-capability-roadmap-truth/README.md`）：backlog
M0–M7 共 63 项任务中 **implemented 59 / partial 4**（M0-01 monorepo
编排、M0-03 API 可观测性、M1-04 多 parser、M4-09 客户端时延埋件）/
not-implemented 0。旧表述「M1 ✅ 8/8、M2 ✅ 11/11、M3 ✅ 7/7」为
过度声明（M1-04 实为 partial），已修正。**2026-10-07 M14-246 关闭
M0-03 三项缺项**（/readyz、结构化 JSON 日志、全局 exception handler，
21 项契约测试锚定），现行口径 **implemented 60 / partial 3**（M0-01、
M1-04、M4-09），M14-245 矩阵 M0-03 行已同步改判并保留审计基点注记。
**2026-10-07 M14-247 补上 M4-09 的 Web 客户端可测切片**（apps/web
voice-studio 浏览器真实边界 asr/tts 两处时延埋点 + 尽力而为上报
`POST /api/v1/voice/trace`，15 项 vitest 锚定）；M4-09 仍为 partial——
vad/llm/first_audio 在 Web 无可观测边界（LiveKit/服务端语音链未并入
同一 UI，矩阵缺口 3 未动），计数不变 implemented 60 / partial 3。
**2026-10-07 M14-248 补上 Web 侧服务端 VoiceSession 契约层**
（apps/web types + `api.voiceSessions` 八方法 + event_id 幂等
helper + 30 项 vitest 契约测试，snake_case 与 services/api
voice.py 一一对应，status 原词透传不推演 FSM）——仅契约层，
不接入不替换 voice-studio UI；缺口 3 收窄为「Web 契约层已备、
UI 未接入」，M4-09 与矩阵判定均不变（implemented 60 /
partial 3）。
**2026-10-08 M14-249 把 voice-studio 接入服务端权威
VoiceSession**（M14-248 契约层的第一个消费者：startExam 成功 →
create → resume 启动链；题面/状态/已提交答案/规范化结果/澄清/
报告全以服务端返回为准；TTS 分段真实完成才发 question_read/
options_read；语音/文字/选项点击统一走 /answers（event_id 网络
重试同键）；409 后 resume 重新对齐；REPORT_READY 后 submitExam+
权威语音报告；asr/tts trace 携带真实 session_id；客户端
parseSpokenAnswer 猜答案逻辑删除；27 项行为测试 + hygiene 等价
更新全绿）——缺口 3 进一步收窄为「权威链已接、IO 仍浏览器原生
（服务端 ASR/TTS/LiveKit 未进 Web UI）」，M4-09 仍 partial
（vad/llm/first_audio 无 Web 埋点），计数不变 implemented 60 /
partial 3。
**2026-10-08 M14-250 把 voice-studio 朗读链切到服务端 TTS 通道**
（新增 apps/web server-tts.ts——POST /synthesize → WAV 播放，
ended 才 resolve、失败如实可重试；providers 视图透出通道身份，
tone 降级如实标注；浏览器 speechSynthesis 退出朗读链，
listenOnce 听写保留；R1 修正移除客户端 tts 埋点——tracedSpeak
删除、朗读零 /voice/trace，tts 时延以服务端 /synthesize 自动埋点
为唯一权威；17+26 项行为测试 + hygiene 等价更新全绿）——
缺口 3 进一步收窄为「朗读已走服务端 TTS、听写仍浏览器原生
（服务端 ASR/LiveKit 未进 Web UI）」，M4-09 仍 partial
（客户端埋点边界仅 asr；vad/llm/first_audio 无 Web 埋点），
计数不变 implemented 60 / partial 3。
**2026-10-09 M14-251 把 voice-studio 听写链切到服务端 ASR 通道**
（新增 apps/web server-asr.ts——multipart FormData POST
/api/v1/voice/transcribe，服务端 TranscriptionOut 为唯一
transcript 权威；新增 wav-recorder.ts——getUserMedia +
MediaRecorder 录音、Web Audio 解码、本地重编码 RIFF/WAV
（PCM/mono/16-bit）、60s 上限、四路资源恒清理、录音期间麦克风
按钮复用为「停止并提交」；浏览器 SpeechRecognition（browser-
speech.ts）整体移除；asr 时延以服务端 /transcribe 自动埋点为
唯一权威——tracedListen 删除、客户端零 /voice/trace 请求；
supervisor review 两项修正 amend 回原提交（MediaRecorder 构造
失败释放音轨、multipart MIME 不依赖入参 Blob），34+116 项
focused 行为测试全绿）——缺口 3 进一步收窄为「读与
写均已走服务端 ASR/TTS（浏览器录音→WAV 上送桥接）、LiveKit
流式链（VAD/barge-in/pause/resume）未进 Web UI」，M4-09 仍
partial（客户端已无可上报边界——asr/tts 均以服务端自动埋点为
唯一权威；vad/llm/first_audio 无 Web 埋点），计数不变
implemented 60 / partial 3。
**2026-10-09 M14-252 把 voice-studio 语音输入升级为 LiveKit 管理**
（新增 apps/web livekit-voice-input.ts——首次语音作答懒连接：
session 绑定确定性房间（服务端 URL-safe 契约前置校验）→
api.voiceToken → Room.connect → 单本地音轨 publish，token 只作
connect 局部参数（state/错误零泄漏，sanitizeError 脱敏）；房间/
音轨跨题复用，utterance 用已发布轨录音（不再 republish），完卷/
unmount 经幂等 disconnect 收尾；wav-recorder 拆出提供流入口
recordAndEncodeWavFromStream，音轨所有权显式化（LiveKit 轨
utterance 完不停轨）；LiveKit 失败如实提示可重试，不静默回退
直接浏览器录音；19+28 项新/扩展行为测试 + hygiene 等价更新
全绿）——缺口 3 进一步收窄为「Web 输入传输已 LiveKit 管理、
服务端订阅/流式 ASR/VAD/barge-in/pause/resume 未接入
（utterance 录制仍整段上送 /transcribe）」，M4-09 维持 partial
（vad/llm/first_audio 无 Web 埋点），计数不变 implemented 60 /
partial 3。
**2026-10-11 M14-254 交付 LiveKit 输入真实浏览器验收 harness**
（voice-studio 增非敏感 DOM 契约属性 data-voice-studio/
data-mic-phase/data-voice-session-id；新增 infra/
verify_voice_studio_livekit_input.py——登录真实 UI → /voice/
<paperId> → 点语音作答 → recording（M14-252 语义下必经
token→connect→mic→publish）→ 停止 → 断言非空 WAV multipart 到达
/transcribe、token room 恰为 voice-<session_id>、DOM/报告零
JWT；全部复用 m14-35 harness 加固模式（PID 树回收/fake 麦克风/
分窗 console/契约派生探测；login-only 认证与落盘防线顺序
亦由 44 项零网络契约测试锚定——**本切片
仅交付 harness 与 mock 契约验证，真实栈运行保留给 supervisor，
未预声明任何真实运行结果**，产品能力与矩阵判定零变化）。

**2026-10-11 M14-255 交付服务端 LiveKit 订阅基础（域层
foundation）**（voice_tokens 新增 subscribe-only 内部角色
server-subscriber——恰好 join+subscribe，无发布/数据/管理/录制/
agent/hidden 权限，公开 /token 端点行为零变化（PUBLIC_VOICE_
ROLES）；新增域层 ServerVoiceSubscriber 单房间订阅控制器——
注入 token provider/Room 工厂/AudioStream 工厂/事件汇，start/stop
幂等、确定顺序清理（先流后房）、失败零活资源 + 安全类别 + 通用
净化消息、token 只在内存、帧直转不缓存、仅消费 audio 轨；20 项
fake-only 契约测试（含两项 RED 抽查与 supervisor 三项修正）+ 邻居
65 passed——**不是流式
ASR、不是运行时集成**：零 FastAPI 接线、零端点新增/改动、未连接
真实 LiveKit；运行时连接/流式 ASR/VAD/barge-in/pause-resume/缺口 3
关闭均未交付，计数不变 implemented 60 / partial 3）。

**2026-10-11 M14-256 交付 LiveKit Python runtime 适配层（async-
native，fake-only）**（依赖声明 livekit>=1.1,<1.2（realtime 发行
版，与 livekit-api 并列）；voice_subscription 演进 async-native
——connect/disconnect/close 均 Awaitable、事件经 ensure_future
dispatch、stop 清理顺序扩为任务→流→房、零 asyncio.run/嵌套循环/
线程桥；新增 voice_runtime.py 适配层——URL 留在适配器 token 单参
入控制器、AudioStream async 迭代消费任务帧直转不保留、SDK
TrackKind 归一化 audio/video/unknown、track 视图属性代理直通；
M14-255 全部安全/生命周期语义保持（20 项迁移 + 25 项 runtime
契约 + RED 抽查）；**fake-only 验证，零真实网络/服务**，无
FastAPI 接线、无 ASR/VAD/barge-in/pause-resume，计数不变
implemented 60 / partial 3）。

**2026-10-12 M14-257 交付 FastAPI 独立语音运行时管理器
（fake-only）**（新增域模块 voice_runtime_manager.py——
ManagedSubscriberLike async-native 最小协议（start/stop/state）、
validate_key 不透明键严格校验（strip 规范/无控制字符/≤128，绝不
解释为路径或 URL）、VoiceRuntimeManager 显式构造注册表（容量在
factory 构造之前检查、并发同键恰一实例、失败零残留、stop 幂等
确定性、fail-closed 清理失败绝不显示 active、白名单+截断+JWT
正则纵深净化的有界 snapshot；零全局态/零 asyncio.run/线程桥）；
36 项 fake-only 契约测试（含四项 RED 抽查与真实
ServerVoiceSubscriber 集成式验证；supervisor R1 四项修正——容量
预留含 pending、停止覆盖 pending 键、取消不破坏去重、异常链
抑制——已 amend）；**无 FastAPI 接线/无端点变更/零真实网络**，
计数不变 implemented 60 / partial 3）。

**2026-10-13 M14-258 交付管理器关闭/排空边界（fake-only）**
（voice_runtime_manager 保守扩展——显式 open/draining/closed
生命周期状态；start() 排空/关闭屏障（factory 构造之前拒绝，
closed 永拒、draining 临时拒）；stop_all() 排空屏障（共享排空
任务并发去重绝不双停、含 pending 键、finally 恢复屏障、正常
完成回 open）；close() 永久终态（入口即刻生效、幂等、并发去重、
确定性排空、无重开）；订阅者控制器/适配层/路由零触碰；44 项
fake-only 测试（36 基线零回归 + 8 新增，三项 RED 抽查）——
零真实网络/无 FastAPI 接线，计数不变 implemented 60 / partial 3）。

**2026-10-13 M14-259 FastAPI lifespan 拥有 VoiceRuntimeManager
（fake-only 接线）**（main.py 保守修改 +14/−1——lifespan 内构造
恰一个管理器赋值 app.state.voice_runtime_manager，yield 包
try/finally 使 close() 关停时总是执行且**先于** parse worker stop
与 engine dispose，不另调 stop_all 双排空；无模块级单例/线程/
嵌套循环/asyncio.run/进程池/调度器/后台任务，源码卫生测试锚定；
新增 6 项 fake-only 契约测试，四文件合计 75 passed 零回归——
**零生产订阅者工厂、无 voice HTTP 路由与 readiness 契约变更、
零真实 LiveKit 连接/流式 ASR/VAD/barge-in/pause-resume**，
计数不变 implemented 60 / partial 3）。
**2026-10-13 M14-260 交付有界语音帧计量汇（纯域层，fake-only）**
（新增域模块 voice_frame_sink.py——BoundedVoiceFrameSink 结构满足
EventSinkLike：事件白名单五字段净化投影 + 环形最新-N（默认 64 与
订阅域同约定）+ 全量计数含被淘汰者 + 已知字段仅接受 str/None
（其他类型统一固定占位 [INVALID-FIELD]，绝不 str() 化 bytes）+
str 净化后确定性截断 512 字符 + JWT 形态正则纵深脱敏 + 原始
事件对象绝不保留；帧仅 bytes/bytearray/memoryview 有效、只读
len(data) 计数计量，绝不复制/保留帧字节，无效/缺失/非有效类型
帧数据一律计数不抛出；snapshot 恰六个有界字段、每次全新拷贝、
无音频字节/凭据/异常文本/路径/时间戳；运行时导入严格限定
re/collections/typing（AST 级源码卫生锚定），零网络/磁盘/进程/
线程/定时器/事件循环；14 项 fake-only 契约测试（含 ServerVoice
Subscriber 集成契约，订阅者行为零变化；supervisor R1 三项修正
——帧类型白名单/字段占位/512 截断——已 amend），五文件合计
111 passed 零回归——**零接线：无生产订阅者工厂、无 lifespan/
app.state/HTTP/readiness 变更、零真实网络、无流式 ASR/VAD/
barge-in/pause-resume**，计数不变 implemented 60 / partial 3）。
**2026-10-13 M14-261 交付受控语音订阅者工厂（纯域装配层，
fake-only）**（新增域模块 voice_subscriber_factory.py——
ControlledVoiceSubscriberFactory 注入 token provider/room
factory/audio-stream factory 三协作者，构造零副作用；create
(room, identity) 参数先行校验（room 与既有公开边界
^[A-Za-z0-9_-]{3,64}$ 同口径、identity 采用同一保守正则——
不放宽 room 语义且与 new_identity 形态兼容），无效参数在
任何协作者调用之前确定性失败；每次装配一个 ServerVoice
Subscriber + 一个独立 BoundedVoiceFrameSink（无共享可变状态），
返回结构满足 ManagedSubscriberLike 的 ControlledVoiceSubscriber
Handle（start/stop/state 委托订阅者 + sink_snapshot 有界净化
汇快照 + state JWT 形态递归净化纵深防御；token 只经 token
provider callable 与订阅者启动局部，绝不进工厂/句柄状态；
协作者失败统一通用净化错误且异常链彻底抑制——__cause__/
__context__/序列化 traceback 均无原始文本；fake-only 与
VoiceRuntimeManager.start 零参工厂闭包集成验证）；58 项
fake-only 契约测试，六文件合计 169 passed 零回归——**零
LiveKit 导入/零 livekit_runtime_factories 调用、无 lifespan/
app.state/HTTP/readiness 变更、零真实网络、无流式 ASR/VAD/
barge-in/pause-resume**，计数不变 implemented 60 / partial 3）。
**2026-10-13 M14-262 受控订阅者工厂 lifespan 注册（显式可选
注入，fake-only）**（main.py 保守扩展——create_app 新增
keyword-only 可选参数 voice_subscriber_factory（默认 None），
非 None 必须为 ControlledVoiceSubscriberFactory 实例、在返回
app 之前确定性拒绝（lifespan 绝不半启动）；注入时 lifespan
启动期把同一实例挂到 app.state.voice_subscriber_factory（未
注入不安装属性、绝不隐式构造生产默认工厂、不读凭据）；退出后
属性保留同实例供诊断、管理器照常关闭；管理器构造容量/关停
顺序/worker stop/engine dispose/HTTP/readiness/settings 零变化；
注册 ≠ 启动——仅当调用方经管理器显式 start 才创建订阅者；
12 项 fake-only 契约测试（含双集成：工厂+管理器+帧到有界汇+
净化投影+显式 stop，关停时活跃订阅者恰被排空一次+close 幂等），
七文件合计 181 passed 零回归——**零 LiveKit 导入/调用、零
livekit_runtime_factories、零新增环境/凭据读取、零真实网络**，
计数不变 implemented 60 / partial 3）。
**2026-10-13 M14-263 交付真实 LiveKit 工厂受控装配函数（纯域层，
fake-only）**（新增域模块 voice_runtime_factory.py——
build_controlled_voice_subscriber_factory(url, token_provider)：
URL 先行确定性校验（非空字符串、仅 ws/wss、主机名必在、
userinfo/query/fragment 缺席、端口 1–65535——URL 原文绝不进
错误消息）→ token-provider callable 校验（绝不调用/不检视返回值）
→ livekit_runtime_factories(validated_url) 恰一次（返回闭包对，
调用零 SDK 构造零网络）→ 三个 callable 以引用透传进 M14-261
ControlledVoiceSubscriberFactory；装配即返回，绝不触发订阅者
创建/启动；runtime 工厂失败转通用净化错误且异常链彻底抑制
（except 块外 raise...from None——__cause__/__context__/traceback
均无协作者文本）；37 项 fake-only 契约测试（monkeypatch
livekit_runtime_factories，零真实连接），八文件合计 218 passed
零回归——**不改 create_app/lifespan/app.state、零 settings/
环境/凭据读取、零真实 LiveKit 连接、零网络**，计数不变
implemented 60 / partial 3）。
**2026-10-14 M14-264 交付 room-aware 受控订阅者工厂（纯域层，
fake-only）**（受控工厂 token 协作者二选一——既有零参
token_provider 源/语义兼容保持，或新 room-aware
token_provider_factory: Callable[[str, str], str]（两者都缺/
都给确定性拒绝；None 为「未提供」哨兵）；room-aware 路径以
捕获**已校验** canonical room/identity 的零参闭包适配订阅者
——provider factory 仅在订阅者启动时被调用、收到恰确的该句柄
room/identity（杜绝为错误房间签发 token），返回 token 仍只进
订阅者启动局部、绝不存于工厂/句柄/投影；voice_runtime_factory
增补 build_room_aware_controlled_voice_subscriber_factory（与
零参版同一顺序契约：URL 校验 → provider factory callable 校验
→ livekit_runtime_factories 恰一次 → 引用透传；共享
runtime 工厂对助手，异常链彻底抑制）；既有净化/每 create 独立
sink/句柄投影/管理器兼容/关停语义全部保持；26 项新增 fake-only
测试（含 Codex R1 修正——畸形 runtime 返回形状全转净化错误），
八文件合计 244 passed 零回归——**不改 create_app/
lifespan/app.state、零 settings/环境/凭据读取、不实现/不调用
真实 build_voice_token、零真实 LiveKit 连接**，计数不变
implemented 60 / partial 3）。
**2026-10-14 M14-265 交付语音应用层工厂装配（纯域层，
fake-only）**（新增域模块 voice_app_factory.py——
VoiceAppFactoryConfig frozen+slots 显式不可变配置（恰承载
LiveKit URL/API key/API secret/TTL 四项，TTL 默认
voice_tokens.DEFAULT_TTL_SECONDS；凭据字段 field(repr=False)
抑制——repr 只含非秘密字段，Codex R1 修正）；
build_room_aware_token_provider_factory(key, secret, ttl)
先行校验凭据（非空普通字符串）与 TTL（非布尔整数 30–86400）
后构造零参 room-aware provider——构造期零签发零 LiveKit 零
日志零持久化，调用时恰以 (room, identity) 签发
ROLE_SERVER_SUBSCRIBER token 且只返回 .token，凭据只作闭包
捕获局部；build_voice_app_subscriber_factory(config) 纯组合
——config 类型→凭据→URL（**复用** M14-264 validate_livekit_url
同源净化，绝不重复实现）→复用 build_room_aware_controlled_
voice_subscriber_factory（URL/runtime 形状/异常链抑制原样
保持）；配置失败通用净化消息+守卫后 raise...from None（URL/
key/secret/token/协作者异常文本绝不入错误或 traceback）；
build_voice_token 运行期失败不在装配层吞掉——沿既有
failed-start 净化路径流转；39 项 fake-only 契约测试（含真实
离线签发 subscribe-only grants 断言与签发失败仅 start 期触达
净化路径、repr 凭据抑制），九文件合计 283 passed 零回归——**不改 main.py/
create_app、零 settings/环境/.env 读取、零真实凭据、零真实
LiveKit 连接**，计数不变 implemented 60 / partial 3）。
**2026-10-14 M14-266 交付显式语音应用接线（适配+包装，
fake-only）**（新增 app/voice_app.py——VoiceAppSettingsLike
最小设置协议（恰三属性：服务端 livekit_url/livekit_api_key/
livekit_api_secret；**故意不读 public_livekit_url**）；
voice_app_factory_config(settings) 适配器只读恰三字段（TTL 用
DEFAULT_TTL_SECONDS——无既有类型化设置，本切片不新增）、属性
缺失/读取抛错统一转通用净化域错误（守卫后 raise...from None
——设置值/属性名/URL/凭据/协作者异常文本绝不入错误或
traceback）；create_app_with_voice_subscriber(database_url, *,
settings) 包装器——适配→复用 M14-265 build_voice_app_subscriber
_factory（凭据/URL/runtime 形状/token/净化全部复用零重复）→
恰一次以 keyword 把同一工厂实例显式传入既有 create_app，工厂
失败先于任何 FastAPI app 返回；**零隐式接线**：main.py 零改动
（模块级 app = create_app() 原样、不导入不调用新包装器）、
create_app 签名/lifespan 零变化、M14-262 注入语义保持、注册≠
启动（lifespan 集成断言零签发零房间/流构造零订阅者）；14 项
fake-only 契约测试，十文件合计 297 passed 零回归——**零全局
设置读取、零 env/环境变量、零真实凭据、零 LiveKit SDK 调用、
零网络**，计数不变 implemented 60 / partial 3）。
**2026-10-14 M14-267 交付显式语音部署入口与服务端 URL 拆分
（部署接线，fake-only + Docker CI 冒烟）**（config.py 新增恰一
字段 livekit_server_url（env LIVEKIT_SERVER_URL，服务端容器
地址——与浏览器面 livekit_url/public_livekit_url 语义分离互不
回退，无 validator/回落/secret 行为，既有设置零改名零改义）；
新增 app/voice_entrypoint.py——VoiceEntrypointSettingsLike 最小
设置面（恰 livekit_server_url/livekit_api_key/livekit_api_secret
三属性）+ _ServerUrlSettingsAdapter（恰读服务端 URL 映射进
M14-266 VoiceAppSettingsLike.livekit_url——浏览器面两字段被
结构性挡在装配面外）+ create_voice_entrypoint_app 纯包装（复用
M14-266 create_app_with_voice_subscriber，零重复凭据/URL/token/
净化逻辑；映射先于工厂装配、非法值先于任何 FastAPI app 创建
失败、绝不返回半装配 app）+ 模块级 app（get_settings 恰一次
且仅此一处；fail-closed——server URL 缺失/非法导入即失败）；
主 compose API 服务显式 command 运行 app.voice_entrypoint:app
+ 注入 LIVEKIT_SERVER_URL（AIOS_LIVEKIT_SERVER_URL 插值，默认
ws://livekit:7880）——.env.example 补键与服务端/浏览器区分
注释；镜像默认 CMD（app.main:app）与 main.py 模块级默认零
改动；18 项 fake-only 契约测试（含模块级 app lifespan 注册≠
启动断言与 compose yaml 渲染断言），十一文件合计 315 passed
零回归、compose/所有权审计 34 passed 1 skipped；首轮 PR CI 后
显式同步 rc-smoke 契约（生产 compose pin 第五次显式更新 +
rc-smoke compose api env 追加逐字一致 LIVEKIT_SERVER_URL 行，
smoke 镜像默认 CMD 不变），同步后 rc-smoke rehearsal 59
passed、compose 套件 44 passed 2 skipped——**注册≠
启动≠流式 ASR/VAD 可用：零真实连接、零签发、零订阅者创建/
启动、零 LiveKit SDK 调用**，计数不变 implemented 60 /
partial 3）。
**2026-10-15 M14-268 交付服务端订阅生命周期编排（纯域服务，
fake-only）**（新增 `voice_session_subscriptions.py`：
`session_key = "voice-session-" + canonical session_id` 确定性
映射 + `VoiceSessionSubscriptionService.acquire/release/snapshot`
——订阅者只能由 runtime manager 管理：工厂 `create` 只作为
`manager.start(key, factory)` 零参闭包进入（构造在管理器启动
路径内、容量检查之后）；参数先行校验（session/room/identity
任一非法在任何 manager 调用之前失败）；单一事实源 = manager
（服务无自身映射，snapshot 纯透传）；错误零包装零改写透传；
32 项 fake-only 契约测试（真实 manager + 真实受控工厂 + fake
协作者集成），十二文件合计 347 passed（M14-267 基线 315 零
回归）、m905+compose+rc-smoke 审计 93 passed 1 skipped——
**编排 ≠ 运行时能力：不连真实 LiveKit、不加 HTTP 路由、不进
lifespan、不做流式 ASR/VAD/barge-in**，计数不变 implemented
60 / partial 3）。
**2026-10-15 M14-269 交付有界音频帧管道（纯域层，fake-only）**
（新增 `voice_frame_channel.py`：`BoundedVoiceFrameChannel`
帧数/字节双上限缓冲 + 丢弃策略 + 有界环形审计 + `drain` FIFO
消费——内存上界可证明、零落盘代码面；`SplitVoiceSink` 分流
接线件把订阅者帧路径 fan-out 到计量汇与通道；31 项 fake-only
契约测试含真实订阅者集成，十三文件合计 378 passed（M14-268
基线 347 零回归）——**帧管道 ≠ 语音能力：转写/VAD/打断属
M14-270/271**，计数不变 implemented 60 / partial 3）。
**2026-10-15 M14-270 交付流式 ASR 消费链（纯域层、可替换
adapter，fake-only）**（新增 `voice_asr_stream.py`：
`VoiceAsrAdapterLike`/`AsrSegmentLike` 结构协议 +
`VoiceAsrStreamSession`——transcript 权威来源 = 服务端会话
（seq 单调/有界环形/净化截断）、单 chunk 失败隔离、idle 超时
expired、finish 冲刷终结幂等；20 项 fake-only 契约测试，十四
文件合计 398 passed（M14-269 基线 378 零回归）——**消费链协议
≠ 真实 ASR 可用：FunASR 实现属 M14-272；不回退浏览器语音
识别**，计数不变 implemented 60 / partial 3）。
**2026-10-15 M14-271 交付 VAD/barge-in/pause-resume 服务端权威
会话控制（纯域，fake-only）**（新增 `voice_session_control.py`：
M4-03 FSM 之上的 `VoiceSessionController`——迁移零重复、revision
乐观并发、VAD 信号映射、审计有界净化、终态封闭；35 项 fake-only
契约测试，十五文件合计 433 passed（M14-270 基线 398 零回归）——
**控制协议 ≠ 真实 VAD/语音能力：检测器与 HTTP 接线属 M14-272；
客户端只消费状态，三端零触碰**，计数不变 implemented 60 /
partial 3）。
**2026-10-15 M14-272a 交付服务端语音会话管线组装器（工厂
sink 注入 + 纯域编排，fake-only）**（受控工厂新增可选
event_sink_factory——缺省零回归、产物结构面装配期校验；
`voice_pipeline.py`：open_session 五积木组装/幂等/会话隔离 +
close_session 确定性四段关停——终态句柄保留审计面；15 项
fake-only 契约测试，十六文件合计 448 passed（M14-271 基线 433
零回归）——**组装器 ≠ 真实语音能力：HTTP 接线与 FunASR
adapter 属 M14-272b、本机端到端属 M14-272c**，计数不变
implemented 60 / partial 3）。
**2026-10-15 M14-272b 交付 FunASR 批式转写适配器（纯域层，
fake-only）**（`voice_funasr_adapter.py`：feed 零转写累积 +
finish 恰一次单 final 段 + 幂等 + 内存有界 8 MiB + 失败净化
链抑制；14 项 fake-only 契约测试含 M14-270 消费链全链集成，
十七文件合计 462 passed（M14-272a 基线 448 零回归）——**适配器
协议就绪 ≠ FunASR 已接线：HTTP 包装与 lifespan/路由安装属最终
接线切片、本机端到端属 M14-272c**，计数不变 implemented 60 /
partial 3）。
**2026-10-15 M14-272c 交付语音管线 lifespan 接线 + 同步 FunASR
transcriber（fake-only）**（`create_app` 新增 `voice_pipeline_factory`
显式可选注入——缺省零回归、注册 ≠ 启动、关停先管线后 manager；
`voice_pipeline_entry.py` 设置面 + ASR endpoint fail-closed +
同步 transcriber multipart 调用件；runtime 工厂 event_sink_factory
透传；17 项 fake-only 契约测试（MockTransport 零真实网络），十八
文件合计 479 passed（M14-272b 基线 462 零回归）——**接线就绪 ≠
语音能力可用：HTTP 路由与部署入口切换属后续切片、本机端到端
验收待路由后进行**，计数不变 implemented 60 / partial 3）。
**2026-10-16 M14-272d 交付 Voice live 会话路由（服务端管线
HTTP 面，fake-only）**（`/voice/live-sessions` 六端点：open（identity
服务端生成/幂等）、get、events（revision 409）、vad、transcript、
delete（四段关停 + final transcript）；503/404/409/422 错误面；
零凭据响应；11 项 fake-only 契约测试，十九文件合计 490 passed
（M14-272c 基线 479 零回归）——**HTTP 面就绪 ≠ 端到端已验收：
三端接入与真实浏览器端到端属 M14-272 验收批**，计数不变
implemented 60 / partial 3）。
**2026-10-16 M14-272e 交付部署入口升级为管线装配 +
VOICE_ASR_ENDPOINT 槽位（fake-only）**（voice_entrypoint 内部升级
create_app_with_voice_pipeline；Settings.voice_asr_endpoint 新槽位
与 M4-02 provider 面语义分离（降级替身契约保持）；compose 默认
宿主 FunASR 拓扑；pin 第六次更新；focused 20 passed、十九文件
492 passed 零回归——**入口装配管线 ≠ 端到端已验收（真实浏览器
端到端属 M14-272 验收批）**，计数不变 implemented 60 / partial 3）。
**2026-10-16 M14-272f 交付服务端语音链路真实端到端验收（两轮
PASS：SDK 发布者→dev LiveKit→服务端订阅者→有界通道→close 冲刷
→FunASR 真实转写「希望你以后能够做到比」）+ 三处 fake-only 盲区
缺陷修复（AudioFrameEvent 解包/int16 memoryview 计账/WAV 容器
包装）+ live 路由前缀统一 + 可复现 harness——**服务端链路验收 ≠
浏览器端验收（Web UI 对齐与 Android/Harmony 分批属后续）**；一次性
环境验收后清理、生产演练栈零触碰**，计数不变 implemented 60 /
partial 3）。
**2026-10-16 M14-274 交付 Web 端接入服务端 live 会话（浏览器
端到端实证：麦克风授权→LiveKit 发布→live open 201→浏览器帧实时
到达服务端 256 帧/245760 字节→close 冲刷 FunASR 产出段；Web 全量
334 passed）——真语音文本转写待真机麦克风（Android/Harmony
分批）**，计数不变 implemented 60 / partial 3。
**2026-10-16 M14-275 交付完卷收尾确定性修复（await 收尾后跳转）
+ 生产收口三件全过（监控 critical=0 / recovery dry-run pin 9/9 OK /
7-7 healthy）+ 真机验收 BLOCKED 登记（adb 空/hdc 不可用——真语音
链路已由 M14-272f/274 双实证覆盖）**，计数不变 implemented 60 /
partial 3。
**2026-10-16 M14-276 交付 live 会话后台 pump 调度（修复长语音丢帧，
PR #367 合并）+ Android 真机真语音端到端 PASS（华为 MGA-AL00：
麦克风录音→transcribe 200→intents 200——M14-275 真机 BLOCKED 登记
解除）+ 生产 m14-276 上线 7/7 healthy**，计数不变 implemented 60 /
partial 3。
**该判定仅为代码+仓库内测试口径，不等于 production_ready /
release_ready / public_ready**；生产、公网、真机、真实 provider 边界
与缺口清单以 M14-245 证据 §4–§6 为准。

## 当前任务

**2026-12-06 说明：本文件的任务台账止于 2026-10-19（M15-007）。此后的逐任务进度以
`docs/CHANGELOG.md` 为准，没有回填到这里。** 2026-12-06 这一批的落点：错题本与壳层
布局修正（PR #536，证据 `docs/evidence/mistake-book-2026-12/README.md`）；compose 固定
LiveKit 镜像摘要与容器日志轮转（PR #537）；K12 开放课程来源核验与参考对标差距分析
（`docs/ROADMAP.md`「开放内容与参考对标」）。

**M15-007 产品审计二批（四项 UX 整改 + v0.1.1 已发布，真机交付验证中）**
PR #388：首页信息架构（技术卡收设置页）/ 记住密码（Keystore 加密
CredentialVault）/ 学习页「我的课程」mine 分组（公共卷收起 + 生产种子
卷已清理）/ 三步上手引导。v0.1.1（versionCode 2）经流水线发布，
tag↔版本门禁首次实战拦截 stale-tag；生产滚动 m15-007-production
7/7 healthy + latest-app 透出 v0.1.1 + 种子卷删除。Android 360/0。
M15-008（API 密钥治理页）+ M15-009（Harmony 对齐）已列计划。
全面对账：docs/evidence/m15-007-product-audit2/README.md。

### 前一任务快照（M15-006 已完成，PR #382-#387）

**M15-006 发布渠道 + 应用内更新检查（GitHub Releases 首发 v0.1.0 已发布）**
服务端 latest-app 端点（#382）+ Android 应用更新 UI + CI 发布流水线
（#383-#386）+ compose 生产接线（收尾 PR）。首发 v0.1.0 pre-release：
签名 APK + manifest 附 Release，下载回传 sha256 一致；CI apksigner
V-scheme DN 格式兼容为实证修复。待补：真机安装冒烟（发布时手机
断连）。证据 `docs/evidence/m15-006-release-channel/README.md`。

### 前一任务快照（M15 真机验证收口，PR #381）

**M15 真机验证收口（注册/首启真机 E2E + 生产复核——产品审计证据闭环补全）**
真机（Huawei MGA-AL00）补齐 M15-002/004 设备级实证：注册六点
（含负例 409 文案、正例注册→自动登录）+ 首启四点（banner→连接→
保存→撤除）全过；生产复核（Docker 恢复窗口）：7/7 healthy +
recovery dry-run OK + 双引擎 200，其后基础设施再度失联为既有
Docker 问题非代码回归。待查异常：退出登录后「登录」按钮 tap
无响应（重启恢复）。CHANGELOG 补录 M15 系列（此前锚点失配
静默未入册）。证据
`docs/evidence/m15-realdevice-verification/README.md`。

### 前一任务快照（M15-004 已合并，PR #379/#380）

**M15-004 两端首启连接引导（已合并——产品审计闭环收官）**
PR #379（main `9debee2`）：Harmony WelcomeCard（内联连接+自动
撤除）+ Android WelcomeBanner（直达设置）+ 首启判定。Harmony
构建零 ERROR；Android 350 tests 全绿。**M15-005 经评估不再单独
实施**（Web baseUrl 构建期注入无暴露面；移动端 URL 配置为自托管
必需 + M15-004 已覆盖发现性）。**产品审计六项批评全部闭环**。

### 前一任务快照（M15-003 Harmony 注册——见 docs/evidence/m15-002-android-register/README.md 附节；本切片不改写、不弱化该证据）

**M15-003 Harmony 注册功能（AuthPane 双模式，已合并——三端注册收官）**
PR #376（main `f207e62`）：postRegister + AuthSession.register
（注册即登录编排）+ AuthPane Toggle 双模式。构建零 ERROR；模拟器
E2E 待手机模拟器就位后补（PC 形态实例上无法执行）。**三端注册全部
落地**。第二批剩余：两端首启连接引导、设置分区。

### 前一任务快照（M15-002 Android 注册——详见 docs/evidence/m15-002-android-register/README.md；本切片不改写、不弱化该证据）

**M15-002 Android 注册功能（登录页双模式，已合并）**
PR #374（main `842692a`）：AiosApi register 端点 + AuthRepository
register（注册即登录）+ LoginViewModel/LoginScreen 双模式（FilterChip
切换；409 → 用户名已注册文案；注册引导文案）。3 项新单测 + 全量
**350 tests / 0 failures**。第二批剩余：Harmony 注册 + 两端首启
连接引导、设置分区。

### 前一任务快照（M15-001 产品闭环第一批——详见 docs/evidence/m15-001-web-product-loop/README.md；本切片不改写、不弱化该证据）

**M15-001 产品闭环第一批（定制课程入口 + 首页搜索 + 首用引导 + materialize，已落地生产）**
PR #371 + #372（main `ae6673c5`）：/create 定制课程页（生成→审阅→
**materialize 私有练习卷**（学习者主路径，无需治理审核）/治理 approve
双动作）；materialize 端点（草稿→essay 模板卷，归属调用者）；首页
搜索直达 + 定制 CTA + 三步首用引导；导航「定制课程」。验证：12+334
tests 全绿、本地浏览器全链 PASS（开考倒计时进行）、**生产栈 learner
全链 PASS**（登录→草稿→materialize→4 题卷→开考 201）。**生产 API/
Web 双 m15-001-production 上线 7/7 healthy**。后续批：移动端注册+
首启引导、设置分区。见
`docs/evidence/m15-001-web-product-loop/README.md`。

### 前一任务快照（M14-277 鸿蒙端语音作答 MVP——详见 docs/evidence/m14-277-harmony-voice-exam/README.md；本切片不改写、不弱化该证据）

**M14-277 鸿蒙端语音作答 MVP（hmharness 实现 + supervisor R1 + 模拟器验收，已合并）**
PR #369（merge `50c6781d`）：VoiceExamPage + voiceexam/ 四模块
（WavRecorder AudioCapturer S16LE + 手写 RIFF 头零落盘 / VoiceExamApi
五端点 / Views / Models）；R1 修正 answer_proposed 契约（answer +
question_id）；CI 权限白名单显式更新（+MICROPHONE）。**模拟器端到端
验收 PASS**：baseUrl→选卷→会话→麦克风权限→录音（扬声器回环真实
中文样本）→FunASR 转写真实文本回显→提交→ANSWER_COMMITTED。
三端语音链路全部落地：Web（LiveKit live 订阅）+ Android（真机
原生录音实证）+ **鸿蒙（模拟器原生录音实证）**。
见 `docs/evidence/m14-277-harmony-voice-exam/README.md`。

### 前一任务快照（M14-276 live 会话后台 pump 调度——详见 docs/evidence/m14-276-voice-live-pump/README.md；本切片不改写、不弱化该证据）

**M14-276 live 会话后台 pump 调度 + Android 真机真语音端到端验收（已合并落地，docs 回填）**
代码已合并（PR #367，`ded869b3`）：open 启动 per-session 后台 pump
（2s 周期 drain 通道 → adapter 8 MiB 缓冲——修复长语音 >25.6s 丢帧），
close 先停再关、终结自清理、周期可测试注入；3 项契约测试，二十文件
497 passed 零回归。**Android 真机（华为 MGA-AL00）真语音端到端 PASS**：
麦克风权限 → 真机录音（扬声器回环中文样本 14s）→ transcribe 200
（FunASR 真实转写）→ intents 200（非答案正确不提交）——M14-275 的
真机 BLOCKED 登记解除。生产 `aios/api:m14-276-production` 上线
（7/7 healthy；Web m14-275）。**鸿蒙端开发待 hmharness 执行
M14-277 任务书**（任务书已就绪：鸿蒙语音作答 MVP——AVRecorder →
transcribe → commands）。见
`docs/evidence/m14-276-voice-live-pump/README.md`。

### 前一任务快照（M14-275 完卷收尾确定性修复——详见 docs/evidence/m14-275-production-closure/README.md；本切片不改写、不弱化该证据）

**M14-275 完卷收尾确定性修复 + 生产收口核查（真机验收 BLOCKED 登记）**
worktree `ai-learning-os-worktrees/m14-272e-voice-entrypoint-pipeline`，
分支 `api/m14-272e-voice-entrypoint-pipeline`（延续），基于 current
main `1d441f5c`（PR #365 merge，即 M14-274）。finishFlow 竞态修复
（await 收尾含服务端 close 冲刷确定完成后再跳转——浏览器离开前
服务端权威转写已落）。**生产收口三件全过**：监控 ok=33/warn=1
（唯一 warn=Web 切换预期）/critical=0；recovery dry-run OK（pin 9/9
含新 tag、7 服务 healthy、双引擎 healthy untouched）；生产栈 7/7
healthy（API m14-272 / Web m14-274）。**真机验收 BLOCKED 登记**
（adb 空/hdc 不可用——M14-126 同口径；真语音转写 M14-272f 已实证
+浏览器 UI 全流程 M14-274 已实证=完整链路覆盖，真机批待设备）。
Web 全量 334 passed；三 ready 标志均 false 不变。见
`docs/evidence/m14-275-production-closure/README.md`。
**已合并：PR #366，CI 5/5，merge commit `01f4b23b`。**

### 前一任务快照（M14-274 Web 端接入服务端 live 会话——详见 docs/evidence/m14-274-web-live-e2e/README.md；本切片不改写、不弱化该证据）

**M14-274 Web 端接入服务端 live 会话（浏览器端到端实证）**
worktree `ai-learning-os-worktrees/m14-272e-voice-entrypoint-pipeline`，
分支 `api/m14-272e-voice-entrypoint-pipeline`（延续），基于 current
main `f798f6a`（PR #364 merge，即 M14-272f）。Web 对齐 live 契约：
api.ts voiceLive 三方法 + 新 lib live-session-flow（增强面容错
open/close）+ voice-studio 接线（连接成功 open 同房间 live 会话；
收尾先断输入再 close 冲刷——服务端 transcript 进
`server-live-transcript` 展示）。**浏览器端到端实证（Playwright +
隔离栈）**：/voice 试卷列表 → VoiceStudio（隔离 PG 测试库 + TTS
播题 + WAITING_ANSWER）→ 麦克风授权 → getUserMedia → LiveKit 发布
→ live open 201 → **浏览器帧实时到达服务端（256 帧/245760 字节）**
→ close 四段关停 → FunASR 真实调用产出段。live-session-flow 8 项
单测 + Web 全量 334 passed + typecheck/lint/build 全过。环境一次性
清理（生产栈与语音引擎零触碰）。**真语音文本转写待真机麦克风
（Android/Harmony 分批）**。见
`docs/evidence/m14-274-web-live-e2e/README.md`。
**已合并：PR #365，CI 5/5，merge commit `1d441f5c`。生产 Web 已切
m14-274-production（b181d1c34fb5，7/7 healthy）。**

### 前一任务快照（M14-272f 服务端语音链路真实端到端验收——详见 docs/evidence/m14-272f-voice-e2e/README.md；本切片不改写、不弱化该证据）

**M14-272f 服务端语音链路真实端到端验收（LiveKit+FunASR 实证 + 三处缺陷修复）**
worktree `ai-learning-os-worktrees/m14-272e-voice-entrypoint-pipeline`，
分支 `api/m14-272e-voice-entrypoint-pipeline`，基于 current main
`4a1f6db3`（PR #363 merge，即 M14-272e）。**本机真实端到端两轮
verdict=PASS**：发布者（LiveKit Python SDK，24 kHz 中文 WAV 样本
asr_sample_zh.wav）→ 一次性 dev LiveKit 容器（17880）→ 服务端
订阅者（voice_entrypoint 管线真实连接 server-sub-*）→ SplitVoiceSink
→ 有界通道（256 帧/245760 字节）→ DELETE 四段关停 → WAV 包装 →
FunASR（本机 8010 受控启动）真实转写 → 服务端权威 transcript
（「希望你以后能够做到比」）。验收中发现并修复三处 fake-only
盲区缺陷：①livekit>=1.1 AudioStream 产出 AudioFrameEvent（帧在
.frame）——M14-256 适配层解包（+回归）；②SDK 帧常为 int16
memoryview——通道计账恒用 bytes() 归一后字节数（杜绝负账目，
+回归）；③通道裸 PCM 发送前包 RIFF WAV 容器头。live 路由前缀
统一 /api/v1/voice/live-sessions。新增可复现 harness
tools/voice/e2e_voice_pipeline_probe.py。验证与结果（十九文件
494 passed（+2 回归）、审计 93 passed 1 skipped、ruff/compileall/
diff-check 全过；环境一次性：dev 容器删除/FunASR 受控停止/生产
演练栈 8 容器零触碰）见
`docs/evidence/m14-272f-voice-e2e/README.md`。
**已合并：PR #364，CI 5/5，merge commit `f798f6a`。**

### 前一任务快照（M14-272e 部署入口升级——详见 docs/evidence/m14-272e-voice-entrypoint-pipeline/README.md；本切片不改写、不弱化该证据）

**M14-272e 部署入口升级为管线装配 + VOICE_ASR_ENDPOINT 槽位（fake-only）**
worktree `ai-learning-os-worktrees/m14-272e-voice-entrypoint-pipeline`，
分支 `api/m14-272e-voice-entrypoint-pipeline`，基于 current main
`de630427`（PR #362 merge，即 M14-272d）。voice_entrypoint 内部
从工厂注册（M14-267）升级为管线装配（create_app_with_voice_pipeline
——组装器+lifespan+live 路由数据面）；Settings 新增
voice_asr_endpoint（env VOICE_ASR_ENDPOINT——与 M4-02 provider 面
asr_local_endpoint 语义分离，provider 默认留空=降级替身契约原样
保持）；compose api env 新增 VOICE_ASR_ENDPOINT（默认宿主 FunASR
拓扑 http://host.docker.internal:8010/v1，transcriber 惰性零
HTTP）；rc-smoke parity 同步 + pin 第六次显式更新；ASR_LOCAL_
ENDPOINT 默认留空零变化。entry 测试 20 项适配（五属性映射/
pipeline 版包装/ASR 缺失 fail-closed 三例/lifespan 双注册/
compose 双槽位断言）。验证与结果（focused 20 passed、十九文件
合计 492 passed 零回归、审计（含 M14-01 契约）93 passed 1
skipped、ruff/compileall/diff-check 全过）见
`docs/evidence/m14-272e-voice-entrypoint-pipeline/README.md`。
**已合并：PR #363，CI 5/5，merge commit `4a1f6db3`。**

### 前一任务快照（M14-272d Voice live 会话路由——详见 docs/evidence/m14-272d-voice-live-routes/README.md；本切片不改写、不弱化该证据）

**M14-272d Voice live 会话路由（服务端管线 HTTP 面，fake-only）**
worktree `ai-learning-os-worktrees/m14-272d-voice-live-routes`，
分支 `api/m14-272d-voice-live-routes`，基于 current main
`7e6afb2f`（PR #361 merge，即 M14-272c）。交付
`api/routes/voice_live.py`：`/voice/live-sessions` 六端点（open
——identity 服务端生成 `server-sub-*`、room 既有边界、幂等 200；
get——组合状态投影含 identity/closed；events——revision 乐观
并发 409；vad——M14-271 信号映射；transcript——服务端权威
（M14-270）；delete——确定性四段关停 + final transcript、幂等）。
错误面 503/404/409/422；全部响应零凭据。domain 句柄 identity/
closed 投影 + submit_vad_session 薄扩展（零回归）。**三端零触碰
（Web/Android/Harmony 逐步对齐此契约）；HTTP 面就绪 ≠ 端到端
已验收（真实 LiveKit+FunASR 浏览器验收属 M14-272 验收批）。**
验证与结果（单文件 11 passed、十九文件合计 490 passed
（M14-272c 基线 479 零回归）、审计 93 passed 1 skipped、ruff/
compileall/diff-check 全过）见
`docs/evidence/m14-272d-voice-live-routes/README.md`。
**已合并：PR #362，CI 5/5，merge commit `de630427`。**

### 前一任务快照（M14-272c 语音管线 lifespan 接线——详见 docs/evidence/m14-272c-voice-pipeline-entry/README.md；本切片不改写、不弱化该证据）

**M14-272c 语音管线 lifespan 接线 + 同步 FunASR transcriber（fake-only）**
worktree `ai-learning-os-worktrees/m14-272c-voice-wiring`，分支
`api/m14-272c-voice-wiring`，基于 current main `32d629ac`
（PR #360 merge，即 M14-272b）。最终接线：`create_app` 新增
`voice_pipeline_factory` 显式可选注入（M14-262 语义同构——缺省
零变化、注册 ≠ 启动；lifespan 共享同一 manager 单一管理面；
关停先管线会话后 manager）+ `voice_pipeline_entry.py`（恰五属性
设置面 + ASR endpoint fail-closed + 同步 FunASR transcriber
——multipart/loopback trust_env=False/净化失败 + 部署包装
`create_app_with_voice_pipeline`）+ runtime 工厂 event_sink_factory
透传扩展（缺省零回归）。**不做 HTTP 路由（三端契约对齐后另
切片）、不切换部署入口**；测试 MockTransport 拦截零真实网络。
验证与结果（单文件 17 passed、十八文件合计 479 passed
（M14-272b 基线 462 零回归）、审计 93 passed 1 skipped、ruff/
compileall/diff-check 全过）见
`docs/evidence/m14-272c-voice-pipeline-entry/README.md`。
**已合并：PR #361，CI 5/5，merge commit `7e6afb2f`。**

### 前一任务快照（M14-272b FunASR 批式转写适配器——详见 docs/evidence/m14-272b-voice-funasr-adapter/README.md；本切片不改写、不弱化该证据）

**M14-272b FunASR 批式转写适配器（纯域层，fake-only）**
worktree `ai-learning-os-worktrees/m14-272b-voice-funasr-wiring`，
分支 `api/m14-272b-voice-funasr-wiring`，基于 current main
`4dbecfa5`（PR #359 merge，即 M14-272a）。动因：M14-270 流式
ASR 协议就绪但无真实 provider 适配——本切片把本地 FunASR 批式
转写（M4-02 LocalFunAsrAsrProvider 形态）适配为流式协议：
transcriber 同步 callable 注入（真实 HTTP 客户端包装与线程池
调度属接线层——本切片零网络零真实 ASR）。**交付：新增
`domain/voice_funasr_adapter.py`——FunAsrBatchAdapter（feed 批式
累积零转写、finish 恰一次单 final 段、幂等；内存有界 8 MiB——
超界丢最旧保最新、单 chunk 超总预算丢弃计审计；失败净化链彻底
抑制；state 计数投影）。**验证与结果（单文件 14 passed、十七
文件合计 462 passed（M14-272a 基线 448 零回归）、审计 93
passed 1 skipped、ruff/compileall/diff-check 全过）见
`docs/evidence/m14-272b-voice-funasr-adapter/README.md`。
**已合并：PR #360，CI 5/5，merge commit `32d629ac`。**

### 前一任务快照（M14-272a 服务端语音会话管线组装器——详见 docs/evidence/m14-272a-voice-pipeline/README.md；本切片不改写、不弱化该证据）

**M14-272a 服务端语音会话管线组装器（工厂 sink 注入 + 纯域编排，fake-only）**
worktree `ai-learning-os-worktrees/m14-272-voice-pipeline`，分支
`api/m14-272-voice-pipeline`，基于 current main `516fbfe9`
（PR #358 merge，即 M14-271）。动因：M14-267~271 五件纯域积木
（订阅生命周期/帧通道/ASR 消费链/会话控制/部署入口）各自就绪
但缺组装面——且受控工厂的订阅者 sink 是内部固定的（帧路径
无法接入会话级通道）。本切片 = M14-272（真实本机端到端验收）
的第一子切片：**工厂每订阅者 event_sink 注入面**（缺省零回归）
+ **ServerVoicePipeline 组装器**（open_session 组装 split→受控
工厂→订阅服务 acquire→ASR 会话+控制器；幂等 open；close_session
确定性四段关停：停帧源→消费残余→冲刷→终态审计面；会话隔离）。
**仍是 fake-only：不接 HTTP/lifespan、不实现 FunASR adapter
（构造注入）、不连真实 LiveKit——真实端到端属 M14-272b/c。**
验证与结果（单文件 15 passed、十六文件合计 448 passed
（M14-271 基线 433 零回归——含被扩展工厂的两套既有测试）、审计
93 passed 1 skipped、ruff/compileall/diff-check 全过）见
`docs/evidence/m14-272a-voice-pipeline/README.md`。
**已合并：PR #359，CI 5/5，merge commit `4dbecfa5`。**

### 前一任务快照（M14-271 VAD/barge-in/pause-resume 服务端权威会话控制——详见 docs/evidence/m14-271-voice-session-control/README.md；本切片不改写、不弱化该证据）

**M14-271 VAD/barge-in/pause-resume 服务端权威会话控制（纯域，fake-only）**
worktree `ai-learning-os-worktrees/m14-271-voice-session-control`，
分支 `api/m14-271-voice-session-control`，基于 current main
`1c93d3b8`（PR #357 merge，即 M14-270）。动因：FSM（M4-03）有
权威迁移矩阵但无服务端会话控制面。本切片在 FSM 之上包一层
**服务端权威控制器**：打断（barge-in）与恢复（pause/resume）
只经服务端 `submit` 发生，带 revision 乐观并发与有界审计；VAD
语音活动信号（speech_start/speech_end）映射为 FSM 事件语义
（检测器实现属真实接线切片）。**客户端只消费状态（snapshot
投影——本模块零客户端概念、零 HTTP 路由、不进 lifespan）；
Web/Android/Harmony 对齐同一 API 契约属后续 HTTP 接线切片，
三端零触碰。**交付：新增 `domain/voice_session_control.py`——
`VoiceSessionController`（迁移判据完全复用 M4-03 `transition`
零重复矩阵；未知事件/终态封闭确定性拒绝且零审计残留；revision
乐观并发不匹配拒绝零残留；VAD speech_start 播报期等价 barge_in
——审计记录信号语义、倾听期幂等自环；speech_end 恒零迁移只审计
——答案提交属 ASR/transcript 链；pause/resume 非终态自环重复
幂等；审计环形有界 + 全量计数 + 白名单五字段 + seq 单调 + 快照
全新拷贝）。新增 `test_voice_session_control.py` **35 项 fake-only
契约测试**（TDD 先 RED 后 GREEN）。验证与结果（单文件 35
passed、十五文件合计 433 passed（M14-270 基线 398 零回归）、
审计 93 passed 1 skipped、ruff/compileall/diff-check 全过）见
`docs/evidence/m14-271-voice-session-control/README.md`。
**已合并：PR #358，CI 5/5，merge commit `516fbfe9`。**

### 前一任务快照（M14-270 流式 ASR 消费链——详见 docs/evidence/m14-270-voice-asr-stream/README.md；本切片不改写、不弱化该证据）

**M14-270 流式 ASR 消费链（纯域层、可替换 adapter，fake-only）**
worktree `ai-learning-os-worktrees/m14-270-voice-asr-stream`，分支
`api/m14-270-voice-asr-stream`，基于 current main `72c0a800`
（PR #356 merge，即 M14-269）。动因：M14-269 帧管道可 drain 但
无消费者。本切片补上消费链：音频流交给**可替换 ASR adapter**
（结构协议——本地 FunASR 是未来实现，本切片全 fake 验证），
建立**transcript 权威来源、会话绑定、失败恢复和超时边界**。
**不回退浏览器语音识别（无任何 Web Speech API 路径——服务端
消费链是唯一 transcript 来源）；不做 VAD/barge-in（M14-271）；
不加路由、不进 lifespan、不连真实 ASR、不落盘。**交付：新增
`domain/voice_asr_stream.py`——`VoiceAsrAdapterLike`（feed/finish）
+ `AsrSegmentLike`（text/is_final）+ `VoiceAsrStreamSession`
（`pump(limit)` drain→逐 chunk 顺序一致 feed→段进服务端
transcript；`seq` 会话单调分配（权威来源）；有界环形+全量计数；
text JWT 净化+截断；单 chunk 失败隔离（计数+有界错误事件，
会话不崩）；可选注入 clock 的 idle 超时（expired 终结不再 feed，
finish 幂等收尾）；active→finished/expired 状态机）。新增
`test_voice_asr_stream.py` **20 项 fake-only 契约测试**（TDD 先
RED 后 GREEN；ScriptedAdapter 脚本化 fake——按 chunk 序号产出
段/抛错）。验证与结果（单文件 20 passed、十四文件合计 398
passed（M14-269 基线 378 零回归）、审计 93 passed 1 skipped、
ruff/compileall/diff-check 全过）见
`docs/evidence/m14-270-voice-asr-stream/README.md`。
**已合并：PR #357，CI 5/5，merge commit `1c93d3b8`。**

### 前一任务快照（M14-269 有界音频帧管道——详见 docs/evidence/m14-269-voice-frame-channel/README.md；本切片不改写、不弱化该证据）

**M14-269 有界音频帧管道（纯域层，fake-only）**
worktree `ai-learning-os-worktrees/m14-269-voice-frame-channel`，
分支 `api/m14-269-voice-frame-channel`，基于 current main
`1f8b80b1`（PR #355 merge，即 M14-268）。动因：订阅者帧路径
（M14-255/256）只到计量（M14-260 纯计数不保留字节）——本切片
补上有界可消费管道：帧字节经分流汇同时进入计量与有界缓冲，
供 M14-270 流式 ASR `drain` 拉取。**不是 ASR/VAD/barge-in：
不做转写、不加路由、不进 lifespan、不连真实房间；零落盘代码面
（无任何文件 I/O——内存明文音频只在缓冲与 drain 交付物短暂
驻留，比「隐私配置允许才落盘」更保守）。**交付：新增
`domain/voice_frame_channel.py`——`BoundedVoiceFrameChannel`
（帧数/字节双上限缓冲，默认 256 帧/512 KiB，任一到顶即触发
丢弃；单帧超总预算拒绝入界；drop_oldest 默认/drop_newest
策略；丢弃计数 + 有界环形审计事件只含类型/原因常量/字节数；
`drain(limit)` FIFO 批量取走并归还预算、所有权移交、二次不
重复交付；无效帧与计量汇同口径）+ `SplitVoiceSink`
（EventSinkLike 分流接线件：on_event → 计量汇；on_frame
fan-out 计量计数 + 通道入界）。新增
`test_voice_frame_channel.py` **31 项 fake-only 契约测试**（TDD
先 RED 后 GREEN；含真实 ServerVoiceSubscriber + fake 房间/流
集成——帧字节与顺序逐字到达通道、计量同步、压力下上界恒
成立）。验证与结果（单文件 31 passed、十三文件合计 378
passed（M14-268 基线 347 零回归）、m905+compose+rc-smoke 审计
93 passed 1 skipped、ruff/compileall/diff-check 全过）见
`docs/evidence/m14-269-voice-frame-channel/README.md`。
**已合并：PR #356，CI 5/5，merge commit `72c0a800`。**

### 前一任务快照（M14-268 服务端订阅生命周期编排——详见 docs/evidence/m14-268-voice-session-subscriptions/README.md；本切片不改写、不弱化该证据）

**M14-268 服务端订阅生命周期编排（纯域服务，fake-only）**
worktree `ai-learning-os-worktrees/m14-268-voice-session-subscriptions`，
分支 `api/m14-268-voice-session-subscriptions`，基于 current main
`a131494f`（PR #354 merge，即 M14-267）。动因：M14-267 让部署
入口注册受控订阅者工厂，但 voice session 仍无法**显式申请/释放**
服务端订阅者——本切片补上纯域编排层：`(session_id → 管理键)`
确定性映射 + 参数先行校验叠在 `VoiceRuntimeManager`（M14-257/258）
与 `ControlledVoiceSubscriberFactory`（M14-261/264/265）之上。
**订阅者只能由 runtime manager 管理**：编排服务绝不直接构造/
启动/停止订阅者，工厂 `create` 只作为 `manager.start(key,
factory)` 的零参闭包进入（构造恰发生在管理器启动路径内、容量
检查之后）。**仍是 fake-only：不连真实 LiveKit、不加 HTTP 路由、
不进 lifespan、不做流式 ASR/VAD/barge-in/pause-resume。**交付：
新增 `services/api/app/domain/voice_session_subscriptions.py`——
`session_key = "voice-session-" + canonical session_id`（同
session 恒同键；session_id 保守边界与 room/identity 同口径
`^[A-Za-z0-9_-]{3,64}$` 复用工厂公开正则；键总长 ≤77 < 管理器
128 上限）+ `VoiceSessionSubscriptionService.acquire(session_id,
room=, identity=)`（参数先行校验——任一非法在任何 manager 调用
之前失败，不占容量预留、工厂零调用；零参闭包捕获已校验
canonical 值恰一次交给 `manager.start`；返回纯透传 manager
净化投影）+ `release(session_id)`（= `manager.stop(key)`，未知/
已释放幂等 no-op；条目移除后同键可重新 acquire——非"重启"）+
`snapshot()`（纯透传 manager 总投影——单一事实源 = manager，
服务无自身 session→订阅者映射/计数/历史）+ 构造校验（manager/
factory 结构面，`runtime_checkable` 协议）；错误零包装零改写
（manager/工厂错误原样透传，本层自身错误仅参数/构造校验白名单
文案）。新增 `test_voice_session_subscriptions.py` **32 项
fake-only 契约测试**（TDD 先 RED 后 GREEN；真实 manager + 真实
受控工厂 + fake 最内层协作者三件套集成）：键规则与 session_id
边界（10 例拒绝）；参数先行（5 例——manager.start 与工厂
create 双零计数）；申请编排（恰一次 manager.start + 闭包产物
即工厂产物 + 投影纯透传）；所有权（真实集成——条目在
manager、订阅者 active、token 只进连接局部；AST 白名单调用面
恰 {start, stop, snapshot, create-仅闭包内}）；会话级去重
（重复 acquire 工厂 create 恰一次）；释放幂等与重新申请；失败
透传净化（connect 抛错经 manager 净化错误、容量满/关闭透传）；
构造校验；snapshot 透传；源码卫生（AST 导入白名单 + 禁止
LiveKit/FastAPI/HTTP/socket/asyncio 调度/文件/secret + 文本
级 forbidden 清单）。验证与结果（单文件 32 passed、十二文件
合计 347 passed（M14-267 基线 315 零回归）、m905+compose+
rc-smoke 审计 93 passed 1 skipped、ruff 两文件 All checks
passed、compileall 两文件 OK、git diff --check 干净）见
`docs/evidence/m14-268-voice-session-subscriptions/README.md`。
**已合并：PR #355，CI 5/5，merge commit `1f8b80b1`。**

### 前一任务快照（M14-267 显式语音部署入口与服务端 URL 拆分——详见 docs/evidence/m14-267-voice-entrypoint/README.md；本切片不改写、不弱化该证据）

**M14-267 显式语音部署入口与服务端 URL 拆分（部署接线，fake-only）**
worktree `ai-learning-os-worktrees/m14-267-voice-entrypoint`，分支
`api/m14-267-voice-entrypoint`，基于 current main `bf46509e`
（PR #353 merge，即 M14-266）。交付：Settings 新增恰一字段
`livekit_server_url`（env `LIVEKIT_SERVER_URL`，服务端容器
地址——与浏览器面 `livekit_url`/`public_livekit_url` 语义分离
互不回退）+ `app/voice_entrypoint.py`（最小设置面恰三属性 +
适配器恰读服务端 URL 映射 M14-266 设置面——浏览器面两字段
结构性忽略 + 纯包装复用 `create_app_with_voice_subscriber` +
模块级 app `get_settings` 恰一次 fail-closed）+ 主 compose API
显式 `command: uvicorn app.voice_entrypoint:app` + 注入
`LIVEKIT_SERVER_URL`（默认 `ws://livekit:7880`）+ `.env.example`
补键与服务端/浏览器区分注释；Dockerfile（默认 CMD 仍
`app.main:app`）与 `main.py` 零改动。18 项 fake-only 契约测试；
focused 三文件 44 passed、十一文件 315 passed（零回归）、审计
34 passed 1 skipped；首轮 PR CI 后显式同步 rc-smoke 契约（生产
compose pin 第五次显式更新 + rc-smoke api env 追加逐字一致
LIVEKIT_SERVER_URL 行），同步后 rc-smoke rehearsal 59 passed。
**已合并：PR #354，CI 5/5（API/Android/Docker/Release tools/
Web），merge commit `a131494f`。**注册 ≠ 启动：零真实连接、
零签发、零订阅者创建/启动；production_ready/release_ready/
public_ready 均 false 不变。

### 前一任务快照（M14-266 显式语音应用接线——详见 docs/evidence/m14-266-voice-app-explicit-wiring/README.md；本切片不改写、不弱化该证据）

**M14-266 显式语音应用接线（适配+包装，fake-only）**
worktree `ai-learning-os-worktrees/m14-266-voice-app-explicit-wiring`，
分支 `api/m14-266-voice-app-explicit-wiring`，基于 current main
`e0950f98`（PR #352 merge，即 M14-265 含其 Codex R1 修正）。
动因：M14-265 能从显式凭据构造 `ControlledVoiceSubscriberFactory`，
本切片补上最后的窄显式接线路径——把**已加载的设置对象**适配为
配置、构造工厂、以 keyword 显式传入既有 `create_app`。
**零隐式接线：不改 `app.main`（模块级 `app = create_app()` 原样
且不导入/不调用新包装器）、不改 `create_app` 签名/lifespan
实现、`create_app(None)` 与 `voice_subscriber_factory=None` 语义
不变（M14-262 契约）；不新增环境设置项、不声明已配置生产语音；
不改部署入口/compose/Docker/DB/迁移/Web/Android/Harmony；不启停
任何 API/LiveKit/ASR/TTS 服务；测试全用显眼假凭据与 fake
runtime 工厂。**交付：新增 `services/api/app/voice_app.py`——
①`VoiceAppSettingsLike`（runtime_checkable 最小设置协议）：恰三
必读属性——服务端 `livekit_url`/`livekit_api_key`/
`livekit_api_secret`（**故意不读 `public_livekit_url`**——公开
地址非服务端订阅者装配面）；②`voice_app_factory_config
(settings)`：属性访问全部在守卫内完成——缺失/抛错统一转
`VoiceAppWiringError` 通用净化消息（守卫后 `raise ... from
None`：`__cause__`/`__context__`/traceback 均无设置值/属性名/
URL/凭据/协作者异常文本）；TTL 用 `DEFAULT_TTL_SECONDS`（无
既有类型化设置，本切片不新增）；值级校验不在本层重复——由
M14-265 装配先行完成；③`create_app_with_voice_subscriber(
database_url, *, settings)`：适配 → 复用 M14-265
`build_voice_app_subscriber_factory`（凭据/URL/runtime 形状/
token/净化全部复用零重复）→ **恰一次**以 keyword 参数把同一
工厂实例显式传入既有 `create_app`；工厂失败（含设置值非法）
先于任何 FastAPI app 返回（绝不半装配）；设置对象必须显式
提供——模块绝不调用全局设置读取入口/读 env 文件/环境变量/
secret 文件/全局态。新增 `test_voice_app_wiring.py` **14 项
fake-only 契约测试**（TDD 先 RED 后 GREEN；签发器/runtime
工厂对均 monkeypatch 记录）：适配器恰映射服务端三字段
（public URL 被忽略断言 + TTL 默认）+ 零签发零协作者；
VoiceAppSettingsLike 结构兼容；缺属性（3 例 parametrize）/
属性抛错（消息带 JWT 形态）/非对象设置（4 例）净化失败且链
彻底抑制；非法 key/secret/URL（3 例）先于 runtime 工厂与
create_app 失败（复用 M14-265/264 错误类型与消息）；包装器恰
一工厂、恰一 create_app、位置参数原样透传、恰一 keyword、
返回值直通、装配零协作者；fake-only lifespan 集成——
`app.state.voice_subscriber_factory is factory`、管理器 open、
订阅者计数 0、/health 200、零签发零房间/流构造，关停 closed
零启动、退出后属性保留同实例；源码卫生（AST 导入白名单
{__future__, typing, fastapi, app.main, app.domain.voice_app_
factory, app.domain.voice_tokens} + 禁止调用含 get_settings/
build_voice_token + 文本级无配置/环境读取/动态逃逸/创建启动
形态）；main.py 默认不变锚定（裸 `app = create_app()` 存在、
无 voice_app 引用、M14-262 keyword-only 注入面保持）。验证与
结果（三文件 65 passed（14+39+12）、十文件合计 297 passed
（M14-265 基线 283 零回归）、ruff 两文件 All checks passed、
compileall 两文件 OK、git diff --check 干净、新增行 0 真实
secret/0 私有路径/0 U+FFFD/0 readiness 置 true）见
`docs/evidence/m14-266-voice-app-explicit-wiring/README.md`。
单本地 commit，不 push、不开 PR、不合并。

### 前一任务快照（M14-265 语音应用层工厂装配——详见 docs/evidence/m14-265-voice-app-factory-assembly/README.md；本切片不改写、不弱化该证据）

**M14-265 语音应用层工厂装配（纯域层，fake-only）**
worktree `ai-learning-os-worktrees/m14-265-voice-app-factory-assembly`，
分支 `api/m14-265-voice-app-factory-assembly`，基于 current
main `34bc8e27`（PR #351 merge，即 M14-264）。动因：M14-263
装配真实 runtime 工厂、M14-264 补上 room-aware token-provider
factory，但尚缺从**显式受控凭据**到 room-aware 服务端订阅者
token provider、再到 `ControlledVoiceSubscriberFactory` 的纯域
装配链。本切片补齐该链。**这不是应用运行时接线：不连
create_app（本切片不改 `services/api/app/main.py`）、不调
get_settings、不读 .env/环境变量、不改路由/readiness/compose/
DB/迁移/Web/Android/Harmony、不启动真实 LiveKit 连接或订阅；
测试全用显眼假凭据字符串，绝不引入真实 secret/token。**交付：
新增域模块 `voice_app_factory.py`——①`VoiceAppFactoryConfig`：
frozen+slots 显式不可变配置，恰承载 LiveKit URL/API key/
API secret/TTL 四项（TTL 默认 `voice_tokens.DEFAULT_TTL_
SECONDS`；凭据字段 `field(repr=False)` 抑制——repr 只含
类名/URL/TTL 非秘密字段，绝不外泄 key/secret，Codex R1
修正防意外日志泄漏）；②`build_room_aware_token_provider_factory(api_key,
api_secret, ttl_seconds)`：先行校验凭据（非空普通字符串——
非 str/bytes/空白拒绝）与 TTL（非布尔整数、30–86400 闭区间），
构造期零签发/零 LiveKit 调用/零日志/零持久化；返回的
provider factory 恰以调用方传入的 (room, identity) 调用
`build_voice_token(..., role=ROLE_SERVER_SUBSCRIBER)` 并只返回
`.token`（subscribe-only grants——join+subscribe、无发布/
数据通道/管理面，离线本地 JWT 验证锚定）；**凭据只作 provider
闭包的捕获局部变量**——绝不成为返回工厂的公开属性/持久值
（公开属性 repr/槽位字符串值/代码常量三面断言无秘密）；
③`build_voice_app_subscriber_factory(config)`：纯组合——config
类型校验 → 凭据/TTL 校验并构造 provider factory（不调用）→
URL 校验**复用** M14-264 `validate_livekit_url`（错误类型/
消息同源，绝不重复实现或放宽）→ 复用
`build_room_aware_controlled_voice_subscriber_factory`（URL/
runtime 形状/异常链抑制行为原样保持）；装配期零签发、零
runtime 协作者调用、绝不触发订阅者创建/启动；④配置失败通用
净化消息 + 守卫后 `raise ... from None`（`__cause__`/
`__context__` 均 None——URL/key/secret/token/协作者异常文本
绝不入错误或 traceback）；`build_voice_token` 运行期失败不在
装配层吞掉——沿既有 M14-261/264 净化 failed-start 路径流转。
新增 `test_voice_app_factory.py` **39 项 fake-only 契约测试**
（TDD 先 RED 后 GREEN；签发器 fake 记录全参数 + monkeypatch
runtime 工厂对）：provider 构造零签发零协作者；config
frozen+slots 不可变 + repr 凭据抑制（repr 含类名/URL/TTL、
无 FAKE_KEY/FAKE_SECRET/JWT 形态——Codex R1 修正）；非法 key/
secret（各 6–7 例）/TTL（7 例/
组合 3 例）/畸形 config（4 例）确定性失败且错误与 traceback
无敏感值、链彻底抑制；fake 签发器断言恰确 (room, identity)/
key/secret/ttl/role + 只返回 .token；不同 (room, identity) 对
独立；真实离线签发路径 verify_voice_token 断言 identity/room/
room_join/can_subscribe True、can_publish/can_publish_data False
与管理面全 False；签发失败装配/创建期零触发、仅订阅者 start
时进入既有净化 failed-start（`VoiceSubscriberFactoryError`、
链抑制、状态封存）；组合凭据先于 runtime 工厂、恰一次原样
URL、返回 `ControlledVoiceSubscriberFactory`、room-aware 行为
保持（idle 创建→start 才签发）、装配零协作者；非法 URL 复用
M14-264 净化（`VoiceRuntimeFactoryError` 同源消息、URL 值不
入错误、runtime 工厂零调用）；秘密不进返回工厂公开面；AST+
文本级源码卫生（导入白名单/禁止调用/无 app.main/settings/
环境读取/无动态逃逸/无创建与启动调用形态）。验证与结果
（三文件 160 passed、九文件合计 283 passed（M14-264 基线
244 零回归）、ruff 两文件 All checks passed、compileall 两
文件 OK、git diff --check 干净、新增行 0 真实 secret/0 私有
路径/0 U+FFFD/0 readiness 置 true）见
`docs/evidence/m14-265-voice-app-factory-assembly/README.md`。
单本地 commit，不 push、不开 PR、不合并。

### 前一任务快照（M14-264 room-aware 受控订阅者工厂——详见 docs/evidence/m14-264-room-aware-voice-subscriber-factory/README.md；本切片不改写、不弱化该证据）

**M14-264 room-aware 受控订阅者工厂（纯域层，fake-only）**
worktree `ai-learning-os-worktrees/m14-264-room-aware-voice-subscriber-factory`，
分支 `api/m14-264-room-aware-voice-subscriber-factory`，基于
current main `9248c42e`（PR #350 merge，即 M14-263）。动因：
M14-263 能装配真实 runtime 工厂，但 M14-261 的 token 协作者
是零参 callable——生产服务端订阅者 JWT 必须由传给
`create(room, identity)` 的**恰确** room/identity 派生，直接把
零参工厂注入应用启动会有为错误房间签发 token 的风险。本切片
补上 room-aware provider 路径。**fake-only：不改
`app.main.create_app`/FastAPI lifespan/app.state、不读 settings/
环境变量/LiveKit 凭据/API key/secret、不实现/不调用真实
`build_voice_token`（测试全用 fake provider factory）、不启动
真实 LiveKit 连接/零网络、不加 HTTP/readiness/部署/公开暴露、
不做流式 ASR/VAD/barge-in/pause-resume、不声明 M4-09 或缺口 3
关闭。**交付：①`voice_subscriber_factory.py` 扩展——构造器
token 协作者**二选一**：既有零参 `token_provider: Callable[[],
str]`（源/语义完全兼容）或新 room-aware
`token_provider_factory: Callable[[str, str], str]`；两者都缺/
都给确定性抛 `VoiceSubscriberFactoryError`（None 为「未提供」
哨兵——`token_provider=None` 落入配置错误，非 None 非 callable
仍落协作者错误）；构造仍零协作者调用。room-aware 路径：
`create()` 仍先校验 room/identity 再装配（零 provider/room/
stream 调用）；以捕获已校验 canonical_room/canonical_identity
的**零参闭包**适配 `ServerVoiceSubscriber`——provider factory
仅在订阅者启动时被调用、收到恰确的该句柄 room/identity；返回
token 只进订阅者启动局部（经闭包直转 room.connect），绝不存于
工厂/句柄/投影。②`voice_runtime_factory.py` 增补
`build_room_aware_controlled_voice_subscriber_factory(url,
token_provider_factory)`——与零参版同一顺序契约（URL 校验
（M14-263 语义原样复用）→ provider factory callable 校验（先于
runtime 工厂）→ `livekit_runtime_factories(validated_url)` 恰一次
→ 引用透传构造 room-aware 受控工厂）；装配零调用（provider/
room/stream/create 全零）；runtime 工厂对调用抽取为共享私有
助手 `_runtime_factory_pair`（**Codex R1 修正**：解包与
callable/None 形状验证在守卫路径内完成——畸形返回值不再以
ValueError/TypeError 从调用方解包处逃逸，任何畸形形状（长度
错误/非可迭代/元素非 callable/抛错）统一转净化错误且异常链
彻底抑制）。既有
净化/异常链抑制/每 create 独立 sink/句柄投影/管理器兼容/关停
语义全部保持。测试更新：`test_voice_subscriber_factory.py`
+9 项（构造二选一拒绝/非 callable room-aware 拒绝/create 零
调用 idle 句柄/start 恰确 room+identity+token 到连接（fake
房间记录收到的 token）/双房间独立 provider 调用与 token/
provider 失败净化+链抑制/token 不入投影/零参路径回归守卫）；
`test_voice_runtime_factory.py` +17 项（room-aware URL 先行/
非 callable 先于 runtime/恰一次原样 URL+引用透传+装配零调用/
装配出的工厂创建 idle 句柄/runtime 失败净化/零参装配回归
守卫；**R1 修正**——两个 builder 各 4 例畸形 runtime 返回
形状（3 元组/1 元组/非可迭代/元素非 callable，携带假标记与
JWT 形态）全转净化错误、`__cause__`/`__context__` 均 None、
str/traceback 零泄漏、恰一次尝试）；既有非 callable 测试按
None 哨兵新语义调整（None→
配置错误、非 None 非 callable→协作者错误）。验证与结果
（focused 双文件 121 passed、八文件合计 244 passed（M14-263
基线 218 零回归）、ruff 四文件 All checks passed、compileall
四文件 OK、git diff --check 干净、新增行 0 secret/0 私有
路径/0 U+FFFD/0 readiness 置 true）见
`docs/evidence/m14-264-room-aware-voice-subscriber-factory/README.md`。
单本地 commit，不 push、不开 PR、不合并。

### 前一任务快照（M14-263 真实 LiveKit 工厂受控装配——详见 docs/evidence/m14-263-voice-livekit-factory-assembly/README.md；本切片不改写、不弱化该证据）

**M14-263 真实 LiveKit 工厂受控装配（纯域函数，fake-only）**
worktree `ai-learning-os-worktrees/m14-263-voice-livekit-factory-assembly`，
分支 `api/m14-263-voice-livekit-factory-assembly`，基于 current
main `d7ee1806`（PR #349 merge，即 M14-262）。动因：M14-262 打开
了工厂的应用层注入面，但尚无一个受控的、经过校验的装配函数把
真实 runtime 工厂（`voice_runtime.livekit_runtime_factories`）
装进受控工厂——本切片交付 M14-262 之后的下一个窄后端基础件：
纯域装配函数。**fake-only：不改 `app.main.create_app`/FastAPI
lifespan/app.state、不读 settings/环境变量/凭据/token 材料、
不启动订阅者/房间/音频流/LiveKit 连接（装配即返回）、不加
HTTP 路由/readiness/公开暴露、不做流式 ASR/VAD/barge-in/
pause-resume、不声明 M4-09 或缺口 3 关闭；测试 monkeypatch
`livekit_runtime_factories`——零真实 LiveKit 调用。**交付：
新增域模块 `voice_runtime_factory.py`——①
`validate_livekit_url(url)`：非空普通字符串；仅 `ws`/`wss`
scheme；主机名存在且非空；userinfo（用户名/密码）缺席；query
与 fragment 缺席；端口可解析为 1–65535 整数（urlsplit 解析
失败/越界/保留 0 均拒绝）；失败抛 `VoiceRuntimeFactoryError`
通用净化消息——**URL 原文绝不进错误文本**（URL 可携带凭据
形态）；通过即原样返回（不规范化）。②
`build_controlled_voice_subscriber_factory(url, token_provider)`：
顺序契约——URL 校验 → token-provider callable 校验（均先于
runtime 工厂调用；绝不调用 provider、不存储/检视其返回值）→
`livekit_runtime_factories(validated_url)` **恰一次**（返回
闭包对——调用本身零 SDK 构造、零网络）→ room/audio-stream
工厂与 token-provider callable 以引用透传
`ControlledVoiceSubscriberFactory`（构造零副作用，M14-261 契约）
→ 装配即返回，绝不触发订阅者创建/启动路径；runtime 工厂失败
（含返回形状错误）统一转通用净化错误且**异常链彻底抑制**
（except 块之外 `raise ... from None`——`__cause__`/
`__context__`/序列化 traceback 均无协作者文本）。新增
`test_voice_runtime_factory.py` **37 项 fake-only 契约测试**
（monkeypatch `voice_runtime_factory.livekit_runtime_factories`
为记录型 fake，零真实连接；TDD 先 RED 后 GREEN）：合法 ws/wss
（含带端口）恰一次原样 URL + 结果为
`ControlledVoiceSubscriberFactory`；validate 原样返回；三
callable 白盒身份同一透传且装配零调用；装配出的工厂可用
fake room/audio 协作者创建 `ControlledVoiceSubscriberHandle`
（协议兼容、idle 未启动、token/room/stream 零调用）；非法
URL 24 例 parametrize（非字符串/bytes/空白/无 scheme/错误
scheme/缺主机名/userinfo/query/fragment/端口 0、99999、非数字、
负数）确定性失败且 runtime 工厂与 token provider 零调用；
validate 直拒抽查；非 callable token provider（4 例）先于
runtime 工厂失败；runtime 工厂异常（消息带 JWT 形态）转净化
错误——str 无 boom/JWT、`__cause__`/`__context__` 均 None、
traceback 序列化干净、恰一次尝试；源码卫生（AST 导入白名单
__future__/urllib.parse/collections.abc/typing/两个同域模块；
禁止调用清单含 connect；无 app.main/get_settings/os.environ/
getenv/SECRET/API_KEY 文本；无 __import__/eval/exec/create(
动态逃逸）。验证与结果（focused 37 passed、八文件合计
218 passed（37+58+14+21+26+44+6+12，M14-262 基线 181 零回归）、
ruff 两文件 All checks passed、compileall 两文件 OK、
git diff --check 干净、新增行 0 secret/0 私有路径/0 U+FFFD/
0 readiness 置 true）见
`docs/evidence/m14-263-voice-livekit-factory-assembly/README.md`。
单本地 commit，不 push、不开 PR、不合并。

### 前一任务快照（M14-262 受控订阅者工厂 lifespan 注册——详见 docs/evidence/m14-262-voice-subscriber-lifespan/README.md；本切片不改写、不弱化该证据）

**M14-262 受控订阅者工厂 lifespan 注册（显式可选注入，fake-only）**
worktree `ai-learning-os-worktrees/m14-262-voice-subscriber-lifespan`，
分支 `api/m14-262-voice-subscriber-lifespan`，基于 current main
`c1956f81`（PR #348 merge，即 M14-261）。动因：M14-261 交付了
纯域受控工厂，但应用层尚无显式所有权把它接进生命周期。本切片
把 `ControlledVoiceSubscriberFactory` 以**显式可选注入**接进
`create_app`——不构造默认生产工厂、不连真实 LiveKit。
**fake-only：不导入/不调用真实 LiveKit SDK、不调用
livekit_runtime_factories、不在 main.py 读 LiveKit 凭据/构造
token provider、注册 ≠ 启动（仅当调用方经管理器显式 start 才
创建订阅者）、不加 HTTP 端点/readiness 检查、不做流式 ASR/
VAD/barge-in/pause-resume、不声明 M4-09 或缺口 3 关闭。**
交付：`services/api/app/main.py` 保守扩展——①`create_app` 新增
keyword-only 可选参数 `voice_subscriber_factory:
ControlledVoiceSubscriberFactory | None = None`（函数签名首段
即校验：非 None 必须为 `ControlledVoiceSubscriberFactory` 实例，
否则在返回 app 之前抛 `ValueError`——lifespan 绝不半启动；
None/省略 = 不注册任何工厂）；②lifespan 启动期（管理器接线后、
`yield` 前）：注入存在时把**同一实例**挂到
`app.state.voice_subscriber_factory`（实例同一性：期间 `is`
注入工厂、退出后属性保留同实例供诊断）；未注入则**不安装该
属性**（`create_app(None)` 继续只暴露管理器——无隐式生产
工厂）；③管理器所有权与关停零变化：构造容量/`close 即排空`
顺序（先于 worker stop 与 engine dispose）/幂等语义全部保持
（既有 lifespan 测试锚定零回归）。新增
`test_voice_subscriber_lifespan.py` **12 项 fake-only 契约测试**
（全合成 fake room/stream/track/frame，零真实网络/凭据；TDD
先 RED 后 GREEN）：非法非 None 注入（object/str/int/lambda/
类引用）在返回 app 前抛 ValueError；省略/None 注入不安装属性
（期间与退出后均无）；注入工厂 lifespan 期间安装且身份同一
（退出后属性保留、管理器 closed）；两个独立 app/工厂互不共享
（管理器实例亦独立）；集成一——注册工厂可创建句柄（注册 ≠
启动、零连接零 token 调用）、管理器零参闭包 start 拥有并启动
（active/room/identity 净化投影、无凭据键、零 JWT 形态）、帧
到达有界汇（frame_count/byte_count 精确、序列化无 JWT/无帧
字节）、显式 stop 移除条目、退出后 close 成功且幂等（无双重
停止）；集成二——关停时仍活跃的订阅者被既有 close 路径恰排空
一次（disconnect 恰 1、subscriber_count 0、closed；再 close
幂等返回首次排空记录结果）；源码卫生——main.py 无
`ControlledVoiceSubscriberFactory(` 构造调用、无 livekit
导入/`livekit_runtime_factories`、无 os.environ/getenv 新增
读取、恰一个守卫式 `app.state.voice_subscriber_factory =`
赋值、注入参数 keyword-only 且默认 None（inspect.signature
锚定）、管理器关停顺序不变（close < worker.stop < engine
.dispose、无 stop_all、VoiceRuntimeManager 构造仍恰一处缩进
锚定）。验证与结果（focused 12 passed、七文件合计 181 passed
（12+58+14+21+26+44+6，M14-261 基线 169 零回归）、ruff 两文件
All checks passed、git diff --check 干净、新增行 0 secret/0
私有路径/0 U+FFFD/0 readiness 置 true）见
`docs/evidence/m14-262-voice-subscriber-lifespan/README.md`。
单本地 commit，不 push、不开 PR、不合并。

### 前一任务快照（M14-261 受控语音订阅者工厂——详见 docs/evidence/m14-261-controlled-voice-subscriber-factory/README.md；本切片不改写、不弱化该证据）

**M14-261 受控语音订阅者工厂（纯域装配层，fake-only）**
worktree `ai-learning-os-worktrees/m14-261-controlled-voice-subscriber-factory`，
分支 `api/m14-261-controlled-voice-subscriber-factory`，基于
current main `6a9fca8b`（PR #347 merge，即 M14-260）。动因：
M14-260 补上事件/帧的有界计量归宿后，域内仍缺一个把协作者
（token provider / room factory / audio-stream factory）装配成
订阅者+汇的受控工厂——本切片交付 M14-260 之后的下一个窄后端
基础件：纯域、构造零副作用、参数先行校验的
`ControlledVoiceSubscriberFactory`。**fake-only：不导入/不调用
真实 LiveKit SDK、不调用 livekit_runtime_factories、不进
lifespan/app.state、不加 HTTP 路由、不改 readiness 语义、不连
真实房间服务、不做流式 ASR/VAD/barge-in/pause-resume、不声明
M4-09 或缺口 3 关闭。**交付：新增域模块
`voice_subscriber_factory.py`——①构造注入三协作者 callable +
正数 `max_events`（非 callable 协作者/非正上限确定性抛
`VoiceSubscriberFactoryError`）；构造零副作用：不调用任何注入
callable、无网络/磁盘/进程/定时器/线程/事件循环操作（测试
锚定三计数恒 0）；②`create(room, identity)` 参数先行校验：
room 与既有公开边界 `^[A-Za-z0-9_-]{3,64}$` 同口径（非字符串/
bytes/空白/长度 2 与 65/非法字符集/控制字符确定性拒绝）；
identity 采用**同一保守正则**——不放宽 room 语义，且与
`new_identity()` 的 `student-xxxxxxxx` 形态及既有 `server-sub-*`
服务端命名兼容；无效参数在任何协作者调用之前失败（订阅者根本
未构造）；③每次 create 新建一个 `ServerVoiceSubscriber` + 一个
**独立** `BoundedVoiceFrameSink`（token provider 以 callable
引用透传订阅者——create 绝不调用它；无共享可变订阅者/汇状态，
帧与事件只进本订阅者自己的汇）；④返回
`ControlledVoiceSubscriberHandle`：结构满足
`ManagedSubscriberLike`（async start/stop + state 委托订阅者），
另暴露 `sink_snapshot()` 有界净化汇快照；句柄绝不暴露原始 sink
对象/订阅者内部/token/音频字节；`state()` 对订阅者投影再做
JWT 形态递归净化（纵深防御——外部音轨 sid 携带 token 形态也进
不了公开投影）；⑤协作者失败统一通用净化错误且**异常链彻底
抑制**——在 except 块之外 `raise ... from None`，`__cause__`/
`__context__`/序列化 traceback 均无原始异常文本（token provider
失败由订阅者转 failed 终态，句柄据此抛通用启动失败——
fail-closed）；⑥fake-only 与 `VoiceRuntimeManager.start()`
集成：`create` 直接作为管理器零参工厂闭包体，成功启动
（active 投影）、stop 移除条目并断开房间。新增
`test_voice_subscriber_factory.py` **58 项 fake-only 契约测试**
（全合成 fake，零真实网络/凭据；TDD 先 RED 后 GREEN）：构造
零副作用/非 callable 协作者/非正上限；room 与 identity 校验
成功/失败全集；无效参数三协作者零调用（room、identity 两组
parametrize）；每次 create 独立订阅者与汇 + 初始投影；帧只到达
本订阅者汇且计数递增（双订阅者隔离）；ManagedSubscriberLike
结构兼容 + 公开面无 sink/subscriber/token；VoiceRuntimeManager
集成（start active + stop 条目移除）；停止清理顺序保持订阅者
拥有（stream_close×2 → room_disconnect）；快照有界净化（脏
注入 JWT 形态 sid——序列化无 JWT/无帧字节/无异常文本/无私有
路径、events 截断到注入上限、sink 顶层恰六字段）；token
provider/room factory 失败通用错误 + `__cause__`/`__context__`/
traceback 三面链抑制；AST 级源码卫生（导入白名单
re/collections.abc/typing/两个同域纯模块 + 禁止调用清单 +
无 asyncio 调度 + 无 __import__/eval/exec 逃逸）。验证与结果
（focused 58 passed、六文件合计 169 passed（58+14+21+26+44+6，
M14-260 基线 111 零回归）、ruff 两文件 All checks passed、
git diff --check 干净、新增行 0 secret/0 私有路径/0 U+FFFD/
0 readiness 置 true）见
`docs/evidence/m14-261-controlled-voice-subscriber-factory/README.md`。
单本地 commit，不 push、不开 PR、不合并。

### 前一任务快照（M14-260 有界语音帧计量汇——详见 docs/evidence/m14-260-voice-frame-sink/README.md；本切片不改写、不弱化该证据）

**M14-260 有界语音帧计量汇（纯域层，fake-only）**
worktree `ai-learning-os-worktrees/m14-260-voice-frame-sink`，
分支 `api/m14-260-voice-frame-sink`，基于 current main
`e81d1b7b`（PR #346 merge，即 M14-259）。交付纯域层同步计量汇
`BoundedVoiceFrameSink`（结构满足 `EventSinkLike`）：事件白名单
五字段净化投影 + 环形最新-N（默认 64 与订阅域同约定）+ 全量
计数含被淘汰者 + 已知字段仅接受 str/None（其他类型统一固定占位
`[INVALID-FIELD]`，绝不 str() 化 bytes）+ str 净化后确定性截断
512 字符 + JWT 形态正则纵深脱敏 + 原始事件对象绝不保留；帧仅
bytes/bytearray/memoryview 有效、只读 len(data) 计数计量，绝不
复制/保留帧字节，无效/缺失/非有效类型帧一律计数不抛出；
snapshot 恰六个有界字段、每次全新拷贝；运行时导入严格限定
re/collections/typing（AST 级锚定），零网络/磁盘/进程/线程/
定时器/事件循环。14 项 fake-only 契约测试（含
ServerVoiceSubscriber 集成契约；supervisor R1 三项修正已 amend），
五文件合计 111 passed 零回归；ruff All checks passed、
git diff --check 干净。零接线：无生产订阅者工厂、无 lifespan/
app.state/HTTP/readiness 变更、零真实网络、无流式 ASR/VAD/
barge-in/pause-resume，计数不变 implemented 60 / partial 3。

### 前一任务快照（M14-259 FastAPI lifespan 拥有 VoiceRuntimeManager——详见 docs/evidence/m14-259-voice-runtime-lifespan/README.md；本切片不改写、不弱化该证据）

**M14-259 FastAPI lifespan 拥有 VoiceRuntimeManager（fake-only 接线）**
worktree `ai-learning-os-worktrees/m14-259-voice-runtime-lifespan`，
分支 `api/m14-259-voice-runtime-lifespan`，基于 current main
`981c40c8`（PR #345 merge，即 M14-258）。`main.py` 保守修改
（+14/−1）：既有 `lifespan` 内、启动依赖装配完成后、`yield`
之前——构造**恰一个** `VoiceRuntimeManager` 并赋值
`app.state.voice_runtime_manager`（快照状态经管理器自身
`snapshot()` 透出）；`yield` 包 try/finally，`finally` 中
`await voice_runtime_manager.close()` 关停时**总是**执行且
**先于** parse worker stop 与数据库 engine dispose（绝不另调
`stop_all()` 双排空）；每 create_app()/lifespan 恰一实例，无
模块级实例/全局单例/线程/嵌套事件循环/`asyncio.run`/进程池/
调度器/后台任务。新增 `test_voice_runtime_lifespan.py` **6 项
fake-only 契约测试**（进入前未接线；活跃期 open、退出后同一
实例 closed（含真实 /health 200）；SQLite 模式同样接线并关闭；
两 app 实例独立；fake 订阅者关停恰停一次；再 close 幂等不双停；
源码卫生锚定）。验证：focused 6 passed、四文件合计 75 passed
（6+44+21+4，M14-258 基线 44 零回归）、ruff All checks passed、
git diff --check 干净。零生产订阅者工厂、无 voice HTTP 路由与
readiness 契约变更、零真实 LiveKit 连接/流式 ASR/VAD/barge-in/
pause-resume，计数不变 implemented 60 / partial 3。

### 前一任务快照（M14-258 语音运行时管理器关闭/排空边界——详见 docs/evidence/m14-258-voice-runtime-shutdown/README.md；本切片不改写、不弱化该证据）

**M14-258 语音运行时管理器关闭/排空边界（fake-only）**
worktree `ai-learning-os-worktrees/m14-258-voice-runtime-shutdown`，
分支 `api/m14-258-voice-runtime-shutdown`，基于 current main
`32c8715a`（PR #344 merge，即 M14-257）。voice_runtime_manager.py
**保守扩展**（订阅者控制器/LiveKit 适配层/路由零触碰；fake-only、
FastAPI 独立）：显式 open/draining/closed 生命周期状态；start()
排空/关闭屏障（factory 构造之前拒绝，closed 永拒、draining
临时拒）；stop_all() 排空屏障（共享排空任务 + asyncio.shield
并发去重绝不双停、含 pending 键、finally 恢复屏障、正常完成回
open）；close() 永久终态（入口即刻生效、幂等、并发去重、确定
性排空、无重开）；排空单项失败计数继续，结果恒纯计数
{stopped, failed}；M14-257 全语义保持。44 项 fake-only 测试
（36 基线零回归 + 8 新增，三项 RED 抽查）——零真实网络/无
FastAPI 接线，计数不变 implemented 60 / partial 3。验证见
`docs/evidence/m14-258-voice-runtime-shutdown/README.md`。

### 前一任务快照（M14-257 FastAPI 独立语音运行时管理器——详见 docs/evidence/m14-257-voice-runtime-manager/README.md；本切片不改写、不弱化该证据）

**M14-257 FastAPI 独立语音运行时管理器（fake-only；R1 修正后定稿）**
worktree `ai-learning-os-worktrees/m14-257-voice-runtime-manager`，
分支 `api/m14-257-voice-runtime-manager`，基于 current main
`31d67a65`（PR #343 merge，即 M14-256）。动因：M14-256 交付了
订阅控制器与 runtime 适配层，但缺少显式所有者为未来 API lifespan
管理订阅者生命周期作用域。本切片交付 **FastAPI 独立**的管理器/
注册表——**fake-only：不连接 LiveKit、不接 FastAPI startup/
lifespan、不新增/改动任何 HTTP 路由、不做流式 ASR/VAD/barge-in/
pause-resume**。交付：新增域模块 `voice_runtime_manager.py`——
①`ManagedSubscriberLike` 协议（async-native 最小生命周期面：
async start/stop + 已净化有界 state()；不要求继承
ServerVoiceSubscriber，管理器不暴露房间/token/流内部）；②
`validate_key`（不透明键严格校验：非空 strip 规范、无控制字符
（<0x20/0x7F）、≤128；" a " 与 "a" 同键；绝不解释为路径/
URL）；③`VoiceRuntimeManager` 显式构造注册表（构造注入正数
容量与每订阅者投影事件上限；零全局态/零 asyncio.run/嵌套循环/
线程/进程池——文本契约锁定）：`start(key, factory)` 每键至多一
实例——并发/重复调用经 `_starting` 任务复用首次结果（factory
恰一次）、**容量在 factory 构造之前检查**（满载零构造零注册）、
factory/start 失败零注册残留（start 失败先尽力 stop 再抛通用
净化错误，异常文本绝不透传）、在册终态键拒绝重启（绝不静默
替换）；`stop(key)` 成功即移除条目（释放容量）、幂等（未知键
no-op）、订阅者 stop 抛错时条目仍移除（fail-closed：清理状态
未知绝不显示 active）并抛通用错误；`stop_all()` 键排序确定性
遍历、单项失败不阻断其余（{stopped,failed} 计数）；`snapshot()`
白名单键投影（status/room/identity/audio_track_count/audio_
track_ids/event_count + events 截断）——任意非法键（异常文本/
凭据/帧字段）在投影处丢弃，字符串值再过 JWT 正则（纵深防御，
脏 fake 实证）。voice_subscription/voice_runtime/voice_tokens/
voice.py 全部零触碰。新增 test_voice_runtime_manager.py **36 项
fake-only 契约测试**（键校验 9 组参数化/容量前置（RED 抽查 A）/
注册投影与截断/并发去重恰一实例（RED 抽查 B）/独立键/factory
与 start 失败零残留/stop 幂等与 stop_all 容错/终态拒绝重启/
脏投影净化/async-native 纪律文本契约/真实 ServerVoiceSubscriber
集成式（结构等价迷你 harness——订阅者行为已由其 21 项锁定，
此处只验管理面与真实 state 键域契合））。**supervisor R1 四项
修正（amend 回原提交）**：①容量预留含进行中启动（并发不同键
max=1 下恰一幸存，另一在构造前拒）；②stop/stop_all 覆盖 pending
键（等待启动落定再停/移除；启动自清失败则 stop no-op）；③
_starting 归属清理由启动任务完成回调负责 + 调用方 shield——取消
不破坏同键去重（回调兼消费任务异常防 unobserved）；④包装错误
一律 from None——__cause__/traceback 零异常文本外泄；新增 6 项
R1 聚焦测试（30→36，四项 RED→GREEN 实证）。验证与结果
（focused 36 passed、五文件合计 128 passed、ruff changed 路径
All checks passed、git diff --check 干净、新增行 0 secret/0
私有路径/0 U+FFFD/0 readiness 置 true）见
`docs/evidence/m14-257-voice-runtime-manager/README.md`。单本地
commit，不 push、不开 PR、不合并。

### 前一任务快照（M14-256 LiveKit Python runtime 适配层——详见 docs/evidence/m14-256-livekit-runtime-adapter/README.md；本切片不改写、不弱化该证据）

**M14-256 LiveKit Python runtime 适配层（async-native，fake-only）**
worktree `ai-learning-os-worktrees/m14-256-livekit-runtime-adapter`，
分支 `api/m14-256-livekit-runtime-adapter`，基于 current main
`b3e66222`（PR #342 merge，即 M14-255）。动因：M14-255 订阅控制器
是同步协议，与 livekit realtime SDK 真实形态（rtc.Room.connect/
disconnect 与 rtc.AudioStream.aclose 均 async、AudioStream 为
async 迭代器）之间缺一座显式声明依赖的 async-native 适配层。
**全部行为 fake 验证（零网络/零真实服务）；不接 FastAPI
startup/lifespan、不做 ASR/VAD/barge-in/pause-resume、不开任何
网络 socket。**交付：①requirements.txt 新增 `livekit>=1.1,<1.2`
（realtime 发行版，本地已装 1.1.16；与 REST 签发包 livekit-api
并列，零安装动作仅声明）；②voice_subscription.py async-native
演进——RoomLike.connect/disconnect 与 AudioStreamLike.close 协议
改 Awaitable，start/stop 与全部清理/失败路径 async def；事件
回调经 _dispatch（ensure_future + 任务集追踪）调度，SDK 同步
事件分发由适配层桥接；start 幂等升级为并发重复调用等待同一首次
任务；stop 清理顺序扩为残留事件任务→全部音频流→房间断开
（_cancel_pending_tasks 排除当前任务——失败路径可能正运行在
事件任务里，取消自己会死锁）；零 asyncio.run/零嵌套循环/零线程
桥（文本契约锁定）；token 只在内存局部变量、帧不缓存、
fail-closed、有界净化 state、终态不可重启全部保持（20 项测试
迁移后全绿）；③新增 voice_runtime.py——normalize_track_kind
（SDK 枚举 KIND_AUDIO=1/KIND_VIDEO=2/KIND_UNKNOWN=0、裸 int、
str 输入统一映射 audio/video/unknown，未知值安全落 unknown、
bool 显式拒绝）；LiveKitRoomAdapter（**URL 保存在适配器**，
控制器 await connect(token) 把 (url, token) 恰按序传 rtc.Room.
connect；on() 事件参数桥接——track-like 替换为 _Normalized
TrackView：kind 归一化 + 其余属性 __getattr__ 代理直通原始
track（sid/frames/SDK 媒体句柄对下游工厂可达——初版只暴露
sid/kind 会吞掉真实 track 能力面，集成调试发现后修正））；
LiveKitAudioStreamAdapter（消费 rtc.AudioStream async 迭代器：
set_frame_handler 启动消费任务逐帧原样转发不复制不缓存；await
close 先 cancel 任务等待真正退出再 await aclose，幂等）；
livekit_runtime_factories(url) 工厂对（测试 monkeypatch rtc
命名空间零网络覆盖同一装配面）；④公开 voice token 端点与
student/server-subscriber 角色语义零改动（邻居 16+29 项全绿）。
新增 test_voice_runtime.py **26 项**（依赖 pin/import 面 2、
RoomAdapter 顺序 2（RED 抽查：反转参数序即失败）、kind 归一化
15 组参数化、AudioStream 帧同一性直转/close 顺序幂等、控制器×
真实工厂装配 3（happy path/connect 失败/stream 失败——JWT 零
泄漏）、async-native 纪律文本契约、R1 流消费失败 fail-closed
集成）+ test_voice_subscription.py
21 项 async 迁移（语义零回归，新增并发幂等 start 断言 + R1
事件 handler 异常 fail-closed）。
验证与结果（supervisor R1 两项修正 amend 回原提交：事件处理异常与流消费
异常均由「只发事件停留 active」改为 fail-closed 清资源进 failed
终态——set_error_handler 显式错误回调契约，异常文本不传入回调；
两项均含 RED 抽查。focused 21+26 passed、四文件合计 92 passed、ruff
changed 路径 All checks passed、git diff --check 干净、新增行
0 真实 secret/0 私有路径/0 U+FFFD/0 readiness 置 true）见
`docs/evidence/m14-256-livekit-runtime-adapter/README.md`。单本地
commit，不 push、不开 PR、不合并。

### 前一任务快照（M14-255 服务端 LiveKit 订阅基础——详见 docs/evidence/m14-255-livekit-subscription-foundation/README.md；本切片不改写、不弱化该证据）

**M14-255 服务端 LiveKit 订阅基础（域层 foundation）**
worktree `ai-learning-os-worktrees/m14-255-livekit-subscription`，
分支 `api/m14-255-livekit-subscription`，基于 current main
`0f89567b`（PR #341 merge，即 M14-254）。动因：M14-252/M14-254
打通了 Web 侧 LiveKit 管理输入，但服务端对学习者已发布音轨零订阅
能力。本切片交付第一个窄后端基础件，**全部行为用注入 fake 验证
（零网络/零运行时），不是流式 ASR、不是运行时集成**。交付：
①voice_tokens.py 新增 `ROLE_SERVER_SUBSCRIBER = "server-subscriber"`
与 `_server_subscriber_grants`（恰好 join+subscribe：can_publish/
can_publish_data 显式 False，管理/录制/agent/hidden 全默认空）；
`VOICE_ROLES` 扩为两角色、新增 `PUBLIC_VOICE_ROLES=(ROLE_STUDENT,)`
——公开 /token 端点改用后者校验，外部请求 server-subscriber 依旧
422「未知角色」（公开行为零变化，契约测试实证 student 200/
server-subscriber 422）；②新增域层 `voice_subscription.py` 的
`ServerVoiceSubscriber`：构造注入 room/identity/token provider/
Room 工厂/AudioStream 工厂/事件汇；start 幂等（active 期 no-op，
终态重启抛 VoiceSubscriptionError——单实例单连接）；stop 幂等且
确定顺序清理（先全部音频流按 sid 排序、后房间断开）；state() 有界
净化投影（环形事件 64 条 + 全量计数，无 token/帧字节/凭据字段）；
token 只在内存局部变量直达 room.connect——绝不入 state/事件/日志/
错误（失败消息为白名单通用文案，注入异常携带 JWT 形态亦无法穿透）；
音频帧原样转发 sink 不缓存；token/connect/audio_stream 失败先清
全部已获资源再 failed 终态 + 安全类别（token/connect/audio_
stream/cleanup）+ 通用净化消息；cleanup 失败尽力而为不阻塞
stopped；轨退订 close 失败同样 fail-closed（清剩余流 + 断房间 +
failed 终态——supervisor 修正 2）；远端断开后不保留死房间引用
（修正 3）；仅消费 kind=="audio" 轨，非 audio 安全忽略；③零 FastAPI
startup/lifespan 接线、零 HTTP 端点新增/改动、不调 ASR/TTS/VAD/
barge-in/pause-resume；④新增 test_voice_subscription.py **20 项
fake-only 契约测试**（grants 边界 3 + happy path 5 + 失败路径 5 +
幂等有界 4 + 构造校验；RED 抽查：临时移除 _fail 清理两行即
connect/audio_stream 失败两项测试失败、恢复后全绿——钉住真实
行为）。不声明运行时 LiveKit 连接、流式 ASR、VAD、barge-in、
pause/resume 或缺口 3/M4-09 关闭（计数不变 implemented 60 /
partial 3）；未启停任何生产/运行时服务、未连接真实 LiveKit、
未触碰 DB/凭据（测试 JWT 均为合成假值）。验证与结果
（focused 20 passed + 邻居 test_voice_tokens + test_voice_
providers 合计 65 passed、ruff changed 路径 All checks passed、
git diff --check 干净、新增行 0 secret/0 私有路径/0 U+FFFD/
0 readiness 置 true）见
`docs/evidence/m14-255-livekit-subscription-foundation/README.md`。
单本地 commit，不 push、不开 PR、不合并。

### 前一任务快照（M14-254 VoiceStudio LiveKit 输入真实浏览器验收 harness——详见 docs/evidence/m14-254-voice-livekit-real-browser/README.md；本切片不改写、不弱化该证据）

**M14-254 VoiceStudio LiveKit 输入真实浏览器验收 harness**
worktree `ai-learning-os-worktrees/m14-252-voice-livekit-input`（历史
目录名复用），分支 `web/m14-254-voice-livekit-real-browser`，基于
current main `47c39043`（PR #339 merge，即 M14-252；main CI
38103803209 5/5 绿）。动因：M14-252 证据明确说真实 LiveKit 服务 +
真实浏览器麦克风 E2E 覆盖缺位——本切片交付可重复的 supervisor
运维 harness，对既有 live API/LiveKit 栈验证真实 M14-252 路径。
**这是验证 harness 切片：不新增服务端订阅/流式 ASR/VAD/barge-in/
pause/resume 或任何用户可见语音功能，不声明 M4-09 或缺口 3 关闭。**
本切片交付：①voice-studio.tsx 增非敏感 DOM 契约属性（根
data-voice-studio、data-mic-phase={micPhase} 四态、
data-voice-session-id={权威 session_id}——只绑定非凭据值，token/
JWT/identity 零暴露，hygiene 新断言钉住）；②新增
`infra/verify_voice_studio_livekit_input.py`（经 importlib 复用
verify_web_livekit_client.py 全部加固模式：API 只读 preflight +
契约派生 LiveKit 探测、既有验收用户 login-only 认证（只调业务
登录端点，零注册零播种，token 只进内存）、
真实 node 直启 next start + 精确 PID 树回收（绝不按端口/进程名扫
杀）、Chromium fake 麦克风 + 免授权 UI + microphone permission、
LOOPBACK 严格开关、JWT 正则脱敏与分窗 console 断言）——流程：UI
登录 → GET /api/v1/papers 确定性选卷（AIOS_VOICE_PAPER_ID 显式
override/空串/缺失全部 fail-closed，零播种）→ /voice/<paperId> →
等 data-voice-session-id 非空 + 语音按钮就绪 → **网络监听先于语音链
安装**（只记净化元数据：method/path/status/timing、token 请求 room、
transcribe 的 multipart 字节数与顶层 content-type；multipart 体内
audio/wav part 与 answer.wav 文件名以内存子串断言布尔化，原始音频
字节绝不保留；token 响应体从不读取）→ 点语音作答 → 等
data-mic-phase="recording" → 持续 1.5s → 点停止 → 等回 idle →
硬断言：token 恰一次且 room===voice-<session_id>、transcribe 恰一次
200 multipart audio/wav answer.wav 非空、验证窗 console/pageerror
零（登录窗噪声单独记录）、DOM 与序列化报告零 JWT（递归脱敏 + 自检
命中改判 failed）→ 三张截图 + results.json（verdict/checks/净化
network/browser/livekit_probe 段，无凭据字段）落 gitignored
.verify/ → finally 精确 PID 树回收；空 transcript/诚实 clarify/
error 可接受——仅当 transcribe HTTP 链成功，不构成流式 ASR 声明）；
③新增 services/api/tests/test_verify_voice_studio_livekit_input.py
**44 项零网络契约测试**（select_paper 五路径、token room 派生与
摘要白名单、transcribe 事实净化（原始字节不返回）、verify_network_
facts fail-closed 十路径（缺 room/错 room/重复/零次/非 200/非
multipart/缺 wav part/空体）、JWT 防线（find/report_has_jwt/
sanitize_tree 不改写原值/不可序列化保守判脏）、phase 四态契约、
DOM 属性绑定零凭据、进程回收复用邻居（源码零 /IM/pkill/killall/
netstat/Get-Process/wmic 扫杀模式）、监听先于导航/console 恰一次
clear/token 响应体零读取（.body()/.text() 不出现）/autoplay flag
入报告/硬断言锚点齐全）。**本切片只交付 harness 与 mock 契约验证：
真实栈运行（对 live API/LiveKit + 真浏览器）保留给 supervisor 显式
执行，本提交不预声明任何真实运行结果**；未启停任何运行时服务
（未跑 harness 主流程——契约测试全部零网络零浏览器），未读/未存
任何真实 secret/JWT（测试 JWT 形态均为合成假值）。验证与结果
（Python focused 44 passed + 邻居 test_verify_web_livekit_client +
test_livekit_lan_cutover 合计 138 passed、Web 全套 18 files/326
passed（hygiene +1）、typecheck 0 error、lint 0 error 0 warning、
build 编译成功路由与基点一致、ruff changed 路径 All checks
passed、git diff --check 干净、新增行 0 secret/0 私有绝对路径/
0 U+FFFD/0 readiness 置 true）见
`docs/evidence/m14-254-voice-livekit-real-browser/README.md`。单本地
commit，不 push、不开 PR、不合并。

### 前一任务快照（M14-252 Web VoiceStudio LiveKit 管理语音输入——详见 docs/evidence/m14-252-voice-livekit-input/README.md；本切片不改写、不弱化该证据）

**M14-252 Web VoiceStudio LiveKit 管理语音输入**
worktree `ai-learning-os-worktrees/m14-252-voice-livekit-input`，
分支 `web/m14-252-voice-livekit-input`，基于 current main `f8259b07`
（PR #338 merge，即 M14-251）。动因：M14-251 的浏览器录音桥接
（getUserMedia → WAV → /transcribe）每次作答独立开关麦克风，
LiveKit 房间/轨道零接入——本切片把语音输入传输升级为 LiveKit
管理：首次语音作答懒获取一条本地麦克风音轨、连接房间、发布该轨，
同一已发布轨贯穿整场练习的每段 utterance 录音与既有 /transcribe
上送。**这是 Web 输入传输集成切片，刻意不声明服务端订阅、流式
ASR、VAD、barge-in、pause/resume 或 M4-09/缺口 3 关闭。**
本切片交付：新增 `apps/web/src/lib/livekit-voice-input.ts` 控制器
——voiceRoomName（session_id → `voice-<id>` 确定性房间名，请求
token 前对照服务端 `^[A-Za-z0-9_-]{3,64}$` 契约校验，不安全 id
零网络拒绝）、connectVoiceInput（token → Room.connect →
createLocalAudioTrack → publishTrack 顺序编排；token 只作 connect
局部参数，绝不进入控制器 state/DOM/日志/错误——错误经
sanitizeError JWT 脱敏 + 200 字符截断；token/connect/mic/publish/
超时失败先释放已获资源（停麦克风、断房间）再抛；各步 withTimeout
兜底绝不挂起）、控制器（recordWav——从已发布轨的
mediaStreamTrack 构造流走 recordAndEncodeWavFromStream，不再
republish；state——只读投影（status/room/identity/error，无
token）；disconnect——幂等收尾：停麦克风 + 断房间恰一次，安全
用于 finish/unmount）、getOrCreateVoiceInput（existing 已连接
原样复用零新请求；stale/断连先收尾再显式新建，不静默复用）；
`wav-recorder.ts` 重构——拆出共享核心 recordStreamToWav 与提供流
入口 recordAndEncodeWavFromStream（音轨所有权显式化：ownsTracks
缺省 false=调用方/LiveKit 拥有，utterance 完不停轨；true=本次
调用拥有恒停止），recordAndEncodeWav 直接路径与 M14-251 行为零
改动（仍拥有并恒停自己的轨），60s 默认/20MB 上限/PCM-mono-16bit/
诚实错误/stopActiveRecording 全保留（两入口共用同一模块级占用面）；
voice-studio 集成——语音按钮改走 getOrCreateVoiceInput（首次点击
懒连接，页面加载/渲染零麦克风请求），recordImpl 注入
controller.recordWav（onRecorded 切 transcribing），micPhase 扩四态
（idle/connecting/recording/transcribing；connecting 短暂且各步
超时兜底绝不永久禁用按钮，recording 期按钮仍复用「停止并提交」
保持可用），LiveKit 失败/断连如实提示可重试（失败清 stale 引用，
下次点击显式重连）——绝不静默回退直接浏览器录音；完卷
（completeExam）与 unmount（纯清理 effect：零 setState/零麦克风
请求/零答案流）双路径 releaseVoiceInput 幂等收尾；权威 /answers、
event_id 重试、409 realign、澄清、文字作答、选项点击、TTS 零改动；
语音索引页文案更新（如实描述 LiveKit 管理输入 + 服务端 ASR/TTS
+ 剩余流式边界）。新增 livekit-voice-input.test.ts 19 项行为测试
（stub fetch + 注入 createRoom/createLocalAudioTrack + 设备桩，
实证房间名确定性/契约拒绝、token 只作 connect 参数（state/
错误零泄漏、JWT 脱敏）、token→connect→localTrack→publish 顺序
与单轨复用、record 用已发布轨不 republish、token/connect/mic/
publish/超时失败零活资源残留、断连/轨 ended 失效、disconnect
幂等恰一次、getOrCreate 复用/重建）+ wav-recorder.test.ts 增 6 项
提供流行为测试（零 getUserMedia、LiveKit 所有权不停轨、ownsTracks
恒停、stopActiveRecording 生效复位、超时不停调用方轨）；
react-hooks-hygiene voice-studio 段等价更新（effect 集恰两个：
启动链 + unmount 纯清理；M14-252 三项新增：语音按钮走 LiveKit
控制器零直接录音回退、完卷/unmount 双路径收尾、失败如实不回退）。
不声明服务端订阅、流式 ASR、VAD、barge-in、pause/resume 或
M4-09/缺口 3 关闭：缺口 3 收窄为「Web 输入传输已 LiveKit 管理、
服务端订阅/流式链未接入」，utterance 仍整段录制上送 /transcribe
（非流式）；真实 LiveKit 服务/真实浏览器麦克风端到端冒烟仍缺位
（仓库测试口径：vitest node 环境 stub + 注入点行为断言）；
M4-09 维持 partial（vad/llm/first_audio 无 Web 埋点），计数不变
implemented 60 / partial 3；零服务端/生产变更（未启停任何容器/
服务/代理，未触碰 DB/LiveKit 服务端/凭据；token 测试值为结构
相同的假 JWT，真凭据零入库）。验证与结果（focused
19+28+46 passed、全套 18 files/325 passed、typecheck 0 error、
lint 0 error 0 warning、build 编译成功路由与基点一致、
git diff --check 干净、新增行 0 secret/0 本地绝对路径/0 U+FFFD/
0 readiness 置 true）见
`docs/evidence/m14-252-voice-livekit-input/README.md`。单本地
commit，不 push、不开 PR、不合并。

### 前一任务快照（M14-251 Web voice-studio 服务端 ASR 听写通道——详见 docs/evidence/m14-251-web-voice-server-asr/README.md；本切片不改写、不弱化该证据）

**M14-251 Web voice-studio 服务端 ASR 听写通道**
worktree `ai-learning-os-worktrees/m14-251-web-voice-server-asr`，
分支 `web/m14-251-voice-server-asr`，基于 current main `3c941558`
（PR #337 merge，即 M14-250）。动因：M14-250 后 voice-studio 的
朗读已走服务端 TTS，但听写链仍是浏览器 SpeechRecognition 本地
设备——服务端 ASR adapter（M4-02/M14-01 `POST /api/v1/voice/
transcribe` + providers 视图）在 Web 侧零消费者，浏览器识别结果
无法进入服务端转写权威链。本切片交付：新增
`apps/web/src/lib/server-asr.ts` 通道模块——transcribeAudioWav
（multipart FormData POST /api/v1/voice/transcribe：file part 名
`audio`、filename `answer.wav`、MIME `audio/wav`；credentials
include、cache no-store；401 跳登录、非 2xx → ApiError 携服务端
detail 与 request() 同语义、detail 非字符串落安全通用文案；服务端
TranscriptionOut（id/text/confidence/provider/latency_ms/
audio_bytes/audio_stored/audio_object_key）忠实映射 +
X-Voice-Provider/X-Voice-Fallback 头原样透出不猜）；新增
`apps/web/src/lib/wav-recorder.ts` 录音/编码模块——
recordAndEncodeWav（getUserMedia audio-only → MediaRecorder →
Web Audio 解码容器 → 本地重编码 RIFF/WAV：PCM、多声道均值混缩
mono、16-bit 小端；60s 上限自动停止；不支持 API/权限被拒/设备
缺失/零数据/解码失败/超 20MB（与服务端 413 上限同口径）均如实
reject，绝不静默回退浏览器识别）、stopActiveRecording（模块级
活跃录音的手动停止面，幂等 no-op）、encodeWavMono16（纯函数
WAV 编码器）；资源诚实回收——定时器/recorder 监听/音轨流/
AudioContext 在成功/失败/手动停止/超时四路恒清理；
`voice-session-flow.ts` 新增 recordTranscriptViaServerAsr（录音 →
WAV → /transcribe → 服务端 text 唯一权威；onRecorded 阶段回调
供 UI 观察 recording → transcribing 转换），tracedListen 删除
（asr 时延以服务端 /transcribe 内自动埋点为唯一权威——客户端
零 /voice/trace 请求，M14-250 R1 的 tts 同口径，杜绝同 stage
双计数）；`browser-speech.ts`（工具产物，不入库） 整体删除（listenOnce 无消费者，
不留死回退）；voice-trace.ts 注释同步（客户端可上报边界归零，
通用模块为未来 vad/llm/first_audio 保留，行为零改动）；
voice-studio listen 链重写——busy 单态改 micPhase 三态
（idle/recording/transcribing），录音期间麦克风按钮复用为
「停止并提交」（stopActiveRecording，保持可用不被禁用；仅识别
阶段禁用），录音/识别/权限失败/不支持/服务端失败状态可辨，
错误如实提示不静默降级；既有权威 /answers、event_id 重试、409
realign、澄清、文字作答、选项点击流零改动。新增
server-asr.test.ts 12 项 + wav-recorder.test.ts 22 项行为测试
（stub fetch/getUserMedia/MediaRecorder/AudioContext/Blob 实证
HTTP 契约、multipart 字段、WAV 头/格式/样本映射、手动停止/
超时/资源清理、诚实拒绝、零 /voice/trace）；
voice-session-flow.test.ts 更新（tracedListen 两项废除、
recordTranscriptViaServerAsr 四项新增）；react-hooks-hygiene
voice-studio 段新增三项等价约束（零 SpeechRecognition/
tracedListen 残留、录音期按钮可用、micPhase 状态机可辨）；
voice-session-api.test.ts 零改动全绿。
**supervisor review 修正（两项缺陷 amend 回原提交）**：①
recordAndEncodeWav 的 `new MediaRecorder(stream)` 构造失败时
getUserMedia 已授予的音轨原先不会被停止（麦克风占用泄漏）——
构造调用纳入独立 try/catch，失败先 track.stop() 再抛
「无法启动录音：…」，活跃录音引用在赋值之前故不残留
（stopActiveRecording 保持幂等 no-op）；②
transcribeAudioWav 的 `form.append("audio", wav, "answer.wav")`
会原样继承入参 Blob 的 MIME——无类型 Blob 上送 File 的 MIME
为空串，违反恒 audio/wav 契约——先以 `{ type: "audio/wav" }`
重新装包再 append，MIME 恒定不依赖入参、字节原样透传。两项
各补一项行为测试（11+21 → 12+22），均 RED（临时还原实现
实证新测试失败）后 GREEN。不声明 M4-09 或缺口 3
关闭：LiveKit 流式（VAD/barge-in/pause/resume）未进 Web UI，
真实 provider/真实浏览器麦克风冒烟仍缺位，M4-09 维持 partial
（客户端已无可上报边界——asr/tts 均以服务端自动埋点为唯一权威；
vad/llm/first_audio 无 Web 埋点），计数不变 implemented 60 /
partial 3；零服务端变更（未重跑 pytest，服务端语义以既有
test_voice ASR 契约为准），未启停容器/服务，未触碰 DB/LiveKit/
凭据，生产口径不变（production_ready=false / release_ready=false
/ public_ready=false）。验证与结果（focused 34+116 passed、
全套 17 files/297 passed、typecheck 0 error、lint 0 error
0 warning、build 编译成功 13 路由与基点一致、git diff --check
干净、新增行 0 secret/0 绝对路径/0 U+FFFD）见
`docs/evidence/m14-251-web-voice-server-asr/README.md`。单本地
commit（supervisor review 修正 amend 回原提交，仍恰一个），不
push、不开 PR、不合并。

### 前一任务快照（M14-250 Web voice-studio 服务端 TTS 通道——详见 docs/evidence/m14-250-web-voice-server-tts/README.md；本切片不改写、不弱化该证据）

**M14-250 Web voice-studio 服务端 TTS 通道**
worktree `ai-learning-os-worktrees/m14-250-web-voice-server-tts`，
分支 `web/m14-250-voice-server-tts`，基于 current main `7c7912e3`
（PR #336 merge，即 M14-249）。动因：M14-249 后 voice-studio 朗读
链仍为浏览器 speechSynthesis（本地输出设备），服务端 TTS
adapter（M4-02/M14-01 synthesize 端点 + providers 视图）在 Web 侧
零消费者。本切片交付：新增 `apps/web/src/lib/server-tts.ts` 通道
模块——synthesizeSpeech（POST /api/v1/voice/synthesize，credentials
include、401 跳登录、非 2xx → ApiError 携服务端 detail 与 request()
同语义；WAV 字节响应；X-Voice-Provider/X-Voice-Fallback 头原样
透出、空字节如实拒绝）、playWavAudio（object URL +
HTMLAudioElement：ended 才 resolve，error/play 拒绝如实 reject，
URL 无论成败恒回收；新播放切断上一段未完成播放——被放弃链的
promise 不再结算不谎报完成）、stopServerTtsPlayback（收尾停止，
替代 speechSynthesis.cancel）、speakWithServerTts（合成→播放组合，
播放真实完成才 resolve——读题回执事件时序语义零改动）；
browser-speech.ts 移除无消费者的 speakUtterance（保留 listenOnce
——ASR 仍浏览器原生）；voice-studio speakPhase 直连
speakWithServerTts，启动链 promise 回调内尽力而为拉取 providers
视图、进度卡透出 TTS 通道徽标（tone 降级如实标注「降级替身，非
真实语音」）、completeExam 改 stopServerTtsPlayback；M14-189 约束
保持（唯一 effect 启动链、零 set-state-in-effect、朗读全程事件化）。
**R1 修正（supervisor Round 1，amend 回原提交）**：移除客户端 tts
埋点——tracedSpeak（withVoiceTrace("tts") 包装）整个删除，成功/
失败的服务端 TTS 朗读只发 /synthesize、零 /voice/trace 请求（tts
时延以服务端 /synthesize 内自动埋点 source=server 仅合成耗时为
唯一权威，避免 /trace/summary 同 stage 双计数）；tracedListen
（asr span）原样保留；voice-trace.ts 头注释同步（客户端可观测
边界收窄为 asr 一处，TRACE_STAGES 仍完整镜像服务端白名单）。
新增 server-tts.test.ts 17 项行为测试（stub fetch/Audio/URL 实证
HTTP 契约/错误映射/播放真实完成语义/资源回收/通道停止/providers
契约/R1 零客户端 tts 埋点），react-hooks-hygiene voice-studio 段
更新为等价约束（38→40），voice-session-api.test.ts 零改动（30 项
全绿），voice-session-flow.test.ts 随 R1 更新（27→26：删 tts span
两项、补听写失败零上报一项——M14-249 钉住的客户端 tts span 行为
由 R1 判定废除）。不声明 M4-09 或缺口 3 关闭：听写仍浏览器原生
（服务端 ASR/LiveKit 未进 Web UI），M4-09 维持 partial（客户端
埋点边界仅 asr；vad/llm/first_audio 无 Web 埋点），计数不变
implemented 60 / partial 3；服务端 TTS 在 local 未配置引擎时降级
tone 替身（headers/徽标如实透出，照播不静默换回浏览器 TTS——
通道事实不虚报）；零服务端变更（未重跑 pytest，服务端语义以既有
test_voice TTS 契约为准），未启停容器/服务，未触碰 DB/LiveKit/
凭据，生产口径不变（production_ready=false / release_ready=false
/ public_ready=false）。验证与结果（focused 17+26+30+40 passed、
全套 15 files/258 passed、typecheck 0 error、lint 0 error
0 warning、build 编译成功 13 路由与基点一致、git diff --check
干净、新增行 0 secret/0 绝对路径/0 U+FFFD）见
`docs/evidence/m14-250-web-voice-server-tts/README.md`。单本地
commit（supervisor R1 修正 amend 回原提交，仍恰一个），不 push、
不开 PR、不合并。

### 前一任务快照（M14-249 Web voice-studio 接入权威 VoiceSession——详见 docs/evidence/m14-249-web-voice-session-ui/README.md；本切片不改写、不弱化该证据）

**M14-249 Web voice-studio 接入权威 VoiceSession**
worktree `ai-learning-os-worktrees/m14-249-web-voice-session-integration`，
分支 `web/m14-249-voice-session-ui`，基于 current main `25bebb6c`
（PR #335 merge，即 M14-248）。动因：M14-248 契约层已备但
voice-studio 仍走本地自主流程（saveAnswer 直提 + 本地序号/答案
record + 客户端 parseSpokenAnswer 猜答案）。本切片交付：新增
`apps/web/src/lib/voice-session-flow.ts` 编排层——startVoiceSession
（startExam 成功→create→resume 顺序，失败/404 如实暴露不伪造）、
speakQuestionWithEvents（题面/选项两段朗读，各段 speechSynthesis
真实完成才发 question_read/options_read，失败/中断不发不谎报）、
submitAnswerForSession（语音/文字统一走 /answers，event_id 一次
逻辑答案恰一键、5xx/网络错误同键重试至多 3 次、4xx 不重试）、
reconcileSession（409 后 resume 重新对齐；终态 resume 409→get 本体
分流收尾）、advanceFlow（推进命令按服务端 status 选择
commit_confirmed/skip，下题/完成判定只用服务端 question_index/
question_total，REPORT_READY→submitExam+report）、finishVoiceExam
（先提交判分再取权威报告，不自行评分）、tracedSpeak/tracedListen
（asr/tts span 携带 create 回传的真实 session_id）；新增
browser-speech.ts（浏览器 IO 薄封装可注入）；voice-studio 重写接入
——权威 VoiceFlowView 驱动渲染（进度/状态徽标/选项选中态/澄清文案
全来自服务端），选项点击转服务端可靠解析 transcript（mcq「选 {key}」/
判断题选项文本）统一走 /answers，M14-189 约束保持（唯一 effect 启动
链、朗读全程事件化、零 set-state-in-effect）；parse-answer 删除
parseSpokenAnswer/KEY_WORDS 猜答案与整段 speakableQuestion，新增
questionHeadText/optionsTailText/optionClickTranscript；voice-trace
过时注释更新。新增 voice-session-flow.test.ts 27 项行为测试（stub
fetch 实证启动顺序/读题事件时序/幂等键重试/409 realign/收尾链/trace
session_id/404 如实），react-hooks-hygiene voice-studio 段更新为
等价约束（37→38），voice-session-api.test.ts 零改动 30 项全绿。
不声明 M4-09 或缺口 3 关闭：IO 仍浏览器原生（服务端 ASR/TTS/
LiveKit 未进 Web UI），M4-09 维持 partial，计数不变 implemented 60 /
partial 3；播报期提交/跳过按服务端边界 409 如实提示并 realign
（barge_in/pause/resume UI 入口为后续空间）；零服务端变更（未重跑
pytest），未启停容器/服务，未触碰 DB/LiveKit/凭据，生产口径不变
（production_ready=false / release_ready=false / public_ready=false）。
验证与结果（focused 27+30+38 passed、全套 14 files/240 passed、
typecheck 0 error、lint 0 error 0 warning、build 编译成功路由划分与
基点一致、git diff --check 干净、新增行 0 secret/0 绝对路径/
0 U+FFFD）见 `docs/evidence/m14-249-web-voice-session-ui/README.md`。
单本地 commit，不 push、不开 PR、不合并。

### 前一任务快照（M14-248 Web authoritative VoiceSession API contract / adapter——详见 docs/evidence/m14-248-web-voice-session-client/README.md；本切片不改写、不弱化该证据）

**M14-248 Web authoritative VoiceSession API contract / adapter（契约层，不接 UI）**
worktree `ai-learning-os-worktrees/m14-248-web-voice-session-client`，
分支 `m14-248-web-voice-session-client`，基于 current main `9cdffa5`
（PR #334 merge，即 M14-247）。动因：M14-245 矩阵缺口 3 的前置件
——服务端 VoiceSession 契约（sessions/commands/intents/answers/
resume/report，voice.py）真实存在且 Android 已接（M12-03），但
apps/web 零客户端契约面。本切片交付：types.ts 新增与 Pydantic
snake_case 一一对应的 VoiceSession contract types（status 保留服务端
原词、未知值按 string 接收、客户端不推演 FSM 转移；请求可空字段与
`str | None = None` 一一对应）；api.ts 新增 `api.voiceSessions`
create/list/get/resume/command/intent/answer/report 八方法（路径/
method/payload 与 voice.py 逐端点一致，不增服务端不存在的字段，均经
既有 request() 继承 credentials/headers/ApiError 语义；**R1**：六个
动态路径统一经 voiceSessionPath helper——encodeURIComponent 恒单
segment，`sess/1?x#y` 类危险字符不拆 route/不注入 query/fragment）与
`newVoiceAnswerEventId()` 幂等键 helper（**R1 运行时安全降级链**：
randomUUID → getRandomValues+版本/变体位置位 → Math.random，恒合法
UUID v4 36 字符 ∈ [4,64]，非安全上下文 LAN/公网 HTTP 与 SSR 不崩溃；
event_id 必由调用方传入，API 层绝不隐式生成——重试复用同一键，
契约测试实证 500 失败后重试 body 逐字节不变，降级环境同样实证）。
新增 voice-session-api.test.ts 30 项 vitest 契约测试（TDD RED 先行：
首轮 26/26 失败实证缺失、R1 追加 4 项先 4/4 失败实证路径未编码与
旧 helper 依赖 randomUUID，修正后转绿；每方法 URL/method/body 键集/
继承行为/响应透传/helper 格式唯一性重试稳定性/六动态路径危险字符
单 segment 编码/getRandomValues-only 与无 WebCrypto 环境 200 唯一/
零虚增字段/ApiError 不吞错）。
voice-studio.tsx 零改动；不声明 M4-09 或缺口 3 关闭（缺口 3 仅收窄
为契约层已备、UI 未接入）；生产口径不变：production_ready=false /
release_ready=false / public_ready=false；零服务端变更（未重跑
pytest，服务端语义以既有契约为准），未启停容器/服务，未触碰
DB/LiveKit/凭据。验证与结果（focused 30 passed、全套 13 files/
212 passed、typecheck 0 error、lint 0 error 0 warning、build 12
路由、git diff --check 干净、新增行 0 secret/0 绝对路径/0 U+FFFD）
见 `docs/evidence/m14-248-web-voice-session-client/README.md`。
单本地 commit（supervisor R1 修正 amend 回原提交，仍恰一个），
不 push、不开 PR、不合并。

### 前一任务快照（M14-247 Web 客户端语音时延埋点——详见 docs/evidence/m14-247-web-voice-trace/README.md；本切片不改写、不弱化该证据）

**M14-247 Web 客户端语音时延埋点（M4-09 诚实可测切片：浏览器边界 asr/tts）**
worktree `ai-learning-os-worktrees/m14-247-web-voice-trace`，分支
`web/m14-247-voice-trace`，基于 current main `84072e1`（M14-246）。
动因：M14-245 矩阵 M4-09 判 partial——服务端 asr/tts/intent/fsm
自动埋点与聚合已在，但 apps/web 无任何调用 /api/v1/voice/trace 的
代码（矩阵缺口 4），客户端时延闭环未打通。本切片只补 Web 浏览器
**真实可观测**的两处边界，不虚报测不到的环节：新增
`apps/web/src/lib/voice-trace.ts`（TRACE_STAGES 七阶段白名单与
services/api 同口径；duration_ms 取整后必须落在 [1,600000]，越界
返回 null 不截断不虚报；可选 session_id/exam_id/question_id 仅真实
上下文可用时携带；submitVoiceTrace 专用 fetch 尽力而为上报——网络
失败/非 2xx 静默吞掉，且不经 api.ts 的 401 登录跳转语义；withVoiceTrace
计时包装：成功 span 才上报、业务异常原样透传、上报永不阻塞主流程）；
voice-studio 仅两处插桩——listenOnce() 外围 asr、speakLocal() 外围
tts（exam_id/question_id 真实在位；session_id 本流程走 /papers/{id}/exams
不创建 VoiceSession，无真实来源，不携带）。新增 vitest 15 项（TDD
RED 先行；载荷构造/白名单与界内处理/可选 ID/静默失败/不阻塞主流程）；
M14-189 钉住的 speak 调用契约字符串零改动。M4-09 维持 partial：
vad/llm/first_audio 属 LiveKit/服务端链路（缺口 3 未动），本切片
不声称完整 LiveKit/ASR/TTS 会话覆盖；计数不变 implemented 60 /
partial 3，M14-245 矩阵 M4-09 行不改判。生产口径不变：
production_ready=false / release_ready=false / public_ready=false；
未做生产/部署/真实浏览器级验证，未启停容器/服务，未触碰
DB/Redis/voice/LiveKit/凭据，未改任何 readiness 标志。验证与结果
（test 12 files/182 passed、typecheck/lint 0 error 0 warning、
build 12 路由、git diff --check 干净、新增行 0 secret/0 绝对路径/
0 U+FFFD）见 `docs/evidence/m14-247-web-voice-trace/README.md`。
单本地 commit，不 push、不开 PR、不合并。

### 前一任务快照（M14-246 API 可观测性——详见 docs/evidence/m14-246-api-observability/README.md；本切片不改写、不弱化该证据）

**M14-246 API 可观测性（M0-03 缺口关闭：/readyz + 结构化 JSON 日志 +
全局异常处理）** worktree `ai-learning-os-worktrees/m14-246-api-observability`，
分支 `ops/m14-246-api-observability`，基于 current main `0d96991`
（PR #332 merge，即 M14-245）。新增 /readyz（与 /health liveness
语义分离；依赖检查经 app.state.readiness_checks 注入，reason 经
sanitize_reason 净化——控制字符/URL/连接串/敏感标记/超长/不透明长串
一律安全回退，空注册表 fail-closed 503）；新增 app/core/logging.py
（create_app 幂等安装：单行 JSON 固定字段、request_id 关联、extra_fields
敏感键脱敏、exc_info 只结构化为异常类型+净化栈位置）；新增
app/api/error_handlers.py（DomainError 族→400/404/409 映射、未捕获
异常 500 固定脱敏 detail+X-Request-ID 回填）。21 项契约测试锚定。
M14-245 矩阵 M0-03 行改判 ✅（现行 implemented 60 / partial 3）。
生产口径不变（production_ready=false / release_ready=false /
public_ready=false），未做生产级验证；uvicorn 自身 logger 与部署级
依赖检查为后续切片空间。单本地 commit（复审修正 amend，仍恰一个），
不 push、不开 PR。

### 前一任务快照（M14-245 能力路线图真相对账——详见 docs/evidence/m14-245-capability-roadmap-truth/README.md；本切片不改写、不弱化该证据）

**M14-245 能力路线图真相对账（capability roadmap truth reconciliation；docs-only）**
worktree 复用 `ai-learning-os-worktrees/m14-244-current-provider-smoke-refresh`，
分支 `docs/m14-245-capability-roadmap-truth`，基于 current main
`748b522d0a0bf9a747963351d113641a55517640`（PR #331 merge，即
M14-244）。动因：Codex 评审发现 docs/ROADMAP.md 顶层 M3/M4/M5 勾选
状态与实现明显脱节（M1 五项/M3 四项/M5 四项全未勾、M4 仅 1/5、M0
远程仓库/CI/PostgreSQL repository 未勾——而代码+测试均已实现）；
同时 PROJECT_STATUS 旧里程碑行「M1 ✅ 8/8、M2 ✅ 11/11、M3 ✅ 7/7」
属过度声明（M1-04 实为 partial）。本轮对 11_IMPLEMENTATION_BACKLOG
M0–M7 全部 63 项逐项审计（六路只读取证+关键结论亲验复核，不以任何
checkbox/✅ 声明为准）：**implemented 59 / partial 4（M0-01、M0-03、
M1-04、M4-09）/ not-implemented 0 / externally-blocked 0（任务粒度）**。
产出：新增能力真相矩阵证据
`docs/evidence/m14-245-capability-roadmap-truth/README.md`（63 项逐项
判定+证据路径+测试计数、ROADMAP 顶层 21 行对账表、产品能力三层口径
边界、12 项代码侧剩余缺口、6 项外部验收缺口、7 个可执行代码切片
候选）；同步修订 ROADMAP 顶层勾选（改勾 13 行、2 行保持未勾并注明
部分与替代设计）、PROJECT_STATUS 里程碑行、CHANGELOG。生产口径不变：
provider-smoke 门仍 blocked（M14-209 聚合权威），production_ready=
false / release_ready=false / public_ready=false。零 Python/TS/ArkTS/
配置/CI 变更；未运行真实 provider、未启停 Docker/WSL/Ollama/ASR/TTS、
未触碰 DB/MinIO/设备/生产服务/凭据；gitignored artifacts 不删除不入库。
验证：`git diff --check` 干净；新增 tracked 行卫生扫描 secret/token/
password/key 赋值形态 0 命中、U+FFFD 0、绝对本地路径 0、Windows
用户名 0；docs-only 无代码测试，如实说明不运行测试套件。单本地
commit，不 push、不开 PR、不合并。

### 前一任务快照（M14-244 current main provider-smoke 新鲜刷新——详见 docs/evidence/m14-244-current-provider-smoke/README.md；本切片不改写、不弱化该证据）

**M14-244 Current main provider-smoke 新鲜刷新（preflight blocked；search 真实 pass；llm/local-voice/aggregate 诚实未执行）**
worktree `ai-learning-os-worktrees/m14-244-current-provider-smoke-refresh`，
分支 `ops/m14-244-current-provider-smoke-refresh`，基于 current main
`6756ba9b3d7b70da4945f460f4ff3d9f60457c03`（PR #330 merge，即 M14-243）。
动因：M14-242 遗留技术阻塞面为 provider-smoke（M14-209 完整聚合 voice
pass / search fail / llm fail）；M14-218（LLM 预算 1024）、M14-222（llm
真实 pass 复验）、M14-223（search 探针界 30s 对齐 + 根因定界）后需要
一次 current-main 新鲜刷新。本轮：preflight exit 1 overall blocked
（voice endpoint_absent；search ready 200/9；llm transport_error）；
仅 search 槽就绪故只执行 search export——真实 **pass**（exit 0，
11037ms，5 条合法结果，单次未重试，M14-207 以来首次）；llm/
local-voice 未执行（预检 not_ready，边界禁启 Ollama/ASR/TTS/WSL）；
aggregate 未执行（缺两份单步证据，契约不满足），failure-closeout
如实落盘。provider-smoke 门**仍 blocked**（M14-209 仍为最近完整
聚合，无新 provider-smoke.json）。零代码变更（docs-only）；验证：
聚焦 provider-smoke 契约套件 **202 passed**（基线精确吻合）、ruff
0 个变更 .py 文件、`git diff --check` 干净、卫生扫描 credential
形态 1 命中（变量名占位符，非真实值）/U+FFFD 0/本地绝对路径 0。
证据：`docs/evidence/m14-244-current-provider-smoke/README.md`。
不部署、不发布、不声明任何就绪，不 push、不开 PR、不合并。

### 前一任务快照（M14-243 CI runner/action 稳定性钉定——详见 docs/evidence/m14-243-ci-runner-pin/README.md；本切片不改写、不弱化该证据）

**M14-243 CI runner/action 稳定性钉定（ubuntu-24.04 + wrapper-validation v6）**
worktree `ai-learning-os-worktrees/m14-243-ci-runner-pin`，
分支 `ops/m14-243-ci-runner-pin`，基于 current main
`4013807f23af41f3b24b45149b12b7948699fca3`（PR #329 merge，即 M14-242）。
动因：GitHub 已公告 ubuntu-latest 于 2026-10-19 起向 Ubuntu 26.04 迁移
（actions/runner-images #14748 与 GitHub Blog 2026-09-17），且
gradle/actions/wrapper-validation@v4 仍是旧 node20 runtime 主版本。
变更面：ci.yml 五个 job 与 release-candidate.yml 单 job 的 `runs-on`
全部钉定 ubuntu-24.04（共 6 处），wrapper-validation 升钉 v6；契约测试
test_workflow_actions_runtime.py 新增 test_all_jobs_pin_ubuntu_24_04
（参数化两 workflow，断言 job 集合与全部 runs-on 恒为 ubuntu-24.04），
WRAPPER_VALIDATION_MAJOR 升 6，既有 action/版本策略/RC 不变量断言不变。
验证：全文件 **17 passed**（聚焦 3 passed）、ruff、compileall、
`git diff --check` 通过；`rg "runs-on: ubuntu-latest" .github/workflows`
与 `rg "wrapper-validation@v4" .github/workflows` 均零命中；敏感值扫描
0 命中。证据：`docs/evidence/m14-243-ci-runner-pin/README.md`。零应用/
运行时代码、生产配置、Docker、DB、语音服务、隧道、设备与凭据触碰；
本切片不部署、不发布、不声明任何就绪，不 push、不开 PR、不合并。

### 前一任务快照（M14-242 current main release evidence——详见 docs/evidence/m14-242-current-main-release-evidence/README.md；本切片不改写、不弱化该证据）

**M14-242 Current main release evidence（M14-241 后代码绑定门刷新；docs-only 取证，非生产就绪声明）**
worktree `ai-learning-os-worktrees/m14-241-public-device-http-error-classification`，
分支 `ops/m14-242-current-main-release-evidence`，基于 current main
`82a8d02a6fe0c45785c9464fdf394cdcb05061d0`（PR #328 merge）。动因：
M14-219 发布证据绑定 `df3d9969`，其后 M14-241 真实修改发布工具与测试，
旧 ci-main / release-check 证据 stale。本轮从零搭建 Python 3.12 与 Node
隔离环境，full isolated release-check **10/10 pass**（API 5812 passed /
42 skipped / 1 warning；migration、backup、local voice、license、e2e 全
过）；归档 current main CI run **37380086771** 与 PR #328 head run
**37379245926**，两者均 5/5 success。provider-smoke 只读复用 M14-209
真实失败聚合（voice pass / search fail / llm fail），long-soak 复用历史
pass 窗口，六个 production-state 源按 bytes+SHA-256 复核后 staging。
evidence-cockpit 在 tracked docs 修改前运行：**pass=8 / blocked=1 /
missing=2**，唯一 blocker `provider-smoke:blocked`；`cockpit_ready=false`、
`release_ready=false`、`production_ready=false` 全程不变。验证：raw CI
身份链 26/26、复用证据 61/61、cockpit 14/14、最终契约 34/34、
`SHA256SUMS` 57 文件全量 rehash bad=0 / coverage_delta=0、敏感值扫描
0 命中。证据：
`docs/evidence/m14-242-current-main-release-evidence/README.md`。
零 Docker/生产容器/DB/MinIO/语音服务/设备/代理触碰；本切片不部署、
不发布、不声明公网移动就绪。

### 前一任务快照（M14-241 public device smoke HTTP 错误分类修复——详见 docs/evidence/m14-241-public-device-http-error-classification/README.md；本切片不改写、不弱化该证据）

**M14-241 Public device smoke HTTP 错误分类修复（最小闭环）**
worktree `ai-learning-os-worktrees/m14-241-public-device-http-error-classification`，
分支 `ops/m14-241-public-device-http-error-classification`，基于 current main
`7693c082369cb1eb6cf0ec93663369387fbf4726`。修复
`tools/android_release/public_device_smoke.py` 中 `HTTPError` 因继承
`OSError` 而被误归为 `{stage}_network_unavailable` 的分类缺陷：请求返回
与响应读取两个路径均优先映射既有稳定码 `{stage}_http_error`，普通
`OSError`/URI 错误/`ValueError` 仍映射 blocked 的
`{stage}_network_unavailable`。新增两个纯离线 transport 注入测试分别锁定
两类结果（HTTPError 用例覆盖 404/503），零网络/设备/生产触碰。验证：
聚焦注入 **3 passed / 36 deselected**；目标测试文件 **39 passed**；
ruff、compileall、`git diff --check` 通过。证据：
`docs/evidence/m14-241-public-device-http-error-classification/README.md`。
本切片不 push、不开 PR、不合并，也不声明公网移动发布就绪。

### 前一任务快照（M14-240 当前公网移动证据缺口报告——详见 docs/evidence/m14-240-public-mobile-evidence-gap/README.md；本切片不改写、不弱化该证据）

**M14-240 当前公网移动证据缺口报告（M14-238 planner × 真实清单；docs-only；非就绪声明）**
worktree `ai-learning-os-worktrees/m14-240-public-mobile-evidence-gap`，
分支 `ops/m14-240-public-mobile-evidence-gap`，基于 current main
`2005412c1be2085422196e3ad4f00ac6e33dd49c`（PR #326 merge，即
M14-239）。证据/缺口切片：把已合并的 M14-238 计划器跑在**真实当前
证据清单**上（gitignored
`.verify/m14-240-public-mobile-evidence-gap/`（本机证据，不入库），源文件逐字节拷贝 +
双侧独立 SHA-256 核验），对 M14-237 六证据角色出文件面缺口报告。
角色盘点（只取权威、在场、本地可得的最新可证明工件；歧义报告不
发明）：restore_preflight **present**（M14-236 快照，2026-10-05T04:15:49Z，
verdict=blocked）；edge_preflight **present**（2026-10-04T06:34:27Z
exit 1 partial；**仓库级出处锚点缺失——歧义如实报告**）；
device_smoke **present**（M14-229 run 2，status=blocked，止步公网
health 探测；整目录拷贝保住 evidence.files 哈希复核可回放）；
release_evidence **present**（M14-219 release-check 导出，all_green=true
隔离环境）；cloudflare_preflight **null**（可选，从未真实 execute）；
attestation **MISSING**（人工签认从未产生，无占位内容）。计划器
**exit 1**、`complete=false`、blockers 恰 `['missing-file:attestation']`；
出口语义复跑等价。**计划器只做文件面盘点、绝不解析子报告语义；
权威语义门仍是 M14-237**（README 已列各在场角色的语义事实：restore
blocked/edge exit 1+attestation pending/smoke blocked 且无 generated_at
字段/attestation 缺席——M14-237 回放时均会 blocker）。下一步闭合
形式四组：(a) 外部 Docker 数据面恢复（他处所有）→ 只读 preflight 至
healthy；(b) 仅健康生产后可再生的证据（edge preflight、provider-smoke
聚合或 release-check、公网 API 面部署后 device smoke 至 passed）；
(c) 真机/公网/语音/TURN/APK 人工 attestation（不得代拟）；
(d) 可选 Cloudflare 真实 execute（凭据永不经 agent）。验证（docs-only）：
13 拷贝文件字节同一+哈希一致、生成 JSON 37 项断言全过（含复跑等价
与报告脱敏）、`git diff --check` 干净、变更行 secret/绝对路径/用户名/
U+FFFD 扫描零命中；docs-only 不跑 pytest。变更面恰 4 个 Markdown
文件（新证据 README + 三台账）。

### 前一任务快照（M14-239 Harmony 公开发布缺口证据回填——已随 PR #326 合并，详见 docs/evidence/m14-239-harmony-public-gap-audit/README.md；本切片不改写、不弱化该证据）

**M14-239 Harmony 公开发布缺口证据回填（docs-only；非生产就绪声明）**
worktree `ai-learning-os-worktrees/m14-239-harmony-public-gap-evidence`，
分支 `harmony/m14-239-harmony-public-gap-evidence`，基于 current main
`a0b5c6803105224f521c4c2d2929b0839c1cfe74`（PR #325 merge，即 M14-238）。
纯文档证据回填：把 2026-10-05 M14-238H Harmony 公开发布缺口审计
（基础提交 `d41c9bf`）的权威 HMHarness 审计事实落入
`docs/evidence/m14-239-harmony-public-gap-audit/README.md`，分级原样
保持、不得弱化：**P0** AGC 证书/profile/密钥库缺失、无已签名 HAP、
`signing_configs_count=0`；**P1** Harmony HAP 公共分发 / AGC 通道未验证；
**P2** 真实设备与公共分发证据缺失。先前审计曾观察到模拟器
`127.0.0.1:15566` 在线（仅上下文）；**本轮未安装、未验证任何应用**。
M14-237 门禁面向 Android APK，不能替代 Harmony HAP 发布链路。五份源
工件（REPORT.md / summary.json / preflight_default.json /
preflight_req.json / agc_gap.json）只读锚定 bytes+SHA-256，未拷贝入
仓库；文档零本地绝对路径、零用户名、零凭据（环境变量仅公开契约名，
值本就全部缺席）。边界：`production_ready=false`（reason
`gap_report_is_not_release_readiness`）不变，本切片不授权任何签名/
上传/分发/发布动作。验证（docs-only）：源工件哈希独立重算逐项核对、
审计事实对照源 JSON 核验、`git diff --check` 干净、变更行扫描（secret/
绝对路径/用户名/U+FFFD）零命中；仓库无既有 docs/markdown 校验命令，
如实注明未运行；不跑 pytest。变更面恰 4 个 Markdown 文件（新证据
README + 三台账）。

### 前一任务快照（M14-238 公网移动证据编排计划器——已随 PR #325 合并，详见 docs/evidence/m14-238-public-mobile-evidence-orchestrator/README.md；本切片不改写、不弱化该证据）

**M14-238 公网移动证据编排计划器（plan-only 缺口报告 + 精确 M14-237 回放命令）**
worktree `ai-learning-os-worktrees/m14-238-public-mobile-evidence-orchestrator`，分支
`ops/m14-238-public-mobile-evidence-orchestrator`，基于 current main
`d41c9bf0c79537c20a2b2614e3203c744d0a5241`（PR #324 merge，即 M14-237）。
新增 `tools/android_release/public_mobile_evidence_plan.py` + 聚焦离线契约
测试：读一份显式 manifest v1（角色路径一律相对清单目录），对 M14-237 六
证据角色（restore/edge/device_smoke/可选 cloudflare/release_evidence/
attestation + 可选 freshness_hours）做**文件面**盘点——present/basename/
bytes/SHA-256——产出脱敏 JSON+Markdown 缺口报告与 shlex.quote 精确引用的
M14-237 回放命令。边界：**绝不解析子报告语义**（角色文件只读字节，垃圾
内容零 blocker）、零子进程/网络/真机/容器/环境/凭据（ast 源码守卫锁定）、
报告只含 basename/哈希/固定词汇 code（脱敏断言锁定）、原子写+重读校验+
拒绝零残留。invalid（exit 2）：schema/未知键/重复键/缺必需角色/绝对或
遍历或反斜杠或冒号路径/超长路径/角色同目标/freshness 越界（bool 拒绝，
[1,720] 与 M14-237 对齐，缺省 24）；blockers（exit 1）：missing/symlink/
reparse/directory/empty/unreadable，可选 cloudflare 缺席不是 blocker。
固定时间与 Store 注入测试。验证：聚焦 **56 passed**、
`tests/android_release` **354 passed / 4 skipped**、ruff、compileall、
`git diff --check`、新增行敏感扫描全过。真实 CLI 演示（合成数据，
gitignored `.verify/m14-238-demo/`）（本机证据，不入库）：complete exit 0、缺 attestation →
`missing-file:attestation` exit 1。证据：
`docs/evidence/m14-238-public-mobile-evidence-orchestrator/README.md`。

**M14-237 Public mobile release gate（公网移动发布聚合门——只读、fail-closed、聚合专用：把既有机器导出证据（production restore preflight / public edge preflight / Android public device smoke / 可选 cloudflare ingress preflight / release evidence）+ 受约束人工 attestation（4G/5G 实网、跨源 cookie、真实语音、TURN、APK 下载安装五项必需）合成为 public_mobile_ready 专门结论；绝不重复子工具探测语义，绝不伪造 human release approval 或 production readiness；含 supervisor Round-1 review 两项阻断缺陷修正：评估时刻时间锚 + release-evidence 权威白名单）**
worktree `ai-learning-os-worktrees/m14-237-public-mobile-release-gate`，分支
`ops/m14-237-public-mobile-release-gate`，基于当前 main
`e96640ab6d0780b07c5072c6db52c3cf62d1ec95`（PR #323 merge
commit），本地 commit（9a1bbdd + 修正 commit）、不 push、不开 PR、
不合并。交付：`tools/android_release/public_mobile_release_gate.py`
（单文件、纯标准库、Store 注入 I/O、tmp+fsync+os.replace 原子写 +
写后字节级重读校验、零网络/零设备/零 Docker/零子进程/零 env）+ 39
项契约测试（全合成 fixture、评估时刻注入固定 UTC）+ 证据 README +
三本台账。判定语义：每类输入只消费其机器导出字段（schema/tool
自标识、时间戳、该工具自己的成功语义），聚合层做字节级 SHA-256
锚定、attestation (basename, sha256) 全等锚定（拒绝自声明）、
评估时刻为锚的三重新鲜度（CLI 真实当前 UTC / 契约测试注入固定
UTC；顶层 `generated_at`=真实评估时间、`reference.evidence_frontier`
=机器报告 `generated_at` 最大值，语义分离；机器时间戳 >
评估时刻+300s 即 future-timestamp 拒绝、评估时刻−frontier >
freshness 即 stale-frontier 整批陈旧不放行、每份机器输入距
frontier ≤ freshness、attestation observed_at ≤ 评估时刻+300s 且
距评估时刻 ≤ freshness、valid_until ≥ 评估时刻；malformed/缺失
时间戳的机器输入自带 blocker 不放行）、release evidence 仓库既有
权威导出器精确白名单（provider-smoke-aggregate：tool
`provider-smoke-evidence`+schema `provider-smoke-evidence-v1`+gate
`provider-smoke`、voice/search/llm 三槽位全 executed 且 result=pass；
或 release-check：tool/gate `release-check`+all_green=true；任意其他
tool 一律拒绝）、cloudflare zone 与 edge 端点 host 归属域一致性；
缺失/损坏/篡改/矛盾/过期/partial/blocked/白名单外一律 blocked
（exit 1，blockers + 下一步只读命令逐条列出，release-evidence
重建命令指向真实导出器）；symlink/reparse/目录/零时间锚/naive
评估时刻/写出失败一律拒绝（exit 2，零写入）。输出固定
`human_release_approval="not-asserted"` 与
`production_readiness="not-asserted"`。附带
`public_device_smoke.py` 最小增量（报告顶层 `generated_at` 时间锚，
+2 行零语义变化，旧证据不改写）。验证（修正轮全部重跑）：聚焦 39
passed；android_release 全包 298 passed+4 skipped；ops 全包 229
passed；全 tests 树 1621 passed+6 skipped；ruff/compileall/
`git diff --check` 全过；pytest basetemp 置于仓库外
`D:\AI Learning OS\.pytest-tmp\m14-237-public-mobile-release-gate\`。
证据与完整验证矩阵：
`docs/evidence/m14-237-public-mobile-release-gate/README.md`。
未覆盖风险：真实六类证据的首次聚合运行尚未发生（工具零生产触碰，
真实证据到位后由 operator 只读重放）；`mobile-exam-flow`/
`mobile-harmony-pwa` 不在本门必需覆盖范围。

### 前一任务快照（M14-236 当前生产 preflight 证据——已随 PR #323 合并，详见 docs/evidence/m14-236-current-production-preflight/README.md；本切片不改写、不弱化该证据）

**M14-236 当前生产 preflight 证据（docs-only；PR #322 合并后 supervisor 在 canonical checkout 只读 preflight 快照——merged_at 2026-10-05T04:03:20Z 后约 12m29s、generated_at 2026-10-05T04:15:49Z——verdict=blocked；仅证明该时点 blocked 状态，不授权恢复、不证明 production readiness；M14-235 保持独立的合并前快照，不改写、不弱化）**
worktree `ai-learning-os-worktrees/m14-236-current-production-preflight-evidence`，分支
`ops/m14-236-current-production-preflight-evidence`，基于当前 main
`7ab13940bede10a3971ee07a3ca2b878d5b5249c`（PR #322 merge commit，
parents `eac1e09` + `72c424d`；本地 committer 时刻
2026-10-05T04:03:19Z 与权威 GitHub merged_at 2026-10-05T04:03:20Z
吻合），单本地 commit，不 push、不开 PR、不合并。切片性质：纯文档
取证——记录 supervisor 以 `tools/ops/production_restore_preflight.py`
**只读模式**（`apply=False`）新跑的机器快照，时点锚定（UTC）：PR #322
merged_at 2026-10-05T04:03:20Z → 快照 `generated_at`
2026-10-05T04:15:49Z（晚于合并约 12m29s）——**本快照是合并后当前
机器状态证据，且仅截至 generated_at 时点；此后任何时点状态须以
新一轮只读 preflight 重新确立，不得从本快照推断**。快照内容：schema
`aios-production-restore-preflight/2`、Docker 29.8.1 可用、compose
`config_ok=true` 零服务漂移、容器分类 **stack-absent**（必需在场 0/6、
`optional_services` 空）、api `127.0.0.1:8000` closed（/health 未探）、
web `127.0.0.1:3011` closed、本地镜像缺
`aios/minio:RELEASE.2025-10-15T17-29-55Z` / `aios/api:m14-211-production`
/ `aios/web:m14-193-production`、持久卷缺 postgres-data 与 minio-data、
缓存卷缺 searxng-cache、verdict **blocked**（blockers：local-image-missing、
persistent-volume-missing:postgres-data / minio-data）。与 M14-235
合并前快照逐字段对照：log 逐字节相同（SHA-256 相同
`96b5dec1d08704020be0d70ff4f898ba73aa936f5fae8f8eab2aa555ce1e9b85`）、
JSON 仅 `generated_at` 一字段不同（同为 3142 字节，M14-235 归档 SHA-256
`5d59a343683a2bb24b95441746aa41881ccc35ca5333eca9868358bf14a6e91e`）——
**blocked Docker 数据面状态跨 PR #321/#322 两次合并
持续存在（仅就该时间区间的观察而言）**；两次合并均未触碰 Docker 数据面，
一致性符合预期，但持续仅是区间内观察、不是对更晚时点的保证。M14-235
仍是独立的合并前快照，本切片不改写、不弱化、不取代。源工件只读锚定
于 canonical checkout gitignored
`.verify/m14-236-current-machine-preflight/`（`machine-preflight.json`（工具产物，不入库）
SHA-256 `4f3f4be1c39750c1e44b31c0d525e04638e7d94da9b5c9bf368c516eccd15113`
/ 3142 字节；`machine-preflight.log`
`96b5dec1d08704020be0d70ff4f898ba73aa936f5fae8f8eab2aa555ce1e9b85` /
1607 字节；切片时独立重算一致，逐项事实对照源 JSON/log 核验；M14-235
归档工件亦只读重哈希核验与其记录一致、原样未动）。本切片零 Docker
突变、未重跑 preflight、未 pull/build、未 compose up、未做任何卷操作、
未触碰 frpc/WSL/公网边缘、未做任何生产动作、未改任何旧任务 tracked
evidence；变更面恰四个 Markdown 文件（新证据 README + 三台账）。下一步
指引：**本证据不授权恢复、不构成恢复进展、不证明 production
readiness**——生产恢复持续 blocked，直至（1）外部 Docker 数据面恢复
完成（经校验备份恢复 postgres-data/minio-data 持久卷，或完成显式全新
安装决策并留证，绝不 compose up 静默建空卷；获准窗口重建 pin 自建
镜像——工具与恢复路径绝不 pull/build）**且**（2）新一轮只读 preflight
判 healthy；此前不得 compose up、不得生产恢复、不得做任何验收宣称；
`production_ready=false` 不变。验证（docs-only）：源工件 SHA-256/字节数
独立重算；时间线锚点对照本地 git（`7ab1394` parents 与 committer 时刻）
与权威 merged_at/`generated_at`；`git diff --check` 干净；新增行敏感值/
本机绝对路径/U+FFFD 扫描零命中；不跑 pytest，仅无害只读命令。证据：
`docs/evidence/m14-236-current-production-preflight/README.md`。

**M14-235 生产状态漂移证据（docs-only；M14-234 feature worktree 上 supervisor 只读 preflight 漂移快照——feature commit `f5eea42` 之后、PR #321 合并之前——verdict=blocked；外部 Docker 数据面漂移，非代码回归，亦非合并后机器状态证明；不改写 M14-234 健康 evidence）**
worktree `ai-learning-os-worktrees/m14-235-production-state-drift`，分支
`ops/m14-235-production-state-drift`，基于 PR #321 merge `eac1e09`（完整
`eac1e09e22cb1e4c14fd54deb6c4f1a7e812f8bb`，parents `2ad62a4` +
`f5eea42`，本地 git 可验证），单本地 commit，不 push、不开 PR、不合并。
切片性质：纯文档取证——记录 supervisor 在 M14-234 feature worktree 上以
`tools/ops/production_restore_preflight.py` **只读模式**（`apply=False`）
复跑的机器漂移快照，时点锚定（UTC）：feature commit `f5eea42`（完整
`f5eea421648d909aed010bfca6dd9d1283fc5905`，committer 时刻
2026-10-04T12:19:18Z）→ 快照 `generated_at` 2026-10-04T17:17:45Z（晚于
feature commit 约 4h58m）→ PR #321 merged_at 2026-10-05T03:29:01Z（权威
GitHub 合并时刻，晚于快照约 10h11m）——**快照属合并前 PR 评审窗口观察，
不证明合并后（当前）机器状态**。快照内容：schema
`aios-production-restore-preflight/2`、Docker 29.8.1 可用、compose
`config_ok=true` 零服务漂移、容器分类 **stack-absent**（必需在场 0/6、
`optional_services` 空）、api `127.0.0.1:8000` closed（/health 未探）、
web `127.0.0.1:3011` closed、本地镜像缺
`aios/minio:RELEASE.2025-10-15T17-29-55Z` / `aios/api:m14-211-production`
/ `aios/web:m14-193-production`、持久卷缺 postgres-data 与 minio-data、
缓存卷缺 searxng-cache、verdict **blocked**（blockers：local-image-missing、
persistent-volume-missing:postgres-data / minio-data）——定性为**外部
Docker 数据面状态漂移，非 M14-234 或任何已合并切片的代码回归**（M14-234
健康 evidence 随 `f5eea42` 入库，快照晚于其入库时点，两次观察各自在其
时点为真）。源工件只读锚定于 M14-234 feature worktree gitignored
`.verify/m14-234-supervisor/`（`machine-preflight.json`（工具产物，不入库） SHA-256
`5d59a343683a2bb24b95441746aa41881ccc35ca5333eca9868358bf14a6e91e` /
3142 字节；`machine-preflight.log`
`96b5dec1d08704020be0d70ff4f898ba73aa936f5fae8f8eab2aa555ce1e9b85` /
1607 字节；切片时独立重算一致，逐项事实对照源 JSON/log 核验）。历史
M14-234 健康 evidence 在其观察时点原样有效，本切片**不改写、不弱化**。
本切片零 Docker 突变、未重跑 preflight、未 pull/build、未 compose up、
未做任何卷操作、未做任何生产动作、未改任何旧任务 tracked evidence；
变更面恰四个 Markdown 文件（新证据 README + 三台账）。下一步指引：
**生产恢复持续 blocked**——合并后机器状态未由本快照确立，须以新一轮
只读 preflight 重新确立、不得从本快照推断；在外部 Docker 数据面恢复
完成（经校验备份恢复 postgres-data/minio-data 持久卷，或完成显式全新
安装决策并留证，绝不 compose up 静默建空卷；获准窗口重建 pin 自建
镜像——工具与恢复路径绝不 pull/build）**且**新一轮只读 preflight 判
healthy 之前，不得 compose up、不得生产恢复、不得做任何验收宣称；
`production_ready=false` 不变。验证（docs-only）：源工件 SHA-256/字节数
独立重算；时间线锚点对照本地 git（`f5eea42` committer 时刻、`eac1e09`
parents）与权威 merged_at/`generated_at`；`git diff --check` 干净；新增
行敏感值/本机绝对路径/U+FFFD 扫描零命中；不跑 pytest，仅无害只读命令。
证据：`docs/evidence/m14-235-production-state-drift/README.md`。

**M14-234 恢复 preflight 可选 search-profile 服务契约修复（searxng 不再把七容器全健康误判 stack-partial/restore-required；真实机器只读复跑 verdict=healthy，零 Docker 突变）**
worktree `ai-learning-os-worktrees/m14-234-restore-preflight-optional-search`，
分支 `ops/m14-234-restore-preflight-optional-search`，原基于 origin/main
`9307918490819d95b9e4dcdf23eccf6f5c04a06e`，rebase 后基座为 M14-232
feature commit `c4dc3f4`（remote main merge `2ad62a4` 同树）。窄契约修复
`tools/ops/production_restore_preflight.py`：线上项目现跑七容器全健康
（必需 `--profile local` 六服务 + 可选 `--profile search` 的 searxng，同
project label），M14-231 五分类把每个 project label 容器计入
`EXPECTED_SERVICES` 比对 → 全七健康被误判 `stack-partial`/
`restore-required`，阻塞诚实生产验收。修复：五分类**只按必需六服务
锚点**（`recovery.EXPECTED_STACK_SERVICES` 原样）判定；新增
`OPTIONAL_PROFILE_SERVICES={"searxng"}`（与 compose
`profiles: ["search"]` 声明源码契约双向锁定），可选服务单独上报于
`containers.optional_services`，任何形态（健康/停/不健康/缺席）不改变
必需栈分类，未达健康仅提示 `optional-service-not-healthy:searxng`；
未知多余服务照旧 fail-closed `stack-partial`；必需缺失/不健康照旧
partial/degraded；`optional` 为空时与 M14-231 逐分支等价（单测锁定）；
`containers.unknown_services` 新增，`SCHEMA` 升 `/2`；只读面/阻塞集/
`--apply` 守卫链/卷与镜像与监听保护全部不变。真实机器只读复跑
（worktree 以相对路径引用 canonical env pin，原文件不复制、值不回显）：
**exit 0 / verdict=healthy / blockers=[]**——必需 6/6 running-healthy、
`optional_services={'searxng': 'running-healthy'}`、api 8000 /health=200、
web 3011 open、卷/镜像/env 全就绪、公网边缘恒 uncertain；运行前后
`docker ps -a` 七容器 uptime 38→39 min 连续无重启、三命名卷齐在——
**零 Docker 突变**，`--apply` 未用、frpc/无关项目未触碰；报告 JSON
断言零 secret 零绝对路径。验证：聚焦
`test_production_restore_preflight.py` **47 passed**（40+7）；ops/release
邻居 **719 passed / 1 skipped**（canonical venv Python 3.11.15）；
compileall/ruff/`git diff --check`/新增行敏感值·本机路径·U+FFFD 扫描
干净。证据：`docs/evidence/m14-234-restore-preflight-optional-search/
README.md`（原始输出 gitignored `.verify/m14-234/`）。

**M14-233 Harmony 可构建 unsigned 默认边界修复（真实 clean release build 通过；15566 安装门诚实 blocked，无 UI 假象）**
worktree `ai-learning-os-worktrees/m14-230h-harmony-release-provenance`，分支
`harmony/m14-230h-release-provenance`，基于 `origin/main`
`9307918490819d95b9e4dcdf23eccf6f5c04a06e`；rebase 后 M14-230H 为
`69d7a76079aa3187dc1c1e52c3c01e9ce66bf778`，本切片恰好追加一个本地
commit，不 push、不开 PR、不合并。修复 R2 暴露的 M14-228 半结构
signingConfig 问题：默认 `apps/harmony/build-profile.json5` 恢复 `signingConfigs: []`
且 default product 无签名绑定；preflight 默认 / `--expect-unsigned` 对
非空 `{name,type}` 半结构 fail-closed 报 `signing_configs_not_empty`，
携带 material/storePath/password 等值仍叠加
`signing_config_carries_values`；`--expect-signed` 继续要求非空 value-free
结构 + 三项外部材料，AGC gap 当前 checkout 如实回到 unsigned structure
failure。真实验证：preflight exit 0 / `blocked_by_external_materials`
且 count=0；`release_build.py` 真实 clean + assembleHap 全过，HAP
236292 bytes，SHA256 `E49780730ED666C33BF47E0712EEED108363E1A8F60CD533E682331464489CB0`；
聚焦 85 passed，全套 `tests/harmony_release/` **799 passed, 1 skipped**，
ruff `F,E9` / compileall / `git diff --check` 干净。R3 设备链：唯一在线
`127.0.0.1:15566` 拒绝 unsigned HAP（hdc 语义错误 `no signature file`，
进程 rc 0 不可信），未安装成功、未进入 Settings UI；清理后 bundle 不存在
且目标仍在线。无 signed HAP、不伪造签名/材料，`production_ready=false`
不变。证据：`docs/evidence/m14-233-harmony-unsigned-build-restore/README.md`
（原始输出 gitignored `.verify/m14-230h-harmony-settings-diag/R3_*`）。

**M14-232 逻辑恢复前置检查（只读判定缺失持久卷能否安全由 M14-193 逻辑备份分阶段重建；无 --execute、零 Docker 变更；真实机器实证 blocked 于持久卷已在场）**
worktree `ai-learning-os-worktrees/m14-231-production-reuse`，分支
`ops/m14-232-logical-restore-preflight`，基于 remote main merge
`9307918`（M14-231 收口，#318）。新增
`tools/ops/logical_restore_preflight.py`：只读回答「M14-231 实证缺失的
两个持久卷（`aios-m14-03-production-rehearsal_postgres-data`/
`_minio-data`）能否安全用 M14-193 已验证逻辑备份（aios-backup-v1）分
阶段重建」。备份校验 fail-closed：位置仅限本 checkout 与 canonical 主
checkout（`.git` gitdir 运行时推导，零硬编码绝对路径）的 gitignored
artifacts/temp、未批准 fail-fast 不遍历内容；symlink/junction 与嵌套
链接形态全拒绝；schema/manifest SHA256 锚点（381C4987…0612EC 与
M14-193 证据交叉锁定）/精确 30 表集合（声明+database.json 双侧）/
精确 4 文件集合/逐表行数与 41 总数/逐文件 SHA256 任何漂移即
`backup-invalid`；env/compose 备份只做字节哈希永不解码（报告零
secret，仅表名/文件名/计数/尺寸/哈希）。Docker 面仅 version/volume
ls/image inspect 三只读命令（引擎/卷探测复用 M14-231 probe 函数）：
不可用或任何查询失败 → `docker-state-unreadable` 不下任何卷/镜像结论；
任一持久卷在场 → `existing-data-must-not-be-overwritten`（searxng-cache
缺失仅提示）；必需镜像 = aios/minio 自建锚点 + postgres:17-alpine
（与 M14-231/compose 交叉锁定）缺失 → `required-image-missing` 绝不
pull/build；API/Web 全栈就绪委托 M14-231；唯一放行 = 备份有效 + Docker
可读 + 两卷均缺 + 镜像齐备 → `ready-to-reconstruct`（exit 0）。输出
11 阶段 runbook（备份复核→镜像→卷缺失复核→显式且仅创建两命名卷→仅启
postgres/minio→alembic→`app.ops.cli restore` 恢复 DB/对象→哈希/行数
对账→既有恢复路径全栈→M14-231 preflight+本地/公网/语音验收）但**永不
执行**（无 --execute，源码契约测试锁定无破坏性子命令 token、无直接
subprocess）；日志/报告零本机绝对路径（盘符/UNC 抹除）。真实机器只读
实证（零 Docker/生产动作）：备份有效（30 表/41 行/4 文件、锚点匹配、
四哈希全过、位置批准）；Docker 可读（29.8.1）但**两持久卷现已重新
在场**（M14-231 取证后机器状态已变化）、必需镜像均在场——终态
**exit 1 / blocked / `[existing-data-must-not-be-overwritten]`**：
对在场数据的正确结论是不要重建覆盖；任务书预期的「Docker 不可用 →
blocked」仅当实时状态仍如此时成立，本轮如实记录新状态，绝不为凑
ready 改动 Docker。验证：聚焦 41 项离线契约测试全过（合成备份
fixture + FakeRunner；canonical venv Python 3.11.15，3.12.13 亦通过）；
ops/release 邻居 1010 passed / 1 skipped（含 M14-231 preflight/
recovery/minio×3 等 14 文件）；compileall/ruff/`git diff --check`/
新增行敏感值·本机路径·U+FFFD 扫描干净。证据：
`docs/evidence/m14-232-logical-restore-preflight/README.md`（原始输出
gitignored `.verify/m14-232/`）（本机证据，不入库）。

**M14-231 生产恢复前置检查与受控执行计划（只读 fail-closed 分类 + 守卫式 --apply；真实机器 preflight 定位 stack-absent + 自建镜像全缺 + 持久数据卷全缺【Codex 评审修正轮】；未执行任何生产动作）**
worktree `ai-learning-os-worktrees/m14-231-production-restore`，分支
`ops/m14-231-production-restore`，基于 worktree 基座 `f814c101`（与
remote main merge `4b8ed1e0` 同树）。新增
`tools/ops/production_restore_preflight.py`：本机生产彩排栈恢复前的
只读分类（env pin 九键形状——只报键名不报值；compose config +
六服务锚点漂移；镜像预检——env tag 派生 `aios/api`/`aios/web` +
`aios/minio` 自建锚点缺失阻塞、registry 锚点缺失仅提示；**持久数据卷
预检（Codex 评审修正轮）——`docker volume ls` 只读普查 + compose
--volumes 声明核对，postgres-data/minio-data 持久缺失即阻塞
（`persistent-volume-missing:<key>`，up 会静默建空卷），searxng-cache
缺失仅提示，查询失败/未分类/持久未声明 fail-closed，命名约定
`<project>_<key>` 与 M14-41/M14-46 实证锚定**；容器五分类
stack-absent/stopped/partial/degraded/healthy；API/Web 监听交叉分类
——运行中端口不通 = `listener-missing`（web 指向 M14-157
production_web_gateway）、未运行端口被占 = `port-conflict`）；公网边缘
恒 `uncertain` 不阻塞不探测、绝不重启 frpc；verdict blocked（exit 1）/
restore-required（exit 0）/healthy（exit 0）。守卫式 `--apply`：仅
restore-required + 精确短语 `APPLY PRODUCTION RESTORE` 才纯委托既有
`tools/ops/production_recovery.py`（先 `--dry-run` 门后 enforce，其自身
fail-closed 语义原样生效），本工具绝不构造
up/stop/rm/kill/down/restart/pull/build、绝不创建/删除卷或容器、绝不
触碰无关项目；持久卷缺失时动作明确「不要执行 compose up/恢复：先经
校验备份恢复数据卷或显式全新安装决策留证」，任何阻塞在场时恢复命令
建议被抑制。真实机器只读 preflight 实证（零生产动作）：AIOS 容器完全
不在场（`docker ps -a` 仅 uniterm-mysql）、全部 AIOS 镜像缺失、**全部
AIOS 命名卷缺失**（仅剩无关匿名卷与 freellmapi 卷）、8000/3012 无监听、
canonical env pin 九键齐全——终态 blockers=`[local-image-missing,
persistent-volume-missing:postgres-data, persistent-volume-missing:
minio-data]`（exit 1）：只重建镜像就 up 会静默创建空生产数据卷（Codex
评审缺口，已闭合）；恢复前置 = 数据卷决策（备份恢复/显式全新安装留证）
先行，再获准窗口重建三个自建镜像；公网 404 属公网边缘面，恢复后另走
§9 验收，`public_ready` 口径不变。验证：聚焦 40 项离线契约测试全过
（首轮 31 + 修正轮 9：卷分类矩阵/查询失败 fail-closed/恢复建议抑制/
命名与 compose+M14-41/M14-46 交叉锁定/卷面源码契约——唯一卷子命令
ls）；ops/release 邻居 712 passed / 1 skipped（canonical venv
`..\..\.venv`，Python 3.11.15）；compileall/ruff/
`git diff --check` 干净。证据：
`docs/evidence/m14-231-production-restore-preflight/README.md`
（原始输出 gitignored `.verify/m14-231/`）（本机证据，不入库）。

**M14-229 Android 公网真机冒烟 focus 探针修复（EMUI 10 windows dump 缺焦点行 + 全量 dump 缩进焦点行；修复真机实证 launch 门通过；链最终 blocked 于公网 API 面缺失）**
worktree `ai-learning-os-worktrees/m14-229-android-focus-probe`，分支
`ops/m14-229-android-focus-probe`，基于 content-current 基座 `7ef3d51`
（PR #316 merge，含 M14-226/M14-228/M14-227 台账条目；rebase 后基座，
原基于 current main `1746df06`，PR #314 merge）。修复
`public_device_smoke.py` focus 取证两层 EMUI 10 缺陷：
（1）`dumpsys window windows` 完全省略 `mCurrentFocus`/`mFocusedWindow`
行 → `focused_window()` 改为 windows 优先、仅焦点行全缺时回退一次完整
`dumpsys window`（存在性正则 `FOCUS_LINE_RE`，外来包/null 焦点行在场不
回退）；（2）完整 dump 焦点行带前导缩进（真机实测 mCurrentFocus 两空格、
mFocusedWindow 四空格）→ 两个正则 `^\s*` 容忍缩进，归属过滤仍要求
`Window{…}` 载荷，缩进 `null` 永不算包拥有。fail-closed 门不变：通过仍
需 3 个连续稳定非空 PID 采样 + 包名拥有焦点行，PID/UI-only 永不通过。
真机验证（serial `EYFBB22923201473`，manifest
`https://ndtool.cn/aios/download-manifest.json`）两轮：run 1（commit
`9ee060eb`，17:52）过 install（M14-226 的 stale debug 包已被外部清除）
后 launch 超时，只读诊断实证 PID 稳定（11590）、UI 全屏、焦点在本包，
失败纯为缩进锚定 → 第二层修复（TDD 先红后绿）；run 2（18:04）**launch
稳定门在 EMUI 回退路径真机通过**（3 采样 `package_window=[true,true,
true]`、PID 13306 稳定、UI/screenshot/logcat 齐备无阻塞），链随后
fail-closed **blocked / exit 2 / `health_network_unavailable`**：只读
探测证实 `ndtool.cn` 只托管静态下载（`/aios/*` API 404；根 `/health`
是另一应用且 `status="healthy"`≠契约 `"ok"`；auth 端点任何候选 base 均
404）——外部 API 面未部署，非工具缺陷，门禁未放松；`public_ready` 两轮
恒 false。离线测试 36 passed（基线 28+8，全 argv fake runner 驱动真实
适配器）；android 邻居回归 554 passed / 5 skipped；compileall/ruff/
`git diff --check`/敏感行扫描干净。证据：
`docs/evidence/m14-229-android-public-device-focus-fallback/README.md`
（原始报告在 gitignored `.verify/m14-229-android-public-device-focus-fallback{,-r2}/`）。

**M14-226 Android 公网真机冒烟重试（设备在线；install 阶段 blocked——遗留 debug 签名安装冲突）**
worktree `ai-learning-os-worktrees/m14-226-android-public-device-retry`，分支
`ops/m14-226-android-public-device-retry`，基于 current main
`92c80ad00be6b10b301a5d442e7b1e635fcf06fd`（PR #312 merge）。只读 adb
预检恰一台物理设备 `EYFBB22923201473`（HUAWEI MGA-AL00，Android 10，
authorized/online）后，零改动重跑 M14-214 公网冒烟链（默认有界/无重试/
fail-closed 门，显式 serial，manifest
`https://ndtool.cn/aios/download-manifest.json`）。相对 M14-214 的
offline 阻塞实质推进：设备预检过 → 公网 manifest（1392B）契约校验过 →
公网 release APK（8029570B）单次下载 SHA256 匹配 → 完整 `verify_artifact`
门过（v2+v3、非 debug 证书、badging 与 manifest 全等）→ 真机
replace-install 失败，fail-closed 报 `device / adb_command_failed`，
最终报告 **blocked / exit 2**；未 launch、未清 logcat、未做 UI/screenshot/
logcat 证据与两公共 API 探测。只读根因（`pm path`+`adb pull`+apksigner
对比证书）：设备上遗留 2026-09-08 装、2026-09-19 更新的 **debug 签名**
`com.ailearningos.app`（`CN=Android Debug`，cert SHA256 `740790e3…`，
`pkgFlags=[DEBUGGABLE]`）与公网 release 签名（`CN=AI Learning OS Release`，
`b583ed9e…`）证书不同，同包名不同签名者使 `install -r` 被 Android
确定性拒绝（UPDATE_INCOMPATIBLE 类）——外部设备状态，非工件/校验器/
harness 缺陷，工具行为完全符合契约，无需也无 harness 修复；工具契约与
本切片边界均禁 uninstall/pm clear，未执行任何破坏性操作，运行后设备
install 时间戳未变、仍在线。报告口径区分：实际结果=blocked/exit 2
（install 未成功，launch/API 证据不存在）；`public_ready=false` 为固定
边界声明（pass 亦恒 false），`cleanup=not_requested` 仅为未给 opt-in。
验证（零代码改动回归确认）：聚焦 `test_public_device_smoke.py` **28
passed**；`tests/android_release tests/android_smoke` **546 passed /
5 skipped**；compileall 通过。证据：
`docs/evidence/m14-226-android-public-device-retry/README.md`（13 工件
bytes+SHA256，gitignored `.verify/m14-226-android-public-device-retry/`（本机证据，不入库） +
`.verify/m14-226-diagnostic/`（本机证据，不入库），console 日志字节级重建并附 provenance）。
剩余阻塞：需用户批准 `adb uninstall com.ailearningos.app` 清除遗留 debug
安装后方可重跑至 install/launch/API 段；设备连通性已不再是阻塞。

**M14-230H Harmony Settings 一次性连接诊断（源码契约切片）**
worktree `ai-learning-os-worktrees/m14-230h-harmony-release-provenance`，
分支 `harmony/m14-230h-release-provenance`，基于 current main
`7ef3d51c`（PR #316 merge）。交付：SettingsPane「测试连接」改造为
一次性双端点连接诊断——每次测试恰好一次 `getHealth` + 一次
`getAuthStatus`（AiosApi 既有 10s 超时，无重试/轮询），单端点三值
判决（good=2xx+形状合法 / http_error=真实非 2xx / no_conn=传输或
校验失败）映射四值闭集 ok/http_path_mismatch/network_unreachable/
mixed，固定中文闭集文案（仅 mismatch 可附数字 HTTP 状态码）；仅由
按钮显式触发（挂载/保存/改 URL 零自动运行，`testing` 防重入），
运行期两按钮禁用；绝不渲染响应体/异常/令牌/堆栈/内部路径，无
console/hilog；诊断不读/写/存基地址，URL 校验失败归入
network_unreachable 且零网络请求。新增源码契约测试
`test_harmony_settings_diag.py` **21 passed**、邻居
`test_harmony_default_url.py` **6 passed**、全套
`tests/harmony_release/` **798 passed, 1 skipped**（较 M14-228 净增 21）、
ruff（默认 + `--select F,E9`）、py_compile、`git diff --check`、
secret/本地路径/U+FFFD 扫描干净。源码契约级验证（无设备/模拟器
运行）；AiosApi/UrlPolicy/SettingsStore 零改动；仍无 signed HAP，
`production_ready=false` 不变。1 个本地 commit，不 push、不开 PR、
不合并。证据：`docs/evidence/m14-230h-harmony-settings-diag/README.md`。


**M14-228 Harmony 签名结构与 preflight value-free 契约**
worktree `ai-learning-os-worktrees/m14-228-harmony-signing-structure`，
分支 `harmony/m14-228-signing-structure`，基于 current main
`1746df06`（PR #314 merge，rebase 后基座；原基于 b079692b）。交付：(1) `apps/harmony/build-profile.json5`
新增 value-free release signingConfig（仅 name/type 键，零材料/凭据）
并绑定 default product；(2) `tools/harmony_release/preflight.py` 默认
期望模式从“空数组”收紧为 value-free 契约——空数组或仅 name/type 的
结构化声明均合法，任何携带值/非对象条目 fail-closed 报
`signing_config_carries_values`（只回显键名+索引，绝不回显值，秘密
卫生严格强于旧规则）；`--expect-signed` 语义与退出码契约不变，
`signed_contract` 新增 `signing_configs_value_free` 并纳入 satisfied。
真实 checkout gap report 转变：`signing_structure` 维度 failure→ok
（exit 仍 2，blocked on 材料），首要 next_action 前进为
`provide_external_signing_materials`。**明确声明：当前没有任何
signed HAP**，本切片未签名任何产物。验证：聚焦
`tests/harmony_release/test_preflight.py` **59 passed** + `test_agc_gap_report.py`
**25 passed** + `test_agc_signing_preflight.py` **36 passed**（合计
120）、全套 `tests/harmony_release/` **777 passed, 1 skipped**、改动
文件 ruff（`--select F,E9` 作用域；ruff 默认规则集存量 finding
非本切片门禁）、compileall、`git diff --check`、secret/本地路径/U+FFFD
扫描干净。1 个本地 commit，不 push、不开 PR。证据：
`docs/evidence/m14-228-harmony-signing-structure/README.md`。


**M14-227 Android 公共真机受控 remediation 重跑（用户批准卸载 stale debug 包；原样重跑 M14-214 链：安装 blocker 已清除，launch 门在新固件证据源上不可满足而 fail-closed failed）**
worktree `ai-learning-os-worktrees/m14-227-android-public-device-retry`，
分支 `ops/m14-227-android-public-device-retry`，基于 content-current 基座
`c3ca2ee6`（PR #315 parent，含 M14-226/M14-228 台账条目；rebase 后基座，
原基于本地 main `b079692b`，tracked-clean 起新）。前置核验：恰好一台
授权物理设备 `EYFBB22923201473`（MGA-AL00，state=device，无模拟器），
包 `com.ailearningos.app` 仍在且与 M14-226 诊断的 stale debug 安装逐字节
一致（拉取 base.apk SHA-256 `da54763f...`、`CN=Android Debug` 证书
`740790e3...`、pkgFlags 含 DEBUGGABLE、firstInstallTime 2026-09-08）。
随后执行任务说明中用户已批准的唯一设备变更：
`adb -s EYFBB22923201473 uninstall com.ailearningos.app`（Success）——
不动任何其他包/设置/服务/ADB 生命周期/Docker/WSL/代理。原样重跑未改动
的公共设备 smoke 链（同 serial、同 manifest
`https://ndtool.cn/aios/download-manifest.json`、默认 fail-closed 门）：
manifest/APK 下载与 SHA-256、`verify_artifact` 全门（v2+v3、非 debug
证书）全部复现通过，**`adb install -r` 首次在真机成功**（M14-226 的
INSTALL_FAILED_UPDATE_INCOMPATIBLE blocker 由受控卸载清除；装后包身份
匹配，拉取安装包与公共 release APK 字节一致，证书
`CN=AI Learning OS Release` `b583ed9e...`），launch 后 45 秒稳定窗口
未满足 → 权威结果 **failed/exit 1**，单失败
`launch / stable_process_window_timeout`，public API 阶段未执行。只读
根因（不改工具）：logcat 证明 app 真实启动且无崩溃（proc 7724 全程
存活、onResume、无 FATAL/ANR）、完整 `dumpsys window` 的
mCurrentFocus 即 `com.ailearningos.app/.MainActivity`、捕获的
window-layout.xml 有 51 个本包节点与完整渲染 Compose UI——但本机
EMUI 10 固件的 `dumpsys window windows` 子命令不输出任何
mCurrentFocus/mFocusedWindow 行，探针的 package_window 条件结构性
不可满足，属固件 dumpsys 输出差异而非 artifact/签名/安装/应用缺陷；
harness 按本切片要求保持未改动，兼容性缺口留待后续显式切片决策。
验证：聚焦 `test_public_device_smoke.py` **28 passed**、邻居
`tests/android_release tests/android_smoke` **546 passed / 5 skipped**、
`compileall tools/android_release` 通过（工具零改动，复认既有契约）；
`git diff --check`、新增行本地路径/敏感值/U+FFFD 扫描干净。1 个本地
commit，不 push、不开 PR、不合并。`public_ready=false` 恒定（即使
通过也不解除）。证据：
`docs/evidence/m14-227-android-public-device-controlled/README.md`
（before/after 包+证书证据与 bytes+SHA256 清单，gitignored
`.verify/m14-227-android-public-device-controlled/`（本机证据，不入库） 与
`.verify/m14-227-diagnostic/`）（本机证据，不入库）。

**M14-225H Harmony AGC 签名/分发 gap report（read-only、机器可读、闭集词汇）**
worktree
`ai-learning-os-worktrees/m14-225h-agc-gap-report-retry`，分支
`harmony/m14-225h-agc-gap-report-retry`，基于 current main
`92c80ad00be6b10b301a5d442e7b1e635fcf06fd`（PR #312 merge）。交付最小
只读聚合器 `tools/harmony_release/agc_gap_report.py`：五维 gap 报告
（signing_structure 委托 `agc_signing_preflight` 零子进程复用；
external_inputs 材料/凭据 env 缺席如实呈现且绝不序列化值；
signature_evidence 仅 lstat 探测 signed/unsigned HAP 占位、零 HAP 字节
读取、symlink 拒认；agc_distribution 与 public_channel 为固定边界
blocker——本工具零 AGC 访问），全部闭集词汇（status/blocker code/
next_action 常量表，测试锁定），`production_ready=false` 恒成立
（`gap_report_is_not_release_readiness`）。退出码 0 结构性不可达/1 结构
失败/2 存在 gap。**明确声明：当前没有任何 signed HAP**——
`signed_hap_generated=false`/`signing_performed=false` 恒成立，presence
不是签名判定。真实 checkout 报告（exit 1，如实）：结构失败
（signing_configs_empty + product_binding_missing）、材料/凭据全缺席、
signed_hap_present=false、14 blockers、8 去重 next_actions。硬边界全程
遵守：零真实材料/凭据读取、零子进程、零设备/模拟器/Docker/WSL/生产/
远端接触。验证：聚焦 `test_agc_gap_report.py` **25 passed**（含闭集
词汇/排序去重/确定性/ASCII/无本地路径泄漏/真实 checkout 两次/CLI
stdout JSON）、全套 `tests/harmony_release/` **773 passed, 1 skipped**
（回归零破坏）、两个改动 Python 文件的 ruff、`git diff --check`、
secret/本地路径/U+FFFD 扫描干净。1 个本地 commit，不 push、不开 PR、不合并。证据：
`docs/evidence/m14-225-harmony-agc-signing-gap/README.md`。

**M14-224 local 语音恢复诊断切片（M14-222 voice 阻塞的 fail-closed 机器可读恢复指令面）**
worktree `ai-learning-os-worktrees/m14-224-voice-recovery-runbook`，分支
`ops/m14-224-voice-recovery-runbook`，基于 current main
`465326d2bf6454acbc6341ae0a5a7cf75d90bfa1`（PR #310 merge）。交付
`python -m app.ops.cli voice-recovery-diagnostic [--asr-endpoint]
[--tts-endpoint] [--json]`：把 M14-222 实证的 preflight 输出缺口（voice
not_ready 只给泛化建议，操作者需人工翻文档拼恢复步骤）转换为确定性
fail-closed 机器可读恢复诊断——每引擎 listener 状态（复用 preflight
`_voice_health_check`，测试交叉锁定输出全等）+ manifest 事实源只读快照
（引擎规格经 importlib 从 `voice_service_control.ENGINE_SPECS` 派生，
工具缺席时 builtin 回退如实声明）+ 选定恢复路径与必需动作（闭集：
stopped→`controlled_start`（status 先行 + 受控 start，与
`production_recovery.decide_voice_action` 唯一放行动作同轨）/ manifest
在场→`status_verification_required`/ 其余失败→
`external_investigation_required`（+日志指引））+ provider-smoke 阻塞
固定因果链 + 恢复后完整重跑序列（preflight → 三 export → aggregate，
M14-209 口径全新证据）。只读边界测试锁定：零子进程/零写入/零服务变更
（不启动 Docker/WSL/ASR/TTS/Ollama/CC Switch/代理/生产服务）、不读
secret（userinfo 拒绝零泄漏）、不探活（PID 归属核验让渡给 status）、
stdout-only 非证据（`production_ready=false` 自声明，readiness 门评估器
拒收）；preflight/voice_service_control/production_recovery 与三个冒烟
脚本判定逻辑零改动。真实运行（2026-10-03T04:40Z，默认 loopback 端点，
仅 `/health` 只读 GET）：ASR 8010/TTS 8011 仍无监听、manifest 不在场
——M14-222 阻塞形态仍在，双引擎 `controlled_start`、overall
`voice_recovery_required`、exit 1 如实不通过；本工具不执行恢复，恢复后
的完整三输入重跑聚合仍属后续显式切片。验证：新契约测试 **31 passed**
（零网络含 ast 只读守卫与 socket 禁令）；邻居 preflight + production_recovery
**118 passed**、evidence+voice smoke 脚本 **136 passed** 零
回归；ruff/`git diff --check`/敏感扫描通过。证据：
`docs/evidence/m14-224-voice-recovery-runbook/README.md`（11 工件
bytes+SHA256，gitignored `.verify/artifacts/m14-224-voice-recovery-
diagnostic/`）。`release_ready=false`/`production_ready=false`/
`public_ready=false` 不变。1 个本地 commit，不 push、不开 PR、不合并。

**M14-223 provider-smoke search「预检 ready / 冒烟 fail」差异根因切片（根因：探针超时契约不对称；最小修复冒烟探针对齐 preflight search 档）**
worktree
`ai-learning-os-worktrees/m14-223-provider-search-failure-root-cause`，分支
`ops/m14-223-provider-search-failure-root-cause`，基于 current main
`465326d2bf6454acbc6341ae0a5a7cf75d90bfa1`（PR #310 merge）。只读复核
M14-222 tracked+raw 证据定位根因：**代码侧探针超时契约不对称，由外部
上游引擎劣化触发**——同端点同查询词下 preflight 30s 档（M14-115 聚合
实测 10.3–18.5s）ready，冒烟路径 `CloudWebProvider` 默认 10s 界同窗口
必然超时（M14-209 10693ms/M14-222 11041ms 两次同构真实失败；bing 引擎
timeout 20s + 4 引擎 unresponsive 构成 (10s,30s] 命中窗口；连接拒绝为
亚秒级已排除）。最小修复：`infra/smoke_search.sh` 探针超时 import
`SEARCH_PROBE_TIMEOUT_SECONDS`（单一事实源），生产 `build_search_registry`
10s 默认不动；新增契约测试锁定 import/传参形态并拒绝字面量漂移。任务
边界许可的单次真实 search 冒烟（2026-10-03T01:14:45.578Z–01:15:06.142Z，
20604ms，零重试）：30s 界内等到完整聚合 ~19.6s（修复前同请求必 10s
超时，直接实证），失败形态变为「0 条合法结果」——真实外部上游劣化，
剩余外部阻塞为 SearXNG 上游引擎健康。聚焦+邻居 provider-smoke 契约
**202 passed**（基线 201+1）、`test_search.py` 25 passed、ruff/
`git diff --check`/敏感值扫描干净。零服务 stop/start/recreate、零生产
接触；无新的 `provider-smoke.json`（工具产物，不入库），release-readiness 结论不变。1 个
本地 commit，不 push、不开 PR、不合并。证据：
`docs/evidence/m14-223-provider-search-failure-root-cause/README.md`。

**M14-222 current-main provider-smoke 新鲜刷新（preflight blocked；search 真实 fail；llm 真实 pass；voice/aggregate 诚实未执行）**
worktree
`ai-learning-os-worktrees/m14-222-current-main-provider-smoke-refresh`，分支
`ops/m14-222-current-main-provider-smoke-refresh`，基于 current main
`1971f2b742fca1ee94219f1b3c79b1fddd6e0e1b`（PR #309 merge，SSH fetch
FETCH_HEAD 精确一致，执行前 tracked-clean）。M14-218 第 5 节预告的
真实重跑：preflight `--voice-mode local --json`（默认 loopback 端点，
零 secret）**overall blocked**——voice `not_ready`/`endpoint_absent`
（ASR 8010/TTS 8011 health 无监听）、search `ready`（8878，200/8 结果）、
llm `ready`（11434，`aios-qwen3.5-9b-4096` 驻留）。按预检就绪状态：
`provider-smoke-export search` 真实执行 **fail**（exit 1，11041ms，单次
未重试）；`provider-smoke-export llm` 真实执行 **pass**（exit 0，
13043ms，12 chars + rubric achieved=[True,True]/confidence=1.0，默认
预算 1024 下 M14-218 修复的首次真实端点验证）；local-voice 与
aggregate **诚实未执行**（voice 预检 not_ready；聚合契约要求三份输入）
——blocked 原因与编排笔误留档 `failure-closeout.json`（工具产物，不入库），无新的
`provider-smoke.json`（工具产物，不入库），M14-209 聚合仍是最近一次完整聚合。零服务
stop/start/recreate、零 secret 读取输出、零生产接触；未重试把失败修成
通过、未手工编辑 gate JSON。聚焦离线契约测试（evidence/preflight + 三个
smoke 脚本契约，basetemp 仓库外）**201 passed**。证据：
`docs/evidence/m14-222-current-provider-smoke/README.md`（13 工件
bytes+SHA256，gitignored `<worktree>/artifacts/temp/provider-smoke/
m14-222/20261003T002318298Z/` + SHA256SUMS）。`release_ready=false`/
`production_ready=false`/`public_ready=false` 不变。1 个本地 commit，
不 push、不开 PR、不合并。

**M14-221H Harmony current-main 无漂移证据收口（docs-only）**
worktree
`ai-learning-os-worktrees/m14-221-harmony-current-main-no-drift-evidence`，分支
`docs/m14-221-harmony-current-main-no-drift-evidence`，基于 current main
`df3d9969bb7195f819a5e2e4cf0ab36c083933eb`（PR #307 merge）。只读复核
M14-220H verification-only 会话的 gitignored 证据
（`.verify/m14-220-harmony-current-main-no-drift/`（本机证据，不入库），13 文件含 REPORT.md）后
固化入库：Harmony 面（apps/harmony、tools/harmony_release、
tests/harmony_release）在 `b1f1a72..df3d9969` 区间 diff 为空
（M14-213H 证据代码等价，748 套件与模拟器认证冒烟按规则不重跑）；
unsigned HAP 构建 exit 0、235176 字节、SHA256
`3019D5D0C457AFAA7DAC35E54184BDF902261F4D0E3471ACCADB16E35A2C3A45`
（本会话 `Get-FileHash` 只读复算一致）；预检默认 exit 0 / status
`blocked_by_external_materials`，`--require-materials` exit 2
fail-closed；`hdc list targets` 只读见 `127.0.0.1:5555`。本切片不重跑
构建/设备、不碰生产/Docker/WSL/ADB 生命周期/secrets/AGC 材料；不声称
`signedness_verified`、signed HAP、真机/公开发布、`release_ready`/
`production_ready`/`public_ready`。证据：
`docs/evidence/m14-221-harmony-current-main-no-drift/README.md`。1 个
本地 commit，不 push、不开 PR、不合并。

**M14-219 current-main 发布证据刷新（release-check 恢复 10/10；provider-smoke 仍诚实 blocked）**：
worktree
`ai-learning-os-worktrees/m14-219-current-main-release-evidence`，分支
`docs/evidence/m14-219-current-main-release-evidence`，基于 current main
`df3d9969bb7195f819a5e2e4cf0ab36c083933eb`（PR #307 merge）。区间
`dcb8d380..df3d9969` 为 8 commits / 23 files +1571/−63（承载 M14-216
bash executor、M14-217 UTF-8 capture、M14-218 smoke_llm 预算），M14-215
代码绑定证据 stale，故在当前 main 真实刷新。ci-main：远端 run
**37070706211**（push@main@df3d9969，run_number 753）5/5 jobs
success，PR #307 身份链与 PR run 37053544037 5/5 一并 raw 复核，
`derive_ci_main.py`（工具产物，不入库） 24 断言全过。release-check：干净 df3d9969 树从零
隔离环境（uv venv CPython 3.12.14 + npm ci 411 packages）真实重跑
`release-check-isolated`：**exit 0 / all_green=true / 10/10 pass**，
api-test **5698 passed / 36 skipped / 2 warnings**，migration
current==head==`0027_audit_chain`，local voice `audio/wav`（17324
bytes），e2e 5 steps；M14-215 api-test 的 WSL bash relay 失败面已由
M14-216 修复在位（resolve_bash 指向原生 Git Bash）。provider-smoke /
long-soak / production-state 零重跑只读复用：provider-smoke 保持
M14-209 真实失败聚合（voice pass、search/llm fail），long-soak 历史
24h pass 窗口，六个 production-state 源 hash 复核 **61/61 checks**。
evidence-cockpit exit 1 预期 fail-closed：**cockpit_ready=false、
blockers=[provider-smoke:blocked]、pass=8/blocked=1/missing=2**，
ci-main 与 release-check stale_status=current；
`release_ready=false` / `production_ready=false` / `public_ready=false`
不变。canonical 证据在 gitignored
`.verify/m14-219-current-main-release-evidence/`（本机证据，不入库；SHA256SUMS 49 文件；
assert-contracts **ALL 34 CONTRACT CHECKS PASSED**；release-check.json
2489 bytes / `ebc29a4f…`，cockpit 19314 bytes / `8db99dc1…`）。本切片
只入库证据 README 与三份台账，单 local commit，不 push、不开 PR、
不合并；零生产/容器/设备/代理接触。证据：
`docs/evidence/m14-219-current-main-release-evidence/README.md`。

**M14-218 provider-smoke LLM 默认预算修复（离线切片，零真实 provider 请求）**：
worktree
`ai-learning-os-worktrees/m14-218-provider-smoke-recovery-readiness`，分支
`ops/m14-218-provider-smoke-recovery-readiness`，基于 current main
`d689069a7bab6a33d5ce39fc201b4066641024a0`（PR #306 merge）。只改
`infra/smoke_llm.sh` 简单探针默认 `max_tokens` 256 → 1024（未显式设置
`LLM_SMOKE_MAX_TOKENS` 时生效）：256 有 M14-115/M14-209 两轮
thinking-only 空 content 误判实证，1024 与 rubric judge 走的 gateway
生产默认一致且 M14-115 显式 1024 得非空正文并通过 rubric，2048 有
M14-98 饱和 GPU 超时实证不采用。探针保持单轮请求（无 retry/fallback/
预算自适应二次请求），空 content 一律 fail；显式覆写、timeout、
num_ctx、错误脱敏与两段 probe 语义不变。契约测试锁定默认 1024、禁止
回退 256/2048/32、禁止 retry/fallback。验证（canonical venv，全部
离线）：聚焦 **8 passed**；邻居 provider-smoke 契约 **163 passed**；
Ruff 全绿；`git diff --check` 与新增行敏感值扫描通过。search 仍按
M14-209 如实 blocked（根因在外部上游/网络/容器环境，本切片不处理
Docker/SearXNG）；真实重跑必须等外部环境修复后由显式切片单独执行。
`production_ready=false` 不变。证据：
`docs/evidence/m14-218-provider-smoke-recovery-readiness/README.md`。
单 local commit，不 push、不开 PR、不合并。

**M14-217 release-check UTF-8 capture 修复（本地 10/10 且无解码线程异常）**：
worktree
`ai-learning-os-worktrees/m14-217-release-check-utf8-capture`，分支
`fix/m14-217-release-check-utf8-capture`，基于 current main
`4ac69889feb4ccbd0492b26e69f1378702833f69`（交接阶段已只读复核 PR #305
merge、tree 与 main CI run 37019038982 5/5 success）。新增
`run_captured` 统一 release-check 子进程捕获，固定
`encoding="utf-8"` / `errors="replace"`，保留 cwd/env/timeout/check 语义；
command、migration current、isolated migration 与 uvicorn log tail 在输出
含 U+FFFD 时追加 replacement note，`redact_secrets` 与进程清理语义不变。
两个按 UTF-8 断言中文输出的 API 测试子进程显式声明
`PYTHONIOENCODING=utf-8`，未设置外层全局环境。验证：Ruff 全绿；新增契约
**8 passed**；release-check 三件套 **73 passed / 1 warning**。第一次 full
真实运行诚实失败 8/10（web-build + api-test），定位并修复两个测试子进程
GBK 输出契约后，新工作区复跑 **exit 0 / all_green=true / 10/10 pass**，
api-test **5697 passed / 36 skipped / 2 warnings**，migration head
`0027_audit_chain`，JSON 2489 bytes / SHA256
`98a58ed4...43f990`；外层输出无 reader-thread `UnicodeDecodeError`，最终
JSON 无 U+FFFD note。provider-smoke、release-approval、turn-TLS 与
long-soak 边界不变，`production_ready=false` 不变。证据：
`docs/evidence/m14-217-release-check-utf8-capture/README.md`。单 local
commit，不 push、不开 PR、不合并；未触碰 Docker/WSL/生产/设备/代理。

**M14-216 release-check Windows bash executor 修复（本地 10/10 恢复）**：
worktree
`ai-learning-os-worktrees/m14-216-release-check-bash-executor`，分支
`fix/m14-216-release-check-bash-executor`，基于远端 current main
`8d39772c5916d69651bb7ca653b4cf5400a67d8e`。只读 `gh api` 复核 main SHA
与基线 CI run **36998129756**：completed/success，Docker/Android/Web/
Release tools/API 五 job 全绿。针对 M14-215 的
`C:\WINDOWS\system32\bash.EXE` WSL relay 失败，新增产品级 fail-closed
bash resolver：`AIOS_BASH` 显式优先且必须存在可执行，Windows 排除
System32/Sysnative/WindowsApps launcher，按完整 PATH 选择原生 bash 并可
从 git 安装布局推导；无可用 bash 时 isolated 编排在迁移/API/门禁前单点
exit 2。五个原裸 `shutil.which("bash")` 测试模块改用同一 resolver。
聚焦验证 **72 passed / 1 warning**；M14-215 失败五模块重跑
**180 passed / 2 skipped / 1 warning**；
full `release-check-isolated` 真实重跑 **exit 0 / all_green=true /
10/10 pass**，api-test **5689 passed / 36 skipped / 1 warning**，JSON
2485 bytes / SHA256 `8a1747ed...46299`。release-check blocker 在本地修复
分支解除；provider-smoke search/llm fail、human-only release-approval、
optional turn-tls 与历史 long-soak 边界不变，`production_ready=false`
不变。证据：
`docs/evidence/m14-216-release-check-bash-executor/README.md`。单 local
commit，不 push、不开 PR、不合并；未触碰 Docker/WSL/生产/设备/代理。

**M14-215 current-main 发布证据刷新（ci-main 通过；release-check 与
provider-smoke 诚实 blocked）**：worktree
`ai-learning-os-worktrees/m14-215-current-main-release-evidence`，分支
`docs/evidence/m14-215-current-main-release-evidence`，基于 main
`dcb8d380f761cadaada86bc6f1e6e3ee9cc45f2e`。GitHub Actions run
**36989559053**（run_number 745，push@main@dcb8d380）经 raw API 双查询绑定，
五 job 5/5 success。干净 dcb8d380 树从零隔离环境真实重跑
`release-check-isolated`：**exit 1 / all_green=false / 9/10 pass**，唯一失败
api-test（pytest 25 failed / 5643 passed / 47 skipped）；九个非 API-test 门
通过。聚焦复现定位到宿主 `C:\WINDOWS\system32\bash.EXE` 的 WSL relay 无法
启动 `/bin/bash`，未修复 WSL/Docker/容器。按项目规则只读复用 M14-209
provider-smoke 真实失败聚合（voice pass、search/llm fail）、M14-106/M14-206
long-soak 历史 pass 与六个 production-state snapshot，复用前 54 项断言全过。
evidence-cockpit exit 1：**cockpit_ready=false、blockers=[
provider-smoke:blocked, release-check:blocked]、pass=7/blocked=2/missing=2**；
`release_ready=false` / `production_ready=false` / `public_ready=false`
不变。
非 WSL 依赖聚焦契约测试 **444 passed / 1 warning**。证据：
`docs/evidence/m14-215-current-main-release-evidence/README.md`。单 local
commit，不 push、不开 PR、不合并；未触碰 Docker Desktop/本机容器，未执行
ADB/真机/模拟器操作。

**M14-214 Android public-device smoke（工具 ready，真机 blocked）**：分支
`ops/m14-214-android-public-device-smoke`，基于
`f87e54ec71aa28c42ac2c50797aa5ce9599fb0d8`。新增
`tools/android_release/public_device_smoke.py` 与全注入离线测试：显式物理
serial/公网 HTTPS manifest、schema-valid Android entry、单次有界无重试下载、
SHA256/size/signed/verify_artifact 门、安装精确产物、稳定进程窗口、UI 与
logcat 证据、未认证 `/health` + `/api/v1/auth/status`、opt-in 且按哈希删除
本地 APK；报告固定 `public_ready=false`。聚焦测试 28 passed，Android
release/smoke 回归 546 passed / 5 skipped，compileall 通过。真实执行
`https://ndtool.cn/aios/download-manifest.json` + serial
`EYFBB22923201473`：最终报告 `blocked / device / adb_command_failed`
（exit 2），设备保持 offline；未下载、未安装、未启动、未做 API probe，
清单不签认。证据：`docs/evidence/m14-214-android-public-device-smoke/README.md`。

**M14-213H Harmony current-main 回归证据（docs-only 收口）**：分支
`docs/m14-213-harmony-current-main-evidence`，基于 main
`070b1f1fe0d268cbd48599a970b418fa69a01663`。HMHarness 实际执行 worktree
为 `ai-learning-os-worktrees/m14-211-provider-smoke-container-path`，HEAD
`b1f1a72b55513716d9281e22d6597b1c580742bf`；两提交间 `apps/harmony`
零差异，因此证据口径为 **Harmony 代码树等价的 current-main 回归**，
不声称后端/工具全量在 `070b1f1` 重跑。回归结果：748/748 release suite
（沿用前一会话结果，本轮未重跑）、unsigned HAP 573148 bytes、默认
unsigned preflight exit 0、`--require-materials` 预期 exit 2、模拟器
loopback auth smoke exit 0（11 ok / 1 expected skip / 0 failure）。本轮
修复的事实是验证环境 launcher 需将 `AIOS_AUTH_SMOKE_PYTHON` 指向仓库
venv，不是产品回归。边界：unsigned、模拟器/loopback、无 AGC 签名、无
真机、不解除 release gate，`production_ready=false` 不变。证据：
`docs/evidence/m14-213-harmony-current-main-regression/README.md`。

**M14-208 provider recovery（生产 provider 前置恢复 + preflight readiness
收口）**：worktree `ai-learning-os-worktrees/m14-208-provider-recovery`，
分支 `ops/m14-208-provider-recovery`，基于 main
`9ffe7232075419030c0aee282e04003b8f56a556`（恢复前 main CI run
**36823521906** 5/5 success）。已执行 supervisor 恢复：canonical
`infra/env.production-recovery`（本机证据，不入库） 备份至 gitignored `.before-m14-208`，helper
dry-run 九个 `PIN_KEYS` 齐全并计划仅禁用第 12/13 行 HTTP/HTTPS 代理槽位；
enforce 精确禁用两槽位且复查无激活非空代理（备份/恢复后 SHA256 见证据，
值零回显）。一次漏 `-p` 的 compose 尝试产生从未启动的 `Created` 容器与
`ai-learning-os_searxng-cache` volume，均被清理；修正 project 后仅 recreate
searxng `8228aa70... → a2ebab6e...` 并 healthy。Ollama 0.33.2 验证
`aios-qwen3.5-9b-4096`（base `qwen3.5:9b`，num_ctx 4096）idempotent PASS，
并以 24h keepalive 加载为 5.5 GB / 100% GPU / context 4096。

Preflight 证据：`preflight-after-searxng-recovery.json`（工具产物，不入库；2541 bytes，
SHA256 `B494A310...4C81`，2026-10-01T06:20:29.558818Z，exit 1 / blocked；
voice+search ready、search 9 results、llm `model_absent`）与
`preflight-after-ollama-recovery.json`（工具产物，不入库；2540 bytes，SHA256
`0385B304...3790`，2026-10-01T06:21:35.986879Z，exit 0 / pass；三槽位
ready）。**该 pass 只是前置 readiness，不是 provider-smoke export 或
aggregate，不生成 `provider-smoke.json`（工具产物，不入库），不使 `production_ready` 或 release
readiness 为 true；M14-209 必须执行 fresh search/local-voice/llm 三 export
与 aggregate。**API/Web/DB/MinIO/voice 容器未被 recreate 或 stopped。证据：
`docs/evidence/m14-208-provider-recovery/README.md`。单 local commit，
supervisor 审查与 remote 发布（push/PR/合并）在其后进行。

**M14-207 current provider-smoke refresh（诚实失败收口）**：worktree
`ai-learning-os-worktrees/m14-207-provider-smoke-refresh`，分支
`ops/m14-207-current-provider-smoke-refresh`，基于 main
`32b15be61646416cfa553cc62b9066659610636b`，执行前 tracked-clean。只读
`provider-smoke-preflight --voice-mode local --json` 于
2026-10-01T05:41:59Z–05:42:19Z 执行，20663ms / exit 1 / overall
`blocked`：voice `ready`；search `not_ready/upstream_failure/
repair_upstream_network_externally`；llm `not_ready/model_absent/
load_model_externally_then_rerun`。按任务书未运行 search/local-voice/llm
export，未运行 aggregate，未生成新 `provider-smoke.json`（工具产物，不入库），未做任何 provider
恢复或生产生命周期变更。旧 M14-148 聚合仍为 2026-09-26T01:12:09Z–
01:14:14Z 三 pass 证据，但不能替代当前 blocked 前置事实。离线契约测试
七套件 **306 passed**；preflight/旧聚合 schema 与时间断言通过；泄漏扫描与
`git diff --check` 见证据 README。证据：
`docs/evidence/m14-207-current-provider-smoke-refresh/README.md`。单 local
commit，supervisor 审查与 remote 发布（push/PR/合并）在其后进行。

**M14-206 current-main 发布证据刷新（证据刷新切片，PR #294/M14-205
后）**：worktree `ai-learning-os-worktrees/m14-206-current-main-release-
evidence`，分支 `docs/m14-206-current-main-release-evidence`，基于 main
`e14d3f0`（PR #294 merge；执行前 branch/HEAD/tracked-clean 三核验留
痕）。动因：自 M14-185 基点 `8d52f00` 起区间 **43 commits/58 文件**，
含 release-tooling 代码与测试（M14-205 cloudflare preflight +830/+707、
M14-186 phase0 决策工具）、`services/api/tests/` 三文件净增 19 测试与
web 运行时/测试变更——代码绑定门非 docs-only 漂移；但
`services/api/app/`、API requirements 与 alembic 区间**零变更**（不
声称运行时生产代码变化；head 仍 `0027_audit_chain`）。ci-main：run
**36814009797**（run_number 725，push@main@e14d3f0，completed/success，
五 job 精确集合 5/5 全绿）raw 双查询归档（stderr 空），断言驱动派生
canonical `8679c34b…41f7`（11 项断言）。release-check：干净 `e14d3f0`
树从零 venv（CPython 3.12.14）/npm ci full 重跑 **all_green 10/10**，
pytest **5650/36/1 warning in 296.11s**（较 M14-185/190 恰 **+19** =
新 7 def + parametrize 10 参数展开 9 + argv 追加 3 的精确对账），e2e
5 步 1130ms，canonical `3f60fbee…cc66d` 逐字节复制复核 IDENTICAL。
provider-smoke/long-soak/production-state 零重跑零生产接触：provider
同哈希 `d589181e…a761` 复用且**本轮原始输入目录在场逐份核验**（7
文件，三 pass 输入 + 三失败 attempt 未改写；复用时龄 **5 天 3 小时**
如实披露，窗口早于 M14-193 生产滚动——滚动仅 recreate API+Web 容器、
未触碰 provider 容器，三支柱论证如实更新）；long-soak 同哈希
`d939c652…56ec`（窗口 2026-09-22→23 早于切换与滚动）；六源
production-state sha256 6/6 MATCH 后原样 staging。cockpit（tracked
docs 编辑前、干净 e14d3f0 上运行，双 head 显式声明）：
**cockpit_ready=true、blockers=[]、required_not_staged=[]、
pass=9/missing=2、staged 10/10 IDENTICAL**，ci-main（embedded）/
release-check（flag）均 current；not_pass_required 恰
[release-approval]（human-only 缺席）、not_pass_optional 恰 [turn-tls]；
**readiness.release_ready=false / production_ready=false 不变**。
验证：聚焦九套件 **444 passed**（与 M14-185/190 恰同，九套件区间零
变更互证；basetemp 须在仓库外——仓库内 artifacts/ 路径被
check-ignore 放行致守卫测试失败，已定位改用仓库外专用目录）、契约
断言 **57 项**全过、ruff（api 基线 + 证据脚本）+ py_compile 全过、
canonical 31 文件秘密/U+FFFD 扫描 0 命中、`git diff --check` 干净。
证据：docs/evidence/m14-206-current-main-release-evidence/README.md
（唯一入库证据文件；canonical gitignored，SHA256SUMS 全量索引）。
零 production/Docker/secrets/Cloudflare/DNS/Harmony/Android/CC
Switch/代理接触。单 local commit，不 push、不开 PR、不合并；发布/
合并决策归 supervisor（no-infinite-refresh：仅下一个非 docs-only
合并触发下一轮刷新）。

**M14-205 Cloudflare ingress 凭据/zone 只读 preflight 工具（实现+
测试+docs，零真实云请求）**：worktree
`ai-learning-os-worktrees/m14-205-cloudflare-credential-preflight`，
分支 `ops/m14-205-cloudflare-credential-preflight`，基于本地
`f9ddec3`（M14-204；tree 与远端 main merge 一致由 supervisor 核验）。
交付 `tools/ops/cloudflare_ingress_preflight.py`：fail-closed、
value-free、默认零网络——配置仅显式 `--config` 或
`AIOS_CLOUDFLARE_CONFIG`（皆无 blocked/missing-config exit 2）；常规
文件硬校验（lstat 拒 symlink/reparse point）+ 8 KiB 硬顶 + 严格
JSON（重复 key 拒）+ schema 固定（未知字段拒）；zone_name 公网 DNS
形态（禁 IP/保留域）；token 值绝不入输出。plan（默认）零网络本地
校验（哨兵工厂钉死零 Transport）；execute 需 `--execute` + 精确
短语 EXECUTE CLOUDFLARE INGRESS READONLY PREFLIGHT，恰 4 个只读
GET（verify→zones?name=→settings/ssl→dns_records?per_page=100）、
单次零重试固定超时；方法白名单三层；zone id 只进请求路径；输出
确定性 JSON（无时间戳/token/id/record value/绝对路径；HTTP 错误
只给 status+error code 数字）。退出码 0/1/2。测试 61 项
（FakeTransport 零网络、白名单、零重试、脱敏标记、schema/路径
安全/确认门全覆盖）。rework round 1（supervisor 审计）：修正 2xx+
畸形 JSON 曾以 JSONDecodeError 裸逃逸（`_parse_json_body` 归一
body=None、状态保留零重试；同族 `_result_object` None 解引用改恒
dict），新增 4 项真实 RealTransport 边界回归（monkeypatch opener
零外网；端到端真实 open 恰 2 次、ssl/dns skipped fail-closed、main
级 fail JSON）。验证（rework 后）：聚焦 65、tests/ops 229、
test_versioning_rollback 9（主仓库 venv，worktree 离线 uv 无
sqlalchemy 如实记录）、ruff、py_compile、--help、冒烟、
`git diff --check`、泄漏扫描 0 命中。本切片零真实 Cloudflare API/
零 DNS/零生产请求/零凭据（本机无 CLOUDFLARE_*/wrangler/
cloudflared 环境，未执行真实验证）；不构成 E1 授权（G0 与门禁表
不变）。证据：
`docs/evidence/m14-205-cloudflare-credential-preflight/README.md`。
单 local commit，不推送、不开 PR；supervisor 审查与 remote 发布在
其后进行。

**M14-204 Cloudflare/公网入口 E1 前置事实核验（docs-only /
research-only，零请求零变更）**：worktree
`ai-learning-os-worktrees/m14-204-cloudflare-preflight`，分支
`docs/evidence/m14-204-cloudflare-preflight`，基于本地 `0dd8434`（M14-203
merge；远端 main 指向由 supervisor 经 GitHub API 核验，本切片未
自行 fetch）。把 M14-203 §10 的 E1 前置假设核验为当前官方文档
事实（抓取窗口 2026-10-01 00:13–00:22 UTC）：A2 Cache Rules 全过
（JSON 经规则 Eligible for cache 获得缓存资格、Edge TTL 三模式、
Browser TTL 仅浏览器侧、Free 档 10 条、需橙云代理）；A4 Tunnel
全过（cloudflared outbound-only、origin 可零入站端口、公共主机名
CNAME→`<UUID>.cfargotunnel.com` 路由、公共发布不需 Access 席位、
冗余上限 25 replicas/tunnel）；A5 LB 账号级付费 add-on（$5/mo
起）与健康监视/自动故障转移核验，"纯 DNS 无自动故障转移"降级为
推导事实；A6 代理记录 Auto=300s 固定、DNS-only 最低 60s
（Enterprise 30s）、官方承认本地缓存可能超 TTL；A7 RFC 1035 TTL
原文核验；A11 现价（Free $0、Zero Trust Free ≤50 用户 $0 forever、
PAYG $7/用户/月、LB $5/mo 起、最高档现名 Contract 与 docs 站
Enterprise 并存）。A1 Origin CA：旧 URL 404 实为页面迁移（解释
M14-203 不可达），新页核验信任边界（仅 Cloudflare↔origin，浏览器
不受信）、Free 可用、与 Full (strict) 兼容且公共 CA 亦兼容；
"默认 15 年"现行文档未公布，保留未核验（E1–E3 不依赖）。A8/A9/
A10 简核：三项拒绝均维持且 R1/R2 获插页类增强证据（ngrok 插页 +
7 天 cookie + 客户端头绕过、serveo 免费档插页），A10 serveo
"自定义域名付费墙"表述修正。影响：E1/E2/E3 无文档 blocker，
E1 唯一前置门仍为 G0（supervisor 授权）；E2 新增执行前检查项
（manifest 响应 Cache-Control 现值）；E4 结构性限制确认。本切片
零请求（生产预算 0/0）、零 DNS/云/VPS 变更、零凭据接触；工具
形态如实（本机 WebFetch 域名校验不可达，改服务端抓取官方公开
页面，一处 404 判定来自抓取方前日缓存副本）。验证：tests/ops
164 通过（离线 uv）、`git diff --check` 干净、新增行泄漏扫描
0 真实命中。证据：
`docs/evidence/m14-204-cloudflare-preflight/README.md`。单 local
commit，不推送、不开 PR；supervisor 审查与 remote 发布在其后
进行。

**M14-203 Phase 3 公网多入口/Cloudflare 调研与决策矩阵（docs-only，
零请求零变更）**：worktree `ai-learning-os-worktrees/m14-199-phase1-budget`，
分支 `docs/m14-203-phase3-ingress-research`，基于本地 `86227c0`
（M14-202 落档）。为 H1 判定后的 Phase 3 落档候选对比与实验设计：
四选项八维矩阵（A Cloudflare 代理 DNS 前置现有 origin = 低复杂度
$0 首选实验；B Tunnel 附加路径 = 源零入站端口、关键行为未核验
（中）；C 多节点 GeoDNS/健康检查 = 低–中证据、受 DNS TTL 与
客户端缓存结构性制约；D 直连保持 = 对照臂与回滚基线），拒绝清单
四类（ngrok 免费版插页、通用 SSH 隧道、付费消费隧道/Tailscale
Funnel、家庭端口暴露永不实验）。事实分级 V/A：4 份官方文档在线
核验（代理 DNS 行为、SSL Full (strict) 兼容现有公共证书、默认
缓存扩展名含 APK 不含 JSON、China Network 企业版+ICP+跨境延迟
可靠性表述），11 项假设全部给出未来核验源，Origin CA 抓取不可达
如实记录。推荐 E1 最小代理 → G1（实验臂 p95 < 对照×0.7 且零
失败）→ E2 缓存 → G2（HIT + staleness 决策）→ E3 Tunnel 可选 →
G3（零失败且开销 ≤1.5×）→ E4 多节点末位 → G4（双 no-go + 成本
批准前置）；D 恒对照臂。测量计划有界待批（每臂 3 窗×8 样本、
双臂 ≤48/轮、Phase 3 新账本、零重试验证全保留、硬停止），本切片
零请求零授权；未来 DNS/Cloudflare/VPS 变更与生产请求均须
supervisor 批准 + 独立切片。本切片 docs-only（证据 README + 两处
台账）；验证：tests/ops 164 通过、version-sync 守卫 9 通过（离线
uv）、`git diff --check` 干净、新增行 secret/本地路径/VPS 细节/
U+FFFD 扫描 0 真实命中。证据：
`docs/evidence/m14-203-phase3-ingress-research/README.md`。单
local commit，不推送、不开 PR；supervisor 审查与 remote 发布在
其后进行。

**M14-202 Phase 1 Round B 干净执行收口与 H1 判定（docs-only，零新
采样）**：worktree `ai-learning-os-worktrees/m14-199-phase1-budget`，
分支 `docs/m14-200-phase1-incident`，基于 M14-200 `2e893c0`。执行
事实（gitignored raw log 审计核实）：M14-201 制备脚本（SHA256
`6DDC9423…B90FAD2`）静态门全过（`bash -n`、1 处 curl 调用点、
3×8=24 条执行路径、每 curl 恰 1 URL、零字面 `%s`、LF、零禁用
命令）后 supervisor **恰执行 1 次、零重试**，UTC 窗 2026-09-30
T22:52:12Z–22:52:39Z，SSH `rc=0` 正常收尾（`END_ROUND_B` 在案），
B1 idx=1 canary 通过。审计：`SAMPLE_START`/`CURL_RC`=24/24（全
`rc=0`）、窗 3 始 3 终各 8/8、`CANARY_FAIL`/`ROUND_B_ABORTED`=0。
样本 24/24 全过（`code=200`/`verify=0`/`ip=127.0.0.1`/
`bytes=1392`/`ctype=application/json`）；失败/畸形/慢样本（>2500ms）
均 0；两处温和离群（B2 idx1、B3 idx2）原样计入。统计（ms，
nearest-rank p50/p95/max）：TTFB 26.783/35.793/51.281；TLS 段
26.362/35.350/50.815；等待段 0.290/0.343/0.347；总时长
26.815/35.834/51.318。预算：Round A 9（无效不退）+ Round B 24 =
**33/40**，余 7 未授权；`nginx -T`/`dig`/`s_time` 均 0。**决策矩阵
结果 H1**（本地 TTFB p95 35.793 ≤ 300、TLS 段 p95 35.350 < 300、
等待段 p95 0.343 < 300，对照 Phase 0 公网慢基线 p50 286.648/p95
5793.434/max 12283.814）：**慢在公网入站路径，非 VPS 处理面**——
跳过 Phase 2 Nginx 调优，Phase 3（多入口/Cloudflare）评估另立切片
（本切片不启动不授权）。协议 caveat：本地 h2（`ver=2` 被动）vs
公网 HTTP/1.1，不做 h2 因果结论，h2 参照组未授权未运行。清理：
stdin 投递、VPS 零文件写入、零服务/配置变更，无需清理；raw 工件
保持 gitignored。本切片 docs-only（证据 README + 两处台账）；
验证：version-sync 守卫、`git diff --check`、新增行 secret/本地
路径/U+FFFD 扫描 0 真实命中。证据：
`docs/evidence/m14-202-phase1-round-b-closeout/README.md`。单 local
commit，不推送、不开 PR；supervisor 审查与 remote 发布在其后
进行。

**M14-200 Phase 1 Round A 事故落档与 Round B 修正任务书（docs-only，
零新采样）**：worktree `ai-learning-os-worktrees/m14-199-phase1-budget`，
分支 `docs/m14-200-phase1-incident`，基于 main `12e31ad`
（PR #288 merge）。Round A 事实：PR #288 合并且 CI 5/5 后
supervisor 单次启动脚本（无重试），`nginx -T` 恰 1 次、`dig` 恰
3 次已执行后进入采样；A1 窗 8 样本全执行、A2 窗至 idx 1 时检测到
仪表缺陷中断 SSH（A3 与 `s_time` 未执行）。根因三重机制：curl
`-w` 误用 printf 风格 `%s`（字面输出致 27 行畸形格式行）+
`"$win"` `"$i"` 被当**额外 URL**（额外非 HTTPS DNS 尝试 18 行
`code=000`，其中窗口标识解析失败 A1×8/A2×1，零非预期 HTTP 请求
发出）+ `-o /dev/null` 仅作用于第一个 URL（manifest body 泄入
stdout）。审计：`SAMPLE_START`=9、成功 manifest 响应=9（全
`code=200`）、窗 2 始 1 终。**判定 instrumentation-invalid/
incomplete：不计算 H1/H2，9 行计时数据不构成有效窗集、永不作为
归因证据**；零配置/服务变更、无需清理、闭合清单被畸形仪表违反。
预算账：已耗 9 + Round B 授权恰 24 个新 manifest 请求（B1/B2/B3
3 窗 × 8 样本 = 默认余量 15 + reserve 9，总计 33 ≤ 40 硬上限，
余 7 未授权；M14-199 §2.3 reserve 单独授权落档，除此外零 manifest
请求）。Round B 契约：≥1s 间隔、15s 超时、零重试、验证削弱全禁、
`--resolve ndtool.cn:443:127.0.0.1` + `--noproxy '*'`（SNI/证书
验证保留）；修正 curl 形态强制（`-w` 双引号 shell 展开、禁 `%s`、
URL 恰 1 个、`sh -n` 预检、B1 idx 1 canary 失败即终止）；辅助命令
默认零（`nginx -T` 授权已耗且零变更=0、`dig` 已满=0、`s_time`
未耗默认 0，严格需要才单列精确次数）。脱敏：nginx 完整输出/
manifest body/raw log/凭据/VPS 细节永不入库。本切片 docs-only
（证据 README + 两处台账，零代码变更）；验证：version-sync 守卫、
`git diff --check`、新增行 secret/本地路径/U+FFFD 扫描 0 真实
命中。证据：`docs/evidence/m14-200-phase1-round-a-invalid/README.md`。
单 local commit 并推送远端分支；supervisor 审查与 remote 发布
（PR 开合/合并/release 门禁）在其后进行。

**M14-199 Phase 1 VPS 归因采样预算与任务书（docs-only，零采样）**：
worktree `ai-learning-os-worktrees/m14-199-phase1-budget`，分支
`docs/m14-199-phase1-budget`，基于 main `0603c61`（PR #287 merge）。
为 Phase 1（VPS 侧只读归因采样）落档独立预算与 supervisor 任务书：
Round A 默认计划 3 窗 × 8 样本 = **24 个 manifest 请求**（M14-181
「每轮 ≤40」分轮口径推导 + 默认计划 ≤24 加严）、第 24 次完成后硬
停止、reserve（第 25–40 次，上限 16 个）一律需 supervisor 另行单独
授权（本切片授权 0 个）。只读命令清单闭合、采集顺序固定：curl
`--resolve ndtool.cn:443:127.0.0.1` 本地终结采样（保留主机名/SNI 与
证书验证，`-k`/`--insecure` 与 `--ssl-no-revoke` 显式禁止）、
`openssl s_time` 握手计时恰 1 次（`-time 3` 有界，s_time 不做证书
链验证、结论不用于安全判定）、`nginx -T` 恰 1 次（仅
AIOS/TLS/keepalive/HTTP2 结论摘录入库，整份宿主配置永不入库）、
≤3 次 DNS 只读对比（辅助）；含计时字段/时钟归一/失败畸形零重试
处理/脱敏规则/H1-H2 决策矩阵/只读零清理证明/非目标（零 Phase 2
配置变更、零 Nginx reload、零 frp/Docker/VPS 服务操作、零镜像滚动、
零手机测试、零新增公网采样）。**Phase 1 已预算、未启动**：Phase 0
`phase0_go` 只是必要条件，本切片未授权、未执行任何 Phase 1 样本，
执行待 supervisor 显式批准。本切片 docs-only（证据 README + 两处
台账，零代码变更）；验证：version-sync 与 R1 措辞守卫、
`git diff --check`、新增行 secret/本地路径/U+FFFD 扫描 0 真实命中
（自指性关键词除外）。证据：
`docs/evidence/m14-199-phase1-vps-attribution-budget/README.md`。
单 local commit 并推送远端分支；supervisor 审查与 remote 发布
（PR 开合/合并/release 门禁）在其后进行。

**M14-198 公网边缘 Phase 0 第三日采样与决策收口（docs-only）**：
worktree `ai-learning-os-worktrees/m14-198-phase0-third-date`，分支
`docs/evidence/m14-198-phase0-third-date`，基于 main `fc3df0c`
（PR #286 merge）。第三本地日期（2026-10-01）在 canonical
checkout 以 main 既有工具执行 3 个 direct 窗 × 8 样本（plan 预检
8 请求 → 单次 execute；间隔 1s、超时 15s、恒 HTTP/1.1、无代理、
无大资产、零重试零额外请求），三窗全 exit 0、零失败、零缺失
TTFB、零 `.reserve` 残留；采样前决策复核 `phase0_inconclusive`
（仅 2 日期 / 48 样本）。M14-186 决策门收口结论：**`phase0_go`**
（reason `slow_window_frequency_ge_go_threshold`）——恰 3 日期 ×
3 窗 × 8 样本、总计 **72/72**（本日 24/24）零缺陷零畸形，慢窗
3/9≈33.3% ≥5% go 门限，慢样本 10/72，TTFB（nearest-rank，全
direct）p50 286.648ms / p95 5793.434ms / max 12283.814ms。
**go 只是 Phase 1 的必要条件，Phase 1 未启动**（VPS 侧采样仍需
supervisor 显式批准与预算计划）。诚实边界：三窗为同会话背靠背的
清晨本地时段 direct 窗（约 01:58–02:03 +08:00），非日内分时段
覆盖；统计口径描述性 only（无 p99/无成功率门）；原始窗/聚合/
决策 JSON 留 gitignored 证据目录，仅摘要表 + 来源文件名入档。
本切片 docs-only（证据 README + 两处台账，零代码变更）；验证：
version-sync 与 R1 措辞守卫、`git diff --check`、新增行
secret/本地路径/U+FFFD 扫描 0 真实命中（自指性关键词除外）。
证据：`docs/evidence/m14-198-phase0-third-date/README.md`。
单 local commit 并推送远端分支；supervisor 审查与 remote 发布
（PR 开合/合并/release 门禁）在其后进行。

**M14-195 Harmony current-main 模拟器回归证据收口（docs-only）**：执行
worktree `ai-learning-os-worktrees/m14-195-harmony-current-main-regression`、
分支 `harmony/m14-195-current-main-regression`，基点 main `a62ae76`
（PR #284 merge）；落档 worktree
`ai-learning-os-worktrees/m14-195-harmony-current-main-evidence`、分支
`docs/m14-195-harmony-current-main-evidence`，基于 main `6d9b106`
（PR #285 merge）；两基点间零 Harmony 代码变更（diff 仅 M14-193 三个
docs 文件）。hmharness 于 Pura 90（HarmonyOS 6.1.1(24) Beta1 x86
模拟器，hdc `127.0.0.1:5555`，1320×2856）verification-only 完成：
release 构建 exit 0（unsigned HAP **235,176 字节**、SHA256
`52143E0D…584D`；SDK debug 签名安装载体 271,774 字节、SHA256
`609F058A…CAD4`，非发布物）；安装 `com.ailearningos.app` → 启动
`EntryAbility` → hilog 首帧绘制完成，无崩溃；出厂默认公网地址
`https://ndtool.cn/aios/` 下匿名只读 health `ok` / version `0.1.0`，
隐私/运维/审计匿名 401（预期边界），DownloadPane PWA 可用 + Harmony
待发布，全程零凭据零写请求；AGC preflight 默认契约 exit 0
（signing_configs=0、仓库材料 0、JSON status 字面值为
`blocked_by_external_materials` 系材料状态描述），`--require-materials`
受控阻断 exit 2（三材料变量均 `not_set`）。本切片更正原报告两处与
工件不符的概括（默认 preflight status 字面值；Android 原生行无截图/
布局 dump 证据，仅 `DownloadPane.ets` 源码级）。验证：version-sync
与 R1 措辞守卫、`git diff --check`、新增行 secret/本地路径/U+FFFD
扫描 0 真实命中（自指性关键词除外）。证据：
`docs/evidence/m14-195-harmony-current-main-regression/README.md`。
单 local commit 并推送远端分支；supervisor 审查与 remote 发布
（PR 开合/合并/release 门禁）在其后进行。

**M14-194H Harmony AGC signing-input preflight（只读工具切片）**：worktree
`ai-learning-os-worktrees/m14-194-agc-signing-preflight`，分支
`harmony/m14-194-agc-signing-preflight`，基于 main
`50bd66a8c5695bae76917cc3fc2f686f72133687`。新增
`agc_signing_preflight.py` 与 value-free
`agc_signing_inputs.json`：声明并严格校验 bundle
`com.ailearningos.app`、product `default`、signing config `release`、
三个仓库外材料路径变量（`.cer/.p7b/.p12`）与三个凭据变量；结构要求
唯一 release config、唯一 default product、正确绑定和 app bundle 匹配；
声明、build profile 与 app manifest 均要求 lstat 常规文件并拒绝
symlink/reparse point。CLI `--repo-root` 语义是 Git/仓库根，工具内部
固定读取 `apps/harmony/**`。
材料不读内容，凭据只查非空存在，JSON 无绝对路径/值/secret，退出码
`0/1/2` 区分结构成功、present-but-invalid/漂移与外部输入缺席。
fake-only 冒烟四 case 符合契约；当前 canonical checkout 的新 AGC
preflight 独立实测为 `failure` / exit 1（`signing_configs_empty` +
`product_binding_missing`），不是外部输入 blocker；既有 unsigned
preflight 仍为 `blocked_by_external_materials` / exit 0。验证：TDD
先红，聚焦 **36 passed**，完整 Harmony release 套件 **725 passed /
1 skipped**，
新 Python 文件 ruff 全规则与 `F,E9`、compileall、CLI 冒烟、
`git diff --check`、证据 JSON 泄露扫描与 staged 新增行 secret/本地
绝对路径/U+FFFD 扫描均通过。无 AGC 访问、无真实
材料/凭据、无签名 HAP、无设备操作；`production_ready=false` 不变。
证据：`docs/evidence/m14-194-agc-signing-preflight/README.md`。单
local commit，不 push、不开 PR。

**M14-194 production monitor 对齐 Web gateway basePath**：worktree
`aios-learning-os-worktrees/m14-194-production-monitor-basepath`，分支
`ops/m14-194-production-monitor-basepath`，基于 main `50bd66a`。修复
`production_monitor.py` 在 basePath 生产 Web 下误报 `endpoint-status
critical`：Web host 映射 3011 → canonical gateway 3012，新增仅含空串与
精确 `/aios` 的 `--web-base-path` 白名单（root `/`+`/login` 与 `/aios`+
`/aios/login`，非法值零回显 fail-closed），sidecar 来源保留当前 Web
basePath、仅替换语音端点；`monitoring_pipeline.py` 的固定 monitor argv
显式追加 `--web-base-path /aios`，plan/execute 报告记录 basePath，避免
计划任务继续走 root 默认。验证：monitor/pipeline/M14-27/tests-ops 聚焦
**557 passed**；ruff、compileall、`git diff --check`、新增行 secret 扫描
与 U+FFFD 扫描通过。本轮零真实 production execute、零 Docker/HTTP
mutation、零调度改动；`production_ready=false` 不变。证据：
`docs/evidence/m14-194-production-monitor-basepath/README.md`。单 local
commit，不 push、不开 PR，等待 supervisor 审查。

**M14-193 生产滚动与公开 basePath 验收证据（docs-only）**：worktree
`ai-learning-os-worktrees/docs-m14-193-production-rollout-evidence`，分支
`docs/evidence/m14-193-production-rollout-evidence`，原始 authoring 基于 main
`4993ffc`（PR #283 merge，包含 M14-194 monitor basePath 修复）；发布前
已与当前 main `a62ae76`（PR #284 merge）合并。运行时 build base
为 `50bd66a`；API/Web 镜像分别为
`aios/api:m14-193-production` / `aios/web:m14-193-production`，digest
`73dca646…a8dae` / `f1131e62…767f`，API 然后 Web 仅
`--no-build --no-deps` recreate，其他服务 untouched。preflight **5/5
pass**（SHA256 `C99CC6A2…A1CB`）；备份 **30 tables / 4 files**（manifest
SHA256 `381C4987…12EC`，env SHA256 `7A8561A6…BA09`）。local/public
端点全部 200，公共 edge **5/6**（唯一 api-cookie 为无 credentials file
的 fail-closed 边界），APK size/SHA256 复核为 `8029570` /
`1246C3EF…634d`。浏览器三 case 全 pass，0 unexpected error/failure/
overflow；mobile-home 恰 2 条预期匿名 401，口径为 Playwright mobile
emulation。监控闭环：root-route false-critical → API-only **26/0/0** →
PR #283 后 **34/0/0、monitoring_ready=true**。回滚锚为 API
`m14-124-production`、Web `m14-179-public-download-production`。验证：
docs 守卫 **2 passed**、`git diff --check` 通过、新增行 secret/本地绝对
路径/U+FFFD 扫描 **0 命中**。证据：docs/evidence/
m14-193-production-rollout-evidence/README.md。原始 authoring 为单
local docs commit，发布前已与当前 main `a62ae76` 合并；supervisor 审查
与 remote 发布（push/PR/合并）在其后进行。

**M14-191 Harmony 默认服务地址切换为公网 ndtool.cn**：worktree
`ai-learning-os-worktrees/m14-187-harmony-current-main-regression`，
分支 `harmony/m14-191-public-default-url`，基于 main `ff25550`
（`origin/main` rebase 后复验）。
`SettingsStore.DEFAULT_API_BASE_URL` 改为
`https://ndtool.cn/aios/`；本地/LAN URL 仍可在 Settings 覆盖并持久化。
新增源码契约测试覆盖默认值、初始输入/placeholder、URL policy、
DownloadPane 下载入口推导，并同步 backend smoke fixture。验证：
rebase 到 `origin/main` `ff25550` 后复验：新源码契约 **6 passed**、
新契约 + backend smoke **77 passed**、完整 Harmony release 套件
**689 passed / 1 skipped**、ruff/compileall 通过、clean release build 成功
（unsigned HAP size=235176、SHA256=
`ADB44A1CF8550784A7C8A9609A49FB0039A33D7D7C3854A74E7BB176FA7DC985`）。
真实模拟器（仅 `127.0.0.1:5555`）fresh install 首启显示公网默认且
`/health` ok、版本 0.1.0、匿名端点 401；Settings 与 DownloadPane
分别验证公网默认和 `/download` 推导；真实 UI 保存 loopback 后冷重启
仍恢复覆盖值；最终 uninstall 且全量 bundle 0 匹配。证据：
`docs/evidence/m14-191-harmony-public-default-url/README.md`。
HAP 仍 unsigned，不声明签名/AGC/生产分发就绪；`production_ready=false`
不变。单 local commit，不 push、不开 PR。

**M14-190 current-main 发布证据刷新（证据刷新切片）**：worktree
`ai-learning-os-worktrees/m14-188-web-warning-hygiene`，分支
`ops/m14-190-current-main-release-evidence`，基于 main `ffd74cf`（PR #279
merge；origin/main 直连核验）。动因：`8d52f00..ffd74cf` 13 commits 含
Phase 0、web 与 Harmony 工具/测试变更，非 docs-only；但 `services/api/app/`、
API requirements 与 alembic 区间零变更。ci-main：run **36655040106**
（run_number 696，push@main，5/5 success，五 job 精确匹配）raw 归档，
canonical SHA256 `cca4fe43…4a0a`。release-check：干净 `ffd74cf` 树上从零
venv/npm full 重跑，**all_green 10/10**，pytest **5631/36/1 warning in
323.37s**，migration `0027_audit_chain`，e2e 5 步 1192 ms，canonical SHA256
`13374e09…ba7e`。provider-smoke / long-soak / production-state 零重跑零
生产接触：provider 同哈希复用 `d589181e…a761`，原始输入目录缺失，以
M14-185 canonical + SHA256SUMS + indexed input verification log 追溯，不
声称本轮重读原始输入；long-soak `d939c652…56ec` 窗口早于生产切换；六个
production-state 源哈希 MATCH 后原样 staging。cockpit：
**cockpit_ready=true、blockers=[]、pass=9/missing=2、staged 10/10
IDENTICAL**，ci-main/release-check current；**readiness.release_ready=false
/ production_ready=false 不变**（human-only release-approval 缺席，turn-tls
optional 未 stage）。验证：聚焦九套件 **444 passed, 1 warning in 9.19s**、
evidence 脚本 ruff 全过、contract 断言 **95 checks** 全过、hygiene 扫描
0 命中、`git diff --check` 干净。证据：docs/evidence/
m14-190-current-main-release-evidence/README.md（唯一入库证据文件；
canonical gitignored，`SHA256SUMS` 全量索引）。零 production/Docker/
secrets/Harmony/Android/CC Switch/代理接触。单 local commit，不 push、
不开 PR；合并决策归 supervisor。
**M14-187 Harmony auth smoke 驱动器 locator 缺陷修复 + current-main 模拟器回归（Round 2）**：
worktree `ai-learning-os-worktrees/m14-187-harmony-current-main-regression`，
分支 `harmony/m14-187-current-main-regression`。修复
`tools/harmony_release/auth_smoke.py::find_url_input()`——旧「最长
URL 文本」启发式不查类型，被设置 Tab 中 DownloadPane 只读
`Text('服务地址: ${baseUrl}')` 抢占输入定位（attempt 1 settings_ui
5×mismatch）；改为严格 typed 定位（type==TextInput 且含 URL 优先，
空输入 fallback 树序第一个 TextInput，只读 Text 永不入选）。
backend_smoke.py 核查无同缺陷零改动；+4 回归单测（含 attempt 1
缺陷布局复现）。attempt 3 预执行失败如实归档（系统 python 缺
sqlalchemy，0 stage）；attempt 3b 以仓库规范 `.venv` 解释器真跑：
**12 stage = 11 ok + 恰 1 not_run（auth_off_local，auth_phase_skip）**，
failure/request/toolchain/warnings 全 0，cleanup/uninstall 完成，
settings_ui 一次通过。验证：聚焦 4/4、全量 683 passed/1 skipped
（+4 恰为新测试）、mock 契约 85/85、ruff 基线对照 221→220 零新增、
compileall 过；HAP 复用复核 size=235172、SHA256=4DA92E1F…7615AF4B。
清理：backend 停/端口释放/bundle 卸载闭环（bm dump -a 65 bundle
零 ailearningos 匹配）/Pura 90 在线保留。诚实边界：unsigned +
simulator + loopback，`production_ready=false` 不变。证据：
`docs/evidence/m14-187-harmony-current-main-regression/README.md`。

**M14-186 Phase 0 完成度与 go/no-go 决策门（只读本地工具切片）**：
worktree `ai-learning-os-worktrees/m14-186-phase0-decision-gate`，分支
`ops/m14-186-phase0-decision-gate`，基于 main `97e7fd1`（M14-185
docs-only 提交；remote main merge `e6b6023` 的祖先，同一 tree）。
交付 `tools/ops/public_edge_phase0_decision.py`：M14-181 Phase 0 的
收口判定工具——只读本地证据目录（`phase0-window-*.json` 窗报告；
聚合报告跳过、`.reserve` 忽略），零网络请求/零探针/零子进程，复用
M14-182 `parse_window_report` 域校验与 `monitoring_history.percentile`
（nearest-rank）单一事实源。完成度 = 恰 3 本地日期 × 每日 3 窗 ×
每窗 8 样本（每日 24、总计 72）且逐日 ≤24、总计 ≤72（不足 =
incomplete、超计划/越界 = violation，都绝不 go）；质量 = 零畸形/零
失败/零缺失 TTFB + 分布成型（成功 TTFB ≥24）。决策：`phase0_go` ⇔
完整零缺陷 ∧ 慢窗频率 ≥5%；`phase0_no_go_close` ⇔ 完整 ∧ 频率 <1%
∧ p95 ≤2500ms；其余（含 1%≤频率<5% 中间带——9 窗量化下经文件
不可达，纯函数 `decide()` 钉住）= `phase0_inconclusive` + 显式
reason codes；`phase1_sampling_authorized` 恒等于 go；**不设 p99 /
99.5% 成功率门**（键域恒不存在）。输出 = stdout 单个可解析 JSON
（schema/文件名/counts/metrics/thresholds/checks/decision/reasons/
honest boundaries），`--output` 走 M14-182 同款 O_EXCL 预约 + 原子
写；缺目录 = 可判定 inconclusive。验证：聚焦 **24 passed**（TDD 先
红后绿，全 fake：不完整/go/no-go/中间带/畸形/预算/重复窗/跨午夜窗/
碰撞/socket 拆除/确定性/卫生），全量 `tests/ops` **164 passed** 零回归，
ruff/compileall 干净，CLI 冒烟（gitignored fake 证据）exit 0 不授权，
`git diff --check` 干净，新增行 secret/本地路径/U+FFFD 扫描 0 命中。
**如实声明：实现收口时点 canonical 证据已含 supervisor 执行的真实
Phase 0 数据——6 窗 / 48 样本、恰两个本地日期（09-29 三窗 24 样本
0 慢；09-30 三窗 24 样本 6 慢、p95 5146.616ms；overall 48/72、
0 失败 0 缺失、p95 5044.404ms；最新聚合
phase0-aggregate-20260930-025412.json）——不完整（2 日期 <3 且
48/72），本工具必报 inconclusive、不授权 Phase 1（对 canonical
目录只读复核实测一致：另实测 6 慢样本集中于 1 慢窗、p50
309.668ms、max 5793.434ms）**；go 也只是 Phase 1 的必要条件
（supervisor 批准另需）。证据：docs/evidence/
m14-186-phase0-decision-gate/README.md。**零网络请求、零真实采样、
零生产/VPS/Nginx/frp/Docker/语音操作，零 secrets 接触**；
`production_ready=false` 不变。单 local commit，不 push、不开 PR；
合并决策归 supervisor。

**M14-185 current-main 发布证据刷新（证据刷新切片）**：worktree
`ai-learning-os-worktrees/m14-180-public-edge-stability-probe`，分支
`ops/m14-185-current-main-release-evidence`，基于 main `8d52f00`（PR
#275 merge = M14-184 工具合入；origin/main 直连核验 = 任务书要求基点）。
动因：M14-152 代码绑定门证据绑定 `7438227`，其后 101 commits（PR
#240–#275）含真实运行时代码与测试面 +6159 行（9 个新测试套件），
按契约真实重执行两门。ci-main：run **36570439902**（run_number 686，
push@main，5/5 success，五 job 契约精确匹配）raw 双查询归档 + 断言
驱动派生 `ci-main.json`（工具产物，不入库；1324 bytes `c309323e…`）。release-check：
从零环境（CPython 3.12.14 uv venv + npm ci 411 包）隔离 full 重跑
（前置 HEAD==8d52f00 tracked-clean 核验）**all_green 10/10**：pytest
**5631 passed / 36 skipped**（较 M14-152 5121/33 恰 +510/+3，净增
513 = 9 新文件 511 + 2 修改净增 2 精确对账）、migration `0027_audit_chain`
不变、voice local、license、e2e 5 步。provider-smoke（`d589181e…`
20260926T0106，龄约 3 天 14 小时如实披露，区间零 provider 执行三支柱：
app 树零变更 + 16 PR 无 provider 生命周期变更 + M14-179 web-only 重建
零接触）/long-soak（`d939c652…`）哈希锁定只读复用，零重跑零生产
接触。cockpit：**cockpit_ready=true、blockers=[]、pass=9/missing=2**、
ci-main/release-check 均 stale=current（embedded/flag）、staged 10/10
IDENTICAL、六源 6/6 完整哈希 MATCH；**release_ready=false /
production_ready=false 不变**（release-approval human-only 缺席，不
代拟）。验证：聚焦九套件 **444 passed**（恰同 M14-152）、ruff 基线
干净、契约断言 **38 项**全过、秘密扫描 26 文件 0 命中、git diff
--check 干净、新增行扫描 0 命中。证据：docs/evidence/
m14-185-current-main-release-evidence/README.md（唯一入库证据文件；
canonical gitignored，SHA256SUMS 索引 29 文件）。**零生产/VPS/Nginx/
frp/Docker/语音操作，零 secrets 接触**。单 local commit，不 push、
不开 PR；合并决策归 supervisor。

**M14-184 Phase 0 编排器探针子进程超时派生（缺陷修复切片）**：worktree
`ai-learning-os-worktrees/m14-180-public-edge-stability-probe`，分支
`ops/m14-184-phase0-subprocess-timeout`，基于 `7a7ef5b`（M14-182 单
提交，rebase 到 `aaf74b5` 之上后的精确基点）。supervisor 审查发现
M14-182 缺陷：RealProbeInvoker 外层 subprocess 超时固定 120s，而探针
合法最坏耗时 = curl --version（≤30s）+ samples×(timeout+10) +
(samples−1)×interval——默认窗 237s、interval=60 窗 650s 均超固定值，
合法慢窗会被误杀。修复 = 窗计划派生上界 `probe_subprocess_timeout_s
(plan)`（30 + samples×(timeout+10) + (samples−1)×interval + 30 工具
余量；SUBPROCESS_GRACE_S 引用探针实码；默认窗 267s、上限窗 680s），
TDD 先红后绿：两个聚焦回归测试（默认界/上限界，钉住 267.0/680.0 且
≥237/650）先对固定 120 失败再实现通过。聚焦 **39 passed**、全量
tests/ops **140 passed**；ruff/compileall 干净；docs 守卫（VERSION
未触碰 + 无未运行证据声明）、`git diff --check`、新增行 secret/本地
路径/U+FFFD 扫描 0 真实命中。文档：CHANGELOG/PROJECT_STATUS M14-184
条目、tools/ops/README M14-182 章节新增外层超时要点 + H1 枚举、
M14-182 evidence README 契约表新增"外层子进程超时"行。**零网络请求、
零真实采样、零生产操作**；回滚 = 还原本 commit。PR 创建即止；合并
决策归 supervisor 审查（supervisor 审查与 remote 发布在其后进行）。

**M14-182 公网边缘 Phase 0 基线采样编排器（ops 工具切片）**：worktree
`ai-learning-os-worktrees/m14-180-public-edge-stability-probe`，分支
`ops/m14-182-public-edge-phase0-baseline`，基于 `aaf74b5`（M14-183
docs-only 提交，rebase 后精确基点；原始开发基点 main `7b1e683` =
PR #272 merge）。新增
`tools/ops/public_edge_phase0_baseline.py`：M14-181 Phase 0 的执行
工具——plan（默认零请求）/ execute（`--execute` + 逐字符精确短语
`EXECUTE PUBLIC EDGE PHASE0 WINDOW`）/ aggregate（只读描述性统计）
三模式；单窗有界（manifest 样本 ≤8、interval ≥1s、timeout ≤15s、恒
HTTP/1.1、零重试、无 APK、无 ssl-no-revoke）；预算门总 ≤72 且同本地
日期 ≤24（直连+代理合计），历史窗报告逐字段域校验（bool/NaN/±inf
畸形拒绝零探针调用）；缺目录双语义（plan/execute=空历史起点，
aggregate 拒绝）；输出碰撞保护（O_EXCL 独占 `.reserve` 预约，失败
保留同路径不可复用，成功释放）；聚合口径 nearest-rank（单一事实源 =
monitoring_history），慢窗 = TTFB>2500ms，overall + 模式/日期分组，
**不设 p99/99.5% 成功率门**。测试 `tests/ops/`
test_public_edge_phase0_baseline.py **37 项**（fake ProbeInvoker 零
网络），全量 `tests/ops` **138 passed**；ruff/compileall 干净；
tools/ops/README 新章节；evidence README 含真实运行后的落档模板
（原始报告永不入库，仅摘要与预算消耗回填）。**零真实采样、零网络
请求、零生产操作**；supervisor 反馈七项修正（缺目录语义/预约保护/
数值域/help 测试/递归无门键/文档四件套/全套验证）全部落地。边界：
真实 transport 未在本切片验证（M14-180 落档为参照）；无调度（节奏
人工保证）；窗报告写出失败的窗保留预约、人工核查、如实入档；本地
日期按本机时区归账。回滚 = 还原本 commit。证据：
`docs/evidence/m14-182-public-edge-phase0-baseline/README.md`（唯一
入库证据文件）。PR 创建即止；合并决策归 supervisor 审查
（supervisor 审查与 remote 发布在其后进行）。

**M14-183 Harmony current-main 回归证据收口（docs-only 切片）**：worktree
`ai-learning-os-worktrees/m14-180-harmony-current-main-regression`，分支
`harmony/m14-183-current-main-regression-evidence`，基于 main `7b1e683`
（PR #272 merge，精确基点）。原始执行基点 `3844162`（PR #270 merge，
该 worktree 初始 HEAD）；两基点间 diff 仅 `tools/ops/`、`tests/ops/`、
CI 工作流与 docs——零 Harmony 应用/工具代码变更，但本切片**不声称**
在当前头部做过任何运行时重跑。已执行时点证据（引用 gitignored
`.verify/m14-180-harmony-current-main-regression/`（本机证据，不入库） 工件）：release 构建
exit 0，unsigned HAP 235,172 字节，SHA256
`EC058A607726A8EBC83A48167E2B73AB59D3F6A7348F9857AE8D9F6743BA23B1`；
聚焦 release 测试 679 passed / 1 skipped；mock 契约 85/85；公共只读
preflight 6/6（health/auth_status/version 200，privacy/ops_snapshot/
audit 401）；install gate 受控失败（fail-closed，如设计）：恰一个
`install_output_error`，detail `{signature: "no signature file"}`，
`verified_installed=null`、`mutation_performed=false`、cleanup
`not_required`；装后运行时/UI 证据保持 not_run，不作任何已验证设备
回归声明；签名 debug identity 或 AGC 发布材料缺失仍是硬阻塞。本切片
零重跑、零设备操作、零网络请求、零生产触碰；验证 = 两 docs 守卫
（version sync + R1 措辞 sweep）、`git diff --check`、新增行 secret/
本地路径/U+FFFD 扫描 0 真实命中（仅自指性关键词命中）。证据：
`docs/evidence/m14-183-harmony-current-main-regression/README.md`（唯一
入库文件）。supervisor 审查与 remote 发布（push/PR/合并）在其后进行。

**M14-181 公网边缘优化设计（design-only 切片）**：worktree
`ai-learning-os-worktrees/m14-180-public-edge-stability-probe`，分支
`ops/m14-181-public-edge-optimization-design`，基于 main `7bc9334`
（PR #271 merge = M14-180 探针合入，精确基点）。纯设计/决策文档：
`docs/evidence/m14-181-public-edge-optimization-design/README.md` 把
M14-180 观测转化为优化决策框架——事实（F1-F9）与假设（H1-H5）严格
分离；六选项比较（基线采样 / VPS 参照采样 / Cloudflare·CDN / Nginx
TLS·session·keepalive / 静态资产缓存 / DNS·边缘路径）；四阶段计划
（Phase 0 基线 → Phase 1 VPS 归因（采样在 Phase 0 go 后启动，只读
配置/事实收集可提前）→ Phase 2 Nginx 调优（首个配置变更阶段）→
Phase 3 结构性备选）配 go/no-go 门、分阶段请求预算（Phase 0 总 ≤72
且每日 ≤24 manifest 请求（直连+代理合计）；后续单轮 A/B/配置验证
每轮 ≤40；APK ≤2/阶段独立路径与 60s 独立超时）、SLO 提案阈值与
统计口径（Phase 0 明确**描述性**：p50/p95、max、失败计数、慢窗口
频率；p99 ≤2.5s 与成功率 ≥99.5% 仅为未来稳态 SLO 提案，门禁化
需统计充分样本或生产遥测，提案值归 supervisor 批准）、回滚触发器
与证据工件；生产变更前置证明六条 + 确切配置面清单
（VPS 宿主 server 块=仓库外 supervisor 面、边缘 location 片段=仓库内
模板、DNS/CDN=独立立项）；VPS 本地终结采样精确模式 =
`curl --resolve ndtool.cn:443:127.0.0.1 https://ndtool.cn/...`
（保留 SNI 与证书验证，绝不 `-k`）与 `openssl s_time -servername`。**零生产操作、零新增公网请求、无代码
变更**——manifest `no-store` 与 APK `max-age=3600` 维持有意契约，
缓存调优列为低优先级产品选项。边界：样本量极小（≤9 直连样本、单日
时点），SLO 阈值是提案不是结论；H1（公网入站路径）与 H2（VPS 处理
面）归因全部未证明，归 Phase 0/1 检验；Phase 1 起的一切 VPS/配置
操作归 supervisor 执行；HTTP/2 维度本机不可验证。回滚 = 还原本
commit。证据：`docs/evidence/m14-181-public-edge-optimization-design/
README.md`（唯一入库文件）。PR 创建即止；合并决策归 supervisor 审查
（supervisor 审查与 remote 发布在其后进行）。

**M14-180 公网边缘稳定性探针（只读诊断工具切片）**：worktree
`ai-learning-os-worktrees/m14-180-public-edge-stability-probe`，分支
`ops/m14-180-public-edge-stability-probe`，基于 main `3844162`
（PR #270 merge = M14-179 生产滚动证据合入，精确基点）。新增
`tools/ops/public_edge_stability_probe.py`：curl 子进程传输的只读
公开静态资产采样探针——每样本记录状态/实际 HTTP 版本/**相减派生的
DNS/TCP/TLS/握手后等待阶段时长（curl 累计计时绝不冒充阶段值，乱序
fail-closed）**/累计 elapsed 与 TTFB/字节数/SHA256/Content-Type/
失败类别/探针模式；零重试、样本/间隔/超时三重有界、大资产（APK）
至多下载一次、**非零退出部分传输字节记账（size/sha/body_complete，
失败类别仍以传输错误为准）**、URL 与代理入口 fail-closed 校验、
HTTP 版本能力门（本机 curl 无 HTTP2 特性时 h2 请求采样前 exit 2，
不产生 curl-exit-2 假样本）、curl 版本行不可识别 fail-closed（exit 2
零请求）、`--ssl-no-revoke` 显式 Schannel 诊断模式（默认关、逐样本
记录、只诊断不验收）、报告白名单脱敏原子写。测试 `tests/ops/`
（fake subprocess，零外部网络）**96 passed**；ruff / compileall /
CLI help 干净；`.github/workflows/ci.yml` release-tools job 纳入
本工具（compileall + pytest tests/ops，CI 门禁）。真实时点探测
（2026-09-29，公网边缘总请求 15 次，原始报告在 gitignored
`.verify/m14-180-public-edge-stability-probe/`）（本机证据，不入库）：直连 manifest
9 样本 + 代理 5 样本全部 **200/HTTP1.1/1392B/SHA256 与发布值一致/
application/json**；**核心发现（派生阶段口径）**：run2 直连 TTFB
5.1-10.2s 分解为 **TLS 握手段 2.36-6.16s + 握手后等待段 2.55-4.83s**，
DNS/TCP 正常、同 IP 同 sha——M14-179 记录的"水合超 5s"被量化为
瞬态现象且不止 TLS 一段；代理路径本次零失败（全程 HTTP/1.1，不具
备复现 HTTP/2 瞬态错误的传输条件）；APK 单次校验下载 15s 超时（记
timeout 未重试，checksum 未闭环，引用 M14-179 已落档复核值）。
supervisor review 修正：初版把累计 time_appconnect 误标 TLS 段，
工具改派生后既有报告原始累计值原地重算（零新公网请求）。边界：
时点证据；HTTP/2 真实采样因本机两套 curl 构建均无 HTTP2 特性缺失；
TLS/等待段慢未定根因；`--ssl-no-revoke` 真实诊断效果未验证；run1
APK 部分 body 字节数未被 v1 工具记录（如实保留，不回填）。
回滚 = 还原本 commit。证据：
`docs/evidence/m14-180-public-edge-stability-probe/README.md`（唯一
入库证据文件）。PR 创建即止；合并决策归 supervisor 审查
（supervisor 审查与 remote 发布在其后进行）。

**M14-179 公开 /download 页生产滚动与公共浏览器验收证据（docs-only
切片）**：worktree
`ai-learning-os-worktrees/m14-179-production-rollout-evidence`，分支
`ops/m14-179-production-rollout-evidence`，基于 main `6fdb1f0`
（PR #269 merge = M14-179 噪音修复合入，精确基点；PR CI run
`36511364099` 与 merge 后 main CI run `36511744231` 均 **5/5
passed**）。supervisor 生产滚动与验收事实（本切片只落档）：新镜像
`aios/web:m14-179-public-download-production`（digest
`sha256:9650fa57…baaa5`），Web-only recreate 成功于
`2026-09-29T02:35:40Z`，容器 `e55de8fcb409…` `running|healthy`；API
保持 `aios/api:m14-124-production` 未 recreate，DB/Redis/MinIO/LiveKit/
SearXNG/frp/voice/proxy/gateway 全部未重启；变更前做 env 备份
（`infra/env.production-recovery.before-m14-179`，不入库）且仅改
`AIOS_WEB_IMAGE_TAG`；回滚锚 `aios/web:m14-164-public-pwa-production`。
公共验收（直连 Chrome `--no-proxy-server` 全新配置文件；桌面 1366×768
`PRODUCTION_DESKTOP_RUN6` + 移动仿真 390×844 `PRODUCTION_MOBILE_RUN3`，
两视口一致）：本地与公网入口/下载页/basePath favicon/manifest 全
**200**，根 `/favicon.ico` 与 `/android/not-exist.apk` **404**（预期）；
manifest 请求恰 1、匿名 auth/me **0**、宿主根 favicon **0**（两处
噪音源消除）、Android 卡 **available** 且恰一个下载链接
`/android/ai-learning-os-0.1.0-release-signed.apk`、console/page/资源
错误全 0、无横向溢出、截图非空白——**M14-178「生产 Web 包滞后」
blocker 闭环**；生产验收时**全新下载公网 manifest/APK 并重算**：
manifest 1392 bytes / SHA256 `1e2ebb33…`、APK 8029570 bytes /
SHA256 `1246c3ef…`，与 M14-177 发布值逐字段一致（独立下载复核
闭环，非引用旧值）。诚实边界：
两次更早系统代理本地探针有瞬态 HTTP/2/MIME 资源错误未采纳（最终证据
均直连）；manifest 水合可超 5 秒，最终探针等 Android 卡 available 后
采数；浏览器仿真验收，**非 Android/Harmony 真机安装冒烟**；时点证据。
回滚 = 还原本 commit。证据：
`docs/evidence/m14-179-production-rollout-evidence/README.md`（唯一
入库证据文件；原始工件在 gitignored `.verify/m14-179-public-download-noise/`）（本机证据，不入库）。
PR 创建即止；合并决策归 supervisor 审查（supervisor 审查与 remote
发布在其后进行）。

**M14-179 公开 /download 页浏览器噪音源消除（fix 切片）**：worktree
`ai-learning-os-worktrees/m14-179-public-download-noise`，分支
`fix/m14-179-public-download-noise`，基于 main `b8bba43`（PR #268
merge = M14-178 验收证据合入，精确基点）。移除 M14-178 识别的两处
公开页噪音：① `pwa.ts` 新增 `FAVICON_ICON` basePath 契约（复用
any-192 资产，源码零 `/aios` 硬编码），root metadata `icons.icon`
注入，消除浏览器对宿主根 `/favicon.ico` 的 404 回退；② 新增
`lib/public-routes.ts` `isPublicRoute`（usePathname 不含 basePath，
精确匹配 `/download`），AppShell 仅公开路由跳过匿名 auth 探测，
其余路由认证行为零变化；`download-manifest.ts` / `download-panel.tsx`
未动（Android manifest 行为不变）。验证：vitest **10 文件 / 123
测试全过**（基线 116 +7）；typecheck 干净；lint 0 errors / 14
warnings 与基线一致（零新增）；生产 basePath 构建产物 `download.html`（工具产物，不入库）
实测 favicon link `/aios/icons/icon-192.png`（root 构建
`/icons/icon-192.png`）、零 favicon.ico 回退引用；`git diff --check`
干净，新增行 secret/本地路径/IP/U+FFFD 扫描零命中。边界：未部署、
未重建镜像、未做浏览器重新验收（归 supervisor/Codex，重建后重跑
M14-178 §1/§4 断言）；「零 auth/me 调用」为源码/单元/构建产物级
验证，非真浏览器时点证据。回滚 = 还原本 commit。PR 创建即止；
合并决策归 supervisor 审查（supervisor 审查与 remote 发布在其后
进行）。

**M14-178 /download 公共下载页真浏览器验收证据（verification/docs-only
切片）**：worktree
`ai-learning-os-worktrees/m14-178-download-browser-evidence`，分支
`ops/m14-178-download-browser-evidence`，基于 main `a33efb7`
（PR #267 merge = M14-177 证据收口合入，精确基点）。Playwright MCP
真实桌面 Chromium 双视口（1366×768 / 390×844）验收
`https://ndtool.cn/aios/download`：文档 **200**；三卡齐备（PWA
「可用」+安装引导；Harmony「待发布」零链接）；两视口无横向溢出、
卡片包围盒零重叠；console/网络错误全部已识别（宿主根 favicon 404、
匿名 auth/me 401），零未解决；页面内 fetch 复核边缘 manifest
**200** no-store、唯一 signed 条目 size 8029570 / sha256
`1246c3ef…` 与 M14-177 发布值一致；双视口截图经真实视觉模型复核
非空白（原始工件在 gitignored `.verify/`）。**核心发现（blocker）**：
生产 **Web 镜像构建早于 M14-174**——页面自发 manifest 请求为 0、
17 个已加载 chunk 零个含 download-manifest 接线、Android 卡恒
「待发布」零链接；边缘侧（M14-176/177）完全正确；修复 = 重建并滚动
家机 Web 镜像（超出本切片禁令，移交 supervisor/Codex），修复前不
宣称 Android 渠道公开可下载。未做：APK 下载/哈希重算、Android 真机
冒烟（adb 仍空）、Harmony（AGC 材料未落地）。回滚 = 还原本
commit。证据：
`docs/evidence/m14-178-download-browser-evidence/README.md`（唯一
入库证据文件）。PR 创建即止；合并决策归 supervisor 审查
（supervisor 审查与 remote 发布在其后进行）。

**M14-177 Android 下载边缘生产部署证据收口（docs-only 切片）**：
worktree `ai-learning-os-worktrees/m14-174-android-release-channel`
（复用），分支 `ops/m14-177-android-download-edge-evidence`，基于
main `eda6659`（PR #266 merge = M14-176 下载边缘路由合入，精确
基点；PR checks 与 merge-post main CI 均 **5/5 SUCCESS**）。Codex
生产部署事实（本切片只落档）：nginx 配置 SHA256
`3788358b…49ec5`、变更前回滚备份 SHA256 `21d593cc…a660`；
`nginx -t` 通过、reload 后服务 active。已发布
（/var/www/aios-downloads/）：manifest SHA256 `1e2ebb33…f3b5`、
APK `ai-learning-os-0.1.0-release-signed.apk` SHA256
`1246c3ef…634d`（8,029,570 bytes）。外网验证（ndtool.cn 时点）：
manifest **200** application/json + no-store；APK **200**
application/vnd.android.package-archive + public,max-age=3600；
公网下载哈希复核一致；`/android/notes.txt`、`/android/foo.apk.txt`、
`/android/foo.html`、`/android/`、`/android/nope.apk` 全部 **404**
（R1 门禁）；`/aios`、`/aios/health`、`/aios/download` 全部
**200**；公网 APK apksigner 复核 **v2/v3 均 true**、证书 SHA256
`b583ed9e…e9bf`。未关闭（诚实边界）：`adb devices` 为空 →
**Android 真机安装冒烟未执行**；Harmony 公开分发仍被 AGC 发布
材料阻塞；外网检查为时点证据。回滚 = 还原本 commit。证据：
`docs/evidence/m14-177-android-download-edge-evidence/README.md`
（唯一入库证据文件）。PR 创建即止；合并决策归 supervisor 审查
（supervisor 审查与 remote 发布在其后进行）。

**M14-172 Harmony install-gate 回归证据收口（docs-only 切片）**：
worktree `ai-learning-os-worktrees/m14-172-harmony-install-gate-evidence`，
分支 `m14-172-harmony-install-gate-evidence`，基于 main `ea1f1cdd`
（PR #259 merge，精确基点）。PR 链：PR **#259** state MERGED
（title "Harden Harmony smoke install and foreground gates"，
feature head `ea9e2ef`，含 f424e7a/cb7ab5e/ea9e2ef 三提交），
merge-post main CI **5/5 SUCCESS**（Android/API/Web/Docker/
Release tools）。代码事实（引用）：`backend_smoke.py` install 输出
fail-closed 解析（rc 0 一律不可信，未签名 `no signature file`
命中 `install_output_error`）、post-install `bm dump` 存在性证明、
纯前台守卫 `foreground_guard.py` + 配套测试。回归事实（supervisor
在 M14-170B 分支 `verify/m14-170b-install-gate-regression`、
**精确基于 merge commit `ea1f1cd`** 执行，本切片只落档）：目标
`127.0.0.1:15566` 运行前后在线；未签名 HAP **220,008 bytes**、
SHA256 `402464CA37D2F697F9C043B5A6ACF863D2DCAAB4A016BAE0D197B8ADE59BA59F`；
公共 API base `https://ndtool.cn/aios/`，host preflight **6/6
matched**（health/auth_status/version 200，privacy/ops_snapshot/
audit 401）；受控失败验收——真实退出码 **1**、`status=failure`、
failures 恰好一个 `install_output_error` detail
`{signature: "no signature file"}`、`mutation_performed=false`、
`verified_installed=null`、cleanup `not_required`、start/settings_ui/
home_view/background/uninstall 全部 not_run、无
`settings_tab_not_found` 警告；post-run `bm dump` 报 bundle 缺失
（与拦截结论互证），tracked files 运行后 clean。交付：
`docs/evidence/m14-170-harmony-install-gate/README.md`（唯一入库
证据文件）+ 三本台账状态回填。验证：版本/措辞守卫（versioning
sync、R1 wording sweep，零网络）通过；`git diff --check` 干净；
新增行 secret/本地绝对路径/U+FFFD 扫描 **0 命中**（http(s) URL
中 `s:/` 形态为已知误报，排除后 0 真实命中）。诚实边界：
**docs-only 证据收口——零代码/模板/测试/compose/env/infra/远端
变更，零生产/设备操作，零 secret 读写**；本次只验证 smoke 门禁
本身，**不创建 AGC 签名材料、不产出签名 HAP、不声称 Harmony
生产分发就绪**（签名 HAP 分发仍开放）；单次受控失败回归为时点
证据。回滚 = 还原本 commit。PR 创建即止；合并决策归 supervisor
审查（supervisor 审查与 remote 发布在其后进行）。M14-167 证据
回填切片移为次席。

**M14-167 生产重启自愈证据回填（docs-only 切片）**：
worktree `ai-learning-os-worktrees/m14-167-reboot-selfheal-evidence`，
分支 `m14-167-reboot-selfheal-evidence`，基于 main `9bbda837`
（PR #256 merge = M14-166 证据收口合入，精确基点）。背景：
M14-166 留下最大开放项「reboot 自愈尚未验证」；2026-09-28
04:14 本地时间 supervisor 受控重启本机生产栈后全链自愈成立
——本切片只落档 supervisor 已验证事实。事实：①LastBootUpTime
`2026-09-28 04:14:10`；②恢复任务 `AIOS-Production-Recovery`
BootTrigger 自动触发，LastRunTime `04:14:27`、LastTaskResult
`0`；③恢复日志 `artifacts/recovery/recovery-20260928-041625.log`：
镜像 pin **9/9**、`compose up -d --no-build` 幂等、**6/6**
profile 服务 healthy、清理 stale voice manifest 并受控启动
FunASR/CosyVoice、结果 OK（原文 gitignored 不入库）；④重启后
compose `aios-m14-03-production-rehearsal` **7 服务 healthy**
（api/web/livekit/minio/postgres/redis/searxng），
`127.0.0.1:8010/health` 与 `8011/health` 均 200；⑤边缘自愈：
`AIOS-Edge-FRPC` LastRunTime `04:14:55`、State `Running`、
LastTaskResult `267009`（`0x41301` 任务正在运行——长驻任务
预期状态码，非失败），frpc PID `17324`（CreationDate
`04:14:55`）全机**恰好 1 实例**且由计划任务持有，controller
status `installed`——对照 M14-166 关闭条件三项全满足，reboot
自愈验证**本项关闭**；⑥公网回归 4 项全 200（`/aios/download`
20488 bytes、`/aios/manifest.webmanifest` 669 bytes、
`/aios/sw.js` 7284 bytes、`/aios/health` 46 bytes，与 M14-166
逐一一致无漂移）。交付：
`docs/evidence/m14-167-reboot-selfheal/README.md`（唯一入库
证据文件）+ 三本台账状态回填。验证：版本/措辞守卫（versioning
sync、R1 wording sweep，零网络）通过；`git diff --check` 干净；
新增行秘密/本地绝对路径/U+FFFD 扫描 **0 命中**。诚实边界：
**docs-only 证据回填——零生产变更、零 secret 读写，不重启/
启动/停止任何生产服务**；reboot 自愈为单次受控重启实证非
持续保证；公网/健康检查为时点证据；**production_ready=false
不变**——真实 4G/5G 清单、TURN/TLS+真实语音 E2E、Android
签名 APK、Harmony AGC 签名 HAP、持续监控告警、长 soak 仍
开放。回滚 = 还原本 commit。PR 创建即止；合并决策归 supervisor
审查（supervisor 审查与 remote 发布在其后进行）。M14-166
证据收口切片移为次席。

**M14-166 公共 PWA + FRPC WSS 生产证据收口（docs-only 切片）**：
worktree `.claude/worktrees/m14-166-public-edge-evidence`（本机证据，不入库），分支
`m14-166-public-edge-evidence`，基于 main `978efec`（PR #255
merge = M14-165 合入，精确基点）。PR/CI 链：M14-164（PR #254
MERGED，final head `586dd629`，merge `f71796cf`，5/5 SUCCESS）
与 M14-165（PR #255 MERGED，final head `eded4964`，merge
`978efec`，5/5 SUCCESS；merge-post main CI run `36345231051`
SUCCESS）。事实（supervisor 复核，本切片只落档）：①M14-165
控制器 direct/WSS 双窄 preflight 模式与 fail-closed 边界、token
只查元数据、R2 GBK/UTF-16 解码修复、R3 Windows 分支 pin（本地
聚焦 59 passed + Ruff + py_compile）；②生产 preflight：mode
`wss`、server `ndtool.cn`、proxies `aios-public-web`/
`aios-public-api`、token 元数据 present、输出无 secret；③计划
任务 `AIOS-Edge-FRPC`：installed、Ready/Enabled、BootTrigger
短延迟、S4U、least privilege、Command/Arguments 指向
`<仓库盘>\.aios-public-edge\`、marker
`urn:aios:m14-155:edge-frpc-controller`、LastRunTime
`1999/11/30`+LastTaskResult `267011`（boot 触发且未重启，任务
尚未运行——预期状态）；④既有 frpc 进程 PID `31256` 未被重启
（启动 `2026-09-27 22:45:02` 本地时间）；⑤公网回归 4 项全 200
（`/aios/download` 20488 bytes、`/aios/manifest.webmanifest`
669 bytes、`/aios/sw.js` 7284 bytes、`/aios/health` 46 bytes）
——前三项即 M14-164 PWA 入口公网实证。交付：
`docs/evidence/m14-166-public-edge-persistence/README.md`（唯一
入库证据文件）+ 三本台账状态回填。验证：controller 套件
**59 passed**（canonical venv）+ 版本/措辞守卫（versioning
sync、R1 wording sweep，零网络）通过；`git diff --check` 干净；
新增行秘密/本地绝对路径/U+FFFD 扫描 **0 命中**。诚实边界：
**docs-only 证据收口——零生产变更、零 secret 读写，不启动/停止
任何生产服务**；**reboot 自愈尚未验证**（受控重启后恰好一个
控制器持有 frpc 实例启动且公网恢复才关闭该项）；公网检查为
时点证据非持续保证；真实 4G/5G 清单、TURN/TLS+真实语音 E2E、
Android 签名 APK、Harmony AGC 签名 HAP、持续监控告警、长 soak
仍开放。回滚 = 还原本 commit。M14-163 证据回填切片移为次席。

**M14-163 公共边缘安全头生产激活证据回填（docs-only 切片）**：
worktree `m14-163-production-evidence`，分支
`m14-163-production-evidence`，基于 main `e2a916a7`（PR #252
merge = M14-163 契约切片合入，精确基点；PR #252 CI 5/5 绿）。
事实：supervisor（Codex）已于 2026-09-27 按 runbook §9 预告路径
真实执行生产激活并验收通过——①远端
`/etc/nginx/aios-base-path.locations.conf` 部署 canonical 模板
（SHA256 `21d593cc…a660`），`nginx -t` + reload + 服务 active，
回滚备份 `/etc/nginx/aios-backups/m14-163/…before-m14-163`
（SHA256 `359ac232…44f9`）；②生产 API 镜像保持
`aios/api:m14-124-production` 不变、healthy，非敏感 env 键
`AIOS_CORS_ORIGINS`/`AIOS_AUTH_COOKIE_SAMESITE`/
`AIOS_AUTH_COOKIE_SECURE` 生效（当前 env SHA256 `96fef7b1…0278`，
变更前备份 SHA256 `02f5fc2d…9c5` 与 M14-160 §3 一致，secret
值不回显）；③公网复测 `/aios` 200、`/aios/` 301、
`/aios/health` 200 三安全头全在，既有 `/`、`/health` 200 不受
影响，边缘零 CORS；④正式 preflight 终版（`<仓库盘>/.verify/
m14-163-public-edge-hardening/public-edge-preflight.after-m14-163-final.json`，
2026-09-27T12:49:21+00:00）自动检查 **6/6 pass**，`exit 3` 仅因
人工 mobile checklist pending；⑤一次性验收账号已从生产
PostgreSQL 删除（DELETE 1、复查 count=0），仓库外凭据文件清空
（长度 0）。交付：`docs/evidence/m14-163-production-edge-hardening/README.md`
（唯一入库证据文件）+ 三本台账状态回填。验证：聚焦文档契约
测试（nginx base_path/edge templates/versioning 措辞与版本守卫
四套件，零网络）**全过**；`git diff --check` 干净；新增行
秘密/本地绝对路径扫描 0 命中。诚实边界：**docs-only 证据回填
——零代码/模板/测试/env/远端变更，零 secret 读写，不启动/停止
任何生产服务**；人工 mobile checklist 仍 pending，不写
production ready（生产已执行、自动验收通过、人工清单 pending
口径）；生产纪律（compose 显式
`-p aios-m14-03-production-rehearsal`；Nginx 失败用备份回滚）
落档证据 §7。回滚 = 还原本 commit。M14-163 模板/docs/tests
契约切片移为次席。

**M14-163 公共边缘安全响应头 + CORS allowlist 契约（模板/docs/tests
切片）**：worktree `m14-163-public-edge-hardening`，分支
`m14-163-public-edge-hardening`，基于 main `63eb15a`（PR #251 merge =
M14-162 合入，精确基点）。问题（Codex 用 M14-162 preflight 实测
`https://ndtool.cn/aios`）：① app-https FAIL——`/aios` 响应缺
HSTS/X-Content-Type-Options/Referrer-Policy（上游 Next 未发、边缘
未加）；② api-cors FAIL——预检缺 Access-Control-Allow-Origin
（API CORS 中间件已回 Allow-Methods/Credentials），根因是公共
origin 未列入家机 `AIOS_CORS_ORIGINS` allowlist。交付：边缘模板
五个公共浏览器面 location（`= /aios`、`= /aios/`、`= /aios/health`、
`^~ /aios/api/`、`^~ /aios/`）各显式 `add_header ... always` 恒定
三头（HSTS `max-age=31536000` ≥ preflight 门槛 15552000、
X-Content-Type-Options nosniff、Referrer-Policy
strict-origin-when-cross-origin；按 nginx add_header 继承规则逐
location 显式——location 内任一 add_header 即令 server 级失效，
不依赖宿主；always 覆盖 301/4xx）；frp 隧道入口不加；不引入
CSP/框架策略头（不放宽不收紧）；**边缘零 CORS**（无任何
Access-Control-*）。runbook §3E 新增安全头契约段、§8 新增公共拓扑
CORS allowlist 定版（`AIOS_CORS_ORIGINS` 显式包含
`https://ndtool.cn`，值为无 path 应用源 origin，运行时 env 重启
生效；边缘只透传绝不代答）+ Cookie 验收凭据纪律（受控
credentials file 仓库外、真实凭据绝不入库）、§9 新增检查通过前置
条件段。测试 **+5 项全零网络**（五 location 三头+覆盖完整性、frp
无 add_header、零 CORS+无 CSP 头逐行扫描、add_header 必带 always、
runbook 关键句契约）。验证：nginx 套件 **23 passed** + 八套件合跑
**606 passed + 3 skipped**；ruff（默认 + F,E9）全绿；py_compile
通过；`git diff --check` 干净；新增行秘密/本地绝对路径扫描
0 命中。诚实边界：**模板/docs/tests 对齐——零生产变更、零凭据
读写**；生产生效待 Codex 执行（边缘 reload + 家机 env 落地
allowlist 并重启 API + 复跑正式 preflight）；回滚 = 还原本
commit。M14-162 移为次席。

**M14-162 preflight 证书 DN 嵌套 tuple 格式化崩溃修复（工具/tests
切片）**：worktree `m14-162-tls-cert-dn-format`，分支
`m14-162-tls-cert-dn-format`，基于 main `630c228`（PR #250 merge =
M14-161 合入，精确基点）。问题（Codex 实测）：新版 preflight 对
`https://ndtool.cn/aios` 跑正式验收时 `tls_probe` 崩溃——
`ssl.getpeercert()` 的 subject/issuer 是三层嵌套 tuple（DN（RDN
集合）→ RDN → (key, value)），旧 `"=".join(part)` 对中层 RDN
（元素为二元组非 str）直接 TypeError（实测 subject =
`((("commonName", "ndtool.cn"),),)`；issuer 三 RDN 含撇号值
`Let's Encrypt`）。交付：新增纯展示助手 `_format_cert_dn`（RDN
集合 → RDN → key/value：单属性 `key=value`、RDN 间 `, `、多属性
RDN 内部 `+`（RFC 4514）、空/缺失 → 空串、非二元组条目防御性
跳过——展示函数任何证书形状都不抛错）；`tls_probe` 与
`turn_tls_probe`（同款 bug）两处替换；**TLS 验证与 fail-closed
语义零变更**（默认上下文/证书判定/FAIL 路径不动）。测试
**+4 项全零网络**：真实嵌套形状格式化、多属性/空/None/畸形条目、
旧实现 TypeError 回归锚（重现崩溃证明真实崩溃面）、tls_probe
端到端打桩（monkeypatch socket/ssl，真实嵌套证书 → 可读
subject/issuer + remain_days，零真实凭据）。验证：preflight 套件
**109 passed** + 邻域 edge/template 套件合跑全绿；ruff（默认 +
F,E9）全绿；py_compile 通过；`git diff --check` 干净；新增行
秘密/本地绝对路径扫描 0 命中。诚实边界：**工具 bug 修复——零生产
变更、零凭据读取**；`https://ndtool.cn/aios` 正式 preflight 重跑
仍待 Codex 执行；回滚 = 还原本 commit。M14-161 移为次席。

**M14-161 公网 preflight 受控 base path 支持 + `/aios/health` 精确路由
（工具/模板/docs/tests 切片）**：worktree
`m14-161-preflight-base-path`，分支 `m14-161-preflight-base-path`，
基于 main `6d0f24f`（PR #249 merge = M14-160 证据收口合入，精确
基点；R2 落档的 basePath preflight 阻塞由本切片解除）。问题：
对 M14-159/M14-160 同源路径制公共拓扑做正式 preflight 时
`--app-url https://ndtool.cn/aios --api-url https://ndtool.cn/aios/api`
在检查前即失败（工具 origin-only），且工具探测 `<api-origin>/health`
而公共拓扑只转发 `/aios/api/...`——canonical 公共健康端点缺位。
交付：preflight 端点解析升级 **origin + 受控 base path**（白名单仅
无 path/`/`/精确 `/aios`；尾斜杠、深路径、dot segments、编码斜杠/
反斜杠、双斜杠、任意前缀一律入口拒绝且不回显原文；canonical 重构
url=origin+base）+ `Endpoint.base_path`（默认空，根 origin 行为逐字
不变）+ `origin` 永不含 base（CORS 语义）+ 探测契约（app base 探测
精确 canonical `/aios`；api base 探测 `/aios/health`、登录
`/aios/api/v1/auth/login`；CORS Origin 恒为 endpoint origin）；边缘
模板新增 `location = /aios/health` 精确路由（proxy_pass URI `/health`
→ frps API vhost + 本地 API `/health`，Host `api.internal.aios`，
X-Forwarded-* 透传；不遮蔽 Web//aios/api//既有站点）；runbook
§3E/§9 落档新契约与双形态验收命令。测试：preflight 套件 **+26 项**
（parser 接受/canonical 化/16 拒绝形态/泄漏回归；打桩零网络的探测
路径/CORS origin/根 origin 回归锚 ×2/报告 canonical），nginx 套件
**+2 项**（健康路由转发契约、精确优先不吞邻近 URI）+ 清单六项锁 +
runbook needle 4 项。验证：两套件合跑 **123 passed** + 邻域 edge/
template 套件合跑全绿；ruff（默认 + F,E9）全绿；py_compile 通过；
`git diff --check` 干净；新增行秘密/本地绝对路径扫描 0 命中。
诚实边界：**工具/模板/docs/tests 对齐——零生产变更**（不触碰 VPS/
远程/Docker/env/secrets）；边缘 nginx 生产 reload 与
`https://ndtool.cn/aios` 正式 preflight 执行**均待 Codex 按分工
执行**；不构成 production_public_ready；根 origin 行为不变；回滚 =
还原本 commit。M14-160 收口与 healthcheck 配置切片移为次席。

**M14-160 公网边缘生产证据收口（docs-only 回填）**：worktree
`m14-160-public-edge-closeout`，分支 `docs/m14-160-public-edge-closeout`，
基于 main `25bba2cb8c6ab7a12a41014e74a8d139a951dd73`（PR #248 merge =
M14-160 healthcheck 配置切片合入，精确基点）。supervisor 已于
2026-09-27 真实完成公共边缘上线，本切片把证据落档：生产 Web 镜像
`aios/web:m14-160-public-edge-beta`（`sha256:9f42d0e5…`，容器
`cb32feb1d386…` running+healthy，root 与 `/aios` 构建双健康）；API
未变更（`aios/api:m14-124-production`，容器 `77bb87569d98…`
healthy）；恢复 dry-run+enforce pin 9/9、六服务 healthy/running、
healthy 栈跳过 `up`；env 备份 SHA256 `211F95AB…`（当前
`02F5FC2D…`，内容不回显）。公网边缘：frpc 2026-09-27 14:29 启动
（Web→`127.0.0.1:3012`、API→`127.0.0.1:8000`，内部标签
`app.internal.aios`/`api.internal.aios`），远端 frps PID 335753
（loopback 7000/8080 在线）；**supervisor 更正**：M14-159 目录 110
字节 locations 残片无效、不是部署源——部署源为仓库模板
`infra/edge/nginx.public-base-path.example.conf`（SHA256
`18B5DDE2…`，与远端 `/etc/nginx/aios-base-path.locations.conf`
逐字节同哈希）；远端切换 2026-09-27 19:08 +08（ndtool 哈希
`627ca884…`，双备份 `de020c9a…`/`3cbd1a6b…`，`nginx -t` 前后过、
reload 成功）。公网验收：`https://ndtool.cn/aios` 与 `/aios/login`
200、斜杠形态 301 归一化、HTML 引用 `/aios/_next/…`、woff2 200
`font/woff2`、privacy/providers 401 `WWW-Authenticate: Bearer` +
`X-Request-Id`（证明经 frps/frpc 到家机 FastAPI）；既有 `/`、
`/health` 前后 200，既有 `/api/v1/health` 前后 404（非回归）。语音
委派时点：FunASR managed-running（`/health` 200，SenseVoice CPU 已
载入）；CosyVoice managed-running、模型加载中、`/health` 503——
**不宣称 CosyVoice 生产就绪**。验证（docs-only 收口实测）：PR #248
与 main CI（run `36314059971`）五标准 job 全绿（gh 只读复核）；
`docker ps` 只读复核两容器 healthy；公网端点只读复核逐项一致；三处
SHA256（env 备份/当前 env/仓库 Nginx 模板）本地重算一致；聚焦文档
契约测试四套（nginx base path 18 + edge templates + versioning 同步 +
monitor 措辞守卫）全过；`git diff --check` 干净；新增行秘密/本地绝对
路径（`<仓库盘>` 占位）/U+FFFD 扫描 0 命中。**R2（supervisor followup，
PR #249 审查轮）**：CosyVoice 终态 `/health` **200**（模型
`Fun-CosyVoice3-0.5B-2512` 加载完成，loopback 8011 只读复核一致；
委派时点 503 保留为历史快照不改写）；**basePath preflight 阻塞落档**
——`public_edge_preflight.py` 端点解析 origin-only（Round 4 防凭据
加固，带 path 的入口即被拒，测试负例锁定）+ 探测路径固定 origin
相对（`/`、`/health`、`/api/v1/auth/login`），传裸 origin 只探测到
既有站点自身（`/` 200、`/health` 200、`/api/v1/auth/login` GET 405
均为既有站点行为，只读实测）——对 `/aios` 路径制入口结构性不可用，
解除阻塞需独立工具切片；聚焦四套件复跑 40 passed。诚实边界：
**docs-only
回填、零部署、零生产触碰、零 secret 读写；§9 自动 preflight 对路径制
入口结构性被阻塞 + 人工 4G/5G 清单未执行，不宣称公共 Beta 公网生产
可用**；runbook §3F 落档、
证据 `docs/evidence/m14-160-public-edge-closeout/README.md` 入库；
push 分支并开 PR 交 Codex 审查、等 CI、由其合并（本切片不合并）。
M14-160 healthcheck 配置切片移为次席。

**M14-160 Web 容器 healthcheck 对齐 basePath 构建（配置/docs/tests
切片）**：worktree `m14-156-edge-rehearsal`（目录名历史沿用），分支
`m14-160-public-web-healthcheck`，基于 main
`477f1d6a4c3028362e0685cd1170c2987f49b0ab`（PR #247 merge = M14-159
合入，精确基点），单 local commit，不 push、不开 PR（任务书指令）。
问题（supervisor 实证）：M14-159 生产切换后镜像
`aios/web:m14-159-public-edge-beta` 的 `/aios` 与 `/aios/login` 均 200、
Next Ready，但 Docker health 一直 unhealthy——compose web healthcheck
固定探测 `http://127.0.0.1:3000/`，basePath=`/aios` 构建下 `/` 返回
404（canonical 健康路径应为 `/aios`）。交付：Dockerfile run stage 固化
非敏感 runtime env `AIOS_WEB_HEALTH_PATH=${NEXT_PUBLIC_BASE_PATH:-/}`
（构建期 normalizeBasePath 白名单 fail-closed：空/未设 → `/`；唯一
非空值恰 `/aios` → `/aios`；其他任何值构建期抛错、镜像不产出，运行
时 ENV 只可能两值）+ compose web healthcheck 改
`wget -q -O- http://127.0.0.1:3000$${AIOS_WEB_HEALTH_PATH:-/} ...`
（`$$` 渲染后为字面 `$`，容器内 CMD-SHELL 运行时展开镜像 ENV——宿主
侧不插值、无注入面；env 未设 shell 回落 `/`）+ compose environment
不提供该变量 override 入口。root 默认行为逐字不变（仍探测 `/`，与
M14-159 之前固定命令一致）；basePath 构建探测
`http://127.0.0.1:3000/aios`；无密钥、无生产手工特例。测试：新增
`test_web_healthcheck_base_path.py` **21 项**（Dockerfile ENV 推导恰
一处/右值唯一来源、`$$` 容器内展开、root `/` 逐字回归锚、basePath
`/aios`、非法值 10 形态构建期 fail-closed + 校验器源码白名单锁、
纵深防御——绕过构建注入任意 ENV 也绝不可能命中 canonical 探测 URL
集、无未转义宿主插值、environment 无 override、loopback-only、
无 secret）。**R1（supervisor PR CI 审查修正，amend 同一 commit）**：
rc-smoke compose web healthcheck 同步同一 `$$` 转义命令（逐字一致
契约保持；RC 冒烟镜像 = root 构建，`/` 探测行为不变）+
`PRODUCTION_FILE_PINS` 第四次显式更新 docker-compose.yml pin
（`cc735ffc…` → `b003d0fe…`，pin-history 追加 M14-160 口径），修复
CI 三项失败（`test_smoke_compose_healthchecks_equal_base`/pin 击穿/
`test_smoke_compose_render_env_and_health_parity_with_base`）。验证：
新套件 **21 passed** + rc-smoke **59 passed**（渲染 parity 经
`docker compose config` 真渲染，零容器启动）+ 邻域七套件，九套件合跑
**334 passed + 4 skipped**（skip = docker 启动门控；外部 basetemp
`<仓库盘>/.pytest-tmp/m14-160-public-web-healthcheck`）；ruff（默认 +
F,E9）全绿；py_compile 通过；`git diff --check` 干净；新增行秘密/
本地绝对路径扫描 0 命中。诚实边界：**配置/docs/tests 对齐——不触碰
任何生产容器/env/secrets、零 Docker、不构成 production_public_ready**；
生产 Beta 容器 unhealthy 未在本次直接修复（需 supervisor 按新机制
重建镜像/compose 后自然恢复 healthy）；root 本地/回环/彩排构建行为
不变；回滚 = 还原本 commit。M14-159 移为次席。

**M14-159 公共 Web base path 443 `/aios`（配置/docs/tests 切片）**：
worktree `m14-156-edge-rehearsal`（目录名历史沿用），分支
`m14-159-public-web-base-path`，基于 main
`9af4087b61b62d5e586512dd67c7d24dd8264bbe`（PR #246 merge = M14-158
合入，精确基点），逐 round 各一个 local commit（R1 实现 + R2 CI pin
修复 + R3 重定向环修正），不 push、PR #247 由 supervisor 掌握。
背景：supervisor 云/网络外检实证 8443 公网不可达、443 已有可达公共
HTTPS 服务——公共 Beta 入口定为 `https://ndtool.cn/aios`（无尾斜杠
canonical；斜杠形态 `/aios/` 由边缘 301 归一化到 `/aios`；Web/API
同源，API 展开 `https://ndtool.cn/aios/api/v1/...`）。交付：web
`NEXT_PUBLIC_BASE_PATH` 构建期结构化校验（空 = 根路径构建不变；唯一
非空值恰为 `/aios`，尾斜杠/查询串/片段/其他路径 fail-closed）+
next.config `basePath` 接线 + api.ts 401 跳转 `${BASE_PATH}/login` 化
（全仓导航审计：`Link`/`router.*` 自动处理，唯 window.location 需手动）
+ Dockerfile/compose 构建期注入（compose 变量 `AIOS_PUBLIC_WEB_BASE_PATH`）；
边缘新增 Nginx location 片段模板（`=/~!frp` WS→frps 7000 既有行为、
`= /aios` canonical 入口直接代理零重定向、`= /aios/` 301 归一化、
`^~ /aios/api/` 尾斜杠 proxy_pass 仅剥 `/aios` + Host
`api.internal.aios`、`^~ /aios/` 原样保留路径 + Host `app.internal.aios`，
结构上不可遮蔽既有站点）；frpc 模板 customDomains 追加同名内部 vhost；
runbook §3E 落档。测试：新增 test_public_edge_nginx_base_path 16 项；
templates/prepare/controller 断言同步。验证：web vitest **38 passed**、
tsc、eslint 0 errors；`/aios` 构建产物引用 `/aios/_next/`（根 0 命中）、
API base 内联、rewrite source 自动前缀 `/aios/api/:path*`；默认构建
根路径行为不变；七套件合跑 **336 passed + 3 skipped**（外部 basetemp
`<仓库盘>/.pytest-tmp/m14-159-public-web-base-path`）；ruff（默认 +
F,E9）全绿；`git diff --check` 干净；新增行秘密/绝对路径扫描 0 命中；
证据 `.verify/artifacts/m14-159-public-web-base-path/`（gitignored）。
诚实边界：**配置/docs/tests 对齐——不是公网部署、不构成
production_public_ready、本地/回环/彩排/Caddy vhost/回环网关行为不变**；
§9 preflight + 人工清单对 443 `/aios` 全绿前不宣称公共 Beta 生产可用；
零 Docker 零生产变更；回滚 = 还原本 commit。**R3 修正（supervisor
阻断反馈）**：Codex 冒烟实证 Next 16.3.4 对 `/aios/` 308 → `/aios`、
与模板原 `= /aios` 301 → `/aios/` 构成公共重定向环——修正为 canonical
无尾斜杠入口直接代理 + `= /aios/` 单向 301 归一化（`^~ /aios/api/`、
`^~ /aios/` 前缀行为不变），模板/tests/runbook/台账同步。
M14-158 移为次席。

**M14-158 公网边缘 Web 目标对齐 3012（配置/docs/tests 切片）**：worktree
`m14-156-edge-rehearsal`（目录名历史沿用），分支
`m14-158-public-edge-web-target`，基于 main
`737d3fc103eebcc43283ba1fb8b55d9267681d0d`（PR #245 merge = M14-157
合入，精确基点），单 local commit，不 push、不开 PR（任务书指令）。
背景：M14-157 生产 Web 回环网关已安装验证（127.0.0.1:3012 → Caddy :80
→ 生产 web:3000 返回 200），既有 3011 Docker Desktop host 转发 stale
（TCP 空应答）、API 8000 健康——未来公网 frpc 的 Web 目标统一为 3012。
变更：frpc.windows.toml.example aios-web localPort 3012（+stale 注释）、
prepare manifest 样板 web_port 3012、rehearsal 默认 HOST_WEB_PORT 3012
（--host-web-port 覆写保留）、彩排模板/compose 注释、runbook §3C/§5.2、
研究文档骨架与当前边界——明确 3011 不再作为本机公网/彩排 Web 目标
（M14-156 历史证据 39998 措辞原样保留）。测试锁定新默认并保留覆写/
负例覆盖。验证：七套件合跑 **401 passed + 3 skipped**（外部 basetemp
`<仓库盘>/.pytest-tmp/m14-158-public-edge-web-target`）；ruff（默认 +
F,E9）全绿；py_compile 通过；`git diff --check` 干净；新增行秘密/
绝对路径扫描 0 命中。诚实边界：**配置/docs/tests 对齐——不是公网
部署、不构成 production_public_ready、不改生产边缘设计**；监控域
（production_monitor/soak_rehearsal 的 3011 端点）与
env.production-recovery AIOS_WEB_PORT=3011 未触碰（属监控/生产 compose
域语义，留独立评估）；零 Docker 零生产变更；回滚 = 还原本 commit +
网关 uninstall（§3D）。M14-157 移为次席。

**M14-157 生产 Web 回环网关 controller（实现切片，Round 1）**：worktree
`m14-156-edge-rehearsal`（目录名复用为有意设计），分支
`m14-157-production-web-gateway`，基于 main
`56004dda68d2daf051087df9d3fbadbddda86104`（PR #244 merge = M14-156
合入，精确基点 = 任务执行时的 origin/main），单 local commit，不 push、
不开 PR（任务书指令）。问题（supervisor 实证）：生产 Web 容器
`aios-m14-03-production-rehearsal-web-1` 在
`aios-m14-03-production-rehearsal_default` 网络上健康，但既有 host 映射
`127.0.0.1:3011` 对 Docker Desktop 呈 TCP 空应答（API 8000 正常）。
交付 `tools/ops/production_web_gateway.py`（纯标准库；
plan/status/install/uninstall，默认 plan 零写入零探测零 Docker）+
`infra/edge/production-web-gateway/Caddyfile.example` 模板 + 聚焦测试
`services/api/tests/test_production_web_gateway.py`（63 项）：pinned
Caddy 容器（`docker.io/library/caddy@sha256:6aeddd44…` 与边缘模板同
digest）加入生产 compose 网络，`Caddy :80 → web:3000`，唯一发布
`127.0.0.1:<host-port>:80`（默认 3012；封锁 3011/8000/39443 与生产
compose 全部 host 位 3000/5433/6379/7880/7881/7882-7892/8878/9000/
9001）；容器名 `aios-production-web-gateway` + 所有权标签
`io.aios.managed-by=production_web_gateway`/`io.aios.milestone=m14-157`
+ restart unless-stopped。fail-closed：双要素确认门（install 需
`INSTALL PRODUCTION WEB GATEWAY`、uninstall 需
`UNINSTALL PRODUCTION WEB GATEWAY`，缺一即零副作用非零退出）；install
preflight 五门（docker/网络/Web running+healthy/端口空闲/config-dir
契约——绝对路径·仓库外·路径链无符号链接·只允许 Caddyfile 幂等覆写）；
同名容器（无论归属）绝不覆盖；渲染原子写 + 写后自校验（HTTP-only :80、
无 443/tls、上游恒 web:3000）；装后 inspect 精确复核（image/labels/
network/bind/port/restart）+ `GET /` 必须 200 才报 pass（失败不自动
删除，留 supervisor 处置）；status 只读分类
missing/installed/degraded/foreign；uninstall 只删精确自有容器（配置
目录与证据保留）；docker argv 白名单（--version/network inspect/
inspect/run/rm——绝无 stop/restart/recreate 生产容器面）；证据 JSON+MD
原子写（result/host_port/upstream/容器事实/回滚指引，
`production_public_ready=false` 恒不变，无 secret 无绝对路径）；Docker/
HTTP 全部经注入 Runner/Prober（测试零真实 Docker 零网络）。验证：新
套件 **63 passed** + 邻域套件 public_edge_rehearsal **74 passed**（合跑
137 passed，外部 basetemp
`<仓库盘>/.pytest-tmp/m14-157-gateway`）；ruff（默认规则集 + F,E9）
全绿；py_compile 通过；`git diff --check` 干净。**R1（supervisor 三项
修正，amend 进同一 commit）**：bind mount 装后**精确**校验补齐（install
核对挂载 source == 渲染产物，status 无 --config-dir 时只校验形状并明示
未精确验证——绝不虚报；证据只记 basename + exact_source_verified，
绝对路径不入证据，失败路径也记录 drift facts）；evidence-dir 显式与
默认路径均过路径链符号链接检查（默认 .verify 放行）；docker argv
白名单在 RealRunner 运行时强制（五前缀外 argv 触及 subprocess 前即
126 拒绝；超时 124/缺省 127 无 traceback）。新增 16 项回归测试，R1 后
套件 **79 passed** + 邻域 74 passed。诚实边界：**本地回环
恢复路径**——不修复 Docker Desktop 的坏 3011 映射、不暴露任何公网
流量、不改变生产边缘设计；开发回合零真实执行（全部为注入 fake 的
离线契约验证），未触碰任何运行中服务/容器/网络/任务/secret；
`production_public_ready=false` 不变。runbook 新增 §3D；M14-156 移为
次席。

**M14-156 公网边缘本地彩排 supervisor（实现切片）**：worktree
`m14-156-edge-rehearsal`，分支 `m14-156-edge-rehearsal`，基于 main
`b8db6ffa8c9f4ab858c846464b5a9990232d18e4`（PR #243 merge = M14-155
edge production operations R2 合入，精确基点 = 任务执行时的 origin/main，
起点即 tracked-clean 核验通过），单 local commit，不 push、不开 PR
（任务书指令）。交付 `tools/ops/public_edge_rehearsal.py`（纯标准库；
plan/execute/cleanup/status，默认 plan 零变更零探测零 Docker）+
`infra/edge/rehearsal/` 四模板 + 聚焦测试
`services/api/tests/test_public_edge_rehearsal.py`，把 M14-153/154/155
的可渲染部署包推进为**可执行的本地回环彩排**：probe → Caddy（唯一
host 发布 127.0.0.1:39443，HTTP-only）→ frps vhost → frpc →
host.docker.internal 的家机 API(8000)/Web(3011)，Host 标签
app.rehearsal.localhost/api.rehearsal.localhost。fail-closed 契约：
execute/cleanup 需 --execute + 精确短语双要素（缺一即 confirm-gate
非零退出零副作用）；只读 preflight（docker/compose 可用、家机目标
200、端口空闲、work-dir 契约）；work-dir 仓库外/非符号链接/纯产物集
幂等覆写；一次性 token（token_hex(32) 只落 0600 文件，绝不打印/入
证据，frps/frpc token-from-file + TLS force 与生产同款不变量）；
compose project 恒为 aios-m14-156-edge-rehearsal（name: 与 -p 双保险，
镜像 digest pin：caddy/frps 与生产同 digest，frpc v0.71.0 为 2026-09-27
Docker Hub registry API 新核实）；渲染自检（up 前全部隔离/安全不变量
fail-closed 复核）；execute 成败恒定 scoped 清理（只按本项目精确标签
过滤容器/网络 + 契约内 work-dir，绝不触碰 aios-m14-03-production-
rehearsal 或任何其他项目）；证据 rehearsal-evidence.json +
rehearsal-report.md 原子写（默认 gitignored .verify/artifacts/
m14-156-edge-rehearsal/，public_ready 恒 false）；Docker/探测全部经
注入 Runner/Prober 边界——测试零真实 Docker 零网络。验证：新套件
**52 passed** + 邻域五套件（模板/prepare/preflight/package/frpc
controller）合跑 **300 passed + 3 skipped**（外部 basetemp：任务书指定
仓库外 `<仓库盘>/.pytest-tmp/m14-156-edge-rehearsal`，父目录预建）；ruff（默认
规则集 + F,E9）全绿；py_compile 通过；`git diff --check` 干净；新增行
秘密/本地绝对路径扫描 0 命中（哨兵 token 仅测试泄漏断言用）。诚实
边界：本地彩排是 HTTP-only/loopback-only 的链路验证——开发回合**从未
真实执行过 Docker 彩排**（全部验证基于注入 fake 的离线契约测试），
不构成公网部署、不证明公网生产可用；runbook 新增 §3C，研究文档
快照刷新 2026-09-27（结论不变：frp+Caddy 生产主路径）。**R1（同一
commit amend）三项修正**：mutated 标志提前至 mkdir 成功后（render
失败也进 scoped 清理，不留半成品 work-dir）、status 对 network ls
返回码 fail-closed、work-dir/evidence-dir 符号链接防线升级为路径链
逐组件检查（缺省叶仍合法）。**R2（同一 commit amend）**：新增
`--host-api-port`/`--host-web-port`（1..65535，默认 8000/3011，畸形/
越界/相同端口 port-invalid fail-closed）——仅用于已文档化的本地
Docker stale-port-forward 绕行（生产容器内部健康但既有 host 映射
TCP 空应答；不重启/不重建生产），host.docker.internal 固定无 URL
覆写面；端口线程化贯穿 preflight URL/frpc 渲染注入（localPort 精确
替换+计数校验）/证据 targets（显式记录 defaults_used——覆写端口上
的 pass 不构成对默认映射的验证）/plan/status 输出。**R3（同一 commit
amend）**：supervisor 实跑发现镜像拉取是唯一失败点——本地 daemon 加速器
按白名单拒收 docker.io/fatedier/frpc、直连 Docker Hub 超时；经官方研究
与双 registry 核实 `ghcr.io/fatedier/frpc:v0.71.0` 为 frp 官方 GHCR 镜像
且 OCI index digest 与 Docker Hub 逐字节一致（`sha256:99ece6a2…`，本地
成功拉取），彩排 compose 的 frpc 服务改用该官方 GHCR 引用（caddy/frps
与生产边缘模板不动），新增测试锁定三镜像 digest-pin 不变量与精确 GHCR
引用。**R4（docs-only 收口，同一 commit amend）：supervisor 真实 Docker
彩排通过证据回填**——在 commit `aa35929509a4c742c06fc12279566701726fe601`
（R3 后）真实执行：API 走默认 127.0.0.1:8000、Web 走一次性临时 host
映射 127.0.0.1:39998 绕行（既有生产 3011 映射 TCP 空应答而 Web 容器
本身健康，彩排后临时映射即弃用）、Caddy 入口 127.0.0.1:39443；
`app.rehearsal.localhost/` 与 `api.rehearsal.localhost/health` 双路由
均 200；compose 起 Caddy+frps+frpc（frpc 为 R3 官方 GHCR digest pin）；
scoped 清理移除 3 容器 + 1 网络 + work-dir；证据
`result=pass / public_ready=false / defaults_used=false`，证据哈希
（rehearsal-evidence.json `D833D8D4…`、rehearsal-report.md
`06501A69…` 全值见 runbook §3C 真实彩排证据注记）。诚实边界：只证明
本地回环彩排链路（Caddy→frps→frpc→家机 API/Web）——无真实域名/VPS/
DNS/公网手机验收，不宣称公网生产可用。验证（R1 后重跑）：
新套件 **58 passed** + 六套件 **306 passed + 3 skipped**；R2 后重跑：
新套件 **73 passed** + 六套件 **321 passed + 3 skipped**；R3 后重跑：
新套件 **74 passed** + 六套件 **322 passed + 3 skipped**；ruff/
py_compile/`git diff --check` 全净。同步更新 ROADMAP（M14-156 状态
更新）与 CHANGELOG（M14-156 条目含 Round 1/2 小节）；M14-149
证据切片降为次席。

**M14-149 current-main 发布证据刷新（证据/docs-only 切片）**：worktree
`m14-149-current-main-release-evidence`，分支
`ops/m14-149-current-main-release-evidence`，基于 main
`c948931b890fd562dac4f53bd7b5d9add4b0f020`（PR #236 merge = M14-148
provider readiness recovery Round 1 合入，精确基点 = 任务执行时的
origin/main，起点即 tracked-clean 核验通过），任务执行期单 local
commit（已随 **PR #237** 合并 main：head
`440bc2b9b1329bebed1b7cca8b255b019f058e56`，merge/current main
`f0647b3460957553e167c262aa66f494947b1ed5`，PR CI run **36215485023**
5/5 jobs success，post-merge main CI run **36215740760** 5/5 jobs
success）。**证据边界（M14-150 状态回填写入）：M14-149 全部
code/test/hash 证据仍绑定任务基点 c948931b 与 head 440bc2b；
f0647b3 相对 c948931b 仅引入 docs merge（5 文件全在 docs/、
+548/−5），docs-only 合并与状态回填不触发证据重跑、不开启无限
docs-only 刷新循环。**M14-146 证据绑定 239b881，其后 7 提交
（PR #234/#235/#236）含真实代码/测试面变更（M14-148 恢复 helper
`tools/ops/searxng_egress_recovery.py` +336 行 + searxng egress 28 项
离线契约测试 + compose profiles +2 渲染回归），本切片按 supervisor
指令真实重执行刷新：**ci-main** 归档 head c948931b 唯一 push/main run
**36213290023**（run_number 595，completed success，jobs 5/5 精确集合
全绿），按 `_eval_ci_main` 契约断言驱动程序化派生 canonical
`ci-main.json`（工具产物，不入库；`da80ae9c…`，1201 bytes；raw 双响应归档）；**release-check**
干净 c948931b 执行树从零隔离环境（uv venv CPython 3.12.14 + 59
packages + npm ci 411 packages，运行前 HEAD/porcelain 双核验留痕）full
重跑 **all_green 10/10**（pytest **5084 passed / 33 skipped** in
257.74s，较 M14-146 的 5054 恰 +30——区间 searxng egress recovery 28 +
compose profiles 2 真实测试面增长精确对账；e2e 5 步 1210ms；alembic
head 仍 0027_audit_chain；逐字节复制复核 IDENTICAL `2de5cbe4…`）；
**provider-smoke 不重跑**，只读核验当前真实聚合
`artifacts/temp/provider-smoke/20260926T0106/`（M14-148 恢复轮按其 §6
序列真实重跑产物：三输入 schema/executed/pass/exit0/时间自洽逐份核验
（search 7496ms / local-voice 18442ms / llm 12213ms，窗口
2026-09-26T01:12:09Z→01:13:56Z、聚合 01:14:14Z）+ 三份失败 attempt
（envmiss 60ms / querymiss 769ms / timeout 10483ms）如实保留且核验
未改写）后哈希锁定逐字节登记（`d589181e…`，564 bytes，取代 M14-146
复用的 M14-117 旧聚合 `029ee84f…`——新真实证据登记、非改写历史）；
**long-soak 不重跑**，同哈希 `d939c652…` 只读复用（窗口
2026-09-22T02:00:01Z→2026-09-23T02:00:01Z 97 样本全 ok / max gap
17.25 / span 1440，早于 M14-117 切换且在 m14-70 栈，如实呈现、不制造
新窗口）；**evidence-cockpit**：生产状态源 6/6 哈希 MATCH 后原样
staging，staged 10 文件 10/10 IDENTICAL，**cockpit_ready=true、
blockers=[]、pass=9/missing=2（release-approval not-staged human-only
+ turn-tls optional）**，两 code-bound 门 current（current-head 与
release-check 声明头均 c948931b，generated_at 2026-09-26T03:22:15Z）。
诚实边界：**`release_ready=false` / `production_ready=false` 恒不变
——release-approval human-only 从未发生，不代拟**；零生产触碰（零
容器/DB/MinIO/语音/secrets、零部署、零 provider/soak 重跑、零代理/
CC Switch 生命周期变更、不安装 M14-141 scheduler）。验证：聚焦契约
测试 407 passed（与 M14-146 恰一致，工具契约面区间零变更实证）+
ruff All checks passed + SHA256SUMS 28/28 OK + JSON 契约断言 22 项
全过 + 秘密/本地绝对路径/U+FFFD 新增行扫描 0 命中 + `git diff
--check` 干净。证据
`docs/evidence/m14-149-current-main-release-evidence/README.md`。
同步更新 ROADMAP（M14-149 状态更新）、CHANGELOG（M14-149 条目）、
DEVELOPMENT（provider-smoke 复用口径更新为当前真实聚合优先，登记值
`d589181e…`）与本台账顶部任务结构（M14-148 移为次席）。

**M14-148 provider readiness recovery Round 1（实现切片）**：worktree
`m14-148-provider-readiness-recovery`，分支
`ops/m14-148-provider-readiness-recovery`，基于 main
`306f72a471aec2492a10140e5808c292d3363c5e`（树等价当前远端 main
`a9b414bd`，精确基点），单 local commit、不 push、不开 PR。M14-147
preflight 实证：voice ready、search not_ready（upstream_failure——
SearXNG 容器 healthy 但六上游引擎全数失联，容器出站被部署 env 代理
槽位固定在当前已坏的 SOCKS 路径，宿主直连 example.com/api.github.com/
bing 正常）、llm not_ready（model_absent，`aios-qwen3.5-9b-4096`
未驻留 /api/ps）。Round 1 交付「可恢复的生产默认」的仓库事实与工具
路径，不执行恢复本身：模板 `infra/env.production-recovery.example`
新增 SearXNG 代理三槽位注释文档（非 PIN_KEYS、缺省/空/注释 = 直连）；
compose searxng 注释补恢复口径（纯注释）；新增
`tools/ops/searxng_egress_recovery.py`——幂等、fail-closed、零子进程
（AST 源码契约）：键名 only 验证（importlib 复用
production_recovery.PIN_KEYS 单一事实源，九键 exactly preserved）、
激活非空 `AIOS_SEARXNG_HTTP(S)_PROXY` 行转固定标记注释（值保留
gitignored 文件内绝不回显，NO_PROXY 不动，其余行逐字节不变，写后
重验）、`--dry-run` 只读计划、Round 1 无服务生命周期能力；**修正轮
（amend 同一 commit）补三个写纪律契约**：严格 UTF-8 fail-closed
（非 UTF-8 在任何写入之前 exit 1，文件字节不变、零回显）、原子替换
写（同目录临时文件 + fsync + `os.replace`，成功零 `.tmp` 残留）、
失败保真（任一步失败 → 临时文件清理、原文件逐字节不变、可见
exit 1——secret 文件绝不承受半写状态）。真实只读
dry-run：主 checkout 真实 env 九键齐全、两代理槽位非空（第 12/13 行）
与诊断一致（修正轮重跑 exit 0；worktree 缺 env 场景实测 **exit 1**，
更正 Round 1 证据误记的 exit 0，存档补记 exit-code 行）；
**enforce 未执行——live 生产 Round 1 零修改，provider 门
仍 blocked（search upstream_failure、llm model_absent），
release_ready/production_ready 恒 false**。验证（修正轮全部重跑）：
离线新套件
**28 passed**（Round 1 23 + 修正轮 5：非 UTF-8 两路径 fail-closed/
诱导 os.replace 失败保真/成功零残留/权限位保留）+ 渲染面
**16 passed/1 skipped**（env-file 通道两新回归：
禁用/空 = 渲染恒空直连 + 九键插值照常；激活 = 透传对照）+ 相关
7 套件回归 **165 passed/2 skipped**（六套件口径对账 Round 1
144/1 + 5 = 149/1）+ ruff + py_compile + `git diff --check` +
新增行扫描真实凭据/本地路径 0 命中（secret 赋值形态 3 行命中均为
测试离线伪标记 fixture；U+FFFD 仅测试源码 2 行有意探针字面量）
（basetemp 父目录按任务书指定路径预建）。Round 2 建议（待 supervisor 获准）：helper enforce 真实 env →
获准窗口 recreate searxng 容器 → 宿主 /search 复核 → preflight 复跑
→ 三槽位 provider-smoke export/aggregate。证据
`docs/evidence/m14-148-provider-readiness-recovery/README.md`。
同步更新 ROADMAP（M14-148 状态更新）、CHANGELOG（M14-148 条目）、
DEVELOPMENT（M14-148 节，含写纪律契约段）与本台账顶部任务结构
（M14-146 移为次席）。

**M14-146 current-main 发布证据刷新（证据/docs-only 切片）**：worktree
`m14-146-current-main-release-evidence`，分支
`ops/m14-146-current-main-release-evidence`，基于 main
`239b881b02514f50d8ad6177b61bcb84fb908ac5`（PR #233 merge = M14-142
冒烟预热 R4 合入，精确基点 = 当前 HEAD），单 local commit、**不 push、
不开 PR（任务书指令）**。M14-125 证据绑定 e14be369，其后
`e14be369..239b881` 47 提交含真实代码/测试面变更（drift-watch 全
家族 + M14-142/M14-144 工具与守卫测试，`services/api/tests/` 新增
8 个测试文件），本切片按 supervisor 指令真实重执行刷新：
**ci-main** 归档 head 239b881 唯一 push/main run **36168686272**
（run_number 588，completed success，jobs 5/5 精确集合全绿），按
`_eval_ci_main` 契约断言驱动程序化派生 canonical `ci-main.json`（工具产物，不入库）
（`2883e0d6…`，1201 bytes，raw 双响应归档）；**release-check** 干净
239b881 执行树从零隔离环境（uv venv 3.12.14 + npm ci 411 packages，
运行前 HEAD==239b881 且 porcelain 空双核验留痕）full 重跑
**all_green 10/10**（pytest **5054 passed / 33 skipped** in 296.14s，
较 M14-125 恰 +499——真实测试面增长精确对账；e2e 5 步 1073ms；
alembic head 仍 0027_audit_chain；一次性 SQLite + 临时 API 已收尾）；
**provider-smoke 不重跑**，只读复用 M14-117 生产切换后真实三步冒烟
聚合（与 M14-122/M14-123/M14-125 同源同哈希 `029ee84f…`，生产栈
未变、语义有效性保持，原始时间边界 2026-09-23T23:29:35Z 显式保留，
距本切片聚合约 45 小时，窗口外状态不承诺）；**long-soak 不重跑**，
同哈希 `d939c652…` 只读复用（窗口 2026-09-22→23 97 样本全 ok，早于
生产切换且在 m14-70 栈，如实呈现、不制造新窗口）；**evidence-cockpit**
6 个生产状态源 6/6 哈希 MATCH 复核后原样 staging（M14-83/M14-85/
M14-87 canonical 不改写；M14-117 切换后 preflight 5/5 作为语义支撑
事实引用——其 JSON 缺 `gate` 自声明按契约不能直接 stage，绝不手改
补字段），staged 10 文件外部逐字节复核 10/10 IDENTICAL，
**cockpit_ready=true、cockpit_blockers=[]、evaluator
pass=9/pending=0/blocked=0/missing=2/malformed=0/tampered=0
（release-approval not-staged human-only + turn-tls optional）**，
两 code-bound 门均 current（ci-main 内嵌头 / release-check flag
声明头，current-head 与声明头均 239b881）。**诚实边界：
`release_ready=false` / `production_ready=false` 恒不变——
release-approval human-only 从未发生，本切片零审批证据、不代拟、
绝不合成；零生产触碰（零容器/DB/MinIO/语音/secrets 变更、零部署、
零 provider/soak 重跑、零代理/CC Switch 生命周期变更，GitHub 只读
访问）。**验证：聚焦契约测试 **407 passed**（cockpit/release/provider
八套件，预建 basetemp 父目录）+ ruff All checks passed + canonical
SHA256SUMS **25/25 OK** + JSON 契约断言 **22 项全过** + 秘密扫描
**0 命中**（canonical 25 文件）+ 新增行秘密/本地绝对路径/U+FFFD
扫描 0 命中 + `git diff --check` 干净。证据
`docs/evidence/m14-146-current-main-release-evidence/README.md`。
同步更新 ROADMAP（M14-146 状态更新）、CHANGELOG（M14-146 条目）、
DEVELOPMENT（M14-146 节）与本台账顶部任务结构（M14-145 移为次席）。

**M14-145 语音生产恢复证据切片（docs-only）**：worktree
`m14-145-voice-recovery-evidence`，分支 `docs/m14-145-voice-recovery-evidence`，
基于 `15bfab9`，单 local commit、不 push、不开 PR。只新增
`docs/evidence/m14-145-voice-recovery-evidence/README.md` 并最小同步
ROADMAP/本账本，转录已发生验证回合的判定事实（原始证据均在主
checkout gitignored 区，不入仓）：enforce 恢复
（`recovery-20260926-002818.log`，2026-09-26 00:28 +08）core compose
**6/6 healthy/running、健康栈无需 up（未 recreate）**、pin 9/9（值
不回显），FunASR/CosyVoice 由 `stopped` **仅经受控语音工具 start
（rc=0）**恢复；follow-up dry-run（`recovery-20260926-003322.log`，
00:33）OK——双引擎 `managed-running` /health **200**；API `/health` 与
Web `/` 200、sidecar watchdog `running-healthy`（18010/18011 health
端点 200）为任务书给定执行摘要（本切片未重放）；本地真实语音冒烟
`local-voice-smoke.json`（工具产物，不入库） **pass/exit 0、17853ms**（ASR 1473ms、TTS
15921ms/241964 bytes RIFF WAV，算术自洽），SHA-256 实测
`11c8d9d3ca7cc0e16c32401d51ff955328d7d0d18ee07fe9cdfb4d4291e6f9dc`。
验证：`git diff --check` 干净；新增行秘密扫描（9 类）与本地绝对
路径扫描均 0 命中；仓内相对引用路径存在性核对通过。诚实边界：
不声称长期稳定性、公网就绪、provider 完整性、release approval、
M14-141 alert scheduler 安装；本切片零运行时触碰、零含密钥 env
读取；`production_ready=false` 不变，release approval 仍 human-only。

**M14-144 alert secret 模板 + 生产 pin 文档同步（模板/守卫测试/文档/账本切片）**：worktree
`m14-144-alert-secret-template`，分支 `ops/m14-144-alert-secret-template`，
基于 `e8a6285`，单 local commit、不 push、不开 PR。交付
`infra/env.production-drift-watch-alert-secret.example.json`（占位模板
`{"url": "https://<webhook-endpoint>", "token": "<optional>"}`——键集恰
url/token，token 真实文件可选）+ M14-144 守卫测试 5 项
（`test_production_drift_watch_alert_dispatch.py`：照抄模板原文与占位
形态矩阵一律 `load_webhook_secret` 固定类别 `secret-placeholder-value`
拒绝、值不回显——驱动 M14-119 共享实现 `monitoring_alert_dispatch.py`
增强：整体或 URL host 段 `<...>` 包裹的占位值恒拒，与 M14-06
production_recovery 模板占位语义同口径）+ `tools/ops/README.md` 三处
同步（M14-06 pin check 六键→九键：九键全集点名且与
`production_recovery.py` `PIN_KEYS` 精确一致，保留 M14-09 web tag 独立
成键与 M14-38 三拓扑键溯源；M14-135/M14-141 secret 段补真实文件名/
JSON 键集/url 必填 + token 可选语义/模板指向与占位拒绝——读者无需读
源码）。验证：邻居回归 dispatch+scheduler 合跑 238 passed（基线 233 +
新 5，exit 0）；共享实现下游（M14-119/121 dispatch+runtime、M14-135
runtime、M14-137 task+task-runtime）115 passed（exit 0）；ruff（默认 +
F,E9）/py_compile/`git diff --check` 干净；新增行秘密与本地绝对路径
扫描 0 命中；example 路径不被 .gitignore 忽略（真实 secret 路径规则
不变仍忽略）。诚实边界：真实 secret 文件
`infra/env.production-drift-watch-alert-secret.json`（本机证据，不入库） 仍未创建——M14-141
安装与 webhook 送达仍阻塞于该操作者 secret（本切片零 Task Scheduler/
Docker/服务/代理/后端/生产状态改动）；`production_ready=false` 不变，
release approval 仍 human-only。

**M14-142 Harmony 后端冒烟重复周期包装器 Stage 2 收口（docs-only 台账/README 修正，三周期 Pura 90 真实执行证据）**：worktree
`m14-142-harmony-backend-smoke-stage2`、分支 `harmony/m14-142-backend-smoke-stage2`、基于 `239b881`（origin/main），单 local commit，不 push、不开 PR。对已完成的三周期 Pura 90（HarmonyOS 6.1.1(24) Beta1）模拟器真实执行证据做台账修正与补全：证据 README 修正为仅陈述聚合 JSON 实际保留的字段（每周期 `child_status`/`child_exit_code`/`child_mutation_performed`/`child_failures`/`seconds`/`evidence_dir`；顶层 `status`/`exit_code`/`cycles_executed`/`subprocesses_spawned`/`failures`/`fail_stopped_at`），如实声明聚合 JSON **不保留 `convergence_retries`、子进程逐步明细（preflight/install/start/settings_ui/home_view/background/uninstall）与 cleanup 细节**（原 README 将逐步链路/cleanup 结论误标为聚合 JSON 可核验值，已修正为「运行时控制台日志口径」）；三周期数值复核：cycle_1/2/3 = 26.062s/25.031s/24.922s、`child_status=ok`/`child_exit_code=0`/`child_mutation_performed=true`/`child_failures=[]`，unsigned HAP 220008 bytes SHA256 `0335E5BE…`，release_build exit 0，执行模式 `status=ok`/`cycles_executed=3`/`subprocesses_spawned=3`/`fail_stopped_at=null`。本切片仅修改 5 个文件（证据 README + ROADMAP/PROJECT_STATUS/CHANGELOG/DEVELOPMENT 各追加一条 Stage 2 条目），零 Python/工具/测试代码改动、零模拟器/后端/构建/hdc/容器/设备命令重跑（原始三周期执行证据早已存在于 gitignored `.verify/m14-142-harmony-backend-smoke-stage2/`）（本机证据，不入库）。验证：全量 `pytest tests\harmony_release -q` + `git diff --check` + 新增行秘密/本地绝对路径/U+FFFD 扫描。诚实边界：unsigned HAP、模拟器非真机、loopback 后端非生产语义——不构成签名/真机/生产就绪声明；`production_ready=false` 不变；本收口回合未重跑任何设备/后端/生产命令。证据 `docs/evidence/m14-142-harmony-backend-smoke-stage2/README.md`。

**M14-142 Harmony 冒烟预热加固（Settings 收敛 + 结构化输入选择；R4 收尾切片）**：worktree
`m14-142-harmony-smoke-warmup`，分支 `harmony/m14-142-smoke-warmup`，基
`6508619ebbb75487e0854bb7fd884b7a29c752bf`（origin/main，M14-145 合入后 R6 rebase
收口；原基于 `e8a6285`），单 local commit、不 push、不
开 PR。修复 Stage 2 首跑暴露的冷启动竞态：`backend_smoke.py` 的
`configure_settings_ui` 仅在尝试 1 点击「设置」tab，后续尝试把首页
「服务地址: http://…」Text 标签当输入，产出 `settings_input_mismatch` /
`settings_input_not_found`。修复：① 收敛加固——捕获布局无 TextInput
（仍在首页）时，每个有界尝试内重试「设置」tab 点击并重抓布局，不假设
首次点击已生效；非收敛尝试记 retry note（结果新增 `convergence_retries`
字段），仅当全部尝试耗尽才判 failure；② 输入选择纯结构化——仅接受布局
契约中的 `TextInput` 节点（新增 `layout_typed_nodes` /
`find_input_node` / `is_settings_layout`），删除按 URL 文本猜测的旧
`find_input_field`；Text 标签在任何文本内容下都不会被选为输入；③ dump
空文件判定前移（空文件先于 JSON 解析）。聚焦假布局升级为真实结构形态
（每节点带 `type`：Home 的服务地址行与 Settings 说明文字均 Text，唯
一可编辑节点 TextInput）。新增回归：尝试 1 仍停留首页、尝试 2 重试后成
功且两次 tab 点击都发生；服务地址标签永不被选为输入；无 TextInput 布
局保持 failure 且每个尝试都重试 tab；无边界 TextInput 不算输入。
验证（canonical venv：仓库根目录 `.venv`，无盘符绝对路径）：聚焦
`tests/harmony_release/test_backend_smoke.py` 29 passed；重复周期套件
`test_backend_smoke_repeat.py` 38 passed；全量 `tests/harmony_release`
569 passed, 1 skipped；ruff F,E9 / py_compile / `git diff --check` / 新
增行秘密与本地路径扫描 0 命中。诚实边界：**本切片未运行、不声明任何
真机/模拟器 Stage 2**（未启动模拟器、后端或用户进程）；CLI/退出码/清
理语义全部保持。证据：
`docs/evidence/m14-142-harmony-smoke-warmup/README.md`。

**M14-142 Harmony 后端冒烟重复周期包装器（Stage 1 实现/测试/文档切片）**：worktree
`m14-142-harmony-backend-smoke-repeat`，分支
`harmony/m14-142-backend-smoke-repeat`，基于 `c2f0a27e`，单 local
commit、不 push、不开 PR。交付
`tools/harmony_release/backend_smoke_repeat.py`（既有 backend_smoke CLI
的 fail-closed 重复周期包装器：子进程复用、cycles 1..5、计划模式零子
进程、fail-stop、周期证据子目录、聚合报告原子写、结构性白名单、脱敏
argv/路径、malformed 子结果记 failure）+ 聚焦契约测试 38 项（fake
runner + 临时仓库，零真实子进程/零设备/零网络）。验证：聚焦 37
passed；全量 `tests/harmony_release` 562 passed, 1 skipped；ruff
F,E9,W605 / py_compile / `git diff --check` / 新增行秘密与本地路径扫
描 0 命中。诚实边界：真实三周期模拟器执行属 Stage 2——本切片未启动
模拟器/后端/构建，不构成任何运行时声明；`production_ready=false`
不变。证据
`docs/evidence/m14-142-harmony-backend-smoke-repeat/README.md`。

**M14-141 Production Drift Watch 告警周期任务 readiness（工具/测试/文档切片）**：worktree
`m14-141-drift-watch-alert-scheduler`，分支
`ops/m14-141-drift-watch-alert-scheduler`，基于 supervisor 本地
sync-base `c2f0a27e5e84235e748b2c470c41fbe3aa7b73ca`（其 tree 与
merged remote main `220acd5485b01398b0b0cd0eb86b26e6d4a9ad77` 完全
一致——任务书给定），实现者执行、Codex supervisor 监督；本地
commit 后 supervisor 审查与 remote 发布（push/PR/合并）在其后进行。
交付 `tools/ops/production_drift_watch_alert_scheduler.py`（plan/
generate/status/install/uninstall）+ `tools/ops/run_production_drift_watch_alert_silent.vbs`
+ 契约测试 `services/api/tests/test_production_drift_watch_alert_scheduler.py`
（106 项）：把 M14-137 告警任务桥挂到隐藏周期计划任务 readiness 面
的**readiness-only 管理器**（**本切片零 schtasks 执行、零注册、零自然
调度、零生产执行、零真实 webhook、零 secret 值读取；M14-127/129/135/137
工具与 VBS/既有计划任务语义零触碰**）。独立任务
`AIOS-Production-Drift-Watch-Alert` /
`urn:aios:m14-141:production-drift-watch-alert`；非重叠 PT15M 周期
（StartBoundary 2026-01-01T00:05:00——与 M14-129 watcher 恒差恰 300s，
watcher 槽位 :00/:15/:30/:45 先产出报告、告警桥 :05/:20/:35/:50 对已
完整落盘最新报告做分发判定；病态全超时下评估上一份完整报告，
M14-137 fail-closed 选择语义不变）；预算交叉 pin 间隔 900s > 时限
600s > M14-137 子进程预算 300s（常量模块加载单一事实源）；IgnoreNew/
StartWhenAvailable=false（R1 supervisor 合并前修正：固定过去
StartBoundary + true 会在注册后立即产生不可控补跑——错失槽位绝不
补跑，下一个固定 PT15M 节点运行；false 恰为 Windows 默认值，注册后
归一化省略形态仅在其余字段全部精确时条件认可，显式 true 恒
malformed，专项测试锁定）/电池双 false/Hidden/InteractiveToken+LeastPrivilege；
GatedSchtasks 结构性白名单（任何其它任务名——含 watcher——查询/建/
删一律拒绝）；install/uninstall 需精确短语
`EXECUTE PRODUCTION DRIFT WATCH ALERT SCHEDULER CHANGE`（与
M14-127/129/135/137 四短语互不通用，五短语交叉 pin）；wrapper 只调用
M14-137 execute 形态（--secret-file 固定路径 + --execute + M14-137
自有短语经模块常量交叉 pin），预检退出码 2/3/4/5；wrapper 内容校验
fail-closed（盘符/网络/解释器/文件读写面 token 与 secret 形态值拒绝，
plan/generate/install 恒跑，不过零调度器调用/零写入）；secret 纪律：
操作者 secret JSON 固定仓库相对路径
`infra/env.production-drift-watch-alert-secret.json`（.gitignore 追加
防护）——scheduler/wrapper 仅存在性检查绝不读值，XML/wrapper/日志只
出现路径绝不出现值（sentinel 注入测试锁定）；generate 产物 UTF-16
with BOM 原子写回读复核；fail-fast 预检（venv/secret/wrapper/symlink
身份缺失零调度器调用）。验证：新测试 106 passed；邻居回归六套合跑
351 passed（M14-129 82 + M14-135 127 + M14-136 4 + M14-137 29 +
M14-140 3 + 新 106，canonical venv）；ruff（默认 + F,E9）/py_compile/
`git diff --check` 全过；新增行秘密与本地路径扫描 0 命中（唯一 secret
形态 token 为测试内合成 sentinel）。开发期披露：一次冒烟误用默认
RealRunner 执行过**一次真实只读** `schtasks /Query /FO CSV /NH` 列表
查询（零写路径、任务名不在列、无后续明细查询；详见证据 README §6）；
该次冒烟暴露 preflight 真值缺陷（`not Preflight` 恒假）——已修复为
`.ok` 判定 + fail-fast 并由测试锁定。R1 supervisor 合并前修正：
StartWhenAvailable true→false（错失槽位绝不补跑——固定过去
StartBoundary + true 注册后立即不可控补跑），XML/严格校验/defaultable
条件认可/专项测试/文档全量同步并重跑全部验证。诚实边界：readiness ≠ 任务已
安装 ≠ 告警自动触发已上线；实际注册 supervisor-only，
`production_ready=false` 不变，release-approval 仍是 human-only 门。
证据 `docs/evidence/m14-141-drift-watch-alert-scheduler/README.md`。

**M14-140 Production Drift Watch 告警任务桥真实子进程运行时闭环（测试/docs-only 切片）**：worktree
`m14-140-drift-watch-alert-task-runtime`，分支
`ops/m14-140-drift-watch-alert-task-runtime`，基于 supervisor 本地
sync-base `49b67eaa95913da32a5509830e5096b4670fb40e`（其 tree 与
canonical remote main `98feae3006ec94bb8ecab21c90fbc9f03eb3c8fd` 完全
一致——任务书给定；sync-base 为 supervisor 运维基座，本切片在其上
恰好一笔任务 commit），实现者执行、Codex supervisor 监督；本地
commit 后 supervisor 审查与 remote 发布（push/PR/合并）在其后进行。
**零工具源码改动**（M14-137 任务桥 / M14-135 dispatcher 语义零触碰），
新增黑盒运行时集成测试
`services/api/tests/test_production_drift_watch_alert_task_runtime.py`
（3 项，模板对齐 M14-136）闭合 M14-137「真实 M14-135 dispatch 子进程
移交未实证」边界：真实任务桥 CLI 子进程 + 本机 ephemeral 回环接收器
（127.0.0.1 动态端口、用毕即关；三条路径期望结局全部零出站，接收器
仅是「零请求」断言的可观测面）+ 合成 older/newest execute 模式报告 +
临时 secret JSON，实证：① drift=true execute → 移交真实落到 M14-135
子进程（`scheme-not-https` 为 M14-135 族自有词汇经桥回显——真实
子进程运行的运行时证据），白名单刻意不转发 `--allow-loopback-http`
→ 子进程 fail-closed、接收器零请求、退出码 2 原样透传、dispatch
工件目录零创建（拒绝先于 M14-135 任何目录/工件写入）；newest stem +
独立重算精确 SHA-256 + 候选计数上 stdout；token/完整 URL/127.0.0.1
字面量/接收器路径/绝对本地路径（正反斜杠双形态）/投毒 detail 绝不
入 stdout/stderr。② drift=true plan → exit 3 +
dispatch-would-be-required + 精确 SHA-256 + 接收器零请求 + 临时
目录树快照不变（plan 零写入运行时面）。③ drift=false execute →
exit 0 + skipped-no-alerts + 「零 dispatch 子进程」+ older drift=true
报告零痕迹（drift 判定只依据最新报告布尔）+ 接收器零请求 + dispatch
工件目录不存在（M14-135 即便 skip 路径也会写工件——目录不存在即零
子进程副作用的运行时证明）。全程零外部端点/DNS 主机名/生产服务/
Docker/调度器/DB/MinIO/语音/设备/真实 secret 接触、不安装/修改任何
计划任务；无法绑定回环的环境整套 skip 而非假通过。同步交付证据
`docs/evidence/m14-140-drift-watch-alert-task-runtime/README.md` +
`tools/ops/README.md` M14-140 段 + 三台账条目。验证：新测试
3 passed；四套聚焦合跑 163 passed（M14-137 契约 29 + M14-136 运行时
4 + M14-135 契约 127 + 新 3，canonical venv）；ruff（默认 +
F,E9）/py_compile/`git diff --check` 全过；新增行秘密扫描 0 命中
（仅测试源码内合成 sentinel 常量）。诚实边界：本切片不存在任何成功
外发——「任务桥→M14-135 子进程→真实 webhook 2xx 送达」完整闭环
未实证（白名单不转发回环豁免旗标，回环放行路径在任务桥形态上不可
达，此为实证的 fail-closed 面而非缺口）、不证明调度集成或告警端到
端送达；`production_ready=false` 不变，release-approval 仍是
human-only 门。

**M14-137 Production Drift Watch 告警分发调度桥 readiness（工具/测试/文档切片）**：worktree
`m14-137-drift-watch-alert-readiness`，分支
`ops/m14-137-drift-watch-alert-readiness`，基于 main
`f530ac385ca04d515bd40e903afa4814776a67a7`（PR #225 merge =
M14-138 合入；R1 返工 rebase 同步基座，原实现基点 `5eba63bc`
（PR #224 merge），fetch 后逐字核对），实现者执行、Codex supervisor
监督；本地 commit 后 supervisor 审查与 remote 发布（push/PR/合并）
在其后进行。交付 `tools/ops/production_drift_watch_alert_task.py`：
既有 M14-127 drift-watch 报告目录与 M14-135 告警分发 CLI 之间的
fail-closed 调度桥（**零计划任务安装/改动、零生产执行、零真实
webhook；M14-127/129/135 工具与 VBS/计划任务语义零触碰**）。默认
plan 只读零网络零子进程零写入：从工件目录（默认 = M14-133 单一事
实源常量；`--report` 精确单份覆盖、与 `--artifacts-dir` 显式同给
拒绝）fail-closed 选中唯一最新合法 execute 模式报告——校验**同一
实现对象复用** M14-135 `load_drift_report`/`validate_drift_report`
（`is` 锁定）、路径安全复用 M14-133 `reject_path_problems`；候选
stamp 非真实日历时刻拒绝；**最新候选 malformed/plan/schema 破损 →
拒绝且绝不回退更旧报告**（过期 drift=true 结论绝不冒充最新证据分
发）；目录缺失/非目录/零候选/`..`/symlink 拒绝。drift 判定只依据
报告布尔：drift=false → exit 0 + skipped-no-alerts（plan/execute
双路零网络零台账、execute 不构造子进程）；plan 且 drift=true →
exit 3 + stdout 精确 SHA-256 + dispatch-would-be-required（socket+
subprocess 双阻断下照常）。execute 三重门禁（`--execute` + 精确
短语 `EXECUTE PRODUCTION DRIFT WATCH ALERT TASK`（四工具短语互不
通用交叉 pin）+ `--secret-file` 存在性预检；plan 带 secret 拒绝）
先于一切读取与构造；移交经结构性白名单门（GatedDispatchRunner
逐 token 校验、M14-135 自有确认短语收尾）到既有 M14-135 CLI，退出
码原样透传（duplicate-dispatch/分发失败透传 2；幂等与 sanitized
台账全由 M14-135 承担），墙钟 300s 超时 fail-closed；stdout
`redact_secrets` 终防线 + 子进程回显逐行预脱敏，绝无 URL/token/
绝对本地路径。同步交付聚焦契约测试 `services/api/tests/
test_production_drift_watch_alert_task.py`（29 项，纯合成 fixtures
+ 注入 FakeRunner——零真实子进程零网络）+ 证据
`docs/evidence/m14-137-drift-watch-alert-readiness/README.md` +
`tools/ops/README.md` M14-137 段与三台账条目。验证：新测试 29
passed；邻居回归六套合跑 385 passed（M14-127 96 + M14-129 82 +
M14-133 47 + M14-135 127 + M14-136 4 + 新 29，canonical venv）；
ruff（默认 + F,E9）/py_compile/`git diff --check` 全过；新增行秘
密扫描 0 命中。诚实边界：零调度集成（drift=true 自动触发分发属后
续 supervisor 获准切片）、真实 M14-135 子进程与真实 webhook（TLS
面）未在本切片实证、不证明 alert delivery 生产就绪或真实送达；
`production_ready=false` 不变，release-approval 仍是 human-only 门。
R1 返工：基座同步 rebase 至 PR #225 merge（f530ac38），并补 scandir OSError/PermissionError → 固定 reason artifacts-dir-unreadable 的 fail-closed 收敛与回归测试（异常文本/本地路径零外泄；新套件 29 项）。

**M14-138 Harmony current-main 模拟器恢复与 auth/login 回归收口（verification/docs-only 切片，PASS）**：worktree `m14-138-harmony-current-main-regression`，分支 `harmony/m14-138-current-main-regression`，基于 main `5eba63bcb3fb1056a6c12764373ab197a21487e2`（PR #224 merge）。闭合 M14-126 两项遗留（模拟器目标消失 + focus_window_unreadable）：Pura 90 实例受支持启动器恢复（boot completed=true，API 24）；release build 通过（unsigned HAP 220,008 bytes，SHA256 `8F5797869F1E3275B885E0B8C439A2483362850A6CD309A401235C900CF08A31`）；auth smoke attempt 1 一次性通过（12 stage = 11 ok / 0 failure / 1 预期 auth_phase_skip not_run，7/7 契约，0 warnings/request/toolchain failures，cleanup + uninstall 完成，attempt 2 未消耗）；pytest 524 passed / 1 skipped + mock 契约 81/81。边界：unsigned/模拟器/loopback 口径不变，不构成签名/真机/生产就绪，`production_ready=false` 不变。详见 `docs/evidence/m14-138-harmony-current-main-regression/README.md`。


**M14-136 Production Drift Watch 告警分发回环运行时闭环（测试/docs-only 切片）**：worktree
`m14-136-drift-watch-alert-runtime`，分支
`ops/m14-136-drift-watch-alert-runtime`，基于 main
`606d8239ad4ff1bdd48d447cbce700dd54b468db`（PR #223 merge =
M14-135 合入），实现者执行、Codex supervisor 监督；本地 commit 后
supervisor 审查与 remote 发布（push/PR/合并）在其后进行。**零工具
源码改动**（M14-135 fail-closed 语义零触碰），新增黑盒运行时集成
测试 `services/api/tests/test_production_drift_watch_alert_dispatch_runtime.py`（4 项，模板
对齐 M14-121）闭合 M14-135「真实 HTTP 交换未实证」边界：真实 CLI
子进程（`--allow-loopback-http --execute --confirm "EXECUTE
PRODUCTION DRIFT WATCH ALERT DISPATCH"`）+ 本机 ephemeral 回环接收
器（127.0.0.1 动态端口、用毕即关）+ 合成 drift=true/false M14-127
execute 模式报告 + 临时 secret JSON，实证真实 2xx 交换（恰一次
POST、零重试、头契约内存逐项核对、线上 body SHA-256/字节数与
dispatch 报告登记值逐字节对账、源报告 SHA-256 独立重算对账、payload
固定词汇、投毒 report detail 绝不上线/入档）、sanitized 工件
（drift-dispatch-ledger.jsonl 恰一行 16 键、dispatch-*.json/.md 恰
各一份；token/完整 URL/127.0.0.1 字面量/接收器路径/绝对本地路径/
投毒 detail 绝不入任何落盘工件与子进程 stdout/stderr）、幂等重复
拒绝（exit 2 + duplicate-dispatch + 零重发 + 零追加）、fail-closed
回环门（不加旗标 → exit 2 + scheme-not-https + 零请求 + 零工件）
与 drift=false 无告警路径（exit 0 + skipped-no-alerts + 接收器零
请求 + 台账零触碰）。全程零外部端点/DNS 主机名/生产服务/Docker/
调度器/DB/MinIO/语音/设备/真实 secret 接触；无法绑定回环的环境整套
skip 而非假通过。同步交付证据
`docs/evidence/m14-136-drift-watch-alert-runtime/README.md` +
`tools/ops/README.md` M14-136 段 + 三台账条目。验证：新测试
4 passed；邻居回归 M14-135 契约 127 + M14-119/121（76+3）+
M14-127/129/133（96+82+47），七套合跑 435 passed（canonical
venv）；ruff（默认 + F,E9）/py_compile/`git diff --check` 全过；
新增行秘密扫描 0 命中。诚实边界：回环 ≠ 生产 webhook——TLS 面仍未
实证、首次真实外发仍留待 supervisor 获准窗口、drift=true 调度集成
仍缺位；`production_ready=false` 不变，release-approval 仍是
human-only 门。

**M14-135 Production Drift Watch 告警分发第一片（工具/测试/文档切片）**：worktree
`m14-135-drift-watch-alert-dispatch`，分支
`ops/m14-135-drift-watch-alert-dispatch`，基于 main
`c55f915ffce8baf830f75d40ae9a83062bcc4917`（PR #222 merge = M14-134
证据合入），实现者执行、Codex supervisor 监督；本地 commit 后
supervisor 审查与 remote 发布（push/PR/合并）在其后进行。交付
`tools/ops/production_drift_watch_alert_dispatch.py`（单文件、纯标准
库、零第三方依赖、零子进程、零 Docker 采集、零 env 读取）+ 契约测试
`services/api/tests/test_production_drift_watch_alert_dispatch.py`
（127 项，全部合成临时 fixtures + 注入 FakeTransport/FakeClock——零
真实网络、零真实端点接触）+ `tools/ops/README.md` M14-135 段 + 证据
`docs/evidence/m14-135-drift-watch-alert-dispatch/README.md` + 三台账
条目。功能：关闭「drift=true 告警送达未实证」缺口的第一个有界部分
（**工具就绪 only，零调度集成，不宣称 alert delivery 生产实证**）——
恰一份既有 M14-127 execute 模式 drift-watch JSON 报告 → 严格校验
（文件名白名单 drift-watch-YYYYMMDD-HHMMSS.json、身份/schema 精确
匹配、**plan 源报告恒拒绝绝不猜测**、UTC 时间戳形态 + ended>=started、
文件名时间戳交叉校验 [stamp, stamp+2s] 与 M14-133 容差同值、config
project/锚点形态、counts↔checks、drift↔(fail>0)、drift_reasons 固定
词汇封闭集合（M14-127 evaluate_drift 全部 11 前缀 × 服务域逐项枚举，
越域一律拒绝）+ 非空⟺drift + 条数硬顶 64）→ **分发判定唯一依据报告
自身 drift 布尔（绝不重判 Docker 状态或漂移）**：drift=true 才经单一
通用 HTTPS webhook 分发；drift=false → skipped-no-alerts（exit 0、
零网络、零台账）。安全面**同一实现对象复用 M14-119**
（validate_webhook_url/load_webhook_secret/RealTransport/RealStore/
RealClock/write_report_files/ensure_output_dir_safe 直接 import，契约
测试逐一 `is` 锁定——绝不平行第二策略）：execute 三重门禁
（--execute + 精确短语 "EXECUTE PRODUCTION DRIFT WATCH ALERT
DISPATCH" + --secret-file，缺一/近似即 exit 2 且零 Transport 构造）、
secret 仅操作者 gitignored JSON 且 URL/token 绝不回显/入档、SSRF
fail-closed（生产恒 https；http 仅显式 test-only 回环旗标）、payload
版本化固定词汇有界（仅报告身份/project/drift/counts/reason codes +
截断计数；绝无日志/env/URL/token/容器体/DB URL/绝对路径/detail 文本；
16384 字节硬顶复检）、独立幂等台账 drift-dispatch-ledger.jsonl（成功
后原子追加；行 schema **全字段严格校验**（16 键精确 + 类型/值域/
固定词汇——双 sha256 指纹、stem/dispatch_id 闭式、严格 UTC 真实
时刻、counts/drift/reasons 计数/http 200..299/payload 界逐字段，
bool 绝不冒充 int；supervisor R1 修正）；同报告 SHA-256 重复在发送
之前拒绝；他工具台账行拒绝；
失败恒 failed 绝不入台账绝不报 sent；成功后台账写失败 →
sent-ledger-unrecorded 可见 + exit 2 绝不谎报）、报告工件防碰撞 +
symlink 拒绝 + redact 终防线。本切片开发期零 Docker/零调度器/零生产
接触、零真实 secret、零外部端点（含回环接收器——全部 execute 路径经
注入 FakeTransport 锁定；真实分发 supervisor-only）。验证：新契约测试
127 passed（含 supervisor R1 修正的台账行全字段严格 schema 44 项
聚焦测试）+ 邻居回归（M14-119 双套 + M14-127 双套 + M14-133）304
passed（六套合跑 431，canonical venv）；ruff All checks passed（含
ISC/FURB 规则集）；py_compile 通过；`git diff --check` 干净；新增/
修改行秘密扫描 0 命中。诚实边界：本切片只是 alert delivery 工具就绪
第一片——不证明 alert delivery 已生产实证、不证明调度集成、不证明
端到端告警闭环；`production_ready=false` 不变，release-approval 仍是
human-only 门；Harmony M14-126 attempt 2 继续 BLOCKED（hdc targets
空、127.0.0.1:5555 不可达），不得虚构通过。

## 前一任务（M14-134 M14-133 Production Drift Watch 历史审计 supervisor 真实执行结果回填——已随 PR #222 合并 main `c55f915ffce8baf830f75d40ae9a83062bcc4917`）

**M14-134 M14-133 Production Drift Watch 历史审计 supervisor 真实执行结果回填（docs-only 切片）**：worktree
`m14-134-drift-watch-history-evidence`，分支
`docs/m14-134-drift-watch-history-evidence`，基于 M14-133 本地分支末
commit `e21b373f555ed071e015f309a9f0e866af8779a1`（tree
`57de1a598917de75afe7efdd00aaa93034979545`，本地 `git rev-parse`
复核，与远端 main PR #221 merge
`f0cf6f379e25b6a93d6d46fe97786a559f58c27e` 内容一致——本地 parent
为 `a58e808`（PR #220 merge），不是 f0cf），实现者执行、Codex
supervisor 监督；本地 commit 后 supervisor 审查与 remote 发布
（push/PR/合并）在其后进行。零代码、零测试语义、零生产/零调度器/
零 Docker/零 DB/MinIO/零语音/零 secret/零设备接触；不触网（远端与
审计事实由 supervisor 提供、按事实引用）。仅修正 M14-133 evidence
与台账中「真实历史执行待 supervisor 完成 / 预估 4 on-slot + 1
manual」等过时表述（开发期事实不改写：实现者仅运行过 `--help`、
未执行真实审计本体），以证据 README §7 dated addendum（Supervisor
audit result）回填 supervisor 只读审计实测：7 份 drift-watch JSON
全部 valid（7 valid / 0 invalid）；1 份 03:57 UTC manual/off-slot
报告显式 excluded（reason=`manual-off-slot`，绝不静默丢弃）；入选
6 个连续自然 PT15M slot（2026-09-25 04:30/04:45/05:00/05:15/05:30/
05:45 UTC）0 missing slot、0 duplicate、0 drift、全部 clean；API/Web
digest 全部锚定 M14-124 批准值（API
`sha256:c99e28c905208bffbc1576f0c5c9e042af18fd356881cee967078ee38323781f`、
Web
`sha256:d596f0c726ab690359b196a3c3911f9842b94218b4361ee452413d420a38194b`）；
两次独立运行审计 JSON SHA256 完全一致
（`C64CFE2C4697E21666B8B9CBA321ED72D2E735D84C6C592E3CB1E0B0ECCC2263`）。
PR #221 合并事实一并回填：merge
`f0cf6f379e25b6a93d6d46fe97786a559f58c27e`（merged_at
2026-09-25T06:13:11Z）、PR head
`670e5b5dd84bd3fdcb222176c3e34a6fde7becc4`、PR CI run `36101621067`
5/5 success、合并后 main CI run `36101886265` 5/5 success（总时长
4m53s）。修改文件（5）：证据
`docs/evidence/m14-133-drift-watch-history/README.md`（§7 addendum
+ 过时表述修正）、`docs/PROJECT_STATUS.md`、`docs/ROADMAP.md`、
`docs/CHANGELOG.md`（各 M14-134 条目 + M14-133 过时表述修正）、
`tools/ops/README.md`（M14-133 段单句最小更新）。诚实边界不变：
历史审计不证明 production readiness、长期稳定性、跨重启存活、
无人值守可靠性或 drift=true 告警送达；`production_ready=false`
不变，release-approval 仍是 human-only 门；Harmony M14-126
attempt 2 继续 BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），
不得虚构通过。验证（docs-only）：pytest
`test_r1_docs_commit_wording_sweep` +
`test_workflow_actions_runtime.py` 14 passed（canonical venv）；
`git diff --check` 干净；新增/修改行秘密扫描 0 命中。

## 前一任务（M14-133 Production Drift Watch 历史审计器——已随 PR #221 合并 main `f0cf6f379e25b6a93d6d46fe97786a559f58c27e`（本地末 commit `e21b373`，tree `57de1a598917de75afe7efdd00aaa93034979545` 与 merge 内容一致）；supervisor 真实历史审计结果由 M14-134 回填）

**M14-133 Production Drift Watch 历史审计器（工具/测试/文档切片）**：worktree
`m14-133-drift-watch-history`，分支 `ops/m14-133-drift-watch-history`，基于
main `a58e8086eb415de200cbfe2a2cb7cd8b410fdc54`（PR #220 merge = M14-132
三次自然轮证据合入；本地 `git rev-parse origin/main` 同 SHA 复核一致），
实现者执行、Codex supervisor 监督；本地 commit 后 supervisor 审查与
remote 发布（push/PR/合并）在其后进行（review/push/PR/CI/merge 全部
supervisor-only；PR #221 已由 supervisor 合并 main
`f0cf6f379e25b6a93d6d46fe97786a559f58c27e`，merged_at
2026-09-25T06:13:11Z，PR head
`670e5b5dd84bd3fdcb222176c3e34a6fde7becc4`，PR CI run `36101621067`
与合并后 main CI run `36101886265` 均 5/5 success（后者总时长
4m53s）；其 CI R1 曾触发本 docs-wording 修复 commit——实现
commit 之后的第二个本地 commit）。零生产/零调度器/
零设备 mutation：零 Docker、零 compose、零 Task Scheduler 接触（连只读
查询也未执行）、零服务进程启停、零 DB/MinIO/语音/secret/env 访问；对
canonical gitignored 真实 drift-watch 工件仅开发早期只读 schema 理解
（1 份 JSON 结构阅读，内容未复制进 tracked 文件）；对真实工件的审计
本体执行仅 `--help` plan 级调用（开发期事实，不改写），真实历史审计
为 supervisor review 后的显式步骤——已执行完毕，结果由 M14-134
回填（证据 README §7：7 JSON 全 valid、6 个连续 PT15M slot 0 缺失
0 重复 0 drift 全 clean、digest 锚定 M14-124 批准值、两次运行
JSON SHA256 一致）。交付：① `tools/ops/production_drift_watch_history.py`——
M14-127 单轮报告 → 确定性历史审计（单文件、纯标准库、零子进程/零网络/
零 env 读取/零墙钟）：文件名严格白名单 `drift-watch-YYYYMMDD-HHMMSS.json`（工具产物，不入库）
（伴生 .md/plan-*.json 只计数，traversal 与 symlink 组件 fail-closed
拒绝，symlink 报告计 invalid）；严格 schema 校验（tool/milestone/mode/
schema_version 精确匹配、UTC 时间戳形态、config.anchors api/web tag+
sha256 digest、counts 与 checks 实际计数一致、drift 与失败检查数一致）
+ 文件名 UTC 时间戳对 started_at_utc 交叉校验（[stamp, stamp+2s] 容差，
匹配 M14-127 先取 stamp 后取 started_at 的实现序）；scheduled-run 选择
（minute 00/15/30/45 且 second 00-30 入选，manual/off-slot 可见 excluded
绝不静默删除）；PT15M slot 审计（仅首末入选 slot 闭区间、缺失显式列出、
绝不外推、期望数超 10000 硬顶 fail-closed）；重复 started_at/同 slot
双跑/drift=true/API/Web expected+running digest 双通道跨报告一致性与
锚定检测；最长连续 clean streak（相邻入选 clean 报告 slot 恰差一个
PT15M 才延续）；确定性 JSON+MD 审计报告（固定文件名
drift-watch-history.json/.md，同输入逐字节可复现，原子写 tmp+fsync+
os.replace，redact_secrets 终防线，逐报告 runs 索引 5000 硬顶有界，
绝不含绝对路径）；exit 0 仅当选中报告全部 valid 且 clean、无重复、无
缺失 slot、digest 锚点三重稳定，零 valid/零 selected 恒为发现，审计
发现诚实落盘后 exit 2，参数/路径/写失败 exit 2 零输出。② 契约测试
`services/api/tests/test_production_drift_watch_history.py`（47 项，全部
合成临时 fixtures）：结构契约（AST import 白名单+源码 forbidden
tokens）、快乐路径、scheduled 选择边界（second 30/31）、13 类 schema
拒绝参数化、文件名时间戳容差边界、重复/drift/digest 不一致、路径与
symlink 拒绝（真实文件面）、确定性逐字节复现、无绝对路径、redact
单元契约、报告 schema 键契约。③ 文档：`tools/ops/README.md` M14-133
段（含精确安全边界）、证据 `docs/evidence/m14-133-drift-watch-history/
README.md`（实现/命令/合成-only 验证/诚实边界/变更清单）。验证：新
契约测试 47 passed + 邻居回归 test_production_drift_watch.py 96 +
test_production_drift_watch_task.py 82（合计 178 passed）；ruff All
checks passed；py_compile 通过；`git diff --check` 干净；新增行秘密
扫描 0 命中；post-commit worktree clean。诚实边界：历史审计不证明
production readiness、长期稳定性、跨重启存活或 drift 告警送达；
`production_ready=false` 不变，release-approval 仍是 human-only 门；
真实历史执行由 supervisor 完成（结果由 M14-134 回填，见证据
README §7），Harmony M14-126 attempt 2 继续
BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），不得虚构通过。

## 前一任务（M14-132 M14-129 drift watch 三次连续自然调度轮证据回填——已随 PR #220 合并 main `a58e8086eb415de200cbfe2a2cb7cd8b410fdc54`；production drift watch 历史审计由 M14-133 接续）

**M14-132 M14-129 drift watch 三次连续自然调度轮证据回填（docs-only 切片）**：worktree
`m14-132-m129-drift-watch-natural-runs`，分支
`docs/evidence/m14-132-m129-drift-watch-natural-runs`，基于 main
`7f2a52863cea627a9e80c2dc9eabc41bfa40e63c`（PR #219 merge = M14-131
证据合入；canonical 与 origin/main 同 SHA 复核一致，未跟踪 canonical
`.claude/`（本机证据，不入库） 未触碰），实现者执行、Codex supervisor 监督。零代码、零
测试、零配置、零 CI、零调度器、零 Docker、零生产服务/DB/MinIO/语音/
secret/设备变更；不运行 drift watcher 或 scheduler、不触发任务，对
计划任务仅 PowerShell 只读查询，对 gitignored 工件只读核验。回填
事实：① 计划任务 `AIOS-Production-Drift-Watch` 只读查询：State=Ready、
LastRunTime=2026-09-25 13:00:01 +08:00（= 第三轮 started_at）、
LastTaskResult=0、NumberOfMissedRuns=0、NextRunTime=13:15:00 +08:00
——三个已过槽位无缺失、末轮成功。② 三轮自然性：零 `schtasks /Run`、
`/Change`、`/End`，零任务重装/卸载，零 Docker mutation、零容器/生产
服务重启，零生产部署，零手动 execute；三份报告 `started_at_utc` 恰为
三个 PT15M 槽位各 +1 秒（04:30:01Z/04:45:01Z/05:00:01Z = 本地
12:30:01/12:45:01/13:00:01 +08:00），单轮历时约 1 秒。③ 三份自然轮
报告（canonical gitignored `.verify/artifacts/m14-127-production-drift-watch/`（本机证据，不入库），
`stat`+`sha256sum` 独立重算）：JSON 各 11023 bytes——043001 SHA-256
`5A6FA1BA…A80E`（12:30 轮，与 M14-131 回填值逐字节一致）、044501
`36EE9147…0934`（12:45 轮）、050001 `543E091F…3BD7B`（13:00 轮），
伴生 MD 各 5762 bytes；三轮均 `drift=false`、`drift_reasons=[]`、
28 pass / 0 fail、七服务 healthy/running。④ API/Web 镜像锚点三轮
恒定且三重一致（运行 image_id、tag 本地解析 digest、expected_digest），
digest 恰为 M14-124 已批准发布值（API
`sha256:c99e28c905208bffbc1576f0c5c9e042af18fd356881cee967078ee38323781f`、
Web
`sha256:d596f0c726ab690359b196a3c3911f9842b94218b4361ee452413d420a38194b`）。
诚实边界：三轮连续自然成功仅证明任务已安装 + 45 分钟观测窗口内三
个连续 PT15M 槽位自然调度端到端 ok——不证明长期稳定性、不证明夜间
无人值守可靠性、不证明跨日/跨重启持续调度可靠性、不证明 drift=true
告警路径，不构成 `production_ready` 宣称，不解除任何 release gate，
`production_ready=false` 不变；Harmony M14-126 attempt 2 继续
BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），不得虚构通过。
验证（docs-only）：markdown 结构 sanity + 秘密扫描 0 命中 +
`git diff --check` 干净，不运行 pytest。证据
`docs/evidence/m14-132-m129-drift-watch-natural-runs/README.md`。

**M14-131 M14-129 真实安装与首轮自然调度证据回填（docs-only 切片）**：worktree
`m14-131-m129-production-install-evidence`，分支
`docs/m14-131-m129-production-install-evidence`，基于 main
`a12b2acb69d8c8cb5cc91a3fc1a730f846f9516f`（PR #218 merge = M14-130
台账回填合入；canonical 与 origin/main 同 SHA 复核一致，未跟踪
canonical `.claude/`（本机证据，不入库） 未触碰），单 local commit，不 push、不开 PR、
不合并（supervisor 只监督验收）。零代码、零测试、零配置、零 CI、
零调度器、零 Docker、零生产服务/DB/MinIO/语音/secret/设备变更；
不运行 drift watcher 或 scheduler，对 gitignored 工件只读核验。
回填的 supervisor 已验证事实：① 前置——M14-130 docs-only feature
commit `f6e8c265cdbf0189ccc1090d312db0b48bec1492` 已随 PR #218 合并
为 `a12b2acb69d8c8cb5cc91a3fc1a730f846f9516f`（本地 git parents
复核一致），PR CI run `36093021969` 与合并后 main CI run
`36093610080` 五项 job 全部 success；② 真实安装——2026-09-25，
supervisor 在 canonical 以非提升 shell（PowerShell 角色检查
`ElevatedAdministrator=False`）执行
`.venv\Scripts\python.exe tools/ops/production_drift_watch_task.py
install --confirm "EXECUTE PRODUCTION DRIFT WATCH SCHEDULER CHANGE"`
exit 0，安装后 manager status=installed/exact-owned（Action/
Arguments/cwd/Hidden/触发器/PT15M 间隔/PT10M 时限逐项匹配，
M14-129 未实证的 TimeTrigger/Repetition/StartBoundary 注册后归一化
随之获得真实安装实证）；③ 首轮自然调度——安装后基线 LastRunTime
1999-11-30、LastTaskResult 267011（0x41303 从未运行）、NextRunTime
2026-09-25 12:30:00 +08:00、NumberOfMissedRuns 0；零 `schtasks
/Run`、`/Change`、`/End`、零 Docker mutation、零容器/生产服务重启、
零手动 execute，任务于 2026-09-25 12:30:01 +08:00 自然执行：
LastTaskResult=0、NextRunTime 12:45:00 +08:00、
NumberOfMissedRuns=0，事后只读 status 仍 installed/exact-owned；
④ 自然轮报告（canonical gitignored
`.verify/artifacts/m14-127-production-drift-watch/`）（本机证据，不入库）——JSON 11023
bytes / SHA-256
`5A6FA1BAC85772BA6B793BA3792E92FBF0D508C9A220FCF7623F853DEB53A80E`、
MD 5762 bytes / SHA-256
`8405AA9391AE9F2788FC54794C679ED8885A2E869F733BF90CE4168ACA244AED`；
started_at_utc=2026-09-25T04:30:01Z、ended_at_utc=2026-09-25T04:30:02Z、
drift=false、28 pass / 0 fail（1 collector + 七服务×3 + 两锚点×3）、
七服务 healthy，API/Web 运行 tag、运行 image ID、锚点 tag 本地解析
三重一致，digest 恰为 M14-124 批准值
`sha256:c99e28c905208bffbc1576f0c5c9e042af18fd356881cee967078ee38323781f` /
`sha256:d596f0c726ab690359b196a3c3911f9842b94218b4361ee452413d420a38194b`。
本切片独立复核：`wc -c` + `sha256sum` 重算与监督者给定值逐字节一致、
30 项 JSON 事实断言全过。修正：M14-129/M14-130「安装需提升令牌」的
早期推论由 2026-09-25 本机非提升实测作为后观测事实修正（仅陈述本机
实测、不宣称普遍 Windows 行为；M14-06 LogonTrigger 任务需提升的实证
不受影响）——`tools/ops/README.md` install 注释与段末状态已更新，
M14-129 证据 README 以 §7 dated addendum 区分历史与后观测（§1–§6
原文不动），M14-130 既有台账条目保持历史原样。诚实边界：**一轮自然
成功仅证明任务已安装 + 首轮自然调度端到端 ok**——不证明长期稳定性、
持续调度可靠性、机器/Docker 重启或仓库重建后仍生效，不构成
production readiness 宣称、不解除任何 release gate；
`production_ready=false` 不变；uninstall/回滚路径仍只有契约测试覆盖。
Harmony M14-126 attempt 2 继续 BLOCKED（hdc targets 空、
127.0.0.1:5555 不可达），本切片零移动端动作，不得虚构通过。验证
（docs-only）：工件只读复核 + JSON 事实断言 30 项全过 + markdown
结构 sanity + 新增文本秘密扫描 0 命中 + `git diff --check` 干净，
不运行 pytest。

**M14-130 M14-129 进度台账回填（docs-only 切片）**：worktree
`m14-130-m129-ledger-backfill`，分支
`docs/m14-130-m129-ledger-backfill`，基于 main
`44a5a69ff59acf28cd68531943b8ec45fe8ea88e`（PR #217 merge =
M14-129 合入，本地 git 全 SHA 复核一致，精确基点 = 当前 HEAD），
单 local commit，不 push、不开 PR、不合并（supervisor 只监督验收）。
M14-129（PR #217）功能切片在原任务书边界下刻意禁改三本台账，合并
前后两轮 CI 五项全绿；本切片单独补账：零代码、零测试变更、零生产/
调度器/设备执行，仅把已验收事实回填本文件、ROADMAP 与 CHANGELOG。
**回填的 M14-129 事实——Production Drift Watch 计划任务 readiness
管理器**（feature commit
`0e596cea2e67ffac1be285fb84b0cc458ae77b21` 已随 PR #217 合并
main，merge commit
`44a5a69ff59acf28cd68531943b8ec45fe8ea88e`，本地 git 可验证；PR
CI run `36091600466` 五项 job 全部 success，merge 后 main CI run
`36091865061` 五项 job 全部 success）：交付
`tools/ops/production_drift_watch_task.py`、
`tools/ops/run_production_drift_watch_silent.vbs`、契约测试
`services/api/tests/test_production_drift_watch_task.py`、证据
`docs/evidence/m14-129-production-drift-watch-task/README.md` 与
`tools/ops/README.md` M14-129 段。任务身份
`AIOS-Production-Drift-Watch`（URI
`urn:aios:m14-129:production-drift-watch`）；就绪契约 PT15M 重复
间隔 > PT10M 执行时限 > 330s 最坏情形只读 drift-watch 子进程预算、
Hidden、StartWhenAvailable、IgnoreNew、电池启/不禁、
InteractiveToken + LeastPrivilege；VBS 从自身位置解析 repo 路径并以
canonical .venv Python 调用 production_drift_watch.py --execute
--confirm "EXECUTE READ-ONLY PRODUCTION DRIFT WATCH"；manager
mutation 短语 `EXECUTE PRODUCTION DRIFT WATCH SCHEDULER CHANGE`；
结构性 schtasks 白名单——仅全量列表查询、固定名 XML 查询、精确
/Create /TN 固定名 /XML 单临时文件、精确 /Delete /TN 固定名 /F，
绝不 /Run、/Change、/End 或 force-create。验证（实现者与
supervisor 独立双复核）：五个相关套件合计 387 passed / 0 skipped
（新任务 82、drift watch 96、监控管道任务 79、审计归档任务 53、
语音 sidecar 看护 77）；ruff / py_compile / `git diff --check`
全过、秘密扫描零真实命中、post-commit worktree clean。诚实边界：
M14-129 是 readiness only——未执行真实 schtasks、未安装/卸载/注册
任务、未自然调度、未运行 drift watch、未接触生产、未证明持续监控；
readiness 未安装、生产监控未在线；TimeTrigger/Repetition/
StartBoundary 注册后规范化在真实安装前仍未验证。下一步：supervisor
应先运行 M14-129 canonical 只读 status/plan acceptance；真实 Task
Scheduler 安装需提升令牌，仍是单独的显式受限步骤。Harmony M14-126
attempt 2 继续 BLOCKED（hdc targets 空、127.0.0.1:5555 不可达），
不得虚构通过。本切片验证（docs-only）：markdown 结构 sanity +
新增文本秘密扫描 0 命中 + `git diff --check` 干净，不运行 pytest。

**M14-128 M14-126/M14-127 进度台账回填（docs-only 切片）**：worktree
`m14-128-m126-m127-ledger-backfill`，分支
`docs/m14-128-m126-m127-ledger-backfill`，基于 main
`cb0f683ee8bad6bc7b48a2e239c03a961ceb2ba6`（PR #215 merge = M14-126
证据合入，本地 git 全 SHA 复核一致，精确基点 = 当前 HEAD），单 local
commit，不 push、不开 PR、不合并（supervisor 只监督验收）。M14-127
（PR #214）与 M14-126（PR #215）的功能/证据切片在原任务书边界下刻意
禁改三本台账，两轮合并后 main CI 均五项全绿；本切片单独补账，恢复
PROJECT_STATUS 唯一进度真相源地位：零代码、零测试变更、零生产/设备
执行，仅把两切片已验收事实（commit/PR/CI run、交付物、验证数字、
真实执行结论、诚实边界）回填进本文件、ROADMAP 与 CHANGELOG，并登记
下一步——M14-129 需先设计/评估将 production drift watch 从单轮快照
接入周期只读监控的调度与预算边界；Harmony 设备链路继续等待模拟器
目标恢复后重跑 attempt 2，不得虚构通过。验证（docs-only）：markdown
结构 sanity + 新增文本秘密扫描 0 命中 + `git diff --check` 干净，
不运行 pytest。

**M14-127 Production Drift Watch 只读工具与契约测试（工具/测试/文档
切片，合并收口回填 2026-09-25）**：交付
`tools/ops/production_drift_watch.py`（只读校验生产栈是否仍锚定
M14-124 已批准发布镜像：七 compose 服务存在/健康 + 七容器
state/health + API/Web 运行 tag、运行 image ID、锚点 tag 本地解析
三重比对；digest 取不到恒判 drift；fail-closed——`--execute` +
精确确认短语 `EXECUTE READ-ONLY PRODUCTION DRIFT WATCH` 门禁、
子进程三只读形态白名单、无 shell=True、零网络、零 env 读取，AST
契约锁定；报告 JSON+MD 原子写 gitignored 目录、写盘前
redact_secrets 终防线）+ 契约测试
`services/api/tests/test_production_drift_watch.py` +
`tools/ops/README.md` M14-127 段 + 证据
`docs/evidence/m14-127-production-drift-watch/README.md`。真实只读
execute（2026-09-25T02:40:25Z）：**drift=false，检查 28 pass /
0 fail**；7/7 服务 healthy；API `aios/api:m14-124-production`
运行 tag、运行 image ID、tag 本地解析三重匹配 M14-124 锚点（digest
`sha256:c99e28c905208bffbc1576f0c5c9e042af18fd356881cee967078ee38323781f`），
Web `aios/web:m14-124-production` 同样三重匹配（digest
`sha256:d596f0c726ab690359b196a3c3911f9842b94218b4361ee452413d420a38194b`）。
验证：新增契约测试 96 passed；聚焦回归 382 passed；ruff /
py_compile / `git diff --check` 全过。**合并收口：feature commit
`27d284d4b0a006d6dd2cf129e96eb505df3d4185` 已随 PR #214 合并 main
（merge commit
`30f703ea50c50a9a4c9b459d4198cbff98442d43`，本地 git 可验证）；PR
CI run `36087928019` 五项 job 全部 success，merge 后 main CI run
`36088193876` 五项 job 全部 success。**诚实边界：单轮快照（无持续
调度、未接入 M14-14 监控管道）、只读检测器（发现漂移只产 exit 2 +
drift_reasons，绝不修复/重启容器）、不解除任何 release gate、零生产
容器 mutation，`production_ready=false` 不变。

**M14-126 Harmony current-main 回归证据（verification/docs-only 切片，
合并收口回填 2026-09-25；设备链路 BLOCKED）**：基于 main
`308b2bc`（PR #213 merge = M14-124 生产切换证据合入）对 current
main 真实重跑 Harmony 发布链，tracked 改动仅
`docs/evidence/m14-126-harmony-current-main-regression/README.md`。
结果：① release build 通过（exit 0，unsigned HAP 220,008 bytes，
SHA256
`9EFC6F06CEBCD46374538DD5B7CD155CF21A53FFB5415AB78B457B0DAEF94172`，
certutil 独立复核一致，无签名材料参与）；② 聚焦 pytest
`tests/harmony_release` 524 passed / 1 skipped；③ auth smoke
attempt 1（真实 execute/mutation）：主机侧 auth 契约 7/7 matched、
install/uninstall ok，但 `start` 两次 `focus_window_unreadable` 失败，
12 stage = 3 ok / 1 failed / 8 not_run（后续 stage 按设计
previous_step_failed，收尾卸载清理成功）；attempt 2 未消耗——复核
确认 `127.0.0.1:5555` 已不可达（hdc tconn Connect failed），按
"目标不可达即 blocked"规则停止。**最终口径：release build + 离线
契约测试 PASS；设备 auth/login UI 链路 BLOCKED（外部模拟器目标
离线），不构成设备回归通过；模拟器目标恢复后可重跑 attempt 2。**
未触碰生产 API/DB/MinIO/语音/容器/secrets；一次性 loopback 后端由
launcher finally 停止并确认结束。**合并收口：feature commit
`f8812934cd849648a44f834753776b62eb45de2f` 已随 PR #215 合并 main
（merge commit
`cb0f683ee8bad6bc7b48a2e239c03a961ceb2ba6`，本地 git 可验证）；PR
CI run `36087999829` 五项 job 全部 success，merge 后 main CI run
`36088372059` 五项 job 全部 success。**

**M14-124 生产切换与发布验收（证据/docs-only 切片）**：worktree
`m14-124-production-cutover-evidence`，分支
`ops/m14-124-production-cutover-evidence`，基于 main
`97bbe3c77cbb83c1532cdedaeb9d952a89b1a531`（PR #212 merge = M14-125
current-main 证据合入）。用户批准 build base
`684865d1212ca565182fd04edcb3f6a21c9ef88b`、docs-only main
`e14be369a4a80267dcaafd41f7475cd44e2166ed`、
API/Web 镜像 digest 与回滚锚 `m14-117-production` 后，生产仅重建
API/Web：`aios/api:m14-124-production` 与
`aios/web:m14-124-production` 均 healthy 且 digest 与审批一致。
切换后生产栈 7/7 healthy；Postgres、Redis、MinIO、LiveKit、SearXNG
未重建；FunASR/CosyVoice health 200 且未触碰。后验 7 endpoint 全
HTTP 200，Playwright desktop/mobile × `/`、`/login` `OVERALL=PASS`，
监控第二轮 34 ok / 0 warn / 0 critical，recovery dry-run 9/9 pin
matched、6/6 healthy，API/Web tail 200 无错误样行且
`leaked_keys=NONE`。官方 `release-readiness` required gates 10/10
pass、`release_ready=true`；`turn-tls=missing` 为 optional，结论仅覆盖
本机/LAN 生产形态，不宣称公网语音/TURN/TLS 就绪。既有
evidence-cockpit 按策略永不接收 release-approval，其
`production_ready=false` 是策略恒定值；不修改、不绕过，权威发布收口
以 `release-readiness` 为准。审批原文与机器转录审批均有 SHA256 锚，
canonical 55 个安全证据入 `SHA256SUMS`，数据库/上传对象/生产 env
原文不入库。验证（docs-only）：markdown 结构/链接 sanity + 新增文本
秘密扫描 0 命中 + canonical SHA256SUMS 55/55 OK + `git diff --check`
干净。证据 `docs/evidence/m14-124-production-cutover/README.md`。
同步更新 ROADMAP（M14-124 生产切换状态）与 CHANGELOG（M14-124 条目）。

**M14-125 current-main 发布证据刷新（证据/docs-only 切片）**：worktree
`m14-125-current-main-release-evidence`，分支
`ops/m14-125-current-main-release-evidence`，基于 main
`e14be369a4a80267dcaafd41f7475cd44e2166ed`（PR #211 merge = M14-124
证据合入，fetch 后 origin/main 全 SHA 复核一致，精确基点 = 当前
HEAD），单 local commit，push 分支并向 main 开 PR（任务书指令）。
M14-123 证据绑定执行基点 d7072fd，其后两轮 docs-only 合并（PR #210
M14-123 证据入库 → `684865d`、PR #211 M14-124 回填 → `e14be369`）
使代码绑定门相对合并头呈 docs-only 漂移，本切片按 supervisor 指令
真实重执行刷新：**ci-main** 归档 head e14be369 唯一 push/main run
**35992664886**（run_number 543，completed success，jobs 5/5 精确
集合全绿），按 `_eval_ci_main` 契约断言驱动程序化派生 canonical
`ci-main.json`（工具产物，不入库；`10849244…`，1203 bytes，raw 双响应归档）；
**release-check** 干净 e14be369 执行树从零隔离环境（uv venv 3.12.14
+ npm ci 411 packages，运行前 HEAD==e14be369 且 porcelain 空双核验
留痕）full 重跑 **all_green 10/10**（pytest **4555 passed / 33
skipped** in 277.38s，与 M14-123 恰 +0——docs-only 区间零测试面
变更的精确对账；一次性 SQLite + 临时 API 已收尾）；**provider-smoke
不重跑**，只读复用 M14-117 生产切换后真实三步冒烟聚合（与
M14-122/M14-123 同源同哈希 `029ee84f…`，生产栈未变、语义有效性
保持，原始时间边界 2026-09-23T23:29:35Z 显式保留，距本切片聚合
约 12 小时，窗口外状态不承诺）；**long-soak 不重跑**，同哈希
`d939c652…` 只读复用（窗口 2026-09-22→23 97 样本全 ok，早于生产
切换且在 m14-70 栈，如实呈现、不制造新窗口）；**evidence-cockpit**
6 个生产状态源 6/6 哈希 MATCH 复核后原样 staging（M14-83/M14-85/
M14-87 canonical 不改写；M14-117 切换后 preflight 5/5 作为语义支撑
事实引用——其 JSON 缺 `gate` 自声明按契约不能直接 stage，绝不手改
补字段），staged 10 文件外部逐字节复核 10/10 IDENTICAL，
**cockpit_ready=true、cockpit_blockers=[]、evaluator
pass=9/pending=0/blocked=0/missing=2/malformed=0/tampered=0
（release-approval not-staged human-only + turn-tls optional）**，
两 code-bound 门均 current（ci-main 内嵌头 / release-check flag
声明头）。**诚实边界：`release_ready=false` / `production_ready=
false` 恒不变——release-approval human-only 从未发生，本切片零审批
证据、不代拟、绝不合成；零生产触碰（零容器/DB/MinIO/语音/secrets
变更、零部署、零 provider/soak 重跑）。**验证：聚焦契约测试
**407 passed**（cockpit/release/provider 八套件，预建 basetemp 父
目录）+ ruff All checks passed + canonical SHA256SUMS **24/24 OK**
+ JSON 契约断言 **22 项全过** + 秘密扫描 **0 命中** +
`git diff --check` 干净。证据
`docs/evidence/m14-125-current-main-release-evidence/README.md`。
同步更新 ROADMAP（M14-125 状态更新）、CHANGELOG（M14-125 条目）与
PROJECT_STATUS 顶部任务结构（M14-124 移为次席）。

**M14-124 预审批生产构建证据回填（证据/docs-only 切片）**：worktree
`m14-124-preapproval-build-evidence`，分支
`ops/m14-124-preapproval-build-evidence`，基于 main
`684865d1212ca565182fd04edcb3f6a21c9ef88b`（PR #210 merge = M14-123
证据合入，fetch 后 origin/main 全 SHA 复核一致），单 local commit，
push 分支并向 main 开 PR（任务书指令）。回填对象是 supervisor 在
干净构建 worktree
`D:\AI Learning OS\ai-learning-os-worktrees\m14-124-production-build`
（detached @ `684865d`）完成的**审批前生产镜像构建**：API
`aios/api:m14-124-production` =
`sha256:c99e28c905208bffbc1576f0c5c9e042af18fd356881cee967078ee38323781f`、
Web `aios/web:m14-124-production` =
`sha256:d596f0c726ab690359b196a3c3911f9842b94218b4361ee452413d420a38194b`，
Web build arg `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000`
（loopback 部署口径先例）；构建全程未触碰运行生产栈、DB、MinIO、
语音引擎与 secrets，未 push 镜像仓库、未打 git tag。supervisor
独立对比 `m14-124-production` 与运行中的 `m14-117-production`：
每服务**运行时 Config/History/RootFS layers 逐项一致**，唯一差异
为 BuildKit identity/build ref 元数据与 image descriptor——运行时
等价（git 侧依据：`2619ea7..684865d` 17 文件全部在镜像输入面外，
11 docs + 3 测试 + 2 主机侧 ops 工具）与全新构建 provenance 锚
（实测 image Id 不同，非 re-tag）同时成立。本切片只读复核：两枚
新镜像本地 Id 与登记 digest 逐一一致；生产栈 7 容器全部 healthy
且仍运行 `m14-117-production`。证据 README 附**切换窗口检查单**
（8 步，未执行）与**回滚锚 `m14-117-production`**（镜像在库，
未演练）。**诚实边界：切换未发生、审批未发生——release-approval
hash-bound human-only 仍是唯一 required 发布门，本切片零审批证据、
不代拟；`release_ready=false` / `production_ready=false` 恒不变。**
验证（docs-only）：markdown 结构/链接 sanity + 新增文本秘密扫描
0 命中 + `git diff --check` 干净（零代码变更，不运行全量测试）。
证据 `docs/evidence/m14-124-preapproval-production-build/README.md`。
同步更新 ROADMAP（M14-124 状态更新）、CHANGELOG（M14-124 条目）与
PROJECT_STATUS 顶部任务结构（M14-123 移为次席）。

**M14-123 final-current 发布证据刷新（证据/docs-only 切片）**：worktree
`m14-123-final-current-release-evidence`，分支
`ops/m14-123-final-current-release-evidence`，基于 main
`d7072fdcd97b233a58386693e27bcd8288975cca`（PR #209 merge = M14-122
合入，精确基点 = 当前 HEAD——final-current 口径：证据基点即切片执行
基点，无中间合并漂移），单 local commit，push 分支并向 main 开 PR
（任务书指令）。M14-122 证据绑定执行基点 2b1c2dd，其 supervisor
合并轮引入 M14-121 真实测试文件（+3 回环运行时测试）后代码绑定门
相对合并头即 stale，本切片真实重执行收口：**ci-main** —— gh api
（本地代理 127.0.0.1:7892）归档核验 head d7072fd 唯一 push/main run
35972347264（run_number 539，conclusion success，5/5 job 精确集合
全绿，每 job head_sha==d7072fd），按 `_eval_ci_main` 契约断言驱动
程序化派生 canonical `ci-main.json`（工具产物，不入库；`d2a38c92…`，1202 bytes，raw
双响应归档，绝不手改 gate JSON）；**release-check** —— 干净 d7072fd
执行树从零隔离环境（uv venv 3.12.14 / 59 packages / npm ci 411
packages，运行前 HEAD/porcelain 双核验留痕）full 重跑 all_green=true
**10/10**（pytest **4555 passed / 33 skipped** in 281.16s，+3 对账
吻合；一次性 SQLite + 回环动态端口 62936 临时 API 已收尾 terminated；
e2e 5 步 1093ms）；**provider-smoke 不重跑** —— 只读复用 M14-117
生产切换后真实三步冒烟聚合（**与 M14-122 同源同哈希** `029ee84f…`，
564 bytes，generated 2026-09-23T23:29:35Z——生产仍运行
m14-117-production 栈、无新切换事件打破语义有效性，原始时间边界
显式保留）；**long-soak 不重跑** —— 同哈希 `d939c652…` 只读复用
（817 bytes，97 样本全 ok 窗口 2026-09-22→23，如实呈现该窗口早于
生产切换且在 m14-70 栈，不制造新 24h 窗口）；**evidence-cockpit**
—— docs 编辑前干净 HEAD 聚合，6 个生产状态源 6/6 哈希 MATCH 原样
staging（M14-83/M14-85/M14-87 canonical 不改写；M14-117 切换后
preflight 5/5 作为语义支撑事实引用——其 JSON 缺 `gate` 自声明按
契约不能 stage，绝不手改补字段），staged 10 文件 10/10 IDENTICAL
外部复核，**cockpit_ready=true、cockpit_blockers=[]、evaluator
pass=9 / pending=0 / blocked=0 / missing=2 / malformed=0 /
tampered=0**，两 code-bound 门均 current。**诚实边界：
release_ready=false / production_ready=false 恒不变——
release-approval human-only 从未发生，不触碰不代拟；turn-tls
optional 未 stage；生产仍运行 m14-117-production，本切片零生产
触碰零部署；代码绑定证据只对 d7072fd 时点成立。**验证：聚焦契约
测试 407 passed + ruff All checks passed + canonical SHA256SUMS
23/23 OK + JSON 契约断言 22 项全过 + 秘密扫描 0 命中 +
`git diff --check` 干净。证据
`docs/evidence/m14-123-final-current-release-evidence/README.md`。
同步更新 ROADMAP（M14-123 状态更新）、CHANGELOG（M14-123 条目）与
PROJECT_STATUS 顶部任务结构（M14-122 移为次席）。

**M14-122 current-main 发布证据刷新（证据/docs-only 切片）**：worktree
`m14-122-current-main-release-evidence`，分支
`ops/m14-122-current-main-release-evidence`，基于 main
`2b1c2dd4783166576f00faf5088e7391ab4cc173`（PR #206 merge = M14-119
合入，精确基点），单 local commit，不 push，待 supervisor（Codex）
复核。PR #205/#206 两轮真实代码/测试变更（M14-118 +43、M14-119 +76
契约测试）使 M14-116 @ 2619ea7 代码绑定证据 stale，本切片真实重执行
刷新：**ci-main** —— gh api 归档核验 head 2b1c2dd 唯一 push/main run
35952447109（run_number 533，conclusion success，5/5 job 精确集合
全绿，每 job head_sha==2b1c2dd），按 `_eval_ci_main` 契约断言驱动
程序化派生 canonical `ci-main.json`（工具产物，不入库；`e55e57f5…`，1188 bytes，raw
双响应归档，绝不手改 gate JSON）；**release-check** —— 干净 2b1c2dd
执行树从零隔离环境（uv venv 3.12.14 / 59 packages / npm ci 411
packages）full 重跑 all_green=true **10/10**（pytest **4552 passed /
33 skipped** in 275.77s，+119 对账吻合；一次性 SQLite + 回环动态端口
53843 临时 API 已收尾）；**provider-smoke 不重跑** —— 只读复用
M14-117 生产切换后真实三步冒烟聚合（`029ee84f…`，564 bytes，
generated 2026-09-23T23:29:35Z，m14-117-production 栈——切换后时点
源取代 M14-115 切换前聚合，哈希与 M14-117 README §10 登记逐字节
一致）；**long-soak 不重跑** —— 同哈希 `d939c652…` 只读复用（817
bytes，97 样本全 ok 窗口 2026-09-22→23，如实呈现该窗口早于生产
切换）；**evidence-cockpit** —— docs 编辑前干净 HEAD 聚合，6 个
生产状态源 6/6 哈希 MATCH 原样 staging（M14-83/M14-85/M14-87
canonical 不改写；M14-117 切换后 preflight 5/5 作为语义支撑事实
引用——其 JSON 缺 `gate` 自声明按契约不能 stage，绝不手改补字段），
staged 10 文件 10/10 IDENTICAL 外部复核，**cockpit_ready=true、
cockpit_blockers=[]、evaluator pass=9 / pending=0 / blocked=0 /
missing=2 / malformed=0 / tampered=0**，两 code-bound 门均 current。
**诚实边界：release_ready=false / production_ready=false 恒不变
——release-approval human-only 从未发生，不触碰不代拟；turn-tls
optional 未 stage；生产仍运行 m14-117-production，本切片零生产
触碰零部署；代码绑定证据只对 2b1c2dd 时点成立。**验证：聚焦契约
测试 407 passed + ruff All checks passed + canonical SHA256SUMS
23/23 OK + JSON 契约断言 22 项全过 + 秘密扫描 0 命中 +
`git diff --check` 干净。证据
`docs/evidence/m14-122-current-main-release-evidence/README.md`。
同步更新 ROADMAP（M14-122 状态更新）、CHANGELOG（M14-122 条目）与
PROJECT_STATUS 顶部任务结构（M14-119 移为次席）。Supervisor 合并轮
（2026-09-24）：按指令 fetch 并 merge current origin/main
`f67cbe27a56d476fec2bdc23d51002b12c01219e`（PR #207/M14-121、
PR #208/M14-120 已含），三本台账冲突按 M 号降序约定解决、三个切片
条目全保留；**M14-122 证据不重跑、不迁移——ci-main/release-check 仍
绑定执行基点 2b1c2dd，不构成 f67cbe2 或合并头上的证据重跑、亦非
final-current 证据**（合并引入 M14-121 真实测试文件后，代码绑定门
相对合并头即再 stale，刷新留待后续切片）；gitignored 原始证据原样
保留；合并树上聚焦契约八套件复跑 **407 passed**（canonical venv、
专用 basetemp）；分支按 supervisor 指令 push 并向 main 开 PR。

**M14-121 监控告警分发回环运行时闭环（测试/文档切片）**：worktree
`m14-121-alert-dispatch-loopback-runtime`，分支
`ops/m14-121-alert-dispatch-loopback-runtime`，基于 main `2b1c2dd4`
（PR #206 merge = M14-119 合入，精确基点），单 local commit，不 push。
新增黑盒集成测试
`services/api/tests/test_monitoring_alert_dispatch_runtime.py`，闭合
M14-119 契约测试（FakeTransport 注入）留下的「真实 Transport 运行时
行为未实证」边界：ephemeral 回环接收器（仅绑定 127.0.0.1 动态端口、
用毕全清理、无法绑定即 skip；头契约仅内存断言，记录面只留布尔/
哈希/固定词汇，token/URL 绝不落盘）+ 真实 CLI 子进程
（`--allow-loopback-http --execute --confirm "EXECUTE MONITOR ALERT
DISPATCH"` + 临时 secret `http://127.0.0.1:<动态端口>/hook`）实证：
真实 2xx 交换（接收器恰一次 POST＝零重试运行时面；Bearer/
Content-Type/Accept/User-Agent 头契约在真线上成立；线上 body
SHA-256/字节数与 dispatch 报告登记的 payload 指纹逐字节对账；报告
SHA-256 独立重算对账；payload 键集精确）；sanitized 报告/台账（台账
恰一行 15 键精确；token/完整 URL/127.0.0.1 字面量绝不出现在任何
落盘工件与子进程输出）；幂等重复拒绝（同报告二次 execute → exit 2
+ duplicate-dispatch + 零重发 + 台账/工件零追加）；fail-closed 豁免门
运行时收紧（不加旗标 → scheme-not-https、零请求零工件）。零工具
源码改动（M14-119 fail-closed 语义零触碰）。新测试 3 passed + 既有
76 项契约测试 + 监控家族 8 套件回归全绿 + ruff（默认+F,E9）+
py_compile + `git diff --check` + 秘密扫描全净。诚实边界：**仅本机
回环**（零外部端点/零 DNS/零生产接触）；TLS/远端失败面仍未实证，
首次真实外发仍留待 supervisor 获准窗口；`release_ready=false` /
`production_ready=false` 恒不变。证据
`docs/evidence/m14-121-alert-dispatch-loopback-runtime/README.md`。
同步更新 tools/ops/README.md、ROADMAP（M14-121 状态更新）、
CHANGELOG（M14-121 条目）与 PROJECT_STATUS 顶部任务结构
（M14-119 移为次席）。

**M14-120 Harmony current-main 模拟器回归（构建 + 真实 auth smoke 全链路）**：worktree
`m14-120-harmony-current-main-regression`，分支
`harmony/m14-120-current-main-regression`，基于 main
`2b1c2dd`（PR #206 merge，精确基点），local commit 不 push（待
supervisor 复核）。对 current main 真实重跑 Harmony 发布链两步：
① 模拟器门禁复核（未 stop/restart）：目标恒为 Pura 90 模拟器
`127.0.0.1:5555`（boot=true、API 24、emulator 6.1.0.117），同刻
`127.0.0.1:15566` 为 Kaihong BotBook（KaihongOS 5.0.2.57/API 14）
从未用作目标；② `release_build.py --quiet` 构建通过（exit 0，
unsigned HAP `entry-default-unsigned.hap` 220008 bytes，SHA256
`64f344BE0DAFC143EABCCD19B4CD51AF13278939C710268671DC324E4D51C4D1`
——certutil 独立复核一致，无签名材料参与）；③
`auth_smoke_launcher.py --execute --confirm-mutation --target 127.0.0.1:5555`
真实执行通过（exit 0，status=executed）：一次性
loopback 后端 AuthSmokeServer 127.0.0.1:62849（pid 52360，
OS 分配端口，隔离 SQLite + 合成用户 aiosstudent，stop_errors=[]），
主机契约 7/7 matched，UI 12 步 = 11 ok + 1 not_run（唯一
`auth_off_local`/`auth_phase_skip` 设计性跳过），request_failures=[]
/ warnings=[]/toolchain_failures=[]，mutation/cleanup=true（收尾
已卸载还原）。诚实边界：未签名 HAP、模拟器非真机、loopback 后端
非生产后端，不构成签名/真机/生产就绪声明；零生产容器/DB/MinIO/
语音/secret 接触；`production_ready=false` 不变。证据
`docs/evidence/m14-120-harmony-current-main-regression/README.md`
（前一轮 2026-09-18 部分执行的诚实 not_run 门禁历史原样保留，
日期已修正为实际执行日 2026-09-24）
- 验证（实测）：聚焦 pytest `tests/harmony_release` **524 passed, 1 skipped**
  （canonical 主仓库 .venv Python 3.11.15，专用 basetemp）+ py_compile 通过 + ruff（E4,E7,E9,F：
  tools 全净，tests 仅 1 处 main 既有 E401）+ `git diff --check` 干净；单一新
  本地提交，未 push。，同步更新 CHANGELOG（M14-120
条目）与 ROADMAP（M14-120 状态更新；M14-119 移为次席）。

**M14-119 监控告警外发分发最小闭环（工具/测试/文档切片）**：worktree
`m14-119-monitor-alert-dispatch`，分支
`ops/m14-119-monitor-alert-dispatch`，基于 main
`3d2874b9`（PR #205 merge = M14-118 合入，精确基点），单 local
commit，不 push。新增 `tools/ops/monitoring_alert_dispatch.py`：
为既有监控家族（monitor → history → insights → pipeline）补上
缺失的最小外部告警分发路径——校验既有 production_monitor JSON
报告（schema/身份常量复用 `monitoring_history` 单一事实源；
counts ↔ alerts、overall ↔ counts/partial 重算对账——只对账
不重判）后在既有 alerts 之上判定分发（warn/critical 告警或
incomplete 才发；ok 零告警 skipped-no-alerts exit 0 零发送）。
默认 plan/validate 零网络零分发（Transport 绝不构造）；execute 需
`--execute` + `--confirm "EXECUTE MONITOR ALERT DISPATCH"` +
操作者 secret 文件三者齐备。单一通用 HTTPS webhook sink：
URL/token 恒来自操作者 secret JSON、绝不回显绝不入任何输出；
URL fail-closed 校验（生产恒 https；http 仅经显式 test-only
旗标放行且仅限字面回环 IP；私网/链路本地/保留 IP 与 localhost
拒绝）。payload 版本化 + 固定词汇 + 有界（counts/status/
`check_id:subject:severity` alert codes ≤64 + 报告身份
stem/SHA-256/collected_at；绝无原始日志/env/端点/token/容器体/
DB URL/绝对路径/阈值 detail）。失败的分发恒可见
（dispatch_status=failed）且绝不入台账、绝不报告为 sent；
sanitized 分发台账仅成功后原子追加、同报告 SHA-256 重复分发
拒绝（幂等门先于发送）；首片刻意最小：单 sink、单次发送、
零重试、无 SMTP/Alertmanager/UI/调度。契约测试
`services/api/tests/test_monitoring_alert_dispatch.py` 76 项全过
（全部注入 FakeTransport/FakeClock，构造上零网络）+ 监控家族
回归全绿 + ruff（默认+F,E9）+ py_compile + `git diff --check` +
秘密扫描全净。诚实边界：**本切片未联系任何真实外部端点**
（真实 Transport 运行时行为未实证，首次真实外发留待
supervisor 获准窗口）；DNS 主机名不做解析 pin；
`release_ready=false` / `production_ready=false` 恒不变，不解除
任何 release blocker。证据
`docs/evidence/m14-119-monitor-alert-dispatch/README.md`。同步
更新 tools/ops/README.md、ROADMAP（M14-119 状态更新）、
CHANGELOG（M14-119 条目）与 PROJECT_STATUS 顶部任务结构
（M14-118 移为次席）。

**M14-118 post-cutover evidence watch 只读工具与契约测试（工具/测试/文档切片）**：worktree
`m14-118-post-cutover-watch`，基于 main `1a89559`（PR #204 merge =
M14-117 合入，精确基点），单 local commit，不 push。新增
`tools/ops/post_cutover_watch.py`：把 M14-117 生产切换后 canonical
证据完整性检查固化为单一 fail-closed 只读工具——默认 plan 零副作用
（零读零写、stdout 不回显绝对路径/secret），显式 `--execute` 才读取
证据；SHA256SUMS 严格解析（64 位小写 hex + 两空格 + 相对 POSIX 路径，
恰一个行尾 `\r` 容忍——实测 canonical 索引即 Windows CRLF 形态；
空/畸形/重复/自引用/路径逃逸一律固定词汇拒绝）；9 项分组/关键文件
集合契约（7 分组具名集合精确匹配 + key-files 8 文件 + index-integrity
总条目恰 25）；逐文件 symlink/缺失/读取/哈希复核；报告 JSON+MD 原子
落盘全新目录，仅相对路径/字节数/SHA-256/固定词汇，零墙钟（同输入
两次运行输出逐字节相同）；`release_ready=false` /
`production_ready=false` 恒不变，通过仅表示 evidence inventory
verified。零网络/零子进程/零 env 读取/零生产接触（AST import 白名单
+ socket/subprocess 双阻断锁定）。契约测试
`services/api/tests/test_post_cutover_watch.py` 43 项全过（happy
path/缺文件/哈希漂移/路径逃逸/symlink/重复行/空与畸形索引/输出目录
已存在/报告脱敏/只读守卫/零墙钟确定性）。开发中对真实 canonical
证据树做过一次只读 `--execute` 冒烟：exit 1 verified、25 条目、
9 检查全过、25 文件哈希一致（时点事实，临时输出未归档）。诚实边界：
**本切片未执行生产巡检、未验证回滚、未解除 release-approval/
human-only**；canonical 证据目录 gitignored 不入库。证据
`docs/evidence/m14-118-post-cutover-watch/README.md`。同步更新
tools/ops/README.md、ROADMAP（M14-118 状态更新）、CHANGELOG（M14-118
条目）与 PROJECT_STATUS 顶部任务结构（M14-117 移为次席）。

**M14-117 生产切换与运行验收证据收口（真实生产切换/验收/docs-only 回填）**：worktree
`m14-117-production-cutover`，分支
`ops/m14-117-production-cutover-evidence`，文档基点 main
`6cc20dfe9656c20f6663433c72c5441a62c9b574`；实际生产发布源为
`2619ea77f3db291901e48eacdeea064b6f9b6fdb`——`6cc20df` 相对
`2619ea7` 仅 M14-116 docs-only 变化（4 文件 +412 行），运行时代码一致。
本轮已完成切换前只读 preflight 5/5（Alembic current==head==
`0027_audit_chain`、审计链 valid、外部锚 up-to-date、治理计数全 0）；
`aios-backup-v1` 备份 30 表/2 文件，manifest SHA256
`09dd1d834db8ae77fd71a337a69819805e82ea380ed4edb59fce3fe5d5716aa9`；
env 手术仅改 `AIOS_IMAGE_TAG`/`AIOS_WEB_IMAGE_TAG`
（`m14-70-production`→`m14-117-production`，键集合不变，术前/术后
SHA256 与备份均已锚定）。生产 API/Web 分别切至镜像
`sha256:a10b4b62…8db37b5` / `sha256:95aff24f…aacd03c`，容器
`c240a736…16b8bfd` / `11cb1203…0bf7b0` 且 healthy；Postgres、Redis、
LiveKit、MinIO、SearXNG 未重建并 healthy，FunASR/CosyVoice 保持
managed-running 未触碰。

切换后验收：provider smoke local 拓扑 voice/search/llm 三槽位 pass
（search 4783ms results=5；ASR 1312ms/42 bytes + TTS 3079ms/226604 bytes
RIFF WAV；LLM 11854ms 正文 12 chars rubric `[True,True]` conf=1.0），
4 个失败 attempt 原样保留；真实浏览器 desktop/mobile `/` 与 `/login`
四路径 `OVERALL=PASS`（零 page error、零意外 console error、零横向溢出）；
监控第二轮 34 ok/0 warn/0 critical、partial=false、monitoring_ready=true
（首轮无基线 full-tail warn 保留）；7 个端点正式复测全 200（SearXNG
实际 loopback 端口为 8878，8888 错误端口 attempt 保留）；API/Web 1000 行
日志快照无错误/异常/密钥命中，secret 扫描各 20 值均 `leaked_keys=NONE`；
canonical env 下 production recovery dry-run OK（compose config pass、
9/9 pin 一致、6/6 服务 healthy、语音引擎 healthy untouched）。RC 证据：
GitHub workflow run `35930556891` @ `release/2619ea7-rc` success，artifact
`10780298803` digest `sha256:e86f9298…ab9727d`；本地隔离 RC 构建 5 服务
healthy、8/8 probes pass、容器/卷清理 0 残留，报告 status=failed 仅因无关
`moneyprinterturbo-api` 状态文本漂移触发 external-container-drift，未触碰
该外部进程且不改写结论。

诚实边界：生产栈实际运行 `m14-117-production`，但 `release-approval`
human-only 从未发生，`release_ready=false` / `production_ready=false`
不变；provider/browser/monitor 为时点证据；回滚材料已备份但回滚演练未执行；
完整 env/日志/数据库与对象内容不入库。证据
`docs/evidence/m14-117-production-cutover/README.md`（gitignored canonical
25 文件 + `SHA256SUMS` 索引）。同步更新 CHANGELOG（M14-117 条目）、ROADMAP
（M14-117 状态更新）与 PROJECT_STATUS 顶部任务结构（M14-116 移为次席）。

**M14-116 current-main 发布证据刷新（ci-main + release-check 真实重跑 + provider-smoke 首次 stage + long-soak 只读复用 + cockpit 零 blocker 聚合）（证据刷新切片）**：worktree
`m14-116-current-main-release-evidence`，分支
`ops/m14-116-current-main-release-evidence`，基于 main
`2619ea77f3db291901e48eacdeea064b6f9b6fdb`（PR #202 merge =
M14-115 合入，精确基点），单 commit，push 分支并开 PR（任务书
指令，与 M14-105/M14-107 不 push 口径不同）。M14-107 证据 @
22a9cbf 对 2619ea7 已 stale（区间含 M14-115 真实代码变更）——本切片
刷新代码绑定两门、**首次 stage provider-smoke 真实 pass 证据**、
long-soak 同哈希只读复用，以 M14-91 cockpit 重新聚合；绝不手改
gate JSON、绝不合成 pass、绝不搬运哈希不符旧 JSON 冒充 current。
ci-main：gh api 归档 raw runs/jobs（head_sha=2619ea7），断言全过
（push/main 唯一 run、conclusion=success、5/5 jobs 精确集合
API/Docker/Release tools/Android/Web、run_number 525）后按
`_eval_ci_main` 契约程序化派生——run **35921247552**（2026-09-23
T21:15:02Z，1193 bytes）。release-check：worktree 从零 uv venv
CPython 3.12.14（59 packages）+ npm ci 411 packages，运行前复核
HEAD==2619ea7 且 porcelain 空，`release-check-isolated --json`
**exit 0 / all_green=true / 10/10 pass**（generated_at 2026-09-23
T21:45:36Z；api-test pytest **4433 passed / 33 skipped / 1 warning
in 269.80s**——较 M14-107 的 4233 恰 +200 = 区间各切片新增测试累计
对账；migration/backup/voice/license/e2e 全过；临时 API 动态端口
已收尾），产物逐字节复制为 canonical（2491 bytes）。
provider-smoke：不重跑、零 provider/生产接触——M14-115 supervisor
生产恢复轮真实聚合产物（2026-09-23T18:57:57Z，local 拓扑
voice/search/llm 三槽位 executed+pass）SHA256
`899feecb67285ccc4bd940462c4dc1944afa6dcfb6bbc5cc864ad9ddaf7ecdf6`
逐字节一致复用 stage（564 bytes，**首次进入 cockpit 聚合**）。
long-soak：不重跑——M14-106 运维轮 24h 窗口 pass 审计同哈希
`d939c6528b9fe739270fe6ea706837ffa9dc13115665dc90740e6db53a1056ec`
只读复用（817 bytes；窗口 2026-09-22T02:00:01Z→2026-09-23T02:00:01Z，
97 ok/0 warn/0 critical，max gap 17.25m ≤ 20，span 恰 1440.0）。
cockpit：docs 编辑前、HEAD 干净时重新聚合（6 个生产状态源 staging
前 sha256 复核与 M14-91 登记值全 MATCH 6/6），显式声明 current-head
与 release-check head=2619ea7。结果：**evaluator pass=9 / pending=0
/ blocked=0 / missing=2 / malformed=0 / tampered=0**，
**cockpit_ready=true / cockpit_blockers=[] / required_not_staged=[]
/ exit 0——M14-91 cockpit 落地以来首次**（pass 7→8→9、blocker
2→1→0）；ci-main/release-check stale=**current**；
**release_ready=false / production_ready=false 不变**——
not_pass_required 恰为 `release-approval`（human-only 从未发生，
cockpit 按策略永不接受、不计 blocker——「无技术 blocker」与
「不可放行」同时成立），not_pass_optional 为 `turn-tls`；staged
10 文件（9 门 + anchor companion）**10/10 IDENTICAL**（工具断言 +
外部复核，清单归档 canonical staged-inventory.txt）。验证：聚焦
契约八套件 **407 passed, 1 warning**（6.83s；Windows 坑如实记录：
pytest --basetemp 不自动创建缺失父目录链，先 mkdir -p 再跑）+
`ruff check services/api` 全绿（零 Python 改动基线复核）+ canonical
`tr -d '\r' < SHA256SUMS | sha256sum -c -` **18/18 OK** + JSON 契约
断言脚本 **53 项全过** + canonical 18 文件秘密扫描五类模式 0 命中 +
`git diff --check` 干净（docs-only）。**诚实边界：cockpit_ready=true
≠ 可发布——release-approval human-only 缺席即不放行；provider-smoke/
long-soak 为各运维轮时点证据不承诺窗口外状态；production-state 五门
为历史 canonical 快照呈现、效力判断留 supervisor；生产仍运行 m14-70
镜像，零生产触碰、不授权任何部署；代码绑定门只对 2619ea7 成立、
main 再前移即再 stale。**证据
`docs/evidence/m14-116-current-main-release-evidence/README.md`
（唯一入库证据文件；gitignored canonical 18 文件 + SHA256SUMS）。
同步更新 CHANGELOG（M14-116 条目）与 ROADMAP（M14-116 状态更新，
M14-115 移为次席，实现详情保留）。

**M14-115 provider-smoke 当前生产恢复固化与 preflight search 超时缺陷修复（恢复证据固化/缺陷修复/文档切片）**：worktree
`m14-115-provider-smoke-current-recovery`，分支
`ops/m14-115-provider-smoke-current-recovery`，基于 main `cf0a512`
（PR #201 merge = M14-114 China Bing 直连引擎合入，精确基点），单
local commit，不 push、不开 PR。两件事：其一，把 supervisor 生产恢复
（只 recreate searxng 一个容器、API/Web/Postgres/Redis/MinIO/LiveKit
容器 ID 未变，新容器 healthy、settings 挂载回 canonical main、出站
`socks5h host-gateway:7892` 不回显 secret；China Bing
`https://cn.bing.com` 直连启用，PR #201 CI run 35905222519 5/5
success）与其后的真实三步冒烟固化为入库证据——search pass 10342ms
（results=5 query_len=21；前 3 次失败为 WSLENV 透传漏项
envmiss/querymiss/endpointmiss，非 provider 失败）、local-voice pass
25532ms（ASR 2682ms/42 bytes、TTS 22490ms/241964 bytes RIFF WAV）、
llm pass 11945ms（第 1 次 256 tokens thinking-only 空 content 脚本
正确 fail；第 2 次 MAX_TOKENS=1024、timeout 仍 300s，正文 12 chars，
rubric [True,True] conf=1.0），`provider-smoke-aggregate` 三项 pass
（2026-09-23T18:57Z），8 个 gitignored JSON SHA256+字节数锚定。其二，
修复恢复期暴露的 preflight 工具缺陷：search 预检（唯一触发真实上游
聚合的预检，实测聚合延迟 10.3s/12.6s/18.5s）被单一 10s 探测超时误报
`endpoint_timeout`——新常量 `SEARCH_PROBE_TIMEOUT_SECONDS = 30.0` +
`_probe_json` keyword-only `timeout_seconds` 参数（voice/LLM 调用点
零改动、10s 语义不变）+ 报告 search 槽位透出 `probe_timeout_seconds`
+ docstring/CLI help/DEVELOPMENT.md 分档文案；不新增配置面（两档固定
常量不开放覆写）。验证：`test_provider_smoke_preflight.py` 55 passed
（基线 54 + 新增 `test_search_probe_timeout_30s_voice_llm_10s`）+
`test_searxng_local_provider.py` 17 passed +
`test_provider_smoke_evidence.py` 128 passed + ruff（默认与
--select F,E9）+ py_compile + git diff --check 全净（canonical
venv）。**诚实边界：不声称 release_ready/production_ready——
provider-smoke 当前证据闭合但 long-soak、审批链、发布材料缺位；
本切片零生产触碰、零 secret 读取；preflight 修复后未对生产 searxng
重跑（30s 档正确性由契约测试+真实延迟样本论证）。**证据
`docs/evidence/m14-115-provider-smoke-current-recovery/README.md`。
同步更新 CHANGELOG（M14-115 条目）、ROADMAP（M14-115 状态更新）、
DEVELOPMENT（预检超时分档）与 PROJECT_STATUS 顶部任务结构
（M14-115 接替顶部、M14-112 移为次席，实现详情保留）。

**M14-112 provider-smoke 前置只读预检与失败归因面（实现/测试/文档切片）**：worktree
`m14-112-provider-smoke-preflight`，分支
`ops/m14-112-provider-smoke-preflight`，基于 main
`2b81ec841a9a9f30917961a2058f0f33688cd5b4`（PR #199 merge =
M14-111 合入，精确基点），单 local commit，不 push、不开 PR。
目标：把 M14-104 实证的「冒烟失败先于冒烟脚本即可判定」（SearXNG
在线但上游引擎不可达、Ollama 端点进程缺席、注册表代理劫持 loopback
探测）固化为可检视的**只读预检面**，使下一次生产恢复决策在零冒烟、
零服务变更前提下可检视。交付：新模块
`services/api/app/ops/provider_smoke_preflight.py` + CLI
`provider-smoke-preflight`（--voice-mode/--search-endpoint/
--asr-endpoint/--tts-endpoint/--llm-endpoint/--llm-model/--json）。
检查面：search/SearXNG 只读 `/search?format=json` 形状判定 +
`unresponsive_engines` 上游归因（新/旧自报形态）；local 拓扑 ASR/TTS
`/health` listener 就绪（smoke_local_voice 同契约）；cloud/hybrid
语音槽位不检凭据如实 not_probed；LLM `/api/ps` 模型驻留（端点缺席/
模型缺席/超时/HTTP 失败/响应畸形五类清晰区分）。固定词汇闭集
（status/overall/11 reason/6 recommendation 全外部动作、确定映射）；
provider 键与语音拓扑直接 import SMOKE_PROVIDERS/VOICE_MODES 权威
常量（零复制防漂移）；loopback 探测恒 trust_env=False（M14-100/106
同口径）+ ambient 代理压力布尔观测（代理值绝不输出；endpoint 含
userinfo（user-only/user:password）/query/fragment 一律先于探测
fail-closed 拒绝不回显——凭据绝不进入探测与报告；远端自报名单
（unresponsive 引擎名/错误类、驻留模型名）逐项 128 码点截断 +
控制字符剔除——报告体量确定上界，supervisor 修正 Round 1/2）。
只读护栏：stdout-only、零子进程/零文件写入/零服务
生命周期变更/零 secret 读取（ast 守卫测试锁定）；不生成
provider-smoke.json、不触碰任何 release gate；报告恒
production_ready=false/release_readiness_evidence=false 且被
release-readiness 门评估器 MalformedEvidence 拒收（预检 pass 只代表
前置可观测就绪，不代表 provider-smoke 已通过）。既有 provider-smoke
行为零改动。真实只读预检（修正前 14:23:59Z / 修正后 14:54:06Z 两轮归因
一致，默认端点零环境注入）：voice ready（8010/8011 双 200）、search not_ready/
upstream_failure（SearXNG 200 但 brave/duckduckgo/google cse/
wikidata/wikipedia 全 HTTP connection error →
repair_upstream_network_externally）、llm not_ready/endpoint_absent
（11434 连接被拒 → start_externally_then_rerun）、overall blocked
exit 1——与 M14-104 blocker 归因一致且先于冒烟即得；cloud 拓扑附加
运行 voice not_probed 如实。**诚实边界：预检 pass != provider-smoke
通过；本切片未运行任何冒烟、未生成 provider-smoke.json、不解除任何
release gate；search/llm 的解除（修出站网络/启动 Ollama/GPU 空闲
窗口重跑）是外部运维动作留 supervisor 决策；production_ready=false
不变。**验证：新契约测试 54 passed（零网络零子进程）+ 邻域回归十一
套件 359 passed + CLI 依赖面六套件 234 passed/2 skipped + ruff（默认
与 --select F,E9）+ py_compile + git diff --check 全净（worktree 从零
uv venv 3.12.14，canonical .venv 零触碰）。证据
`docs/evidence/m14-112-provider-smoke-preflight/README.md`（真实运行
原始证据 gitignored SHA256SUMS 锚定）。同步更新 CHANGELOG（M14-112
条目）、ROADMAP（M14-112 状态更新）、DEVELOPMENT（M14-112 章节）与
PROJECT_STATUS 顶部任务结构（M14-112 接替顶部、M14-111 移为次席，
实现详情保留）。

**M14-111 监控管道四步序列自然调度验收（docs-only 回填）**：worktree
`m14-111-monitoring-pipeline-natural-acceptance`，分支
`ops/m14-111-monitoring-pipeline-natural-acceptance`，基于 main
`196da05a6e1e3c0971c1f93c84d9bcb1d46f6e62`（PR #198 merge =
M14-110 合入，精确基点），单 local commit，不 push、不开 PR。
内容：把 M14-110 四步管道（monitor → history → insights →
calibration）**合入后的第一个自然调度轮**（计划任务
`AIOS-Monitoring-Pipeline` 于 2026-09-23T13:00:01Z–13:00:03Z 自行
执行）回填为可审计仓库证据——supervisor 独立验收 + 本切片对
canonical gitignored 工件只读复核一致：`schema_version=1`、
`config.sequence` 精确四步、`overall_status=ok`；各步 monitor
ok/0/1.210s、history ok/0/0.297s、insights ok/0/0.146s、calibration
ok/0/0.138s；管道锁 acquired+released；calibration 命令身份精确
`['<python>','tools/ops/monitoring_threshold_calibration.py',
'--format','json']`；`calibration.json` 8909 字节 SHA-256
`2b53fe9b…ed9f0`（persisted-from-stage-stdout、ASCII-safe 零非
ASCII——M14-110 修复在真实调度链路按设计生效）为**第四步首次由
真实调度轮产出**；六个被引用工件（monitor-20260923-130001.json /
history.jsonl / history-summary.md / insights.json /
insights-summary.md / calibration.json）哈希/尺寸独立重算全
MATCH（复核完成于 13:15 后续自然轮之前；固定名工件为最新成功轮
产物、后续成功轮按设计覆写——13:00 首轮权威绑定 = 13:00 报告内
SHA-256/bytes，当前固定名文件哈希随后续成功轮而异**属预期、非
篡改**；后续 13:15 自然轮亦已全步 ok 并触发该预期覆写）；标定
窗口 scanned 500 / 取最新 200（ok=200/warn=0/
critical=0，newest 2026-09-23T13:00:01Z），建议仅咨询性、零阈值
变更；13:00 轮为该目录首个四步报告（12:45 及更早均三步口径）。
**诚实边界：仅证明 M14-110 合入后第一个自然四步轮端到端 ok（单轮
≠ 长期稳定性）；不解除 provider-smoke/release approval/任何
release gate；`production_ready=false` 不变；本切片零生产触碰、
未运行任何管道/生产工具（M14-110 切片自身零 execute 的历史边界
不变，自然轮互补非改写）。**验证：只读复核全 MATCH +
`git diff --check` 干净 + 仅五个预期 docs 路径变更。证据
`docs/evidence/m14-111-monitoring-pipeline-natural-acceptance/README.md`。
同步更新 CHANGELOG（M14-111 条目）、ROADMAP（M14-111 状态更新）、
tools/ops/README.md（M14-110 状态文本中「真实调度轮尚未发生」更新
为自然验收事实）与 PROJECT_STATUS 顶部任务结构（M14-111 接替顶部、
M14-110 移为次席，实现详情保留）。

**M14-110 监控阈值标定管道集成（实现/测试/文档切片）**：worktree
`m14-110-monitoring-calibration-pipeline`，分支
`ops/m14-110-monitoring-calibration-pipeline`，基于 main
`abdde29c700dd15ea5ad15a703c2009e3962d579`（PR #197 merge =
M14-109 合入，精确基点），单 local commit，不 push、不开 PR。
目标：把 M14-109 阈值标定/评估工具集成为 `monitoring_pipeline.py`
的**显式可测试第四步**——monitor → history → insights →
calibration。管道集成契约：固定形态仅 `--format json`（输入面全部
经校准工具既有默认值生效，管道 CLI 结构性零校准注入面）；唯一
stdout 捕获步——JSON 产物契约校验（schema_version/tool 精确匹配 +
交叉 pin standalone 常量）→ 管道独占持久化固定名
`calibration.json`（工具产物，不入库；redact 终防线 + symlink 拒绝 + 原子写；校准
工具零文件写入契约不变，history.jsonl 绝不改动）；malformed/契约
不匹配 = 可见失败 `calibration-output-not-json`，绝不静默接受；
失败/跳过轮绝不写、绝不引用旧产物（同轮新鲜度语义）。超时预算
（supervisor Round 1 边界）：calibration 1–5s（默认 5s）——四步
硬顶之和 715s 对 PT12M=720s **恒留 ≥5s** 管道自身开销，三步既有
硬顶 710s pin 不变。报告 schema 保持 v1（add-stage-keep-version，
M14-21 先例）；`pipeline_incident_review` 消费面最小同步。
standalone 工具唯一调整：json 模式恒 ASCII-safe（ensure_ascii
转义，JSON 语义逐键等值、M14-109 既有 57 项测试零改动全过）——
根除 Windows ACP=cp936 调度链路下 GBK stdout 被 UTF-8 捕获的字节
损坏（supervisor 无 PYTHONUTF8 真实冒烟：输出两轮 SHA-256 相同
`FEAFBDE8…494DF`、9061 字节、零非 ASCII；输入 SHA-256 前后不变）。
**诚实边界：本切片零真实管道 execute、零调度注册/改动——第四步
真实调度轮尚未发生（切片时点快照；已由 M14-111 自然轮验收补齐：
2026-09-23T13:00Z 首个自然四步轮全 ok）；不构成 production
readiness 宣称，不解除任何
release gate；`production_ready=false` 不变。**验证：监控家族九
套件全绿（supervisor 终验命令口径）+ py_compile + ruff（默认与
`--select F,E9`）+ `git diff --check` 全净。证据
`docs/evidence/m14-110-monitoring-calibration-pipeline/README.md`。
同步更新 CHANGELOG（M14-110 条目）、ROADMAP（M14-110 状态更新）与
tools/ops/README.md（管道节四步 + M14-110 状态 + M14-109 管道
集成注记）。

**M14-109 监控阈值标定/评估工具（实现/文档切片）**：worktree
`m14-109-monitoring-threshold-calibration`，分支
`ops/m14-109-monitoring-threshold-calibration`，基于 main
`ef95ab699f900c416850a62762521b69681a549f`（PR #196 merge =
M14-108 合入，精确基点），单 local commit，不 push、不开 PR。
目标：填补 monitoring 家族「阈值随时间的标定」工程缺口——新工具
`tools/ops/monitoring_threshold_calibration.py`（离线、只读、
fail-closed：`--samples` 有界样本窗口（默认 200、界 1–5000，窗口 =
最新 N 条；全文件行级校验恒先行）、分位数 min/p50/p90/p95/p99/max
（nearest-rank 明确口径）、候选阈值建议（warn=窗口 p95/critical=
窗口 p99 + applicable 机械判定 + 固定词汇不适用原因）、阈值评估
（告警语义 >= 含边界与 production_monitor 同口径；覆盖率/告警率/
ok 分歧——ok_status_conflict = 阈值评估结果与历史
overall_status==ok 样本的代理分歧（不是误报率/真值标注），
分母 = 窗口样本总数；配置阈值（缺省即既有阈值）与建议阈值双评估
并排 = 建议与既有阈值对比；restart 增量语义诚实排除），stdout-only
双 format）+ 契约测试
`services/api/tests/test_monitoring_threshold_calibration.py`。单一
事实源：schema/画像常量与行级加载复用同仓 `monitoring_history` +
`monitoring_insights.parse_history_text` 已测语义；**既有阈值基准
与配置界复用同仓 `production_monitor` 常量**（仅导入常量定义）；
M14-13/M14-15/M14-108 三既有工具零行为改动。只读纪律：零网络/
零子进程/零 env 读取/零计划任务/零生产容器·DB·对象存储接触/
**零文件写入**（只读 Store 协议层面即无写面）；symlink/缺失/目录
拒绝；malformed/乱序/重复/混档/超 5000 一律拒绝且零部分输出；零墙钟
（同参数两次运行 stdout 逐字节相同）。**诚实边界：这是离线标定/
评估工具，不改变生产阈值、不接外部告警、不解除
provider-smoke/long-soak/release gates，不授权任何部署；本切片从未
对真实生产 history.jsonl 执行过标定/评估（全部验证基于合成
fixture）；production_ready=false 不变。**验证：聚焦契约测试
**57 passed** + 监控家族回归（calibration/history/insights/query
四套件）**357 passed** + ruff（默认规则与 `--select F,E9`）全绿 +
py_compile + 真实 CLI 端到端 smoke（canonical venv 直跑，producer
函数生成 canonical 形状 fixture，summary/json 双形态 rc=0、
nearest-rank 精确对账、建议与既有阈值对比完整可见）+
`git diff --check` 干净。证据
`docs/evidence/m14-109-monitoring-threshold-calibration/README.md`。
同步更新 CHANGELOG（M14-109 条目）、ROADMAP（M14-109 状态更新）与
tools/ops/README.md（M14-109 章节）。

**M14-108 监控历史时序查询工具（实现/文档切片）**：worktree
`m14-108-monitoring-history-query`，分支
`ops/m14-108-monitoring-history-query`，基于 main
`9729fa5b1b5bddba1331ef599911e9d2c832c15a`（PR #195 merge =
M14-107 合入，精确基点），单 local commit，不 push、不开 PR。
目标：把 M14-13 `monitoring_history.py` 已产出的 canonical
`history.jsonl` 固化为**安全、离线、可测试的只读查询面**——新工具
`tools/ops/monitoring_history_query.py`（CLI：时间窗/状态过滤 +
服务/端点维度选择 + limit 记录界，stdout-only 双 format）+ 契约测试
`services/api/tests/test_monitoring_history_query.py`。单一事实源：
schema/画像常量复用同仓 `monitoring_history`，canonical 行级校验委托
`monitoring_insights.parse_history_text` 已测语义（零平行 schema、
零重复校验实现；两既有工具零行为改动——监控家族回归 300 passed
实证）。有界参数全 fail-closed 且先于任何读取（参数拒绝路径
RealStore 零构造结构性证明）：时间窗两端含边界、status/service/
endpoint 固定词汇、limit 默认 50 界 1–500（保留最新 N +
truncated_older_count 显式；聚合恒全窗口口径）。只读纪律：零网络/
零子进程/零 env 读取/零计划任务/零生产容器·DB·对象存储接触/
**零文件写入**（只读 Store 协议层面即无写面）；symlink/缺失/目录
拒绝；malformed/乱序/重复/混档/超 5000 一律拒绝且零部分输出；零墙钟
（同参数两次运行 stdout 逐字节相同）。**诚实边界：这是查询工具
切片，不是生产查询服务；本切片从未对真实生产 history.jsonl 执行过
查询（全部验证基于合成 fixture）；不构成 provider-smoke 或任何
release blocker 的解除；production_ready=false 不变。**验证：聚焦
契约测试 **57 passed** + 监控家族回归（query/history/insights 三
套件）**300 passed** + ruff（新脚本+新测试）全绿 + py_compile +
真实 CLI 端到端 smoke（canonical venv 直跑，producer 函数生成
fixture，summary/json 双形态正确）+ `git diff --check` 干净。证据
`docs/evidence/m14-108-monitoring-history-query/README.md`。同步
更新 CHANGELOG（M14-108 条目）、ROADMAP（M14-108 状态更新）与
tools/ops/README.md（M14-108 章节）。

**M14-107 current-main 发布证据刷新（ci-main + release-check + 首次
staged long-soak + cockpit 聚合）**：worktree
`m14-107-current-main-evidence-refresh`，分支
`ops/m14-107-current-main-evidence-refresh`，基于 main
`22a9cbf89472faf8cbcef3bbfc2fb2329371287e`（PR #194 merge =
M14-106 合入，精确基点），单 local commit，不 push、不开 PR。
证据刷新切片（ci-main/release-check 真实重跑 + long-soak 只读
校验复制 + 文档，零应用代码/配置/工具改动）：M14-105 证据 @
e5d5d3a 对 22a9cbf 已 stale（PR #193 证据 docs + PR #194 M14-106
真实代码变更——本地语音 provider 与冒烟健康探测 loopback
`trust_env=False` 加固 + 新增 6 个契约测试）——本切片刷新代码
绑定两门、**首次 stage supervisor 已复核的 24h long-soak pass
证据**、以 M14-91 cockpit 重新聚合；绝不搬运旧 JSON、绝不手改
gate JSON、绝不合成 pass。结果：ci-main run **35811421324**
（run_number 509，push/main 唯一 run，conclusion=success，5/5
jobs 精确集合 API/Docker/Release tools/Android/Web 无重复——断言
全过按 `_eval_ci_main` 契约程序化派生，raw gh-runs/gh-jobs 原样
归档）；release-check 从零隔离环境（uv venv CPython 3.12.14 +
api/dev requirements `NO_PROXY='*'` 直连镜像 + npm ci 411
packages）运行前复核 HEAD==22a9cbf 且 porcelain 空，
`release-check-isolated --json` **exit 0 / all_green=true / 10/10
pass**（generated_at 2026-09-23T03:04:52Z；api-test **pytest
4233 passed, 33 skipped, 1 warning in 296.02s**——较 M14-105 的
4227 恰 +6 = M14-106 新增 6 个测试的预期对账，实测吻合非硬编码；
migration/backup tables:30 files:1/voice local 17324 bytes/
license/e2e 全过；原始产物逐字节复制为 canonical、
byte-identical=True）；long-soak **不重跑、零生产/计划任务接触**
——只读校验主仓 `.verify/tmp/m14-106-supervisor-long-soak-rerun/
evidence/long-soak.json` 源 SHA256 `D939C6528B9FE739270FE6EA7068
37FFA9DC13115665DC90740E6DB53A1056EC` 与任务指定值一致后逐字节
复制为本切片 canonical（817 bytes 同哈希 + JSON 契约断言：
audit_schema_version=2、策略 1440/15/20/500、classification=
pass）；窗口事实：**24h 2026-09-22T02:00:01Z → 2026-09-23T02:00:01Z，
97 ok / 0 warn / 0 critical，max gap 17.25m ≤ 20**；
evidence-cockpit 在 tracked docs 编辑前、HEAD 干净时重新聚合——6
个生产状态源文件 staging 前 sha256 复核与 M14-91 登记值全 MATCH
（6/6：audit-chain-anchor/anchor-companion=M14-87、
production-preflight/legacy-papers/draft-ownership=M14-83、
backup-restore=M14-85），显式声明 current-head 与 release-check
head=22a9cbf，**provider-smoke 本轮不 stage**（本基点最新真实
执行即 M14-104 的 search/llm 失败轮，aggregate 未运行、无
provider-smoke.json，required 门未 stage 按收紧语义如实阻断，
不搬运 M14-88/M14-98 旧 JSON 冒充 current）——evaluator
**pass=8 / pending=0 / blocked=0 / missing=3 / malformed=0 /
tampered=0**，**cockpit_blockers = `provider-smoke:not-staged-
required`（唯一——较 M14-105 双 blocker 收窄，long-soak 缺口已
由 supervisor 复核的 pass 证据闭合）**；ci-main/release-check
stale=**current**、long-soak staged pass（真实 24h 稳定窗口经
`_eval_long_soak` 全语义校验）；release_ready=false、
production_ready=false、cockpit_ready=false、exit 1（诚实预期，
不强制 0）；staged 9 文件（8 门 + anchor companion）工具内建
断言 + 外部独立复核 **9/9 IDENTICAL**（清单归档 canonical
staged-inventory.txt）。验证：cockpit 三件套（evidence_cockpit/
release_readiness/release_closure_manifest）**145 passed**
（2.17s）+ release-check 三件套（release_readiness/
release_check_isolated/release_checklist）**137 passed, 1
warning**（2.86s）+ `ruff check`（4 个断言/复核脚本 +
services/api 全量）全绿 + canonical 8 份 JSON `json.load` 通过 +
SHA256 复核（release-check canonical==隔离原始、long-soak
canonical==M14-106 源）+ `git diff --check` 干净（docs-only）。
证据 `docs/evidence/m14-107-current-main-release-evidence/README.md`
（唯一入库证据文件；gitignored canonical
`.verify/artifacts/m14-107-current-main-release-evidence/`（本机证据，不入库） 13 文件
+ SHA256SUMS：三 gate JSON、raw gh-runs/gh-jobs、cockpit-report、
staged-inventory、执行日志）。诚实边界：long-soak pass 是
M14-106 运维轮时点证据（窗口外状态不承诺、本切片零 soak 接触）；
代码绑定门证据只对执行时点的树成立（main 再前移即再 stale）；
provider-smoke 解除（出站网络 + Ollama 在场 + GPU 空闲窗口重跑
三件套 + aggregate）是后续运维动作留 supervisor 决策；
release-approval human-only 从未发生；production-state 五门为
历史 canonical 快照呈现、效力判断留 supervisor；生产仍运行
m14-70 镜像，本切片零生产触碰、不授权任何部署。同步更新
CHANGELOG（M14-107 条目）与 ROADMAP（M14-107 状态更新）。

**M14-105 current-main 代码绑定门证据刷新 + evidence-cockpit 聚合**：worktree
`m14-105-current-main-release-evidence`，分支
`ops/m14-105-current-main-release-evidence`，基于 main
`e5d5d3a9580d355458a8159e5fa936d30e0b2a73`（PR #192 merge =
M14-104 合入，精确基点），单 local commit，不 push、不开 PR。
证据刷新切片（真实重跑 + 文档，零应用代码/配置/工具改动）：
M14-97 证据 @ b374aa5 对 e5d5d3a 已 stale（9 个 PR merge、32 文件
+5049/−80、services/api 测试集大量真实新增）——本切片对 current
main 只刷新代码绑定两门（ci-main/release-check）并以 M14-91
cockpit 重新聚合；绝不复制 M14-97 产物（CI run/隔离环境/
release-check 运行全部本轮新执行）、绝不手改 gate JSON、绝不搬运
M14-88/M14-98 旧 provider-smoke JSON 冒充 current。结果：ci-main
run **35805140338**（run_number 505，push/main 唯一 run，
conclusion=success，5/5 jobs 精确集合 API/Docker/Release tools/
Android/Web 无重复——断言全过按 `_eval_ci_main` 契约程序化派生，
raw gh-runs/gh-jobs 原样归档）；release-check 从零隔离环境
（uv venv CPython 3.12.14 + api/dev requirements `NO_PROXY='*'`
直连镜像 + npm ci 411 packages）运行前复核 HEAD==e5d5d3a 且
porcelain 空，`release-check-isolated --json` **exit 0 /
all_green=true / 10/10 pass**（generated_at 2026-09-23T01:32:37Z；
api-test **pytest 4227 passed, 33 skipped, 1 warning in 313.06s**
——较 M14-97 的 4158 恰 +69 预期对账；migration/backup tables:30
files:1/voice local 17324 bytes/license/e2e 1446 ms 全过；原始产物
逐字节复制为 canonical、byte-identical=True）；evidence-cockpit
在 tracked docs 编辑前、HEAD 干净时重新聚合——6 个生产状态源
文件 staging 前后两次 sha256 复核与 M14-91 登记值全 MATCH
（audit-chain-anchor/anchor-companion=M14-87、
production-preflight/legacy-papers/draft-ownership=M14-83、
backup-restore=M14-85），**provider-smoke 本轮不 stage**（本基点
最新真实执行即 M14-104 的 search/llm 失败轮，aggregate 未运行、
无 provider-smoke.json，required 门未 stage 按收紧语义如实阻断）
——evaluator **pass=7 / missing=4 / blocked=0 / malformed=0 /
tampered=0**，**cockpit_blockers = `long-soak:not-staged-required`
+ `provider-smoke:not-staged-required`**（较 M14-97 单 blocker
多出 provider-smoke——诚实语义从「呈现 M14-88 旧 pass」切换为
「required 未 stage 阻断」）；ci-main/release-check stale=
**current**；release_ready=false、production_ready=false、
cockpit_ready=false、exit 1（诚实预期，不强制 0）；staged 8 文件
工具内建断言 + 外部独立复核 **8/8 IDENTICAL**。验证：cockpit
三件套（evidence_cockpit/release_readiness/release_closure_manifest）
**145 passed**（2.24s）+ release-check 三件套
（release_readiness/release_check_isolated/release_checklist）
**137 passed, 1 warning**（3.88s）+ `ruff check services/api` 与
gitignored 断言派生脚本全绿 + canonical 7 份 JSON `json.load`
通过 + `git diff --check` 干净（docs-only）。证据
`docs/evidence/m14-105-current-main-release-evidence/README.md`
（唯一入库证据文件；gitignored canonical
`.verify/artifacts/m14-105-current-main-release-evidence/`（本机证据，不入库） 13 文件 +
SHA256SUMS：两 gate JSON、raw gh-runs/gh-jobs、cockpit-report、
staged-inventory、执行日志）。诚实边界：代码绑定门证据只对执行
时点的树成立（main 再前移即再 stale）；long-soak 24h 审计未发生、
provider-smoke 解除（出站网络 + Ollama 在场 + GPU 空闲窗口重跑 +
aggregate）是后续运维动作留 supervisor 决策；release-approval
human-only 从未发生；production-state 五门为历史 canonical 快照
呈现、效力判断留 supervisor；生产仍运行 m14-70 镜像，本切片零
生产触碰、不授权任何部署。同步更新 CHANGELOG（M14-105 条目）与
ROADMAP（M14-105 状态更新）。

**M14-104 current-main provider-smoke 门证据刷新**：worktree
`m14-104-current-main-provider-smoke`，分支
`ops/m14-104-current-main-provider-smoke`，基于 main
`aa4bb55397dba7317f632cfae485867360b85d49`（PR #191 merge =
M14-99 合入，精确基点），单 local commit，不 push、不开 PR。
证据刷新切片（真实重跑 + 诊断 + 文档，零应用代码/配置/工具
改动）：M14-98 后 main 前移六个 PR、M14-100 交付的 llm 超时/预算
控制尚未经任何 live 重跑验证——本切片从零 worktree venv（uv
CPython 3.12.14）以仓库既有 `provider-smoke-export` 按 M14-98 同
拓扑真实重跑三件套，绝不复用旧 JSON、绝不手改 gate JSON。结果
（窗口 2026-09-23T00:37:12Z–00:49:05Z）：search **fail**
（exit 1/5407ms/0 条结果——SearXNG `127.0.0.1:8878` 自身 200 但
五上游引擎 brave/duckduckgo/google cse/wikidata/wikipedia 全
"HTTP connection error"；宿主直连 google 超时/baidu 200 = 境外
网络不可达、出站代理未运行且切片约束禁启——确定性复现，不
重试）；local-voice attempt1 **fail**（4376ms，两 `/health` 报
不可达而同刻 curl 200——新发现：Windows 注册表系统代理
`127.0.0.1:7892`（未运行）经 `urllib.getproxies()` 回退劫持
httpx `trust_env` 回环调用；复现诊断 httpx 默认 3/3 ConnectError
10061 vs `trust_env=False` 3/3 200，python 环境零代理变量）→
attempt2 **pass**（exit 0/29284ms，ASR local-funasr 8926ms/42 字节
真实中文转写、TTS local-cosyvoice 19769ms/226604 字节 RIFF WAV；
仅以 `NO_PROXY=127.0.0.1,localhost` 调用环境绕过——M14-66/
M14-100 既有控制类，理由先录后跑，零代码/服务/判定变更；较
M14-98 的 97934ms 显著更快）；llm 单次真实尝试 **fail**（exit 1/
2575ms `LLM 端点不可用: LLM 传输失败: ConnectError`——Ollama
11434 无监听无进程、服务未运行；M14-100 控制显式套用并回显
`LLM_TIMEOUT_SECONDS=300`/`LLM_SMOKE_MAX_TOKENS=256` 但端点缺席
未获实测；重试前置条件「只读核验模型已驻留」不可满足（/api/ps
不可达）故无第二次尝试，启动 Ollama 为安全约束所禁；GPU 100%/
15837/16303 MiB 争抢背景如实记录）。**aggregate 未运行、无
provider-smoke.json**（任一步失败即停止）；`release_ready=false`/
`production_ready=false` 不变；ci-main/release-check 不在本切片
范围。验证：聚焦契约六件套（provider_smoke_evidence/
release_readiness/smoke_llm/smoke_search/smoke_voice_local/
provision_ollama_model script）**226 passed**（5.14s）+ ruff
（services/api）全绿 + `git diff --check` 干净。证据
`docs/evidence/m14-104-current-main-provider-smoke/README.md`
（唯一入库证据文件；gitignored 原始证据 28 文件 + SHA256SUMS，
含 attempt1 失败留档、重试理由、注册表代理诊断与运维注记——
首轮 `../` 相对输出误落 `services/.verify/`（本机证据，不入库），三 gate JSON 以 mv
字节原样迁回、零内容编辑）。诚实边界：local-voice pass 只代表
执行窗口内本机拓扑；search/llm 失败为本机外部环境边界（SearXNG
出站依赖、Ollama 进程缺席），解除与三件套/缺步重跑 + aggregate
补跑是后续运维动作，留 supervisor 决策；新记录工具面缺口——本地
语音探针与 app/voice/providers.py 的 httpx 客户端未对 loopback 设
`trust_env=False`（M14-100 只加固 LLM gateway），代码加固留待后续
实现切片评估。同步更新 CHANGELOG（M14-104 条目）与 ROADMAP
（M14-104 状态更新）。

**M14-103 CI-only Compose 断言回归修复**：worktree
`m14-103-ci-smoke-tag-assertion`，分支 `fix/m14-103-ci-smoke-tag-assertion`，
基于 main `0c750aa9eb6a87c92606867d8bd1b142cbb62976`（PR #189 merge =
M14-102 合入，精确基点），单 local commit，不 push、不开 PR。test-only：
GitHub main API job `106986557842` 中
`test_rc_smoke_rehearsal.py::test_smoke_compose_render_fails_closed_without_tag_env`
失败——断言硬编码 stderr 必含 `AIOS_RC_SMOKE_API_TAG`，而 CI 的 Docker
Compose（2.337 时代）首个报错变量为 `AIOS_RC_SMOKE_WEB_TAG`（本机
v5.5.0 两变量都报且 API 在前，本地恒过——CI-only 回归）。fail-closed
行为本身正确（非零退出码成立），测试过度耦合报错顺序。窄修复：
`returncode != 0` 断言原样保留（不弱化），stderr 断言放宽为必点名
`AIOS_RC_SMOKE_API_TAG` 或 `AIOS_RC_SMOKE_WEB_TAG` 至少其一；零生产/
compose/runner 改动（M14-96 生产文件 pin 未动）。验证：焦点测试
1 passed + 全文件 **59 passed**（3.58s）+ ruff（test 文件）全绿 +
py_compile + `git diff --check` 干净。同步更新 CHANGELOG（M14-103
条目）与 ROADMAP（M14-103 状态更新）。

**M14-102 监控自然窗口证据回填**：worktree
`m14-102-monitoring-natural-evidence`，分支
`docs/evidence/m14-102-monitoring-natural-evidence`，基于 main
`3bb95a17898d3e4aea71570deee9d173945b5f80`（PR #188 merge = M14-101
合入，精确基点），单 local commit，不 push、不开 PR。docs-only：把
M14-101 合入（2026-09-23 06:45:08 +0800 = 2026-09-22T22:45:08Z）
15 分钟后计划任务 `AIOS-Monitoring-Pipeline` 的第一次自然调度运行
（2026-09-22T23:00:01Z，本地 07:00:01 GMT+8，PT15M :00 边界）回填为
可审计仓库证据——**本回填未触发任何运行**（被动观测：工件 mtime
2026-09-23 07:00:04 +0800 与报告 ended_at 精确一致，由该轮自身写出；
未运行/未查询/未修改计划任务）。canonical 工件
`.verify/artifacts/m14-14-monitoring-pipeline/pipeline-20260922-230004.json`（本机证据，不入库）
（gitignored 只读核验：**5871 bytes / SHA-256
`F913CEE7078DC308F7E77DB8954011FC865B7C94C3933981B107DFDCE01BFC04`**，
wc -c + sha256sum 与 Python hashlib 双轨复核一致）：
`overall_status=ok`；monitor ok/exit 0/**1.375s**（预算 480s）、
history ok/exit 0/**1.263s**（预算 90s，未超时）、insights ok/exit
0/**0.208s**（预算 15s）；lock acquired+released；全部步骤产物带
SHA-256 引用。判定：history 步回到 M14-79 正常轮量级（0.3–7.2s），
M14-101 针对的 ~90s 冷缓存超时形态未再现；boundaries 含 M14-101
同轮 provenance 边界原文（该文本只存在于 M14-101 后的
`PIPELINE_BOUNDARIES`）+ PR #188 合并早于运行 15 分钟——该轮运行的
是合入后管道代码；超时数值未放宽（history 仍 90s）。诚实边界：单轮
ok ≠ production readiness、不授权 cutover；`release_ready=false`/
`production_ready=false` 不变，发布门状态不变；**生产仍运行 m14-70
镜像**（current main 生产切换未另行完成则不变）；M14-101 本身未运行
计划任务的历史事实保持（本切片是其合入后自然窗口观测，兑现其证据
README §7 后续项）。验证：工件哈希/字节独立重算 + JSON 字段逐键断言
全过 + `git diff --check` 干净。证据
`docs/evidence/m14-102-monitoring-natural-evidence/README.md`（唯一
入库证据文件），同步更新 CHANGELOG（M14-102 条目）与 ROADMAP（M14-102
状态更新）。

**M14-101 监控历史聚合性能修复 + 管道固定名产物同轮新鲜度**：worktree
`m14-101-monitoring-history-performance`，分支
`ops/m14-101-monitoring-history-performance`，基于 main
`a583f918fba4ea6223b08afc275d909fefef152b`，后受控 rebase 到 main
`df24125f131de64c8c8d4b5c675b228646b9ea8a`（PR #187 / M14-100 已合入；
rebase 仅解决三台账 docs 冲突，代码零变更），单 local commit，不 push、
不开 PR。目标：修复计划任务
`AIOS-Monitoring-Pipeline` LastTaskResult=1 背后的两处代码级根因
（monitor ok、history 聚合 ~90.202s 超时；源 ~946 份 monitor JSON），并
消除「超时报告引用旧固定名 history 产物」的证据歧义；**绝不只提高超时**。
交付：① `tools/ops/monitoring_history.py` 新增 `PathSafetyCache`（run 内
单一缓存贯穿发现与写出）：基线实现每候选文件重复 walk 同一祖先 symlink
检查链（每文件 ~17 次 stat × 946 ≈ 1.7 万次 stat 代理调用，~89% 冗余，
冷缓存毫秒级/次即 ~90s——与生产观测定量吻合）；缓存后祖先检查摊还
O(1)（`O(N·d)→O(N+d)`，ancestor_checks=8 与 N 无关），fail-closed 语义
逐项保留（正向结论才缓存、不存在路径永不缓存、mkdir 后 TOCTOU 复查恒
无缓存、`symlink-target`/`symlink-in-path`/`symlink-source` 词汇与
双层检查不变）；实测 N=946 stat 代理 17,044→~1,900（−89%）、N=1200
全程 0.172s（热缓存）；零超时数值变更（history 默认 90s 保持）。
② `tools/ops/monitoring_pipeline.py` history/insights 步固定名产物同轮
新鲜度：步骤执行前对每固定名采集 `(size, mtime_ns)` 指纹基线
（`Fs.stat_fingerprint` 注入点新增），步骤后仅新建/指纹变化者带 SHA-256
引用，预存未变文件记 `stale-preexisting-not-cited`（sha=null）——
mtime 指纹可区分零墙钟工具「重写产出逐字节相同内容」与「没写」（内容
哈希不可区分）；超时半写如实分列；monitor 步差集基线语义不变。
③ 新增 `services/api/tests/test_m14_101_monitoring_history_performance.py`
**16 passed**：1000+ 合成 monitor JSON 规模端到端/严格排序/malformed
拒绝零写入/同哈希去重/冲突拒绝；N=300 vs N=900 操作计数断言（exists
调用次数完全相等、祖先检查不随候选数重复、每文件 is_symlink ≤2）；
symlink fail-closed 双层保持；同轮 provenance 全场景（超时/失败 + 预存
旧产物零引用、ok 轮带哈希、半写分列、移除/基线不可读/symlink 产物）；
零子进程/零网络/零 env/零墙钟。验证：聚焦回归六件套
（monitoring_history/monitoring_pipeline/monitoring_insights/
monitoring_pipeline_task/m14-101/production_monitor）**652 passed**
（10.15s）；ruff + py_compile + `git diff --check` 全绿。诚实边界：
**真实 Windows 计划任务本切片未运行未触碰**（冷缓存推算为合成证据，
非生产实测）；零生产触碰（容器/计划任务/DB/MinIO/语音/secrets/日志/
代理零变更，canonical `.verify` 证据历史零接触）。证据
`docs/evidence/m14-101-monitoring-history-performance/README.md`（唯一
入库证据文件），同步更新 CHANGELOG（M14-101 条目）与 ROADMAP（M14-101
状态更新）。后续：下一次获准窗口让真实计划任务自然运行一轮，观测
history 步是否回到秒级（M14-79 正常轮观测 0.3–7.2s）——留 supervisor
决策。

**M14-100 本地 LLM 冒烟超时与生成预算显式化**：worktree
`m14-100-local-llm-timeout-budget`，分支 `ops/m14-100-local-llm-timeout-budget`，
基于 main `a583f918fba4ea6223b08afc275d909fefef152b`（PR #186 merge =
M14-98 合入，本地全 SHA 复核一致），单 local commit，不 push、不开 PR。
目标：把 M14-98 实证的 llm 冒烟失败边界（gateway 30s 超时硬编码、
max_tokens=2048 在饱和 GPU 生成 >30s、loopback 请求可被环境代理劫持、
httpx.ReadTimeout 未映射 LlmUnavailable）修复为**显式、可配、离线可测**
的配置与契约面——零 live provider/GPU 探测、零生产变更。四项窄修复：
① `LlmGateway(timeout_seconds=…)`（>0 校验、与 transport 注入互斥）+
`Settings.llm_timeout_seconds`（env `LLM_TIMEOUT_SECONDS`，空=既有默认
30s，cloud 零漂移；compose/.env.example/rc-smoke 同槽位接线）+ main/
build_llm_judge 装配全透传；② `HttpxTransport` 对 loopback URL
（localhost/127.0.0.0/8/::1，ipaddress 判定）强制 `trust_env=False`
（M14-98 attempt1 httpcore http_proxy 帧教训），云端 URL 保持 httpx 默认
（语义零漂移）；③ httpx TimeoutException/HTTPError 统一映射
`LlmUnavailable`（消息只含类型名与秒数，不含 URL/key——redaction 测试
锁定）；④ 冒烟简单探针有界预算默认 256（`LLM_SMOKE_MAX_TOKENS` 可覆写；
2048 实证超时、32 有 thinking-only 空 content 风险——256 为未实测折中），
rubric judge 探针保持 gateway 生产默认 1024（冒烟不改变生产 chat 语义）。
API 契约决策：留在 OpenAI 兼容 /v1 + 既有 max_tokens 字段（M10-01 既有
契约；预算已被本地端点实证消费；未实证的 reasoning 控制字段不进 payload
——M14-71 options.num_ctx 教训；native /api/chat think 适配器留待带 live
验证的后续切片）。验证：新契约套件
`test_llm_gateway_timeout_budget.py` **27 passed**（全部 fake transport/
monkeypatched httpx.Client/本地 Response，零网络）+ 脚本契约
`test_smoke_llm_script.py` 7 passed（含 timeout/预算/干净 FAIL 锚点）+
gateway/provider-smoke/config/compose/rc-smoke 聚焦回归全绿 + **全量
离线套件 4211 passed / 33 skipped** + ruff 全绿 + py_compile + `bash -n` +
`git diff --check` 干净；M14-96 生产 pin（docker-compose.yml）按机制
**显式更新**（空默认槽位，生产渲染零漂移）。证据
`docs/evidence/m14-100-local-llm-timeout-budget/README.md`（设计/API 契约
依据/测试矩阵/边界全录）。**边界：本切片未重跑任何 live LLM/provider/
GPU 探测——llm provider-smoke 步仍为未验证状态**，真实重跑（GPU 空闲
窗口 + 运维选定超时/预算值）是后续运维动作（M14-98 §4 纪律不变）。

**M14-99 Harmony 登录回归（post-login regression）**：worktree
`m14-99-harmony-post-login-regression`，分支 `harmony/m14-99-post-login-regression`，
原基于 main `841b36f`（PR #185 merge = M14-95 合入，精确基点），后受控 rebase 到
main `0982c24`（PR #190 / M14-103 已合入；rebase 仅解决三台账 docs 冲突，代码零
变更），单 local commit，不 push、不开 PR。
目标：post-login 回归路径下防止 Home 六区持续 LOADING 状态误判（M14-89/95 既有
auth smoke 的已知缺口）。交付：① `tools/harmony_release/auth_smoke.py`
新增 `_poll_home_zones_settled`（有界轮询布局 dump，判定 Home 六区是否加载
完成）；② `tests/harmony_release/test_auth_smoke.py` 新增 6 个测试（4 个
`_poll_home_zones_settled` 场景 + 2 个默认工厂 wire mock 用例，49 → 55）。
Harmony 模拟器 `127.0.0.1:5555` 真实执行：HAP 533946 bytes
SHA256 `91596B12DA6871C41B8581B7B3D6D51549B352585B701DFB9C99FFA67701C21F`（未签名）；12 步 = 11 ok + 0 failure + 1
not_run（唯一 `auth_off_local`/`auth_phase_skip`），warnings=0、
request_failures=0、mutation=true、cleanup=true；launcher status=executed；
宿主后端 OS 动态 loopback 端口 57250、设备侧 `http://10.0.2.2:57250/`；
首次 launcher 尝试 `server_start_failed` → 重跑成功。验证：`test_auth_smoke.py`
**55 passed**、`test_auth_smoke_launcher.py` **20 passed**、py_compile/ruff
（F,E9,W605）/`git diff --check` 全绿。诚实边界：未签名 HAP；Harmony 模拟器
`127.0.0.1:5555`（非真机、未触碰 Android 真机）；零生产容器/DB/MinIO 接触；
`production_ready=false` 不变。证据
`docs/evidence/m14-99-harmony-post-login-regression/README.md`（唯一入库
证据文件），同步更新 CHANGELOG（M14-99 条目）、ROADMAP（M14-99 状态更新）
与 PROJECT_STATUS 顶部任务结构（M14-95 降级为前一任务）。

## 前一任务（M14-99 Harmony 登录回归——已随 PR #191 合并 main `aa4bb55397dba7317f632cfae485867360b85d49`；current-main provider-smoke 门刷新由 M14-104 接续）

## 前一任务（M14-98 current-main provider-smoke 门证据刷新——已随 PR #186 合并 main `a583f918fba4ea6223b08afc275d909fefef152b`；本地 LLM 超时/预算修复由 M14-100 接续）

**M14-98 current-main provider-smoke 门证据刷新**：worktree
`m14-98-current-provider-smoke`，分支 `ops/m14-98-current-provider-smoke`，
基于 main `841b36f48378108a1dd51d39896922ab58c1eb82`（PR #185 merge =
M14-95 合入，精确基点，fetch 后 origin/main 全 SHA 复核一致），单 local
commit，不 push。目标：对 current main 重新真实执行易失
provider-smoke 三件套（search/local-voice/llm + aggregate），绝不复用
M14-88 JSON 冒充当前、绝不手改 gate JSON、绝不合成 pass；零生产触碰
（容器/计划任务/DB/MinIO/语音/secrets/代理生命周期零变更，对既有端点
只读使用）。环境：worktree 从零 uv venv CPython 3.12.14 + api/dev
requirements（canonical `.venv` 零触碰）。真实结果（执行窗口
2026-09-22T16:54:20Z–17:07:08Z，预检全绿）：**search PASS**（exit 0，
6449ms，results=5，authorities=community——当前真实返回）；**local-voice
PASS**（exit 0，97934ms，ASR local-funasr 5102ms/真实中文转写 42 bytes +
TTS local-cosyvoice 92410ms/218924 bytes RIFF WAV）；**llm 两跑真实
FAIL**（exit 1，32402ms/30506ms `httpx.ReadTimeout`）——attempt1 模型
冷加载 >300s（16GB GPU 与语音/训练/VMware 进程共存争抢）+ gateway 默认
30s 超时 + 当次 shell NO_PROXY 参数展开传递异常（traceback 含代理帧）；
attempt2 字面量 NO_PROXY 直连（代理帧消失）且模型已驻留 VRAM 后仍超时：
thinking 模型 max_tokens=2048 在 GPU 100% 争抢下生成 >30s（warm 旁证
max_tokens=8 直连 200/6.4s）。判定**本地资源/超时边界**（非 provider
不可用、非工具/脚本缺陷、非代理阻断）；未重启任何进程（blocker 不是
重启理由）；吞吐多档测量被中止未完成（如实记录）。
**provider-smoke-aggregate 未运行**（链未全 pass 按纪律停止，无
provider-smoke.json）——provider-smoke 门本轮未通过；本切片不刷新
ci-main/release-check、不重新聚合 evidence-cockpit，
`release_ready=false`/`production_ready=false` 不变，发布审批 human-only。
验证：聚焦契约六件套（provider_smoke_evidence/release_readiness/
searxng_local_provider/smoke_search/smoke_voice_local/
provision_ollama_model）**235 passed**（4.61s，全部离线不依赖 live
provider）；ruff（services/api）全绿（零 Python 变更基线复核，无
py_compile 触及范围）；`git diff --check` 干净。证据 worktree
`.verify/artifacts/m14-98-current-provider-smoke/`（本机证据，不入库） 13 文件 sha256 锚定
（4 个工具生成 JSON 含 2 份 llm 失败证据 + stdout/window 留档 + 脱敏
诊断/预检记录 + SHA256SUMS）；README
`docs/evidence/m14-98-current-provider-smoke/README.md`（唯一入库证据
文件），同步更新 CHANGELOG（M14-98 条目）与 ROADMAP（M14-98 状态更新）。
后续：GPU 空闲窗口重跑 llm 步 + 补跑 aggregate 是后续运维动作（留
supervisor 决策）。

## 前一任务（M14-95 Harmony 真实认证冒烟——已随 PR #185 合并 main `841b36f48378108a1dd51d39896922ab58c1eb82`；current-main provider-smoke 门刷新由 M14-98 接续）

**M14-95 Harmony 真实认证冒烟（real auth smoke）**：worktree
`m14-95-harmony-real-auth-smoke`，分支 `harmony/m14-95-real-auth-smoke`，
真实执行/代码基点 = main `001af38e8786c9578076143351978b96d0332874`
（PR #181 merge = M14-89 合入）；单 local commit 后受控 rebase 至
current origin/main
`c0610e9e2ed13864a0bd00df2e213ab13b4830d8`（PR #184 merge = M14-97
合入；rebase 仅解三台账 docs 冲突零代码变更），不 push、不开 PR。
目标：把 M14-89 认证会话冒烟的认证面对象从 mock 服务器升级为**仓库
真实 FastAPI 认证后端**（隔离 SQLite + 合成用户 + OS 分配 loopback
动态端口），在真实 Harmony 模拟器上闭环验证登录/401/冷重启会话/
登出。交付：① `services/api/app/ops/auth_smoke_server.py`
（`AuthSmokeServer`——复用 `create_app()` 零重复造认证（M9-01/M9-04/
M9-06 门禁 + M10-03 cookie 行为）、隔离 SQLite 文件库不碰主库、
`bind(0)` OS 分配任务自有端口、种子合成用户走真实 bcrypt 登录路径、
受保护 `GET /api/v1/smoke/protected` 证明业务门禁真实生效、
AUTH_SECRET 显式且 ≥32 字节否则拒绝启动、全输出对 secret/口令/token
脱敏、冷重启=同库+同 secret 新进程）；②
`tools/harmony_release/auth_smoke_launcher.py`（默认 plan-only 零副作用
——不执行时 server 工厂从不调用；`--execute` 才起后端并把动态 base
注入冒烟；`finally` 只停自有后端；报告永不携带口令/令牌/secret/绝对
私有路径（db_path→`<task-work-dir>`）；直接脚本导入回退 + `--help`
零副作用）；③ `auth_smoke.py` 增强 `device_api_base()`（从已验证
loopback `--api-base` 动态端口派生设备侧 10.0.2.2 URL，fail-closed
拒绝一切未验证形态，Settings 输入/断言改用派生值）。轮次史（全部
真实）：B3 失败——相对 db_path 在宿主种子 cwd 与 uvicorn 子进程 cwd
间漂移致登录 401（遗留 `services/api/m14-95-auth-smoke.db`（本机证据，不入库）
gitignored 未入库）；B4 修复相对 db_path 解析到 work_dir 下；B5 复跑
仍失败——work_dir 本身可为相对路径仍漂移（`server_start_failed`/
RuntimeError）；B6 修复——work_dir `Path.resolve()` 绝对化 + sqlite
URL 保持 `Path.as_posix()` + launcher 直接脚本导入回退 + 零副作用
`--help`；**B7 真实模拟器复跑通过**——exit 0，**12 步=11 ok+1
not_run**（唯一 `auth_off_local`/`auth_phase_skip`），
install/start/settings/home/wrong-password/login/cold-restart/logout/
background/uninstall 全 ok，宿主契约 7/7 matched（`login_200_token`
200 usable_token=True token_type_bearer=True），warnings=0、
request_failures=0、mutation/cleanup=true；后端 127.0.0.1:52439（OS
动态端口），设备侧派生 `http://10.0.2.2:52439/`；HAP 533946 bytes
SHA256
`A8348FDEF303A63F95F4C380F32F016B6F6F4E047624A3FB5736BBB5893F78BB`
（未签名）；证据 SHA256 锚定 `auth_smoke_launcher.json`（工具产物，不入库）
`6E9B300FC688D7649643155ABB4ED14ADFABB8C1CB65823122572F6C34F1B166`
（5658 bytes）与 `auth_smoke_on.json`（工具产物，不入库）
`1E87FA99AAA08BFDBEF155570F9013629CAE0B1B449B0461A8B8E1E814E22818`
（4573 bytes）；server log 0 字节如实记录；布局证据=摘要哈希+节点数
（content_recorded=false，无截图不虚构）。边界：突变仅限目标 HAP 且
收尾已卸载；Android 真机 EYFBB22923201473 未触碰；模拟器与生产服务
未重启/停止/触碰；真实后端≠生产后端（loopback 一次性隔离 SQLite+
合成凭据）；未签名 HAP 不构成发布授权；`production_ready=false`
不变。验证（canonical venv）：API 聚焦 **24 passed**、launcher 聚焦
**20 passed**、`test_auth_smoke.py` **49 passed**（基线 34+15 新参数
化项）；py_compile/ruff（F,E9,W605）/`git diff --check` 全绿（rebase
后复跑同绿）。证据
`docs/evidence/m14-95-harmony-real-auth-smoke/README.md`（唯一入库
证据文件），同步更新 CHANGELOG（M14-95 条目）与 ROADMAP（M14-95
状态更新）。


## 前一任务（M14-97 current-main 代码绑定门证据刷新 + evidence-cockpit 聚合——已随 PR #184 合并 main `c0610e9e`；Harmony 真实认证冒烟由 M14-95 接续）

**M14-97 current-main 代码绑定门证据刷新 + evidence-cockpit 聚合（code-bound
gates refresh + cockpit aggregation）**：worktree
`m14-97-current-main-release-evidence`，分支
`ops/m14-97-current-main-release-evidence`，基于 main
`b374aa5227aafbbbc94282fcb948dcf60223602a`（PR #183 merge = M14-96 RC
彩排冒烟合入，精确基点，fetch 后 origin/main 复核一致），单 local
commit（不 push、不开 PR）。目标：对 current main `b374aa5` 只刷新
**代码绑定门**（ci-main/release-check）并以 M14-91 evidence-cockpit
重新聚合发布证据；沿用 M14-94/M14-92 证据契约/流程——绝不手改 gate
JSON、不合成结果、不复制 M14-94 产物（CI run/隔离环境/release-check
运行全部本轮新执行）、不搬运旧生产状态证据冒充新执行；零生产触碰
（零容器/计划任务/DB/MinIO/语音/secrets/soak 历史/审批，零部署，零
VPN/代理状态操作——网络访问经宿主已在跑的 sing-box 回环端口以 shell
环境变量借用，未启停任何代理进程/系统代理设置）。基点增量
（001af38→b374aa5，4 commits/9 文件 +2847/−1）：PR #182 M14-94 证据
（docs）+ PR #183 M14-96 RC 彩排冒烟（**真实代码**：
rc_smoke_rehearsal.py +957/tests +1126/compose.rc-smoke.yml +154）——
services/api 测试集 +59，代码绑定门必须真实重新执行。刷新（canonical
gitignored `.verify/artifacts/m14-97-current-main-release-evidence/`（本机证据，不入库）
6 文件 sha256 锚定）：① **ci-main**：`gh api`（runs?head_sha=b374aa5…
+ runs/35738367558/jobs，raw 归档）命中真实 push/main run
**35738367558**（该 SHA 唯一 run，run_number 486；created
2026-09-22T14:09:40Z，conclusion=success，**5/5 jobs success**——
API/Docker/Release tools/Android/Web，job 名集合精确断言），按
`_eval_ci_main` 契约由断言脚本（失败即非零退出不产出，ruff+py_compile
通过）从 raw 事实程序化派生（1123 bytes，未复用 M14-94 run
35719771321）；② **release-check**：从零重建环境（uv venv CPython
3.12.14 + npm ci 411 packages）新工作区跑 `release-check-isolated`
full——运行前前置核验执行树 `git rev-parse HEAD`==b374aa5 且 porcelain
为空（declared-head 诚实性前提），**all_green=true 10/10 pass**（pytest
**4158 passed/33 skipped** in 261.05s，较 M14-94 的 4099 恰 +59=PR #183
新增 rc-smoke 测试的预期对账；migration head==0027_audit_chain；
backup/voice(17324 bytes)/license/e2e(5 步 3301 ms) 全过），产物逐字节
复制改名（byte-identical=True）；③ **evidence-cockpit 聚合**（docs
编辑前、HEAD 仍为干净 b374aa5 时运行；canonical 源路径逐一取自
M14-91/M14-94 staged-inventory 登记，staging 前 7 个既有源文件 sha256
与登记值逐一 MATCH）：staged 本切片新 ci-main/release-check + 既有
M14-83/85/87/88 canonical 六门 + anchor companion，
`--gate-declared-head release-check=b374aa5`（执行树核验成立）——
**pass=8/pending=0/blocked=0/missing=3/malformed=0/tampered=0**，ci-main
（embedded）/release-check（flag）stale=**current**，**blockers 仅剩
`long-soak:not-staged-required`**，`release_ready=false`/
`production_ready=false`/cockpit_ready=false、**exit 1 如实**（不以任何
方式强制 exit 0）；staged 9 文件外部复核 **9/9 IDENTICAL**。验证：
cockpit 三件套 **145 passed**（3.02s）+ release-check 三件套
**137 passed, 1 warning**（3.09s）；canonical 五文件 json.load 通过 +
staged/canonical 哈希一致性复核；`git diff --check` 干净（docs-only）。
诚实边界：long-soak 24h 审计未发生（M14-79 权威锚最早审计
2026-09-22T15:00:01Z 未届满，cockpit 生成于 14:39:55Z 早于该时点约
20 分钟；M14-93 runner 到期后对真实 history 的执行是后续运维动作，本
切片零 soak 接触）；release-approval human-only 从未发生；
production-state 六门为各切片时点快照呈现不 block（效力判断留
supervisor + 声明通道；provider-smoke 易失性如 M14-88 记录）；
turn-tls optional；生产仍运行 m14-70 镜像；M14-96 已随基点合入
（CI/release-check 覆盖其合入后状态，镜像构建/起栈结论以 M14-96
canonical 为准）；代码绑定门只对执行时点树成立、main 再前移即再
stale。证据 `docs/evidence/m14-97-current-main-release-evidence/
README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-97 条目）与
ROADMAP（M14-97 状态更新）。

## 前一任务（M14-96 RC 本地彩排冒烟——已随 PR #183 合并 main `b374aa5`；current-main 代码绑定门证据刷新 + cockpit 聚合由 M14-97 接续）

**M14-96 RC 本地彩排冒烟（release-candidate local rehearsal smoke）**：worktree
`m14-96-release-candidate-smoke`，分支
`ops/m14-96-release-candidate-smoke`，基于 main
`c9de72214fbe07f41f5d6706e1c72ccb7e60cac3`（PR #182 merge = M14-94
证据合入，精确基点），单 local commit（不 push、不开 PR）。目标：
为 API/Web 镜像提供**与运行中生产栈（aios-m14-03-production-rehearsal）
并存**的隔离 RC 本地彩排冒烟机制并真实执行一次——任务自有 compose
项目、唯一镜像 tag、独占 loopback 端口、生产默认零漂移；失败必须如实
报告。交付：① `infra/docker-compose.rc-smoke.yml`（name
`aios-m14-96-rc-smoke`，恰五服务 postgres/redis/minio/api/web，零
build 段 + 全服务 `pull_policy: never`，api/web 镜像 tag 经 `${VAR:?}`
必填变量注入，数据面零宿主端口、边缘面仅 127.0.0.1:18096/13096（与
生产 compose 端口全集 5433/6379/9000-9001/8000/3000/7880-7892/8878
零交集，契约测试静态断言），零 restart 策略、卷仅项目级一次性两卷，
api environment 逐键逐字复制生产 compose（唯一刻意差异 CORS 默认指向
冒烟 Web 13096），healthcheck/depends_on 与生产逐块一致；默认 no-op
——只有被 -f 显式引用才生效；不用 overlay 组合生产文件的原因：
compose ports 合并语义为拼接，无法摘除生产硬编码宿主端口）；②
`tools/ops/rc_smoke_rehearsal.py`（M14-93 同款单文件纯标准库
fail-closed runner，子进程/HTTP/bind/时钟全注入可测）：前置校验
（HEAD==--base-sha、porcelain 脏文件全部落在镜像构建输入面
services/api/{app,requirements.txt,alembic*}/Dockerfile/VERSION/
.dockerignore/package*.json/apps/web 之外、项目零残留容器/卷、唯一
tag `aios/{api,web}:m14-96-rc-smoke-<HEAD>` 不存在（绝不覆盖
v0.1.0/生产 tag）、infra 镜像本地在库（自 compose 解析 pin，绝不
pull）、127.0.0.1:18096/13096 bind 预检、compose config 渲染且项目
名/服务集精确）→ 唯一 tag 构建（Web build-arg NEXT_PUBLIC_API_BASE_URL
指向冒烟 API）→ 隔离 up --no-build（compose env 全量剥离宿主 AIOS_*
漂移变量、只注入纯 tag 后缀）→ 五服务健康轮询 → docker port
loopback 独占证明 → 八项 loopback 探针（/health、version==VERSION
文件、auth_enabled=true、匿名 GET /papers 401、匿名 POST
/resources/upload 401（既有 require_user 应用级门禁契约——「已契约
定义」的匿名保护写断言）、Web / 与 /login、CORS preflight 回显）→
无论成败恒拆本项目（down --volumes --remove-orphans）+ 残留复核 →
前后全机 docker ps -a/volume/network/compose-ls 快照等价证明（本项目
之外任何漂移即失败）→ 证据 + SHA256SUMS；assert_safe_argv 运行期
白名单护栏（compose 恒 -f 冒烟文件 + -p 项目名，stop/rm/push/system
等动词一律 GuardError）；退出码 0 pass / 1 refused / 2 failed / 3
用法错误。③ 生产默认零漂移回归：infra/docker-compose.yml、
build_release_candidate.sh、smoke_docker.sh 三文件 LF 归一化字节级
sha256 pin 基点 c9de722 git blob（任何生产面改动击穿 pin）。真实
执行（2026-09-22T13:46:06–10Z，canonical gitignored
`.verify/artifacts/m14-96-release-candidate-smoke/`（本机证据，不入库） 7 文件 +
SHA256SUMS）：前置校验全绿（HEAD==c9de722、porcelain 恰本切片 3 个
tooling 新文件且全部在镜像构建输入面之外=build_inputs_clean、真实
docker compose config 渲染通过、全机 before 快照：生产 7 容器全部
healthy Up 33 hours）；构建在 `FROM python:3.12-slim` metadata 解析
失败——本机 daemon registry mirror（docker.m.daocloud.io）经静态系统
代理 http://127.0.0.1:7892（当时无监听，连接拒绝）不可达，且本地
镜像库经只读核查无 python:3.12-slim / node:22-alpine → 离线/no-pull
构建前提不成立；按 supervisor 纠正边界（禁启停 VPN/sing-box/代理/
daemon 配置）**诚实停止，不重试**——最终结论 **status=failed，
reasons=[build-failed:api]（runner exit 2）**。fail-closed 按设计
生效：compose 从未 up、零容器/零卷创建（事后复核项目 label 0）、
无清理面、生产零触碰。执行暴露并已修复真实缺陷：runner 曾把完整
ref 注入 tag env（compose image 已带前缀 → 渲染双重前缀镜像名，栈
未起零影响）——修复为纯 tag 后缀 + 回归测试锁定。VPN 事件披露：
supervisor 纠正前误调用 vpn-manager on（sing-box 已被拉起、7892
监听），纠正后零 VPN/代理/daemon 操作，会话 Stop 钩子按环境规约
兜底清理。验证：聚焦契约 **59 passed**（compose 静态 15 + 真实
compose 渲染 3（有 Docker）+ 生产字节级 pin/语义回归 5 + runner 36）
+ 邻域回归 **176 passed, 3 skipped**（test_release_candidate /
test_release_check_isolated / test_compose_profiles /
test_compose_restart_policy 零回归）+ `ruff check services/api
tools/ops/rc_smoke_rehearsal.py` 全绿 + py_compile + `git diff --check`
干净。诚实边界：起栈/健康/探针/拆栈证明未发生（构建失败是前置，
机制零改动待出站面可用后一次复跑补齐）；运行时生产并存未被执行
证明（由静态契约 + before 快照 + 零容器事实支撑）；`release_ready=
false`/`production_ready=false` 不变，发布审批 human-only；生产仍
运行 m14-70 镜像。证据 `docs/evidence/m14-96-release-candidate-smoke/
README.md`（唯一入库证据文件），同步更新 CHANGELOG（M14-96 条目）、
ROADMAP（M14-96 状态更新）与 tools/ops/README.md 工具注册。

## 前一任务（M14-94 current-main 代码绑定门证据刷新 + evidence-cockpit 聚合——已随 PR #182 合并 main `c9de722`；RC 本地彩排冒烟由 M14-96 接续）

**M14-94 current-main 代码绑定门证据刷新 + evidence-cockpit 聚合（code-bound
gates refresh + cockpit aggregation）**：worktree
`m14-94-current-main-release-evidence`，分支
`ops/m14-94-current-main-release-evidence`，基于 main
`001af38e8786c9578076143351978b96d0332874`（PR #181 merge = M14-89
auth session 合入，精确基点；fetch 后 origin/main 复核一致），单 local
commit（不 push、不开 PR）。目标：对 current main `001af38` 只刷新
**代码绑定发布门**（ci-main / release-check），并以 M14-91
evidence-cockpit 聚合器重新汇总发布证据；沿用 M14-92/M14-90 证据契约/
流程，绝不手改 gate JSON、不合成 pass、不复制 M14-92 产物（CI run/
隔离环境/release-check 运行全部本轮新执行）、不搬运旧生产状态证据冒充
新执行；`release_ready=false`/`production_ready=false` 全程不变。基点
增量（ddec7df→001af38，6 commits/18 文件 +5529/−43）：PR #179 M14-92
证据（docs）+ PR #180 M14-93 runner（**真实代码**：
`tools/ops/long_soak_release_window.py` +554、
`services/api/tests/test_long_soak_release_window.py` +686）+ PR #181
M14-89 harmony auth session（**真实代码**：Harmony AuthPane/
AuthSession/TokenVault、`tools/harmony_release/auth_smoke.py` +1925、
`tools/harmony_mock/` +465、`tests/harmony_release/test_auth_smoke.py`
+520）——services/api 测试集 +45，代码绑定门必须真实重新执行才对
001af38 成立。执行（canonical
`.verify/artifacts/m14-94-current-main-release-evidence/`（本机证据，不入库） 6 文件
sha256 锚定，gitignored 不入库）：① **ci-main** `gh api`
（runs?head_sha=001af38… + runs/35719771321/jobs，raw 归档）命中真实
push/main run **35719771321**（该 SHA 唯一 run，run_number 482；created
2026-09-22T11:08:11Z，conclusion=success，**5/5 jobs success**——
API/Docker/Release tools/Android/Web，job 名集合精确断言），按
`_eval_ci_main` 契约由断言脚本（失败即非零退出不产出，ruff +
py_compile 通过）从 raw 事实程序化派生 `evidence/ci-main.json`（本机证据，不入库）
（1120 bytes，未复用 M14-92 run 35670971994）；② **release-check**
从零重建环境（uv venv CPython 3.12.14 + npm ci 411 packages）新工作区
跑 `release-check-isolated` full——运行前前置核验执行树
`git rev-parse HEAD`==001af38 且 porcelain 为空（后续
`--gate-declared-head release-check=001af38` 声明的诚实性前提），
**all_green=true 10/10 pass**（pytest **4099 passed / 33 skipped** in
238.33s，较 M14-92 @ ddec7df 的 4054 恰 +45 = PR #180 新增 soak-window
runner 测试的预期对账；migration current==head==0027_audit_chain；
backup tables:30 files:1；voice local 17324 bytes；license api 15/web
ok/models 7/sources 6；e2e 5 步 1179 ms），产物逐字节复制改名
`evidence/release-check.json`（本机证据，不入库；byte-identical=True）；③
**evidence-cockpit 聚合**（docs 编辑前、HEAD 仍为干净 001af38 时运行；
canonical 源路径逐一取自 M14-91 README/staged-inventory/cockpit-smoke
gate_bindings 登记，不猜测；staging 前 7 个既有生产状态源文件 sha256
与 M14-91 登记值逐一 MATCH）：staged 本切片新 ci-main/release-check +
既有 M14-83/85/87/88 canonical 六门 + anchor companion——**evaluator
pass=8 / pending=0 / blocked=0 / missing=3 / malformed=0 / tampered=0**，
ci-main stale=**current**（内嵌 merge_commit=001af38）、release-check
stale=**current**（flag 声明，执行树核验成立），**blockers 仅剩
`long-soak:not-staged-required`**，`release_ready=false`/
`production_ready=false`/cockpit_ready=false、**exit 1 如实**（不以任何
方式强制 exit 0）；staged 9 文件外部复核 **9/9 IDENTICAL**。验证：cockpit
三件套 **145 passed**（1.44s）+ release-check 三件套 **137 passed,
1 warning**（3.22s）；canonical 六文件 json.load 通过 + staged/canonical
哈希一致性复核；`git diff --check` 干净（docs-only）。诚实边界：long-soak
24h 审计未发生（M14-79 权威锚最早审计 2026-09-22T15:00:01Z 未届满，
cockpit 生成于 11:30Z 早于该时点；已合入的 M14-93 runner 到期后对真实
history 的执行是后续运维动作，本切片零 soak 接触）；release-approval
human-only 从未发生；production-state 六门为各切片时点快照呈现不
block（效力判断留 supervisor + 声明通道；provider-smoke 易失性如
M14-88 记录，发布窗口前需按当时拓扑真实重推导）；turn-tls optional；
生产仍运行 m14-70 镜像；代码绑定门只对执行时点树成立、main 再前移即
再 stale。证据
`docs/evidence/m14-94-current-main-release-evidence/README.md`（唯一
入库证据文件），同步更新 CHANGELOG（M14-94 条目）与 ROADMAP（M14-94
状态更新）。

## 前一任务（M14-93 长稳到期审计/导出 runner——已随 PR #180 合并 main `6917154`；current-main 代码绑定门证据刷新 + cockpit 聚合由 M14-94 接续）
**M14-93 长稳到期审计/导出 runner（long-soak due-time audit/export
runner）**：worktree `m14-93-long-soak-window-runner`，分支
`ops/m14-93-long-soak-window-runner`，基于 main `0bfd560`（PR #179 merge =
M14-92 证据合入，精确基点），单 local commit（含 supervisor correction R2
amend；不 push、不开 PR）。目标：
把 M14-79 权威锚定窗口（soak-window-anchor.json）到期后的「重跑 soak
审计 + 逐字节导出 long-soak 门证据」从人工命令拼装固化为单一
fail-closed 仓库工具——**移除手工拼装风险，而不是移除判定**。新工具
`tools/ops/long_soak_release_window.py` + 契约测试
`services/api/tests/test_long_soak_release_window.py`（45 项）：① 锚定
记录严格校验（九键全集/schema_version/tool/follow_up_audit_tool 逐字
匹配、window_minutes==审计策略窗口 1440、earliest_audit_collected_at
恰等于锚点+窗口、generated_at==锚点零墙钟产锚不变式、precondition
取值域（tail_non_ok_count==0——锚只可能产自 open 门）、boundaries 与
产锚工具逐字一致——手改锚提前到期或篡改前置即拒绝）；② 到期判定
零墙钟（**最新历史样本**对比 earliest_audit_collected_at，绝不读系统
钟；未到期固定词汇 not-due 拒绝=零审计零证据 exit 1；样本早于锚点
本身=history-before-anchor 拒绝）；③ 审计语义零重复实现（路径解析/
逐行严格解析/全局校验/留存/分类全部直接调用既有 soak_stability_audit
函数，策略固定 release-readiness 接受口径 1440/15/20/500、不暴露任何
策略参数——策略漂移即证据不可用）；④ 导出纪律（pending 拒绝导出
exit 2；只有 pass/blocked 把 soak-audit-report.json **逐字节复制**为
`evidence/long-soak.json`（本机证据，不入库）——utf-8 往返预检 + 写后重读复核 + 双 sha256
必须相等 + 审计输入哈希后置断言，绝不改写/重序列化门证据；blocked
照常导出诚实 blocked 证据 exit 3；pass exit 0）；⑤ 全新输出目录强制
（已存在/symlink 拒绝）、输出仅安全元数据（状态/固定词汇原因/时间戳/
计数/sha256）、CLI stdout 与 argparse help 同纪律（R2：help 只作通用
输入描述、绝不插值 DEFAULT_* 绝对路径值，stdout 只打印文件名/状态/
时间戳/固定词汇原因、绝不回显 args 锚定/历史/输出目录路径——默认
路径行为不变、默认值仍注册并被测试断言）、零子进程/零网络/零计划
任务/零 env 读取/零生产触碰、生成时间戳取自最新样本（同输入重跑输出
逐字节相同）。测试锚定记录
fixture 由真实 `soak_window_gate --anchor` 在合成干净历史上产出后
消费；覆盖四态（not-due/due-pass 恰在到期边界/due-blocked/due-pending
拒绝导出）、篡改锚变体、损坏写入 read-back 拒绝、历史拒绝面、输出
目录护栏、零墙钟重跑一致、隐私标记不泄漏、CLI 默认值、R2 回归（成功
与拒绝路径 CLI stdout+stderr 及 parser help 逐字扫描：无盘符/绝对
路径形态、无 DEFAULT_* 插值、无 REPO_ROOT）。验证：聚焦
**45 passed**（0.96s）+ 邻域三件套（test_soak_window_gate/
test_soak_stability_audit/test_release_readiness）**157 passed** 零回归
（合计 202）；py_compile 通过；ruff 工具与测试双绿；`git diff --check`
干净。诚实边界：本 runner **不使 long-soak 通过**（blocked 窗口导出的
就是 blocked 证据）；真实 24h 长稳审计在本切片中未发生（全部验证基于
合成 fixture，M14-79 锚 2026-09-22T15:00:01Z 到期后的真实执行是后续
运维动作，本切片不预宣称其结果）；`release_ready=false`/
`production_ready=false` 不变；发布审批 human-only；零生产触碰（工具
从未对真实生产 history.jsonl 或真实锚定记录执行）。证据
`docs/evidence/m14-93-long-soak-window-runner/README.md`（唯一入库证据
文件），同步更新 CHANGELOG（M14-93 条目）与 ROADMAP（M14-93 状态
更新）。

## 前一任务（M14-92 current-main 代码绑定门证据刷新 + evidence-cockpit 聚合——已随 PR #179 合并 main `0bfd560`；长稳到期审计/导出 runner 由 M14-93 接续）
**M14-92 current-main 代码绑定门证据刷新 + evidence-cockpit 聚合（code-bound
gates refresh + cockpit aggregation）**：worktree `m14-92-current-main-code-evidence`，
分支 `ops/m14-92-current-main-code-evidence`，基于 main
`ddec7df463d2ae7d751e82a0b4fd319c1439c391`（PR #178 merge，精确基点；fetch 后
origin/main 复核一致），单 local commit（不 push、不开 PR）。目标：对新 main
只刷新**代码绑定发布门**（ci-main / release-check），并以新合入的 M14-91
evidence-cockpit 首次作为 current 刷新聚合器重新汇总发布证据；沿用
M14-86/M14-90 证据契约/流程，绝不手改 gate JSON、不合成 pass、不复制 M14-90
产物（CI run/隔离环境/release-check 运行全部本轮新执行）、不搬运旧生产状态
证据冒充新执行。基点增量（7cca73f→ddec7df，5 commits/8 文件 +1923）：PR #177
M14-90 证据（纯 docs）+ PR #178 M14-91 cockpit（**真实运行时改动**：
evidence_cockpit.py +507 / cli.py +155 / tests +723）——services/api 有真实
代码与测试集变更，代码绑定门必须真实重新执行才对 ddec7df 成立。执行
（canonical `.verify/artifacts/m14-92-current-main-code-evidence/`（本机证据，不入库） 6 文件
sha256 锚定，gitignored 不入库）：① **ci-main** `gh api`（runs?head_sha=
ddec7df… + runs/35670971994/jobs，raw 归档）命中真实 push/main run
**35670971994**（该 SHA 唯一 run；created 2026-09-22T00:12:27Z，
conclusion=success，**5/5 jobs success**——API/Docker/Release tools/Android/
Web），按 `_eval_ci_main` 契约由断言脚本（失败即非零退出不产出，ruff +
py_compile 通过）从 raw 事实程序化派生 `evidence/ci-main.json`（本机证据，不入库；1112 bytes）；
② **release-check** 从零重建环境（uv venv CPython 3.12.14 + npm ci 411
packages）新工作区跑 `release-check-isolated` full——运行前前置核验执行树
`git rev-parse HEAD`==ddec7df 且 porcelain 为空（后续 `--gate-declared-head
release-check=ddec7df` 声明的诚实性前提），**all_green=true 10/10 pass**
（pytest **4054 passed / 33 skipped** in 238.32s，较 M14-90 @ 7cca73f 的 4024
恰 +30 = PR #178 新增 cockpit 测试的预期对账；migration current==head==
0027_audit_chain；backup tables:30 files:1；voice local 17324 bytes；license
api 15/web ok/models 7/sources 6；e2e 5 步 1259 ms），产物逐字节复制改名
`evidence/release-check.json`（本机证据，不入库；byte-identical=True）；③ **evidence-cockpit
聚合**（docs 编辑前、HEAD 仍为干净 ddec7df 时运行；canonical 源路径逐一取自
M14-91 README/staged-inventory/cockpit-smoke gate_bindings 登记，不猜测；
staging 前 7 个既有生产状态源文件 sha256 与 M14-91 登记值逐一 MATCH）：staged
本切片新 ci-main/release-check + 既有 M14-83/85/87/88 canonical 六门 +
anchor companion——**evaluator pass=8 / missing=3 / blocked=0 / malformed=0
/ tampered=0**，ci-main stale=**current**（内嵌 merge_commit=ddec7df）、
release-check stale=**current**（flag 声明，执行树核验成立）——M14-91 冒烟
所报 `ci-main:stale` + `release-check:stale` 两项 blocker 消失，**blockers
仅剩 `long-soak:not-staged-required`**；`release_ready=false` /
`production_ready=false` / cockpit_ready=false、**exit 1 如实**（long-soak
与 release-approval 缺席之下不可能 ready，不以任何方式强制 exit 0）；staged
9 文件外部复核 **9/9 IDENTICAL**（工具内建断言 + 独立逐字节比较；清单归档
canonical `staged-inventory.txt`（工具产物，不入库），报告归档 canonical `cockpit-report.json`）（工具产物，不入库）。
验证：cockpit 三件套（test_evidence_cockpit + test_release_readiness +
test_release_closure_manifest）**145 passed** in 1.59s；release-check 三件套
（readiness + check_isolated + checklist）**137 passed, 1 warning** in 2.64s；
canonical 六文件 `json.load` 通过；`git diff --check` 干净（docs-only）。
诚实边界：long-soak 24h 审计未发生（M14-79 权威锚最早审计时点
2026-09-22T15:00:01Z 未届满，cockpit 生成于 00:3xZ 早于该时点，不预宣称）；
release-approval human-only 从未发生；production-state 六门为各切片时点快照
呈现不 block（M14-91 §1.1 第 5 条口径，效力判断留 supervisor + 声明通道；
provider-smoke 易失性如 M14-88 记录）；turn-tls optional 未 stage；生产仍
运行 m14-70 镜像（2026-09-19 切换后未变）；M14-89 无 PR 未合入不预判；代码
绑定门只对执行时点树成立、main 再前移即再 stale；零生产触碰（零容器/计划
任务/DB/MinIO/语音/secrets/soak/审批，零部署；唯一网络访问=GitHub 只读
`gh api` + fetch + worktree 从零包安装）。证据
`docs/evidence/m14-92-current-main-code-evidence/README.md`（唯一入库证据
文件），同步更新 CHANGELOG（M14-92 条目）与 ROADMAP（M14-92 状态更新）。

**M14-89 Harmony 认证会话闭环（auth session）**：worktree `m14-89-harmony-auth-session`（基于 main `5ff1e68`，PR #174 merge），单 local commit，不 push。目标：认证会话全链路（登录/401/安全存储恢复/登出）在真实模拟器 + 本机 mock 认证服务器上闭环验证。结果（全部真实执行，原始证据 gitignored .verify/m14-89-harmony-auth-session/）：契约 79/79、android mock pytest 36 passed、全量 tests/harmony_release 通过、compileall/ruff 通过、release 构建 exit 0（unsigned HAP 219684 bytes SHA256 `D1FB2C30…EFC1`）；R12 auth-off exit 0（ok=7/not_run=5）、R13 auth-on exit 0（ok=11/12）、R14d auth-on 新 HAP 复跑 exit 0（total=12 ok=11 failure=0 not_run=1 唯一 auth_off_local/auth_phase_skip，warnings=0，request_failures=0，mutation_performed=true，cleanup_attempted=true；未签名 HAP 直接安装成功，未触发 sign_hap 回退，零签名材料接触）；任务自有 mock（PID 77624）停止并证明 8765 端口释放，模拟器与 net.uniterm.poc 未触碰。**R16-R18 监督者修正后复验**：焦点 34/34、mock 契约 81/81（含 2 个新 token_type 故障）、全量 tests/harmony_release 483 passed + 1 skipped、ruff F,E9,W605 干净、clean/assembleHap exit 0；R17 auth-on 冒烟 exit 0（同 R14d 指标；首跑一次错误文案渲染时序 flake，复跑即过）；修正内容：validate_api_base 改真实 URL 解析（仅精确 loopback、拒 userinfo/query/fragment/path 绕过、永不回显原始 URL）、客户端 token_type=="bearer" 前置校验（先于内存/vault 会话建立）、34 用例焦点测试。诚实边界：未签名 HAP、mock 合成凭据（非生产认证）、production_ready=false，不声明 Harmony 生产就绪。证据 docs/evidence/m14-89-harmony-auth-session/README.md（唯一入库证据文件）。

## 前一任务（M14-91 release-evidence-cockpit 跨切片证据驾驶舱——已随 PR #178 合并 main `ddec7df463d2ae7d751e82a0b4fd319c1439c391`；current-main 代码绑定门证据刷新 + cockpit 聚合由 M14-92 接续）
**M14-91 release-evidence-cockpit 跨切片证据驾驶舱（evidence cockpit）**：worktree
`m14-91-release-evidence-cockpit`，分支 `ops/m14-91-release-evidence-cockpit`，基于 main
`650b02dbf2372afb4617fd6b77b01ecf0f46382f`（PR #177 merge，精确基点），单 local
commit（不 push、不开 PR）。目标：降低发布门证据人工拼装风险——新模块
`services/api/app/ops/evidence_cockpit.py` + CLI 子命令 `evidence-cockpit`
（零 Harmony 文件），把 M14-83/86/87 反复用一次性脚本控制的「跨切片
canonical 门证据聚合 + 组装」固化为确定性、可测试的仓库内工具：① 显式
canonical 输入（`--gate-source GATE=PATH`，未知门/重复声明 fail-closed）；
② 来源登记路径/字节/SHA-256 零改动（symlink 拒绝、JSON 对象 + gate 自
声明错位拒绝）；③ 字节一致一次性 staging（按 evaluator gate→文件名映射，
原子写 + 写后重读断言，目录必须不存在绝不覆盖；`--anchor-companion`
同规则）；④ 复用 `run_release_readiness` 全量门语义（零重复实现）；
⑤ code-bound（ci-main/release-check）vs production-state 分类 + stale
判定（声明来源 = ci-main 内嵌 merge_commit 或 `--gate-declared-head`
旗标，冲突 fail-closed；== current HEAD→current / ≠→stale / 无→
undeclared；stale 一律 blocker、code-bound undeclared 保守 blocker、
production-state undeclared 呈现不 block——效力判断留 supervisor）；
⑥ **永不接受/stage/生成 release-approval**（传入即拒绝）、
`production_ready` 恒 false、`release_ready` 原样透传（approval 恒
missing 故恒 false）。退出码 0/1/2（supervisor rework 三项已并入：① 单次读盘纪律——source 字节恰好读一次，解析/自声明校验/登记/staging 消费同一 bytes（TOCTOU 防护，read_bytes 计数回归证明）；② staging 创建后任何失败（写入/evaluator/报告落盘）移除本次新建目录含 .tmp 残留，清理失败不虚称零产出（注入 IO 失败回归）；③ cockpit_ready 收紧——required 门未 stage 即阻断，release-approval 按策略例外、turn-tls optional 不阻断，报告 required_not_staged 列表 + 摘要三类区分显式呈现）。验证：聚焦测试
`tests/test_evidence_cockpit.py` **23 passed**（pass/missing/blocked/
stale 四态、embedded+flag 双路 stale、冲突拒绝、来源零改动、字节一致
staging、审批拒绝零产出、malformed（非 JSON/错位/staging 已存在/
symlink）、分类口径、CLI 注册/无 --yes）；回归 readiness +
closure-manifest **138 passed**；`ruff check services/api` 全绿；
`git diff --check` 干净。真实 canonical 冒烟 @ current HEAD 650b02d：
聚合 M14-90/87/83/85/88 五切片九文件——**evaluator pass=8/missing=3/
blocked=0/malformed=0/tampered=0**，**ci-main:stale + release-check:
stale 如实报出**（M14-90 证据 @ 7cca73f 对 650b02d stale + long-soak:not-staged-required——此前需
supervisor 人工判断的事实一条命令诚实呈现）→ cockpit_ready=False、
exit 1；staged 9 文件外部 `cmp` 独立复核 9/9 IDENTICAL 且哈希与各切片
README 登记值交叉一致（报告归档 gitignored canonical
`.verify/artifacts/m14-91-release-evidence-cockpit/`）（本机证据，不入库）。诚实边界：
cockpit 是编排/汇总器，不重跑任何门、不连任何生产面；ci-main/
release-check 对 650b02d 的真实重推导仍是独立 evidence-refresh 切片
工作（冒烟所报 stale 即当前真实缺口）；零生产触碰（零容器/DB/MinIO/
语音/secrets/部署/审批）；`production_ready=false` 恒成立，不授权任何
部署。证据 `docs/evidence/m14-91-release-evidence-cockpit/README.md`
（唯一入库证据文件），同步更新 CHANGELOG（M14-91 条目）与 ROADMAP
（M14-91 状态更新）。

## 前一任务（M14-90 current-main 代码绑定门证据刷新——已随 PR #177 合并 main `650b02dbf2372afb4617fd6b77b01ecf0f46382f`；release-evidence-cockpit 由 M14-91 接续）
**M14-90 current-main 代码绑定门证据刷新（code-bound release gates，受控刷新 r2）**：worktree
`m14-90-current-main-code-evidence`，分支 `ops/m14-90-current-main-code-evidence`，基于 main
`7cca73fa5b3ac8ec18846c39870657480ee1f455`（PR #176 merge，精确基点；首笔 r1 曾基于
f2a21a6/PR #175 完成两门刷新，交付审查判定有效但 stale-based——r2 经受控 rebase 前移
到 7cca73f 并全部重新真实执行，不复制任何 r1 产物；r1 canonical 五文件移出 canonical，
归档 gitignored `.verify/artifacts/m14-90-f2a21a6-superseded-audit/`（本机证据，不入库） 供审计），单 local
commit（不 push、不开 PR）。目标：按 M14-86/M14-81 精确契约/流程对新 main 基点只刷新
**代码绑定发布门**（ci-main / release-check）并重新聚合 readiness；绝不手改 gate JSON、
不合成 pass、不搬运旧生产状态证据冒充 current（含已在基点内的 M14-88 provider-smoke
恢复证据——生产状态绑定，不搬运）、不伪称 production readiness（`release_ready=false`/
`production_ready=false` 全程不变）。零生产触碰（零容器/计划任务/DB/MinIO/语音/生产
日志/secrets/soak 历史/审批接触，零部署；唯一网络访问=GitHub 只读 `gh api`（直连）+
r2 fetch origin 经一次性 socks5 代理参数（未改全局配置）+ worktree 从零包安装 uv/npm
（r2 删除重建 .venv/node_modules））。基点增量（f1dfcbb→7cca73f，8 commits/10 文件
+2678/−1）：PR #173 M14-86 证据 + PR #174 M14-84 harmony 冒烟（**真实运行时改动**：
tools/harmony_release/backend_smoke.py +1142、tests/harmony_release +536（归 CI Release
tools job 管辖，不入 api 套件）、apps/harmony AiosApi.ets 4 行）+ PR #175 M14-87
audit-chain 证据 + PR #176 M14-88 provider-smoke 恢复（f2a21a6→7cca73f 增量，4 文件
+276 纯 docs）；services/api 与 apps/web 零改动；代码绑定门证据只对执行时点的树成立，
运行时面有改动更须如实重推导。执行结果（r2 全部新执行，canonical
`.verify/artifacts/m14-90-current-main-code-evidence/`（本机证据，不入库） 5 文件 sha256 锚定，不含任何
r1 文件）：① **ci-main** `gh api`（runs?head_sha=7cca73f… + runs/35642190403/jobs，
raw 响应归档）命中真实 push/main run **35642190403**（该 SHA 唯一 run；created
2026-09-21T19:01:37Z / updated 19:05:45Z，conclusion=success，**5/5 jobs success**——
API/Docker/Release tools/Android/Web），按 `_eval_ci_main` 契约由断言驱动脚本（断言
失败即非零退出不产出；ruff 通过）从 raw 事实程序化派生 `evidence/ci-main.json`（本机证据，不入库）
（1134 bytes；未复用 r1 run 35639993213 或其 raw 文件）；② **release-check** 于
rebase 后树从零重建环境（uv venv CPython 3.12.14 + npm ci 411 packages，node
v22.23.2）新工作区 r2 跑 `app.ops.cli release-check-isolated` full（一次性 SQLite +
127.0.0.1 临时 API + 环境剥离，零生产面）——**all_green=true 10/10 pass**
（generated_at 2026-09-21T19:19:47Z；pytest **4024 passed/33 skipped** in 243.25s，
与 M14-86/r1 完全一致——services/api 零改动的预期对账；migration
current==head==0027_audit_chain；backup tables:30；voice local 17324 bytes；license
api 15/web ok/models 7/sources 6；e2e 5 步 1198 ms），产物逐字节复制改名（程序化
比对 byte-identical=True，2491 bytes）；③ **release-readiness** 聚合 M14-90
canonical 证据目录（只放两个真实重推导的代码绑定门）——**pass=2（ci-main/
release-check）/ missing=9**（required 八项：preflight/backup-restore/
audit-chain-anchor/legacy-papers/draft-ownership/long-soak/provider-smoke/
release-approval；optional turn-tls），malformed=0/tampered=0，manifest 内嵌 sha256
与实际文件哈希程序化交叉核验一致，**`release_ready=false`、exit_code=1 如实**。
验证：聚焦契约三件套 **137 passed, 1 warning**（4.33s，
release_readiness/release_check_isolated/release_checklist）；canonical 五 JSON
解析/契约消费通过、release-check 与 r2 隔离产物逐字节一致、manifest 与落盘产物
逐字节一致；`git diff --check` 干净（docs-only，无 Python 改动）。诚实边界：八个
生产状态门 + long-soak + release-approval 全部如实 missing（各门最新真实记录见
M14-83（@ 5829ad9，provider-smoke blocked 如实）、M14-85（@ f47a1e4，
backup-restore verified）、M14-87（audit-chain-anchor 门闭合）与 **M14-88
（provider-smoke 三件套恢复，已在基点 7cca73f 内；恢复依赖易失性宿主
sing-box/ollama 进程，发布窗口前需真实重推导）** 各自 canonical，不搬运冒充
current）；M14-79 权威 soak 锚最早审计时点 2026-09-22T15:00:01Z 未届满、24h 审计
未发生，long-soak 不预宣称；release-approval 人工审批从未发生；生产仍运行 m14-70
镜像，不授权任何部署；**M14-89 及更晚无 PR、未合入 main，本切片不声称不预判其
结果**。证据 `docs/evidence/m14-90-current-main-code-evidence/README.md`（唯一入库
证据文件），同步更新 CHANGELOG（M14-90 条目）与 ROADMAP（M14-90 状态更新）。

## 前一任务（M14-88 本地 provider-smoke 三件套恢复——已随 PR #176 合并 main `7cca73fa5b3ac8ec18846c39870657480ee1f455`；current-main 代码绑定门证据刷新由 M14-90 接续）
**M14-88 本地 provider-smoke 三件套恢复（provider-smoke recovery）**：worktree
`m14-88-provider-smoke-recovery`，分支 `ops/m14-88-provider-smoke-recovery`，基于 main
`f2a21a6266ffde71d21303dbf357eae324394563`（PR #175 merge，精确基点；初始基点 `5ff1e68`/PR #174，独立验收后经受控 rebase 前移到 current main（仅解决三台账 docs 冲突，零代码变更、canonical raw 证据零改动）），单 local
commit（不 push、不开 PR）。目标：恢复 M14-83 记录为 blocked 的本地
provider-smoke 三件套（search / local-voice / llm）并产出可审计的当前证据——
先诊断、最小修复、再真实重跑，绝不虚构通过、绝不复用旧证据。**诊断结论（全部
本机实证）**：① **search**——生产容器 `aios-m14-03-production-rehearsal-searxng-1`
healthy 但 `/search?q=OpenAI&format=json` HTTP 200 `results=0`、全部上游引擎
`HTTP connection error`；容器 env 里 `AIOS_SEARXNG_HTTP(S)_PROXY` 机制
（M14-66）**部署时已正确注入**（`host.docker.internal:7892`），根因是**宿主
sing-box 代理进程未运行**（7892 无监听；vpn-manager `on` 回退的 xray 节点已
失效，实测 HTTP 000）——直接启动本机 sing-box 1.13.21 后同端点 **results=28**
（google 200/bing 302 经代理实测），**零容器 stop/restart/rebuild/delete、零
env 修改**；② **llm**——WSL Ubuntu 从未安装 Ollama（`command not found` +
systemd not-found，干扰项），实际安装是 **Windows 原生** 0.33.2
（`G:\AI_MIGRATED\...\Ollama\ollama.exe`，`OLLAMA_MODELS=G:\AI_MIGRATED\D\Ollama\.ollama`，
qwen3.5:9b 在场）但无进程——后台启动 `ollama serve`（11434 监听确认）后运行
`infra/provision_ollama_model.ps1` **RESULT: PASS**（幂等：别名
`aios-qwen3.5-9b-4096` 已存在且 num_ctx=4096/base 一致）；③ **local-voice**——
FunASR 8010 / CosyVoice 8011 本就在场（health 200），零触碰只冒烟。**真实重跑
（仓库工具链，2026-09-21T18:40–18:41Z 执行窗口）**：`provider-smoke-export`
search/local-voice/llm 三步全 **pass**（results=5；ASR 真实转写 42 bytes +
TTS RIFF WAV 226,604 bytes；llm 补全 12 chars + rubric judge
`achieved=[True, True] confidence=1.0`），`provider-smoke-aggregate
--voice-mode local` **voice/search/llm 全 pass**（provider-smoke.json，schema
provider-smoke-evidence-v1，工具程序化生成零手改）。证据：canonical
gitignored `.verify/artifacts/m14-88-provider-smoke-recovery/`（本机证据，不入库） 12 文件
sha256/bytes 锚定，入库证据
`docs/evidence/m14-88-provider-smoke-recovery/README.md`（唯一入库证据文件）。
验证：聚焦契约六件套 **235 passed**（provider_smoke_evidence/release_readiness/
searxng_local_provider/smoke_search_script/smoke_voice_local_script/
provision_ollama_model_script）、ruff 通过、`git diff --check` 干净。诚实边界：
宿主 sing-box 为易失性用户进程（停止则 search 再断，容器/仓库机制无缺陷）；
`ollama serve` 未注册为服务（重启后需再启动，恢复手册在证据 README §7）；
provider-smoke.json 仅覆盖 local 拓扑，release-readiness 聚合未重跑（任务
范围外）；前一任务 M14-87 已随 PR #175 合并 main `f2a21a6266ffde71d21303dbf357eae324394563`（本分支经受控 rebase 并入树内，其内容完整保留）；零生产容器
生命周期变更、零 secret 读取（`infra/env.production-recovery*` 从未打开）。
同步更新 CHANGELOG（M14-88 条目）与 ROADMAP（M14-88 状态更新）。


## 前一任务（M14-87 audit-chain-anchor current gate 闭合——已随 PR #175 合并 main `f2a21a6266ffde71d21303dbf357eae324394563`（本分支经受控 rebase 并入树内）；本地 provider-smoke 三件套恢复由 M14-88 接续）

**M14-87 audit-chain-anchor current gate 闭合（audit-chain/WORM/离线副本核验刷新）**：worktree
`m14-87-audit-chain-current-gate`，分支 `ops/m14-87-audit-chain-current-gate`，真实执行/代码基点 = main `ddcaa229d308a8e5a46e46dae3a9d7a10ac6640e`（PR #173 merge）；该提交后分支已 rebase 到 current main `5ff1e685c52f3111efa3d508b17ca16558e72171`（PR #174 merge，M14-84 harmony 切片合入后）——rebase 仅解决三台账与 M14-84 的 docs 冲突（倒序排序与前一任务结构），零代码变更、零生产/WORM/离线核验重跑、canonical raw 证据零改动，单 local
commit（不 push、不开 PR）。目标：按 M14-83 §6.2/§7.5 遗留计划，用仓库既有
工具对 current main 诚实闭合 **audit-chain-anchor 发布门**（链/锚/WORM 三块
证据），并由断言驱动的可审计脚本从真实报告逐键程序化组装门证据；绝不手改
gate JSON、不合成 pass、不搬运 m14-75 旧证据冒充 current、不伪称 production
readiness。零生产突变：零容器启停/重建/删除/部署（七容器 StartedAt
2026-09-21T04:29:17–22Z 全程未动）、零计划任务、零语音/WSL/代理进程触碰；
生产 DB 只读、**MinIO 只读**（version 定向 head/get 零 put——锚定 head 无
前进，既有 WORM 归档即 current）、零锚文件写入（verify-only）、**未读取
`infra/env.production-recovery`（本机证据，不入库） 或任何 secret**（WORM 凭据取 compose 公开
默认经环境变量注入，值不回显）。执行结果（全部真实，canonical
`.verify/artifacts/m14-87-audit-chain-current-gate/`（本机证据，不入库） 13 文件 sha256 锚定）：
① **audit-chain-verify**（生产 DB 只读）——`valid=true/entries=0/
audit_rows=0/problems=[]`（空链，与 m14-75/M14-83/M14-85 一致）；②
**audit-chain-anchor --verify-only**（canonical 锚文件
`.verify/artifacts/m14-42-audit-chain-anchor/audit-anchor.jsonl`，354 bytes
sha256 `d2bfd877…73aa4e`）——`status=up-to-date`、`written=false`（首次缺
DATABASE_URL 被 fail-closed 拒绝后补 env 通过，如实记录）；③ **M14-43
WORM 在线核验**（worktree current-main 代码 + 既有 archive 成功报告
（2026-09-17，sidecar sha256 `66703e41…` 匹配）绑定，凭据经
`AIOS_AUDIT_ARCHIVE_*` 环境变量注入）——`worm_verified=true`：对象按
version `dc704b8d…` 定向 head/get 逐字节 SHA-256=锚文件、COMPLIANCE 至
2036-09-17T19:10:00Z、content-type/size 精确一致（新报告
2026-09-21T18:15:03Z，三件套归档 canonical raw/）；④ **M14-49 离线副本
核验**（G: 独立物理盘 `worm-root-v1`，与既有 manifest 确定性绑定的
2026-09-17 verify 报告字节，sha256 `ff2494a8…` 与 manifest 记录一致复核）
——`offline_verified=true`、existing `state=matching` 三文件逐字节一致
（新报告 2026-09-21T18:15:50Z；换任何其他报告会被 manifest 复算
fail-closed 拒绝——工具防跨参数设计；G: 零写入）；⑤ **门证据程序化组装**
——归档脚本 `assemble_audit_chain_anchor_gate.py`（工具产物，不入库） 从四份真实报告逐键提取
（14 组成功断言 + 三方跨报告一致性断言，任一失败即非零退出不产出）产出
`evidence/audit-chain-anchor.json`（本机证据，不入库；1418 bytes，m14-75 同形，worm 块
online/offline verified_at 为本次真实核验时点）+ 伴生锚文件副本
（companion）；⑥ **release-readiness** 聚合 M14-87 canonical 证据目录——
**audit-chain-anchor 门 pass**（链 valid + 锚定 up-to-date + WORM 已归档 +
锚文件副本 1 锚点校验自洽），**pass=1 / required missing=9 / optional
missing=1**，malformed=0/tampered=0，**`release_ready=false`、exit_code=1
如实保留**。验证：聚焦契约测试 **410 passed, 3 skipped**（13.33s：
release_readiness/audit_chain/audit_chain_anchor/audit_anchor_archive/
audit_worm_offline_copy）；canonical JSON 解析/契约消费通过、两份新 verify
报告 sidecar 逐一匹配复核；组装器 ruff 零告警（tracked Python 零改动）；
`git diff --check` 干净（docs-only）。诚实边界：门证据是核验时点快照（head
前进后需重新锚定+归档+重跑本流程）；空链下零归档为合法形态；离线副本绑定
2026-09-17 报告字节（重绑新报告需获准窗口重跑 M14-49 copy）；其余九门如实
missing（最新真实记录见 M14-83/M14-85/M14-86 canonical，对 ddcaa22 stale
如实不搬运）；provider-smoke 恢复（SearXNG 出站 + Ollama）/long-soak 届满
审计（2026-09-22T15:00:01Z 后）/release-approval 人工审批为发布前剩余
动作；生产仍运行 m14-70 镜像，`release_ready=false`/`production_ready=false`
不变，不授权任何部署。证据
`docs/evidence/m14-87-audit-chain-current-gate/README.md`（唯一入库证据
文件），同步更新 CHANGELOG（M14-87 条目）与 ROADMAP（M14-87 状态更新）；rebase 时同步将 M14-84 调整为前一任务。


## 前一任务（M14-84 Harmony 模拟器真实 API 后端冒烟——已随 PR #174 合并 main `5ff1e685c52f3111efa3d508b17ca16558e72171`；audit-chain-anchor current gate 闭合由 M14-87 接续）

**M14-84 Harmony 模拟器真实 API 后端冒烟（emulator real-API smoke）**：worktree
`m14-84-harmony-real-api-smoke`，分支 `harmony/m14-84-emulator-real-api-smoke`，基于 main
`ddcaa229d308a8e5a46e46dae3a9d7a10ac6640e`（PR #173 merge，精确基点），单 local
commit（不 push、不开 PR）。目标：新增设备驱动后端冒烟工具
`tools/harmony_release/backend_smoke.py`，在本地模拟器上对本机 loopback 开发后端
（`http://127.0.0.1:8000/`，宿主 uvicorn 开发面，非生产容器栈）做真实端到端
验证（安装 → 设置页输入 API 地址 → 冷重启回 Home → 断言真实 API 渲染 → 清理
卸载），并以全 fake 注入单测锁定契约。**明确边界：未签名 HAP、仅本地模拟器、
仅本机开发后端——不声明 Harmony 生产就绪、不构成发布/部署授权；零生产容器/
DB/MinIO/语音/secret 接触。**执行结果（全部真实，原始证据 gitignored
`.verify/m14-84-harmony-real-api-smoke/`（本机证据，不入库） sha256 锚定，入库证据
`docs/evidence/m14-84-harmony-real-api-smoke/README.md`）：confirm 于
`127.0.0.1:5555` **`status=ok exit=0`，7 步全部 ok**（host_preflight/install/
start/settings_ui/home_view/background/uninstall；cleanup ok，bundle 已卸载）；
Home 断言 **`"0.1.0": 1`、`"请求失败 (HTTP 401)": 3`**（真实后端诚实答案：
`/api/v1/version` 渲染 0.1.0，auth-gated 端点未认证态如实 401）；冒烟真实抓出
并修复 `AiosApi.ets getJson` 双斜杠 URL 拼接缺陷（`//health`→FastAPI 404，首次
confirm home_assertion_missed 如实失败，重建 HAP 后全绿——断言非恒真）；已知
失败模式（IME 遮挡底部 tab bar → home_view 采用冷重启 aa force-stop + start）
记入工具注释与单测。验证：聚焦 `test_backend_smoke.py` **22 passed**（2026-09-22
复跑）；全量 `tests/harmony_release` **449 passed, 1 skipped**、ruff F,E9,W605
通过、`git diff --check` 干净（全量为 2026-09-21 执行窗口记录，验收轮未重跑，
如实）。诚实边界：未签名（signedness_verified=false）、真机模式未验证、401 为
预期未认证态。同步更新 CHANGELOG（M14-84 条目）与 ROADMAP（M14-84 状态更新）。

## 前一任务（M14-86 current-main 代码绑定门证据刷新——已随 PR #173 合并 main `ddcaa229d308a8e5a46e46dae3a9d7a10ac6640e`；Harmony 模拟器真实 API 冒烟由 M14-84 接续，audit-chain-anchor 门闭合由 M14-87 接续）
**M14-86 current-main 代码绑定门证据刷新（code-bound release gates）**：worktree
`m14-86-current-main-code-evidence`，分支 `ops/m14-86-current-main-code-evidence`，基于 main
`f1dfcbbbb2a64746aebd89d10ce38d4c65539e82`（PR #172 merge，精确基点），单 local
commit（不 push、不开 PR）。目标：按 M14-81 精确契约/流程对新 main 基点只刷新
**代码绑定门**（ci-main / release-check）并重新聚合 readiness；绝不手改 gate
JSON、不搬运旧生产状态证据冒充 current、不伪称 production readiness。零生产
触碰（零容器/计划任务/DB/MinIO/语音/生产日志/secrets/soak 历史/审批接触，
零部署；唯一网络访问=GitHub 只读 `gh api`（直连）+ worktree 从零包安装
uv/npm）。基点增量（e1f128b→f1dfcbb，7 commits/7 文件 +1127/−0）全部为
docs（台账+四份 evidence README），运行时服务面零改动——但代码绑定门证据
只对执行时点的树成立，docs-only 增量同样如实重推导。执行结果（全部真实，
canonical `.verify/artifacts/m14-86-current-main-code-evidence/`（本机证据，不入库） 5 文件
sha256 锚定）：① **ci-main**——`gh api`（runs?head_sha=f1dfcbb… +
runs/35632399209/jobs，raw 响应归档）命中真实 push/main run **35632399209**
（created 2026-09-21T17:30:05Z，conclusion=success，**5/5 jobs success**——
API/Docker/Release tools/Android/Web），按 `_eval_ci_main` 契约由断言脚本
（断言失败即非零退出、不产出证据）从 raw 事实程序化派生 ci-main.json
（904 bytes）；② **release-check**——f1dfcbb worktree 从零环境（uv venv
CPython 3.12.14 + uv pip 双 requirements + npm ci 411 packages）跑
`app.ops.cli release-check-isolated` full（一次性 SQLite + 127.0.0.1 临时
API + 环境剥离，零生产面）——**all_green=true 10/10 pass**（generated_at
2026-09-21T17:45:54Z；pytest **4024 passed/33 skipped** in 239.41s，与
M14-81 @ e1f128b 完全一致——纯 docs 增量零测试变更的预期对账；migration
current==head==0027_audit_chain；backup tables:30；voice local 17324
bytes；license api 15/web ok/models 7/sources 6；e2e 5 步 1390 ms），产物
逐字节复制改名（程序化比对 byte-identical=True，2491 bytes）；③
**release-readiness** 聚合 M14-86 canonical 证据目录（只放两个真实重推导
的代码绑定门）——**pass=2（ci-main/release-check）/ missing=9**（required
八项：preflight/backup-restore/audit-chain-anchor/legacy-papers/
draft-ownership/long-soak/provider-smoke/release-approval；optional
turn-tls），malformed=0/tampered=0，manifest 内嵌 sha256 与实际文件哈希
程序化交叉核验一致，**`release_ready=false`、exit_code=1 如实保留**。
验证：聚焦契约三件套 **137 passed, 1 warning**（2.63s，
release_readiness/release_check_isolated/release_checklist）；canonical
五 JSON 解析/契约消费通过、release-check 与隔离产物逐字节一致；
`git diff --check` 干净（docs-only，零 Python 改动）。诚实边界：八个生产
状态门 + long-soak + release-approval 全部如实 missing（各门最新真实记录
见 M14-83（@ 5829ad9，provider-smoke blocked 如实——search/llm 失败无
恢复记录）与 M14-85（@ f47a1e4，backup-restore verified=true）各自
canonical，不搬运冒充 current）；M14-79 权威 soak 锚最早审计时点
2026-09-22T15:00:01Z 未届满、24h 审计未发生，long-soak 不预宣称；
生产仍运行 m14-70 镜像，`release_ready=false`/`production_ready=false`
不变，不授权任何部署。证据
`docs/evidence/m14-86-current-main-code-evidence/README.md`（唯一入库证据
文件），同步更新 CHANGELOG（M14-86 条目）与 ROADMAP（M14-86 状态更新）。


## 前一任务（M14-85 current-main backup-restore 发布门演练——已随 PR #172 合并 main `f1dfcbb`；代码绑定门证据刷新由 M14-86 接续）
**M14-85 current-main backup-restore 发布门演练（backup-restore drill）**：worktree
`m14-85-backup-restore-drill`，分支 `ops/m14-85-backup-restore-drill`，基于 main
`f47a1e460db4a6aa06a815488300a2a4af200444`（PR #171 merge，精确基点），单 local
commit（不 push、不开 PR）。目标：按 M14-83 证据 README §7 精确安全计划，用仓库既有
工具（M6-06 backup/restore CLI + M11-04 backup-restore-evidence + M10-11
release-readiness）完成真实生产备份 → 一次性隔离恢复演练 → backup-restore 门证据
导出；只动这一个门，不手工拼装 gate JSON、不伪称 production readiness。生产边界全程
遵守：生产 DB（ai_learning_os）只读（备份反射 SELECT；audit-chain-verify 演练前后
byte-identical=零写入佐证）；恢复只落一次性隔离库 `ai_learning_os_drill_m14_85`
（test_gate 白名单前缀变体；恢复前三重隔离验证=URL 白名单纯解析零连接 +
current_database() 回连 + 空库断言；guarded DROP 用后即删，pg_database 复原为演练前
精确集合）；对象备份纯读（list_keys/get，恢复侧零 S3 参数零 put）；配置备份只取公开
文件（compose + env.example——真实 secret 文件 env.production-recovery 零接触，
S3 凭据从 compose 程序化提取经 env 注入零回显）；零容器启停/重建（演练前后 docker
ps + StartedAt 七容器 ID/镜像/启动时刻逐项相同）；绝不覆盖 m14-75 既有备份（新目录
artifacts/m14-85-backup，预检确认不存在）。执行结果（全部真实，canonical
`.verify/artifacts/m14-85-backup-restore/`（本机证据，不入库） 2 文件 sha256 锚定）：① 三件套备份
exit 0——30 表/总行数 **32**（与 m14-75 演练回灌行数一致，生产数据未变）/对象 1 件
（同款唯一对象）/公开配置 2 件，manifest sha256 `3678f9d5…59459e4b4c`；② 恢复演练
——首次对未迁移空目标 plain restore 被 **fail-closed 拒绝**（BackupIntegrityError
目标库缺表；缺表检查先于任何写入、目标复核零触碰，如实记录）；按契约正确顺序
alembic upgrade head（0027_audit_chain，显式 DATABASE_URL=<隔离 URL>）→ restore
exit 0 回灌 32 行；逐表 COUNT 对账 **30/30 表与 manifest 全等、零 mismatch**；
③ `backup-restore-evidence` exit 0——**verified=true、inserted_rows=32**，
manifest_sha256 与备份 manifest.json 字节哈希绑定复核一致；④ release-readiness 聚合
M14-85 canonical 目录——**pass=1（backup-restore）+ required missing=9 + optional
missing=1**（其余门属独立切片 scope，不搬运 M14-83/M14-81 旧 canonical 冒充
current），malformed=0/tampered=0，**`release_ready=false`、exit 1 如实保留**。验证：
聚焦契约测试 **108 passed, 3 skipped**（backup_drill/backup_restore_evidence/
release_readiness 三件套；3 skip=真实 PG 门控项未设 env 按设计跳过，真实 PG 全链路
已由本切片在隔离库真跑）；canonical 两 JSON 解析 + gate/证据交叉断言通过；
`git diff --check` 干净（docs-only 零代码改动）。诚实边界：证据只覆盖演练时点备份
（非持续可恢复）；恢复演练只回灌 DB（对象/配置完整性由 verify_manifest 哈希覆盖，
端到端对象回传未演练）；生产 PG 存在历史遗留隔离库（drill/drill_m14_75，未触碰，
清理由 supervisor 决策）；备份三件套在 worktree gitignored 目录（长期归档需运维
决策）；生产仍运行 m14-70 镜像，不授权任何部署。证据
`docs/evidence/m14-85-backup-restore/README.md`（唯一入库证据文件），同步更新
CHANGELOG（M14-85 条目）与 ROADMAP（M14-85 状态更新）。


## 前一任务（M14-83 current-main 生产只读证据刷新——已随 PR #171 合并 main `f47a1e4`；backup-restore 门演练由 M14-85 按其 README §7 计划接续执行）
**M14-83 current-main 生产只读证据刷新（production read-only evidence）**：worktree
`m14-83-production-evidence-refresh`，分支 `ops/m14-83-production-evidence-refresh`，基于
main `5829ad9c7dbdfbcf0fc71728dbc2ecec2012135d`（PR #170 merge，精确基点），单 local
commit（不 push、不开 PR）。只刷新可在不改变生产状态前提下真实重推导的生产状态门：
① `production-preflight --phase post-migration` **5/5 pass、0 pending/fail**；② 治理两门
**pending_count=0**（pass）；③ audit-chain valid + anchor verify-only up-to-date（零写入）；
④ provider 冒烟如实三态——local-voice pass / search fail（SearXNG 上游出站断开）/ llm
fail（Ollama inactive 未代启）→ provider-smoke 门 blocked；⑤ release-readiness 聚合
**pass=3 + blocked=1 + required missing=6**，`release_ready=false`、exit 1 如实保留
（canonical `.verify/artifacts/m14-83-production-read-only-evidence/`（本机证据，不入库） 17 文件 sha256
锚定）。零生产突变、零 secrets 接触（compose 公开连接串 + 127.0.0.1:5433 loopback，
未打开 env.production-recovery）。聚焦契约测试 461 passed, 4 skipped。README §7 留下
backup-restore 演练独立窗口精确安全计划——由 M14-85 接续执行。证据
`docs/evidence/m14-83-production-read-only-evidence/README.md`（唯一入库证据文件）。


## 前一任务（M14-82 Harmony current-main 模拟器未签名发布链验证——已随 PR #170 合并 main `5829ad9`；current-main 生产只读证据刷新由 M14-83 接续）
**M14-82 Harmony current-main 模拟器未签名发布链验证（verify-only 文档切片）**：worktree
`m14-82-harmony-current-main-smoke`，分支 `harmony/m14-82-current-main-smoke`，基于 main
`e1f128be80fee736d5326272bcecebc1c729f0fb`（PR #168 merge），单 local commit（不 push、
不开 PR）。目标：在 PR #167（M14-80 sign_hap claimed-signed fail-closed 收口）与 PR #168
（M14-79 soak 恢复门）合并后，真实重跑模拟器面未签名发布链，刷新 current-main 证据；
不声明生产就绪、不接触 AGC/签名材料、不修改发布链工具（verify-only）。链路结果（全部
真实执行，原始证据 gitignored `.verify/m14-82-harmony-current-main-smoke/`（本机证据，不入库） 16 文件
SHA256SUMS 锚定）：① 模拟器：两 loopback 目标中选定 `127.0.0.1:5555`
（`const.product.name=emulator`、API 24；boot 佐证 `bootevent.boot.completed=true` +
foundation/appspawn 进程运行；`127.0.0.1:15566` 为 Kaihong BotBook VM，不在范围）；
② preflight `--expect-unsigned` exit 0 / `status=blocked_by_external_materials`
（signing_configs_count=0、三材料 env 未设置；`--require-materials` 变体 exit 2）——诚实
未签名边界保持；③ release_build clean/assemble 双 exit 0，unsigned HAP 188,984 bytes /
SHA-256 `584E5D47…B341`（与 M14-76 大小相同、内容哈希不同——HAP zip 归档时间戳已知非
确定性，不声称字节级一致）；④ device_smoke 先 plan-only（5 mutation step 全 not_run）→
`--confirm-mutation` 真实冒烟 **6/6 命令过**（install / aa start / dumpLayout / file recv /
force-stop / uninstall），cleanup+卸载成功，layout 53,798 bytes 落盘；⑤ device_preflight
plan-only exit 0（loopback 目标在 check 模式被拒绝语义保持；未跑 true-device 模式）；
⑥ pytest `tests/harmony_release` **427 passed, 1 skipped**（与 M14-80 持平）+ mock contract
**54/54 passed**（installed UI 网络降级契约）。诚实边界：**未签名 / 无 AGC / 无已签名
HAP / 不声明生产就绪**；布局漂移如实记录（82 原始节点 vs M14-76 76 attr 节点——模拟器
采样时点动态内容差异，两口径均真实）；模拟器 UI 网络降级态为预期（无后端）；本切片零
生产触碰、零发布链工具改动。证据
`docs/evidence/m14-82-harmony-current-main-smoke/README.md`（唯一入库证据文件），同步
更新 CHANGELOG（M14-82 条目）与 ROADMAP（M14-82 状态更新）。


## 前一任务（M14-81 current-main release 证据刷新——已随 PR #169 合并 main `116382a`；Harmony current-main 模拟器未签名发布链验证由 M14-82 接续）
**M14-81 current-main release 证据刷新（实现/文档切片）**：分支
`ops/m14-81-current-main-release-evidence`（独立 worktree，基于 main
`e1f128be80fee736d5326272bcecebc1c729f0fb`（PR #168 merge，精确基点）），
单 local commit（不 push、不建 PR）。目标：沿用 M14-78 模式对新 main 基点
只刷新**代码绑定门**（ci-main / release-check）并重新聚合 readiness，绝不
手改 gate JSON、不搬运旧生产状态证据冒充 current、绝不伪称 production
readiness；全程零生产触碰（零容器/调度任务/DB/MinIO/语音引擎/生产日志/
secrets/soak 历史/发布审批接触，零部署；唯一网络访问 = GitHub 只读
`gh api`（本机直连）+ worktree 从零包安装）。基点增量（b7db88c→e1f128b，
10 commits/20 文件 +4474/−51）：PR #165 M14-78 证据 + PR #166 M14-79
harmony gate-drift + PR #167 M14-80 sign-claim 加固 + PR #168 M14-79 soak
恢复门——运行时服务面（services/api/app、apps/web）零改动，但代码绑定门
证据只对执行时点的树成立，故如实重推导。刷新交付（全部真实执行，命令与
哈希见证据 README）：① **ci-main** `gh api` 命中真实 push/main run
**35589879598** @ e1f128b（2026-09-21T10:39:12Z，conclusion=success，
**5/5 jobs**；raw 响应归档且断言由脚本复核 raw 数据），按 `_eval_ci_main`
契约新写；② **release-check** e1f128b worktree 从零环境（uv venv 3.12 +
npm ci）跑 `release-check-isolated`（一次性 SQLite + 127.0.0.1 临时 API +
敏感环境剥离）——**all_green 10/10**（pytest **4024 passed**/33 skipped
in 228.85s，较 M14-78 的 3939 +85 恰为 M14-79 ops 面新契约测试对账；
migration head==0027_audit_chain；backup/voice/license/e2e 全过），逐字节
复制改名（sha256 复核一致）；③ **release-readiness** 聚合 M14-81 canonical
证据目录（只放两个真实重推导的代码绑定门）——**pass=2 / missing=9**
（required 八项含 long-soak/release-approval，optional turn-tls），
malformed=0/tampered=0，**release_ready=false、exit_code=1 如实**。验证：
聚焦契约三件套 **137 passed**；canonical 五 JSON 解析/契约消费通过、
release-check 与隔离产物逐字节一致；`git diff --check` 干净（docs-only，
无 Python 改动）。诚实边界：生产仍运行 m14-70 镜像；supervisor 已运行
`soak_window_gate --anchor` 完成**正式锚定**（权威锚点
2026-09-21T15:00:01Z、最早审计时点 2026-09-22T15:00:01Z、尾部 8 干净
样本/tail_max_gap 15.0；锚定记录已存在即阻止重锚、后续样本不移动锚点
——14:45:01Z 仅为锚定前检查显示值）——修复后干净尾部与 M14-79 预期
恢复方向一致、非独立因果证明；**锚定 ≠ long-soak 通过、不授权
readiness**，24h 审计未发生故 long-soak 门仍如实 missing；history 超时
上调与 M14-80 harmony 面尚无独立验收记录；
八个生产状态门 + long-soak + release-approval
全部如实 missing；`release_ready=false` / `production_ready=false` 不变，
不授权任何部署。证据 `docs/evidence/m14-81-current-main-release-evidence/README.md`
（唯一入库证据文件，canonical 5 文件 SHA-256+bytes 锚定于 gitignored
`.verify/artifacts/m14-81-current-main-release-evidence/`）（本机证据，不入库）。

## 前一任务（M14-78 current-main release 证据刷新——已随 PR #165 合并 main `376c4ee`（其后 main 经 PR #166/#167/#168 前移至 `e1f128b`）；current-main 证据刷新由 M14-81 接续）
**M14-78 current-main release 证据刷新（实现/文档切片）**：分支
`ops/m14-78-release-evidence-refresh`（独立 worktree，基于 main
`b7db88c3401a6f0ce821a9777fb8b815bd4cf837`（PR #164 merge，精确基点）），
单 local commit（不 push、不建 PR）。目标：对 m14-75 生产收口证据做逐文件
staleness 审计，并只用仓库既有工具/契约刷新**当前可真实推导**的证据，绝不
手改 gate JSON、绝不合成结果、绝不伪称 production readiness；全程零生产
触碰（零容器/调度任务/wsl.exe/语音进程/secrets/soak 历史/发布审批接触，
零部署；唯一网络访问是经代理的 GitHub Actions 只读 `gh api`）。
审计结论（14 文件，SHA-256 与收口 manifest 内嵌哈希互证无篡改）：
**代码绑定门 2 项 stale**（ci-main 锚 `2a0e911`/run 35545589956；
release-check 为 2a0e911 时代树 2026-09-20T23:53:59Z 隔离运行——main 已
前移 5 commits（PR #163 纯文档 + PR #164 watchdog 工具/测试，运行面零
改动））；**生产状态绑定门 11 项 blocked**（preflight/backup-restore/
audit-chain×3/legacy-papers/draft-ownership/provider-smoke×4——快照仍是
生产（m14-70 切换后未再变更）各维度最新真实记录，但重推导需生产/DB/语音
访问，按本切片约束如实 blocked 不搬运冒充）；聚合 manifest 1 项保留为收口
存档。刷新交付（全部真实执行，命令与哈希见证据 README）：① **ci-main**
`gh api` 命中真实 push/main run **35548392898** @ b7db88c
（2026-09-21T00:39:37Z，conclusion=success，**5/5 jobs**；raw 响应归档），
按 `_eval_ci_main` 契约新写；② **release-check** b7db88c worktree 从零
环境跑 `release-check-isolated`（一次性 SQLite + 回环临时 API + 敏感环境
剥离）——**all_green 10/10**（pytest **3939 passed**/33 skipped；migration
head==0027_audit_chain；backup/voice/license/e2e 全过），逐字节复制改名
（sha256 复核一致）；③ **release-readiness** 聚合——**pass=2 / missing=9**
（required 八项含 long-soak/release-approval，optional turn-tls），
malformed=0/tampered=0，**release_ready=false、exit_code=1 如实**。验证：
聚焦契约三件套 **137 passed**（release_readiness/release_check_isolated/
release_checklist）；`git diff --check` 干净。诚实边界：long-soak 仍无真实
24h 干净窗口（sidecar 看护注册未发生，需新窗口起算）；release-approval
从未发生且本切片不触碰；六类生产状态门待下次生产切换窗口统一重执行；
`release_ready=false` / `production_ready=false` 不变，不授权任何部署。
证据 `docs/evidence/m14-78-release-evidence-refresh/README.md`（唯一入库
证据文件，canonical 5 文件 SHA-256+bytes 锚定于 gitignored
`.verify/artifacts/m14-78-release-evidence-refresh/`）（本机证据，不入库）。

## 前一任务（M14-77 语音健康 sidecar 看护计划任务 readiness——已随 PR #164 合并 main `b7db88c`；current-main release 证据刷新由 M14-78 接续）

**M14-77 语音健康 sidecar 看护计划任务 readiness（韧性修复开发切片）**：分支
`ops/m14-77-voice-sidecar-resilience`（独立 worktree，基于 main@2a0e911
（PR #162 merge）），单次本地提交 `ops: add voice sidecar watchdog task
readiness`（不推送）。触发事实（2026-09-21 生产）：FunASR/CosyVoice 引擎
均 managed-running、health 200，但 voice_health_sidecar PID 6660 于 01:00
后静默退出——15 分钟监控管道（M14-27 起 monitor 固定 argv
`--voice-health-source sidecar`，manifest 仅静态校验不核验进程存活）因
sidecar 端点不可达连续约 7 小时 monitor exit 2，history/insights 连锁
skipped，long-soak 被污染。根因缺陷＝**死亡后无自恢复**：sidecar 是生产
拓扑中唯一「spawn 一次、无看护」的未托管组件（引擎属托管生命周期可恢
复），控制器 `start` 幂等自愈早已存在（stale manifest → 清理 → 全新启
动，113 项测试覆盖）但生产中无任何周期性调用者，唯一触发是人工（PID
漂移 701→6660 旁证历史已发生死亡-重启循环；01:00 直接诱因离线不可定证
——H1 WSL VM/中继回收最可能、H2 OOM、H3 信号三假设如实列举，均收敛
同一修复）。交付（全部**加法式**，零改动 production_monitor /
monitoring_pipeline / voice_health_sidecar{,_control}.py / 既有 VBS 与
任务契约；零生产触碰——零注册、零 wsl.exe、零引擎/sidecar 启停）：
① `tools/voice/voice_sidecar_watchdog_task.py`（M14-14
monitoring_pipeline_task 同款纪律：GatedSchtasks 四形态结构性白名单
（`/Run`//`/Change`//`/End`/带 `/F` create 一律执行前拒绝）、
install/uninstall 精确确认短语 `EXECUTE VOICE SIDECAR WATCHDOG
SCHEDULER CHANGE`（与 M14-14 隔离）、绝不覆盖同名（前置 query + 二次列
表复核）、归属判定 fail-closed（URI 两形态 + Description 持久标记 + 全
字段精确 + 归一化省略默认值条件认可）、/XML 字节形态严格四形态解码、
DOCTYPE/ENTITY 解析前拒绝、generate UTF-16 with BOM + 回读复核）；
② `tools/voice/run_voice_sidecar_watchdog_silent.vbs`（与 M14-14 VBS
diff 结构同构实证：静默幂等 ensure 调既有 controller `start`——活着跳
过/死了以全部既有生产保护核验重启/WSL 不可用 rc 3 可见失败，退出码原样
透传 Task Scheduler）。任务参数（测试交叉 pin）：`AIOS-Voice-Sidecar-
Watchdog`（urn:aios:m14-77:voice-sidecar-watchdog）、TimeTrigger PT5M
（死亡暴露窗收敛到一个看护周期且 < 监控管道 PT15M——15 分钟管道最多污
染一轮）> ExecutionTimeLimit PT4M > 90s 单轮 ensure 预算（控制器 start
最坏推算 probe×2 + status 落档 + 双端口健康探测 + 启动余量，与控制器常
量交叉 pin）；独立任务独立时限不挤占管道 PT12M/710s 预算链；IgnoreNew +
ControlLock 双重防重叠。**production_monitor 只读/fail-closed/不伪造健
康语义原样保留**——sidecar 死亡轮 monitor 照样如实 exit 2，本切片只把
断档从「人工介入前无限」收敛到「注册后 ≤5 分钟」。测试：新增
`test_voice_sidecar_watchdog_task.py` **77 passed**（Task XML 关键字段/
预算链交叉 pin/verify 四态含归一化/decode 四形态/白名单门含 POSIX
tempfile 回归/plan/generate/status 五态/install-uninstall 短语门禁与精
确形态/VBS 契约/与既有任务零身份冲突/源码契约）；聚焦回归五件套
**566 passed**（watchdog 77 + sidecar 113 + pipeline task 79 + pipeline
69 + production monitor 228——零破坏）；ruff/py_compile/
`git diff --check` 全过。诚实边界：交付的是 readiness——真实注册
（plan → generate → install --confirm → status，supervisor 获准窗口 +
提升令牌）、受控破坏-自愈演练与长期观察均未发生（看护当前不在生产运行，
注册前断档风险仍在）；单轮如实失败仍会发生（fail-closed 设计）；
`production_ready=false` 不变。证据：
`docs/evidence/m14-77-voice-sidecar-watchdog/README.md`（根因假设/机制
链/方案边界/真实测试结果/七步注册指引）。

## 前一任务（M14-74 provider 收口拓扑调和——已随 PR #161 合并 main；语音 sidecar 看护由 M14-77 接续）

**M14-74 provider 收口拓扑调和（provider closure topology）**：分支
`ops/m14-74-provider-closure-topology`（基于 main@b05a449，即 PR #160
合并 M14-73 后的 main），单次本地提交 `ops: reconcile provider
closure topology`（不推送）。production-evidence-gap 的 provider-smoke
类别 steps 由 cutover-rehearsal 演练步改为 **provider 槽位**
（voice/search/llm，与 `release_readiness.SMOKE_PROVIDERS` 交叉锁定、
与演练 step id 词汇不交），类别状态 **defer 到 release-readiness 的
provider-smoke 门**——固定映射 pass/pending/blocked 同名透传、
missing→not_executed、malformed/tampered→blocked，
**missing/malformed/tampered/fail 全部保持 fail-closed**；顶层新增
provider_smoke 块透出权威门状态与拓扑选轨（`voice_mode=local` 消费
local-voice-smoke 轨，hybrid/cloud 消费 cloud-voice-smoke 轨，拓扑未知
则如实为 null）；build() 对 rehearsal/readiness 各恰调用一次且输出
护栏前置。release_closure_manifest 仍**只消费 gap/readiness 产物**
（零 provider 语义重复，source-guard 测试实证），下一步指引按 M14-70
拓扑形态修正（`--voice`/`--voice-mode`、双语音导出轨道），**七条扩为
八条**拓扑感知条目。cutover-rehearsal **13 步时间线不变**（新增聚合
文件兼容性测试：聚合文件在证据目录仅记录为未识别、不阻断演练评估）。
测试：16 条过期断言修复 + 新增 17 条 focused 测试（gap 12/closure 3/
readiness defer 契约 1/rehearsal 兼容 1）——focused **248 passed**
（supervisor 复核）/ Claude focused **422 passed**；ruff/py_compile/
npm typecheck/npm lint（11 条既有 warning、0 error）/npm build 全过；
全量 API 套件 **3859 passed/33 skipped**（3 例为本地 WSL-bash 环境失败，
改选 Git Bash 后 test_smoke_search_script.py 7/7 通过）。supervisor
真实形状只读验证（真实脱敏 M14-71 证据 + 真实 M14-73 soak 报告组装
只读夹具）：provider 门 **pass/local**、long-soak **blocked**（97
selected、94 ok、3 warn、0 critical）、cutover-approval **not
executed**、closure **production_ready=false（12 blockers 如实透出）**。
诚实边界：`production_ready=false` 不变——不声称 release approval、
不执行也不声称 production cutover。证据：
`docs/evidence/m14-74-provider-closure-topology/README.md`（README 为
唯一入库证据文件，输入/输出 sha256/bytes 如实记录）。

## 前一任务（M14-72 长稳审计——已随 PR #159 合并 main；发布门接入由 M14-73 接续）

**M14-71 本地真实 provider 冒烟闭环（provider smoke local trial）**：
分支 `ops/m14-71-provider-smoke-local-trial`。本地三槽位真实冒烟全过：
search（SearXNG 真实端点 results=5）、local-voice（FunASR ASR 245ms +
CosyVoice TTS RIFF WAV）、llm（`aios-qwen3.5-9b-4096` 冷启动：content
12 chars 空响应守卫 + rubric judge achieved=[True,True]
confidence=1.0）；`provider-smoke-aggregate --voice-mode local` 三
providers 全 pass，`release-readiness` 消费后 **provider-smoke 门禁 =
pass**（其余门禁 missing，`release_ready=false` 如实）。诚实边界与修复
主线：Ollama /v1 实证**不可靠消费**顶层 `options.num_ctx`——LLM_NUM_CTX
全面改为「provider 特定可选请求 Hint，兼容性不保证」措辞（compose/
config/gateway/rubric_judge/main/smoke 脚本六处），本地冒烟固定走仓库
所有模型别名 `aios-qwen3.5-9b-4096`（FROM qwen3.5:9b + 模型层
PARAMETER num_ctx 4096），由新增幂等 fail-closed 供给脚本
`infra/provision_ollama_model.ps1` 承载（qwen3:4b 显式拒绝）；本机已
供给并验证（幂等重跑 PASS、`ollama show --parameters` 确认 4096，无预
热依赖）。新增离线契约测试：供给脚本 + smoke_llm.sh 文本契约，扩展
gateway num_ctx payload/校验/Settings/build_llm_judge 透传测试（全
offline 零网络）。生产容器/服务与 env 全程零触碰、密钥零回显。证据：
`docs/evidence/m14-71-provider-smoke-local-trial/README.md`（README 为
唯一入库证据文件，5 份 gitignored 源证据由 sha256/bytes 锚定）。

## 前一任务（M14-70 production current-main 切换证据回填 docs-only——已随 PR #157 合并 main；本地 provider 冒烟闭环由 M14-71 接续）

**M14-70 production current-main 切换证据回填（docs-only）**：分支
`docs/evidence/m14-70-production-cutover` 基于 `main@976798f`（PR #156
merge，provider smoke voice topology 合入后 final main）。supervisor
已完成第三次生产最小化切换（继 M14-61、M14-69 后）：切换前后 git
HEAD `976798f2567018552b2e892bc334a66098cb951a`、tracked-clean
双锚，构建 `aios/api:m14-70-production`（digest
`sha256:9a4e4e16…9179c8`）与 `aios/web:m14-70-production`（digest
`sha256:083a525c…f19006`）；compose 仅重建 api/web 两容器（api
`3ddde9463a1f`→`95e45740cc08`、web `1dc9ec94435d`→`fcce394b1a56`，
均 healthy、api 先过健康门禁再放行 web），
postgres/redis/livekit/minio/searxng 五容器 ID 未动且 healthy（七
容器全绿）。匿名端点 6 GET 全 200（API `/health`+`/api/v1/version`、
Web `/`+`/login`、本地语音 8010、SearXNG 8878）+ 匿名 `POST
/api/v1/sources` 预期 401；真实 Chromium desktop 1440x900 + mobile
390x844 双视口验收 OVERALL=PASS；`production_recovery.py --dry-run
--no-log-file` exit 0；生产监控一轮 ok=34/warn=0/critical=0；源证据
MANIFEST 35 条目独立核验 35/35 哈希/大小全符。诚实边界：不声称真实
provider 冒烟、release/cutover 审批、soak 长稳，`production_ready=false`
不变；Web 镜像内容与 M14-69 字节等价（构建区间 `99bcd4fe..976798f2`
`apps/web` 零改动、BuildKit 全层缓存命中，sha256 差异仅 tag/label 元
数据），升级点仅在 api 侧。本回填 docs-only 单 local commit；
push/PR/CI/merge 由 supervisor 收口。证据：
`docs/evidence/m14-70-production-cutover/README.md`。

## 前一任务（M14-69 production current-main 切换证据回填——已随 PR #155 合并 main；第三次 production current-main 切换证据回填由 M14-70 接续）

**M14-69 production current-main 切换证据回填（docs-only）**：worktree
`D:\AI Learning OS\ai-learning-os\.claude\worktrees\m14-69-production-current-main-cutover` 分支
`docs/evidence/m14-69-production-current-main-cutover` 基于 `main@99bcd4fe`（PR
#154 merge，M14-68 合入后 final main）。supervisor 已完成第二次生产最小化
切换（继 M14-61 后）：canonical main
`99bcd4fe62b03742336eaf529f4dd6b4a199a5b1` tracked-clean 口径构建
`aios/api:m14-69-production`（digest `sha256:8f509e22…56c41d1`）与
`aios/web:m14-69-production`（digest `sha256:7e88583…0dd4347`）；compose
仅重建 api/web 两容器（旧 `8bb0ade786a6`/`bb6ca07483f6` → 新
`3ddde9463a1f`/`1dc9ec94435d`，均 healthy、api 先过健康门禁再放行
web），postgres/redis/livekit/minio/searxng 五容器 ID 未动且 healthy。
切换前后端点各 6 URL 全 200（API `/health`+`/api/v1/version`、Web
`/`+`/login`、本地语音 8010、SearXNG 8878），匿名 `POST
/api/v1/sources` 预期 401；真实 Chromium desktop 1440x900 + mobile
390x844 加载 `/` 与 `/login`：pageerror=0、unexpected console error=0、
横向 overflow=0（匿名 401 资源按预期容忍）；
`production_recovery.py --dry-run --no-log-file` 通过（pin 9/9、
local-profile 6/6 healthy、FunASR/CosyVoice leave 不触碰）。生产 env 仅
`AIOS_IMAGE_TAG`/`AIOS_WEB_IMAGE_TAG` 两键变更（行数 15→15），gitignored
备份含密钥零读取、哈希锚定（源/备份 `1161A54C…A361`、更新后
`F2931CC2…8A5`）。运行时 `/api/v1/version` 内 commit 为
`not_available`（`.git` 有意不入镜像）——源头证明=canonical 构建+
digest。不声称 provider 冒烟/审批/soak；`production_ready=false`
不变。本回填 docs-only 单 local commit；push/PR/CI/merge 由 supervisor
收口。证据：`docs/evidence/m14-69-production-current-main-cutover/README.md`。

## 前一任务（M14-68 生产收口 manifest 证据回填——已随 PR #154 合并 main；production current-main 切换证据回填由 M14-69 接续）

**M14-68 生产收口 manifest（AGC 收口 builder + release-closure-manifest 只读聚合器 + 真实收口冒烟 + docs 回填）**：worktree
`D:\AI Learning OS\ai-learning-os\.claude\worktrees\m14-68-production-closure-docs` 分支
`docs/m14-68-production-closure-evidence` 基于 `main@3211336`。两个代码 PR 已合
main：PR #152（head `fa1b9ee`、merge `50c9110`）M14-68H2 AGC 收口 manifest
builder（`tools/harmony_release/agc_closure_manifest.py` + 测试，+1432 行）——
聚合发布链六工具（preflight/release_build/sign_hap/verify_signature/
device_preflight/device_smoke）JSON 证据为确定性 AGC 收口 manifest；签名性只认
verify_signature 的 `signed_and_valid`（claimed_signed 单独永不 pass），
缺失/重复/未 pass/不可分类即整体 blocked，本切片 production_ready 构造上恒
false；路径全组件拒绝 symlink、输出与输入不重叠、原子落盘失败逐字节回滚。
PR #153（head `c89abe1`、merge `3211336` = final main）release-closure-manifest
只读收口聚合器（`services/api/app/ops/release_closure_manifest.py` + cli 接线 +
测试，+1455 行）——把切换窗口前收口状态收敛为确定性 JSON/Markdown manifest：
git HEAD（显式 `--git-head` 优先，缺省固定 argv/无 shell/10s 超时安全发现）、
证据目录逐文件有界清单（相对 posix 名/字节/SHA-256）、只消费
release-readiness 与 production-evidence-gap 既有结论子集（不重复实现 gate
语义）、诚实合取 production_ready、blockers + 六条占位符下一步命令；不连
DB/网络/API、不读环境变量、对证据目录零写入、无 --yes；输出护栏
artifacts/temp + symlink 组件拒绝 + 逐文件原子落盘（写失败 exit 2 不打印
收口结论）。CI 四 run 全绿（均 5 job success）：#152 PR `35458613813` / main
`35458835384`；#153 PR `35459552349` / main `35459754814`。本地（PR #153
口径）：聚焦 37 passed + ruff + py_compile + git diff --check；full API 3722
passed / 33 skipped（3 个失败为 Windows WSL 存量、main 复现同样失败、远程
Linux CI 绿）；Harmony 套件 417 passed / 1 skipped（symlink/mkfifo 用例
Windows 幂等 skip）。真实收口冒烟（main@`3211336af6bf…4f782`）：消费 M14-67
证据集 15 文件 / 12863 字节（SHA-256 与 M14-67 证据页逐一相同），产出
`artifacts/temp/m14-68/release-closure.json`（本机证据，不入库；6874 字节，SHA-256
`2332F478…C600D86`）与 `release-closure.md`（工具产物，不入库；5104 字节，SHA-256
`098F8D8F…EFAFFF3B`），预期 exit 1、`production_ready=false`：readiness
release_ready=false（pass=7/blocked=1/missing=2；未过必需门 provider-smoke、
release-approval；optional turn-tls）、gap overall=blocked（governance/
audit-chain=pass、provider-smoke=blocked、cutover-approval=not_executed）、
4 项 blockers。不创建审批文件、不代签、不代批；provider 凭证缺口如实维持
（cloud-voice/llm 冒烟未重跑，证据与 M14-67 字节一致）。生产栈零触碰
（aios-m14-03-production-rehearsal 7 healthy，API/Web probe 200）。本 docs
回填 docs-only 单 local commit；push/PR/CI/merge 由 supervisor 收口；
production_ready=false 不变。证据：
`docs/evidence/m14-68-production-closure-manifest/README.md`。

## 前一任务（M14-67 Release Readiness 证据链汇总——已随 PR #150/#151 合并 main；生产收口 manifest 与收口证据回填由 M14-68 接续）

**M14-67 Release Readiness 证据链汇总（治理契约小修 + 真实产物聚合）**：worktree
`D:\AI Learning OS\ai-learning-os\.claude\worktrees\m14-67-release-readiness` 分支
`worktree-m14-67-release-readiness` 基于 `origin/main@a813b3b`（PR #149 merge
commit `a813b3bfbd33a9f6318e21cbfd4b06d083b2c3ef`）。治理契约聚焦修复三文件
（`app/ops/cli.py`、`app/ops/governance_evidence.py`、
`tests/test_governance_evidence.py`）：governance-evidence 证据输出补
`gate=step_id` 字段供聚合器按 gate 归口；批次改为条件必需——报告归零后零批次
合法、报告仍有待决策项时仍强制至少一个成功 migrate 批次（fail-closed）。聚焦
治理测试 82 passed、ruff 通过。证据目录
`.verify/m14-67-release-readiness/evidence/`（本机证据，不入库） 15 文件（全部来自真实运行产物或据
其确定性包装，无发明 pass）：release-check all_green 10/10（API 3687
passed/33 skipped）、CI run 35441378690 @ a813b3b… success、backup-restore
verified（manifest SHA 772c76c9…，回灌 32 行）、preflight pre 4/1/0、post
5/0/0、审计链 valid（0 entries）+ anchor up-to-date（1 锚）+ WORM archived、
治理两步 pending=0、provider 冒烟 search=pass / cloud-voice=fail / llm=fail
（云凭证缺失，如实记录）。三聚合器输出（artifacts/temp/m14-67/，gitignored）：
cutover-rehearsal exit 1（10/13 pass；blocked: cloud-voice-smoke、llm-smoke；
not_executed: cutover-approval）、release-readiness exit 1（pass=7/blocked=1/
missing=2；provider-smoke blocked、turn-tls 与 release-approval missing）、
production-evidence-gap exit 1（production_ready=false 固定）。诚实边界：未重跑
release-check-isolated 与生产 backup/restore（沿用既有真实产物）；生产栈
（aios-m14-03-production-rehearsal，7 healthy）零触碰；cutover-approval 与
release-approval 按流程由审批人填写（本任务不创建）；turn-tls optional 缺失
如实透出。production_ready=false。证据：
`docs/evidence/m14-67-release-readiness/README.md`。

## 前一任务（M14-66 本地 SearXNG provider 栈——单 local commit 完成、不 push；release readiness 证据链由 M14-67 接续）

**M14-66 本地 SearXNG provider 栈（开发切片，单 local commit 不 push）**：worktree
`D:\AI Learning OS\ai-learning-os-worktrees\m14-66-searxng-local-provider` 分支
`feature/m14-66-searxng-local-provider` 基于 `origin/main@13fdcbe`。给
CloudWebProvider 补生产安全的本地检索源：生产本地版一条 `--profile search`
拉起自有 SearXNG，云端搜索不再依赖外部公共服务。compose 新增 `searxng` 服务
（官方镜像 digest 精确 pin、仓库 settings 只读挂载、命名缓存卷、`/healthz`
健康检查、宿主暴露恒 `127.0.0.1:8878:8080` loopback-only——本机 8080 被无关
进程占用绝不映射、`unless-stopped`）挂独立 `search` profile（与语音 profile
相互独立，不挂不拉起，默认渲染零变化）；`infra/searxng/settings.yml` 最小覆盖
（`use_default_settings: true` + `formats: [html, json]`——json 未启用 JSON
API 即 403；`limiter/public_instance: false` 私有实例语义）；secret 注入链
`AIOS_SEARXNG_SECRET:-SEARXNG_SECRET:-dev 占位` 嵌套插值——占位在 compose 与
settings.yml 是同一字面量（跨文件漂移锁强制成对修改），零真实 secret 入库；
api 接线是部署侧显式注入（`AIOS_SEARCH_MODE=cloud` +
`AIOS_SEARCH_CLOUD_ENDPOINT=http://searxng:8080`），fail-closed 三门判定与
默认空槽位原样保留——非搜索路径零隐式出站；修复 `infra/smoke_search.sh` WSL
继承代理下 loopback 请求被发给系统代理的缺陷（NO_PROXY/no_proxy 双变量幂等
追加回环条目，仅追加不删改、不触碰代理变量本体）。测试（主仓 canonical
venv）：聚焦六件套 96 passed 2 skipped（新增静态契约 16 项 + 渲染面 6 项 +
冒烟契约 3 行为 + restart/minio 扩展）+ ruff / `git diff --check` / compose
config 双形态全过。**监督修正轮（出站代理显式透传产品化）**：compose 新增
`AIOS_SEARXNG_HTTP_PROXY` / `AIOS_SEARXNG_HTTPS_PROXY` /
`AIOS_SEARXNG_NO_PROXY` 三槽位——默认恒空 = 直连出站（空值被 urllib
getproxies 忽略，不产生代理行为）；AIOS 单链、无通用回落（宿主 shell 代理
env 绝不隐式进容器）；仅大写单形（SearXNG 出站栈 httpx 经 urllib getproxies
大小写不敏感读取即全量生效；镜像 busybox wget 只读小写故容器内回环健康
检查恒不经代理）；compose 零硬编码代理地址/端口（静态 + 渲染测试双锁）；
`smoke_search.sh` 回环旁路原样未改。修正轮 compose 形态 live 验证（任务
自有隔离 compose 项目 `--profile search` 只拉 searxng，gitignored
`.verify/m14-66-searxng-local-provider-compose-live/`（本机证据，不入库），真实代理值全程未
回显）：默认直连渲染 healthy@20s + 容器代理 env 全空 + 全新查询 results=19
（本机直连当前可通——与初始轮相反，边界随网络姿态漂移如实记录）；显式
代理注入（部署 env 注入，容器内透传且无小写镜像）healthy@20s + healthz
200 + results=20 + 真实 CloudWebProvider 冒烟全过 EXIT=0；NO_PROXY 槽位
原样透传实证；`down -v` 清理零残留、生产容器全程未动。诚实边界：初始轮
live 验证用任务自有隔离容器（非 compose 全栈真启动，后者是
`AIOS_COMPOSE_SMOKE` 门控测试本环境跳过）——`/healthz` 200、JSON API 未
403、真实 CloudWebProvider 冒烟两段如实（直连出站 engine timeout → 宿主
代理形态重建后 `results=5` PASS）+ 假代理敌意环境复跑仍 PASS（绕过修复
对抗性证明），容器/卷清理零残留；本机出站边界随系统级网络/代理姿态漂移
（初始轮直连全引擎 timeout、修正轮同机直连可通）——**本机部署需要显式
代理设置时，具体地址/端口只放部署 env/secret，绝不入库、不回显**；
`production_ready=false` 不变。证据：
`docs/evidence/m14-66-searxng-local-provider/README.md`（两轮 live 原始
证据分别 gitignored `.verify/m14-66-searxng-local-provider-live/`（本机证据，不入库） 与
`.verify/m14-66-searxng-local-provider-compose-live/`）（本机证据，不入库）。

## 前一任务（M14-61 production current-main 切换证据回填——已随 PR #144 合并 main；release candidate 验证证据回填由 M14-63 接续）

**M14-61 production current-main 切换证据回填（docs-only，单 local commit 不 push）**：分支/worktree
`docs/evidence/m14-61-production-current-main-cutover` 基于 `main@44af53f`（PR #143
merge `44af53fa`）。把 supervisor 在 current main 完成的生产栈最小化切换
转为仓库证据：生产 API/Web 容器切至 `aios/api:m14-60-production`（digest
`sha256:8e7e16e7…345c8`）与 `aios/web:m14-60-production`（digest
`sha256:7cf12f0d…5eb99c`），新容器 `44076753e543` / `bb6ca07483f6` 均
healthy（捕获时 Up 2 minutes）；postgres `f928410e404e` / redis
`6006a4c551e1` / livekit `4aa604546c80` / minio `8e4f3d855ffb` 未动
（Up 30–45 hours、healthy）。合入后 main CI run `35417197684` 5 job 全
success（PR CI run `35416912719` 为 supervisor 交接口径）。切换后验证：
9 URL 端点全 200（API `/health`、`/api/v1/version`，Web `/`、`/login`，
FunASR 直连 8010、CosyVoice 直连 8011、sidecar 18010/18011 与
`/health/live`）；未认证 POST `/api/v1/search/queries`、
`/api/v1/voice/sessions` 均 401；真实浏览器验收（标题 `AI Learning OS`、
登录控件、未认证 `/api/v1/auth/me` 401 ×2、0 阻塞页面错误）；
`production_recovery --dry-run` 只读 OK（pin 9/9、stack 6/6 healthy
健康栈跳过 up、FunASR/CosyVoice leave）；生产监控 34 ok / 0 warn /
0 critical（2026-09-19T03:04:59Z–03:05:01Z **固定源快照口径、非持续
状态**——其后 11:15 自然轮 warn-only：仅 API/Web 容器重建预期差异
container-recreated/started_at_changed、六服务五端点仍 healthy）；
审计归档 readiness overall fresh。生产 env 仅改 `AIOS_IMAGE_TAG` 与
`AIOS_WEB_IMAGE_TAG` 两键（备份与更新后 env SHA-256 见证据 README；
env 文件含密钥，回填零读取零打开）。源证据 16 文件 / 52,203 bytes
逐文件 SHA-256 锚定（gitignored
`.verify/m14-61-production-current-main-cutover/`）（本机证据，不入库）。诚实边界：11 键
provider 凭证与端点全 UNSET——不声称真实 provider 冒烟；无 soak
长稳；release readiness / cutover 与 Harmony 真机收口仍开放；本回填
零生产触碰、零代码改动、不 push、不建 PR；`production_ready=false`
不变。证据：`docs/evidence/m14-61-production-current-main-cutover/README.md`。

## 前一任务（M14-60 Harmony current-main 设备预检（dry-run）证据回填——已随 PR #143 合并 main；production current-main 切换证据回填由 M14-61 接续）

**M14-60 Harmony current-main 设备预检（dry-run）证据回填（docs-only，单 local commit 不 push）**：分支/worktree
`docs/evidence/m14-60-harmony-current-main-preflight` 基于 `main@1233ef0`（PR #142
merge）。把 supervisor 在 current main 完成的 Harmony 设备预检（PR #139
引入的 `tools/harmony_release` 只读预检工具）只读干跑验证转为仓库证据：
plan 干跑（目标 `127.0.0.1:5555`）mode plan / status planned / exit 0、
2 条命令 planned / 0 attempted / 0 executed、`hardware_touched=false`；
带 bundle `com.ailearningos.app` 的 plan 干跑 3 planned / 0 attempted /
0 executed；check 门对同目标 blocked、exit 2、failures
`signature_report_unreadable` + `target_loopback_forbidden`、0 条命令
执行——loopback 目标不可覆盖 fail-closed 拒绝的安全语义实证；
`hdc list targets` 仅 `127.0.0.1:15566` 与 `127.0.0.1:5555` 两个
loopback 目标（本机无非 loopback 物理设备）；stderr 0 bytes。源码等价：
`2839114..1233ef0` 恰 2 提交（`7e2d54f` docs(android) + `1233ef0` merge
PR #142）对 `apps/harmony`/`tools/harmony_release` 区间 diff 为空——预检
即 current-main 口径。回填前只读复核：5 个源证据文件（gitignored
canonical `.verify/m14-60-harmony-current-main-preflight/`）（本机证据，不入库）逐文件
SHA-256 锚定（plan 5,067 bytes / `12bd5454…b496`、plan-with-bundle
5,075 bytes / `854ffa38…4a95`、check 3,100 bytes / `acaabc5b…8e0c`、
hdc-list-targets 33 bytes / `091c7de8…e0f0`、stderr 0 bytes / 空串标准
值；不设聚合清单哈希）。诚实边界：无 AGC / 签名 / 签名 HAP、无非
loopback 物理真机、零设备命令执行（plan 与 check 均 0 executed——无设备
身份/日志采集、无安装/卸载、无运行时验收）、零生产访问；本回填零设备
运行、零生产触碰、零代码改动、不 push、不建 PR；
`production_ready=false` 不变。证据：
`docs/evidence/m14-60-harmony-current-main-preflight/README.md`。

## 前一任务（M14-59 Android current-main 真机物理冒烟证据回填——已随 PR #142 合并 main；Harmony current-main 设备预检回填由 M14-60 接续）

**M14-59 Android current-main 真机物理冒烟证据回填（docs-only，单 local commit 不 push）**：分支/worktree
`docs/evidence/m14-59-android-current-main-physical-smoke` 基于 `main@028e4bb`（PR #140
merge）。把 supervisor 于 2026-09-19 04:03:13–04:05:34（GMT+8；UTC
2026-09-18T20:03:13–20:05:34，duration 140.267316 s、exit_code 0）在同一
worktree（冒烟时 detached `main@38de33f`，PR #139 squash，接手时
tracked-clean）完成的第三次 Android current-main 真机物理冒烟转为仓库
证据：18/18 阶段全 passed、mock 契约 19 expected / 0 unexpected / 19 total
（task-owned mock 仅绑 `127.0.0.1:8110` + `adb reverse`，零生产请求）、
logcat 阻塞计数（fatal/ANR/本包 crash）全 0、`has_blocking_issue=false`
（`androidruntime_crash_count=42` 为 uiautomator I/D 级噪音）；Huawei
MGA-AL00 serial `EYFBB22923201473`、APK 11,454,463 bytes / SHA-256
`da54763f…c570`（与 M13-04/M14-48/M14-50 同哈希）。源码等价：
`38de33f..028e4bb` 恰 2 提交对 `apps/android`/`tools/android_smoke`/
`tests/android_smoke` 区间 diff 为空。回填前只读复核：源证据 19 文件 /
1,815,238 bytes 逐文件 SHA-256 + 确定性聚合清单 SHA-256 `74cc3883…a8708f`、
summary.json 3,455 bytes；与 M14-50 已归档 run 五项区分（summary 哈希 /
logcat 行数 / duration / 执行窗口 / mock 端口），本 run 无 REPORT.md。
诚实边界：仅证明 USB 真机 loopback mock 冒烟——不证明真实 provider /
生产 API / 生产 DB / 云语音检索 LLM / 长期稳定性；本回填回合零设备
运行、零生产触碰、零代码改动、不 push、不建 PR；
`production_ready=false` 不变。证据：
`docs/evidence/m14-59-android-current-main-physical-smoke/README.md`。

## 前一任务（M14-54 审计归档调度器生产验收回填——已随 PR #137 合并 main；Android current-main 真机物理冒烟回填由 M14-59 接续）

**M14-54 审计归档调度器生产验收回填（docs-only，单 local commit 不 push）**：分支/worktree
`docs/evidence/m14-54-audit-archive-scheduler-production` 基于 `main@5ab05c3`（PR #136
merge，merge 后 main CI run `35362172745` 五项 job 全部 success）。把 supervisor
于 2026-09-18 在该 canonical main 检出完成的审计归档调度器真实 Task Scheduler
生产验收转为仓库证据：`plan` 全部 repo/VBS/venv/readiness 预检通过且初始
status `missing`；exact-owned `install` 携一字不差确认短语在**非提权**
supervisor shell 成功注册 `AIOS-Audit-Archive-Readiness`（安装后
status=installed、State Ready、初始 LastTaskResult 267011、NextRunTime
2026-09-19T00:00:00+08:00）。真实调度**负路径**（2026-09-18T23:31:30+08:00，
state/policy 缺席）LastTaskResult=2、仅创建 canonical gitignored 工件目录、
无报告——fail-closed 缺输入行为验证；手工物化 canonical schema-v1 输入
（内容源自已验证的 M14-42/M14-43/M14-49 事实）后**正路径**
（2026-09-18T23:32:07+08:00）LastTaskResult=0、readiness.json 955 bytes 与
sidecar 匹配、overall fresh、problems 空、全部任务 fresh；终态任务
installed/exact-owned、tracked main 树 clean。
诚实边界：本回填 docs-only、零生产触碰；state/policy 为手工物化（自动化
updater 仍缺位，后续运维依赖）；不声称审计归档本身已执行；
`production_ready=false` 不变。证据：
`docs/evidence/m14-54-audit-archive-scheduler-production/README.md`。

## 前一任务（M14-53 审计归档调度面 readiness 管理器——已随 PR #136 合并 main；调度器生产验收由 M14-54 接续）

**M14-53 审计归档调度（调度面 readiness 管理器——已随 PR #136 合并 main）**：分支/worktree
`ops/m14-53-audit-archive-scheduling` 基于 `main@92c8abc`（PR #135 merge）。交付
`tools/ops/audit_archive_task.py`（Windows Task Scheduler readiness 管理器，纯标准库）、
`tools/ops/run_audit_archive_readiness_silent.vbs`（隐藏调度 wrapper）、
`services/api/tests/test_audit_archive_task.py`（聚焦契约测试，FakeSchtasks 注入，零真实
schtasks）。调度契约：exact-owned 每日隐藏任务（TimeTrigger 重复间隔 `P1D` 无限期、
`ExecutionTimeLimit=PT30M`），状态五态 `installed/missing/foreign/malformed/unknown`
fail-closed，install/uninstall 各需 `--confirm` 一字不差，uninstall 仅删 exact-owned。
监督修正（Codex Review）四项全部落实：VBS canonical 工件目录逐级创建、测试去除绝对
路径字面量、exact-owned 校验结构收紧（Task 根元素命名空间+标签名精确，Actions/Exec、
TimeTrigger、Principal 各恰好一个，多余条目一律 malformed 拒绝）；另经真实 supervisor
cscript 干净仓库语法探针修正：VBS 内容/注释全 ASCII 重写（非 ASCII 在 cscript 默认
代码页下编译失败）、artifactsDir 恰三级 stepwise BuildPath（消除多余嵌套）。门禁全
绿：focused 53 passed、组合回归 78 passed、Ruff 零告警、py_compile 通过、
`git diff --check` 干净。
诚实边界：fake scheduler only——零真实调度器读/写、零 readiness/归档/生产操作、
`production_ready=false` 不变。证据：
`docs/evidence/m14-53-audit-archive-scheduling/README.md`。

## 前一任务（M14-52 移动端验证证据回填——已随 PR #135 合并 main；调度面 readiness 管理器由 M14-53 接续）

**M14-52 移动端验证证据回填（docs-only 上下文损坏恢复回合；已随 PR #135 合并 main）**：分支/worktree
`docs/m14-52-mobile-harmony-evidence-backfill` 基于 `main@fba3bb1`（PR #134 merge）。
把 supervisor 于 2026-09-18 在独立验证 worktree（detached
`main@b9e8cc8ec7a5e158f1e99468b60b24a27a648c19`，PR #129 merge，起始 tracked-clean）
完成的两轮移动端验证独立复核后入库：(1) **Harmony Stage C 模拟器终验**（源
gitignored `.verify/m14-50-harmony-emulator-stage-c/`）（本机证据，不入库）六项 phase 全 PASS——真实 UI
保存 `http://10.0.2.2:8765/`、五 pane（Home/Study/Search/Voice/Governance）对
task-owned mock 正向渲染、受控 mock 故障→应用内「重试」恢复（三篇论文 ≤10 s、
无 App 重启）、hilog `cppcrash`/`jscrash`/`appfreeze`/`FaultLog` 全 0、卸载证明 +
mock 树三 PID 清理且 `:8765` 监听归零、模拟器保持运行；PID 30005 全程稳定；HAP
188,984 bytes、SHA-256 `9d1b9609…34acb`（未签名）；(2) **Android current-main
真机第二次物理冒烟**（源 gitignored
`.verify/android-smoke-20260918-main-d613667/`）（本机证据，不入库）18/18 阶段、mock 契约 19/0/19、
logcat 阻塞计数全 0（`androidruntime_crash_count=49` 为工具噪音）、
`adb reverse --list` 空、App 保留；serial `EYFBB22923201473`；APK 11,454,463
bytes、SHA-256 `da54763f…c570`；与首次冒烟以 summary 哈希/logcat 行数/duration/
执行窗口四项区分。回填前只读复核：Android 源 20 文件 / 1,885,407 bytes 逐文件
SHA-256 + 确定性聚合清单 SHA-256 `a7a35fcd…e393`、summary.json 3,455 bytes /
`"passed"` 恰 18 处；`b9e8cc8..fba3bb1` 10 提交对移动端路径区间 diff 为空。本回合
零设备/零生产/零代码改动/不 push/不建 PR。诚实边界：两侧均 mock-only（Harmony
未签名模拟器路径、Android USB loopback mock），不证明真实 provider / 生产 API /
长稳；`production_ready=false` 不变。证据：
`docs/evidence/m14-50-harmony-emulator-stage-c/README.md` 与
`docs/evidence/m14-50-android-current-main-physical-smoke/README.md`。

## 前一任务（M14-51 审计归档就绪报告 CLI——已随 PR #134 合并 main；移动端验证证据回填由 M14-52 接续）

**M14-51 审计归档就绪报告 CLI（开发切片，已随 PR #134 合并 main）**：分支/worktree
`ops/m14-51-audit-readiness-input` 基于 `main@965eb91`（PR #133 merge）。交付 M14-50
已合并纯评估器 `audit_archive_scheduler.evaluate_readiness`（PR #132）的薄 CLI 封装
`tools/ops/audit_archive_readiness.py`（单文件纯标准库：读两个本地 schema-v1 文档 →
逐任务确定性分类 → 原子写 canonical JSON 就绪报告 + SHA-256 sidecar；fail-closed
输入纪律、退出码 0/2、同输入同 `--now` 字节可复现、报告绝不记录绝对本地路径）及
契约测试 `services/api/tests/test_audit_archive_readiness.py`（合计 978 行）。本回合
local-only：合成文档 + 临时文件验证，零真实调度器/零生产触碰、不 push/不建 PR
（remote 发布/CI/合并由 Codex 负责）。门禁全绿：focused readiness 44/44、
scheduler+readiness 组合 78/78、WORM-neighbor 回归 270/270、Ruff 无告警。
证据：`docs/evidence/m14-51-audit-readiness-input/README.md`。

## 前一任务（M14-50 Harmony Stage B 模拟器交互验证证据回填——已随 PR #133 合并 main；审计归档就绪报告 CLI 由 M14-51 接续）

**M14-50 Harmony Stage B 模拟器交互验证证据回填（docs-only，已随 PR #133 合并 main）**：分支/worktree
`m14-50-harmony-stage-b-backfill`（分支 `docs/m14-50-harmony-stage-b-backfill`）基于
`main@d613667`（PR #131 merge）。本回合零设备运行、零生产触碰、零代码改动、不 push/不建
PR，只把 supervisor 已于 2026-09-18 11:54–12:01（GMT+8）完成的 Harmony Stage B 模拟器
交互验证（判定 **PASS**，源证据为验证 worktree `m14-50-harmony-current-smoke` gitignored
`.verify/m14-50-harmony-emulator-stage-b/`）（本机证据，不入库）转为可审计仓库证据。验证基线为 detached
`main@b9e8cc8ec7a5e158f1e99468b60b24a27a648c19`（PR #129 merge，起始 clean）；
`b9e8cc8..d613667` 共 6 提交（全为 docs + 归档调度器工具/测试），对
`apps/harmony`/`tools/harmony_release` 区间 diff 为空——验证源码与回填基线一致。核心
事实：预构建未签名 HAP（188,984 bytes、SHA-256
`9d1b9609017f2b10e675c280f2ec04ef003b7b17b3e9591c4d57207e37534acb`，回填回合 certutil
独立重哈希一致，与 Stage A 移动端冒烟同一产物）普通 `hdc install -r` 即成功（无签名、
无绕行），bundle `com.ailearningos.app` v1.0.0 确认；全程唯一目标 `127.0.0.1:5555`
（所有 hdc 调用带 `-t`）；PID 3198（uid 20020069）单进程稳定无重启，Mission #43
focused，生命周期 onCreate→onWindowStageCreate→onForeground→WMSFocus→首帧→
pages/Index；六个 tab（首页/学习/搜索/语音/设置/治理）经 `uinput -T -c` 真实点击，
7 份 dumpLayout 哈希/尺寸互异（tab6 重试后同尺寸异哈希）；治理「重试」触发全新
`GET /api/v1/version`（`effective_method:"GET"`、`curl_code:7`/`os_errno:111`、
NETSTACK `2300007`；URL 在 hilog 中以 netstack CHR 逐字符隔星脱敏骨架呈现、明文
`api/v1` 0 次出现，掩码逐位还原 + 时间戳/PID/方法互证）；`127.0.0.1:8000` 在模拟器
内解析到模拟器自身 → 全程预期连接拒绝（只读失败态正确展示，未改任何 API base URL，
host 侧 8000 从未被接触）；cppcrash/jscrash/appfreeze/FaultLog 全 0（faultlogger 目录
空；freeze/ shell 无权限列出，hilog 扫描补偿）；卸载后 `bm dump` 错误输出与安装前逐
字节相同（bundle 不存在验证）、无残留进程、模拟器保持运行。回填前独立复核：源证据
44 文件 / 4,190,967 bytes 逐文件 SHA-256 全锚定 + 确定性聚合清单 SHA-256
`3ff6f7b5ac951fc4baf9f1a2ec2942afdc71524717fccdd52d2aac52d01a9f09` 重derive 一致，
关键原始产物（安装/卸载输出、PID 行、崩溃计数、时间线）抽查全吻合。诚实边界：无成功
API 数据渲染（模拟器内服务器不可达）、无 tab 栏动画验证、无深层流程（考试查询/设置
保存未执行）、无签名/AGC/Harmony 真机、`see_image` 无文字描述（dumpLayout ground
truth + 截屏留档）、治理「审计日志」区块在折叠线下未直接观测；`production_ready=false`
不变。证据：`docs/evidence/m14-50-harmony-emulator-stage-b/README.md`。

## 前一任务（M14-50 移动端 current-main 冒烟证据回填——已随 PR #131 合并 main；Harmony Stage B 交互验证证据回填由 M14-50 Harmony 接续）

**M14-50 移动端 current-main 冒烟证据回填（docs-only）**：分支/worktree
`m14-50-mobile-smoke-backfill`（分支 `docs/m14-50-mobile-smoke-backfill`）基于 `main@15580f2`（PR #130
merge）。本回合零设备运行、零生产触碰、零代码改动、不 commit/push，只把 supervisor 已于 2026-09-18
完成的移动端双冒烟事实入库（源证据为两个验证 worktree 的 gitignored `.verify/` 目录）。两次冒烟的
验证基线均为 detached `main@b9e8cc8ec7a5e158f1e99468b60b24a27a648c19`（PR #129 merge）；
`b9e8cc8..15580f2` 仅 docs 变更（M14-49 回填 `849f49f` + PR #130 merge），对
`apps/harmony`/`apps/android`/`tools/harmony_release` 区间 diff 为空——移动端源码未变。Harmony
（模拟器 `127.0.0.1:5555` 单目标、无 discovery）：HAP 188,984 bytes、SHA-256
`9d1b9609017f2b10e675c280f2ec04ef003b7b17b3e9591c4d57207e37534acb`（未签名、零签名材料，
`signedness_verified: false`）；device smoke 6/6 命令、崩溃指标全 0（cppcrash/jscrash/appfreeze/
FaultLog）、卸载后 `bm dump` 证实 bundle 不存在、模拟器保持运行；layout 2,708 节点、与 M13-16 语义
对比结构一致（23/26 文本节点字节相同、3 处仅时钟 `08:31`→`11:00`）；与 M13-16 的 HAP 尺寸差异已解释
（source map 有无 + modules.abc 尺寸，`7c0f7c2..b9e8cc8` 无源码 diff）。Android（USB 真机
`EYFBB22923201473` Huawei MGA-AL00）：APK 11,454,463 bytes、SHA-256
`da54763fd63454aaa80f3d00dac1f1bffeec6d534070cd1d9a34bbb89687c570`（与 M13-04/M14-48 归档哈希相同）；
`overall_status=passed`（135.09s）、18/18 阶段、mock 契约 19 expected/0 unexpected/19 total、logcat
FATAL/ANR/本包 crash 全 0（`androidruntime_crash_count=47` 为 uiautomator 诊断噪音）、收尾
`adb reverse --list` 空、App 按物理冒烟 teardown 策略保留。回填前独立复核：HAP/APK 哈希与字节数实测
一致；Harmony 清单 11/11、Android 清单 19/19（含 `summary.json`（工具产物，不入库） SHA-256
`fccca9a20222bbffef6bdb018381c95d77c15ac6d2e05532a010eb5b87740496`）逐条重验全 OK（两清单 CRLF
行尾，核验需 `tr -d '\r'`）；secret 扫描通过。诚实边界：Harmony 仅为模拟器 + 未签名 HAP（无 AGC、
无真实签名、无 Harmony 真机）；Android 仅为 USB 真机 loopback mock 回归口径——均不构成真实
provider / 生产 API / 生产 DB / 云语音检索 LLM / 长稳 / 生产就绪证明；`production_ready=false` 不变。
证据：`docs/evidence/m14-50-current-main-mobile-smoke/README.md`。

## 前一任务（M13-16a Harmony 发布链证据回填——已随 PR #127 合并 main；移动端 current-main 冒烟证据回填由 M14-50 接续）

**M13-16a Harmony 发布链证据回填（docs-only 已执行，待发布/CI/合并）**：分支/worktree
`m13-16a-harmony-release-docs` 基于 `main@6512987`（PR #127 merge）。本回合零代码改动、零设备操作、
零密钥触碰，只把已随 PR #127 合并的 M13-16「Harmony 发布链五阶段 fail-closed 工具」验收事实入库
（源证据为另一验证 worktree gitignored `.verify/m13-16-harmony-release-chain/harmony-emulator-smoke/`（本机证据，不入库），
15 文件 SHA-256 全锚定，原始产物不入 git；证据目录 README 为唯一入库证据文件）。M13-16 feature
commits 共 7 个：`a7553f4` preflight、`10b2c97` release build、`379f6c4` 签名包装、`5ae56e4` 签名校验、
`9f86926` 设备冒烟、`38dca1a` layout 证据加固、`7c0f7c2` sign 路径收敛安全修正；PR CI run
`35295051405` 五项 job（Docker/Release tools/API/Android/Web）全部 success；supervisor 门禁
（`7c0f7c2` 后）：tests/harmony_release 294 passed、compileall 通过、ruff F/E9 通过、git diff
--check 干净。修正版模拟器冒烟：status ok、exit 0、mutation performed、6/6 commands、0 failures、
cleanup ok、bundle uninstalled；layout node_count 2708、53798 bytes、SHA-256
`D56825952B806EDDAC50F1AC794CD4C656C3354E60D91012CC5B883A76147E61`（两份同字节数 layout 快照哈希
不同，仅 `05_corrected_layout` 与运行 JSON 及锚定哈希一致）；HAP unsigned、452446 bytes、SHA-256
`6389C7DF066635CCF274D27F918FC610963400AFD9871402D7EFE3DDABBC07E4`。诚实边界：仅 Harmony 模拟器
`127.0.0.1:5555` + 未签名 HAP——无 AGC 材料、无真实签名、无 Harmony 真机；签名凭据仅环境变量传入、
从不序列化，但 hap-sign-tool argv 协议在子进程存活期间可对本地进程列表暴露传入值（如实记录）；CI
五项结果不扩大为 Harmony 远端验证；`production_ready=false` 不变。剩余生产阻塞：AGC 材料、真实签名、
Harmony 真机；其后：WORM 离线第二副本、定时归档、provider 冒烟外部配置处理、浸泡/真实负载、发布
就绪评审与切换。证据：`docs/evidence/m13-16-harmony-release-chain/README.md`。

## 前一任务（M14-48 Android USB 真机回归验证证据回填——已随 PR #126 合并 main；Harmony 发布链证据回填由 M13-16a 接续）

**M14-48 Android USB 真机回归验证证据回填（docs-only 已执行，待发布/CI/合并）**：分支/worktree
`m14-48-android-physical-regression-record` 基于 `main@1b35145`（PR #125 merge）。本回合零代码改动、
零设备操作、零生产触碰，只把 2026-09-17T23:51Z–23:56Z（UTC）完成的 Android USB 真机回归验证
（验证-only）事实入库（源证据为另一验证 worktree gitignored `.verify/m14-48-android-physical-regression/`（本机证据，不入库），
REPORT.md + r1/r2 运行产物；截图、XML dump、原始日志与 mock 日志均不入 git）。验证基点为
`main@c817ade`（验证分支头 = 基线，零新 commit），与本回填基点间仅 docs 变更，Android 代码面一致——
APK 11,454,463 bytes、SHA-256 `da54763f…c570` 与 M13-04 归档逐字节一致，构建可复现。设备 Huawei
MGA-AL00（Android 10，720x1600，serial `EYFBB22923201473`，运行时 `device` 态）。r1 宿主端口冲突
失败安全：`--port 8000` 因 `WinError 10013`（宿主回环 8000 被用户进程 PID 23940 占用，按边界未停止
该进程）exit 1、证据保留、**零设备副作用**（bind 失败于 server 构造期，wait-device/reverse/install
均未执行）；换 `--port 8100` 后 r2 全绿——`overall_status=passed`（142.5s）、**18/18 stage 全 passed**、
mock 契约 **19 expected / 0 unexpected / 19 total**（与 M13-04 r3 请求形态一致，零写方法，audit
query_keys 精确 `["limit"]`）、logcat **FATAL 0 / ANR 0（词边界）/ 本包 crash 0**（AndroidRuntime
52 行为 uiautomator 工具进程 D 级诊断计数，非崩溃，与 M13-04 口径一致）、收尾 `adb reverse --list`
为空、`pm clear` 已执行、App 保留（versionName 0.1.0，同 M13-04 口径）。最终判定 **PASS（8/8，#6
error/recovery 附条件）**——附条件依据：直接验证的是环境层（r1 端口冲突失败安全 + 换端口恢复），
App 内异常分支本轮未触发、仅由 M13-04 r1/r2 历史证据与 `tests/android_smoke` 单测基线（285 passed）
间接覆盖。诚实边界：**仅代表 loopback mock 冒烟口径通过**——mock 只绑宿主 `127.0.0.1` + `adb reverse`
通道，不构成真实 provider / 生产 API / 生产 DB / 云语音检索 LLM 的通过证明；真机 USB 存在掉线史
（M13-04 r1），本轮 r2 未发生；单次验证 ≠ 长期稳定；`production_ready=false` 不变。证据：
`docs/evidence/m14-48-android-physical-regression/README.md`。

## 前一任务（M14-47 生产 web 容器浏览器验收证据回填——已随 PR #125 合并 main；Android USB 真机回归验证证据回填由 M14-48 接续）

**M14-47 生产 web 容器浏览器验收证据回填（docs-only 已执行，待发布/CI/合并）**：分支/worktree
`m14-47-production-web-container-acceptance` 基于 `main@c817ade`（PR #124 merge）。本回合零生产触碰、
零 Docker 操作、零代码改动，只把 supervisor 已于 2026-09-18 完成的生产 web 容器只读浏览器验收事实入库
（源证据主仓 gitignored `.verify/m14-47-production-web-container-acceptance/`（本机证据，不入库），4 截图 +
ACCEPTANCE-REPORT.md + MANIFEST.txt，全部 5 文件 SHA-256 回填前 certutil 逐文件复核 5/5 一致）。
验收对象（只读，未重建/未重启/未重配置）：容器 `aios-m14-03-production-rehearsal-web-1`
（ID `5be2e19db2e7…94e3`，与 M14-46 时点同 ID；image `aios/web:m14-05-security`，Docker image
`sha256:793060d…5fc2`，healthy）。验收窗口 04:56–05:02 +08:00：HTTP `/` 200（17759 bytes）、`/login`
200（16170 bytes）；API `http://127.0.0.1:8000/health` 200（健康端点为 `/health`，非
`/api/v1/health`）；真实 Chromium 桌面 `/` 与 `/login` 均完整渲染（标题、导航、登录表单），
pageerror 双 0；匿名 `GET /api/v1/auth/me` 401（预期，无会话）；单次冷加载 404 资源消息未复现、
不计入判定；mobile 390×844 `/` 与 `/login` 均 200、渲染、pageerror 0、无水平溢出。诚实边界：
仅覆盖 desktop+390px 匿名 `/`/`/login` 直接渲染，不含认证后流程/其他宽度/跨浏览器/真实负载；web 仅
绑定 loopback `127.0.0.1:3011`（`192.168.8.3` 为 LiveKit media 绑定，非 web）；不隐含 provider
smoke；WORM 离线第二副本/定期归档/长稳就绪开放；休眠并行 compose 项目未删除；LAN IP 静态假设；
release/cutover 未批；`production_ready=false` 不变。证据：
`docs/evidence/m14-47-production-web-container-acceptance/README.md`。

## 前一任务（M14-46 postgres/redis compose 标签受控调和证据回填——已随 PR #124 合并 main；生产 web 容器浏览器验收证据回填由 M14-47 接续）

**M14-46 postgres/redis compose 标签受控调和证据回填（docs-only 已执行，待发布/CI/合并）**：分支/worktree
`docs/evidence/m14-46-compose-label-reconcile` 基于 `main@a54e1e58`（PR #123 merge）。本回合零生产触碰、
零 Docker 操作、零代码改动，只把 supervisor 已于 2026-09-18 完成的 postgres/redis compose
标签受控调和事实入库（源证据主仓 gitignored `.verify/m14-46-compose-label-reconcile/`（本机证据，不入库），
26 文件 + MANIFEST SHA-256 `501edd6b…` 锚定）。根因：postgres/redis 容器的
config-file/working-dir 不可变标签指向已删除 m14-06 worktree 的 infra 路径——但
无行为/配置漂移（变更前 dry-run 六容器零 Recreate，config hash 与主仓 compose 对齐）。
调和（04:45–04:46 +08:00 两次连续受控操作，先 postgres 后 redis）：变更前 PostgreSQL
自定义备份 70861 bytes / SHA-256 `8E4F27EA…`；主仓 compose `up -d --no-build
--no-deps --force-recreate`（显式 `-p aios-m14-03-production-rehearsal` +
`--profile local`，不加 `--renew-anon-volumes`）→ postgres `f928410e404e…`、
redis `6006a4c551e1…` 均 healthy、标签改指主仓；postgres 命名卷与 redis 匿名卷
`2d88095b8c2e…` 前后同 ID（数据保留）；api/web/minio/livekit 容器 ID 逐一不变，
六容器终态 healthy；最终 dry-run 零 Recreate、compose ls 仅主仓 compose 在列。应用面：
API /health 200 前后一致、unknown-user login probe 预期 401、临时表事务
create/insert/select/rollback 全过、redis PONG。诚实边界：休眠并行 compose 项目未删除；
不隐含 provider smoke；生产 web 容器未经浏览器验收；WORM 离线第二副本/定期归档/长稳
就绪开放；LAN IP 静态假设；release/cutover 未批；`production_ready=false` 不变。证据：
`docs/evidence/m14-46-compose-label-reconcile/README.md`。

## 前一任务（M14-45 LiveKit 主仓库受控恢复证据回填——已随 PR #123 合并 main；compose 标签受控调和证据回填由 M14-46 接续）

**M14-45 LiveKit 主仓库受控恢复证据回填（docs-only 已执行，待发布/CI/合并）**：分支/worktree
`m14-45-livekit-main-recovery` 基于 `main@0185a0f`（PR #122 merge）。本回合零生产触碰、
零 Docker 操作、零代码改动，只把 supervisor 已于 2026-09-18 完成的 LiveKit 受控恢复与
真实浏览器验收事实入库（源证据主仓 gitignored `.verify/m14-44-livekit-main-recovery/`（本机证据，不入库），
15 文件 MANIFEST SHA-256 全量锚定）。根因：旧 livekit 容器 `49935f127ca0…` bind-mount
指向已删除 M14-38 worktree 的 YAML 路径（源路径变目录）→ OCI "not a directory"
ExitCode 127、7880/7881 无监听（API /health 200）。恢复（04:25:09–04:25:10 +08:00 单次
受控操作）：主仓库 compose `up -d --no-deps --force-recreate livekit`（显式
`-p aios-m14-03-production-rehearsal` + `--profile local`，仅重建 livekit）→ 新容器
`4aa604546c80…` healthy、挂载改指主仓库 regular file、LAN IP `192.168.8.3` 上
TCP 7880/7881 + UDP 7882-7892 全 13 条发布，api/web/postgres/redis/minio 容器 ID 逐一
不变。真实浏览器 default 模式验收 verdict=passed 13/13（token/connect/data/mic/cleanup、
DOM 无 JWT、console 零错误、`ws://192.168.8.3:7880`）。诚实边界：生产 web 容器未重建
未直接测试；LAN IP 静态、DHCP 变更仍是风险；postgres/redis label drift 未解决；不隐含
任何 provider smoke pass；`production_ready=false` 不变。证据：
`docs/evidence/m14-45-livekit-main-recovery/README.md`。

## 前一任务（M14-44 审计锚点 WORM 真实执行记录——已随 PR #122 合并 main；LiveKit 主仓库恢复证据回填由 M14-45 接续）

**M14-44 审计锚点 WORM 真实执行记录（docs-only 已执行，待发布/CI/合并）**：分支/worktree
`docs/m14-44-audit-worm-execution-record` 基于 `main@9c21311`（PR #121 merge）。
本回合零生产触碰，只把 supervisor 已完成的真实 MinIO Object Lock 归档事实入库。
PR #121 feature head `456181e` 的 CI run `35262666887` 与合并后 main CI
run `35263086947` 均 5/5 SUCCESS。真实执行链：preflight 于
`2026-09-17T19:08:57Z` pass；archive 于 `19:08:58Z` pass、`created=true`；
verify 于 `19:09:09Z` pass、`worm_verified=true`、problems=[]。源锚 354
bytes，SHA-256 `d2bfd877aa94632e6f68932a4d4bef8d963a6eb61aca12de6429c5fb7873aa4e`；
对象写入专用 bucket `aios-audit-worm`，key 为
`audit-anchor/<sha256>/audit-anchor.jsonl`，version
`dc704b8d-6ebd-4acb-adb2-2135f89bb703`，`COMPLIANCE` 保留至
`2036-09-17T19:10:00Z`。原业务 bucket `aios-objects` versioning/Object Lock
均 disabled且未修改。Windows 工作区 CRLF 造成 tracked 锚文件显示 355
bytes / SHA-256 `4a292f…`；Git blob 与 `.verify` 源文件仍为 354 bytes /
`d2bf…73aa`，与 WORM 对象一致，不是归档漂移。诚实边界：未做破坏性
delete/overwrite 探针；离线介质第二副本、定期归档调度、provider smoke、
release/cutover 审批、长稳剩余面与 AGC 签名链仍开放；
`production_ready=false` 不变。证据：
`docs/evidence/m14-44-audit-worm-execution/README.md`。

## 前一任务（M14-43 审计锚点 WORM/对象锁归档工具——真实执行已由 M14-44 收口）

**M14-43 审计锚点 WORM/对象锁归档工具（开发切片，零真实 WORM 执行）**：分支/worktree
`ops/m14-43-audit-worm-archive` 基于 `35c0875`（M14-42 入库 commit），本 Claude 开发
回合独占 worktree、单 local commit、不 push——交付 `tools/ops/audit_anchor_archive.py`
（单文件纯标准库 + boto3 懒导入；S3Client/FS/Clock/env 全注入）+
`services/api/tests/test_audit_anchor_archive.py`。三命令 preflight/archive/verify 全部
fail-closed（exit 0/2）：锚链校验与 M14-42 生产端同契约；确认短语 +
COMPLIANCE-only + tz-aware 严格未来 retain-until 三道参数门（fractional 秒合法——
报告 canonical UTC 表示保留非零微秒，archive→verify 精确往返）；内容寻址 key
`audit-anchor/<sha256>/audit-anchor.jsonl`；新对象恰好一次条件创建 put（显式
`if_none_match="*"` 经注入协议传递、仅在真实适配器边界映射为 PutObject
`IfNoneMatch="*"`——head 判不存在后被并发抢占时服务端拒绝，fail-closed 绝不覆盖竞态
写入）；已存在对象绝不覆盖（字节/retention 不符 fail-closed）；verify 按
sidecar 哈希 + 报告绑定当前调用事实 + 记录 version 定向逐字节核验；报告名防碰撞
（每份报告名带 `secrets.token_hex(16)` CSPRNG 随机后缀——32 位小写 hex = 128
bits，同 command 同秒并发撞名概率约 2**-128；探测与写入非原子，属概率性抗碰撞
而非全局互斥；存在性探测循环含孤儿工件也判碰撞、兜底递增 `-2`/`-3`，绝不覆盖
既有报告证据）；S3 API 白名单六类只读/put（源码契约测试锁定无 delete/copy/bucket-config），
凭据只认环境变量且值绝不入报告。supervisor Review Round 1（11 项）+ Round 2
（3 项：fractional retain-until、报告名防碰撞、条件创建强化）全部落实。验证：
聚焦套件 **151 passed**（canonical venv 0.28s）、邻居回归
`test_audit_chain_anchor.py` + `test_release_readiness.py` 90 passed / 3 skipped、
ruff / py_compile / `git diff --check` / diff secret 扫描干净。**零真实 WORM 归档
执行**：未连接任何真实 S3/MinIO、未触碰生产——真实 preflight/archive/verify 由
supervisor 在获准窗口进行；`pass` 不等于 production ready，
`production_ready=false` 不变。证据：`docs/evidence/m14-43-audit-worm-archive/README.md`。

## 前一任务（M14-42 生产审计链初始锚定记录——docs-only 已闭环；审计锚点 WORM 归档工具由 M14-43 接续）

**M14-42 生产审计链初始锚定记录（docs-only，零代码/零测试/零生产操作）**：分支/worktree
`docs/m14-42-audit-anchor-record` 基于 `origin/main@8172229`（PR #119 merge），本 Claude
开发回合独占 worktree、单 local commit、不 push/不建 PR/不动远程——只把 supervisor 已于
2026-09-17 执行的生产审计链初始锚定事实入库（源证据主仓只读 gitignored
`.verify/artifacts/m14-42-audit-chain-anchor/`（本机证据，不入库），工具为已在 main 的 M10-06
`services/api/app/ops/audit_chain_anchor.py`，Alembic `0027_audit_chain` 生产 current==head）。
事实链（supervisor 执行，UTC）：**02:28:14Z dry-run valid**——DB 链 0 entries / 0 audit
rows（全零 genesis），提案 sequence 0 创世锚、未写入；**02:28:50Z `--yes` 写入**库外锚文件
（生产侧 `/tmp/aios-audit-anchor.jsonl`）——anchor_hash
`59c672b9be0ea82dddd0d01e2f899b217674a4796b4f91f2381900e0af627c02`（anchored_at
`2026-09-17T02:28:50.131481+00:00`，schema_version 1 / sha256 / head 与 previous 均为
genesis 全零常量）；**02:29:48Z production-preflight post-migration 只读复核 5/5 pass、
0 fail / 0 pending / 0 not_configured**（exit 0，工件 generated_at
`2026-09-17T02:30:16.065512+00:00`）——db-connect postgresql/ai_learning_os、alembic
current==head==`0027_audit_chain`、audit-chain 只读校验 valid（0/0）、**治理三项计数均为
0**（unowned_non_seed_papers / course_generation_null_owner_drafts /
variant_question_null_owner_drafts）、audit-anchor verify-only up-to-date（1 锚点，DB head
与最后锚点一致）；写入后 verify-only 复核 problems=[]、proposed_anchor=null。入库证据：
`docs/evidence/m14-42-audit-chain-anchor/audit-anchor.jsonl` **原样复制**（354 bytes，
SHA-256 `d2bfd877aa94632e6f68932a4d4bef8d963a6eb61aca12de6429c5fb7873aa4e`，仅
schema/algorithm/sequence/hash/time 字段无敏感值）+ 同目录 README（事实表 / 只读验证
口径 / 结论边界；verify-only.json 与 production-preflight.json 留 gitignored 不入库）。
诚实边界：本回合零生产操作，只记录 supervisor 已执行事实；**tracked anchor + merge
commit 只能作为 Git 库外见证 / 哈希存证，不等同严格 WORM / 对象锁 / 离线介质，专项
归档仍开放**；provider 冒烟与发布审批仍未完成；`production_ready=false` 不变。证据：
`docs/evidence/m14-42-audit-chain-anchor/README.md`。

## 前一任务（M14-41 MinIO 生产卷属主采纳工具——生产采纳已闭环，已随 PR #118 合并 main `5bc74c4`；生产审计链初始锚定记录由 M14-42 接续）

**M14-41 MinIO 生产卷属主采纳工具（生产采纳已闭环）**：分支/worktree `ops/m14-41-minio-volume-adoption`
单一本地提交——纯标准库 CLI `tools/ops/minio_volume_adoption.py` 交付
plan/execute/rollback 三阶段：属主迁移 root → uid 1000（方向固定）；chown 前强制
tar + SHA-256 + manifest 备份；rollback 先校验备份工件与镜像 ID（不符即拒绝）再
恢复；仅 MinIO 容器被变更，其余五容器只读基线采集；一次性 helper 容器
`--user 0:0` + 最小化挂载；停止容器前 compose/env 元数据门禁（--env-file +
--profile local）；argv token 白名单（未知参数一律拒绝）。验证：卷采纳套件 106 +
镜像采纳套件 127 + Codex 合并 233 passed，ruff/py_compile/diff-check 干净。开发
全程零 Docker/零生产（mock 契约测试）。**生产采纳（2026-09-17）**：已随 **PR #118
合并 main `5bc74c4`**（合并前跨平台测试修正，PR CI run `35172658746` 五 job 全部
通过；本地 Windows 卷+镜像组合测试 233 passed）；合并后 main 真实 `plan` exit 0；
真实 `execute` stamp `20260917-020446` 于 2026-09-17T02:05:03Z 判定 pass——root
普查迁移为 uid 1000，备份 `minio-data-backup-20260917-020446.tar`（57344 bytes，
SHA-256 `c56298300087f1493f59c257f9f65206231aca10c82a4c7f35a6f3806f8a38b8`，
tar/.sha256/.manifest/report 工件齐备），MinIO 以容器 `8e4f3d855ffb` 重建（本地
pin 镜像 `sha256:0f1c79afdb0b5fcdd49e385c46bca065f97cdd89917522593b84436a2e61bcd6`）
并 healthy，API `b3e62b355703`/Web `5be2e19db2e7`/LiveKit `49935f127ca0`/Postgres
`d17d5a93a079`/Redis `89f3ed0fd02a` 容器 ID 不变且 healthy；采纳后 M14-40
preflight stamp `20260917-020606` 全部检查通过（采纳边界解除）；采纳后
`production_recovery --dry-run`（合并后 main）exit OK——compose config OK、pin 9/9、
六服务 healthy、健康栈跳过 up、FunASR/CosyVoice managed-running health 200 且未
触碰。诚实边界：rollback 未在真实生产演练（仅契约测试覆盖）；execute pass 与
preflight pass 不等于 production_ready；`production_ready=false` 不变。证据：
`docs/evidence/m14-41-minio-volume-adoption/README.md`。

## 前一任务（M14-40 MinIO 本地镜像采纳预检工具——真实 build/smoke/preflight 已闭环，生产卷属主迁移由 M14-41 接续）

**M14-40 MinIO 本地镜像采纳预检工具（build/smoke/preflight 三模式）**（分支 `ops/m14-40-minio-local-adoption` 基于 `main@0e4f5c5`（PR #116 merge），本 Claude 开发回合独占 worktree、单 local commit、不 push/不建 PR/不动远程；零 Docker/零生产操作。背景：M14-39 收口了「健康栈误报恢复失败」并把缺镜像阻塞提前为可见拒绝，但其诚实边界「minio 自建镜像仍未本机构建/采纳」未解决——本回合交付采纳预检工具 `tools/ops/minio_image_adoption.py`（纯标准库）+ 契约测试 `services/api/tests/test_minio_image_adoption.py`（120 项）。三模式（build/smoke/preflight）各默认 plan（零执行，只出计划与报告），真实执行需 `--execute` + 模式专属精确确认短语（`EXECUTE MINIO IMAGE BUILD` / `EXECUTE MINIO IMAGE SMOKE` / `EXECUTE MINIO PREFLIGHT`，一字不差，缺一或近似即拒绝且零副作用）：**build**=恰好一次 `docker build`（只构建 compose 锚定 `aios/minio:RELEASE.2025-10-15T17-29-55Z`，pin commit `9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a` 代码四处交叉锁定并与 compose `image:` 锚点契约测试互锁；可选 `AIOS_MINIO_BUILD_HTTPS_PROXY` 仅接受 socks5h/socks5/http/https + host[:port]、端口语义校验 1–65535，只向构建传 Docker 预定义 `HTTPS_PROXY` build arg——零 GOPROXY/Dockerfile/pin 改动）；**smoke**=严格 `aios-m14-40-` 前缀生成式一次性容器/卷名 + loopback 19000/19001（忙端口/名字冲突在任何副作用前 fail-closed）+ uid 1000 数据探针 + finally 精确清理恰两名（清理失败即冒烟整体失败）+ env 只用仓库公开 compose dev 占位值（绝不读取 env secret，含 `infra/env.production-recovery`）（本机证据，不入库）；**preflight**=只读生产盘点（镜像元数据与运行时 uid/版本、compose/Dockerfile 锚点、六容器健康、生产卷 driver/size/递归 UID 普查——卷探针恒 `:ro` 挂 `/probe` 入 `--network none` 一次性 `--rm` helper 容器逐次移除，绝不写生产卷），采纳判定 fail-closed：镜像缺失、user/entrypoint/version 不符、卷属主非 uid 1000 或普查不确定、栈非全健康 → adoption=blocked，仅全部通过才 adoption=pass。全局安全边界：`--project` 仅 `aios-m14-03-production-rehearsal`；生产面严格只读（docker version / image inspect / inspect / volume inspect——零 compose mutation/pull/stop/restart/remove/exec、零 env secret 读取、零生产卷写）；每个 docker argv 必须匹配固定结构白名单，任何偏离在执行之前拒绝；报告 schema v1 JSON+Markdown 落 gitignored `.verify/artifacts/m14-40-minio-image-adoption/`（本机证据，不入库）；退出码统一 0 成功 / 2 一切失败（fail-closed，门禁拒绝与真实执行失败同码）。真实构建尝试（如实入档）：2026-09-16T12:51:06Z 无代理直接构建 468.7s 后于 Go module 拉取阶段失败（proxy.golang.org 多模块 connection refused，docker build rc=1——证据 gitignored `.verify/artifacts/m14-40-minio-image-adoption/build-20260916-125106.json/.md`）（本机证据，不入库），由此引入显式代理重试路径；代理构建、一次性冒烟、真实只读 preflight、生产前后容器 ID 证据、push/PR/CI 均待 supervisor 执行，本回合一律未做、不宣称通过。验证：Stage 1 全量 services/api **3045 passed / 33 skipped**；Stage 1b 聚焦采纳套件 **120 passed**；Stage 2 邻居复验（test_minio_selfbuild + test_production_recovery + test_compose_profiles + test_backup_drill）**91 passed / 3 skipped**；ruff check / py_compile（两代码文件）、`git diff --check`、diff secret 模式扫描、代理端口范围（1–65535）穷尽检查——全部通过。诚实边界：**adoption=pass 仍不等于生产就绪**，全局 `production_ready=false` 不变；本回合不把自建镜像采纳进生产、零数据迁移——后续受控任务：minio-data 卷 root → uid 1000 一次性迁移（M14-13 生产采纳注记），再 `up -d --no-build` 固化。**修正回合（2026-09-17，基于已接受提交 f8685a4 追加第二个 local commit，零 Docker/零生产操作）**：supervisor 代理构建成功后真实 smoke 暴露两项缺陷且清理成功——①二进制 `--version` 打印 `DEVELOPMENT.GOGET`（commit 正确）：初版 Dockerfile 只注入 cmd.Version/cmd.CommitID，而 CLI `--version` 打印的是 cmd.ReleaseTag（未注入即回退上游默认）→ 补注入 `-X github.com/minio/minio/cmd.ReleaseTag=${MINIO_RELEASE}`（同一 pin）+ selfbuild 契约新增 ReleaseTag 注入断言；②Windows loopback 对未绑定 127.0.0.1:19000/19001 的探测回 TimeoutError 而非 ConnectionRefusedError，`smoke_ports_free` 旧口径（仅 refused 算空闲）恒误拒 → 改为仅真实 HTTP 响应计占用（refused/timeout/http-error 放行——后续 `docker run -p` 端口绑定是权威裁决，失败即 finally 清理），采纳契约测试补 Windows timeout 形态回归。修正回合复验：采纳套件 **125 passed**；selfbuild 套件 **22 passed**；邻居复验（selfbuild + production_recovery + compose_profiles + backup_drill）**92 passed / 3 skipped**；ruff/py_compile/`git diff --check`/diff secret 扫描全过。修正后 supervisor 重建镜像、重跑 smoke、真实 preflight、生产采纳、push/PR/CI 均待执行，不宣称通过。**修正回合 2（2026-09-17，基于已接受提交 7f4c6b2 追加第三个 local commit，零 Docker/零生产操作）**：supervisor 用修正后 Dockerfile 三次重建均败于 `wget: bad address 'codeload.github.com'`（报告 build-20260916-164346/-164601/-164823，gitignored）——诊断：BuildKit RUN 层 DNS 不稳定（普通 Docker 容器 DNS 可解）+ BusyBox wget 无视 HTTPS_PROXY（无 HTTP CONNECT 支持）；探针 Docker 内建代理 `http://http.docker.internal:3128` 对 CONNECT codeload.github.com:443 返回 `HTTP/1.0 200 OK`——代理路径可用，缺的只是代理感知下载器。修正（`infra/minio/Dockerfile` 仅换源码下载这一步）：BusyBox wget → builder 阶段内现场编译的纯标准库 Go fetcher（printf 内联落盘 `/fetch/main.go`+最小 go.mod，本 builder 已 pin 的 go 编译；net/http 默认 transport = `http.Get`，Proxy 即 `ProxyFromEnvironment`——HTTPS 经 HTTP CONNECT 出代理且由代理侧解析目标域名，绕开 BuildKit RUN 层 DNS）；供应链面零变化：同一不可变 `MINIO_SOURCE_URL`、仍校验 HTTP 200、仍写同一 `minio-src.tar.gz`、仍 BusyBox tar 解压、临时源码包与 `/fetch` 一并删除，零 apk add/git/curl/GOPROXY 改动/新增上游源，Version/ReleaseTag/CommitID 注入不变；selfbuild 契约同步（22→24 项：fetcher 调用形态 + 代理感知 fetcher 契约 + 指令面零 apk/curl/git/wget/GOPROXY 契约）。修正回合 2 复验：采纳套件 **125 passed**（工具无需改动——其 `HTTPS_PROXY` build arg 此前只作用于 Go module 拉取，现在同样作用于源码 fetcher，测试未暴露真实契约缺口）；selfbuild 套件 **24 passed**；邻居复验（selfbuild + production_recovery + compose_profiles + backup_drill）**94 passed / 3 skipped**；ruff/py_compile/`git diff --check`/diff secret 扫描全过。修正后 supervisor 代理重建镜像、重跑 smoke、真实 preflight、生产采纳、push/PR/CI 均待执行，不宣称通过。**修正回合 3（2026-09-17，基于已接受提交 eab02cc 追加第四个 local commit，零 Docker/零生产操作）**：修正回合 2 的代理感知 fetcher 上两次真实重建（build-20260916-171833/-171935）败于新源码 fetch RUN——plain-log `fetch: ... static system HTTPS proxy http://127.0.0.1:7892 ... dial tcp 127.0.0.1:7892: connectex: ... refused`：fetcher 读到宿主残留 host-loopback 死代理而非操作者显式代理；诊断性 pinned-builder RUN 同时传大写 `HTTPS_PROXY` + 小写 `https_proxy`（均 = http://http.docker.internal:3128）证实两 env 均可注入——根因：工具只传 Docker 预定义大写 `HTTPS_PROXY`，BuildKit 可保留/注入小写 `https_proxy`，Go `ProxyFromEnvironment` 可优先小写 → 死代理胜出、显式代理被架空。修正（`tools/ops/minio_image_adoption.py` 唯一行为面）：显式代理值确定性双写 `--build-arg HTTPS_PROXY=<值> --build-arg https_proxy=<值>`（先大写后小写、同值各恰一次），argv 白名单收紧为该唯一形态（只写大写/只写小写/顺序颠倒/单侧值漂移/同大小写重复一律拒），无 env 时零代理 arg 不变；采纳契约 125→**127 项**（run_build 精确 argv 改双写 + 小写覆盖真实失败回归）。复验：采纳套件 **127 passed**；selfbuild 套件 **24 passed**（无改动）；邻居复验（selfbuild + production_recovery + compose_profiles + backup_drill）**94 passed / 3 skipped**；ruff/py_compile/`git diff --check`/diff secret 扫描全过。修正后 supervisor 以双写代理重建镜像、重跑 smoke、真实 preflight、生产采纳、push/PR/CI 均待执行，不宣称通过。**supervisor 真实执行结果（2026-09-16/17，docs-only 记录回合 = 第五个 local commit，零代码/零测试改动、零 Docker/零生产操作）**：双写代理修正后三模式真实闭环——**build 成功**（`build-20260916-202017`：207.8s，镜像 image Id `sha256:0f1c79afdb0b5fcdd49e385c46bca065f97cdd89917522593b84436a2e61bcd6`，走既有 `AIOS_MINIO_BUILD_HTTPS_PROXY` 显式 socks 代理路径、零 GOPROXY 改动；镜像元数据独立 inspect 复核 User=minio:minio、Entrypoint=/usr/bin/minio、版本 RELEASE.2025-10-15T17-29-55Z + pin commit——三轮修正缺陷面全部闭环验证）；**smoke 成功**（`smoke-20260916-202401`：cluster_health_200 / uid1000_data_probe / version_reports_pin / cleanup_ok 全 true，零 aios-m14-40 残留）；**preflight 完成**（`preflight-20260916-202419`：本地镜像/user/entrypoint/运行时 uid/版本/compose+Dockerfile 锚点全 ok，六容器栈 6/6 healthy；**adoption=blocked**——唯一且如预期的阻塞原因：既有生产卷 `minio-data` 属主递归普查 uid 集合 = `0`（root），需后续受控切片先备份、再 root→uid 1000 一次性迁移后方可采纳）。边界不变：M14-40 **不把镜像采纳进生产、不做任何数据迁移**；下一步受控切片 = 备份 + 卷属主迁移 + `up -d --no-build` 固化采纳；push/PR/CI 待执行；`production_ready=false` 不变。证据：`docs/evidence/m14-40-minio-local-image/README.md`。）

## 前一任务（M14-39 production_recovery 健康栈跳过 up + up 前本地镜像预检——已随 PR #116 合并 main `0e4f5c5`；其「minio 自建镜像仍未本机构建/采纳」诚实边界由 M14-40 以采纳预检工具接续）

**M14-39 production_recovery 健康栈跳过 up + up 前本地镜像预检（恢复边界固化）**（分支 `fix/m14-39-recovery-minio-preflight` 基于 `main@7f1fe91`（PR #115 merge），本 Claude 开发回合独占 worktree、单 local commit、不 push/不建 PR/不动远程。背景：生产彩排栈 `aios-m14-03-production-rehearsal` 六容器均 healthy，而本机缺 M14-13 起的自建镜像 `aios/minio:RELEASE.2025-10-15T17-29-55Z`（compose 本地构建锚点，registry 不可拉取）——旧 dry-run 语义在 pin 9/9 后无条件 `compose up -d --no-build --dry-run`，计划 Recreate api/livekit/minio 并因缺镜像 rc=1，把「栈已健康」误报为恢复失败（M14-23 起既有阻塞、M14-38 明示的诚实边界）；手工验证过 no-recreate+pull never 可 rc=0 但会隐藏计划重建，不采纳。修复（零生产 env 变更、零 secret 读取/输出、PIN_KEYS 九键与 pin 语义零改动）：① pin 通过后、up 前只读 stack health 快照（`compose ps --format json`）——六服务全部 healthy/running 时 dry-run 与 enforce **一致跳过 compose up**（明确输出健康栈无需 up，继续语音调和与最终判定；startup recovery 恢复健康、不做部署/config drift 收敛，拓扑变更由 M14-38 `livekit_lan_cutover.py` 显式执行）；② 六服务缺失或不健康时保留原唯一 up 语义 `up -d --no-build`（dry-run 附加原生 `--dry-run`）——不加 `--no-deps`、不加 `--no-recreate`、不隐藏漂移（恢复路径整栈 up 口径，与 M14-38 cutover 最小范围重建分工）；③ up 前只读本地镜像预检（仅 up 路径触发）：`LOCAL_BUILD_IMAGE_REFS`（现仅 aios/minio:<RELEASE>，与 compose `image:` 锚点契约测试交叉锁定）逐个 `docker image inspect`（零 pull/build/stop/restart；探测失败同样按缺失）——缺失且栈非全健康 → 输出固定词汇 `minio-local-image-missing` 并在 up 之前 fail-closed（enforce 立即退出 1、dry-run 退出码镜像 enforce 拒绝；绝不 pull/build，缺镜像=人工在获准窗口构建后重试）；④ 健康栈跳过 up 即不触发预检（本机缺镜像+栈健康 → dry-run 绿灯）。实现保持单文件纯标准库 + Runner/RunLog 注入风格；新增 `stack_health_gaps` 单一判定口径（`wait_stack_healthy` 复用）；M14-38 `compose_up_limited` 的 `up -d --no-build --no-deps api livekit` 语义与九键复用面零改动。TDD：先 RED（8 项新契约测试失败实证）后 GREEN——`test_production_recovery.py` +10 项：全健康跳过 up（dry-run/enforce 双模式）、非全健康唯一 up 语义（argv 恰 `up -d --no-build[--dry-run]`，`--no-deps`/`--no-recreate`/`--build` 均不在）、MinIO 缺镜像+栈非全健康 fail-closed（双模式，零 up 构造）、健康栈+缺镜像仍 OK、健康快照只读（唯一 `compose ps --format json`）、预检只读+固定词汇、预检常量与 compose 锚点交叉锁定、`stack_health_gaps` 纯函数、M14-38 九键/导出复用面不回归；既有 e2e 按新语义收窄（绿灯=跳过 up；up 失败路径预制非健康栈）；源码契约测试扩展禁词（`--no-deps`/`--no-recreate`/pull/build）。真实验证（全程只读）：验证前后 `docker ps` 生产六容器 ID/时长/状态完全不变（api `b3e62b355703`/web `5be2e19db2e7`/livekit `49935f127ca0`/postgres `d17d5a93a079`/redis `89f3ed0fd02a`/minio `04e7d898bb40`，全 healthy、时长自然增长零重启）；主仓 venv 于本 worktree 真实执行 `production_recovery.py --dry-run --env-file <主仓 infra/env.production-recovery>` **exit 0**——pin 9/9、六服务健康快照、健康栈无需 up（零 up 构造，旧语义同栈将在 pin 9/9 后因缺镜像 rc=1）、funasr/cosyvoice unmanaged-running health=200 → leave、最终 OK（日志 gitignored `artifacts/recovery/recovery-20260916-192131.log`）；另只读实证本机确缺 `aios/minio:<RELEASE>` 镜像（No such image）。聚焦 `test_production_recovery.py + test_livekit_lan_cutover.py` **92 passed**（63+29，0.35s）；全量 services/api **2929 passed / 0 failed / 33 skipped**（3:42）；`ruff check` 三改动文件 All checks passed；`py_compile` 通过；`git diff --check` 干净；diff secret 扫描 0 真实凭据命中。诚实边界：minio 自建镜像仍未在本机构建/采纳（预检只把失败提前为可见拒绝——栈真实非全健康需重建 minio 时仍 fail-closed，需人工构建镜像并做 minio-data 卷 root→uid1000 迁移（M14-13 生产采纳注记），本回合零执行）；`minio-local-image-missing` 真实 Docker 路径未在本机触发（触发需制造非全健康栈，绝不为之；FakeRunner 契约测试双模式覆盖）；enforce 真实执行未做（本回合只读 dry-run；健康跳过分支与 dry-run 同码路径、契约测试双模式锁定）；不构成 `production_ready=true` 依据，全局 `production_ready=false` 不变。证据：`docs/evidence/m14-39-recovery-healthy-skip/README.md` + gitignored `artifacts/recovery/recovery-20260916-192131.log`。）

## 前一任务（M14-38 LiveKit LAN cutover 生产收口——已随 PR #115 合并 main `7f1fe91`；其「production_recovery --dry-run 仍被 MinIO 缺镜像阻塞」诚实边界已由 M14-39 收口）

**M14-38 LiveKit LAN cutover 生产收口（验收工具信令探测修复 + 恢复路径九键拓扑防漂移 + cutover/rollback runbook 工具）**（分支 `ops/m14-38-livekit-lan-cutover` 基于 `main@902dca2`（PR #114 merge），本 Claude 开发回合独占 worktree、单 local commit、不 push/不建 PR。背景：M14-37 把 LAN 绑定以能力形态交付后，supervisor 已于 2026-09-16 真实执行生产 LAN cutover——信令/媒体面切本机 LAN IP `192.168.8.3`（`infra/env.production-recovery`（gitignored）原子更新 `AIOS_LIVEKIT_BIND_IP=192.168.8.3` + `AIOS_PUBLIC_LIVEKIT_URL=ws://192.168.8.3:7880`；`AIOS_BIND_IP` 未动仍 `127.0.0.1`——信令/媒体面独立绑定即 M14-37 交付的能力；切换前备份 `artifacts/ops/livekit-cutover/20260916-122542-env.backup`；最小范围重建仅 api（`b3e62b355703`）/livekit（`b21a1802e4ae`），web/redis/postgres/minio 未触碰，六容器 healthy；API 实测 `ws_url=ws://192.168.8.3:7880`；真实默认浏览器 3/3 通过——M14-35 遗留 loopback 媒体面间歇性 ICE 失败随之收口，证据 gitignored `.verify/m14-38-production-lan-default-run1..3`；切换后只读监控 `overall_status=ok` 34 ok/0 warn/0 critical，证据 `.verify/m14-38-production-monitor-post-cutover`）（本机证据，不入库）。本回合零生产操作、零 secret 读取/输出，只做代码收口把切换固化为可重复 runbook：① `infra/verify_web_livekit_client.py` LiveKit 信令探测去硬编码——旧版 preflight 硬编码探测 `http://127.0.0.1:7880` 在 LAN 拓扑下必误报，现改「契约派生优先 + 显式 override 严格校验」：默认由登录验收用户后 `POST /api/v1/voice/token` 响应 ws_url 派生同源 http/https 健康 URL（与浏览器实际拿到地址同源，不重造第二事实源；loopback/LAN 两类拓扑零改动覆盖），`AIOS_PUBLIC_LIVEKIT_URL` override 严格校验（仅 ws/wss + 非空主机名），空串/非法 → ENV-BLOCKED fail-closed；探测不可达 → ENV-BLOCKED（禁止自行启动/重启服务）；access_token/JWT 只进内存与请求头；results.json livekit_probe 段只记 source/ws_url/health_url/http_status。② 三拓扑键纳入 production recovery pin——`PIN_KEYS` 六→九键（+`AIOS_BIND_IP`/`AIOS_LIVEKIT_BIND_IP`/`AIOS_PUBLIC_LIVEKIT_URL`）：compose 中 `AIOS_LIVEKIT_BIND_IP` 缺省回落 `AIOS_BIND_IP`→`127.0.0.1`，不 pin 则恢复路径会把 LAN 拓扑静默重建回 loopback；在线事实取 api 容器 env（`HOST_BIND_IP=`/`PUBLIC_LIVEKIT_URL=`，空串也是事实=漂移拒绝）与 `docker port livekit 7880` 宿主绑定段；输出恒仅键名（拓扑值虽非密钥也不回显）；`infra/env.production-recovery.example` 模板同步九键。③ 新工具 `tools/ops/livekit_lan_cutover.py`（533 行）+ 契约测试——plan 只读体检 + 拓扑 delta 预览（零改动零重建、main 级恒零文件系统写——不建 artifacts 目录、不写日志文件，stdout 照常）；apply：baseline gate（九键全绿，或「仅缺拓扑键且既有键零漂移、在线事实完整」首次采纳形态——AIOS_BIND_IP 缺失从在线 HOST_BIND_IP 采纳补齐）→ 备份（原字节 + sha256 锚定）→ 原子更新仅拓扑键（secret 行字节原样、注释/行序/EOL 保留）→ compose config 静态校验失败即恢复零重建 → 最小范围重建 up -d --no-build --no-deps 仅 api livekit（--no-deps 隔断 compose 依赖解析，绝不连带重建 depends_on 依赖） → 健康等待 → 九键复核必须全绿；rollback：伴生 sha256 校验先行（路径由备份名 -env.backup→-env.sha256 推导，缺失/格式非法/文件名不匹配/哈希不匹配任一即拒绝且零副作用——不读备份 pin 值、不建 safety 备份、不调 Docker、不写 env）→ 备份九键校验（缺键/占位拒绝）→ 回滚前 safety 快照 → 原子恢复 → 同样最小范围重建 + 复核；执行门 `--confirm-rebuild rebuild-api-livekit` 精确值（空/yes/尾空格全拒 USAGE 零改动）；源码契约锁定绝不构造 stop/rm/kill/down/restart/reset/--build、绝不触碰 web/redis/postgres/minio、secret 永不落日志（RunLog 防御性脱敏 + fake marker 断言）。验证：聚焦三文件 **154 passed**（test_verify_web_livekit_client 72 + test_production_recovery 53 + test_livekit_lan_cutover 29，0.29s）；全量 services/api **2919 passed / 0 failed / 33 skipped**（3:35）；`ruff check services/api infra/verify_web_livekit_client.py tools/ops/production_recovery.py tools/ops/livekit_lan_cutover.py` All checks passed（UP037 引号注解 19 处自动修复后复验）；`py_compile` 三脚本通过；`git diff --check` 干净；增行 secret 扫描 0 真实凭据命中。诚实边界：`production_recovery --dry-run` 仍被 MinIO 缺镜像阻塞（M14-23 既有，未被本次改变）；cutover 工具已完成两阶段真实 Docker 验收（supervisor 执行）——首轮真实 apply（彼时缺 --no-deps）暴露依赖隔离缺陷：compose 仍试图连带重建 minio 且因 aios/minio 镜像缺失失败，六容器原样保持 healthy（可见失败、零隐性副作用）；env 随后采纳第九键 AIOS_BIND_IP、plan 达 9/9；修复补 --no-deps 后，20260916-181457 真实 apply 成功（`up -d --no-build --no-deps api+livekit`——api `b3e62b355703` 与 web/redis/postgres/minio 容器 ID 全部不变，livekit 重建为 `49935f127ca0` 并 healthy，复核 pin 9/9）；修复后默认浏览器 LiveKit 验收通过 `.verify/m14-38-production-lan-default-r4-post-nodeps`（本机证据，不入库；voice-token-contract `ws://192.168.8.3:7880`，token/connect/data/mic/cleanup 全过，console/pageerror 0）；`production_ready=false` 不变；远程设备/跨 NAT 仍属 M10-05 TURN 后备域（本回合只覆盖同网段浏览器接入）。证据：`docs/evidence/m14-38-livekit-lan-cutover/README.md` + gitignored `.verify/m14-38-production-lan-default-run1..3`、`.verify/m14-38-production-monitor-post-cutover`（不入库）。）

## 前一任务（M14-37 LiveKit 默认拓扑稳定性——已随 PR #114 合并 main `902dca2`；其「运维显式执行 LAN 绑定切换与切换后默认拓扑复验」遗留项已由 M14-38 收口）

**M14-37 LiveKit 默认拓扑稳定性（默认/受控浏览器模式开关 + 媒体面独立绑定）**（分支 `fix/m14-37-livekit-default-topology` 基于 `main@54e8005`（PR #113 merge），本 Claude 开发回合独占 worktree、单 local commit、不 push/不建 PR。背景：M14-35 遗留生产阻塞——当前栈 LiveKit 以 `--node-ip 127.0.0.1` 通告媒体且 UDP 仅绑 loopback，Chromium/WebRTC 默认不收集 loopback ICE candidate，默认浏览器直连存在间歇性 ICE 失败（拓扑级不确定；M14-35 R2 受控 flag 只是验收口径，生产用户浏览器默认不具备）。修复双侧、零生产服务触碰：① 验收口径诚实化（`infra/verify_web_livekit_client.py`）——新 `AIOS_LIVEKIT_BROWSER_LOOPBACK` 严格开关：未设置/`0` = **default 模式绝不注入 loopback flag**（代表生产用户默认拓扑，失败即真实生产阻塞证据、如实计数）；字面 `1` = controlled 受控模式（M14-35 R2 口径保留）；任何其他值（参数化 10 变体）**ENV-BLOCKED fail-closed** 退出码 2，绝不静默当默认；`--allow-loopback-in-peer-connection` 字面量收敛为 `LOOPBACK_FLAG` 常量全源码唯一定义处（契约测试锁定恰好出现一次，杜绝旁路硬编码把它带进 default 模式）；results.json 新增 browser 段（mode/loopback_flag_present/chromium_launch_args 摘要——永不泄露 JWT/token，契约测试锁定）。② 媒体面独立绑定拓扑——`AIOS_LIVEKIT_BIND_IP` 单独把 livekit 绑本机 LAN IP（端口回落链 LIVEKIT_BIND → BIND → 127.0.0.1，未设置 = 存量行为零变化；`--node-ip` 回落链 EXTERNAL → LIVEKIT_BIND → 127.0.0.1，单变量路径下绑定与通告自洽；文档明示勿用 0.0.0.0——node-ip 通告不可配对），浏览器拿到常规 LAN candidate 无需受控 flag，API/Web 仍走 `AIOS_BIND_IP` 不整体公开；compose 透传 `HOST_LIVEKIT_BIND_IP` → settings `host_livekit_bind_ip`；`validate_exposure` 新增 LiveKit-only 公开分支 **fail-closed**：非 loopback 绑定要求强 `LIVEKIT_API_SECRET`（≥32 字节且非仓库公开默认占位值）+ 浏览器可达 `PUBLIC_LIVEKIT_URL`（不得缺失/容器内部/loopback），任一不满足 RuntimeError 拒绝启动；API/Web 仍 loopback 时 APP_ENV/CORS 门禁不适用（同机 localhost Web 源合法），API 面公开时 M9-06/M9-07 原四项校验语义零改动；文档 `.env.example` + `docs/DEVELOPMENT.md`（一键命令、回落链、安全边界、M10-05 TURN 后备衔接、验收口径）。TDD 新增 13 测试函数（`test_verify_web_livekit_client.py` +10：开关语义×4 含非法值参数化 10 变体、argv 纯净性、browser 段记录/永不泄露 JWT、sanitize 脱敏、源码 flag 字面量唯一/结果记 browser 段；`test_admin_audit.py` +2：LiveKit-only 绑定缺强 secret/URL → RuntimeError、loopback/未设置零门禁；`test_m905_ownership_audit.py` +1：`docker compose config` 渲染矩阵——BIND=127.0.0.1 + LIVEKIT_BIND=LAN 时 livekit 全端口 host_ip=LAN 而 api/web 仍 127.0.0.1 + HOST_LIVEKIT_BIND_IP 透传 + node-ip 回落链；渲染不启容器）。验证：聚焦三文件 **76 passed**；`ruff check` 8 个改动 Python 路径 All checks passed；`py_compile` 通过；`git diff --check` 干净；增行 secret 扫描 0 真实凭据命中（仅 2 处良性占位：文档示例描述串、测试 fixture 引用公开默认占位串作待拒绝弱值）；全量 services/api 与验收门此前已全绿（前实现回合报告）。真实默认浏览器验收（生产栈零重启、零生产 env 变更）：`AIOS_LIVEKIT_BROWSER_LOOPBACK` 不设置连跑 **8/8 verdict=passed**（gitignored `.verify/m14-37-default-topology/run1..run8`：run1 含构建 13 checks、run2–8 复用构建 12 checks；每轮 browser 段 mode=default、loopback_flag_present=false；五步 token/connect/data/mic/cleanup 全 passed；`ws_url=ws://127.0.0.1:7880`；DOM 不含 JWT；检测窗口 console/pageerror 零错误）。受控模式回归 `=1` 单跑 1/1 passed（mode=controlled、flag present——M14-35 R2 旧口径不破坏且与 default 可区分）。非法值探针 `=true` ENV-BLOCKED 退出码 2（早退于任何浏览器/生产栈动作，无 results.json 为设计使然）。8 连跑+回归+探针全部结束后本 worktree 孤儿进程扫描（node/mise/cmd 命令行含本 worktree 路径）**FOUND 0**——M14-36 精确回收不回归。诚实边界：8/8 是「间歇性失败未在本批复现」的实证而非 loopback 拓扑已稳定（生产栈绑定未动，间歇性 ICE 风险仍在）；拓扑修复以能力形态交付，实际切换（设 LAN 绑定 + 强 secret + 可达 URL 后 `up -d`）与切换后默认拓扑验收留运维显式执行；同机单浏览器（fake 麦克风、唯一随机房间）不覆盖远程设备/跨 NAT（M10-05 TURN 后备域）/多人/重连/长稳；**不构成 `production_ready=true` 依据，全局 `production_ready=false` 不变**；全程不读取/打印任何 key/token/env secret 值。证据：`docs/evidence/m14-37-livekit-default-topology/README.md` + gitignored `.verify/m14-37-default-topology/`、`.verify/m14-37-controlled-regression/`（本机证据，不入库）、`.verify/m14-37-illegal-value-probe/`（不入库）。）

## 前一任务（M14-36 Web 验收工具进程生命周期修复——Windows 孤儿进程树精确回收，已随 PR #113 合并 main `54e8005`）

**M14-36 Web 验收工具进程生命周期修复（Windows 孤儿进程树精确回收）**（分支 `fix/m14-36-acceptance-process-cleanup` 基于 `main@3a5c095`，本 Claude 开发回合独占 worktree、单 local commit、不 push/不建 PR。缺陷：`infra/verify_web_livekit_client.py` 旧版 `start_web` 以 npm 包装链（mise.exe → cmd.exe npm.cmd → node）为 Popen 对象，`main` finally 只 `terminate()` 该包装器单 PID——Windows 进程终止不级联子进程，`next start` 的 node.exe 与中间 shim 全部存活为孤儿；跨次验收累计 26 个 node.exe/mise.exe 孤儿进程，锁死 worktree 文件句柄并累积资源（监督者于既往验收后盘点实证，开工前已清理，本任务开工时孤儿扫描 FOUND 0、代码级缺陷独立成立）。修复只动验收工具生命周期、零生产服务触碰：①`resolve_node_executable()` 以 `node -p process.execPath` 解析真实 node 可执行文件（mise/npm shim 只做短命引导，不再做长命父进程），直接 Popen `[<真实node>, <next_bin()>, "start", "-p", <port>]`——Popen PID 即 next start 的 node 宿主进程本身，无中间 shim 链；`next_bin()` 惰性解析 next CLI 真实入口（本仓库 npm workspaces 依赖提升 → 仓库根 `node_modules/next/dist/bin/next` 优先、兼容 apps/web 本地，全缺 ENV-BLOCKED fail-closed；惰性保证 CI 无 node_modules 也能 import 跑契约测试）；②`stop_process_tree(proc)` 有界精确树回收——Windows 恰 `taskkill /PID <Popen pid> /T /F`（/T 沿该 PID 树递归，check=False、capture_output、timeout 60），POSIX `start_new_session=True` 自成进程组（pgid==pid）→ SIGTERM → 15s 有界宽限 → 组 SIGKILL；进程已退出零动作；末段统一有界 wait 回收句柄；**红线：绝不按端口或宽进程名扫描/杀**（源码零 /IM、pkill、killall、netstat、Get-Process、Stop-Process、Get-NetTCPConnection、wmic，契约测试锁定）；③`main` finally 由单 PID terminate/kill 换为 `stop_process_tree(proc)`；`npm()`/`build_web()` 不变（同步有界、无孤儿面）。可注入 `_is_windows()` 为平台判定唯一入口（避免全局 os.name monkeypatch 在 Windows 宿主破坏 pathlib）。TDD：新增 `services/api/tests/test_verify_web_livekit_client.py` 20 项全 mock 契约测试（resolve_node probe argv 与 fail-closed×3、next_bin 候选优先级与缺置 fail-closed×3、start_web 真实 node 直启与平台 session 语义×3、stop_process_tree Windows 精确 PID 树/POSIX 组杀升级/已退出零动作/组消亡容忍×6、文本锚点与禁词×5；monkeypatch subprocess/os，绝不真实执行 taskkill/killpg/Popen；RED→GREEN 含两次返工实证）。验证：聚焦 **20 passed**；全量 services/api **2826 passed / 0 failed / 33 skipped**（3:34）；`ruff check services/api infra/verify_web_livekit_client.py` All checks passed；`py_compile`×2；`git diff --check` 干净。真实受控浏览器验收一次执行：`AIOS_OUT=.verify/m14-36-acceptance-process-cleanup` 跑 canonical venv → **verdict=passed，13/13 checks，exit 0**（生产 API :8000/LiveKit :7880/DB 复用当前容器零重启；UI 登录 → /voice 检测 token/connect/data/mic/cleanup 五步全 passed（fake 麦克风音轨真实发布到生产 LiveKit）；`ws_url=ws://127.0.0.1:7880`；DOM 不含 JWT 形态 token；检测窗口 console/pageerror 零错误；受控条件同 M14-35 R2 loopback flag 口径）。**孤儿进程断言（本缺陷核心验收）**：验收前基线与脚本退出后各一次 `Get-CimInstance Win32_Process` 扫描（Name=node.exe/mise.exe/cmd.exe 且 CommandLine 含本 worktree 路径）均 **FOUND 0**——旧缺陷形态下脚本退出后必然残留带 worktree 路径的 next start node.exe，修复后退出即零残留，且 taskkill 只打 Popen PID 树、未触碰任何生产进程。诚实边界：本修复只覆盖验收工具自建 web 进程生命周期（生产 :3011 容器零触碰）；POSIX 组杀路径仅全 mock 契约验证、未在 POSIX 真机跑；单次验收 + 前后两次扫描证明本次退出零残留，不穷尽外部强杀/node 半途崩溃等异常路径（该路径下孤儿面已最小化——无中间 shim 链）；验收通过仍属 M14-35 R2 受控拓扑口径，默认拓扑 ICE 间歇性失败未消除（独立生产阻塞项）；**不构成 `production_ready=true` 依据，全局 `production_ready=false` 不变**；全程不读取/打印任何 key/token/env 值。证据：`docs/evidence/m14-36-acceptance-process-cleanup/README.md` + gitignored `.verify/m14-36-acceptance-process-cleanup/`（results.json + 两张截图，不入库）。）

## 前一任务（M14-35 Web 真实 LiveKit 客户端连接验收第一切片——真实浏览器 + 当前部署栈，开发完成待 remote 发布/CI/合并；含 Supervisor Review Round 1 八项返工——唯一随机房间防并发互听、rounded-lg、CI vitest 门禁、proxy env 结构化校验 fail-closed、console 分窗硬断言、首页准确文案、npm audit 0 漏洞、全量重跑证据同步——返工 amend 回原单 commit）**（分支 `feat/m14-35-web-livekit-client` 基于 `main@a109c973ea7cc464b96f2f17804d040f19c2f5fd`（PR #111 merge，本地 git 可验证），本 Claude 开发回合独占 worktree、单 local commit，不 push/不建 PR——remote 发布与 CI 验收由 Codex 负责。背景：补上 M14-33 明示未覆盖的「真实浏览器客户端 + LiveKit」链路，明确为**连接诊断切片**、不虚称完整流式 ASR/TTS 已接入。交付面（apps/web + infra，未改任何后端/API 合约）：①`src/lib/livekit-check.ts`（检测状态机：五步 token/connect/data/mic/cleanup、outcome 分级 passed/passed-with-skip/failed、麦克风错误分类降级、JWT 脱敏 + 截断、withTimeout；R1 新增 `generateCheckRoom()` 唯一随机房间——每次检测生成 `web-check-<16 位 URL 安全随机字符>`，Web Crypto getRandomValues + 拒绝采样防取模偏置，替代已删除的固定 `LIVEKIT_CHECK_ROOM`，消除 student grants 可订阅导致的并发互听面）+ 同名 22 项 vitest（TDD RED 先行；含房间名后端校验/形制/500 次唯一/mock 字节决定输出/偏置拒掷 5 项）；②`src/components/voice/livekit-connect-card.tsx`（voice 首页克制检测卡片：真实浏览器经既有 `POST /api/v1/voice/token` 取 token → livekit-client `Room.connect` 连当前部署 LiveKit → `publishData` 数据通道 → 权限可用时 `createLocalTracks`+`publishTrack` 发布真实本地麦克风音轨 → 恒跑退出清理；token 只经局部变量喂 SDK，绝不进 state/DOM/日志；UI 只展示状态与错误并带边界声明）；③`lib/types.ts` 补 `VoiceTokenResponse`、`lib/api.ts` 补 `api.voiceToken`（对齐 services/api 既有契约）；④`next.config.ts` env 门控 `/api/*` 同源 rewrite（R1：`AIOS_ACCEPTANCE_API_PROXY` 经新增 `src/lib/acceptance-proxy.ts` `normalizeAcceptanceApiProxy` 结构化校验——仅 http/https、去尾斜杠、拒绝查询串/片段、错误信息不回显 env 原值，非法值构建期 fail-closed 报错（`ws://` 形态实测构建失败 exit 1）；未设置时与默认构建完全一致（routes-manifest rewrites 为空实测）——生产 CORS 精确 allowlist 不为此放行新源；+7 项 vitest）；⑤依赖 `livekit-client ^2.22.3` + vitest ^5；⑥`infra/verify_web_livekit_client.py`（319 行可重复真实浏览器验收工具：复用生产 API/LiveKit/DB 只读探测 + 业务端点写入，本分支构建在空闲端口自起自收，Playwright Chromium + fake 麦克风，DOM 级断言 + JWT 扫描，fail-closed 退出码 0/1/2；R1：console/pageerror 分窗硬断言——登录窗口预期 401 单独记录 `login_console_error_count` 不计入，进入 /voice 起检测窗口 console error 与 pageerror 硬性必须为 0；R2：Chromium 显式加 `--allow-loopback-in-peer-connection` 受控验收条件（生产用户浏览器默认不具备，见下「真实浏览器验收」段），docstring 记录根因与受控条件）；⑦R1 其余返工：`livekit-connect-card.tsx` 容器 rounded-xl→rounded-lg（≤8px 设计系统）且每次检测调用 `generateCheckRoom()`、`.github/workflows/ci.yml` Web job 更名 `Web (test / typecheck / lint / build)` 并在 build 前新增 `npm run test --workspace apps/web`（vitest 进 PR 门禁）、`voice-index-view.tsx` 首页文案改为准确状态（练习仍浏览器语音；连接检测已接入 LiveKit；完整 ASR/TTS 会话尚未接入）。真实浏览器验收（R2 修订判定）：R1 返工后重跑 13/13 为历史记录；R1 首跑 connect 失败并非「环境抖动」——根因为默认拓扑间歇性 ICE 失败（当前 LiveKit 以 --node-ip 127.0.0.1 通告媒体且 UDP 仅绑 loopback，Chromium/WebRTC 默认不收集 loopback ICE candidate；Codex 独立默认拓扑首跑 connect 失败 `could not establish pc connection`、同构建复跑 12/12——拓扑级不确定）。R2 受控验收：脚本 Chromium 显式加 `--allow-loopback-in-peer-connection`（受控条件，生产用户浏览器默认不具备），gitignored `.verify/m14-35-web-livekit-client-r2/`（本机证据，不入库） 连跑 run1/run2 通过（run1 verdict=passed，12 checks）、run3 connect 步失败（受控 flag 未完全消除间歇性）、run4/run5/run6 复跑连续三次通过——**末段连续 3/3 构成受控拓扑验收通过，非默认浏览器直连稳定性**；受控通过段五步全 passed（含 fake 麦克风音轨真实发布到生产 LiveKit；房间为运行时生成的唯一随机名），`ws_url=ws://127.0.0.1:7880`，DOM 不含 JWT 形态 token，检测窗口 `console_error_count=0`（硬断言；登录窗口预期 401 单独记录不计入）；生产栈零重启（自建 web 验收进程结束即收）。默认拓扑稳定化（LAN/TURN/显式绑定设计）为独立生产阻塞项。本地验证（R1 全量重跑）：单测 RED（新断言先行）→ GREEN **29/29 passed**（livekit-check 22 + acceptance-proxy 7，`npm run test --workspace apps/web`）；`npm run typecheck` 0 error；`npm run lint` 0 errors（11 warnings 全为既有文件，无一来自本任务文件）；`npm run build` 成功（9 路由；默认无验收 env，routes-manifest rewrites 为空）；`npm audit --omit=dev --registry=https://registry.npmjs.org`（仓库根官方源）**0 vulnerabilities**；API 合约未改 → pytest 不适用（如实说明）。证据：`docs/evidence/m14-35-web-livekit-client/README.md`（R2 修订版：判定表/拓扑/R2 根因与受控条件/截图摘要/边界）+ gitignored `.verify/m14-35-web-livekit-client/`（R1：results.json + 两张截图）与 `.verify/m14-35-web-livekit-client-r2/`（本机证据，不入库；R2 受控连跑 run1–run6）。措辞边界：本切片只验证「浏览器到 LiveKit 的连接与麦克风发布」，且仅在 loopback 受控条件（`--allow-loopback-in-peer-connection`）下取得末段连续 3/3 通过，不代表完整语音会话（ASR/TTS）已接入；单次单浏览器不覆盖远端订阅/多人房间/重连/长稳/并发（房间已为每次唯一随机名）；默认拓扑间歇性 ICE 失败未消除（受控 flag 下 run3 仍失败），默认拓扑稳定化（LAN/TURN/显式绑定设计）为独立生产阻塞项；**不构成 `production_ready=true` 的依据，全局 `production_ready=false` 不变**。全程零生产触碰：不启停/重启 FunASR/CosyVoice/voice sidecar/Docker/WSL/wslrelay/CC Switch/本地代理/计划任务；不读取/打印任何 key/token/env 值，证据只存脱敏摘要。）

## 前一任务（M14-34 M14-33 冒烟验收事实回填，已随 PR #111 合并 main）

**M14-34 M14-33 真实本地语音 ASR/TTS 端到端冒烟验收事实回填（docs-only，零代码/零生产触碰）**（状态收口 2026-09-16：已随 **PR #111 合并 main**——feature head `3df5271`、merge commit `a109c973ea7cc464b96f2f17804d040f19c2f5fd`（本地 git 可验证）；其明示未覆盖的「真实客户端/LiveKit」空白由当前任务 M14-35 补上第一切片。以下为开发时点记录：分支 `docs/m14-34-voice-e2e-backfill` 基于 `origin/main@7eb7404480f17d9d8014f62abd21012154664a14`（PR #110 merge，本地 git 可验证），本 Claude 开发回合独占 worktree、单 commit，PR 创建后 CI 全绿时待 supervisor 合并。背景：M14-33 已于 2026-09-15 23:51:34–23:52:05 +08:00 在 main@`7eb7404`（前后不变、tracked clean）上一次性执行真实本地语音 ASR/TTS 端到端冒烟并 **PASS（5/5，本任务验收口径；Codex 独立验收亦 PASS）**——仓库既有 `tools/voice/smoke_local_voice.py` 走主 API 同款 adapter 链路（`app.voice.providers` 的 `LocalFunAsrAsrProvider`/`LocalCosyVoiceTtsProvider`，真实 HTTP、无 mock、既有样例未下载）：rc=0、stderr 空、stdout 末行 `ALL LOCAL VOICE SMOKE CHECKS PASSED`；ASR provider=`local-funasr` latency 2900ms 非空中文转写 `'希望你以后能够做的比我还好哟'`（confidence=0.000 如实记录——bridge 不返回置信度，非判据）；TTS provider=`local-cosyvoice` latency 27066ms 241964 bytes RIFF/WAV yes；样例 `artifacts/voice/smoke/asr_sample_zh.wav` 334138 bytes SHA256 `c7b31d6dbe7cc6a716dded00550db5b50940bf209e424e4ad207b12e657c8ff6` 前后一致；FunASR PID 3445/CosyVoice PID 3851/sidecar PID 701 前后不变且 started_at 不变；direct 8010/8011 与 sidecar 实际 bind `172.25.7.64` 的 18010/18011 `/health`、18011 `/health/live` 前后均 200；自然监控前置连胜 4 轮 ok（23:05/23:15/23:30/23:45 均 34/0/0——**非 M14-33 触发、未修改监控**）。变更面（全部 Markdown，窄改）：①新增 `docs/evidence/m14-33-real-voice-e2e-smoke/README.md`（判定表/执行事实/样例指纹/健康探针/自然监控前置边界/Codex 复核/诚实边界；不复制 gitignored raw）；②本文件顶部任务结构更新（M14-32 降级为前一任务并收口 PR #110 合并事实：feature head `bf597a5`、merge commit `7eb7404`、PR CI run `34989193259` 与合并后 main CI run `34989807482` 均 5/5 job SUCCESS——supervisor 验收事实）；③`docs/ROADMAP.md` 新增 M14-33 已完成条目并更新 M14 下一生产阻塞点（真实端到端 ASR/TTS adapter 冒烟已闭环——真实客户端/LiveKit、移动端录音播放、长稳/并发、真实负载仍开放）；④`docs/CHANGELOG.md` Added 首条回填。措辞边界：单次、单样例、单文本冒烟不覆盖真实客户端/LiveKit 会话、移动端录音播放、长稳 soak、并发负载；不把短期监控连胜或单次冒烟写成生产就绪；全局 `production_ready=false` 不变。回填全程零生产触碰：不启停/重启 FunASR/CosyVoice/sidecar/Docker/WSL/wslrelay/CC Switch/本地代理/计划任务、不执行 monitoring_pipeline、绝不重复执行冒烟脚本、`.verify` 只读、不读取/打印任何 key/token/env 值。）

## 前一任务（M14-32 M14-31 生产恢复验收事实回填，已随 PR #110 合并 main）

**M14-32 M14-31 生产恢复验收事实回填（docs-only，零代码/零生产触碰）**（状态收口 2026-09-16：已随 **PR #110 合并 main**——feature head `bf597a5be456a3573602d352e1c28c539007958a`、merge commit `7eb7404480f17d9d8014f62abd21012154664a14`（本地 git 可验证：merge parents 为 `4d6e5c8`（PR #109 merge）+ `bf597a5`）；PR CI run `34989193259` 与合并后 main CI run `34989807482` 均 5/5 job SUCCESS（supervisor 验收事实）。M14-33 真实语音端到端冒烟已在合并后基线 `7eb7404` 上执行并经 Codex 独立验收 PASS（见当前任务 M14-34 与 `docs/evidence/m14-33-real-voice-e2e-smoke/README.md`）。以下为开发时点记录：分支 `docs/m14-32-voice-recovery-backfill` 基于 `origin/main@4d6e5c8fdde991941019e162c5472c570d2b7049`（PR #109 merge，本地 git 可验证），本 Claude 开发回合独占 worktree、单 commit，PR 经 GitHub REST API 创建、CI 全绿后待 Codex 独立验收与合并决策。背景：M14-31 已于 2026-09-15 22:56–23:08 +08:00 在 main@`4d6e5c8`（全程不变、tracked clean）上完成 FunASR/CosyVoice 受控恢复并经 **Codex 独立验收 PASS（10/10，本任务验收口径）**——基线双引擎 stopped、sidecar PID 701 running-degraded [502,502]、compose 六服务 healthy；仅经允许的 `tools/voice/voice_service_control.py start` 受控启动：FunASR PID 3445/8010 /health 200（sensevoice）**78s** 达健康、CosyVoice PID 3851/8011 /health 200（Fun-CosyVoice3-0.5B-2512）**279s** 达健康（中间 `managed-running` + health 503 为工具文档明示的启动期相位，终态 200）；sidecar PID 701 未重启/未停止，18010/18011 `/health` 200、18011 `/health/live` 200（alive+ready），state `running-degraded` → **`running-healthy`**；单次只读 pipeline 23:05:22–24 **rc=0** 三步 ok，**34 ok/0 warn/0 critical**、alerts=[]、partial=false、funasr-health 200（13.4ms）、cosyvoice-health 200（3.2ms）；工件哈希链 monitor→history→insights 互相引用一致（monitor `81d6c283…b861`/history `9c1f2ee4…f4e0`/insights `3412dfe9…6e98`）；secret 扫描 9 类 0 命中（Codex 独立复核亦 0）。变更面（全部 Markdown，窄改）：①新增 `docs/evidence/m14-31-voice-engine-recovery/README.md`（10 项判定表/启动时序/sidecar/监控哈希链/secret/边界；不复制 gitignored raw、`.verify` 不入库）；②本文件顶部任务结构更新（M14-30 降级为前一任务）；③`docs/ROADMAP.md` 新增 M14-31 已完成条目并更新 M14 下一生产阻塞点（下一方向=恢复后持续稳定性观察 + 真实端到端语音链路（ASR/TTS）复验——均锚定既有未决项，不虚构已完成项）；④`docs/CHANGELOG.md` Added 首条回填。措辞边界：如实披露管道 restart_evaluation 基线引用的 23:00:01 monitor 轮疑为周期性监控、非本任务动作；单轮恢复 + 单轮监控全绿**不证明长期稳定性、不构成全局 `production_ready=true` 的依据**；本轮 monitor 报告 `monitoring_ready=true` 为单轮逐轮字段值（仅采集完整且零 warn/critical——≠ production ready）；全局 `production_ready=false` 不变。回填全程零生产触碰：不启停/重启 FunASR/CosyVoice/sidecar/Docker/WSL/wslrelay/CC Switch/本地代理/计划任务、不执行 monitoring pipeline，`.verify` 只读。）

## 前一任务（M14-30 M14-28/M14-29 验收状态回填，已随 PR #109 合并 main）

**M14-30 M14-28/M14-29 验收状态回填（docs-only，零代码/零生产触碰）**（状态收口 2026-09-15：回填已完成——已随 **PR #109 合并 main**（feature head `54f363d`、merge commit `4d6e5c8`，本地 git 可验证）；M14-31 受控恢复已在合并后基线上执行并经 Codex 独立验收（见当前任务与 `docs/evidence/m14-31-voice-engine-recovery/README.md`）。以下为开发时点记录：分支 `docs/m14-30-voice-cutover-backfill` 基于 `origin/main@1b6d86235a3ab93f43f11635305d198bcf7d1cf1`（PR #108 merge，本地 git 可验证），本 Claude 开发回合独占 worktree、单 commit，PR 经 GitHub REST API 创建/CI 全绿后合并。背景：M14-29 已随 PR #108 合并 main（feature head `527c454`、merge commit `1b6d862`；PR CI run `34933123493` 与合并后 main CI run `34946366049` 均 5/5 job SUCCESS——supervisor 验收事实），M14-28 已于 2026-09-15 16:38:56–16:59:43 +08:00 在 merge commit 上整体复跑 **9/9 PASS**（sidecar 切换/生命周期/监控集成范围），tracked docs 需回填收口。变更面（全部 Markdown）：①新增 `docs/evidence/m14-28-voice-health-production-cutover/README.md`（九步验收摘要、关键 PID/端口/HTTP/管线事实、PR #108 谱系与 CI、不 claims 边界；不复制 gitignored raw、`.verify` 不入库）；②`docs/evidence/m14-29-sidecar-status-path/README.md` 状态由 fixed-pending-review 收口为已合并+复验通过；③`docs/ROADMAP.md` M14-29 条目与 M14 下一生产阻塞点更新（M14-26→28 链 live 验证、③ 监控端点切换收口；下一独立生产任务=语音引擎受控启动+监控全绿复验）；④本文件顶部任务结构更新；⑤`docs/CHANGELOG.md` Added 首条回填 + Fixed M14-29 条目收口。措辞边界：不宣称语音链路全绿（验收窗口内引擎停机、voice 端点 502 如实透传、monitor 2 critical 如实入档）；不把 pipeline overall failed 写成 M14-28/M14-29 失败（管道行为符合契约、fail-closed 语义正确）；全局 `production_ready=false`、`monitoring_ready=false` 不变。验收全程零生产触碰：不启停 Docker/WSL/FunASR/CosyVoice/sidecar/计划任务/CC Switch/本地代理，`.verify` 只读。）

## 前一任务（M14-29 sidecar status 路径契约修复，已随 PR #108 合并 main 并经 M14-28 merge-commit 复验收口）

**M14-29 sidecar status 路径契约修复（artifacts 目录 → 精确 status 文件）**（状态收口 2026-09-15：fixed-pending-review 已过期——已随 **PR #108 合并 main**（feature head `527c454`、merge commit `1b6d862`，本地 git 可验证；PR CI run `34933123493` 与合并后 main CI run `34946366049` 均 5/5 job SUCCESS），遗留前提「M14-28 须合并后整体重跑」已闭环——2026-09-15 复跑 **9/9 PASS**（M14-29 修复经 `/proc/<pid>/cmdline` live 验证）；证据 `docs/evidence/m14-28-voice-health-production-cutover/README.md`。以下为开发时点记录：分支 `fix/m14-29-sidecar-status-path` 基于 `d19c296`（PR #107 merge，本地 git 可验证），2 文件窄改（控制器 + 测试）。背景：M14-28 受控生产验收按五步指引执行至步骤 4（start）确定性中止——**sidecar 真实启动失败**：控制器把 artifacts **目录**当作 `--status-file` 传给 sidecar，sidecar fail-closed 守卫正确拒绝目录目标（`StatusFileError "unsafe-status-target"`）于监听前退出，20s 落档等待超时、控制器 rc 1（原始证据在主仓库 gitignored `.verify/m14-28-voice-health-production-cutover/`（本机证据，不入库），不入 git）。根因确定性非环境性：`voice_health_sidecar_control.py::status_file_relpath` 返回 artifacts 目录而非 status 文件（M14-26 的 105 项测试漏检：生命周期 fake probe 只记 pid 不记 relpath，argv 断言与被测函数同源计算）。修复只改调用契约、绝不绕过守卫：拆分 `artifacts_dir_relpath`（目录语义原样保留）与 `status_file_relpath`（恒 `<目录>/sidecar-status.json` 精确文件——仓库内 repo-relative `.verify/artifacts/m14-26-voice-health-sidecar/sidecar-status.json`（本机证据，不入库） / 仓库外绝对 posix）；start 的 spawn argv/落档等待/身份核验 probe 与 stop/status 的全部 probe 调用只收该精确文件路径，而 **manifest.log 字段与控制日志提示路径仍锚定 artifacts 目录**（绝不嵌套进 sidecar-status.json 之下）；信号语义、保护 PID/保护标记、sidecar 本体、引擎、relay、M14-27 monitor/pipeline 零改动。测试：`test_voice_health_sidecar.py` **113 passed**（新增 8 项 M14-29 回归，修复前 8 failed/105 passed、修复后既有 105 项全绿零削弱）；M14-27 套件 **35 passed**；ruff/py_compile/`git diff --check` 全过。边界：零真实 WSL/零 HTTP/零 Docker/零生产进程触碰；真实 M14-28 验收已在修复合并后整体重跑闭环（2026-09-15 于 merge commit `1b6d862` 复跑 9/9 PASS，不复用任何 halted 步骤结论）；`production_ready=false` 不变。证据：`docs/evidence/m14-29-sidecar-status-path/README.md` 与 `docs/evidence/m14-28-voice-health-production-cutover/README.md`。）

## 前一任务（M14-27 监控语音健康来源切换契约，已随 PR #107 合并 main）

**M14-27 监控语音健康来源切换契约（loopback → sidecar）**（分支 `feat/m14-27-voice-health-cutover` 基于 `ec60a093`，代码/契约切换 only，当前待 supervisor 审查与 PR 发布——该表述为开发时点状态，remote 发布已由 **PR #107 合并收口（merge commit `d19c296`，本地 git 可验证）**；其遗留的真实 sidecar 启动/生产监控切换验收在 M14-28 执行中止步于 sidecar 启动，所暴露缺陷已由当前任务 M14-29 修复、验收须待合并后重跑。目标：把 M14-26 已交付的健康旁路接入监控契约，避免 Windows→WSL loopback relay 故障导致 voice 端点长期误报并使 history/insights skipped。实现：`production_monitor.py` 新增 `--voice-health-source {loopback,sidecar}`，默认 loopback 完整保留 8010/8011 直采兼容；sidecar 仅读取 canonical `.verify/artifacts/m14-26-voice-health-sidecar/sidecar-manifest.json`（本机证据，不入库） 常量，严格校验 schema/service/正 PID/exact `[18010,18011]`/字面 RFC1918 IPv4，64KiB 读前 stat 预检 + 读后长度复核，语音端点仅派生 `http://<bind>:18010/health` 与 `:18011/health`，Web/API 端点仍固定字面 loopback；缺失/非法清单在任何报告写入与 Runner/Transport 构造前 fail-closed，绝不回退。`monitoring_pipeline.py` monitor argv 固定 `--voice-health-source sidecar`，显式 loopback/缺值形态白名单拒绝。测试：M14-27 专属 35 passed；聚焦三套件 332 passed；监控家族六套件最终回归 635 passed；supervisor 独立复跑六套件 635、ruff services/api、py_compile 两工具、git diff-check 全过。边界：零真实 WSL/HTTP/Docker/生产进程触碰；未启动 sidecar；未真实切换生产监控或观察 pipeline；M14-28 受控生产验收未做；`production_ready=false` 不变。）

## 前一任务（M14-26 WSL 语音健康 sidecar，已随 PR #106 合并 main）

**M14-26 WSL 语音健康 sidecar（双端口只读窄代理 + Windows 侧受控生命周期）**（分支
`feat/m14-26-voice-health-sidecar`（基于 `070646f`，谱系 = `d54ad5b`（PR #104 merge，
canonical main）→ `3e96d66`（M14-25 回填 R0）→ `070646f`（R1 relay 失败事实追加，均
docs-only，本地 git 可验证）；本 Claude 开发回合独占 worktree，按任务书做且仅做**一个
本地 commit**（不 push/不建 PR——supervisor 审查与 remote 发布在其后进行；该约束为开发时点状态，remote 发布现已由 PR #106 合并收口——merge commit `ec60a093`，真实部署与监控验收仍留 M14-28）。背景：
M14-25 回填 §8.5–§8.6 固化新生产阻塞——Windows→WSL loopback 转发层不稳（12:00–13:30
七轮自然监控 pipeline failed，两 voice 端点 Windows 侧 5s TimeoutError，而 WSL 内部引擎
健康；wslrelay.exe PID 17936 持有 Windows 侧 8010/8011 listener，`wsl.exe` 管理面间歇
`0x8007274c`/`TimeoutExpired`），回填建议 M14-26 聚焦 ① relay 稳定性 ② FunASR health
facade/sidecar ③ 避免监控 history/insights 长期 skipped——本切片实现**②的健康路径旁
路**：不动 relay 本身、不改监控端点配置，为监控提供一条不经 wslrelay 的直达健康通道。
全程零生产触碰（零生产变更/启停/重启）：不启动本 sidecar、不访问任何真实网络或健康
端点、不 inspect/stop/restart 任何生产进程（FunASR/CosyVoice/wslrelay/Docker/WSL/CC
Switch/代理一律未触碰）；本切片实现与其专属 105 项测试零真实 WSL，开发回合内唯一例外
是既有邻近回归套件 test_cli_status_stopped_subprocess 自身设计内的 wsl.exe bash 只读
端口探测（一次环境性超时、复跑通过，非 M14-26 引入，见下方验证 bullet 与证据 §6.1））：

- **交付面（3 代码 + 5 文档）**：`tools/voice/voice_health_sidecar.py`（WSL 侧 sidecar，
  508 行，纯标准库）+ `tools/voice/voice_health_sidecar_control.py`（Windows 侧控制器，
  1084 行）+ `services/api/tests/test_voice_health_sidecar.py`（1326 行，105 项契约/生命
  周期测试）+ `docs/evidence/m14-26-voice-health-sidecar/README.md` + 本台账/ROADMAP/
  CHANGELOG/tools/voice/README 四文档聚焦更新。零改动现有引擎、relay、compose、监控与
  `voice_service_control.py`。
- **sidecar 设计（窄而硬，全部 fail-closed）**：WSL 内双端口窄代理——18010=FunASR→恒
  `http://127.0.0.1:8010/health`、18011=CosyVoice→恒 `:8011/health` 与 `/health/live`
  （上游 URL 恒为模块常量 `PORT_ROUTES` 绝不取自请求——结构上无通用转发能力）；绑定
  地址 fail-closed 链（listen 前：`/proc/net/route` 默认路由接口 → UDP connect 零发包
  探测源地址 → IPv4 → 非 0.0.0.0/回环/链路本地 → RFC1918 → 默认路由接口网段内，任何
  一环失败即退出绝不退回 `0.0.0.0`，reason 机器可读）；精确 GET allowlist（查询串/
  片段 400、未知路径 404、非 GET 405 带 `Allow: GET`、生僻方法 501）；有界代理（上游
  超时 5s 对齐监控 GET 口径、响应体上限 64KiB；2xx 与非 2xx 原状态码字节级透传（上游
  503 降级如实可见）、超时 504、连接失败 502、未知异常 502 固定脱敏文案）；零代理
  opener（继承 HTTP_PROXY 不得劫持 127.0.0.1 上游探测，同 voice_service_control 修正
  轮 2 口径）；status 文件 schema 版本化 + 原子写 + 仓库根 containment + 符号链接/
  路径穿越拒绝。
- **控制器生命周期**：固定 allowlist wsl.exe argv（start/probe/signal 三类，argv 列表
  直传零 shell——AST 测试扫描两文件全部 subprocess 调用，Windows CREATE_NO_WINDOW）；
  start 幂等（manifest 归属成立或存活但降级均跳过零 spawn；stale/reused/损坏只清理
  文件零信号）；stop TERM→10s 宽限→单次 KILL→5s 确认，绝不 pkill/killall/fuser/按
  端口杀；**生产保护硬边界先于一切探测（零信号）**——`PROTECTED_PIDS={867,26008}`
  （FunASR/CosyVoice，M14-25 验收时点）与 PROTECTED_MARKERS（wslrelay/wsl.exe/
  wslservice/vmmem/docker/funasr/cosyvoice/bootstrap 脚本/systemd）命中即拒绝，PID 被
  无关进程复用同样拒绝；启动失败 `kill_spawned` 只回收本次 spawn 的 wsl.exe 句柄 + 仅当
  「本次落档 PID+探活+无保护标记+身份标记全过」才对 Linux 子进程补发单次 SIGTERM
  （核验不可用即放弃并记录——盲发信号比泄漏更危险）；WSL 管理面失败统一
  `wsl-management-unavailable` rc 3 单次尝试不重试；ControlLock O_EXCL 串行化（残留锁
  TTL 600s）；status 恒只读（零写零杀零清理）；退出码 0/1/2/3。
- **测试（105 项三片，全部 fake Runner/Transport/Health/Popen + importlib + 临时文件）**：
  契约片（常量事实源同源、HTTP 面 allowlist、绑定地址 8 类拒绝、文件安全、三类 argv
  逐元素锁定、AST 零 shell、归属六类分类含 PID 867/26008 硬保护优先于身份标记）+
  生命周期片（cmd_start/stop/status 全分支 + ControlLock 并发拒绝与陈旧回收）+ 生产
  修复片（status 等待中 RunnerError 分类回收 rc 3 句柄不裸穿 + Linux 子进程有界补回收
  五分支）。时延常量 monkeypatch 至毫秒级保持快速；符号链接测试平台不支持时 skip。
- **验证（开发回合实测，零生产触碰；解释器 = 主仓 `.venv` Python 3.11 / pytest 9.1.1 /
  ruff 0.16.5）**：sidecar 套件 **105 passed in 0.73s**（ruff 修正后复跑 105 passed in
  0.69s）；邻近套件（test_voice_health_bridge.py + test_voice_service_control.py）第
  1 轮 1 failed/77 passed in 37.38s——失败项 `test_cli_status_stopped_subprocess` 为既有
  测试自身设计内的真实 wsl.exe bash 只读探测超时（与本机 wslrelay 不稳同源环境现象，
  与 M14-26 三文件零交集），新会话单测复跑 1 passed in 12.96s、全套复跑 **78 passed in
  17.73s**——判定 flaky/环境性、非 M14-26 引入、未做任何代码修正（亦未为通过它触碰
  任何 WSL/生产进程）；ruff 第 1 轮 10 errors（FLY002×3/UP035×1/FURB161×1/UP041×1/
  F541×4，全部行为保持等价的窄修正）→ 复跑 **All checks passed!**；py_compile exit 0；
  `git diff --check` exit 0；基线邻居 `voice_service_control.py` ruff 全过（仓库
  tools/voice 默认规则门槛核对）。
- **边界（诚实口径）**：开发验证是本地/契约验证（全部 fake 实现与样本数据锁定）——
  真实部署与端到端验证（WSL 内实跑、eth0 实际绑定、18010/18011 实监听、wsl.exe 编排
  实路径、监控端点切换）**需 supervisor 合并后在获准窗口受控复验**（证据 §8 五步
  指引）；PROTECTED_PIDS 为 M14-25 验收时点硬编码——引擎重启后 PID 漂移，届时保护
  主要依赖 PROTECTED_MARKERS 与 manifest 归属核验，复验窗口应核对当前生产 PIDs 并按需
  更新；本切片不修 relay 本身（建议①）、不改监控当前端点配置（建议③）——两者另行
  收口；不宣称 WSL localhost 转发长期稳定；`production_ready=false` 不变。证据
  `docs/evidence/m14-26-voice-health-sidecar/README.md`。

## 前一任务（M14-25 生产验收回填，docs-only 已入库 canonical main）

**M14-25 生产验收回填（docs-only，零代码/零生产触碰）**（分支 `docs/m14-25-production-acceptance`（基于 `main@d54ad5b`，即 PR #104 merge commit `d54ad5b51ec7653c592786399f37a778f8c07e5d`，本地 git 可验证）；本回填回合独占 worktree，按任务书做且仅做**一个本地 commit**（不 push/不建 PR——remote 发布由 supervisor 决策）。背景：supervisor 已于 2026-09-14 在获准窗口完成 M14-25 合并后的受控生产重启与验收，本切片把验收事实回填入库，收口开发切片遗留边界「真实离线生产重启需 supervisor 合并后受控复验」；全程不修改生产代码/测试/compose/服务与 `.verify/**`/`artifacts/**`（canonical 证据仅只读核对），不启停任何生产容器或 voice 进程/计划任务，零网络部署，原始 WAV 绝不入库（仅存 gitignored `.verify/`），不输出任何密钥或 env 值）：

- **合并与 CI（supervisor 验收事实 + 回填回合本地 git 谱系核对）**：PR #104（M14-25 修复）已合并 main——merge commit `d54ad5b51ec7653c592786399f37a778f8c07e5d`（parents `1f58800`（PR #103 merge）+ feature head `98a2d773c8e098e4a2ebf4328f82ccdcc25023b6`，主题 "Merge pull request #104 from swsgbl/fix/m14-25-cosyvoice-offline-restart"；canonical main == 该提交，本地 git 可验证）；PR CI **5/5 job success**；合并后 main CI run `34803270943` 首败为 **Docker Hub redis 镜像拉取连接重置**（外部基础设施侧）、rerun 后 **5/5 job success**（CI 两项为 supervisor 验收事实，回填回合未发起网络查询）。
- **受控生产重启时间线（supervisor 获准窗口执行；回填回合零生产操作；时间口径 +08:00）**：重启前基线（11:49）CosyVoice PID **19132**/端口 8011 健康（`/health` 200，M14-24 验收轮同进程，跨文档一致）、FunASR PID **867**/端口 8010 健康（`/health` 200 sensevoice）、六容器全部 healthy（重启前后 `docker ps` 逐字节相同）；**第一次 stop 尝试因 WSL `/proc` 探测瞬时不可用 fail-closed 拒绝且未动任何进程**（无法核实 PID 19132 归属 → 拒绝发送信号、stop rc=3、未启动新实例——归属核验语义按设计工作）；默认环境重试后 PID 19132 优雅退出（TERM）、新 PID **26008** 于 2026-09-14T11:52:45+08:00 启动（端口 8011、manifest managed-running）。
- **offline fast path 生产实证（重启偏移后 service.log 硬证据）**：`offline fast path 命中：pip check + CUDA closure 一致性 + import cosyvoice.cli.cosyvoice + torchaudio WAV 探针全部通过`——**跳过 pip upgrade/install 与 CUDA 闭包网络恢复（零网络安装命令）**；模型载荷已就位跳过下载（Fun-CosyVoice3-0.5B）；wetext 离线缓存就绪 + bridge 侧 local-only 绑定（**zero ModelScope traffic**）；禁用模式 grep `FORBIDDEN_INSTALL_DOWNLOAD_PATTERN_MATCHES=0`——无 pip install/upgrade、无 `download.pytorch.org`、无 `Cloning into`、无 `FunAudioLLM/CosyVoice.git`、无模型下载。
- **稳态健康与 TTS 冒烟（新进程、合并后代码）**：`/health` 200 ready（model `Fun-CosyVoice3-0.5B-2512`）、`/health/live` 200（alive/ready）；**主 API 同款 provider TTS 成功**——`provider=local-cosyvoice latency_ms=21896 bytes=220844`、RIFF/WAV、SHA-256 `E78CC2FE0AB4D894160033F1B6975F9B802275CCD0ADE990EDAE34C688AA4ABD`（原始 WAV 仅存 gitignored `.verify/` 不入库；回填回合独立重算字节数/SHA-256 逐项一致）；此前 smoke provider TTS 亦成功（241964 bytes、`riff_wav=yes`），但 ASR health 因 WSL 转发层超时未通过（`asr=FAIL tts=PASS`）。
- **自然监控如实（计划任务自然轮，非手动触发；+08:00；R1 追加后完整口径）**：11:45 基线轮 pipeline/monitor overall **ok**（五端点全 200，funasr-health 3.281ms、cosyvoice-health 4.615ms）；**12:00–13:30 共 7 轮生产监控同构失败**——每轮六容器 compose 状态 ok（6/6 healthy）、Web root/login 与 API health 均 200（延迟约 1.3–11.9ms），**仅 Windows 侧 funasr/cosyvoice 两 loopback 端点 5s（request_timeout_seconds=5.0）TimeoutError**；monitor `overall_status=incomplete`/`partial=true`（compose_ps/containers/logs ok、endpoints failed）、pipeline `overall_status=failed`（monitor exit 2、history/insights 因失败 skipped、lock 正常获取/释放）；回填核对时点 13:45 轮工件已再落同签名第 8 轮。**不是引擎本体死亡（supervisor 现场取证）**：WSL 内部直连 FunASR `/health` 曾返回 200、CosyVoice PID 26008 持续存活、CosyVoice Windows 侧曾短暂恢复 200；**Windows 侧 8010/8011 listener 由 wslrelay.exe PID 17936 持有（listener 启动 2026-09-12 20:44:46，同一实例跨 M14-24/M14-25 两次故障窗口在场），`wsl.exe` 管理面间歇 `WSL/Service/0x8007274c` 或 `TimeoutExpired`**。
- **回填回合只读核对（全部通过；R1 追加后合计）**：本地 git 谱系（merge 完整哈希/双亲/主题、canonical main 一致、feature head 逐字）；**29 项验收证据工件 + R1 追加 14 份轮次工件（12:15–13:30 六轮与 13:45 同签名轮的 monitor/pipeline JSON）**字节数/SHA-256 现场重算（WAV 与 provider 留档内嵌值逐字一致；monitoring 四 JSON 与 `SHA256SUMS.txt`（工具产物，不入库） 一致；14 份轮次工件逐份解析同构签名逐项一致）；前后 manifest PID/started_at、stop fail-closed 与重试文案、偏移日志硬证据逐条、监控工件逐项解析（overall/采集器/端点/超时口径/lock）；变更面核对 + `git diff --check` + Markdown 链接检查。**未运行**：任何网络 CI 查询、任何生产服务/容器/voice 进程操作、任何计划任务命令（含只读 status）、任何 monitor/history/insights/pipeline 执行面、任何网络部署、任何 WSL 重启/进程查询（wslrelay/管理面事实为 supervisor 现场取证口径）。
- **边界（诚实口径，R1 追加后）**：M14-25 验收只覆盖 **offline fast path 重启幂等**（一次受控重启 + 日志硬证据 + 禁用模式 grep + 稳态健康 + TTS 冒烟）——**不宣称 WSL localhost 转发长期稳定、不掩盖 12:00–13:30 七轮 pipeline failed、不得宣称全绿**；**Windows→WSL loopback/relay 稳定性是新生产阻塞**（wslrelay.exe PID 17936 持有 8010/8011 listener、`wsl.exe` 管理面间歇 `0x8007274c`/`TimeoutExpired`——建议 M14-26 聚焦 relay 稳定性、FunASR health facade/sidecar、避免监控 history/insights 因 relay 层失败长期 skipped，**不能写成 M14-25 回归**）；`production_ready=false` 不变。证据 `docs/evidence/m14-25-cosyvoice-offline-restart/README.md` §8（§8.5–§8.8 含 R1 七轮口径）。

## 前一任务（M14-25 CosyVoice bootstrap 离线重启幂等修复，已随 PR #104 合并 main 并经受控生产验收）

**M14-25 CosyVoice bootstrap 离线重启幂等修复（offline fast path：本地运行时契约全过即跳过全部 pip/网络安装段）**（分支 `fix/m14-25-cosyvoice-offline-restart`（基于 `origin/main@1f58800`，即 PR #103 merge commit，本地 git 可验证；开发中途按 supervisor R1 指令 rebase 自 `165ca5c` 至 `1f58800`，代码/测试修改与 M14-24 回填 docs 零交集、无冲突）；本 Claude 开发回合独占 worktree，仅做**一个本地 commit**，supervisor 审查与 remote 发布（push/PR/合并）在其后进行。**合并收口（回填 2026-09-14）：已随 PR #104 合并 main——merge commit `d54ad5b51ec7653c592786399f37a778f8c07e5d`（feature head `98a2d773c8e098e4a2ebf4328f82ccdcc25023b6`，本地 git 可验证），PR CI 5/5、合并后 main CI run `34803270943` rerun 后 5/5（首败为 Docker Hub redis 拉取连接重置，supervisor 验收事实）；遗留边界「真实离线生产重启需 supervisor 合并后受控复验」已由本验收回填闭环（受控重启 offline fast path 命中、零网络安装/零模型下载、稳态健康 + 主 API TTS 成功）——下文开发时点表述为快照**。背景：M14-24 受控生产重启实证 PID 18447 在模型/venv/wetext 缓存完整时仍因脚本无条件 pip upgrade/install 与 CUDA closure 恢复联网而中止（PyPI 不可达），最终 PID 19132 只是网络恢复后成功、非幂等修复；全程零生产触碰：不启停/重启 CosyVoice/FunASR/容器/计划任务，不执行 WSL 生产 bootstrap，不改生产 artifacts/.verify，不读取或输出任何密钥）：

- **修法（`tools/voice/bootstrap_cosyvoice_wsl.sh`，单一事实源）**：四道门禁（pip check / CUDA closure 运行期一致性探针 / `import cosyvoice.cli.cosyvoice` / torchaudio WAV 加载探针）**原样函数化**为 `gate_pip_check`/`gate_consistency_probe`/`gate_import_probe`/`gate_wav_probe`（heredoc 探针逐字搬入、CUDA closure 契约表 18 项不动）；venv 就绪后先以四道门禁做 fast path 判定——**当且仅当全部通过**：跳过整个依赖安装段（pip upgrade / cu128 初始安装 / 最小与完整清单 / 终局 CUDA 闭包恢复五类联网命令零执行），日志明示 `offline fast path 命中`，直达模型检查/wetext/bridge 启动；**任一失败**：日志 `offline fast path 未命中` 点名缺失项（venv 缺失/pip check/一致性/import/WAV 五类原因），进入既有安装/恢复路径，安装后门禁照常 fail-closed。判定只依据本地解释器+本地 metadata+本地探针，绝不先联网探测可用性；判定与安装后门禁调用同一组函数——无第二套契约逻辑（双事实源）。
- **既有门禁零弱化**：模型 payload 四文件判定、ModelScope 缓存回落、`COSYVOICE_SKIP_DOWNLOAD=1` 缺模型 fail-closed、wetext payload 判定与 local-only 语义、bridge 启动段全部原样（fast path 命中时照常执行——本就是幂等本地检查）；反绕过契约（无 --no-deps/--force-reinstall、triton 不降级、dist-info 不触碰、pip check 不可短路）全部保留。
- **测试（TDD RED→GREEN，扩展 `services/api/tests/test_voice_local_scripts.py` 5 项）**：文本契约（单一事实源/判定块零网络/五类原因点名/五类安装命令在跳过守卫块内/门禁调用序/模型-wetext-bridge 段在守卫块外）+ **行为实证 2 项**（fake venv：python/pip 桩逐次记录 argv；fake git 仓库固定 commit；fake 模型四载荷 + wetext 四 FST；hit 场景全程零 install/upgrade/index-url、只有只读 check/freeze；miss 场景走安装路径 + 门禁 fail-closed exit 1）。RED 实证：实现前 5 项全失败且均为功能缺失（命中/未命中日志缺失、门禁函数锚点缺失、`pip check 门禁调用应恰一处 assert 0 == 1`），行为测试 stdout 确认零 `Cloning into`（无 clone/路径/harness 污染）。**上一回合教训（R1 收口）**：初版 fake 布局少拼一层 `cosyvoice/` 致 `.git` 检测落空、旧脚本真实 clone github.com——本轮数据全部对齐脚本拼接路径并在运行前加防错位 assert（`.git` 不在预期路径即测试失败而非联网）。
- **验证（开发回合，零生产触碰）**：`test_voice_local_scripts.py` **43 passed/1 skipped** + `test_voice_service_control.py` **64 passed**（合计 107/1；voice_service_control.py 零改动——launcher 只透传环境后 exec bootstrap，fast path 是脚本内部行为）+ `bash -n`（套件内复盖）+ `py_compile` 测试文件 + `ruff check services/api` + `git diff --check` 全过。
- **边界（诚实口径）**：开发验证是本地/契约验证（fake venv/payload/git + 文本锚点）——**真实离线生产重启（生产 WSL/venv/模型、断网形态）需 supervisor 合并后受控复验**；门禁探针理论上不可见的 venv 损坏仍会落入安装路径（M14-16/17/18 全部实证盲区已被 pip check+import+WAV 探针覆盖）；命中时四探针各跑一次（数秒-数十秒）即达启动段，离线重启不再依赖网络；全新机器不受影响；`production_ready=false` 不变。证据 `docs/evidence/m14-25-cosyvoice-offline-restart/README.md`。

## 前一任务（M14-24 生产验收回填，docs-only 已随 PR #103 合并 main）

**M14-24 生产验收回填（docs-only，零代码/零生产触碰）**（分支 `docs/m14-24-production-acceptance`（基于 `main@165ca5c`，即 PR #102 merge commit `165ca5caff9b48e8514a741e77fe3420b12b5fee`，本地 git 可验证）；本 Claude 开发回合独占 worktree，开发时点按任务书以未提交工作树交付，**合并收口：已随 PR #103 合并 main——merge commit `1f58800`（feature head `c112fbb`，本地 git 可验证）**。背景：Codex supervisor 已于 2026-09-13 在获准窗口完成 M14-24 合并后的受控生产重启与验收，本切片把验收事实回填入库，收口 M14-24 开发切片遗留边界「生效时机：本回合零重启，随获准窗口下一次重启生效」；全程不修改生产代码/测试/`.verify/**`/`artifacts/**`（canonical 证据仅只读核对），不触碰 Docker/计划任务/服务，不启停任何生产容器或 voice 进程，原始 WAV 绝不入库（仅存 gitignored `.verify/`），不输出任何密钥或 env 值）：

- **合并与 CI（supervisor 验收事实 + 回填回合本地 git 谱系核对）**：PR #102（M14-24 修复）已合并 main——merge commit `165ca5caff9b48e8514a741e77fe3420b12b5fee`（parents `c4bda69`（PR #101 merge）+ feature head `91da769`，主题 "Merge pull request #102 from swsgbl/fix/m14-24-voice-health-latency"；origin/main == 该提交，本地 git 可验证）；PR CI **5/5 job success**、合并后 main CI run `34766519950` **5/5 job success**（CI 两项为 supervisor 验收事实，回填回合未发起网络查询）。
- **受控生产重启时间线（supervisor 获准窗口执行；回填回合零生产操作；时间口径 +08:00）**：旧 CosyVoice PID 7481 优雅退出（即 M14-19 条目留档的 2026-09-13 05:54+0800 spawn 的 WSL 进程，跨文档一致）；第一次新启动 PID 18447 于 bootstrap 阶段中止——PyPI 网络不可达，且模型/依赖缓存已完整仍强制 pip 联网 → 暴露 **M14-25 阻塞点：离线重启不幂等（缓存完整仍强制 pip 联网）**；最终 PID 19132 于 2026-09-13T23:51:10+08:00 启动成功——端口 8011、service manifest managed-running、运行合并后 `main@165ca5c` 的新 bridge。
- **readiness/lifecycle 实测语义**：bridge 端口先监听；模型 loading 期 `/health` 503；模型加载完成后 `/health` 200 ready（体含 model `Fun-CosyVoice3-0.5B-2512`）；`/health/live` 恒 200，体 `{"status":"ok","liveness":"alive","readiness":"ready"}`——**liveness ≠ readiness**，不得把 liveness 说成 readiness。
- **真实 TTS 冒烟（新进程、合并后代码）**：耗时 **18467ms**；输出 **405164 bytes**；SHA-256 `C54E871D6FD12022085713D2A52DD3ED0483FF4C3A30A643D23958EC42E33DE3`；文件头 RIFF/WAVE；原始 WAV 仅存 gitignored `.verify/artifacts/m14-24-production-acceptance/`，不入库（回填回合独立重算字节数/SHA-256/文件头，逐项一致）。
- **合成期间并发健康探针**：**28 probes**（`/health/live` ×14 + `/health` ×14），**非 200 计数 = 0**；`/health/live` max **409.981ms**、mean ≈**38.35ms**；`/health` max **9.708ms**、mean ≈**4.61ms**（全部样本 < 5s 监控 GET 超时口径）；并发合成输出 **585644 bytes**、SHA-256 `92E2A5FADD4DCEF4ACE0D700123A8B3F5EF7373D0E05C2F0B74797865E8DD798`。对照修复前合成负载 1001ms/>5s 超时形态，`/health` 回个位数毫秒（单轮口径，见边界）。
- **新进程后自然监控观察：00:00 与 00:15 两轮均正常（非手动触发；00:15 轮为 supervisor R1 修正补充）**：①00:00 轮——`pipeline-20260913-160025` overall_status=**ok**（monitor→history→insights 三步全 ok、exit 0、lock acquired/released=true）；`monitor-20260913-160023` **34 检查 ok=34/warn=0/critical=0**；六容器全部 healthy；**restart 增量全 0**（M14-23 增量语义，基线 `monitor-20260913-154501`，api 累计 restart_count=1 不变、当轮 delta=0）；端点全 200：web-root 4.618ms、web-login 1.659ms、api-health 11.709ms、FunASR `/health` **3.346ms**、CosyVoice `/health` **12.417ms**。②00:15 轮（`2026-09-13T16:15:57Z` = 本地 2026-09-14 00:15:57+08:00）——`pipeline-20260913-161559` overall_status=**ok**（三步全 ok、exit 0）；`monitor-20260913-161557` **34 检查 ok=34/warn=0/critical=0**；六容器全部 healthy；**restart 增量全 0**（滚动基线 `monitor-20260913-160023`，api 累计不变、当轮 delta=0）；端点全 200：web-root 7.731ms、web-login 12.052ms、api-health 12.362ms、FunASR `/health` **13.161ms**、CosyVoice `/health` **13.243ms**。工件时间戳为 UTC（00:00 轮 16:00:23Z = 本地 00:00:23+08:00，晚于 23:51:10+08:00 进程启动约 9 分钟，时序吻合）——**两轮自然观察仍不能证明长期稳定性**。
- **回填回合只读核对（全部通过）**：本地 git 谱系（merge 完整哈希/双亲/主题、origin/main 一致）；两 WAV 字节数/SHA-256/RIFF 头独立重算逐项一致；`health-probes.json`（工具产物，不入库） 28 样本逐条清点与统计复算（live 求和 536.875/14≈38.35ms、health 求和 64.504/14≈4.61ms、max 409.981/9.708ms、非 200 为 0）与验收口径吻合；monitor/pipeline 工件逐项核对（两轮 overall/计数/六容器/restart delta/两端点延迟 3.346/12.417 与 13.161/13.243ms）；变更面核对 + `git diff --check`。**未运行**：任何网络 CI 查询、任何生产服务/容器/voice 进程操作、任何计划任务命令（含只读 status）、任何 monitor/history/insights/pipeline 执行面。
- **边界（诚实口径）**：单机、单轮真实冒烟 + 00:00/00:15 两轮自然观察——**两轮自然观察仍不能证明长期稳定性，也不是高精度 benchmark**；funasr 上游事件循环阻塞仍未修复（ASR 负载期 warn/incomplete 属预期、非回归，本轮 3.346ms 为空闲/轻载时点事实）；cosyvoice bootstrap 离线重启不幂等为下一个功能切片（**M14-25**）；`production_ready=false` 不变。证据 `docs/evidence/m14-24-production-acceptance/README.md`。

## 前一任务（M14-24 语音健康端点延迟/劣化生产阻塞修复，已随 PR #102 合并 main 并经受控生产验收）

**M14-24 语音健康端点延迟/劣化生产阻塞修复（cosyvoice bridge 健康面分层 + 有界分块转换；funasr 根因确认为上游包、记残余风险）**（分支 `fix/m14-24-voice-health-latency`（基于 canonical `main@c4bda69`，即 PR #101 merge commit，本地 git 可验证）；本 Claude 开发回合独占 worktree，仅做**一个本地 commit**，supervisor 审查与 remote 发布（push/PR/合并）在其后进行。**合并收口（回填 2026-09-14）：已随 PR #102 合并 main——merge commit `165ca5caff9b48e8514a741e77fe3420b12b5fee`（parents `c4bda69` + feature head `91da769`，本地 git 可验证），PR CI 5/5 job success、合并后 main CI run `34766519950` 5/5 job success（supervisor 验收事实）；遗留边界「生效时机：本回合零重启、随获准窗口下一次重启生效」已由 M14-24 验收回填闭环（受控重启 PID 19132 运行合并后代码 + 真实 TTS 冒烟 + 合成负载 28 并发探针零非 200 + 自然监控 00:00/00:15 两轮 ok）——下文开发时点表述为快照**。生产触发（自然监控只读工件，2026-09-13 UTC）：14:00/14:45 两轮 overall warn——funasr-health 3619.495/4813.322ms、cosyvoice-health 1001.190ms；14:15/14:30 两轮 funasr+cosyvoice **双双 5s 超时**（TimeoutError → 采集器 failed → partial → incomplete）；六容器全程 healthy/running、restart 增量 0。全程零生产触碰：不停/启/重启任何服务、容器或 voice 进程，零 Docker 变更，零计划任务变更，零监控管道执行，监控阈值零改动（不遮蔽告警）；测试全部合成/fake；不输出任何密钥或 env 值）：

- **根因（代码级，两引擎）**：①funasr-health（8010）——上游 `funasr==1.4.15`（bootstrap 固定版本）`_server_app.py`（工具产物，不入库） 的转写/健康处理器同跑单 uvicorn 事件循环，且 CPU 推理（`model.generate`）与惰性模型加载内联阻塞事件循环——空闲 3ms ↔ 负载 3.6s/4.8s/>5s 形态完全吻合；第三方包，本仓纪律不修改第三方文件，**本切片不改 funasr 数据面**（避免给生产 ASR 主路径引入新故障域）；②cosyvoice-health（8011，本仓 bridge）——`/health` 本身零锁只读 phase（设计正确，保留原样），真实劣化源是合成在推理锁内做 `torch.cat` + **整张量单次 `tolist`**（非抢占 C 调用，长音频毫秒-秒级独占 GIL）饿死健康线程，且进程缺与模型状态解耦的轻量 liveness（进程死与模型忙不可区分）。
- **修复（`tools/voice/cosyvoice_openai_bridge.py`，三处）**：①新增 `GET /health/live` 轻量 liveness——恒 200、不取 `engine.lock`、不触发模型工作，`readiness`（loading/ready/failed）如实透出（诚实降级：引擎失败时 liveness 200 + readiness=failed）；②`/health` readiness 契约**逐字节向后兼容**（loading/failed→503 固定文案、ready→200 `{"status":"ok","model":...}`；既有消费方监控/voice_service_control/冒烟零改动）；③合成路径有界化——`_tensor_to_samples`（duck-typed，torch 张量与测试 fake 同形）+ `SAMPLE_CHUNK_SIZE=50_000` 分块转换，推理锁收窄到模型前向、cat/展平/转换移出锁外，块间显式 `yield_fn(0)` 释放 GIL；`chunk_samples ≤ 0` ValueError（fail-closed）。
- **测试（新增 `services/api/tests/test_voice_health_bridge.py` 14 项，TDD RED→GREEN）**：liveness 三态/冷启动、`/health` 三态逐字节向后兼容回归锁、显式持推理锁下两健康端点即刻应答（计时上界对齐监控 5s 口径）、8 路并发 `/health/live` 全 200、分块边界/yield 次数/空短输入/参数守卫、`SAMPLE_CHUNK_SIZE` 有界性与接线、文本锚点 + 无密钥形态。RED 实证：实现前 11 项失败且均为功能缺失（404/AttributeError/锚点缺失），3 项向后兼容回归锁按设计实现前即通过。
- **验证**：聚焦新套件 **14 passed** + 邻居 `test_voice_local_scripts.py` **40 passed/1 skipped**（既有 bridge/脚本契约零回归，合计 54）+ ruff（bridge + 新测试）+ `py_compile`（bridge）+ `git diff --check` 全过；变更面 = bridge 1 个代码文件 + 新测试 1 个 + 4 个文档（evidence README 新建、CHANGELOG、PROJECT_STATUS 本条目、ROADMAP）+ `tools/voice/README.md` 表格行。
- **边界与残余风险（诚实口径）**：①**funasr-health 未修**（上游事件循环内联阻塞）——ASR 负载期间仍可能再现秒级延迟/5s 超时/incomplete；后续切片建议（需 supervisor 授权）：跟踪上游修复或在 8010 前引入本仓轻量 health facade（缓存式 readiness + 透明代理 + voice_service_control 生命周期契约同步）——均超出本切片窄边界；②cosyvoice 第三方内部（frontend FST、torch 算子间循环）极端 CPU 饱和下仍可能持 GIL——本修复消除的是本仓自有非抢占窗口，降低而非根除；③生效时机：本回合零重启，bridge 新代码随 supervisor 获准窗口的下一次 voice 引擎重启生效，生效前监控按旧代码形态记录；④监控预期（生效后）：cosyvoice-health 合成负载期回毫秒级基线、冷启动/失败期 `/health` 仍诚实 503、funasr-health 行为不变；⑤不构成语音链路 production readiness 宣称，`production_ready=false` 不变。证据 `docs/evidence/m14-24-voice-health-latency/README.md`。

## 前一任务（M14-23 restart 增量语义生产验收回填，docs-only 已随 PR #101 合并 main）

**M14-23 restart 增量语义生产验收回填（docs-only，零代码/零生产触碰）**（分支 `docs/m14-23-restart-delta-production-acceptance`（基于 `main@6efcdfd`，即 PR #100 merge commit `6efcdfdf46ff1638e41ee59f5329de544cdeb858`，本地 git 可验证）；本 Claude 开发回合独占 worktree，仅做**一个本地 commit**，supervisor 审查与 remote 发布（push/PR/合并）在其后进行。背景：Codex supervisor 已于 2026-09-13 完成 M14-23 合并后的真实计划任务验收，本切片把验收事实回填入仓库，收口 M14-23 遗留边界「真实计划任务调度下的新语义验证尚未运行」；全程零代码/零测试/零 workflow 改动，不触碰任何生产服务/计划任务/容器/voice 进程，不运行 monitor/history/insights/pipeline 任何执行面，canonical `.verify` 工件仅只读核对，不输出任何密钥或 env 值）：

- **合并与 CI（supervisor 验收）**：PR #100（M14-23 `feat/m14-23-restart-delta-monitoring`，feature head `5926172` 含 R1 加固）已合并 main——merge commit `6efcdfd`（完整 `6efcdfdf46ff1638e41ee59f5329de544cdeb858`，parents `73d0443`（PR #99 merge）+ `5926172`，回填回合本地 git 核对 `merge-base --is-ancestor 5926172 6efcdfd` 为真）；PR CI run `34750025828` 与合并后 main push CI run `34750207530` 均 completed/success **5/5 job**（supervisor 验收事实，本回填回合未发起网络查询）。
- **计划任务自然调度两轮（零手动触发）**：`AIOS-Monitoring-Pipeline` 于合并、canonical main 检出更新后按 PT15M 自然触发——18:00:01 与 18:15:01（+08:00）两轮均 Last Result=**0**（管道报告 started `10:00:02Z`/`10:15:02Z` 逐秒对应）；17:45 一轮（`monitor-20260913-094502.json`）（工具产物，不入库）仍为合并前旧代码旧语义。
- **语义翻面核心证据（三轮 monitor 工件逐项对照，SHA-256/字节数入档证据 README）**：17:45 旧语义轮 overall **warn**（ok=33/warn=1，api 累计 restart_count=1，detail `restart_count=1`，无 restart_evaluation）；18:00 新代码轮 `monitor-20260913-100002.json`（工具产物，不入库） overall **ok**/`monitoring_ready` **true**/counts 34/0/0——api 累计 1 不变、同容器实例（三轮 started_at 逐字相同）、restart_evaluation {baseline ok → source `monitor-20260913-094502`（**旧 v1 工件作基线——向后兼容路径生产实证**），state ok/reason stable/**delta 0**}、check detail `restart_count=1 delta=0 baseline=…`；18:15 轮同构保持（滚动基线 `monitor-20260913-100002`）——**37 连 warn 首轮按设计恢复 ok 并保持，无抖动、无重建/重置误报**。
- **两轮管道报告**（gitignored，安全摘要入库）：`pipeline-20260913-100006.json`（工具产物，不入库）/`pipeline-20260913-101507.json`（工具产物，不入库） 均 overall ok、三步 monitor → history → insights 全 ok exit 0、lock acquired/released=true；durations monitor 4.068/4.947s、history 0.364/0.31s、insights 0.282/0.201s（monitor 步较 M14-22 轮 1.27–1.76s 上升，与基线解析读取 prior 工件一致，仍远低于 PT12M/540s 预算）；**回填回合对两轮 monitor JSON 与 18:15 history.jsonl/insights.json 独立重算 SHA-256/字节数——与管道报告留档值逐项一致（哈希链复核）**。
- **18:15 刷新后 history/insights**：history **40 样本 ok=3/warn=37/critical=0**（最新行 `2026-09-13T10:15:02Z` ok——api 累计 1 与 restart_evaluation state ok/reason stable/delta 0 同档并存，2 行携带评估字段）；insights 40 样本 ok=3、**当前 ok 连胜 ×2**、**最长 non-ok 连败 37 恰终止于旧语义最后一轮（09:45:02Z）**、**恢复转移恰 1 次 @ 10:00:02Z（warn→ok）**、api `restart_delta_total=0`/`restart_event_count=0`/`restart_recovery_count=0`（累计 `restart_total=39` 与增量口径明确区分——新语义两轮零 restart 事件）。
- **文档收口**：新增 `docs/evidence/m14-23-restart-delta-production-acceptance/README.md`（合并与 CI / 计划任务 / 三轮语义对照表 / 两轮管道产物 SHA-256+字节数表 / history 与 insights 事实 / 只读验证口径 / 结论边界；不复制 gitignored 原始工件，无绝对路径/容器 ID/密钥）；本文件（M14-23 开发切片降级前一任务并补合并与验收收口）、`docs/CHANGELOG.md`（Added 首条 docs-only 回填）、`docs/ROADMAP.md`（M14-23 收口 + 下一阻塞点更新）、`tools/ops/README.md`（monitor/history/insights 三段 M14-23 状态升级为已验收 + pipeline/insights 段 M14-22 建议闭环注记）同步。
- **验证（docs-only 口径，零生产触碰）**：本回填回合仅只读操作——本地 git 谱系核对（merge parents/ancestor/提交主题）；canonical `.verify` 工件读取与 SHA-256/字节数独立重算比对（见上）；变更面核对（仅本条目所列 5 个文档文件）；Markdown 链接/引用扫描；`git diff --check`。**未运行**：monitor/history/insights/pipeline 任何执行面、任何计划任务命令（含只读 status——计划任务事实为 supervisor 验收时点结果）、任何生产服务/容器/voice 进程操作、任何网络 CI 查询；测试结果沿用 M14-23 开发切片已验证口径（监控家族五套件 618 passed / 全量 34 failed 与 main 既有失败同域），未重跑。
- **边界（诚实口径）**：两轮自然调度验证的是**恢复语义正确性与短期（两轮窗口）稳定性**——不构成外部告警接入、指标时序存储/查询、长期稳定性、跨机监控的验证，更不构成 production readiness 宣称；重建/重置/baseline-missing 路径的真实生产触发尚未发生（仅契约测试覆盖）；未决项保留：外部告警、时序存储、阈值随时间标定、真实客户端验收、>60s/真实负载/跨机长稳、AGC 发布、更长时间窗口的调度连续性与增量语义观察；`production_ready=false` 不变。

## 前一任务（M14-23 监控 restart 增量语义修复，已随 PR #100 合并 main 并经真实调度验收）

**M14-23 监控 restart 增量语义修复（区分 Docker 累计 RestartCount 与当轮新增增量，含恢复/重建/重置语义；含 supervisor R1 加固 amend）**（分支 `feat/m14-23-restart-delta-monitoring`（基于 `main@73d0443`（PR #99 merge），本地 git 可验证）；本 Claude 开发回合独占 worktree，仅做**一个本地 commit**（supervisor R1 修正以 amend 并入，单一 commit 约束保持），supervisor 审查与 remote 发布（push/PR/合并）在其后进行。**合并收口（回填 2026-09-13）：已随 PR #100 合并 main——merge commit `6efcdfdf46ff1638e41ee59f5329de544cdeb858`（parents `73d0443` + feature head `5926172`，本地 git 可验证），PR CI run `34750025828` 与合并后 main CI run `34750207530` 均 5/5 job SUCCESS；遗留边界「真实计划任务调度下的新语义验证」已由 M14-23 验收回填于 2026-09-13 闭环（18:00/18:15 两轮自然调度，37 连 warn 首轮恢复 ok）——下文开发时点表述为快照**。动机：M14-22 验收的 17 连 warn 生产事实——容器 RestartCount 是 Docker 的累计事实，旧 `container-restarts` 阈值按累计值判定 → api restart_count=1 的健康栈（6/6 服务 healthy、5/5 端点 200）永久停留 warn。本切片只修监控家族三工具的语义契约与测试文档——全程 fake/合成/临时目录，零生产执行、零计划任务触碰、零 canonical `.verify` 触碰）：

- **monitor（`tools/ops/production_monitor.py`）**：`container-restarts` 阈值判定改为**当轮新增增量** = 当前累计 − 基线累计；基线 = 本轮工件目录内**最新合法的 prior 完整** monitor JSON 工件（R1 加固后合法身份 = schema/tool/**milestone**/mode 四件套 + `partial` 恒布尔 `False`——缺失/字符串/整数 partial 一律不可作基线 + `started_at_utc` 为 canonical 形态（`%Y-%m-%dT%H:%M:%SZ` 且日历合法——畸形/缺失值绝不复制进 baseline.collected_at）+ 六容器事实齐全；`resolve_restart_baseline` 纯本地只读 fail-safe——零 shell=True/零网络/零写盘/零额外生产读取，**symlink 防御**（symlinked 目录/祖先 → missing/artifact-dir-unreadable 绝不跟随；symlinked 候选计 invalid_skipped 而不跟随），目录缺失/不可读 → missing 固定词汇 reason，非法候选显式 `invalid_skipped_count` 绝不静默当零基线；v1 旧工件（无评估字段）照常作基线）。语义（`evaluate_restart_state` 纯函数，逐服务）：同实例（started_at 一致）增量 0 → ok——**存量 warn 下一稳定调度恢复（M14-23 核心目标）**；增量含边界 ≥1/≥5 → warn/critical；`started_at` 变化 = 容器重建、累计下降 = 计数重置 → 各发**一轮可见 warn**（负增量绝不静默映射为零，delta=None），下一稳定轮恢复 ok；无基线：count 0 → ok、达阈值 → 一次性 baseline-missing 可见告警（下一轮以本轮工件为基线即恢复）。累计 `restart_count` 采集事实照实入档不变；报告加法字段 `threshold_results.restart_evaluation`（baseline 元数据 + 逐服务 state/reason/delta；reason 固定词汇 stable/delta/baseline-missing/container-recreated/counter-reset/facts-missing）；check_id 仍 `container-restarts`；plan 模式零状态面不变；REPORT_BOUNDARIES 增量语义注记 + Markdown 增量评估行。
- **history（`tools/ops/monitoring_history.py`）**：入档 monitor 加法字段——缺省 = v1 旧工件（合法，记录不带新键，旧记录/旧消费者零破坏）；在场即严格校验（固定词汇/六服务全集/delta int≥0 或 None/stem 白名单/时间戳格式 + **R1 baseline 元数据一致性**：status=ok 恒 reason=None + 白名单 stem + canonical collected_at；status=missing 恒固定词汇 reason ∈ {artifact-dir-missing, artifact-dir-unreadable, no-prior-artifacts, baseline-not-resolved} + 空元数据；status=unusable 恒 no-usable-prior-artifacts + 空元数据；违规 `restart-evaluation` fail-closed 输出零写入）。记录规范化 `restart_evaluation`（baseline 元数据 + states/reasons/deltas——重建/重置事件留痕，不可比增量恒 None）；摘要新增 `restart_delta_totals`/`restart_event_totals`/`restart_delta_sample_count`（诚实区分「无增量数据」与「测得为零」）+ Markdown 增量评估行，**累计 `restart_totals` 口径不重定义**。
- **insights（`tools/ops/monitoring_insights.py`）**：行级可选加法字段（缺省 = 旧 history 行照常可读——增量键在场为 0；在场即严格校验，词汇单一事实源 = monitoring_history——含同一 R1 baseline 元数据一致性联动校验）；`service_summary` 逐服务区分**累计** `restart_total`（口径不变）与当轮 `restart_delta_total`/`restart_delta_samples`/`restart_event_count`/`restart_recovery_count`（恢复 = 事件→非事件转移，legacy 行后转移不可证不计）；Markdown 服务表分列（总计（累计）/增量/事件/恢复）+ 口径注记；monitor 工件目录委托路径自动携带新字段。
- **契约测试（TDD RED 先行后 GREEN，含 supervisor R1 加固回归）**：`test_production_monitor.py` **228 项**（新增 39：基线解析 ×10——最新合法/缺目录/不可读/跳过非法显式计数/全不可用/partial 严格布尔 ×3 形态/milestone 锚/canonical started_at_utc ×6+缺失/非 monitor 名忽略/零 shell 零网络/symlink 目录拒绝（真实 FS + monkeypatch 双锁定）/symlink 候选计 invalid 不跟随；增量阈值边界参数化（0/稳定/1/4/5/30）；存量不变恢复 ok；无基线 0/1/4/5；重建一轮 warn 后恢复；重置一轮 warn 负增量不归零；facts-missing；加法 schema/plan 零状态；Markdown 行；e2e 存量 warn 恢复 + 零额外生产读取；e2e 两轮首轮 warn 次轮 ok）；`test_monitoring_history.py` **119 项**（新增 35：规范化入档/重建重置留痕/旧工件记录形态不变/畸形 ×26 fail-closed（含 unhashable 值与 R1 baseline 一致性 ×12）/一致性接受面 missing ×4 + unusable/摘要增量事件口径/legacy-only 零增量诚实计数）；`test_monitoring_insights.py` **125 项**（新增 32：增量/事件/恢复语义（legacy 行后不计恢复）/legacy 可读/畸形行 ×24 拒绝（含 unhashable 值与 R1 baseline 一致性 ×12）/一致性接受面 missing ×4 + unusable/Markdown 分列/monitor 目录委托携带）；RED 实证：实现前 monitor 15 failed + 9 errors（`RestartBaseline` 缺失）、history 15 failed、insights 14 failed；R1 修正前 monitor 10 failed（milestone/canonical/symlink）、history 11 failed、insights 11 failed（baseline 一致性）——全因功能缺失非 typo。
- **R1 修正（supervisor 评审，2026-09-13，amend 并入同一本地 commit）**：①基线合法身份收紧——`parse_baseline_facts` 增 `milestone == MILESTONE` 锚与 `started_at_utc` canonical 形态校验（`%Y-%m-%dT%H:%M:%SZ` 且日历合法；畸形/缺失值整件不可作基线，绝不复制进 baseline.collected_at）；②基线解析 symlink 防御——symlinked 工件目录/祖先 → `missing/artifact-dir-unreadable`（固定词汇、无路径回显、绝不跟随），symlinked 候选文件计 `invalid_skipped` 而不跟随（Windows 测试以 monkeypatch 锁定 + 真实 FS symlink 测试双覆盖）；③history/insights baseline 元数据一致性联动校验——status ok 恒 reason=None + 白名单 stem + canonical collected_at；missing 恰 {artifact-dir-missing, artifact-dir-unreadable, no-prior-artifacts, baseline-not-resolved} + 空元数据；unusable 恒 no-usable-prior-artifacts + 空元数据（词汇单一事实源 = monitoring_history；legacy 缺省字段照常合法）。
- **验证（开发回合，零生产触碰）**：监控家族五套件 **618 passed**（monitor 228 / history 119 / insights 125 / pipeline 67 / pipeline_task 79——后两者零改动回归）；全量 `pytest`（仓库根，R1 amend 后终树复跑）**34 failed / 2604 passed / 34 skipped**（34 failed 与 M14-21 台账记录的 main 既有失败同数同文件域——release/governance/evidence/voice 环境敏感域，非本切片引入；本切片触碰的五套件全绿）；`ruff check services/api/app services/api/tests` + 三工具 **All checks passed**；`py_compile` 三工具过；`git diff --check`/`git show --check` 过、worktree 干净。前端检查（npm typecheck/lint/build）未运行——本切片零前端/web 改动（变更面 = tools/ops 三工具 + 三测试文件 + 四文档）。
- **边界（诚实口径）**：**真实计划任务调度下的新语义验证尚未运行（开发时点快照；已由 M14-23 验收回填于 2026-09-13 闭环——合并后 18:00/18:15 两轮自然调度，预期行为逐项兑现：api restart_count=1 不变 → 当轮增量 0 → overall_status 恢复 ok、warn 连（终值 37）收敛）**——本切片开发回合未运行任何真实 monitor/history/insights/管道执行、未触碰计划任务与生产服务；仍未完成：外部告警接入、指标时序存储/查询、阈值随时间标定、跨机监控；`production_ready=false` 不变。

## 前一任务（M14-22 生产监控三步管道验收回填，docs-only 已交付）

**M14-22 生产监控三步管道验收回填（docs-only，零代码/零生产触碰）**（分支 `docs/m14-22-monitoring-pipeline-production-acceptance`（基于 `origin/main@1b89d91`，即 PR #98 merge commit `1b89d9182566ba0ff4afe8f02893acefae94fb43`，本地 git 可验证）；本 Claude 开发回合独占 worktree，仅做**一个本地 commit**，supervisor 审查与 remote 发布（push/PR/合并）在其后进行。背景：Codex supervisor 已于 2026-09-13 完成真实生产验收，本切片把验收事实回填入仓库，收口 M14-21 遗留边界「管道真实三步运行与下一轮观察」；全程零代码/零测试/零 workflow 改动，不触碰任何生产服务/计划任务/容器/voice 进程，不运行 monitoring_pipeline execute，不输出任何密钥或 env 值）：

- **验收事实（supervisor 给定；回填回合对 git 与工件事实独立只读复核，见下「验证」）**：①PR #98 已合并 main——merge commit `1b89d91`（parents `9977ece` + feature head `1f131aa`，本地 git 可验证），合并后 main CI run `34737912550` 最终 completed/success、**5/5 job success**（Web、Android、Release tools、Docker、API）；②计划任务 `AIOS-Monitoring-Pipeline` canonical 工具 status 返回 **installed**，Action/参数/cwd/Hidden/触发器/间隔/时限**逐项匹配**，**两轮连续真实调度成功**（R1 修正回填）：Last Run **12:30:01 与 12:45:01（+08:00）两轮均 Last Result=0**、下一轮 13:00——两轮均为 PR #98 合并后的真实调度；③canonical 管道报告两轮（`pipeline-20260913-043007.{json,md}` 12:30 + `pipeline-20260913-044503.{json,md}` 12:45，gitignored `.verify/artifacts/m14-14-monitoring-pipeline/`（本机证据，不入库），仅安全摘要入库）：两轮 `overall_status=ok`、**monitor → history → insights 三步全 ok、exit 0**（第一轮 duration 1.756/3.055/0.432s，第二轮 1.27/0.13/0.143s），lock acquired/released=true；**insights 产物首次由真实计划任务产出（12:30）并在第二轮（12:45）刷新**——首轮 insights.json SHA-256 `d45c0bccff754eeaa474ab2c6665864ab74385c61f6b2ea6c9941b83b1f6b17b`/6112B、insights-summary.md `89e438d1ff5ca47b13660c28fe03e1fa999d0cde5712acf025f687b7c8ac75b9`/2740B；第二轮 monitor-20260913-044501.json `6006ce2d59de6ee8ebf9d43c6771b791329813c78e442fdac0aa16e3267411d1`/14346B、insights.json `8c82612d87c2bc511dee38cf7b2955c2c83395a3307b7ba95b54929cea6f1cea`/6277B、insights-summary.md `ac661d11fd6edd591332e0e4465e6227aad9012aead8f6d9092435d32b1179c6`/2780B（两轮回填回合独立重算逐项一致）；④monitor 工件两轮结论同构（`monitor-20260913-043002.json`（工具产物，不入库） 12:30 / `monitor-20260913-044501.json`（工具产物，不入库） 12:45，gitignored `.verify/artifacts/m14-12-production-monitoring/`）（本机证据，不入库）：`overall_status=warn`、`partial=false`、**6/6 服务 healthy/running**、**5/5 端点 200** 且延迟全部正常，**唯一 warn = api 容器 restart_count=1 达到 restart_warn=1**（两轮同一静态累计值；阈值计数 ok=33/warn=1/critical=0；monitoring_ready=false）——**不是服务故障**，事实支持「静态累计 restart_count 阈值触发持续 warn，需后续阈值演进/恢复语义处理」；⑤insights-summary.md（12:45 第二轮刷新后）：**18 个历史样本 ok=1/warn=17/critical=0**（较首轮 +1 = 12:45 新样本入档），最新样本 `2026-09-13T04:45:01Z` warn 且服务全 healthy、端点全 200，**当前 warn 连续 17 条**、唯一阈值告警来自 api restart_count=1（历史样本为本地只读工件，不可改动）。
- **文档收口**：新增 `docs/evidence/m14-22-monitoring-pipeline-production-acceptance/README.md`（事实 / 只读验证口径 / 结论边界 / M14-23 建议；不复制 gitignored 原始工件——仅文件名 + SHA-256 + 字节数等安全摘要，无绝对本机路径 / 生产容器 ID / 密钥）；本文件（新增 M14-22 条目 + M14-21 降级前一任务并补合并与验收收口）、`docs/ROADMAP.md`（M14-21 收口 + M14-22 新条目 + M14 下一阻塞点更新为 M14-23 建议）、`docs/CHANGELOG.md`（Added 首条 docs-only 回填）、`tools/ops/README.md`（pipeline / task / insights 三段补 M14-22 验收状态）同步。
- **验证（docs-only 口径，零生产触碰）**：本回填回合仅只读操作——本地 git 核对（origin/main == `1b89d91`、merge parents、PR #98 merge 主题）；`.verify` canonical 工件读取与 SHA-256/字节数独立重算——首轮三份（insights 双产物 + monitor-20260913-043002.json）与第二轮五份（monitor-20260913-044501.json / history.jsonl / history-summary.md / insights 双产物）均与两轮管道报告留档值逐项一致（R1 修正后复核）；变更面核对（仅本条目所列 5 个文档文件）；`git diff --check`；跨文档 M14-21 收口 / M14-22 事实 / M14-23 建议表述一致性检查。**未运行**：monitoring_pipeline execute、任何计划任务命令（含只读 status——计划任务事实为 supervisor 验收时点结果）、任何生产服务/容器/voice 进程操作、任何网络 CI 查询。
- **下一步建议（不在本切片实施）**：**M14-23「监控告警语义修复/阈值演进」**——区分静态累计 restart_count 与新增 restart、引入恢复态语义，目标是不让健康栈长期停留在 warn；在仍不接外部告警的前提下可先修语义。依据：17 连 warn 的生产事实（12:45 第二轮刷新后；服务全 healthy、端点全 200、唯一告警为 api restart_count=1 静态阈值）。
- **边界（诚实口径）**：真实计划任务**两轮连续**调度执行（12:30/12:45 均 Last Result=0、三步全 ok）与 insights 两轮产出/刷新**已验证**（M14-14/M14-20/M14-21 自此经真实调度端到端验收）——**两轮成功证明重复调度执行，不构成长期稳定性证明，更不构成 production readiness 宣称**；**仍未完成**：外部告警接入、指标时序存储/查询、阈值随时间标定（含 restart_count 静态累计语义与恢复态）、真实客户端验收、>60s/真实负载/跨机长稳、AGC 发布；`production_ready=false` 不变。

## 前一任务（M14-21 监控洞察接入持续管道，已随 PR #98 合并 main 并经真实三步运行验收）

**M14-21 监控洞察接入持续管道（monitor → history → insights 三步组合 + insights 默认输入对齐 history canonical 输出，双路径事实源修复）**（分支 `feat/m14-21-monitoring-insights-pipeline`（基于 `main@9977ece`，即 PR #97 merge commit，本地 git 可验证）；本 Claude 开发回合独占 worktree，仅做**一个本地 commit**，supervisor 审查与 remote 发布（push/PR/合并）在其后进行。**合并收口（回填 2026-09-13）：已随 PR #98 合并 main——merge commit `1b89d9182566ba0ff4afe8f02893acefae94fb43`（parents `9977ece` + feature head `1f131aa`，本地 git 可验证），合并后 main CI run `34737912550` 5/5 job SUCCESS；遗留边界「管道真实三步运行与 PT15M 下一轮观察」已由 M14-22 于 2026-09-13 经真实调度验收闭环（首轮 12:30 三步全 ok、insights 产物首次由管道产出）——下文开发时点表述为快照**。动机（双路径事实源实证，2026-09-13）：M14-14 持续管道定时运行持续更新 history（canonical 输出 `.verify/artifacts/m14-13-monitoring-history/`）（本机证据，不入库），但其固定 sequence 只有 monitor→history、永不更新 insights；而 `monitoring_insights.py`（M14-15）默认 source 是本切片历史遗留的 `.verify/artifacts/m14-13-monitor-history-retention/`（本机证据，不入库；仓库现有工具无写入者）——结果是 insights 永久无新鲜输入、定时管道永远不产出洞察。本切片只升级管道契约与路径对齐——全部验证用 fake runner/合成样本/临时目录，零生产管道执行、零生产触碰）：

- **路径对齐（单一事实源）**：`tools/ops/monitoring_insights.py` 的 `DEFAULT_SOURCE` 由平行字符串路径改为**直接引用同仓 `monitoring_history.DEFAULT_OUTPUT_DIR` 常量**（`import monitoring_history as _history` 本就是该工具既有共享模式——STACK_SERVICES/schema 版本常量同源）；契约测试锁定三方 resolve 全等：`monitoring_pipeline.HISTORY_OUTPUT_DIR` == `monitoring_history.DEFAULT_OUTPUT_DIR` == `monitoring_insights.DEFAULT_SOURCE`，且 `monitoring_pipeline.INSIGHTS_OUTPUT_DIR` == `monitoring_insights.DEFAULT_OUTPUT_DIR`——自本切片起 canonical 输入目录恒有写入者（管道每轮 PT15M 更新）。
- **三步序列（不遮蔽语义）**：`tools/ops/monitoring_pipeline.py` 恒为 monitor → history → insights；insights 仅在 **history status=ok** 后运行（history.jsonl 完整落盘才可洞察）；任一前置非 ok（failed/timeout/error/skipped）→ 后续步骤 skipped + 固定词汇原因 `monitor-status-<status>` / `history-status-<status>`（`skipped_step` 泛化为 (spec, prev_step_id, prev_stage)，history 的既有原因字符串逐字不变——兼容面）；insights 自身失败/超时不改变 monitor/history 已入档事实（exit_code/failure_category 原样），仅 overall_status=failed + EXIT 1。
- **白名单第三形态（结构性）**：固定命令白名单新增**唯一** insights 精确形态 `(python, monitoring_insights.py, --execute, --confirm, "EXECUTE READ-ONLY MONITORING INSIGHTS")`（与 `monitoring_insights.CONFIRM_PHRASE` 逐字一致，回归测试锁定；与管道/monitor 门禁短语互不通用）；**恒不带 `--source`/`--output-dir`/`--event-limit`**——canonical 输入经已修正的工具默认值生效，CLI 无任何用户可注入进入命令的参数（注入形态一律 `CommandNotAllowedError` 且内层零调用，测试参数化覆盖）；无 shell=True；子进程 stdout/stderr 仍绝不持久化/回显。
- **超时预算（三步化）**：insights 有界超时 5–50s（默认 15s——纯本地只读工件处理秒级完成即兜底杀停）；monitor 60–540s（默认 480s）与 history 10–120s（默认 45s）界与默认**不变**（兼容面）；三步硬顶之和 540+120+50=710s **< Task Scheduler PT12M=720s** 执行时限 < PT15M 重复间隔（调度器绝不先于内部超时杀整任务，避免击杀留 stale lock）；`monitoring_pipeline_task.py` 头注释与 `test_interval_covers_pipeline_budget` 交叉 pin 同步三步口径（`limit > hard_sum` 严格小于）。
- **报告面（加法演进）**：config 新增 `insights_tool`/`insights_timeout_seconds`/`insights_confirm_phrase`，`sequence` 三步；stages 新增 insights 条目（与 monitor/history 同构：状态/退出码/UTC 起止/时长/固定命令身份（`<python>` 占位无绝对路径）/脱敏错误类别/产物两固定名 insights.json + insights-summary.md + SHA-256 + 字节数；目录缺失 → `artifact-dir-unreadable` 如实入档）；Markdown 表三行 + 序列描述更新；`REPORT_SCHEMA_VERSION` 仍 1（加法演进，既有字段零改动）；安全面不变——无绝对本机路径/无子进程原文/无 env/token，写前 redact_secrets 终防线。
- **契约测试（TDD RED 先行后 GREEN）**：`test_monitoring_pipeline.py` 52→**63 项**（新增 11：三步序列+产物三组发现与 hash / monitor 失败→history+insights 双 skipped / history 失败→insights skipped 原因可见且 history exit 2 如实保留 / insights 失败不改变 monitor/history 事实 / insights 超时类别化 / 白名单第三形态精确 + `--source`/`--event-limit` 注入拒绝 + 缺 confirm/错短语拒绝 / insights 短语常量 pin / 路径三方一致 + insights 步不带 --source / 三步预算 710<720 + monitor/history 界不变 / insights 产物目录缺失如实 / Markdown 三步渲染；演进：超时边界参数化、CLI 默认、报告写失败步数 2→3、配置超时透传三步）；`test_monitoring_insights.py` 91→**93 项**（新增默认源 == history canonical 输出常量引用；CLI 默认与 README pin 更新）；`test_monitoring_pipeline_task.py` 79 项（预算交叉 pin 三步化）。RED 实证：实现前 insights 默认源/预算链/README pin 4 项失败 + pipeline 套件 collection 即失败于缺失 `INSIGHTS_SCRIPT` 常量——全因功能缺失非 typo。
- **文档**：`tools/ops/monitoring_pipeline.py`（模块 docstring 三步化）、`tools/ops/monitoring_insights.py`（docstring 默认输入描述）、`tools/ops/monitoring_pipeline_task.py`（预算注释）、`tools/ops/run_monitoring_pipeline_silent.vbs`（注释步数口径，行为零改动——它只透传调用管道）、`tools/ops/README.md`（pipeline 段 M14-14/M14-21 三步化 + insights 段默认输入 canonical 化）、`docs/CHANGELOG.md`（Added 首条）、`docs/ROADMAP.md`（M14-21 `[x]` 条目）、`docs/evidence/m14-21-monitoring-insights-pipeline/README.md`（命令/结果/边界）、本文件（M14-20 降级前一任务）。
- **验证（开发回合，零生产触碰）**：监控家族三套件 **238 passed**（RED→GREEN 全程）；监控全家族五套件（含 history/production_monitor 邻接回归）**510 passed**；全量 `services/api/tests` 套件 **2496 passed / 34 failed / 34 skipped**——34 失败经**基线对照**（主仓同 commit `9977ece` 复跑同 15 个失败文件 = 同样 34 failed / 801 passed）确认为 main 既有失败，全部位于 evidence/release/governance/voice 等本切片零触碰的环境敏感域，非本切片引入；`ruff check services/api tools/ops/monitoring_pipeline.py tools/ops/monitoring_insights.py` **All checks passed**；`py_compile` 两工具过；`git diff --check` 过；**合成端到端 40/40 PASS**（临时目录：A=fake-runner 四场景——全 ok EXIT 0/monitor 失败/insights 失败 EXIT 1、skip 原因固定词汇、报告无绝对本机路径无子进程原文、history exit 2 不遮蔽；B=真实只读 `monitoring_insights` 于 history canonical 目录形态（history.jsonl+history-summary.md 同目录）execute **EXIT 0**、3 合成样本入洞察、输入逐字节零改动、`--source` 注入被白名单拒绝；C=三方路径 resolve 全等 + 预算 710<720 现场断言）。
- **边界（诚实口径）**：本切片开发回合**零生产执行**（未运行真实 monitor/history/insights 工具于 canonical 目录、未运行 M14-14 管道本体于真实调度）、**零 scheduler mutation**（未触碰任何计划任务——`monitoring_pipeline_task.py` 仅改注释与被测常量口径）、零 canonical `.verify` 触碰（合成端到端全程临时目录）；vbs wrapper 仅注释口径更新、调用形态零改动；管道真实三步运行与 PT15M 下一轮观察（insights 产物首次由管道产出）由 supervisor 合并后在获准窗口进行（**已由 M14-22 于 2026-09-13 验收闭环**）；`production_ready=false` 不变。

## 前一任务（M14-20 监控历史索引历史 incomplete 工件修复，已随 PR #97 合并 main）

**M14-20 监控历史索引历史 incomplete 工件修复（识别窄类跳过不入档，完整样本照常索引，fail-closed 面不变）**（分支 `fix/m14-20-monitoring-history-fix`（基于 `main@4c9458f`，即 PR #95 merge commit，本地 git 可验证）；本 Claude 开发回合独占 worktree，仅做**一个本地 commit**，supervisor 审查与 remote 发布（push/PR/合并）在其后进行。动机：真实工件面实证（2026-09-13）——M14-14 管道定时运行后 monitor 已随 M14-19 栈修复产出完整 warn 报告并 exit 0，但默认源目录 `.verify/artifacts/m14-12-production-monitoring/`（本机证据，不入库） 混有 2026-09-12 栈修复期间 monitor 自产的历史 `partial=true + overall_status=incomplete` 工件，`monitoring_history.py` 旧「任何 incomplete 一律整体拒绝」语义令其每轮 EXIT 2（`overall-status`）零输出——监控历史永久零索引。本切片只修复索引契约与文档——仅运行 history 工具只读面做端到端实证，零管道执行、零生产触碰。**合并收口（回填 2026-09-13，本地 git 可验证）：已随 PR #97 合并 main——merge commit `9977ece81bc9a4b265935a3132cfe7d115704687`（`9977ece`，"Merge pull request #97 from swsgbl/fix/m14-20-monitoring-history-fix"，parents `2d58795` + `7cd1f58`）、feature head `7cd1f58b6db3391ec3a145d1e6ce34182a4556f2`（`7cd1f58`，`git merge-base --is-ancestor 7cd1f58 9977ece` 为真）；M14-21 切片基于该 merge 开发；下文「仅做本地 commit / 待发布」为开发时点快照；管道 history 步骤自此修复的 canonical 生效观察（下一轮 PT15M 触发 exit 0）由 supervisor 在获准窗口进行**）：

- **根因（真实工件面逐件核实）**：默认源目录 33 份工件中 31 份为 2026-09-12 17:37 ~ 2026-09-13 01:00（栈修复期间）monitor 自产 incomplete 工件——全部具完整 monitor 身份（schema_version==1 / tool==`tools/ops/production_monitor.py` / milestone==M14-12 / mode==execute）且 `cosyvoice-health` 端点 failed（endpoints 采集器 status=failed、http_status/latency 为 null）——按 monitor 契约（production_monitor.py:863-865：任一采集器失败 → partial=true → overall_status=incomplete，二者**恒共现**；ok/warn/critical 恒 partial=false），这些工件的采集器事实合法含 failed，**无法经 M14-13 完整校验**（该校验要求全部采集器 ok），故不存在「校验后入档」路径；旧语义下任一此类工件即毒化整批（`build_samples` 逐件加载、任一违规即抛错）。
- **修法（最小 robust：识别窄类 → 整件跳过，`tools/ops/monitoring_history.py`）**：新增纯谓词 `is_recognized_incomplete(data)`——识别类 = **完整 monitor 身份**（schema_version==1 ∧ tool ∧ milestone==M14-12 ∧ mode==execute）+ `overall_status=="incomplete"` ∧ `partial is True` 共现对（`is True` 严格同一性，bool 1/0 不匹配）；命中 → `load_sample` 返回 None 跳过不入档（`skipped_incomplete_count` 计数显式于 summary dict / `history-summary.md`（工具产物，不入库） 新增 bullet / stdout 新增行；跳过件内容**绝不进入任何输出**——仅计数；symlink 防御仍覆盖全部候选含跳过件）。**fail-closed 面零放宽**：完整 ok/warn/critical 样本走原样严格校验（malformed 完整报告仍整体拒绝）；其余任何 incomplete/partial 形态——身份不符（tool/milestone/schema_version/mode 任一）、incomplete+partial=false、完整状态+partial=true 等矛盾组合——仍 fail-closed（既有契约测试原样通过）；候选全为 incomplete（零完整样本）→ 新固定词汇 `no-complete-sources` 拒绝（防 `build_summary` 空集索引崩溃，fail-closed 而非空输出）。
- **委托面稳定性（单一 schema 事实源）**：`build_samples(store, source) -> list` 签名保持不变（薄 shim 委托新 `discover_and_classify`）——`monitoring_insights.py`（M14-15）monitor 工件目录形态的委托调用零改动，跳过语义同样生效（其固定词汇拒绝原因原样透传，`no-complete-sources` 亦自动透传）；`history.jsonl` 记录 schema 零改动（`HISTORY_SCHEMA_VERSION` 仍 1，insights 导入该常量无需改动）；stdout 既有行逐字节不变（跳过行仅在计数 >0 时新增）。
- **契约测试（`services/api/tests/test_monitoring_history.py` 新增 9 项（74→83），TDD RED 先行——4 项行为测试在实现前全失败于根因症状（EXIT 2 `overall-status`）后 GREEN**：真实形状历史 incomplete（endpoints 采集器 failed + cosyvoice-health failed，与 canonical 工件同构）+ 完整 ok/warn 混档 → 完整样本入档/跳过计数显式/源逐字节不变；全 incomplete → `no-complete-sources` 拒绝零输出；识别窄类 ×5（tool/milestone/schema_version/mode 不符 + incomplete+partial=false）→ 即使同目录有完整样本仍整体拒绝；两份逐字节相同 incomplete → 计 2 跳过、duplicate_count 恒 0（去重仅作用完整样本）；留存仅作用完整样本（3 完整 + 2 incomplete、retention=2 → 保留 2 省略 1 跳过 2 三计数互不混计）。另 `test_monitoring_insights.py` 新增 1 项委托回归（91 项：monitor 工件目录混 1 incomplete + 1 完整 warn → 洞察仅含完整样本）。
- **文档**：`tools/ops/monitoring_history.py`（模块 docstring + 谓词 docstring 留档判定依据）、`tools/ops/README.md`（monitoring_history 段 M14-20 状态 + 校验 bullet 例外口径 + 退出码行）、`docs/CHANGELOG.md`（Fixed 首条）、`docs/ROADMAP.md`（M14-20 `[x]` 条目）、`docs/evidence/m14-20-monitoring-history-historical-incomplete/README.md`（命令/结果/依据）、本文件（含 M14-19 合并收口回填）。
- **验证（开发回合，零生产触碰）**：聚焦 `test_monitoring_history.py` **83 passed**；邻居四套件（`test_monitoring_insights.py` 91 + `test_monitoring_pipeline.py` 52 + `test_monitoring_pipeline_task.py` 79 + `test_production_monitor.py` 189）**411 passed**；`ruff check services/api tools/ops/monitoring_history.py` 全过；`py_compile` 过；`git diff --check` 过；**真实 canonical 源目录端到端实证**（M14-13 回填回合同款形态：本 worktree 只读 canonical `.verify/artifacts/m14-12-production-monitoring/`（本机证据，不入库；时点 39 工件 = 31 历史 incomplete + 8 完整）→ exit 0、保留 8 条完整记录（ok=1 warn=7）、跳过 31 计数显式、39 源文件 SHA-256 运行前后逐字节不变、连跑两遍输出逐字节相同（`history.jsonl` SHA-256 `6b15c296bbb29773…`、`history-summary.md`（工具产物，不入库） `c881b0c321930b1d…`）；输出仅落本 worktree gitignored `.verify/`）。
- **边界（诚实口径）**：**不删除/不改写任何历史源工件**——跳过而非清理是有意设计（源工件是 M14-12 只读证据面，31 份 incomplete 工件如实记录栈修复期，`skipped_incomplete_count` 让它们可见而非消失）；本回合未运行 M14-14 管道（monitoring_pipeline.py）本体、未触碰任何生产服务/容器/计划任务/voice 进程/模拟器；管道 history 步骤自此修复的实际生效（下一轮 PT15M 触发 exit 0）由 supervisor 合并后观测；`production_ready=false` 不变。

## 前一任务（M14-19 CosyVoice bootstrap ModelScope 下载载荷过滤，已随 PR #95 合并 main）

**M14-19 CosyVoice bootstrap ModelScope 下载载荷过滤（snapshot_download allow_patterns 白名单，fail-closed）**（分支 `fix/m14-19-cosyvoice-download-filter`（基于 `main@cc782b0`，即 PR #93 merge commit，本地 git 可验证）；**合并收口（回填 2026-09-13）：已随 PR #95 合并 main（merged_at 2026-09-13T00:50:31Z，merge commit `4c9458f1f6d05857edb209f463887b48b7774ba4`，feature head `f63551b00be2458f2f52a223398ceb8f40583420`，本地 git 可验证；PR CI run `34728812943` 与合并后 main push CI run `34729005137` 均全部 5 job（Web/API/Docker/Android/Release tools）SUCCESS）——下文「仅做本地 commit / 待发布」为开发时点快照**。动机：生产实证（2026-09-13）——`bootstrap_cosyvoice_wsl.sh` 的模型下载为无过滤 `snapshot_download(model_id, local_dir=local_dir)`，ModelScope API 实测 `FunAudioLLM/Fun-CosyVoice3-0.5B-2512` 共 19 文件 ≈9.85GB，其中 ≈4.44GB 与所选运行时无关；当日生产下载（service.log，进行中）已在拉 `llm.rl.pt`（2.02GB）后继续拉 `CosyVoice-BlankEN/model.safetensors` 前的 `flow.decoder.estimator.fp32.onnx`（1.33GB）等无关件。本切片只修复可复现 bootstrap 契约与文档——生产下载进程原样运行未触碰，未重跑 bootstrap、未启停任何进程/容器/代理）：

- **所需载荷判定（源码逐点核实 + 实证，固定 commit `074ca6d`）**：AutoModel → CosyVoice3 加载闭包必需 = `cosyvoice3.yaml`（外部模型仓库文件；cosyvoice.py:196）+ `llm.pt`/`flow.pt`/`hift.pt`（:213-215）+ `campplus.onnx`/`speech_tokenizer_v3.onnx`（frontend.py:45-46 无条件 InferenceSession）+ **`CosyVoice-BlankEN/*` 全部 6 件**（cosyvoice.py:200 override `qwen_pretrain_path=<model_dir>/CosyVoice-BlankEN` → `!new:` 急切构造 `Qwen2Encoder`（llm.py:229 `Qwen2ForCausalLM.from_pretrained`）+ `!name:` partial（HyperPyYAML core.py:506 functools.partial）→ frontend.py:39 → `CosyVoice3Tokenizer` → `AutoTokenizer.from_pretrained`）。**2026-09-13 WSL 生产 venv 探针实证**：BlankEN 目录缺 `model.safetensors` 时 `from_pretrained` 抛 `OSError: Error no file named pytorch_model.bin, model.safetensors, ... found`——任务书将 BlankEN 列为「无关可选资产」的假设被源码+实证**推翻**，它属真正必需载荷（保留下载；未来不需它的运行时在注册表显式省略即排除）。
- **排除项判定（固定 commit 全仓 grep + 逐点核实）**：`llm.rl.pt`（2.02GB）全仓零引用（RL 后训练变体）；`speech_tokenizer_v3.batch.onnx`（0.97GB）仅 `cosyvoice/utils/onnx.py`（外部模型仓库文件） `online_feature` 单例（env `onnx_path` 设置时的训练/数据准备路径，本运行时不设）经 llm.py:706/flow.py:318 引用，推理 frontend 用非 batch 件；`flow.decoder.estimator.fp32.onnx`（1.33GB）仅 `load_trt=True` 分支（cosyvoice.py:219，bridge 默认 `AutoModel(model_dir=...)` 不启用）与 runtime/triton、export 工具；`asset/dingding.png`/`README.md`/`.gitattributes`/`configuration.json`（工具产物，不入库） 运行时零引用。
- **修法（`tools/voice/cosyvoice_model_payload.py` 新契约模块 + bootstrap 下载段）**：`RUNTIME_PAYLOADS` 按 model_id 注册 **12 精确路径白名单（零通配、零文件名解析）+ 11 项 strict 必需集**（`generation_config.json`（工具产物，不入库） 在白名单保持 BlankEN 目录完整但不在 strict 必需集）；`validate_payload_contract` 强校验必需集 ⊆ 白名单匹配集（未来运行时 glob 笔误在此暴露）。bootstrap 下载段经模块 fail-closed 解析后以 `snapshot_download(model_id, local_dir=..., allow_patterns=[...])` 下发（modelscope==1.20.0 受支持参数——hub/snapshot_download.py 允许列表对 repo 相对全路径 fnmatch、`_download_file_lists` 单一下发路径；**断点续传/缓存命中语义不变**，白名单只收窄下载集合），下载后逐一存在性校验 11 项必需文件（上游布局变更点名失败）。**fail-closed 面**：未注册 model_id / 空·畸形白名单（含 str 单模式形态）/ 必需集为空 / 必需件未被白名单覆盖一律 `PayloadContractError`（modelscope 空列表语义 = 不过滤 = 整仓下载，绝不静默放行）。**白名单而非 ignore 列表**：上游未来新增文件默认排除（fail-closed），ignore 对新增文件 fail-open。bash 侧四文件载荷判定（`model_payload_ready`）、ModelScope 缓存回落（`modelscope_cache_model_dir`）、wetext 预热（M14-03）、CUDA 闭包链（M14-16/17/18）零改动。
- **契约测试（`services/api/tests/test_voice_local_scripts.py` 新增 6 项，TDD RED 先行——实现前 6 项全失败（模块缺失/锚点缺失）后 GREEN）**：`test_model_payload_required_files_allowed_and_selected`（必需件全数被白名单覆盖且在实测清单上被选中）；`test_model_payload_excludes_unreferenced_repo_assets`（7 个无关件排除 + **19→12 净效果锁定**）；`test_model_payload_blanken_selected_only_by_explicit_runtime`（配置运行时显式选择 BlankEN（必需实证留档）+ 不列 BlankEN 的运行时经同一过滤函数排除——排除是默认，选择必须显式）；`test_model_payload_filter_fails_closed`（未知 id / 空·畸形（含 str）/ 必需集空 / 必需件未覆盖 / 过滤函数空输入 9 形态全拒）；`test_model_payload_filter_mirrors_modelscope_fnmatch_semantics`（fnmatch 全路径锚定 + 前缀目录通配 + 保序）；`test_bootstrap_cosyvoice_download_filter_contract`（下载段契约模块导入 + `allow_patterns=list(allow_patterns)` 调用形态 + 旧无过滤调用移除 + 下载后校验 fail-closed 文案 + wetext 调用原状 + bash 侧四文件判定保留）。
- **文档**：`tools/voice/cosyvoice_model_payload.py`（契约模块，docstring 留档全部判定依据）、`tools/voice/README.md`（M14-19 段）、`docs/CHANGELOG.md`（Fixed 首条）、`docs/ROADMAP.md`（M14-19 `[x]` 条目）、`docs/evidence/m14-19-cosyvoice-download-filter/README.md`（命令/结果/依据）、本文件。
- **验证（开发回合，零生产触碰）**：聚焦 `test_voice_local_scripts.py` **40 passed + 1 skipped（签名回归按设计 skip）**；回归 `test_voice_service_control.py` **64 passed**；`ruff check services/api tools/voice/cosyvoice_model_payload.py` 全过；`bash -n tools/voice/bootstrap_cosyvoice_wsl.sh` exit 0；`git diff --check` exit 0；生产 venv（WSL py3.10.21）只读冒烟：模块导入 + `validate_runtime_payload` 解析 12 白名单/11 必需 + 未知 id `PayloadContractError` 全过（canonical venv 解释器仅执行，零 canonical 检出改动；宿主 stale pytest 临时根按既有惯例以 repo 外显式 `--basetemp` 规避）。
- **边界（诚实口径）**：白名单过滤自**下一次** bootstrap 模型下载起生效——当日生产下载进程（PID 7481，service manifest 可验证）原样运行未触碰，其整仓下载继续按旧形态完成；存量模型目录已落地的多余文件（`llm.rl.pt` 等）**不主动删除**（删除属生产变更，由 supervisor 决定）；`snapshot_download(allow_patterns=...)` 的真实网络行为未在本回合实测（生产下载进程独占进行中，避免干扰——参数受支持性与过滤语义以 modelscope 1.20.0 源码（venv 内直读）+ 受支持参数文档为据）；生产冷启动复验（受控重跑 bootstrap → 白名单下载 → /health 200）由 supervisor 合并后受控执行；`production_ready=false` 不变。

## 前一任务（M13-15 Harmony 治理运行时验收 closeout，已随 PR #96 合并 main）

**M13-15 Harmony 治理运行时验收（supervisor review round，docs-only，分支 `docs/m13-15-closeout`，PR #96）**（回填 2026-09-13）：M13-14 结构性修正（固定 header 于 Scroll 之外）已合并 main，但其设备端行为从未重新测量——本切片在 Harmony 模拟器（`127.0.0.1:5555`，app PID 3826）对合并后的 `GovernancePane.ets` 重新实测，并保留完整运行时证据（`docs/evidence/m13-15-harmony-governance-runtime-acceptance/`，含 21 个捕获文件 + 2 个可复现扫描脚本（`scan-refresh-enabled.cjs` / `scan-hilog-crash-markers.cjs`）。验收基于**隔离 mock 服务器**（`python tools/harmony_mock/server.py --host 0.0.0.0 --port 8765`，模拟器经 `http://10.0.2.2:8765/` 访问；host 8000 生产 docker 栈从未触碰）**合并收口（回填 2026-09-13）：已随 PR #96 合并 main（merged_at 2026-09-13T02:43:06Z，merge commit `2d58795be1e4778e4fd6b3bf787d075c3d3b8323`，feature head `a96cee69830a385a45a80b50808316a2645f713b`，本地 git 可验证；PR CI 5/5 job SUCCESS，合并后 main push CI run `34733729457` SUCCESS）——下文为切片时点快照**。要点：

- **加载态措辞修正（supervisor review 1）**：加载中（`governance-loading-mockdown.json`）整体刷新 / 各节刷新按钮为 `enabled:false, visible:true`——**可见但禁用**（防止加载中重复刷新），非"全部状态均启用"；loaded/error/recovered/reload/tab-return/deep-scroll 各态 `enabled:true`（`node scan-refresh-enabled.cjs .` 可复现逐态验证，脚本随证据入库）。
- **构建产物（supervisor review 2）**：HAP **515871 bytes**，SHA256 `a5829186e8c7f309f88d993db2b20ba5dfa02ce9db76e622183d849adff46095`（M13-14 合并构建，unsigned 边界如前）。
- **运行时结果**：固定 header 治理(只读)/整体刷新/服务地址/只读视图在 load/reload/tab-return/error/recovery/deep-scroll **全状态可见**（M13-14 结构性修正的运行时确认）；只读边界端到端成立（零写操作、零载荷渲染、零账号/token/密码持久化）；hilog 8538 行（`node scan-hilog-crash-markers.cjs hilog-full.txt` 退出码 0）**0 FATAL / 0 AppCrash / 0 AppFreeze / 0 JS_ERR**，PID 3826 全程稳定。
- **证据卫生（supervisor review 4/5）**：README 不再引用 worktree 历史中不可复现的 `_summary.cjs`；`hilog-fatal-scan.txt` 明确标注为**失败的 shell 命令产物**（`/bin/sh: findstr: inaccessible or not found`），**不是扫描证据**——真证据是完整 hilog 扫描（已入库脚本 `node scan-hilog-crash-markers.cjs hilog-full.txt` 在保留的 `hilog-full.txt` 上重跑，0/0/0/0，退出码 0）。
- **边界（诚实口径）**：**mock-only**——未接真实 provider / 生产后端 / 生产 DB；零生产代码、零 `apps/harmony/**` 改动、未合并、未装任何设备；`production_ready=false` 不变。


**M14-19 CosyVoice bootstrap ModelScope 下载载荷过滤（snapshot_download allow_patterns 白名单，fail-closed）**（分支 `fix/m14-19-cosyvoice-download-filter`（基于 `main@cc782b0`，即 PR #93 merge commit，本地 git 可验证）；本 Claude 开发回合独占 worktree，仅做**一个本地 commit**，supervisor 审查与 remote 发布（push/PR/合并）在其后进行。动机：生产实证（2026-09-13）——`bootstrap_cosyvoice_wsl.sh` 的模型下载为无过滤 `snapshot_download(model_id, local_dir=local_dir)`，ModelScope API 实测 `FunAudioLLM/Fun-CosyVoice3-0.5B-2512` 共 19 文件 ≈9.85GB，其中 ≈4.44GB 与所选运行时无关；当日生产下载（service.log，进行中）已在拉 `llm.rl.pt`（2.02GB）后继续拉 `CosyVoice-BlankEN/model.safetensors` 前的 `flow.decoder.estimator.fp32.onnx`（1.33GB）等无关件。本切片只修复可复现 bootstrap 契约与文档——生产下载进程原样运行未触碰，未重跑 bootstrap、未启停任何进程/容器/代理）：

## 前一任务（M14-18 CosyVoice 最小运行时 openai-whisper triton 元数据冲突修复，已随 PR #93 合并 main）

**M14-18 CosyVoice 最小运行时 openai-whisper triton 元数据冲突修复（20231117 → 20250625 升级 pin，不绕过 pip check 门禁）**（分支 `fix/m14-18-cosyvoice-whisper-triton`（基于 `main@5fbeb22`，即 PR #92 merge commit，本地 git 可验证）；**合并收口（回填 2026-09-13）：已随 PR #93 合并 main（merged_at 2026-09-12T21:53:44Z，merge commit `cc782b0d4908d9dac38cf984a94fa95a0efa5968`，feature head `2185bdc721241675065d72e90f3fcf35424b8379`，本地 git 可验证；PR CI run `34721050144` 与合并后 main CI run `34721233549` 均全部 5 job SUCCESS；其后 PR #73 合并产生 main `42653b7`，merge-main CI run `34726676218` 亦 5/5 SUCCESS）——下文「仅做本地 commit / 待发布」为开发时点快照**。动机：生产实证（2026-09-13 `artifacts/voice/cosyvoice/service/service.log`）——M14-17 终局 CUDA 闭包恢复已成功（torch `2.11.0+cu128` / triton `3.6.0` 及全部闭包成员就位），但最小运行时清单的 `openai-whisper==20231117` METADATA 声明 `triton<3,>=2.0.0`（无环境标记），与闭包 `triton==3.6.0` 冲突——`pip check` 附加门禁被「openai-whisper 20231117 has requirement triton<3,>=2.0.0, but you have triton 3.6.0」卡死 FAIL，bootstrap 退出；且清单分支装 20231117 时该约束触发 pip 回溯把 torch 一路降级（实证 2.14.0→…→2.3.1）再连带降级 CUDA 闭包。本切片只修复可复现清单/bootstrap 契约与文档——生产 venv 仅只读探针（import + 签名），未装任何依赖、未启停任何进程/容器）：

- **升级 pin（`tools/voice/cosyvoice-runtime-requirements.txt`）**：`openai-whisper==20231117` → `==20250625`。20250625 METADATA 声明 `triton>=2`（`(platform_machine == "x86_64" and sys_platform == "linux") or sys_platform == "linux2"` 环境标记、无上界）——与 cu128 闭包的 `triton==3.6.0` 共存；运行时依赖集合与 20231117 **完全一致**（more-itertools/numba/numpy/tiktoken/torch/tqdm；torch 无版本约束，不替换 torch/CUDA 包）——supervisor 只读 dry-run 确认 + 2026-09-13 PyPI sdist PKG-INFO 直读复核（本回合经既有代理只读 `pip download` sdist 取证，未装进任何 venv）。注意 20250625 在 PyPI 仅 sdist（无 wheel），pip 从源码构建（纯 Python 包）。官方 requirements.txt 在固定 commit `074ca6d` 仍 pin 20231117——本清单**有意偏离**官方 pin（文件头「沿用官方 pin」策略已注明例外）。
- **为什么升级而不是绕过门禁**：冲突根因在第三方依赖元数据而非门禁本身。所有绕过路径都被排除且被测试锁定：`--no-deps` 装清单（约束不再被解析 = 掩盖冲突）、强制降级 triton 到 <3（破坏 torch 2.11.0+cu128 metadata 闭包——M14-17 已实证 `import torch` 失败缺 libcudnn.so.9）、改写已装 dist-info METADATA（伪造 pip check 通过）。M14-17 的严格 `pip check` 门禁、CUDA closure 契约探针、torch/torchaudio/torchcodec 一致性探针**一字不动**。
- **CosyVoice whisper API 无损核验（固定 commit `074ca6d` 源码）**：实际用到两个 API——`whisper.log_mel_spectrogram(audio, n_mels=128)`（`cosyvoice/cli/frontend.py:98` 推理路径 + `cosyvoice/dataset/processor.py:196` YAML `!name:` 动态路径）与 `whisper.tokenizer.Tokenizer`（`cosyvoice/tokenizer/tokenizer.py:7` 导入、`:236` 以 `Tokenizer(encoding=…, num_languages=…, language=…, task=…)` 构造）。20231117（生产 venv 已装源码）vs 20250625（sdist）逐字 diff：tokenizer.py **零差异**、`log_mel_spectrogram` 仅 docstring 更新且明确支持 n_mels=128（签名两版逐字相同）；生产 venv 只读探针（`import whisper` + `inspect.signature` 断言）实跑通过。
- **bootstrap 联动（`tools/voice/bootstrap_cosyvoice_wsl.sh`）**：头部注释补 M14-18 段（冲突证据 + 升级依据 + 反绕过口径）；结尾版本留档 grep 增加 `openai-whisper`（pip freeze 输出落 service.log 便于后续取证）。安装命令、门禁、探针零改动。
- **契约测试（`services/api/tests/test_voice_local_scripts.py` 新增 3 项）**：`test_openai_whisper_pin_bump_contract`（生效行唯一精确 pin 20250625 + 注释留档升级依据锚点：旧约束 `triton<3,>=2.0.0` / 新约束 `triton>=2` / 闭包契约 `triton==3.6.0` / pip check 实证出处）；`test_openai_whisper_triton_no_bypass_contract`（requirements + bootstrap 两文件**全生效行**禁 `--no-deps`/`--force-reinstall`/`--ignore-installed`/triton 降级 pin（`triton==3.6.0` 闭包 pin 除外）/dist-info 改写，pip check 门禁保持恰一处 `if !` fail-closed 形态且不得短路）；`test_whisper_api_compat_contract_when_installed`（whisper 可导入环境对两 API 做签名级回归——log_mel_spectrogram 必须有 `audio` 位置参数 + `n_mels` 可按关键字传入、Tokenizer 构造必须接受 encoding/num_languages/language/task 四 kwargs；canonical venv 无 whisper 时显式 skip 并指明真实验证面）。TDD RED 先行（pin 契约在旧清单上恰 1 项失败）后 GREEN。
- **文档**：`tools/voice/README.md`（M14-18 段 + 固定版本口径）、`docs/CHANGELOG.md`（Fixed 首条）、`docs/ROADMAP.md`（M14-18 `[x]` 条目）、本文件。
- **验证（开发回合，零生产触碰；生产 venv 仅只读探针）**：聚焦 `test_voice_local_scripts.py` **34 passed + 1 skipped（签名回归按设计 skip）**；回归 `test_voice_service_control.py` **64 passed**；`ruff check services/api` 全过；`bash -n tools/voice/bootstrap_cosyvoice_wsl.sh` exit 0；`git diff --check` exit 0（canonical venv 解释器仅执行，零 canonical 检出改动；宿主 stale pytest 临时根按既有惯例以 repo 外显式 `--basetemp` 规避）。
- **边界（诚实口径）**：生产 venv 的实际升级（重跑 bootstrap 或受控 `pip install -U openai-whisper==20250625` + pip check + 冷启动复验）由 supervisor 合并后受控执行；20250625 的 sdist 构建可安装性以 supervisor 只读 dry-run 为据（本回合未在任何 venv 实装）；`production_ready=false` 不变。
- **生产栈只读观测（回填时点 2026-09-13T00:17:54Z / 08:17:54+0800，零重启零改动）**：① 合并/CI 面（durable）：M14-14…M14-18 经 PR #89–#93 全部合并 main、各 PR 与 merge-main run 均 5/5 SUCCESS（逐项 ID 见 CHANGELOG 各合并收口与 `docs/evidence/m14-18-cosyvoice-whisper-triton/`）；② 生产栈面（易变快照）：Docker 项目 `aios-m14-03-production-rehearsal` 6 容器全部 `Up 12 hours (healthy)`（web/livekit/api/redis/postgres/minio），API `/health` 200、FunASR `/health` 200（只读 GET）；③ **仍待完成（不宣称）**：CosyVoice `/health`（8011）无监听——WSL 进程 7481 的受控 bootstrap 重跑仍在模型下载阶段（spawn 于 2026-09-13 05:54+0800 ≈ PR #93 合并后约 1 分钟，观测时已运行约 2h21m）——**进行中，非完成宣称**；真实 ASR+TTS 活体验收与监控计划任务持续运行均未完成。

## 前一任务（M14-17 CosyVoice bootstrap CUDA 闭包终局修复，已随 PR #92 合并 main）

**M14-17 CosyVoice bootstrap CUDA 闭包终局修复（三件套 --no-deps 回写 → 完整闭包恢复 + pip check 附加门禁 + 闭包契约探针）**（分支 `fix/m14-17-cosyvoice-cuda-closure`（基于 `main@d6d0635`，即 PR #91 merge commit，本地 git 可验证）；**合并收口（回填 2026-09-13）：已随 PR #92 合并 main（merged_at 2026-09-12T19:12:05Z，merge commit `5fbeb22f23b662db139530fe3e965b27326854f1`，feature head `74d3988223ecd65071824f5a26ea8d25ece67681`，本地 git 可验证；PR CI run `34713163316` 与合并后 main CI run `34713465954` 均全部 5 job SUCCESS）——下文「仅做本地 commit / 待发布」为开发时点快照；证据归档 `docs/evidence/m14-17-cosyvoice-cuda-closure/`**。动机：生产实证（2026-09-13，**只读**取证生产 venv：`pip check` + dist-info METADATA）——M14-16 的终局 `--no-deps` 回写后 torch/torchaudio/torchcodec 均已是 `2.11.0+cu128`/`0.11.1+cu128`，但 `pip check` 报 nvidia-cudnn-cu12 8.9.2.26（torch metadata 需 `==9.19.0.56`）、nvidia-nccl-cu12 2.20.5（需 `==2.28.9`）、triton 2.3.1（需 `==3.6.0`），且多数 CUDA runtime 仍是 12.1 系列（清单分支装 torch 2.3.1 时连带降级的闭包），`import torch` 失败缺 `libcudnn.so.9`；根因 = `--no-deps` 只回写三个主轮，**不恢复 torch metadata 声明的 Linux CUDA 依赖闭包**。本切片只修复可复现 bootstrap 契约——生产 venv 仅只读取证，未重跑 bootstrap、未装任何依赖、未启停任何进程/容器）：

- **终局 CUDA 闭包恢复（`tools/voice/bootstrap_cosyvoice_wsl.sh`）**：清单分支汇合后以**完整依赖解析**（同一 cu128 index，无 `--no-deps`）安装三件套精确 pin + torch `2.11.0+cu128` METADATA（Linux 段，2026-09-13 自生产 venv 真实 wheel metadata 导出 `torch-2.11.0+cu128.dist-info/METADATA`，非记忆推导）声明的闭包成员：`cuda-toolkit[cublas,cudart,cufft,cufile,cupti,curand,cusolver,cusparse,nvjitlink,nvrtc,nvtx]==12.8.1`、`cuda-bindings>=12.9.4,<13`、`nvidia-cudnn-cu12==9.19.0.56`、`nvidia-nccl-cu12==2.28.9`、`nvidia-cusparselt-cu12==0.7.1`、`nvidia-nvshmem-cu12==3.4.5`、`triton==3.6.0`——精确 pin 使 PyPI 清单分支无从再降级任一轮；成员 pin 不满足即强制解析（**即便三件套 pin 已满足，被降级的闭包仍被修复**——可自愈 2026-09-13 的存量破损态），全部满足即 no-op（不 force-reinstall）。cu128 index 完整托管闭包（生产 venv 初始安装实证：cuda-toolkit 12.8.1 / cuda-bindings 12.9.7 / nvidia-nvjitlink 12.8.93 / nvidia-nvshmem 3.4.5 / nvidia-cusparselt 0.7.1 均来自该 index 同一解析，非 PyPI 清单链产物）；lightning 2.2.4（`torch<4.0,>=1.13.0`）与 pytorch-lightning 2.6.6（`torch>=2.1.0`）均不与 torch 2.11 冲突——pip check 门禁可行。
- **pip check 附加门禁（fail-closed）**：闭包恢复后、一致性探针前；失败文案指向「CUDA closure 未恢复」并指引重跑/报回仓库。注释与测试均明确它**只是附加门禁、不能替代真实 import/运行探针**——两个实证盲区：(a) 混合 ABI 报「No broken requirements found」（M14-16）；(b) extras 门控的 12.8 系列 nvidia runtime 错配不报（2026-09-13 生产 venv：cuda-toolkit 12.8.1 extras 要求 `nvidia-cublas-cu12==12.8.4.1.*` 而实为 12.1.3.1，pip check 只报三个 `==` pin）。
- **运行期一致性探针扩展（M14-16 探针保留、顺序不变）**：新增 CUDA closure 契约表逐项校验 **18 个成员**（torch METADATA `==` pin 项精确相等；cuda-toolkit extras 的 11 个 nvidia runtime 按 `.*` 通配前缀段边界匹配；cuda-bindings `>=12.9.4,<13` 范围校验），任一不符即 FAIL 点名「CUDA closure 未恢复」并指引报回仓库；torch/torchaudio/torchcodec 真实 import + 基础版本一致 + 双 `+cu128` + torchcodec 可导入（M14-16 原契约）保留，仍在 CosyVoice import/WAV 探针之前。**探针已在生产 venv 只读实跑验证**：exit 1 且在 torch import 之前精确点名 `nvidia-cudnn-cu12 8.9.2.26 != 9.19.0.56`（通配/范围辅助函数语义另以隔离单测验证，含段边界 `12.8.901` 不误匹配 `12.8.90.*`）。
- **契约测试**：改写 `test_bootstrap_torch_reconciliation_order_contract`（终局无 `--no-deps`、三件套 + 闭包成员 pin、pip check 门禁顺序：初始安装 → 清单分支 → 闭包恢复 → pip check → 一致性探针 → import/WAV）；新增 `test_bootstrap_cuda_closure_contract`（18 项契约表逐字锁定 + 生效代码无 `--no-deps` + cu128 index 恰两处（初始安装 + 终局闭包恢复）/ 清单分支 `install -r` 恒按 PyPI 解析）；`test_bootstrap_torchcodec_pinned_on_cu128_install_line` 改以完整初始安装形态锁定唯一性（不再依赖 `--no-deps` 前缀区分）；`test_runtime_requirements_contract` 扩展排除 `nvidia-`/`triton`/`cuda-toolkit`/`cuda-bindings`（闭包成员不得进入 PyPI 解析清单）。
- **验证（开发回合，零生产触碰；生产 venv 只读取证）**：TDD RED 先行（新契约在旧脚本上恰 2 项失败）后 GREEN——聚焦 `test_voice_local_scripts.py` + 回归 `test_voice_service_control.py` 合并 **96 passed（exit 0；32+64）**；`ruff check services/api` 全过（exit 0）；`bash -n tools/voice/bootstrap_cosyvoice_wsl.sh` exit 0；`git diff --check` exit 0（canonical venv 解释器仅执行，零 canonical 检出改动；注：宿主默认 pytest 临时根存在 stale `pytest-current` 链接，验证以 repo 外显式 `--basetemp` 重跑，96 项全绿）。
- **边界（诚实口径）**：生产 venv 的实际修复（重跑 bootstrap 走终局闭包恢复，含多 GB nvidia 轮重装）与冷启动复验（torch import → CosyVoice import → WAV → /health 200）由 supervisor 合并后受控执行；本回合未重跑 bootstrap、未装任何依赖、未启停任何进程/容器/监控任务；闭包成员在 cu128 index 的可解析性以生产 venv 初始安装实证为据，未在本回合重新触网解析；`production_ready=false` 不变。

## 前一任务（M14-16 CosyVoice bootstrap 依赖解析降级回归修复，已随 PR #91 合并 main）

**M14-16 CosyVoice bootstrap 依赖解析降级回归修复（cu128 终局回写 + 运行期一致性探针）**（分支 `fix/m14-16-cosyvoice-runtime-consistency`（基于 `main@ce10060`，即 PR #90 merge commit `ce100600c1f13b854129ddaa8d440089a98c3142`，本地 git 可验证）；**合并收口细节（回填 2026-09-13）：PR #91 merged_at 2026-09-12T18:28:09Z，merge commit `d6d0635c2c30797195a1f585766a4c5c9b9f09ba`，feature head `f65251faa7242ace8f619e2ff72d509a24beff35`；PR CI run `34711072494` 与合并后 main CI run `34711281622` 均全部 5 job SUCCESS；证据归档 `docs/evidence/m14-16-cosyvoice-runtime-consistency/`**。动机：真实生产冷启动实证——canonical bootstrap 在依赖安装后退出，venv 内 torch 2.3.1 / torchaudio 2.11.0+cu128 / torchcodec 0.11.1+cu128 / lightning 2.2.4 / pytorch-lightning 2.6.6 混装，`python -m pip check` 报「No broken requirements found」但 `import cosyvoice` 在 torchaudio `_extension` 崩 `OSError: ... undefined symbol: aoti_torch_abi_version`；根因（supervisor 核验）= 最小运行时清单（`lightning==2.2.4` 官方 pin 链）按 PyPI 解析把 torch 降级到 2.3.1 而留下预装 cu128 torchaudio——**cu128 轮 METADATA 不声明 torch 约束，`pip check` 对该混合 ABI 不可信**。本切片只修复可复现 bootstrap 契约，不触碰生产 venv/进程/模型缓存，不宣称生产运行恢复——受控部署验证由 supervisor 合并后执行）：

- **终局同源回写（`tools/voice/bootstrap_cosyvoice_wsl.sh`）**：清单分支（最小/官方完整回退）汇合后，从同一 cu128 index 以 `--no-deps` 显式回写本机已验证三件套 `torch==2.11.0+cu128` / `torchaudio==2.11.0+cu128` / `torchcodec==0.11.1+cu128`（2026-09-10 本机 venv 实证组合）——`--no-deps` 不让 PyPI 约束再参与解析、无从降级任一轮；精确 pin 已满足时 pip no-op，不做 force-reinstall 全量重写环境。
- **运行期一致性探针（fail-closed，先于 CosyVoice import 探针）**：torch/torchaudio/torchcodec 真实导入 + torch/torchaudio 基础版本一致（`+` 本地标签剥离比较）+ 双 `+cu128` 同源 + torchcodec 可导入——任一不满足即 FAIL 点名（文案显式说明 `pip check` 对混合 ABI 不可见），混合 ABI 不再拖到 CosyVoice 导入栈里炸成难定位的 undefined symbol。
- **契约测试**：`services/api/tests/test_voice_local_scripts.py` 新增 `test_bootstrap_torch_reconciliation_order_contract`——顺序锁定（初始 cu128 同命令安装 → 最小/完整清单分支 → 终局回写 → 一致性探针 → import/WAV 探针）+ 回写内容（三件套精确 pin + `--no-deps` + 同 cu128 index + 禁 `--force-reinstall`/`--ignore-installed`）+ 探针内容（基础版本比较 / `+cu128` 校验 / torchcodec 导入 / pip check 口径）；既有 `test_bootstrap_torchcodec_pinned_on_cu128_install_line` 的「torch 安装命令唯一」契约经 `--no-deps` 前缀区分保持指初始安装行（测试 docstring 注明）。
- **验证（开发回合，零生产触碰）**：聚焦 `test_voice_local_scripts.py` **31 passed**；`test_voice_service_control.py` 回归 **64 passed**；ruff、`bash -n tools/voice/bootstrap_cosyvoice_wsl.sh`、`git diff --check` 全过（canonical venv 解释器仅执行，零 canonical 检出改动；未重跑 bootstrap、未装任何依赖、未启停 voice 进程）。
- **边界（诚实口径）**：生产 venv 的实际修复（重跑 bootstrap 或手工对齐）与冷启动复验由 supervisor 在合并后受控执行；`pip check` 在 cu128 混合 ABI 状态下不构成任何门禁事实；`production_ready=false` 不变。

## 前一任务（M14-15 监控历史洞察/告警摘要第 1 切片，已随 PR #90 合并 main）

**M14-15 监控历史洞察/告警摘要（第 1 切片：本地工件洞察工具 + 契约测试）**（分支 `feat/m14-15-monitoring-insights`（基于 `main@f6f0356`，即 PR #89 merge commit `f6f03569aa13b52e07a2e63076f158c587117dfc`，本地 git 可验证）；**合并收口（回填 2026-09-13）：已随 PR #90 合并 main（merged_at 2026-09-12T18:10:07Z，merge commit `ce100600c1f13b854129ddaa8d440089a98c3142`，feature head `acdbbb53cae1adb628ae576447a8b5ccfc1a435d`，本地 git 可验证；PR CI run `34710154644` 与合并后 main CI run `34710372281` 均全部 5 job SUCCESS）——下文「仅做本地 commit / 待发布」为开发时点快照**。动机：M14-12→M14-14 已有「采集 → 阈值判定 → 历史索引 → 管道/调度 readiness」，但**无派生洞察面**——历史原始行不可直读、无 availability/事件/连胜/恢复的结构化摘要；本切片交付第 1 块：对本地只读工件做 fail-closed 派生分析。**开发回合零生产执行、零 canonical 仓库/`.verify` 触碰（全部验证用合成样本在测试临时目录与本 worktree 自身 gitignored `.verify` 完成）**。新增 `tools/ops/monitoring_insights.py`（与既有 ops 工具同款纪律：单文件、纯标准库、注入式 Store、schema 版本化、原子写、fail-closed、零子进程/零网络/零墙钟）+ `services/api/tests/test_monitoring_insights.py`（90 项）+ `docs/evidence/m14-15-monitoring-insights/README.md`，更新本文件/ROADMAP/CHANGELOG/`tools/ops/README.md`）：

- **双模式门禁**：默认 plan 完全惰性（零读取/零写入/零 Store 构造——「RealStore 构造即失败」工厂测试锁定）；execute 需 `--execute` + 精确短语 `EXECUTE READ-ONLY MONITORING INSIGHTS`（一字不差，缺一/近似即 EXIT 2 零读取）；`--event-limit`（默认 50、1–500）越界 plan/execute 同拒。
- **输入三形态（固定画像）**：`--source` 可为 ① `history.jsonl` 文件；② 含它的目录（默认 gitignored `.verify/artifacts/m14-13-monitor-history-retention/`（本机证据，不入库）——本切片指定输入位，**仓库现有工具尚无写入者**，操作者放置或以 `--source` 指向 M14-13 输出目录）；③ M14-12 monitor 工件目录——发现/严格校验/SHA-256 去重/确定性排序**委托同仓 M14-13 `monitoring_history.py` 已测函数**（schema 单一事实源，固定词汇拒绝原因透传，零复制校验逻辑）；混入两形态/空目录/缺源/非许可文件名拒绝；源文件/源目录/输出/祖先 symlink 一律拒绝（mkdir 穿越防御）。
- **严格校验（fail-closed，输出零写入）**：history 行逐字段符合 M14-13 记录 schema（schema_version/64 位十六进制 artifact_sha256/stem 白名单含日历/UTC 时间戳/project 白名单/overall_status（incomplete 拒）/partial 恒 false/阈值计数/六服务 health+restart/五端点 http_status+**有限非负延迟**（nan/inf/-inf/负/字符串拒）/六日志 error_total）；**行序严格递增 (collected_at, source_stem)——乱序/重复行/同时间戳逆序拒**；跨 project 混档拒；样本数 1–5000（超界拒，绝不静默截断）；未知额外字段忽略且投毒标记值绝不入输出。
- **洞察最小集（确定性纯函数）**：时间范围+样本数+时长、overall_status 计数、availability（计数+比率）、degraded/critical 事件列表（非 healthy 服务+非 200 端点明细，有界保最新 N、截断计数显式）、逐端点延迟 min/p50/p95/max（nearest-rank 复用 M14-13 实现）+非 200 计数、逐服务 restart/日志 error 总计+非 healthy 样本数、连续失败/恢复（当前连胜+当前连续 non-ok/最长 non-ok 连败区间/失败恢复转移计数+有界时间戳/逐端点当前连续失败）、最近样本状态。
- **输出与报告卫生**：默认 gitignored `.verify/artifacts/m14-15-monitoring-insights/`（本机证据，不入库） → `insights.json`（工具产物，不入库） + `insights-summary.md`（工具产物，不入库；tmp+fsync+os.replace 原子写、仅校验全过后才写、零 tmp 残留）；**stdout/输出绝无绝对本机路径**（恒仓库相对或纯名）、原始日志行/密钥/secret/生产容器 ID；生成时间戳取自最新样本 collected_at——**零墙钟，两遍逐字节相同**。
- **验证（开发回合，合成样本）**：聚焦 `test_monitoring_insights.py` **90 passed**；M14-13 回归 **164 passed**（74+90 零回归）；监控全家族五套件合并 **484 passed**（189+74+52+79+90）；`ruff check services/api` + 新工具全过；`py_compile` 过；`git diff --check` 过。另做**合成数据端到端演示**（本 worktree gitignored `.verify` 内）：合成 3 个 monitor 工件 → M14-13 → 默认源位 → 本工具全默认 plan+execute，exit 0、3 样本洞察、两遍逐字节相同（canonical venv Python 3.11.15 + pytest 9.1.1 + ruff 0.16.5，`py` 启动器无 pytest 按既有惯例）。
- **边界（诚实口径）**：**仅本地只读工件洞察——不接外部告警系统（无发送/通知/webhook），不构成 production readiness 宣称，`production_ready=false` 不变**；canonical 真实历史当前仍单样本（趋势列单点值、availability/连胜退化形态如实呈现不粉饰）；外部告警接入、增量计算、多 project/多机聚合、阈值随时间标定、洞察产物留存策略未覆盖；详见 `docs/evidence/m14-15-monitoring-insights/`。

## 前一任务（M14-14 持续/定时监控采集 + 历史管道 readiness，已随 PR #89 合并 main）

**M14-14 持续/定时监控采集 + 历史管道 readiness（监控管道 + 计划任务 readiness 管理器 + 静默入口）**（分支 `feat/m14-14-monitoring-scheduler`（基于 `main@1da4410`，即 PR #88 merge commit，其树等于合并后的 remote main，本地 git 可验证）；**合并收口（回填 2026-09-13）：已随 PR #89 合并 main（merged_at 2026-09-12T17:28:55Z，merge commit `f6f03569aa13b52e07a2e63076f158c587117dfc`，feature head `23a03903a9d4ea8909521fa4ecf2504227f4adda`，本地 git 可验证；PR CI run `34708110486`（含 PR #89 CI R3 白名单修正后的最终形态）与合并后 main CI run `34708350434` 均全部 5 job SUCCESS）——下文「仅做本地 commit / 待发布」为开发时点快照；合并 ≠ 持续运行证明（零注册零真实执行仍成立）**。动机：「持续/定时采集与调度」是 `production_ready=false` 的既有未决项——M14-12/M14-13 已有单次工具但**无组合执行面、无调度面、无重叠保护**；本切片交付 readiness：把既有 `production_monitor.py`（M14-12）与 `monitoring_history.py`（M14-13）安全组合为单次管道，并交付计划任务 readiness 管理器与静默 wscript 入口。**开发回合零真实管道执行（execute 模式从未运行）、零计划任务注册/改动、零 Docker/零生产 HTTP/零 env 读取**。新增 `tools/ops/monitoring_pipeline.py` + `tools/ops/monitoring_pipeline_task.py` + `tools/ops/run_monitoring_pipeline_silent.vbs`（均与既有 ops 工具同款纪律：纯标准库、注入式 Runner/Clock/Fs、schema 版本化、原子写、fail-closed）+ `services/api/tests/test_monitoring_pipeline.py`（52 项）+ `services/api/tests/test_monitoring_pipeline_task.py`（79 项，含 supervisor R2 修正回归：generate 产物 UTF-16 with BOM 字节级断言；PR #89 CI R3 修正回归：create 白名单 POSIX tempfile 值位置）+ `docs/evidence/m14-14-monitoring-pipeline/README.md`，更新本文件/ROADMAP/CHANGELOG/`tools/ops/README.md`）：

- **管道（monitoring_pipeline.py）**：默认 plan 完全惰性（零 subprocess/零网络/零生产读取/零调度器改动，Runner 零构造——计数工厂测试锁定）；execute 需 `--execute` + 精确短语 `EXECUTE READ-ONLY MONITORING PIPELINE`（一字不差），缺一/近似即 EXIT 2 且零 Runner 构造/调用。**固定命令白名单门（结构性）**：仅两个精确固定形态——monitor `--execute --confirm "EXECUTE READ-ONLY PRODUCTION MONITORING"`（与 `production_monitor.CONFIRM_PHRASE` 逐字一致，回归测试锁定）与 history 全默认参数；任何其它 argv 在执行之前拒绝；无 shell=True、无用户可注入命令/URL/env 展开；子进程输出只取 returncode，stdout/stderr 绝不持久化/回显（标记值投毒实证零外泄）。**序列**：monitor → history，history 仅在 monitor exit 0 后运行（ok|warn 才有完整可索引样本）；monitor 失败 → history skipped + 固定词汇原因，退出码/类别如实保留绝不遮蔽。**重叠锁**：gitignored 工件目录 `pipeline.lock`（O_CREAT|O_EXCL），已存在即 EXIT 2 零执行，**本轮零 stale-lock 清理**（操作者人工处置）。**证据报告**：schema v1 JSON+MD 原子写，仅安全事实（状态/退出码/时长/固定命令身份（无绝对本机路径）/脱敏错误类别类名（secret 形态类名投毒实证被终防线脱敏）/产物名+SHA-256+字节数（monitor 差集发现、每步 ≤8 个 hash、超界记数））；写失败 = 证据不可失 → EXIT 2。
- **超时预算链（与任务 XML 交叉 pin，测试锁定）**：monitor 60–540s（默认 480s，覆盖 monitor 内部最坏 ~445s）+ history 10–120s（默认 45s）；硬顶之和 660s < ExecutionTimeLimit PT12M=720s < 重复间隔 PT15M——**调度器绝不先于内部超时杀整任务**（避免击杀留 stale lock）。
- **计划任务 readiness（monitoring_pipeline_task.py + VBS）**：固定身份 `AIOS-Monitoring-Pipeline`/`urn:aios:m14-14:monitoring-pipeline` + Description 持久归属标记（与 M14-06 恢复任务零身份冲突，测试 pin）；TimeTrigger 重复间隔 **PT15M**（无 Duration=无限期）+ IgnoreNew + Hidden + InteractiveToken/LeastPrivilege + PT12M 时限 + 电池不禁启不停；Action=`wscript.exe //B //Nologo "<repo>\tools\ops\run_monitoring_pipeline_silent.vbs"`（隐藏窗口 Run(...,0,True) + 退出码透传 + 仓库根自脚本位置推导，携带 `--execute --confirm "EXECUTE READ-ONLY MONITORING PIPELINE"`）。子命令 plan/generate/status/install/uninstall：**install/uninstall 各自需精确短语 `EXECUTE MONITORING SCHEDULER CHANGE`**（缺一即零 schtasks 调用）——**实际注册 supervisor-only（提升令牌，M14-06 生产实证）；本回合零安装/零卸载/零注册**。结构性 schtasks 白名单门：读路径恒零 mutation（仅两查询形态），mutation 仅放行 `/Create /TN <固定名> /XML <单个 .xml>` 与 `/Delete /TN <固定名> /F`（create 绝不 /F）；绝不覆盖同名（双重存在性确认）；uninstall 仅 exact-owned 才删除；归属判定适配 M14-06 实证归一化（URI 两形态 + Description 逐字 + 全字段精确 + 条件认可省略的默认值）；/XML 按字节形态严格解码四形态；DOCTYPE/ENTITY 解析前拒绝（XXE 加固）；XML 生成侧路径转义。
- **验证（开发回合，全部注入/临时目录，零真实执行）**：聚焦 `test_monitoring_pipeline.py` **52 passed** + `test_monitoring_pipeline_task.py` **79 passed**；邻居回归零回归——`test_monitoring_history.py` **74**、`test_production_monitor.py` **189**、`test_windows_startup_task.py` **66** 全 passed（五套件合并 **460 passed**）；`ruff check services/api` 全过 + 新工具/新测试显式 ruff 全过；`py -X utf8 -m py_compile` 两新工具过；`git diff --check` 过（canonical venv Python 3.11.15 + pytest，`py` 启动器无 pytest 按既有惯例）。**supervisor R2 阻断缺陷修正（同分支 amend）**：`cmd_generate` 旧以 UTF-8 写出声明 UTF-16 的 XML——外部解析器（System.Xml XmlDocument.Load）报「no Unicode byte order mark」拒载；修正为 UTF-16 with BOM 字节（与声明及 install 临时字节一致）+ 落盘回读字节级复核，并新增逐字节契约测试（BOM 起始/声明一致/解码与归属校验通过——旧形态必失败）；修正后 `generate` 真实执行一次验证（`FF FE` 起始、3098 字节、可解析、零调度器改动）。
- **边界（诚实口径）**：**readiness 交付 ≠ 持续运行证明——本回合不证明任何持续/定时运行**；管道在真实栈上的首跑（monitor 实采集 + history 实索引 + 产物哈希链）与计划任务首次注册均待 supervisor 获准窗口；TimeTrigger/Repetition/StartBoundary 注册后归一化未经真实安装实证（M14-06 实证覆盖 LogonTrigger 形态），首注册若暴露漂移按 malformed fail-closed 走修正回合；stale-lock 清理本轮零实现（外部强杀仍可能留锁 → 下次可见拒绝，操作者人工删）；计划任务仅覆盖登录会话内时间触发；指标时序存储/查询、阈值随时间标定、外部告警接入、跨机仍未开放；`production_ready=false` 不变。详见 `docs/evidence/m14-14-monitoring-pipeline/`。

## 前一任务（M14-13 CI R2：MinIO 镜像停发修复——本地自建 pin 源码镜像，PR #87 已合并）

**M14-13 CI R2：MinIO 镜像停发修复——本地自建 pin 源码镜像（同分支第二个独立 commit）**（分支 `feat/m14-13-monitor-history-retention`（基于 `main@d1d5019`；本 commit 为 M14-13 开发切片之上的独立 CI 修复 commit，本 Claude 回合独占 worktree，supervisor 审查与 remote 发布（push/PR/合并）在其后进行）。动机：MinIO 社区版自 2025-10 起停止分发官方 Docker 镜像（source-only 分发），`minio/minio:latest` 拉取失败使 CI docker job 在项目构建之前即挂；钉旧 tag = 钉住不再收安全补丁的放弃面。修复 = 按官方不可变 pin 本地自建：新增 `infra/minio/Dockerfile` + `services/api/tests/test_minio_selfbuild.py`（21 项静态契约测试）+ `docs/evidence/m14-13-minio-selfbuild/README.md`，更新本文件/ROADMAP/CHANGELOG 与 compose minio 服务）：

- **pin 面（supervisor 核验定版，2026-09-12）**：源码 = codeload 官方不可变 commit URL `https://codeload.github.com/minio/minio/tar.gz/9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a`（= tag `RELEASE.2025-10-15T17-29-55Z`，官方最后一个社区发布；go.mod `go 1.24.0` + `toolchain go1.24.8`）；builder `golang:1.24.8-alpine3.22@sha256:3d78beb1…cc0ae5`（与 toolchain 精确对齐）；runtime `alpine:3.22@sha256:14358309…5dce`——基镜像全 digest pin。
- **供应链完整性（fail-closed）**：源码唯一 HTTPS codeload commit URL（完整 40 位 SHA 寻址，绝无 tag/branch 可移动 ref；tarball SHA-256 本回合未附——不下载上游工件约束，README 如实说明补强路径）；依赖完整性只靠源码树内官方 go.sum（`-mod=readonly`、GOSUMDB 默认开、GOPROXY 不覆盖，指令面零 bypass 由契约测试锁定）；`GOTOOLCHAIN=local`（零运行时 toolchain 下载）；全文件零 `apk add`（下载/解压只用 BusyBox wget/tar）；构建参数对齐官方口径 `CGO_ENABLED=0` + `-tags kqueue` + `-trimpath` + 显式 release/commit ldflags（符号路径已按该 tag 的 `buildscripts/gen-ldflags.go` 并行复核）。
- **镜像面**：runtime 只含 `/usr/bin/minio`（无 mc、零 apk），非 root（Alpine addgroup/adduser，minio 1000:1000）+ 可写 /data；compose minio 换 `build: ./minio` + `image: aios/minio:RELEASE.2025-10-15T17-29-55Z`（服务名/端口/env/卷/restart 全不变），healthcheck 由 `mc ready local` 换 BusyBox wget 探 `http://127.0.0.1:9000/minio/health/cluster`（`mc ready` 消费的同一就绪信号源，节奏 10s/5s/5 不变），api depends_on minio healthy 与六服务集合不变（邻居契约套件零回归）。
- **验证（开发回合，纯静态/渲染，零构建零容器零上游下载）**：聚焦 `test_minio_selfbuild.py` **21 passed**；邻居 compose 契约回归（restart/profiles/ownership/objectstore/coturn/versioning/security/production_recovery/backup_drill/monitoring_history）**265 passed / 6 skipped**（skip 均既有门控）；`docker compose config` 渲染 × {无 profile/local/hybrid/cloud} 全 exit 0；ruff、py_compile、`git diff --check` 过。
- **边界**：**本回合未构建镜像、未下载上游工件、未启动/停止任何容器、未触碰生产服务/secret/VPN**；镜像首次真实构建在下一次 CI docker job——构建耗时/tarball 可取性/版本元数据渲染以首次 CI 为准（README 限制节如实记录）；生产采纳需一次性卷属主迁移（root→1000，supervisor 执行，README 采纳注记）；长期 S3 替代（Garage/SeaweedFS/Ceph RGW/托管）列为未决；`production_ready=false` 不变。本 Claude 回合仅一个独立本地 commit，不 push 不合并。**合并收口（回填 2026-09-12）**：本 commit 已随 **PR #87** 合并 main（merged_at **2026-09-12T08:13:50Z**，merge commit `d2ffc49b2770891227b52aea0307fb969969c7e2`，feature head 即本 commit `b1201d6d041ae3ea492ee918d4572584a6c47b02`，本地 git 可验证；远端 feature 分支已删除）；PR CI run `34682507203` 与合并后 main push CI run `34682734884` 均全部 5 job（Web/API/Docker/Android/Release tools）SUCCESS——**MinIO 自建镜像在 CI docker job 完成首次真实构建并通过 healthy/smoke**（更早 run `34670572870` 为修复前拉取失败形态）。

## 前一任务（M14-13 监控历史索引 + 有界留存 + 趋势摘要开发切片 + 首次真实历史构建结果回填，PR #87 已合并）

**M14-13 监控历史索引 + 有界留存 + 趋势摘要（开发切片 + 真实历史首次构建结果回填）**（分支 `feat/m14-13-monitor-history-retention`（基于 `main@d1d5019`，即 PR #86 merge commit，本地 git 可验证）；本 Claude 开发回合仅做本地 commit，supervisor 审查与 remote 发布（push/PR/合并）在其后进行。动机：M14-12 已交付只读采集工具并完成首次单次真实只读监控，但历史结果只是散落的 JSON 工件——「指标历史/留存」是 `production_ready=false` 的既有未决项——本切片交付监控历史数据面的第一块基础：**对既有 M14-12 monitor JSON 工件建立安全索引（只读）、有界留存与确定性趋势摘要**，本回合零生产执行、零 canonical `.verify` 写入。新增 `tools/ops/monitoring_history.py`（单文件纯标准库，与 production_monitor.py 同款纪律：注入式 Store、schema 版本化、原子写、fail-closed、零子进程/零网络/零墙钟）+ `services/api/tests/test_monitoring_history.py`（73 项契约测试）+ `docs/evidence/m14-13-monitoring-history/README.md`，更新本文件/ROADMAP/CHANGELOG/`tools/ops/README.md`。**合并收口（回填 2026-09-12）**：已随 **PR #87** 合并 main（merged_at **2026-09-12T08:13:50Z**，merge commit `d2ffc49b2770891227b52aea0307fb969969c7e2`，feature head `b1201d6d041ae3ea492ee918d4572584a6c47b02`，本地 git 可验证；远端 feature 分支已删除）；PR CI run `34682507203` 与合并后 main push CI run `34682734884` 均全部 5 job（Web/API/Docker/Android/Release tools）SUCCESS。本回填切片分支 `docs/m14-13-history-results`（基于 main@d2ffc49，docs-only，回填合并事实 + 首次真实历史构建结果）：

- **输入面（只读）**：默认 gitignored `.verify/artifacts/m14-12-production-monitoring/`（`--source-dir` 可覆盖）；仅发现 `monitor-*.json`，stem 严格白名单 `monitor-YYYYMMDD-HHMMSS`（正则+日历合法性），非许可名 fail-closed 且不回显；**源工件永不改动/删除**（测试逐字节断言）。
- **严格校验（fail-closed，输出零写入）**：schema_version/tool/milestone/mode=execute/project 白名单/双 UTC 时间戳格式与顺序/overall_status∈{ok,warn,critical}（incomplete 拒绝）/partial 恒 false/阈值计数类型/六 compose 服务/六容器 RestartCount/五端点状态+延迟（有限数值）/六日志 error_total；与 canonical 工件 `monitor-20260911-173920.json`（工具产物，不入库） 真实 schema 逐字段对齐（开发时只读核对）。
- **去重/排序/留存**：SHA-256 逐文件；同哈希去重（保留 (collected_at, stem) 最小者，duplicate_count 显式）；同 (project, collected_at) 不同哈希 = conflicting-duplicate 拒绝；(collected_at, stem) 确定性排序；保留最新 N（默认 500、硬顶 5000），显式 omitted_older_count 与 oldest/newest 边界。
- **输出（原子、零墙钟）**：默认 gitignored `.verify/artifacts/m14-13-monitoring-history/`（`--output-dir` 为操作者显式自选）——`history.jsonl` 紧凑记录（hash/stem/collected_at/project/overall_status/partial/阈值计数/compose health/restart/端点状态+延迟/日志 error 总计；绝无原始日志行/密钥，源字段投毒实证零泄漏）+ `history-summary.md`（工具产物，不入库；状态计数/availability/degraded/critical、first/last、逐端点延迟 min/p50/p95/max（nearest-rank）、逐服务 restart/error 总计、duplicate/omitted 计数）；**生成时间戳取自最新源样本 collected_at——输出逐字节可复现**；tmp+fsync+os.replace 原子写（失败清 tmp 零残留）；仅全部校验通过后才写。
- **结构安全**：零子进程/零网络/零容器面/零计划任务/零 env 读取（源码契约 token 锁定 + socket/subprocess 双阻断端到端）；symlink 拒绝（源文件/源目录/输出/祖先）；一切 I/O 经 Store 注入。
- **验证（开发回合，合成样本临时目录）**：聚焦契约测试 **73 passed**；组合回归 `test_monitoring_history.py + test_production_monitor.py` → **262 passed**（M14-12 套件零回归）；`ruff check services/api`（另含工具+测试文件）全过；`py_compile`、`git diff --check` 过。
- **首次真实历史构建结果（2026-09-12，本回填回合独立执行，非 supervisor 结果转述）**：从 canonical main `d2ffc49` 拉干净 worktree 独立运行工具**两遍**（`py -X utf8`，source=canonical `.verify/artifacts/m14-12-production-monitoring`，output=回填 worktree gitignored `.verify/artifacts/m14-13-monitoring-history/`）：两遍 exit 0 且输出 `cmp` **逐字节相同**（零墙钟实证）；`history.jsonl` SHA-256 `a71ff7e2816e55b1a2c964024cdeb8b00ba4fff6de482b3165ae86556dac5ae0`、`history-summary.md`（工具产物，不入库） SHA-256 `80535c3a41699137bd52fdb37ed06b2c5c57f3cd1bbdafdab7bb306c351a7be`——均与 supervisor 给定期望值一致；恰 1 行合法 JSON：`overall_status=ok`、`partial=false`、行内 `artifact_sha256` == 源工件 SHA-256 `740c031eb3cd452a98ef0e0b70be92f0a2a8bc33d417ff0c72436ee25ed4a458`（哈希链匹配）；源工件两次运行前后逐字节不变（只读实证）；指标：ok=34/warn=0/critical=0、六服务 healthy+restart 0、五端点全 200（7.088–27.641ms）、日志 error 全 0。输出 gitignored 不入库。
- **边界（回填更新）**：**工具交付并合并；开发回合未执行真实历史构建（本回填回合已独立执行首次真实构建并逐项验证，单样本全绿）；`production_ready=false` 仍不变**；未开放：持续/定时采集与调度、外部告警接入、指标时序存储/查询、阈值随时间自动标定、跨机监控。零密钥/零 env 原文/零原始日志行入档；本回填回合按 supervisor 明确指令执行只读工具运行 + commit/push/开 PR，但**不合并**、不启动/重启容器、零生产写入；不触碰 untracked `.claude/`（本机证据，不入库）。详见 `docs/evidence/m14-13-monitoring-history/`。

## 前一任务（M14-12 生产监控/告警 readiness 开发切片 + 生产监控执行结果回填，PR #85/#86 已合并）

**M14-12 生产监控/告警 readiness（开发切片 + 生产监控执行结果回填）**（分支 `feat/m14-12-production-monitoring-readiness`（基于 `main@2a33ac5`，即 PR #84 merge commit，本地 git 可验证）；本 Claude 开发回合仅做本地 commit（交付 + supervisor 评审 R1 修正追加 commit）；supervisor 审查与 remote 发布（push/PR/合并）在其后进行。动机：「监控/告警收口」是 `production_ready=false` 的既有未决项，但直接接外部告警系统缺乏可控第一步——本切片先交付监控落地的第一块基础：**只读采集、阈值判定、证据报告**，本回合不接外部告警系统。开发回合零真实 Docker/零生产 HTTP/零计划任务/零恢复任务/零语音/零代理操作，全部行为经 FakeRunner/FakeTransport 注入测试。新增 `tools/ops/production_monitor.py`（单文件纯标准库，与 soak_rehearsal.py/production_recovery.py 同款纪律：注入式 Runner/Transport/Clock、schema 版本化、原子写、fail-closed）+ `services/api/tests/test_production_monitor.py`（189 项契约测试，含 R1 修正回归）+ `docs/evidence/m14-12-production-monitoring/README.md`，更新本文件/ROADMAP/CHANGELOG/`tools/ops/README.md`。R1 修正（supervisor 评审，2026-09-12）：① 非有限浮点（nan/inf/-inf）在 plan 报告写入/采集之前拒绝；② `--project` 严格白名单（ASCII 字母数字开头、仅字母数字/连字符/下划线、≤64，被拒值不回显）；③ `--artifact-dir` 口径修正（默认目录 gitignored，自定义路径为操作者显式自选）；④ 状态文档 commit 措辞修正。**合并收口（回填 2026-09-12，supervisor 给定事实）**：已随 **PR #85** 合并 main（merged_at **2026-09-11T17:34:05Z**，merge commit `52980c637f4e39fec196a6563dbab1875faa6a8f`，feature head `80e599d07fb448766d97a105c99d83275a50784a`，本地 git 可验证；远端 feature 分支已删除）；PR CI run `34627846208` 与合并后 main push CI run `34628419347` 均全部 5 job（Web/API/Docker/Android/Release tools）SUCCESS。本回填切片分支 `docs/m14-12-production-monitoring-results`（基于 main@52980c6，docs-only，仅回填合并/CI/生产执行结果，本 Claude 回合仅做本地 commit）：

- **双模式**：默认 **plan**（零 subprocess/零网络/零生产读取，socket+subprocess 双阻断测试实证；plan 报告零状态宣称）；**execute** 需 `--execute` 旗标 + 精确确认短语 `EXECUTE READ-ONLY PRODUCTION MONITORING`（一字不差）+ 全部阈值在硬顶内（R1 起：非有限浮点 nan/inf/-inf 拒绝；`--project` 严格白名单，被拒值不回显——均在 plan 报告写入/采集之前），缺一即 EXIT 2 零采集（Runner/Transport 零构造，构造计数器实证）。
- **只读采集面（固定画像）**：compose project `aios-m14-03-production-rehearsal`（--profile local）——compose ps（六受管服务 health/state）+ 六容器 docker inspect（state/health/RestartCount/image/started）+ 五默认端点 GET（Web 3011 `/`+`/login`、API 8000 `/health`、FunASR 8010/CosyVoice 8011 `/health`）状态+延迟 + 容器日志安全错误摘要（`docker logs --tail`，只记匹配计数/级别/安全类别，**原文绝不持久化**）。
- **子进程白名单门（结构性）**：一切 docker 命令经 `ReadonlyRunner.is_readonly_docker_command`——仅 compose ps / inspect --format / logs --tail 三形态放行，stop/rm/kill/restart/down/exec/up/logs -f/非 docker 程序一律在任何执行之前拒绝；Windows 恒 CREATE_NO_WINDOW；loopback/GET-only/`http.client` 直连零代理面纪律与 M14-11 同款（恶意假代理零连接实证，proxy env 仅键名存在性入注记）。
- **部分失败如实入档**：任一采集器失败 → `partial=true` + 安全类别（仅类别+异常类名）→ `overall_status=incomplete`；**缺失绝不当作 healthy**（fail-closed：failed 项恒为可见 critical alert）。
- **阈值/状态**（全部含边界，warn 恒可见）：compose 6/6 healthy、五端点恒 200、容器 health（unhealthy/非 running → critical；starting/none → warn）、RestartCount（默认 warn≥1/critical≥5）、日志错误计数（默认 warn≥5/critical≥20）、端点延迟（默认 warn≥1000ms/critical≥5000ms）；`overall_status=ok|warn|critical|incomplete` + 逐项 alert；`monitoring_ready` 仅采集完整且零 warn/critical 时 true——**≠ production ready，本工具绝不宣称生产就绪**。
- **报告**：schema 版本化（v1）JSON+Markdown **原子写**（同目录 tmp+fsync+os.replace；拒绝 symlink 组件/越界 stem；无 tmp 残留）；**默认落 gitignored `.verify/artifacts/m14-12-production-monitoring/`（`--artifact-dir` 自定义路径为操作者显式自选覆盖——其位置与 gitignore 状态由操作者负责，报告边界注记/CLI help/运行时注记同口径）**；含 UTC 时间、配置、边界注记、collector 状态、阈值结果与计数自洽；写盘前防御性脱敏终防线。退出码：0 plan/完整采集 ok|warn（warn 恒可见）；2 非法/fail-closed/incomplete/critical（含报告写失败——证据不可失）。
- **验证（开发回合 + R1 修正回合）**：聚焦契约测试 **189 passed**（连跑两遍全绿；交付 149 + R1 回归 40）；邻居回归 `test_soak_rehearsal.py` **61 passed**、`test_production_recovery.py` **45 passed**、`test_windows_startup_task.py` **66 passed**；`ruff check services/api`（另含工具+测试文件）全过；`py_compile`、`git diff --check HEAD^ HEAD` 过。测试唯一真实 socket 流量为自起 127.0.0.1 ephemeral 假服务器/假代理，**生产端口 3011/8000/8010/8011 与真实 Docker 全程零触碰**。
- **生产监控执行结果（supervisor 获准窗口执行，2026-09-11T17:39:20Z–17:39:21Z，supervisor 给定事实如实回填；原始报告 gitignored 不入库，仅引用文件名与指标）**：supervisor 在 canonical main（merge `52980c6` 之后）执行一次真实只读生产监控（gitignored `.verify/artifacts/m14-12-production-monitoring/monitor-20260911-173920.json`（14185 bytes）/`monitor-20260911-173920.md`（工具产物，不入库；3330 bytes））：compose `aios-m14-03-production-rehearsal` 六服务全部 running healthy 且 restart_count 全 0；五端点 GET 全 200（延迟 ms：web-root 7.088、web-login 12.909、api-health 12.388、funasr-health 24.444、cosyvoice-health 27.641）；逐容器日志摘要 error_total 全 0；`partial=false`、阈值计数 ok=34/warn=0/critical=0、`overall_status=ok`、`monitoring_ready=true`。
- **边界**：**工具交付并合并；开发回合未执行生产采集（supervisor 已执行首次单次真实只读监控，全绿快照）；`production_ready=false` 仍不变——`monitoring_ready` ≠ production ready**；未开放（后续切片）：持续/定时采集与调度、外部告警接入、指标历史与留存、阈值随时间的标定、跨机监控。零密钥/零 env 原文/零 token/零 header/零原始日志行入档；本 Claude 开发回合仅做本地 commit（supervisor 审查与 remote 发布在其后进行）；本回填回合 docs-only——零生产采集/零容器改动/零计划任务/零 env 触碰/零密钥读取/零生产数据写入；不触碰 untracked `.claude/`（本机证据，不入库）。详见 `docs/evidence/m14-12-production-monitoring/`。

## 前一任务（M14-11 生产 soak/并发彩排 harness + 生产 soak 执行结果回填，PR #83 已合并）

**M14-11 生产 soak/并发彩排 harness + 生产 soak 执行结果回填**（交付分支 `feat/m14-11-production-soak`（基于 `main@3634d90`），已随 **PR #83** 合并 main（merge commit `14d7e2f5c1193783c1a84aa7a5cd5418abb3029b`，feature head `bc3b5ceb618bf9f4e415e2f8ba6a82636b0ca27c`，本地 git 可验证——本地 gh/git 桥损坏，PR 由 supervisor 经 GitHub REST API 创建并合并）；本回填切片分支 `docs/m14-11-production-soak-results`（基于 main@14d7e2f，docs-only，只 commit 不 push）。动机：「长稳/并发 soak」是 `production_ready=false` 的既有阻塞项，但直接对生产栈发起负载缺乏安全护栏——本切片先交付**可复用、fail-closed 的只读彩排 harness**，把「能不能安全地打、打多狠、打什么」固化进工具与契约测试；交付回合零生产流量（开发回合不得运行负载测试），**supervisor 已于 2026-09-11 获准窗口用本 harness 执行三轮有界只读生产 soak（全部零失败），本回填切片如实记录结果**。交付回合新增 `tools/ops/soak_rehearsal.py`（单文件纯标准库，与 production_recovery.py 同款纪律：注入式 transport/clock、零第三方依赖）+ `services/api/tests/test_soak_rehearsal.py`（61 项契约测试，含 R1 membership 语义回归）+ `docs/evidence/m14-11-production-soak/README.md`，更新本文件/ROADMAP/CHANGELOG/`tools/ops/README.md`）：

- **双模式**：默认 **plan**（零网络，打印计划并落 plan 报告）；**execute** 需五要素齐备——`--execute` 旗标 + 精确确认短语 `EXECUTE READ-ONLY LOOPBACK SOAK` + 有界 duration（≤120s）+ 有界 concurrency（≤8）+ 总请求上限（≤2000），缺一即 EXIT_USAGE 零请求；全部限制为保守硬顶，超顶在发起任何请求前可见拒绝（即使五要素齐备）。
- **目标面固定**（不可经 CLI 注入任意 URL）：Web `http://127.0.0.1:3011/` 与 `/login`、API `http://127.0.0.1:8000/health`；`--include-voice` 才加 FunASR/CosyVoice 低频 GET `/health`（8010/8011，默认每目标 ≥2s，硬顶 ≥1s——绝无音频/推理请求）。
- **网络纪律**：GET-only、unauthenticated、无 cookie/token/mutation/DB 写/房间会话创建/LLM 调用；仅接受**字面 loopback IP**（127.0.0.0/8、`::1`），主机名一律拒绝（零 DNS）；`http.client` 直连 = 结构性代理旁路（恶意假代理零连接测试实证）；proxy env 仅探测键名存在性，值绝不读取/记录。
- **报告**：schema 版本化 JSON + Markdown 落 gitignored `.verify/artifacts/m14-11-production-soak/`（原始生产结果绝不入库）；含 start/end UTC、限制、每目标计数/status 分布/latency min-p50-p95-p99-max/吞吐、安全归类错误（仅类别+异常类名）、停止原因与 `completed_after_deadline`（deadline 后零新发、在途限于单请求超时、部分结果如实入档）；绝不记录 header/body/query/凭据/env 值。
- **验证**（交付回合）：聚焦契约测试 **60 passed**（三连跑全绿；覆盖 plan 零网络、门禁 fail-closed、loopback/代理、引擎 deadline/语音门控/并发硬顶、统计分位、报告 schema、脱敏层与源码契约——零 `urllib.request`/proxy 面/子进程/容器面字面量，恒 GET 仅 UA+Accept 头）+ R1 修正回归 **61 passed**；邻居套件（recovery/startup_task）111 passed；ruff/py_compile/`git diff --check` 全过；测试唯一真实 socket 流量为自起 127.0.0.1 ephemeral 假服务器/假代理，**开发回合生产端口 3011/8000/8010/8011 全程零触碰**。
- **生产 soak 执行结果（supervisor 获准窗口，2026-09-11，supervisor 给定事实如实回填；原始报告 gitignored 不入库，仅引用文件名与指标）**：执行前基线 compose `aios-m14-03-production-rehearsal` 6/6 healthy、api 容器 `909f99fc20d4…`（started `2026-09-11T01:12:47.107522172Z`，`aios/api:m14-03-prod-rehearsal`）、web 容器 `5be2e19db2e7…`（started `2026-09-11T09:09:05.420392796Z`，`aios/web:m14-05-security`）、Web `/`+`/login`+API/FunASR/CosyVoice `/health` 全 200、voice PID 1183/2061 不变、恢复任务 LastTaskResult=0。三轮执行：`soak-20260911-145423.json`（工具产物，不入库；concurrency 2，wall 6.5s，120/120 成功，p99 13.362ms，18.462 rps）、`soak-20260911-145508.json`（工具产物，不入库；concurrency 4，wall 8.266s，300/300 成功，p99 12.929ms，36.293 rps）、`soak-20260911-145557.json`（工具产物，不入库；配置 60s/concurrency 4/max 2000，wall 54.579s，2000/2000 成功，p99 13.048ms，36.644 rps）——三轮均零失败、零 `completed_after_deadline`、停止原因 max-requests、每目标全 200（40/40/40、100/100/100、667/668/665）。执行后基线与执行前逐项一致（compose 健康、五端点、容器 ID 与 started、voice PID、**零恢复任务触发**）。PR CI run `34612290177` 与合并后 main CI run `34612382356` 均 5 job 全败 `step_count=0`——与 PR #82 同源的外部 GitHub Actions 0-step 形态失败（非代码回归，CI 未运行不隐藏）。
- **边界**：soak 为合成只读 loopback GET（`/`、`/login`、`/health`），无认证/cookie/mutation/模型推理，**语音面零负载**（不宣称语音 soak 或真实用户负载）；本证据**仅闭环「有界本地彩排 soak」**，不覆盖真实客户端验收、跨机、>60s 长稳、监控/告警、外部 Actions 故障、Harmony AGC/发布链——`production_ready=false` 不变。回填切片零生产流量/零容器/恢复 env/计划任务/引擎/代理面触碰；零密钥/零 env 原文/零 token/零 SID 入档；不触碰 untracked `.claude/`（本机证据，不入库）。详见 `docs/evidence/m14-11-production-soak/`。

## 前一任务（M14-10 生产 Web-only 升级收口 + 状态台账回填，PR #82 已合并）

**M14-10 生产 Web-only 升级收口 + 状态台账回填（docs-only）**（分支 `docs/m14-10-production-web-upgrade`，基于 `main@433d018`（PR #81 merge commit，本地 git 可验证）；动机：M14-05（next 16.3.4 安全升级，**PR #76** 已合并）与 M14-09（独立 Web 镜像 tag 锚点，**PR #81** 已合并）两道前置都已在 main，但生产 web 容器仍是 `aios/web:m14-03-prod-rehearsal` 旧一代——supervisor 先完成**首次 Web-only 生产升级**，本切片再以 docs-only 把全部事实回填进唯一进度真相源（此前本台账与 ROADMAP 仍记 M14-05「未合并」、生产 Web 未升级——均为过期口径，一并修正）。只新增 `docs/evidence/m14-10-production-web-upgrade/README.md` 并更新本文件、`docs/ROADMAP.md`、`docs/CHANGELOG.md` 与 M14-09 证据 README 的过期措辞指针；不改任何代码/测试/workflow/env 文件/容器/服务/计划任务，docs-only 不跑 pytest；本地 gh/git 桥损坏，PR 创建/合并由 supervisor 经 GitHub REST API 代行（**PR #82**，即本分支）——本切片只 commit + push 分支，不自行合并）：

- **M14-09 合并收口**：feature commit `321fb50c422af7257b9995c2b13ebcf23918da7d`，**PR #81** merge commit `433d0184e0202bd3379c74517f7d3e69fe6e88f6`（本地 git 可验证——merge 第二父即 feature commit）。合并前本地独立验证（M14-09 切片口径）：聚焦五套件 **237 passed / 2 skipped**；compose config quiet × {无 profile/local/hybrid/cloud} 4× exit 0；ruff、`bash -n`、`py_compile`、`git diff --check` 全过。PR #81 CI run `34582538887` 五 job 全失败且 `step_count=0`——与 PR #78/#79 同源的已知外部 GitHub Actions/billing 形态失败，**非代码回归**，亦不隐藏 CI 未运行（远端 CI 当前不构成门禁事实）。
- **生产 Web-only 升级（2026-09-11，本机生产栈口径）**：升级前 compose 项目 `aios-m14-03-production-rehearsal` 6/6 healthy（旧 web 容器 `3a9a271f…`，镜像 `aios/web:m14-03-prod-rehearsal`；api 容器 `909f99fc…` started `2026-09-11T01:12:47Z`）；目标镜像 `aios/web:m14-05-security`（image ID `sha256:793060d3…`）临时预检容器 `/` 与 `/login` 双 200 后移除，运行日志自报 **Next.js 16.3.4**；supervisor 先把 gitignored 真实 recovery env 备份到仓库外，再做唯一一次非密钥键变更——补 `AIOS_WEB_IMAGE_TAG=m14-05-security`、`AIOS_IMAGE_TAG=m14-03-prod-rehearsal` 不变；canonical compose（`-f infra/docker-compose.yml --env-file infra/env.production-recovery up -d --no-build --no-deps web`）只重建 web——新容器 `5be2e19d…`（started `2026-09-11T09:09:05Z`）镜像 `aios/web:m14-05-security`，healthy。升级后 Web `http://127.0.0.1:3011/` 与 `/login`、API `/health`、FunASR `/health`、CosyVoice `/health` 全 200，compose ps 六服务全 running healthy；**api 容器 ID/启动时间在部署后与恢复任务触发后两次核对均不变**，其余 compose 服务全程 healthy。
- **语音边界（不写成被重启）**：`voice_service_control status` 显示 FunASR/CosyVoice unmanaged-running 且 healthy，owner PID **1183 / 2061** 全程不变；恢复 dry-run 与真实任务两次均选择 leave/untouched。
- **恢复任务双绿**：dry-run 六键 pin 6/6 一致、栈快照 6/6 healthy、compose up 仅计划、语音 untouched、result OK；官方 `Start-ScheduledTask` 于 **2026-09-11 17:09:55（本地时间）** 真实触发 `AIOS-Production-Recovery`，任务 Ready、`LastTaskResult=0`，日志 `artifacts/recovery/recovery-20260911-170957.log`（gitignored 本机留存）报告六键 pin 6/6、`up` 幂等 no-op、6/6 healthy、FunASR/CosyVoice untouched、result OK。
- **回滚锚点**：Web-only 回滚 = recovery env 把 `AIOS_WEB_IMAGE_TAG` 改回 `m14-03-prod-rehearsal` 重跑同一 canonical compose 命令；api 锚点全程不动（旧镜像仍在本机）。
- **边界**：`production_ready=false` 不变——剩余阻塞含长稳/并发 soak、真实客户端验收、监控/告警收口、GitHub Actions 外部 0-step 故障恢复、HarmonyOS AGC 签名/真机发布链；零密钥/零 env 原文/零 token/零 SID 入档（含本条目与证据 README）；不触碰 untracked `.claude/`（本机证据，不入库）。详见 `docs/evidence/m14-10-production-web-upgrade/`。

## 前一任务（M14-09 Web 镜像 tag 独立发布/回滚锚点，PR #81 已合并）

**M14-09 Web 镜像 tag 独立发布/回滚锚点（工程修正）**（分支 `fix/m14-09-web-image-tag`，基于本地 `main@539dbe1`（PR #76 树，本地 git 可验证）；动机：生产 pin 此前 `AIOS_IMAGE_TAG` 同时绑定 api/web——只升级 Web 时要么破坏 recovery pin、要么同 tag 混用两代镜像。该切片本身**不改变当时生产容器、不触碰 `infra/env.production-recovery`（本机证据，不入库）、不启停任何服务**，只解锁后续 Web-only 升级路径）：

- **合并收口（回填 2026-09-11）**：feature commit `321fb50c422af7257b9995c2b13ebcf23918da7d`，**PR #81** merge commit `433d0184e0202bd3379c74517f7d3e69fe6e88f6`（本地 git 可验证）。合并前独立验证与 CI 外部失败口径见上方 M14-10 条目。合并后的 env 补键与首次 Web-only 升级演练**已由 M14-10 完成**（见当前任务条目与 `docs/evidence/m14-10-production-web-upgrade/`）。
- **设计**：compose 中 `web` 镜像改读独立 `AIOS_WEB_IMAGE_TAG`（默认 `local`），api 仍读 `AIOS_IMAGE_TAG`（默认 `local`）——两锚点互不跟随；普通 compose 用法（`up`/`down`/`config`/CI `--build`）不受影响（各自默认渲染，`docker compose config` 可见）；只设 `AIOS_IMAGE_TAG` **不会**改变 Web tag（不再有隐性同 tag 耦合）；同 tag 发布/回滚 = 显式同时设置两个变量；Web-only 升级 = 只设 `AIOS_WEB_IMAGE_TAG`。`production_recovery.py` pin 必需键扩为**六键**（新增 `AIOS_WEB_IMAGE_TAG`，在线事实取自 web 容器镜像、与 api 分别 inspect 互不派生；仍只报键名绝不输出值）；env 模板、`build_release_candidate.sh`（同 tag 显式双变量，发布包语义不变）、根 README 回滚 runbook、tools/ops README、DEVELOPMENT 同步。
- **测试**：`test_production_recovery.py` +2（web 镜像事实独立缺失拒绝；web tag 漂移仅报 `AIOS_WEB_IMAGE_TAG` 不连坐 api）；`test_versioning_rollback.py` 渲染断言改四场景（默认 / api-only 不连坐 / 双变量同 tag / web-only）；`test_compose_restart_policy.py` 六键模板 + 静态镜像锚点契约（web 不引用 `AIOS_IMAGE_TAG`）；`test_release_candidate.py` 双变量断言。
- **运维注意（原 fail-closed 推论，已随 M14-10 落地）**：曾预判「合并后下一次 recovery enforce 会因真实 env 缺 `AIOS_WEB_IMAGE_TAG` 键可见拒绝」——supervisor 已在 M14-10 部署前补键（`AIOS_WEB_IMAGE_TAG=m14-05-security`，`AIOS_IMAGE_TAG=m14-03-prod-rehearsal` 不变），首次 enforce 即绿灯，未触发该拒绝；此前以单 `AIOS_IMAGE_TAG` 同滚 api/web 的旧用法，自合并起须显式双变量。
- **边界**：`production_ready=false` 不变；M14-09 切片零容器改动（全部验证为 compose config 渲染与全 fake 测试），生产落地部分由 M14-10 完成。

## 前一任务（M14-08 进度台账事实回填，PR #80 已合并）

**M14-08 进度台账事实回填（docs-only）**（分支 `docs/m14-08-production-status-backfill`，基于 `origin/main@832e5eb`（PR #79 merge commit，本地 git 可验证）；已随 **PR #80** 合并 main（merge commit `cae7aa0`，本地 git 可验证）；唯一目的：把唯一进度真相源恢复可信——此前「当前任务」停在 M14-01「本地实现，待审查」，而 main 实际已前进三个合并点（aef48f6 / PR #78 merge 5bd3db7 / PR #79 merge 832e5eb）。该切片只改本文件与 `docs/ROADMAP.md`，不改任何代码/测试/workflow/配置，docs-only 不跑 pytest；`docs/delivery/11_IMPLEMENTATION_BACKLOG.md` **不改**——该 backlog 仅定义 M0–M7 任务 ID，M12–M14 从未在其中建目（既有惯例：M12+ 状态以本台账与 ROADMAP 为准），无可回填条目）：

- **事实来源（本切片只用这些，不推测）**：本地 git 历史（merge/feature commit 及其 parents/统计，本地可验证）；入库证据 `docs/evidence/m14-06-production-resilience/REPORT.md`（R1–R4 全记录）；已合并提交 `aef48f6`（M14-01..04 + M14-06 R1–R2.1 汇总合并，37 files +8065/−182，提交信息载明合并前独立本地验证与 GitHub Actions 外部失败）、`5bd3db7`（PR #78 merge，M14-06 R3）、`832e5eb`（PR #79 merge，M14-07）；supervisor 生产验收给定事实（2026-09-11 本机生产恢复验收，见下方 M14-06 条目「生产验收」）。
- **里程碑快照（回填后口径）**：M14-01/02 本地真实语音部署与部署验收（已随 aef48f6 进 main）；M14-03 离线 wetext 缓存零网络复用（`78ce29e`，随 aef48f6 进 main）；M14-04 voice_service_control 受控生命周期 + fail-closed 二轮（`a2b542c` + `6319eb0`，随 aef48f6 进 main）；M14-05 Next 16.3.4 安全升级（`5e47fd2` 原实现，回填时点**未合并入 main**——回填修正 2026-09-11：已随 **PR #76**（head `539dbe1`、merge `ebbb700`）合并 main，见专条）；M14-06 生产恢复编排 + restart 策略 + Windows 登录自愈任务（R1–R2.1 随 aef48f6；R3 随 PR #78）；M14-07 schtasks XML 字节编码回环修复（PR #79，`832e5eb`）。
- **生产验收（2026-09-11，本机生产栈自愈口径——不是、也不写成全局 production_ready=true）**：隐藏登录自愈任务 `AIOS-Production-Recovery` 真实安装并回读 installed；官方 `Start-ScheduledTask` 触发——13:03:39 触发、13:03:47 Ready、LastTaskResult=0；编排日志 `artifacts/recovery/recovery-20260911-130342.log`（gitignored 本机留存）确认 Docker engine ready、compose config OK、pin 五键在线一致 5/5、`up -d --no-build` 幂等 no-op、六服务 6/6 healthy、FunASR/CosyVoice `/health` 200 且未触碰；触发后复测 API 8000 `/health` 200、Web 3011 200、FunASR 8010 200、CosyVoice 8011 200、startup task status=installed。详见下方 M14-06 条目。
- **下一生产阻塞点（待选，不预写结论）**：① M14-05（Next 16.3.4 安全升级）未合并 main——main 仍在 next@15.5.24（该提交信息记录其生产审计 1 moderate + 1 high）（回填修正 2026-09-11：PR #76 已合并、M14-10 已完成生产 Web-only 升级，本项已解除；②③仍有效）；② GitHub Actions 外部基础设施/billing 故障未恢复（PR #78 run `34563126434` 与 PR #79 run `34564346333` 均为约 4–5 秒、5 job、0 step 的形态失败，见 M14-07 条目——远端 CI 当前不构成门禁事实，本地通过不掩盖 CI 未绿）；③ 真机/跨机复现、并发容量与长稳、AGC 签名发布等既有边界未动。`production_ready=false` 不变。
- **边界（本切片）**：docs-only；未触碰任何生产服务、Docker Desktop、CC Switch、sing-box、模拟器；未启动/停止/触发任何计划任务；未输出任何 token/key/password/secret 或本机 SID；不修改 untracked `.claude/`（本机证据，不入库）。

## 前一任务（M14-07 schtasks XML 字节编码回环修复，PR #79 已合并）

**M14-07 schtasks /XML 字节编码回环修复（M14-06 R4，PR #79 已合并）**（分支 `fix/m14-07-startup-task-byte-encoding`，基于 `origin/main@5bd3db7`（PR #78 merge commit，本地 git 可验证）；修复生产验收 blocker——canonical 5bd3db7 上 `windows_startup_task.py status` 仍返回 unknown：PowerShell 管道表面为 UTF-16LE 无 BOM（R3 观测形态），但工具实际路径 `RealRunner.run_raw`（Python 原始字节捕获）拿到的是**合法 ASCII/UTF-8**（len 1446、前缀 hex `3c3f786d6c2076657273696f6e3d2231`、后缀 `0a3c2f5461736b3e`，prolog 仍声明 UTF-16——声明与字节不一致，不作判定依据）；R3 解码器把无 BOM 字节一律按 UTF-16LE 强解而拒绝该合法 XML。修复（narrow）：`decode_schtasks_xml` 按**字节形态**严格判定，接受四形态（UTF-16LE 无 BOM / LE BOM / BE BOM / UTF-8 `<?xml` 起始；无 BOM 形态要求 prolog 起始，防 OEM 乱码与截断误判），其余拒绝 fail-closed；归属判定、install/uninstall 语义零改动；文档把编码口径改为「随捕获通道而变（PowerShell UTF-16LE 管道 vs Python UTF-8 raw capture），不宣称单一编码」）：

- **合并状态**：feature commit `556b35c`；**PR #79** merge commit `832e5eb`（本地 git 可验证，即本回填分支的 base）。PR CI run `34564346333` 为外部基础设施/billing 形态失败（约 5 秒、5 job、0 step）——与 PR #78 run `34563126434`（约 4 秒、同形态）及 aef48f6 提交信息记录的 Actions 故障同源，**非代码回归**；本地门禁不用于掩盖 CI 未绿。
- **验证状态（2026-09-11，本地口径）**：聚焦 startup-task 套件 **66 passed**（60 → 66：诊断字节形态逐字复刻（前缀/后缀 hex 断言）、utf8-pipe 形态 query_task=installed + status exit 0、拒绝面 +4（UTF-8 prolog 截断 / 非法 UTF-8 续字节 / 奇数长度 UTF-16 截断 / UTF-16BE 无 BOM）、四形态解码等价）；相邻六套件 **216 passed / 2 skipped**；Codex 独立复跑 startup-task+recovery **109 passed**；ruff / py_compile / `git diff --check` 通过。
- **证据**：入库 `docs/evidence/m14-06-production-resilience/REPORT.md`「Round 4 修正记录」。
- **边界**：R4 开发轮零真实 schtasks 写操作、未触发任务；`production_ready=false` 不变。

## 前一任务（M14-06 生产恢复编排 + restart 策略 + Windows 登录自愈任务，aef48f6 + PR #78 已合并）

**M14-06 生产韧性（compose restart 策略 + production_recovery 编排 + Windows startup task；R1–R2.1 随 aef48f6、R3 随 PR #78 合并）**（功能分支 `feature/m14-06-production-resilience` 基于 `6319eb0`（M14-04，本地 git 可验证）；四轮迭代——R1 恢复编排与 restart 策略（`9610ff2`）、R1.1 五键 pin fail-closed 修正（`3bfdd85`）、R2/R2.1 startup task 管理器 + 静默 VBS wrapper（`a939927`/`d107b57`）、R3 真实 Task Scheduler 回环适配（**PR #78**，feature commit `aa8ba8e`，merge commit `5bd3db7`）：UAC 提升安装实证、/XML 字节面捕获（`Runner.run_raw`）、Task Scheduler 归一化存储适配（URI 重写为 `\AIOS-Production-Recovery` + 默认值元素省略 + Description 持久标记归属判定 + 归一化省略默认值的条件认可），install/create 语义与 uninstall 零删除边界不变。全程详见入库证据 `docs/evidence/m14-06-production-resilience/REPORT.md`（R1–R4）与 `tools/ops/README.md`）：

- **生产验收（2026-09-11，本机生产栈自愈口径；不是全局 production_ready=true）**：supervisor 在 canonical 主仓库以提升令牌真实安装隐藏登录自愈任务 `AIOS-Production-Recovery` 并回读 installed；以官方 `Start-ScheduledTask` 触发——**13:03:39 触发、13:03:47 Ready、LastTaskResult=0**；编排日志 `artifacts/recovery/recovery-20260911-130342.log`（gitignored 本机留存）确认：Docker engine ready、compose config 校验 OK、pin 五键在线一致 **5/5**、`up -d --no-build` 幂等 **no-op**（零重建）、六服务 **6/6 healthy**、FunASR/CosyVoice `/health` 200 且**未触碰**（受控调和不误杀边界）；触发后复测 API 8000 `/health` 200、Web 3011 200、FunASR 8010 200、CosyVoice 8011 200、`windows_startup_task.py status`=installed。这是**本机单机生产栈**的登录自愈验收——并发容量/长稳、跨机复现、生产后端/生产 DB 仍不在口径内。
- **测试与门禁（R3 轮，本地口径）**：聚焦 startup-task **60 passed**；相邻六套件 **210 passed / 2 skipped**；全量 `--basetemp=<仓库外>` 在 loopback 代理旁路（`NO_PROXY=127.0.0.1,localhost`）下 **1920 passed / 32 skipped, exit 0**（与主分支合并态记录 1906/32 + 净增 14 项逐数吻合）；环境直跑的 2 例 voice「不可达端点」失败为 sing-box 系统代理拦截 127.0.0.1:1 所致，已在未含改动的基线 `d107b57` 上复现同样失败（环境因素，非代码回归）。PR #78 CI run `34563126434` 外部基础设施/billing 形态失败（约 4 秒、5 job、0 step），见 M14-07 条目。
- **边界**：真实安装/触发均由 supervisor 在获准窗口执行；R3 开发轮零真实 schtasks 写操作。`production_ready=false` 不变。

## 前一任务（M14-05 Next 16.3.4 安全升级，PR #76 已合并）

**M14-05 Web 安全升级（fix(web): next 16.3.4，已随 PR #76 合并）**（分支 `fix/m14-05-web-next-security`，原实现 commit `5e47fd2`（基于 `984539e`（PR #71 merge commit）），2026-09-11 rebase 至 `main@cae7aa0`（PR #80 merge commit）后以 head `539dbe1` 提交 **PR #76** 并合并——head `539dbe17df302f9d8b191a4bbc753948ee91d55d`、merge commit `ebbb700045d6a3ec0305f841d34c079600cf875d`，本地 git 可验证；起因：官方 registry 口径 `npm audit --omit=dev` 报 1 moderate + 1 high——next@15.5.24 内嵌生产 postcss@8.4.31（GHSA-qx2v-qp2m-jg93 / GHSA-6g55-p6wh-862q / GHSA-fxqj-rqcc-2cmp / GHSA-r28c-9q8g-f849），15.x 内不可重解；升级 next 与 eslint-config-next 至 16.3.4（官方 registry），嵌套 postcss 解析至 8.5.23，生产 audit 0 漏洞。兼容面：eslint flat config 直取 core-web-vitals/typescript（弃 FlatCompat）、react-hooks v7 新诊断（set-state-in-effect ×9、refs ×1）降为 warn 并记跟进债、tsconfig jsx preserve→react-jsx、next-env.d.ts import 形态；业务组件零改动；8 files +816/−290（含 `docs/evidence/m14-05-web-security/README.md`，已随合并入 main））：

- **状态（回填修正 2026-09-11）**：原「未合并入 main」口径已过期——本地 git 验证 `git merge-base --is-ancestor 539dbe1 ebb7000` 为真：PR #76 已合并，main 已含 next 16.3.4（旧提交信息所记 next@15.5.24 生产审计项即本升级起因，见上）。**生产 web 面已于 2026-09-11 经 M14-10 升级至 `aios/web:m14-05-security`（运行时自报 Next.js 16.3.4）**，见当前任务条目与 `docs/evidence/m14-10-production-web-upgrade/`。
- **边界**：生产 web 已升级为单机生产栈口径（M14-10）；`production_ready=false` 不变。

## 前一任务（M14-04 voice_service_control 受控生命周期，随 aef48f6 合并 main）

**M14-04 本地语音服务受控生命周期（feat + fail-closed 二轮，随 aef48f6 合并 main）**（commits `a2b542c`「feat(voice): controlled local voice service lifecycle (M14-04)」与 `6319eb0`「fix(voice): fail-closed round 2 for voice service control (M14-04)」，本地 git 可验证；交付 `tools/voice/voice_service_control.py`（单文件纯标准库）——FunASR/CosyVoice 统一受控生命周期入口 status/start/stop/restart：manifest 即事实源（gitignored artifacts/voice/<engine>/service/，launcher 先落 PID 再 exec 保持同 PID，原子记录 PID/端口/启动时间/cmdline 标记/WSL 工作区）；start 幂等（manifest/PID/端口三重事实校验，stale manifest 清理并明确报告，端口被不受管进程占用拒绝启动并报告属主，O_EXCL 锁串行化并发）；stop 拒绝误杀——只停 manifest 归属且 cmdline 仍匹配且工作区一致的单个 PID（TERM→宽限→KILL），**绝无 pkill/killall/按端口杀**；Windows 侧 CREATE_NO_WINDOW。配套契约测试 `test_voice_service_control.py`（一轮 +859 行）。二轮三条 fail-closed 修正（`6319eb0`）：① 健康探测零代理——`/health` 恒经 `ProxyHandler({})` opener 直连 127.0.0.1，继承的 HTTP_PROXY/http_proxy 或系统代理不得劫持回环探测（本机代理代笔回环端口返回 502/RST 会污染判定），不改进程代理环境变量；② 端口不符 fail-closed——manifest 端口 ≠ 当前请求端口 → status 报双端口并保留 manifest，start/stop/restart 一律拒绝（rc=3，零 spawn 零信号）；③ 仓库外 `--service-dir` fail-closed——写路径命令在任何写动作（lock/launcher/spawn）之前拒绝仓库外目录（rc=2、目录零创建），测试豁免开关 `VOICE_SERVICE_ALLOW_OUTSIDE_SERVICE_DIR=1` 显式 opt-in。二轮验证（提交信息记录）：定向 94 passed（新增 10 条回归）、全量 1809 passed / 31 skipped）：

- **合并收口**：两提交均在 aef48f6 的 feature 侧链上，随 aef48f6 进入 main（本地 git 可验证）。
- **边界**：受控调和只认 manifest 精确匹配的自身服务；M14-06 编排与 2026-09-11 生产验收中「FunASR/CosyVoice 未触碰」即依赖该边界。`production_ready=false` 不变。

## 前一任务（M14-03 离线 wetext 缓存零网络复用，随 aef48f6 合并 main）

**M14-03 确定性离线 wetext 缓存（zero-network reuse，随 aef48f6 合并 main）**（commit `78ce29e`「feat(voice): deterministic offline wetext cache with zero-network reuse (M14-03)」，3 files +251（bootstrap/bridge/契约测试），本地 git 可验证；问题：CosyVoice frontend 构造 `wetext.Normalizer()` 无路径参数，`snapshot_download("pengzhendong/wetext")` 每次启动都打 ModelScope——冷启下载文件到用户家目录缓存、暖复用仍有 revision/file-list 元数据 API 请求（modelscope 1.20 无离线 env 无缓存回退，查找失败会**静默禁用文本正则化**）；修复（窄域 + 契约测试）：`MODELSCOPE_CACHE` setdefault 到 gitignored `artifacts/voice/cosyvoice/modelscope-cache`（显式 env 优先）；bridge 在引擎加载前若四个 FST 载荷不全则预热缓存（唯一容忍网络的步骤，`COSYVOICE_SKIP_WETEXT_WARMUP=1` 可跳过）；载荷完整时仅把 wetext 的 snapshot_download 绑定 `local_files_only=True`（其他 model id 原样透传，不写用户家目录缓存）；加载后内省 `frontend.text_frontend` 让降级可见而非静默；bootstrap 在模型缓存回退检查后预热同一缓存并导出 `MODELSCOPE_CACHE`。提交信息记录 live 验证：第二次复用重启**零文件下载且零 ModelScope HTTP 请求**、/health 200、TTS RIFF/WAV 326444 B（pcm_s16le 24kHz mono）、text frontend active: wetext、FunASR 全程未触碰）：

- **合并收口**：随 aef48f6 进入 main（本地 git 可验证）。原始证据 `.verify/m14-03-voice-offline-cache/evidence/`（gitignored，不入库）。
- **边界**：离线口径覆盖 wetext 正则化资源；模型本体与前端 MB 级 FST 的离线冷机预置/打包仍为运维后续项（M14-01/02 边界原文保留）。`production_ready=false` 不变。

## 前一任务（M14-01 + M14-02 本地真实语音部署，已随 aef48f6 合并 main）

**M14-01 本地真实语音部署第一切片（已随 aef48f6 汇总合并进入 main）**（分支 `feature/m14-01-local-voice-deployment`，基于 `main@984539e`（PR #71 merge commit，本地 git 可验证）；交付 local real voice engine integration + 可复现 bootstrap——主 API 不嵌模型 SDK，新增本地真实引擎 HTTP adapter 与部署工具，未部署任何真实模型）：

- **目标与定版架构**：首发不做 Qwen3-14B/ASR/TTS 三引擎同卡常驻（RTX 5070 Ti 16GB）——ASR 用 FunASR SenseVoiceSmall **CPU** OpenAI 兼容本机服务（录音片段转写口径，流式另立项）；TTS 用 CosyVoice 官方 Python 3.10 隔离环境 + Fun-CosyVoice3-0.5B-2512（cu128 torch），经本地 OpenAI 兼容 bridge 暴露 `/v1/audio/speech` 恒返回 WAV；全部服务只绑 `127.0.0.1`，key 可选不入库。
- **API 改动（4 files）**：① `services/api/app/voice/providers.py`：新增 `LocalFunAsrAsrProvider`（`local-funasr`）与 `LocalCosyVoiceTtsProvider`（`local-cosyvoice`）；与云端复用同一 OpenAI 兼容请求实现（`_openai_compatible_transcribe` / `_openai_compatible_synthesize` 辅助），但 provider 名与失败文案（「本地 …」）明确区分——本地引擎不冒充 cloud；api_key 为空不发 Authorization 头；失败 fail-closed 固定脱敏文案、ASR 响应形状校验、TTS 非空且 RIFF/WAV（M10-13 同口径）；超时可配（ASR 60s / TTS 120s 默认，本地推理慢于云端）。② `app/voice/routing.py`：`resolve_asr/resolve_tts` 增加 `local_ready`——local 默认想要真实本地引擎，endpoint 未配置降级 `fake`/`tone` 并透出 `fallback=true`；hybrid 的 ASR 同款本地语义、TTS 保持云端语义；cloud 模式不受影响。③ `app/core/config.py`：新增 `ASR_LOCAL_ENDPOINT/MODEL/API_KEY/TIMEOUT_SECONDS` 与 `TTS_LOCAL_ENDPOINT/MODEL/API_KEY/TIMEOUT_SECONDS` 八个槽位（endpoint 留空即降级，key 只放 .env）。④ `app/api/routes/voice.py`：providers 视图与 `_build_asr/_build_tts` 接入本地真实引擎；`/transcribe` 补 `X-Voice-Provider`/`X-Voice-Fallback` 响应头（与 `/synthesize` 同口径）；未知 provider 422。
- **部署工具（tools/voice/，8 files——5 个首发 + 3 个修正轮新增）**：`bootstrap_funasr_wsl.sh`（**uv** 隔离 Python 3.11 venv（修正轮，无 apt 假设）+ CPU torch/torchaudio + `funasr==1.4.15`（已验证 PyPI 含 `funasr-server` CLI 与 `/v1/audio/transcriptions`）+ fastapi/uvicorn/python-multipart，`funasr-server --host 127.0.0.1 --port 8010 --model sensevoice --device cpu`，模型经 `MODELSCOPE_CACHE` 落 gitignored artifacts）；`bootstrap_cosyvoice_wsl.sh`（**uv** 隔离 Python 3.10 venv + 官方仓库固定 commit `074ca6d`（2026-05-25 main HEAD，含 Fun-CosyVoice3 支持）+ cu128 torch（cu121 pin 剔除）+ **最小运行时依赖**（修正轮，见下）+ import 验证 + soundfile 加载探针（修正轮替代 sox 检查）+ ModelScope 下载 Fun-CosyVoice3-0.5B-2512，启动 bridge 127.0.0.1:8011）；`cosyvoice_openai_bridge.py`（`/health` 与 `/v1/audio/speech`，入参 model/input/response_format=wav，CosyVoice 惰性导入 + 后台线程加载，输出 PCM16/mono WAV（采样率取自模型），错误恒 JSON 固定脱敏文案不泄漏路径/key，模型未下载/依赖缺失/加载中/失败一律 503，可选 Bearer 鉴权）；`smoke_local_voice.py`（走主 API 同款 adapter 真实探测 ASR/TTS，输出 latency/bytes/RIFF/文本与 PASS/FAIL，默认自动下载官方中文样例到 artifacts，任一 FAIL exit 1）；`README.md`（PowerShell→WSL 调用与引号规则、工件布局、最小依赖与 compose 接线、幂等与固定版本、边界）；修正轮新增 `cosyvoice-runtime-requirements.txt` / `compose_voice_reachability.sh` / `run_api_tests.ps1`（见修正轮条目）。脚本幂等、artifacts 显式目录（`VOICE_ARTIFACTS_DIR` 可改址）、不写任何 secret。
- **测试（3 files）**：`test_voice_local_providers.py`（32 项：路由选择/成功/未配置降级/cloud 不受 local_ready 影响/显式 provider、MockTransport 成功与失败脱敏、非法 JSON 形状、TTS 空/非 RIFF/非 WAVE 拒绝、providers 视图、transcribe/synthesize 响应头、502 脱敏、未知 provider 422、**配置但引擎不可达 → 显式 502 且视图不静默换替身（真实 loopback 连接拒绝）**）；`test_voice_local_scripts.py`（21 项：bash -n（含可达性脚本）、py_compile、bridge WAV 序列化（钳制/空样本）、bridge 404/400/422/503/401 与无路径泄漏、bootstrap/最小依赖清单/可达性脚本/证据脚本文本契约与零密钥回显）；`test_voice_providers.py` 更新 3 项到新语义（local 未配置现在如实透出 fallback=true——M14-01 定版要求）；`test_compose_profiles.py` 新增 compose 透传与 host-gateway 渲染断言。
- **修正轮（2026-09-10，supervisor corrections，7 corrections）**：① **测试证据可复现**——`tools/voice/run_api_tests.ps1` 固化准确命令/解释器解析顺序/git head（记录数字所用解释器为 canonical venv（相对同级主检出 `..\..\ai-learning-os\.venv` 探测），Python 3.11.15 / pytest 9.1.1；UTF-8 BOM 兼容 Windows PowerShell 5.1）；② **CosyVoice bootstrap 去 apt 假设**——本机实测 WSL（Ubuntu 26.04）无 python3.10/sox，改 `uv venv --python 3.10 --seed` 隔离管理（uv 探测含 `~/.local/bin`——非登录 bash 的 PATH 不含它，实测 uv 0.12.5 在此路径），无 uv 给安装指引 fail-closed；③ **依赖最小化**——`tools/voice/cosyvoice-runtime-requirements.txt`（18 包 + cu128 torch：推理闭包 16 + bridge 服务面 fastapi/uvicorn——复审修正补入）由固定 commit `074ca6d` 导入闭包静态推导（源码证据：deepspeed 零引用、tensorrt/vllm 仅函数内导入、gradio webui 专用、librosa/lightning/matplotlib 等不在闭包），安装后真实执行 `import cosyvoice.cli.cosyvoice` 验证，不足时 `COSYVOICE_FULL_REQUIREMENTS=1` 回退官方完整清单；固定 commit 与 cu128 决策不变；④ **sox 显式解决**——官方 `load_wav` 显式 `torchaudio.load(..., backend='soundfile')`（源码实证，非 sox 后端），bootstrap 用克隆仓库 asset wav 真实加载探针，soundfile wheel 自带 libsndfile，无需 apt；⑤ **compose 接线**——api 服务透传 `AIOS_ASR/TTS_LOCAL_*` 六变量 + `extra_hosts: host.docker.internal:host-gateway`，容器地址 `http://host.docker.internal:8010/v1`，引擎仍只绑 WSL 127.0.0.1 绝不 0.0.0.0；⑥ **可达性实证**（2026-09-10 本机：WSL 2.7.13 NAT 模式 + Docker Desktop 29.7.2）——`tools/voice/compose_voice_reachability.sh`（stdlib 探针绑 WSL 127.0.0.1:18010 + `aios/api:local` 容器探测）实际运行 PASS：容器 → host.docker.internal → Windows 宿主 → WSL2 localhost 转发 → WSL loopback 服务 = HTTP 200；两个实测发现固化进脚本——loopback 绑定同样被 localhostForwarding 转发、`wsl -e` 会话退出会杀同会话后台进程（须 `setsid nohup`，首版脚本实证踩坑）；⑦ **配置但不可达 = fail visibly**——providers 视图仍如实报 `local-*`（configured≠healthy，不静默换替身），请求 502 固定脱敏文案，有真实 connection-refused（127.0.0.1:1）路由级单测锁定。
- **复审修正（2026-09-10，supervisor review 3 defects，commit `6089eaa` 之上）**：① **bridge 服务面依赖补全**——`cosyvoice_openai_bridge.py` 顶层 import fastapi/pydantic 且 main() 调 `uvicorn.run`，而最小运行时清单注释却声称「bootstrap 显式安装 fastapi/uvicorn」（实际未装）——已修正：`fastapi==0.115.6` / `uvicorn==0.30.0`（官方固定 commit 同源 pin）随清单安装（18 包），pydantic 保持 fastapi 间接依赖不单独 pin，契约测试加锁防回归；② **证据脚本去机器特定路径**——`run_api_tests.ps1` 与其契约测试原硬编码 `D:\AI Learning OS\ai-learning-os\.venv\...`（用户机器特定）——已改为相对同级主检出 `..\..\ai-learning-os\.venv` 探测（标准 worktree 布局，无盘符假设；非该布局用 `-Python`/`AIOS_TEST_PYTHON` 显式指定），契约测试锁定全文件无盘符硬编码；③ **可达性脚本精确清理**——原 `pkill -f 'http.server $PORT'` 可误杀同参数无关进程——已改为每次运行唯一 PID 文件（`/tmp/aios-voice-probe-<token>.pid`）：探针 sh 先 `echo $$` 落 PID 再 `exec python3`（exec 保 PID），清理读回该 PID、经 `/proc/<pid>/cmdline` 核验确为「本脚本起的 http.server <PORT>」才 kill，最后删 PID 文件；实测证据：隔离测试 pidfile 内容与探针 python PID 一致、脚本运行中 6 次 sighting（pidfile→PID 932→cmdline `python3 -m http.server 18010 --bind 127.0.0.1`）、结束后探针进程/PID 文件/18010-18011 端口监听三重缺席。
- **复现性复审修正（2026-09-10，independent verification 1 defect，commit `0503213` 之上）**：主管在 Windows PowerShell 宿主直跑 canonical venv 发现 `test_bash_scripts_pass_bash_n` 3 项 FAILED——根因：`shutil.which("bash")` 在 PowerShell 默认 PATH 下解析到 `C:\WINDOWS\system32\bash.EXE`（WSL 启动器），其读不了 Windows 盘符路径（`No such file or directory`）；本机 Git Bash 开发环境 PATH 在前故未暴露。修正（host-aware，POSIX 行为不变）：探测所选 bash 的 `uname -r`（WSL 内核含 `microsoft`，实测 WSL2 `6.18.33.2-microsoft-standard-WSL2` vs Git Bash `3.6.10-710e5275.x86_64`）——判为 WSL 启动器时先经 `wsl.exe wslpath -u` 转换脚本路径（wsl.exe 不可用/失败退回确定性手工转换：盘符→`/mnt/<小写>`），Git Bash/MSYS/Cygwin/POSIX 直用原路径；新增 4 项注入式回归测试（内核串判别、uname 探测三分支、wslpath 优先采用、缺失/非零/异常输出三形态回退——不依赖宿主装 WSL）。**主管条件实测复现通过**：PowerShell 下前置 `C:\WINDOWS\system32` 使 which 选中 WSL 启动器，定向语音面 **92 passed / 1 skipped**（此前 164 passed / 3 FAILED 的同一命令形态）；真实 wslpath 转换分支生效（耗时 18s 可见真实 WSL 调用）。
- **验证状态（2026-09-10，本地口径，修正轮 + 两轮复审复跑）**：全量 API 测试经 `tools/voice/run_api_tests.ps1`（修正后无任何特殊环境变量、走相对同级主检出回退解析，Python 3.11.15 / pytest 9.1.1，cwd=仓库根，命令 `python -m pytest services/api/tests -q`，从 PowerShell 执行）→ **1740 passed / 31 skipped**（skip 为既有门控项；修正轮 +7、复现性修正 +4）；定向语音面 92 passed / 1 skipped（gated compose 真启动；含 WSL-bash 条件复现）；`ruff check`（services/api app+tests 与 tools/voice 两脚本）通过；`bash -n` 三个 shell 脚本通过；`py_compile` bridge/smoke 通过；`git diff --check` 干净；可达性脚本实际运行 PASS 且结束后探针进程/PID 文件/端口监听三重缺席（见⑥与复审修正③）。
- **M14-02 部署验收轮（2026-09-10，本机真实部署 + 冒烟全过，`production_ready=false` 不变）**：① **bootstrap 语法缺陷修复（运行期自保护）**——生产 bootstrap 全量下载模型后以 `line 169: syntax error near unexpected token ')'` 退出，取证定因：bash 按字节偏移增量解析，05:43 起跑的 bootstrap（66eb080 内容）在数小时模型下载期间被并行会话于 05:50 提交 `6c2f7aa` 就地改写脚本（+30 行），08:57 下载完成后 bash 在旧字节偏移续读新内容，落在探针 Python 代码段——两个版本各自 `bash -n` 均通过（构造性复现：老脚本前 168 行 + 新脚本偏移 9500 处拼接即逐字节复现原错误）；修复：bootstrap 启动即把自身原子快照（临时文件 + `mv -f` 改名，不触碰运行中副本 inode）进 gitignored `artifacts/voice/cosyvoice/bootstrap_cosyvoice_wsl.snapshot.sh`（本机证据，不入库） 并 exec 副本，仓库根经 `COSYVOICE_BOOTSTRAP_REPO_ROOT` 透传——运行期改写不再影响已启动进程；② **模型目录检测修正**——就位判定从「目录非空」改为关键载荷文件齐全（cosyvoice3.yaml/flow.pt/llm.pt/hift.pt；ModelScope 断点残留 `._____temp/`（本机证据，不入库） 会让空壳目录非空——本机实证），`MODEL_DIR` 载荷不完整时自动回落 ModelScope 缓存布局（`hub/models/<org>/<name>/snapshots/<id>/` 新版与 `models/<org>/<name>/` 旧版，`MODELSCOPE_CACHE` 可改址），`COSYVOICE_SKIP_DOWNLOAD=1` 下仍无模型则 fail-closed；③ **最小依赖清单按真实加载实证修正（11 包补入）**——静态导入闭包漏掉模型 YAML `!new:/!name:` 动态实例化（HyperPyYAML 经 `pydoc.locate`）链上的 Matcha-TTS 自身 PyPI 依赖（conformer/diffusers/lightning/hydra-core/matplotlib/rich/gdown/wget/librosa）与 dataset 模块导入（pyarrow/pyworld），AutoModel 真实加载逐项实证 `ModuleNotFoundError` 后按官方 pin 补入清单（此前的「零引用」排除结论被证伪，契约测试同步改锁）；④ **bridge 失败可观测性修复**——加载线程捕获异常后旧文案称「细节见上方栈」但从未打印（被捕获异常不自动输出栈），改为显式 `traceback.print_exc()`；⑤ **部署与冒烟实证**——模型 Fun-CosyVoice3-0.5B-2512（约 8.5GB）与 SenseVoiceSmall 落位 gitignored artifacts，`COSYVOICE_SKIP_DOWNLOAD=1` 复用重启：`127.0.0.1:8010` 与 `127.0.0.1:8011` /health 双 200（bridge 进程实际运行于快照副本、模型 GPU 常驻约 4.4GB），`smoke_local_voice.py` 全过——ASR 真实转写官方中文样例（`希望你以后能够做的比我还好呦`）+ TTS 返回 241964 字节 RIFF/WAV，证据 `.verify/m14-02-real-voice-deployment/evidence/`（本机证据，不入库；health/process/GPU/smoke 日志）；⑥ **环境实证（运维须知）**——WSL 直连外网不可达时 pip 走 CN 镜像（`PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple`）或 Windows 侧 sing-box 网关代理（NAT 网关 `http://<gw>:7892`，实测可用但间歇）；WSL systemd 会话层重启（2026-09-10 12:00 实证）会连带杀掉两个引擎进程，需按 README 命令重拉；首启 TTS 首次推理 ~16s（GPU 冷启）；前端 wetext 文本正则化小模型在首次合成时自动落 ModelScope 缓存（非 CosyVoice 主模型）；⑦ **收口轮实证（2026-09-10 closure + supervisor 复核）**——WSL 被外部停止后纯缓存恢复（`COSYVOICE_SKIP_DOWNLOAD=1`，零模型重下载，FunASR ~2min / bridge ~6min 双 /health 200，模型 GPU 常驻 4.4GB）；Windows 侧 `NO_PROXY=127.0.0.1,localhost` + `Tee-Object` 冒烟全过（ASR 136ms 真实转写 + TTS 2620ms 178604B RIFF/WAV）；主管独立复跑冒烟 PASS（TTS 241964B RIFF/WAV，11393ms 冷启）；API 容器经 `host.docker.internal` 直探双引擎 /health 200；隔离 compose 项目 `aios-m14-02-voice-e2e`（`AIOS_WEB_PORT=13000`）真实鉴权端到端：providers 200 双 local provider `fallback=false`、synthesize 200（local-cosyvoice，134444B RIFF/WAV）、transcribe 200（local-funasr，文本正确，139ms）——compose 容器内 API 调真实引擎的端到端自此**已验证**（此前「未做」边界撤销）；证据 `evidence/{smoke_windows_no_proxy_20260910,local_voice_smoke_supervisor_20260910,container_to_host_engine_health_20260910,closure/*}.log`。
- **边界（2026-09-10 M14-02 收口轮后更新；`production_ready=false` 不变）**：本机已完成真实部署与端到端冒烟（双引擎 /health 200 + ASR 真实转写 + TTS RIFF/WAV + compose 容器内 API 调真实引擎全链验证，单机口径），**不等于生产可用**——未接生产后端/生产 DB；并发容量与长稳未测（bridge 单 worker 串行推理）；无开机自启与 SLA（前台进程手动起停，WSL systemd 会话层重启即需重拉，2026-09-10 实证）；首次 TTS 推理冷启 ~11-16s 未优化；三引擎同卡显存排布（Qwen3-14B 与 TTS 共存）未验证；流式 ASR（Paraformer-zh-streaming/sherpa-onnx）与流式 TTS 未实现未宣称；wetext 前端 MB 级 FST 资源为首次加载惰性下载（`~/.cache/modelscope`，同机复用；离线冷机预置/打包未实现，属运维后续项）；部署验证仅在单机单卡（RTX 5070 Ti / WSL2 / Ubuntu 26.04 / uv 0.12.5）完成，跨机复现未验证。
- **合并收口（回填 2026-09-11）**：M14-01（`feadd75` + `6089eaa` + `0503213` + `66eb080` 四提交）连同 M14-02/03/04 修正链与 M14-06 R1–R2.1，已随 **aef48f6**「feat(ops): production resilience recovery」进入 main——aef48f6 为 merge commit（parents `984539e`（PR #71 merge）与 `d107b57`（M14-06 R2.1 后文档修正），本地 git 可验证），合计 37 files +8065/−182；其提交信息载明合并前独立本地验证（targeted startup-task 46 passed；全量 1906 passed / 32 skipped；ruff / py_compile / `git diff --check` / 只读 dry-run+status / 安全 diff 复审通过）与 GitHub Actions 外部基础设施/billing 形态失败（约 3 秒、无 step）。上方「本地实现，待审查」「待 PR/CI」等为实现时点状态，特此收口；实现细节与边界描述保留原文不改。「无开机自启」边界此后由 M14-06 登录自愈任务在单机口径解决（见 M14-06 条目生产验收）。

## 前一任务（M13-10 HarmonyOS AGC 签名 readiness preflight，PR #69 已合并）

**M13-10 HarmonyOS AGC 签名 readiness preflight（本地实现，PR #69 已合并）**（分支 `feature/m13-10-harmony-agc-signing-readiness`，基于 `main@4572551`（PR #67 merge commit，本地 git 可验证）；已随 **PR #69**「M13-10: Harmony AGC signing preflight」（https://github.com/swsgbl/ai-learning-os/pull/69）合并 main——feature commit `7342c519111893763d199c104aa3d22c403389d7`（chore: add harmony signing preflight，7 files +889、零删除），PR CI run `34296903848` 四项 job（API/Android/Docker/Web）全部 success（Web 1m25s、Docker 2m28s、API 3m49s、Android 3m36s）；merge commit `bc41d6cf083191958ca9710ae5b71ba31e056aa5`（本地 git 可验证：parents 为 PR #68 merge commit `2fded00` 与 feature commit `7342c519`，merge 与 feature 的差异仅为 PR #68 的四份 M13-09 状态回填文档），merge 后 main CI run `34297190550` 四项 job 全部 success（Web 1m26s、Docker 2m36s、API 3m45s、Android 3m25s）；远端功能分支已删除；把 AGC 签名 readiness 的非 Harmony 工程面固化为 fail-closed preflight——仅工具/测试/防护，`apps/harmony/**` 零改动，不新增任何业务能力）：

- **目标与实现**：改动 7 files +889（`.verify/` 原始证据不入库）。① `tools/harmony_release/preflight.py`（新增，标准库实现，300 行）：签名前置 fail-closed 门禁 CLI——校验 `apps/harmony/build-profile.json5` `signingConfigs` 仍为空数组并把 unsigned 边界写进结果；仓库内扫描 `.p12/.p7b/.cer/.csr/.jks`（排除 .git/.verify/build/node_modules 等），存在即失败并报告扩展名+相对路径（只看文件名，绝不读取内容）；仅检查 `AIOS_HARMONY_CERT_PATH` / `AIOS_HARMONY_PROFILE_PATH` / `AIOS_HARMONY_KEYSTORE_PATH` 三个约定变量名的存在性，存在时校验路径存在、常规文件、扩展名分别为 `.cer/.p7b/.p12`、resolved 路径在仓库外，任何违规失败；**绝不打印环境变量值/路径值/文件内容**；`--hap` 只记录存在/字节数/SHA256/文件名是否含 unsigned，不推断已签名；`--strict` 把 warning 升级为 failure；缺材料不是 warning 而是明确的 `blocked_by_external_materials` 状态；输出 deterministic JSON（排序键、无时间戳、无绝对路径）。② `tools/harmony_release/json5lite.py`（新增，85 行）：preflight 的最小 JSON5 兼容加载器（纯 JSON 优先，失败退注释/尾逗号剥离重试、字符串感知；不支持非引号键；不可解析返回 None 由调用方 fail-closed）。③ `tests/harmony_release/test_preflight.py`（新增，405 行）：35 项针对性测试，全部临时目录+占位字节（`placeholder-not-a-real-certificate`），不生成真实证书。④ `.gitignore`（+9）：签名材料扩展名防护 `*.p12` `*.p7b` `*.cer` `*.csr` `*.jks`（仓库内本无此类 tracked 文件，纯防御未来误提交）。⑤ 证据 README（唯一入库文档证据）。`apps/harmony/**` 零改动；未引入任何真实签名材料；未输出任何 token/key/password/secret；未访问 AGC。
- **验证状态（2026-09-09，本地口径）**：① 本地测试：canonical venv `python -m pytest tests/harmony_release -q` → **35 passed**；全量 `pytest tests/android_smoke -q` → **295 passed / 1 skipped**（与 M13-09 基线一致）；`python -m compileall tools/harmony_release` 通过；真实仓库冒烟 preflight → `status=blocked_by_external_materials`、`repo_materials.count=0`、`build_profile.unsigned_boundary=true`、exit 0；`git diff --check` 干净。② hmharness 上游验证轮（基线 `origin/main@4572551`）：release 构建 `hvigorw.bat assembleHap --mode module -p product=default -p buildMode=release --no-daemon` exit 0 / BUILD SUCCESSFUL（6s347ms），仅 2 WARN、0 ERROR（release 混淆开关提示 + `No signingConfig found for product default`），`signingConfigs: []` 原样，未签名 HAP 198569 bytes、SHA256 `21CF87CA17BF2FBEAED9591BDE619B7627303DA0DDDF08216F0B65832C476D3B`，AGC 材料结论 `blocked_by_external_materials`。③ hmharness 复检（基于 feature commit `7342c519111893763d199c104aa3d22c403389d7`，clean/release 两次构建均完成于 PR #69 合并之前；时点 worktree 相对远程跟踪分支 ahead 1 / behind 2）：clean 与 release 构建均成功，0 ERROR、2 条预期 WARN（与上游验证轮一致）；未签名 HAP **198569 bytes、SHA256 `D67FDA0B46018B30CD5F28A6D64BB320D592CE90246053E5102ABABF777490FD`**（zip 重建产物，与②留存产物同字节数、不同哈希——符合 HAP 同源重建哈希可能不同的已知边界）；两次 preflight 调用均 exit 0 且 `blocked_by_external_materials`；tracked 文件未变。原始证据 gitignored `.verify/m13-10-harmony-agc-signing-readiness/`（本机证据，不入库），入库证据 `docs/evidence/m13-10-harmony-agc-signing-readiness/README.md`（唯一入库文件）。
- **边界（未做事项，勿视为已完成）**：AGC 发布材料仍缺位——仓库与本机均无发布证书/Profile/密钥库（本机仅 DevEco 本地调试身份），preflight 在真实仓库的结论仍是 `blocked_by_external_materials`；**不声称已签名/可发布**——release 构建成功仅证明 `buildMode=release` 可执行，产物仍为 `entry-default-unsigned.hap`，不存在任何已签名 HAP；preflight 通过 ≠ 签名配置正确（材料与 bundleName `com.ailearningos.app` 的匹配、signingConfigs 接入方式属 hmharness 后续切片，均未验证）；未做真机验证与任何运行时验证（release 产物未在任何设备安装）；未启用/验证混淆；CI 无 HarmonyOS job，PR CI run `34296903848` 与 merge 后 main CI run `34297190550` 四项 job 全部 success 均不扩大为 HarmonyOS 远端验证（`tests/harmony_release` 未纳入 CI，与 `tests/android_smoke` 同为本地/canonical venv 口径）；已随 PR #69 合并（远端功能分支已删除）；未打 tag、未部署；`production_ready=false` 不变。

## 前一任务（M13-09 HarmonyOS 生产加固，PR #67 已合并）

**M13-09 HarmonyOS 生产加固（本地实现 + 本地模拟器验收，PR #67 已合并）**（分支 `feature/m13-09-harmony-production-hardening`，基于 `main@de5f41a`（M13-08 状态回填提交，本地 git 可验证）；交付前生产加固——不新增任何业务能力：显式 targetSdkVersion、消灭 `[object Object]` 错误文案、非 2xx 响应体不透出、SettingsStore may-throw 告警消除与通知失败包含；已随 **PR #67**「feat(harmony): harden production readiness」合并 main——PR head `998f701a6ccf8e4d2293807c892644266b8965b5`（tree `18bebe450952b9cf8598a260b7a31b4dcfb36abf`，本地 git 可验证），PR CI run `34293394598` 四项 job（API/Android/Docker/Web）全部 success；merge commit `4572551f8ce88b150c5cb9bf6a2d910af2ab18d6`（本地 git 可验证：parents 为 PR #66 merge commit `7f250e1` 与 PR head `998f701`，merge tree 与 PR head tree 同为 `18bebe4`），merge 后 main CI run `34293722342` 四项 job 全部 success（Web 1m15s、Docker 2m27s、API 3m49s、Android 3m26s）；远端功能分支 `feature/m13-09-harmony-production-hardening` 已删除）：

- **目标与实现**：生产改动 4 文件 +62/−45（不含文档）。① `apps/harmony/build-profile.json5`：default product 显式 `"targetSdkVersion": "6.1.1(24)"`（与 compatibleSdkVersion 一致），消除基线告警 Missing targetSdkVersion；未添加任何 signingConfig/签名材料/密钥（`signingConfigs` 仍为空数组）。② 新增 `ets/ErrorText.ets`（纯函数、无状态、无 IO）：`safeErrorText` 白名单提取 `code`（number）/`message`（string）、200 字符有界截断、裸对象/空串/`[object Object]` 落固定中文兜底「未知错误」、绝不 `JSON.stringify` 整个异常对象（不泄露 URL/令牌/响应体）、自身绝不抛出。③ `ets/AiosApi.ets`：删除旧 `errToString`（`${e}` 裸对象产生 `[object Object]` 的根因），网络层/JSON 解析失败文案经 `safeErrorText` 收敛；非 2xx 响应体不再透出 UI——5xx 固定「服务内部错误 (HTTP 5xx)…」（响应体可能含栈/内部路径）、400 固定「请求被服务拒绝 (HTTP 400)…」（阻断 FastAPI detail 回显注入探针）、其余仅「请求失败 (HTTP <status>)」；只读 GET、零重试、零持久化、零凭据边界不变。④ `ets/components/SettingsStore.ets`：去掉返回 Promise 的 openPrefs 间接层（可抛调用词法地进入调用方 try/catch，消除 may-throw 静态告警）、保存失败文案经 safeErrorText 收敛、`emitter.emit` 单独 try/catch（通知失败不影响已成功的持久化结果）；preferences 名称/键、默认值、UrlPolicy 校验、事件语义（put+flush 全成功才 emit）全部不变。权限基线不变：`module.json5` 仍仅 `ohos.permission.INTERNET`（集成方独立 diff 审计复核：无签名配置/材料、无 token/key/password、无响应体透出、无 `[object Object]` 输出路径）。
- **验证状态（2026-09-09，本地口径）**：① 契约与回归：`python tools/harmony_mock/test_contract.py` **54/54 passed**；全量 `pytest tests/android_smoke` **295 passed / 1 skipped**（与基线一致，本切片零 mock fixture/测试改动）；`git diff --check` 干净。② 构建（hmharness）：`DEVECO_SDK_HOME=C:\DevEco-Studio\sdk` 下 `hvigorw.bat clean --no-daemon` 与 `assembleHap --no-daemon` 均 exit 0 / BUILD SUCCESSFUL；**最终警告清单仅 1 项** `No signingConfig found for product default`（诚实未签名边界；基线 3→1：Missing targetSdkVersion 与 SettingsStore may-throw 均已消除）；产物 `entry-default-unsigned.hap` **422721 bytes、SHA256 `D382D5969EF79513220E2741196EEEAAF920260268F4ED9E12CC9A311979B919`**（运行时验收后未重建、独立复检一致）。③ 运行时冒烟（集成方，`hdc -t 127.0.0.1:5557` 全新卸载重装该 HAP，App PID **25301** 全程稳定）：默认地址 `http://127.0.0.1:8000` 首启错误文案 `网络请求失败: 2300007 Failed to connect to the server`（M13-05 同场景 `[object Object]` 已消灭）；真实 Settings UI 保存 `http://192.168.8.3:8766/` 后**不重启 App** 学习 Tab 订阅者刷新（服务地址更新 + 三篇确定性论文渲染）；停 mock（8766 listeners=0 实证）点「刷新」→ 错误态 `网络请求失败: 2300028 Operation timeout`（中文可读、无 `[object Object]`）、旧论文清空、仅错误文案+重试、不崩溃；重启 mock 点「重试」→ 三篇完整恢复；收尾 mock 全停、8766 监听数 0、无 harmony_mock 残留进程。原始证据 gitignored `.verify/m13-09-harmony-production-hardening/`（本机证据，不入库），入库证据 `docs/evidence/m13-09-harmony-production-hardening/README.md`（唯一入库文件）。
- **边界（未做事项，勿视为已完成）**：本地模拟器 + mock only；未验 HarmonyOS 真机、真实 provider、生产后端/生产 DB、任何写链路；未使用 AGC key/签名配置，未签名 HAP（唯一保留告警）直装仅为本地验收形态（不声称已签名/可发布）；CI 无 HarmonyOS job，本地验收不构成远端 CI 验证；已随 PR #67 合并（PR CI run `34293394598` 与 merge 后 main CI run `34293722342` 四项 job 全部 success，CI 结果不扩大本地验收范围）；未打 tag、未部署；剩余生产阻塞：AGC 签名与发布流程、真机验证、真实 provider 冒烟、生产后端/生产 DB 接入、HarmonyOS CI 缺位；`production_ready=false` 不变。

## 前一任务（M13-08 HarmonyOS 考试会话只读快照，PR #65 已合并）

**M13-08 HarmonyOS 考试会话只读快照（本地实现 + 本地模拟器验收，PR #65 已合并）**（分支 `feature/m13-08-harmony-exam-readonly`，基于 PR #63 merge commit `6c72c75dc3f09e9aeb29f683554f00410102075d` 之上的本地 M13-07 状态回填提交 `be97a72`（本地 git 可验证）；已随 **PR #65** 合并 main——PR head `9e1e64fe0c3bd89dbd3fc03f85a221d0a48fa9b9`，PR CI run `34284891184` 四项 job（API/Android/Docker/Web）全部 success；merge commit `31b626926450618468dbe5c10064b6a6eb6f4506`，merge 后 main CI run `34285331863` 四项 job 全部 success；远端功能分支已删除；本地两个提交 `47ad110`（mock 契约/测试先行）与 `0d295fe`（生产 UI/API/docs）的远端等价提交为 `c0806267854fcddfc5a6084bae0342cb461b4a75` 与 `9e1e64fe0c3bd89dbd3fc03f85a221d0a48fa9b9`，commit SHA 不同、tree 逐字节一致（`da7dc8af2743a3beebd9fd64d8ba12aa64fa0b8a` 与 `d777ff02e206b3b1e359cfed43c99d12a7227190`，本地 git 可验证）；把考试只读能力接入 HarmonyOS——HarmonyOS 各业务域只读接入（评估项「考试」）的第一切片，仅 `GET /api/v1/exams/{exam_id}` 一个只读**动态路径**端点，其余 exam 端点（POST 建考/PUT 作答/POST 提交/GET submission/report）一律 404；无作答/提交/倒计时、无正确答案/解析展示、无麦克风/存储、无凭据、无任何写路径，不构成任何考试作答能力）：

- **目标与实现**：`AiosApi.ets` 新增第 10 个只读端点——首个动态路径 `GET /api/v1/exams/{exam_id}`（`EXAM_PATH_PREFIX` + 校验编码拼接，刻意不进固定路径枚举）与 `ExamSessionData`/`PublicQuestionOut`/`QuestionOptionOut` DTO（snake_case 与 mock `EXAM_SESSION` 及 Android `ExamDtos.kt` 精确对齐）、导出 `getExamSession`——examId 先白名单校验（trim、非空、≤128 字符、拒绝 C0/DEL/C1 控制字符、拒绝 `/ ? #`、仅 `[A-Za-z0-9._:-]`，不合法直接返回失败**不发起网络请求**），再 `encodeURIComponent` 编码拼入路径，仍硬编码仅 GET、单次请求、无重试、无写入、无凭据处理；`StudyPane.ets` 论文区（M13-05）**行为保持不变**，新增完全独立的考试只读区：独立状态机 `ExamSessionStatus` IDLE/LOADING/SUCCESS/ERROR（与论文区 `ListStatus` 无耦合）、独立 `examRequestGeneration` 代次守卫 + `disposed` 守卫、每次「查询/重试」恰好一次请求（无自动重试循环）、成功先做契约形状校验（标量类型/questions 逐题逐选项/answers 逐值，不合格一律 fail closed）、成功视图渲染公共元数据与全部公共题目/选项、`answers` 仅作「学员已保存作答」展示并**明确标注非正确答案**（未作答如实显示）、不渲染正确答案/解析、无作答控件/提交按钮/倒计时（server_remaining_seconds 为静态只读快照）；URL 变更（`aios://settings/url_changed`）时论文区照旧自动刷新、考试区**立即失效**（代次 +1 并清空数据/状态/错误）并展示中文「地址已变更需重新查询」提示、不自动重查；布局调整为整页单个纵向 Scroll（论文区在上、考试区在下）。共享契约/mock/测试切片已由本地提交 `47ad110` 先行入库（`EXAM_SESSION` 确定性 fixture、GET-only 路由、契约测试 42→54、Android 回归扩展）。本切片生产改动面 2 files +699/−80（`AiosApi.ets` +128/−8、`StudyPane.ets` +571/−72，不含文档）。
- **验证状态（2026-09-09，本地口径）**：① 本地测试：`python tools/harmony_mock/test_contract.py` **54/54 passed**（exit 0，含 11 项 fail-closed 负例）；全量 `pytest tests/android_smoke` **295 passed / 1 skipped**（skip 为既有 Windows symlink 特权测试）。② clean 构建：`hvigorw.bat clean --no-daemon`（exit 0）与 `hvigorw.bat assembleHap --no-daemon`（exit 0 / BUILD SUCCESSFUL）；产物 `entry-default-unsigned.hap` 418261 bytes、SHA256 `E8E8E4B1C9D9DC85D8212386ACD4F2DF17373FCE47AD0B7FC702BB6047AB6A3A`（本地 stat/sha256 双工具复核）；已知非阻塞警告同基线仅三项（无显式 `targetSdkVersion`、`SettingsStore.ets:56` may-throw、未签名）。③ 模拟器验收（`127.0.0.1:5557`，App PID 27738 全程稳定）：真实 Settings UI 精确保存 `http://192.168.8.3:8766/` 后不重启 App，论文区三篇论文照旧渲染（论文行为保持）；考试区缺省 `exam-m13-08-001` 点「查询」成功视图显示 exam-m13-08-001 / paper-001 /「Attention Is All You Need」/ mode=exam / status=active / server_remaining_seconds=900 / next_sequence=2，两道 mcq 全部 8 个选项渲染，q1 已保存作答 A 明确标注「学员已保存，非正确答案」、q2 如实显示未作答；停 mock（8766 listeners=0）后点「重试」如实进入网络错误态且考试数据清空，重启 mock 后「重试」完整恢复；Settings 改存 `http://192.168.8.3:8767/` 后已加载考试会话**立即失效**（旧数据清除、回 IDLE）并展示中文重查提示、不自动重查，改回 `http://192.168.8.3:8766/` 后论文区自动恢复三篇而考试区保持 IDLE（语义正确）；收尾 mock 全停、8766 监听数 0。④ `git diff --check` 干净。原始证据 gitignored `.verify/m13-08-harmony-exam-readonly/`（本机证据，不入库），入库证据 `docs/evidence/m13-08-harmony-exam-readonly/README.md`（唯一入库文件）。
- **边界（未做事项，勿视为已完成）**：本地模拟器 + mock only；未验 HarmonyOS 真机、真实考试会话、生产后端/生产 DB、任何写路径；**不含作答/提交/倒计时/正确答案/解析——不构成任何考试作答能力**；未使用 AGC key/签名配置，未签名 HAP 直装仅为本地验收形态（不声称已签名/可发布）；CI 无 HarmonyOS job，本地验收不构成远端 CI 验证；已随 PR #65 合并（PR CI run `34284891184` 与 merge 后 main CI run `34285331863` 四项 job 全部 success，CI 结果不扩大本地验收范围）；未打 tag、未部署；`production_ready=false` 不变。

**M13-07 HarmonyOS Voice providers 只读面板（本地实现 + 本地模拟器验收，PR #63 已合并）**（分支 `feature/m13-07-harmony-voice-providers`，基于 `origin/main@5ef95b29872bf5e50d839ef480f98093f8c195ec`（PR #62 merge commit，本地 git 可验证）；已随 **PR #63** 合并 main——merged_at `2026-09-08T16:45:25Z`，PR head `d201b062f86a2179fa5d8421053e4ece478971a7`、merge commit `6c72c75dc3f09e9aeb29f683554f00410102075d`（本地 git 可验证：parents 为 base `5ef95b2` 与 PR head `d201b06`；本地 worktree 提交 `4bdab4c42393b10c19df1c3bec358324d1533aa4` 与 PR head 的 tree 逐字节一致（均为 `392e04d2c23450ddf4f8ba31c0c2c239e2a5e043`），commit SHA 不同），PR CI run `34252437713` 与 merge 后 main CI run `34253004195` 四项 job（API/Android/Docker/Web）全部 success；把 M13-01 语音 Tab 静态只读占位升级为 providers 只读面板——HarmonyOS 各业务域只读接入（评估项「语音」）的第一切片，仅 `GET /api/v1/voice/providers` 一个只读端点，其余 voice 端点（token/sessions/transcribe/synthesize/trace，含 GET 形式）对 Harmony 一律 404；无麦克风访问、无 ASR/TTS 执行、无语音会话、无任何写路径，不构成任何真实语音能力）：

- **目标与实现**：`AiosApi.ets` 新增第 9 个只读端点 `GET /api/v1/voice/providers` 与 `VoiceProviderViewOut`/`VoiceProvidersData` DTO（snake_case 与 Android `VoiceProvidersResponse` 精确对齐，仍硬编码仅 GET）、导出 `getVoiceProviders`；`VoicePane.ets` 升级为 LOADING/SUCCESS/ERROR 状态机（ERROR 展示原始错误并带「重试」；成功视图渲染 voice_mode、ASR/TTS 卡片——`fallback=true` 展示「已回退」、`requested` 仅非 null 时展示——与隐私开关事实标签；响应字段类型校验任一不符即如实报错），订阅既有 `aios://settings/url_changed` 事件（稳定回调、先 off 再 on、带回调 `emitter.off` 精确退订、以 `loadBaseUrl` 重读持久化为权威来源），含 `disposed` 守卫与请求代际守卫；共享契约 `tools/android_smoke/mock_contract.py` 新增 `VOICE_PROVIDERS` 确定性快照（hybrid/fake/tone+回退/privacy False-True）与 GET 200 / 写方法 404 语义；`tools/harmony_mock/server.py` 暴露该端点；`tools/harmony_mock/test_contract.py` 契约测试 30→42 项；Android 冒烟单测 +4 项。改动面 7 files +525/−31（2 Harmony 生产 + 2 mock 工具 + 3 测试，不含文档）。
- **验证状态（2026-09-09，本地口径）**：① 本地测试：`python tools/harmony_mock/test_contract.py` **42/42 passed**（9 正例 + 33 负例，全 fail-closed）；`pytest tests/android_smoke/test_mock_contract.py tests/android_smoke/test_server.py` **32 passed**。② clean 构建：`hvigorw.bat clean --no-daemon` 与 `assembleHap --no-daemon` 均 BUILD SUCCESSFUL；初始产物 347823 bytes、SHA256 `1BF9B0BC1DED9B855F083AA66EB2228B15BFCBF0ED874B6204F7EEBF66F6AF45`（Stage A/B/C 验收对象）；构建后残留的同作用域重复 `const d` 声明删除后，hmharness 与 Codex 双重独立重跑 `assembleHap` 均 exit 0 / 0 compiler errors，最终产物 **348946 bytes、SHA256 `970241F92ECE4736D90D8A7ACE9025FD9D2548FA7991911172353DB54CC5C283`**（字节数与哈希均经独立复核一致）；已知非阻塞警告同基线。③ 模拟器验收（`127.0.0.1:5557`）：Stage A 全新安装首启（App PID 19960）默认地址 `http://127.0.0.1:8000` 真实网络错误态、无 provider 渲染；Stage B 真实 Settings UI（污染输入以 `KEYCODE_DEL=2055` 清除）保存精确 `http://192.168.8.3:8766/` 后**不重启 App（PID 19960）**，语音 Tab 显示 voice_mode=hybrid、ASR Provider fake、TTS「已回退」+ Provider tone + Requested cloud-openai-tts、privacy_store_audio=关、privacy_send_context_to_cloud=开（采信 `stage-b-voice-positive2.json/.png`）（本机证据，不入库）；Stage C 停 mock（8766 listeners=0）后「刷新」约 33 秒转错误态（`网络请求失败: [object Object]`+「重试」），重启 mock 后「重试」完整面板恢复，收尾 listeners=0；④ 最终产物复验：348946 bytes HAP 重装（App PID 8444）同一 UI 路径正向渲染逐项一致（`rebuild-url.json`（工具产物，不入库）/`rebuild-positive.json/.png`）。原始证据 gitignored `.verify/m13-07-harmony-voice-providers/`（本机证据，不入库），入库证据 `docs/evidence/m13-07-harmony-voice-providers/README.md`（唯一入库文件）。
- **边界（未做事项，勿视为已完成）**：本地模拟器 + mock only；未验 HarmonyOS 真机、真实 provider、生产后端/生产 DB、任何写路径；**不含麦克风访问、ASR/TTS 执行、语音会话——不构成任何真实语音能力**；停服约 33 秒错误时延与 `[object Object]` 错误文案为非阻塞 UX 加固跟进项（不计为已通过的 UX 质量项）；未使用 AGC key/签名配置，未签名 HAP 直装仅为本地验收形态；CI 无 HarmonyOS job，本地验收不构成远端 CI 验证；已随 PR #63 合并（PR CI run `34252437713` 与 merge 后 main CI run `34253004195` 四项 job 全部 success，CI 结果不扩大本地验收范围）；未打 tag、未部署；`production_ready=false` 不变。

**M13-06 HarmonyOS Search providers 只读列表（本地实现 + 本地模拟器验收，PR #61 已合并）**（分支 `feature/m13-06-harmony-search-providers`，基于 `origin/main@34d30ec4d9afee15dda037713ab9867f3e33d1f8`（PR #60 merge commit，本地 git 可验证）；已随 **PR #61**「feat(harmony): add search providers panel」合并——PR head `902fbdab0764e24891af88363327db8899bfb2b2`，PR CI run `34218137511` 四项 job（API/Android/Docker/Web）全部 success；merge commit `8d4445a4ca5dd4f0ecc5cadca989f853a914516f`（2026-09-08T14:29:11Z，本地 git 可验证），merge 后 main CI run `34238561233` 四项全部 success（API 3m49s、Android 3m22s、Docker 2m33s、Web 1m21s）；把 M13-01 搜索 Tab 静态只读占位升级为 providers 只读列表——HarmonyOS 各业务域只读接入（评估项「搜索」）的第一切片，仅 `GET /api/v1/search/providers` 一个只读端点，M12-04 其余 search 端点（plan/queries/queries/{id}）对 Harmony 一律 404）：

- **目标与实现**：`AiosApi.ets` 新增第 8 个只读端点 `GET /api/v1/search/providers` 与 `SearchProviderOut`/`SearchProvidersData` DTO（`unavailable_reason: string | null` 对齐共享契约，仍硬编码仅 GET）、导出 `getSearchProviders`；`SearchPane.ets` 升级为 LOADING/EMPTY/SUCCESS/ERROR 单一状态机（ERROR 展示原始错误并带「重试」、SUCCESS 渲染 provider 名称/kind/启用态并带「刷新」，`unavailable_reason` 仅非 null 时展示、`enabled=false` 且原因为空时「未启用」兜底），订阅既有 `aios://settings/url_changed` 事件（稳定回调、先 off 再 on、带回调 `emitter.off` 精确退订、以 `loadBaseUrl` 重读持久化为权威来源），含 `disposed` 守卫与请求代际守卫；`Index.ets` 仅注释更新；`tools/harmony_mock/server.py` 暴露该端点并收紧 fail-closed（允许清单 GET 端点拒绝一切查询串，audit 整串须精确 `?limit=100`）；`tools/harmony_mock/test_contract.py` 契约测试 20→30 项；`.gitignore` 新增 `/.hvigor/`。改动面 6 files +400/−33（3 Harmony 生产 + 2 mock 工具 + 1 `.gitignore`，不含文档）。
- **验证状态（2026-09-08，本地口径）**：① 本地测试：`python tools/harmony_mock/test_contract.py --host 127.0.0.1 --port 18765` **30/30 passed**（exit 0；8 正例 + 22 负例，全 fail-closed）；Android 冒烟 Python 单测 **287 passed / 1 skipped**。② clean 构建：`apps/harmony` 所在 PowerShell 进程内 `DEVECO_SDK_HOME=C:\DevEco-Studio\sdk`，`hvigorw.bat clean --no-daemon` 与 `assembleHap --no-daemon` 均 BUILD SUCCESSFUL；HAP `entry-default-unsigned.hap` 298153 bytes、SHA256 `7D31E3F43F4A2547F2299184D64AA14ADC8735758963F362B1DA46643BF23297`；已知非阻塞警告同基线（无显式 `targetSdkVersion`、`SettingsStore` may-throw 静态提示、未签名/无 signingConfig）。③ 模拟器验收（`127.0.0.1:5557`）：Stage A 默认地址 `http://127.0.0.1:8000` 下真实网络错误态 +「重试」、无任何 provider 渲染；Stage B 真实 Settings UI 保存 `http://192.168.8.3:8766/` 后**不重启 App**，搜索 Tab 显示 `local-corpus`（enabled）与 `cloud-web`（disabled，如实展示 mock 固定 `unavailable_reason`）；Stage C 停止 mock 后「刷新」转错误态、两个 provider 消失，重启 mock 后「重试」两 provider 恢复；全流程 App PID 保持 28168 不变，收尾 8766 端口监听数 0。原始证据 gitignored `.verify/m13-06-harmony-search-providers/`（本机证据，不入库），入库证据 `docs/evidence/m13-06-harmony-search-providers/README.md`（唯一入库文件）。
- **边界（未做事项，勿视为已完成）**：本地模拟器 + mock only；未验 HarmonyOS 真机、真实 provider、生产后端/生产 DB、任何写路径；CI 无 HarmonyOS job，本地 HarmonyOS 验收不构成远端 CI 验证；已随 PR #61 合并（merge commit `8d4445a4ca5dd4f0ecc5cadca989f853a914516f`，PR CI run `34218137511` 与 merge 后 main CI run `34238561233` 四项 job 全部 success——CI 无 HarmonyOS job，不构成 HarmonyOS 远端验证）；未打 tag、未部署；`production_ready=false` 不变。

**M13-05 HarmonyOS Study 论文只读列表（本地实现 + 本地模拟器验收，PR #60 已合并）**（分支 `feature/m13-05-harmony-study-papers`，基于 `origin/main@7f344bf8251deb88c7ff917ddf8d9d2f2575c3ce`（PR #59 merge commit，本地 git 可验证）；已随 **PR #60** 合并——merge commit `34d30ec4d9afee15dda037713ab9867f3e33d1f8`（本地 git 可验证，即 M13-06 分支的 base），merge 后 main CI 四项 job（API/Android/Docker/Web）全绿；把 M13-01 学习 Tab 静态只读占位升级为论文只读列表——HarmonyOS 各业务域只读接入（原评估项「学习」）的第一切片）：

- **目标与实现**：`AiosApi.ets` 新增第 7 个只读端点 `GET /api/v1/papers` 与 `PaperOut` DTO（可空字段对齐共享契约，仍硬编码仅 GET）；`StudyPane.ets` 升级为单一列表状态机 LOADING/EMPTY/SUCCESS/ERROR（EMPTY=HTTP 成功零条；ERROR 展示原始错误并带「重试」；SUCCESS 渲染存在字段带「刷新」，空可选字段省略渲染、存在时完整渲染，hmharness 稳定性修复后含元数据 Flex(Wrap) 换行、`disposed` 守卫与请求代际守卫），`aboutToAppear` 一次初始加载，订阅 SettingsStore 既有 `aios://settings/url_changed` 事件（稳定回调、先 off 再 on、带回调 `emitter.off` 精确退订、以 `loadBaseUrl` 重读持久化为权威来源）；`Index.ets` 仅注释更新；共享契约 `tools/android_smoke/mock_contract.py` 新增确定性 3 篇论文 fixture（paper-003 `origin_url: null`）与 GET 200 / POST 404 语义，`tools/harmony_mock/server.py` 暴露该端点。改动面 7 files +449/−41（3 Harmony 生产 + 2 mock 工具 + 2 测试，不含文档）。
- **验证状态（2026-09-08，本地口径）**：① 本地测试：`python tools/harmony_mock/test_contract.py` **20/20 passed**（含 papers 正例与 POST 404 负例）；`pytest tests/android_smoke/test_mock_contract.py tests/android_smoke/test_server.py` **28 passed**。② clean 构建：`hvigorw.bat clean --no-daemon` 与 `assembleHap --no-daemon` 均 exit 0 / BUILD SUCCESSFUL；HAP 初始 Stage 3 构建为 240231 bytes、SHA256 `E4255F488C06FAB755F0CA844F407E077533332485737E7EDE1D9DD50FD36B3A`；hmharness 稳定性修复后最终复验构建（全局 hvigorw.bat clean + assembleHap 均 BUILD SUCCESSFUL）为 255674 bytes、SHA256 `3E3CF7CBB3160F15FE8A78240F24F4D1036AC6771E90C42E962DC532CB958E0D`；已知非阻塞警告两次构建均同 M13-01/02/03 基线（无显式 `targetSdkVersion`、无签名配置、`SettingsStore` may-throw 静态提示）。③ 模拟器验收（`127.0.0.1:5557`）：3A 默认地址 `http://127.0.0.1:8000` 学习 Tab 真实网络错误态（无论文标题）；3B 真实 Settings UI 保存 `http://192.168.8.3:8766/` 后**不重启 App**，学习 Tab 刷新为三篇确定性论文（学科/难度/时长/标签全渲染；paper-001/002 显示 arxiv 原文链接，paper-003 `origin_url: null` 不渲染）；3C 停 mock（端口释放实证）后点「刷新」转错误态、重启 mock 后点「重试」恢复三篇；收尾 mock 全停、8766 端口释放实证。UI 自动化输入备注：坐标 `inputText` 追加畸形文本不可用，最终成功方法为系统文本菜单清除/全选/剪切后聚焦 `uitest uiInput text` 整段输入并核对。④ 最终 supervisor 复验（hmharness 稳定性修复后）：fresh install（App PID 15016）全流程重验通过——默认 URL 真实错误/重试、真实 Settings UI 保存、不重启 App 渲染全部 3 篇、停 mock 后「刷新」错误/重试且论文消失、重启 mock 后「重试」3 篇全部恢复；证据 `final-*` 系列（`final-positive.json/.jpeg` 为弃用中间态，`final-positive2.json`（工具产物，不入库） 为采信正向证明）。原始证据 gitignored `.verify/m13-05-harmony-study-papers/`（本机证据，不入库），入库证据 `docs/evidence/m13-05-harmony-study-papers/README.md`（唯一入库文件）。
- **边界（未做事项，勿视为已完成）**：本地模拟器 + mock only；未验 HarmonyOS 真机、真实 provider、生产后端/生产 DB、任何写路径；空态（EMPTY）与滚动行为未做 UI 覆盖（mock 恒返 3 篇，空态仅代码存在）；mock 逐请求日志刻意关闭（日志仅启动监听单行）；错误文案 `网络请求失败: [object Object]` 为 UX 跟进项；未签名 HAP 直装仅为本地验收形态；已随 PR #60 合并（merge commit `34d30ec4d9afee15dda037713ab9867f3e33d1f8`，merge 后 main CI 四项 job 全绿；CI 无 HarmonyOS job，本地 HarmonyOS 验收不构成远端 CI 验证）；未打 tag、未部署；`production_ready=false` 不变。

## 前一任务（M13-04 Android USB 物理设备冒烟 harness，PR #58 已合并）

**M13-04 Android USB 物理设备冒烟（本地实现 + 模拟器/真机验收，PR #58 已合并）**（分支 `feature/m13-04-android-physical-smoke`，基于 `origin/main@0b125319f8b2ef4f05428d75925e8293c3e8d4a6`，分支内先合并 `origin/main@529b4d4`（M13-03 记录完整保留）；把 M12-06 冒烟 harness 扩展到 USB 物理设备，mock 仍只绑定宿主机 `127.0.0.1`、不暴露 LAN；经历两轮评审修正——屏幕相对滚动、finalize 韧性、真机 dump 与 ANR 匹配加固）：

- **目标与实现**：`--device-type emulator|physical`（默认 emulator，行为与 M12-06 完全一致）；physical 模式在 App 启动前 `adb reverse --no-rebind tcp:<port> tcp:<port>`（设备回环→宿主回环），首次启动后经真实 Settings UI 把 base URL 配成 `http://127.0.0.1:<port>/`（点输入框→MOVE_END+DEL×64 清空→输入→保存→等「已保存」提示与「当前生效」→回首页等 /health「正常」），收尾无论成败在 finally 中 `adb reverse --remove`（失败如实记 stage）。滚动坐标按 `adb shell wm size` 实测尺寸（Override 优先）+ 百分比换算（x=50%、75%→25%、400ms；1080x2400 模拟器上逐值等价旧硬编码坐标，720x1600 真机全程落屏内）；搜索流程在执行搜索（occurrence=1 保留）后先经 `dumpsys input_method` 按需收起 IME、再滚动结果卡进视口，然后才等「搜索结果概要」/「#9001」，回查与治理共用同一相对滚动。`_finalize` 对 dump logcat 失败韧性收口：dump-logcat 阶段记 failed（缺失 logcat 不隐性通过）、stats 置零并标 `unavailable:true`、summary 照常写出。真机加固：uiautomator dump 零尺寸 bounds 节点跳过（EMUI `pending：3` 的 `[0,0][0,0]`）；ANR 匹配由裸子串改词边界（`fileCanRead:false` 的 "CanRead" 子串曾误判 blocking）。summary 新增 `device_type` 字段。
- **改动面**：`tools/android_smoke` 5 文件（adb/interaction/logcat_analysis/runner/summary）+ `tests/android_smoke` 5 文件 + `docs/DEVELOPMENT.md`（11 files，+1415/−83）；`apps/android` 零改动（APK sha256 `da54763fd63454aaa80f3d00dac1f1bffeec6d534070cd1d9a34bbb89687c570` 与既有 Gradle 产物逐字节一致）。
- **验证状态**：Python 单测（canonical venv `D:\AI Learning OS\ai-learning-os\.venv\Scripts\python.exe`，隔离 `--basetemp`）**285 passed / 1 skipped**（skip 为既有 Windows symlink 特权测试），merge 前后各一次均 exit 0；Gradle 门禁 `testDebugUnitTest`（347 tests / 0 failures / 0 errors / 0 skipped）+ `lintDebug`（0 errors / 19 warnings）+ `assembleDebug` 均 BUILD SUCCESSFUL；模拟器回归（`--device-type emulator`）15/15 stage passed（18/0/18 请求）；**真机 r3 冒烟**（Huawei MGA-AL00，720x1600，serial `EYFBB22923201473`）**18/18 stage passed**、mock **19 expected / 0 unexpected / 19 total**、logcat **FATAL 0 / ANR 0 / 本包 crash 0**（4831 行）、`adb reverse --list` 收尾为空。首跑失败（硬编码 swipe 越界 + 设备掉线丢 summary）与两轮修正如实记录于 `docs/DEVELOPMENT.md` M13-04 节；r1/r2/r3 原始证据在 gitignored `.verify/m13-04-android-physical-smoke/`（本机证据，不入库）。
- **合并收口（回填 2026-09-08）**：**PR #58 已合并**——merge commit `029281639ba645742d9ea089b96f2493774b8b68`（本地 git 可验证；其 tree `fb8315da…` 与 PR head `832862bf46da0ac279d9019d682f90b11e6824c3` 的 tree 逐字节一致）；PR CI run `34160683530`（pull_request @832862b，2026-09-07T20:46:39Z 起）conclusion success、四项 job（API ruff/pytest/migration、Android unit/lint/assemble、Docker compose build+healthy+smoke、Web typecheck/lint/build）全 success；merge 后 main CI run `34176554925`（push @0292816，2026-09-08T01:24:44Z 起）conclusion success、四项 job 全 success。入库证据 `docs/evidence/m13-04-android-physical-smoke/`（README，随本回填切片入库）。
- **边界（未做事项，勿视为已完成）**：mock only、无真实 provider、无生产后端/生产 DB、无凭据；真机验证为本地 USB 口径，不构成生产放行；不打 git tag、不发 GitHub Release、不部署；`production_ready=false` 不变。

## 前一任务（M13-03 HarmonyOS Home 地址变更自动刷新，PR #57 已合并）

**M13-03 HarmonyOS Home 地址变更自动刷新（本地实现 + 本地模拟器验收，PR #57 已合并）**（分支 `feature/m13-03-harmony-home-refresh`，基于 `origin/main@0b125319f8b2ef4f05428d75925e8293c3e8d4a6`（PR #56 merge commit，本地 git 可验证）；修复 M13-02 记录的已知生命周期缺口——Settings 保存新 base URL 后已挂载的 Home 不会自动刷新、此前只能重启 App 验证；本切片修改 Harmony 生产源码两个文件，把「保存成功 → 已挂载 Home 自动重读地址并刷新」接通）：

- **目标**：HomePane 订阅 SettingsStore 的 base URL 变更通知，Settings 保存成功后已挂载的 Home 无需重启即自动刷新。实现口径（六条，均以源码为准）：① 使用官方 `@kit.BasicServicesKit` `emitter`（进程内事件），不自造轮子；② 事件 ID 集中由 SettingsStore 导出——`EVENT_ID_URL_CHANGED = 'aios://settings/url_changed'`，HomePane 只导入不自持字符串；③ SettingsStore 仅在 UrlPolicy 校验、preferences `put`、`flush` 三步全部成功后才 `emitter.emit`——校验失败不写盘也不发事件，写入/flush 失败如实报错同样不发事件；emit 附带的 URL payload 仅作观测用途；④ HomePane 持有一个稳定回调引用（类字段 `urlChangeListener`），`aboutToAppear` 先 `off` 再 `on` 防止重复注册堆叠，`aboutToDisappear` 使用带回调的 `emitter.off` 精确退订、不影响其他订阅者；⑤ 回调不信任事件 payload，始终以 `loadBaseUrl(context)` 重读持久化存储作为权威来源（防御其他写入者），更新地址显示后整体刷新六区；⑥ `aboutToAppear` 仍只做一次初始 URL 加载与一次初始刷新，事件路径不重复首刷语义。
- **改动面**：仅 `apps/harmony/entry/src/main/ets/components/` 两个生产文件——`SettingsStore.ets`（导入 emitter、集中导出事件 ID、`saveBaseUrl` 成功路径 emit）与 `HomePane.ets`（导入 emitter 与事件 ID、新增稳定回调与订阅/退订生命周期、`aboutToAppear` 时序调整）；新增证据目录 `docs/evidence/m13-03-harmony-home-refresh/README.md`（唯一入库证据）；`.verify/m13-03-harmony-home-refresh/` 为 gitignored 原始证据，不入库；服务端 / Android / Web / infra / workflow / 配置 / mock 工具零改动。
- **验证状态（2026-09-08，本地模拟器口径）**：① clean 构建：单次 PowerShell 进程设置 `DEVECO_SDK_HOME=C:\DevEco-Studio\sdk` 后，`hvigorw.bat clean --no-daemon` 与 `hvigorw.bat assembleHap --no-daemon` 均 exit 0 / BUILD SUCCESSFUL；产物 `entry-default-unsigned.hap` 197,338 bytes，SHA256 `C06327CED5973DD5A634E8A974C2DF9C26D6991CBF815F2BE9416BC8C1938960`；已知非阻塞警告同 M13-02（无显式 `targetSdkVersion`、无签名配置、`SettingsStore` may-throw 静态提示）。② 正向流（本地模拟器 `127.0.0.1:5557`，全程不重启 App）：全新安装首启默认 `http://127.0.0.1:8000`，Home 六区为真实网络错误态（非 mock 数据）；supervisor 仅为本运行在 `0.0.0.0:8766` 启动 `tools/harmony_mock/server.py`，模拟器侧使用 `http://192.168.8.3:8766/`；真实 Settings UI 经系统文本菜单清除旧地址、输入 mock URL、点击「保存」，`settings-saved-layout.json`（工具产物，不入库） 含 `已保存: http://192.168.8.3:8766/`；返回已挂载的 Home 后 `home-after-back-layout.json`（工具产物，不入库） 显示 `服务地址: http://192.168.8.3:8766/` 且六区刷新为 mock 数据（`status: ok` / `service: aios-mock-android-smoke`、本地模式（认证未开启）、privacy local/local/local/关/关、`0.12.5-mock` / `m1205mockgit` / `m1205mockrev`、ops `postgresql` / papers 34 / search 456 / audit total 1024 / worker 运行中），审计区 `#1001 paper.publish` 且 before/after 载荷不渲染。③ 负向流（同样不重启 App）：supervisor 停掉其启动的 mock 进程且端口无残留监听后，Settings 清除有效地址输入 `javascript:alert`，被 UrlPolicy 拒绝，`settings-invalid-saved-layout.json`（工具产物，不入库） 显示 `URL 校验失败 [4]: 缺少 scheme:// (仅允许 http/https)`；此时 `home-after-invalid-layout.json`（工具产物，不入库） 仍保留先前加载的 mock 版本/运维/审计数据、未刷新为网络错误态——证明被拒的保存既未写盘也未 emit 事件，Home 未被无效触发。④ Stage A 干净首屏复核：因中途一次 hmharness 报告误把 Settings 页布局覆盖为首采 Home 布局、不能作 Stage A 证据，App 从同一 M13-03 HAP 卸载重装后干净重采——首屏与滚动视口布局（`home-initial-layout.json`（工具产物，不入库） / `home-initial-scrolled-layout.json`）（工具产物，不入库）合覆盖全部六区，含 `AIOS 只读面板`、`服务地址: http://127.0.0.1:8000`、真实 `网络请求失败: [object Object]` 与「重试」，无 mock 数据渲染。
- **边界（未做事项，勿视为已完成）**：本地模拟器 + mock only；未验真机、真实 provider、生产后端/生产 DB、治理写链路；未签名 HAP 直装是本地验收形态，不构成发布形态；未使用 AGC key / 签名配置 / 自动签名；CI 无 HarmonyOS job，后续 PR 的 API/Android/Docker/Web 结果不能扩大为 HarmonyOS 远端验证；不打 git tag、不发 GitHub Release、不部署；`production_ready=false` 不变。以上为提交前本地验收快照；远端 PR/CI/合并状态以后续 PROJECT_STATUS 回填为准。
- **合并收口（回填 2026-09-08）**：**PR #57 已合并**——merge commit `529b4d4ade7d172cbc3c4d66bcf0720568bbb9a3`（本地 git 可验证，即 M13-04 分支的 base）；PR head `b5a60a185e9bc45ec91932bc04c105e00077185f`（merged_at 2026-09-07T19:52:35Z）CI 四项 job（API ruff/pytest/migration、Android unit/lint/assemble、Docker compose build+healthy+smoke、Web typecheck/lint/build）全 success；merge 后 main CI run `34157243447`（push @529b4d4，2026-09-07T19:52:37Z 起）conclusion success、四项 job 全 success。上一节「回填为准」所述状态由本条目补齐。

## 前一任务（M13-02 HarmonyOS Home mock 数据与降级验收，PR #56 已合并）

**M13-02 HarmonyOS Home mock 数据与降级验收（本地实现 + 本地模拟器验收，PR #56 已合并）**（分支 `feature/m13-02-harmony-mock-data`，基于 `main@a88ed80a20bbd2d6961d53f29407f9c59aca859f`；为 M13-01 Home 六区提供可复现、无密钥的 loopback mock 与停服降级验收工具，不改 Harmony 生产源码；「待 PR/CI/合并收口」为实现时点状态，现已随 **PR #56** 合并收口——merge commit `0b125319f8b2ef4f05428d75925e8293c3e8d4a6` 本地 git 可验证（即 M13-03 分支的 base），PR/CI run 详情待后续状态回填切片补齐，不在此预写）：

- **目标**：新增 `tools/harmony_mock`（`tools/harmony_mock/server.py` / `test_contract.py` / `tools/harmony_mock/__init__.py`），复用 `tools.android_smoke.mock_contract.ReadOnlyMockContract`，仅暴露 `/health`、`/api/v1/auth/status`、`/api/v1/system/privacy`、`/api/v1/version`、`/api/v1/system/ops-snapshot`、`/api/v1/audit?limit=100` 六个 GET 端点；非 GET、未支持 method（如 HEAD/OPTIONS/FOO）、未知路径、audit 非 `limit=100` 或多余 query 均 404。纯 Python 标准库、不触网、不读密钥、不记录 header/body；默认 `127.0.0.1`，模拟器验收显式 `--host 0.0.0.0`。
- **改动面**：仅新增 mock 工具与 `docs/evidence/m13-02-harmony-mock-data/`（README + `fixtures/mock_responses.json`）；`.verify/m13-02-harmony-mock-data/` 为 gitignored 原始证据，不入库；不改 `apps/harmony`、服务端、Android、Web、workflow 与配置。
- **验证状态（2026-09-07）**：契约测试实现时首验端口 18765 与 28765 均 **15/15 passed**；Codex 审查发现未支持的 HEAD/OPTIONS/FOO 曾落入 501，补充三个未支持 method 负例并修复 fail-closed 501 缺口后，最终两端口复验均 **18/18 passed**；`python -m py_compile` 通过；clean `assembleHap` 在单次 PowerShell 进程设置 `DEVECO_SDK_HOME=C:\DevEco-Studio\sdk` 后通过，HAP 194715 bytes、SHA256 `990906DA88FEC6F769705106BE156FDA33F2CD34576B300A3E566BEBF4A1CA30`；未签名 HAP 安装/启动成功。真实本地模拟器 `127.0.0.1:5557` 通过 Settings UI 保存 `http://192.168.8.3:8765/` 并显示 `连接成功: aios-mock-android-smoke`；重启后 Home 六区 mock 数据渲染通过；停止 mock 后六区显示 `网络请求失败: [object Object]` 且保留重试，App PID 22710 未崩溃，学习/搜索/语音/设置四 Tab 可切换。
- **已知后续优化**：`HomePane` 仅在 `aboutToAppear` 读取一次 base URL，Settings 保存后已挂载 Home 不会自动刷新地址；本切片按设计重启 App 验证，不扩大范围修改生产源码。（注：该生命周期缺口已由 M13-03 修复，见上方 M13-03 前一任务条目。）
- **边界**：本地模拟器 + mock only；未验真机、真实 provider、生产后端/生产 DB、治理写链路；未签名 HAP 直装不是发布形态；未使用 AGC key 或自动签名；CI 无 HarmonyOS job，后续 PR API/Android/Docker/Web 结果不能扩大为 HarmonyOS 远端验证；`production_ready=false` 不变。以上为提交前本地验收快照；远端 PR/CI/合并状态以后续 PROJECT_STATUS 回填为准。

## 前一任务（M13-01 HarmonyOS 只读壳/API/Auth/设置，PR #54 已合并）

**M13-01 HarmonyOS 只读壳/API/Auth/设置（实现 + 本地模拟器验收，PR #54 已合并）**（分支 `feature/m13-01-harmony-shell-api-auth`，基于 `main@4cbdfd2512891b36443c2caa5d967769567fcfac`（PR #53 merge commit，本地 git 可验证）；在 HarmonyOS（ArkTS）上交付与 M12-01 Android 壳对位的只读第一切片——五 Tab 只读壳 + 只读 API 封装 + base URL 设置；「本地验收通过、未 push、未开 PR」为实现时点状态，现已随 **PR #54** 合并收口——PR CI 与 merge 后 main CI 两轮 run（`34132471980` / `34132893106`）均为 API / Android / Docker / Web 四项 SUCCESS（CI 无 HarmonyOS job，HarmonyOS 构建/验收为本地模拟器口径，不构成远端 CI 结论），见下方合并状态回填；本地模拟器（`hdc -t 127.0.0.1:5557`）assembleHap/未签名安装/启动/五 Tab 点击/截图验收已通过（证据 `docs/evidence/m13-01-harmony-shell-api-auth/README.md`，已随 PR #54 入库），未验真机、未接真实 provider 与生产后端）：

- **目标**：HarmonyOS 第一切片只做壳与只读底座，不做任何业务闭环——bundle `com.ailearningos.app`（EntryAbility + `pages/Index` 五 Tab：首页/学习/搜索/语音/设置）；`AiosApi.ets` 只读 GET 封装（六端点：`/health`、`/api/v1/auth/status`、`/api/v1/system/privacy`、`/api/v1/version`、`/api/v1/system/ops-snapshot`、`/api/v1/audit?limit=100`，`METHOD_GET` 硬编码拒绝其它 method、单次 GET 失败如实返回不重试）；`UrlPolicy.ets` base URL 白名单纯函数校验（仅 http/https、禁 userinfo/query/fragment/控制字符/反斜杠，不发起网络不落盘）；Settings 只保存服务基地址（preferences 名 `aios_settings`、唯一键 `api_base_url`，源码级零 token/password/key 字段）；Study/Search/Voice 三 Tab 只读占位文案如实声明「功能未实现、不发起对应请求」；占位页不虚构功能，复杂留给系统、简单留给用户。
- **改动面**：仅新增 `apps/harmony`（ArkTS 工程：AppScope/build-profile/hvigor 配置 + entry 模块 `AiosApi.ets`、`UrlPolicy.ets`、`components/HomePane|SearchPane|StudyPane|VoicePane|SettingsPane|SettingsStore`、`entryability/EntryAbility`、`pages/Index`、`module.json5` 与资源）+ 证据目录 `docs/evidence/m13-01-harmony-shell-api-auth/README.md` + 根 `.gitignore` 新增 `apps/harmony/entry/build/`（构建产物，不入库） 规则（HAP/cache/intermediates 及内嵌绝对路径的构建产物不入库）；服务端 / Android / Web / infra / workflow / 配置零改动（PR 变更 29 files / +1550 / -0）。
- **验证状态（2026-09-07，本地模拟器口径，Windows + DevEco/hvigor 工具链）**：clean `assembleHap` **BUILD SUCCESSFUL**（产物 `entry-default-unsigned.hap` 190,715 bytes，SHA256 `d4c1154a162c01bd681e4b0514a7567231c7bf332ccbf950fa9a8a7db61cf633`）；`hdc -t 127.0.0.1:5557` 未签名 HAP 安装成功（`install bundle successfully`）、`aa start` 启动 EntryAbility 成功（layout 转储可见 `bundleName=com.ailearningos.app`、`pagePath=pages/Index`）；五 Tab 真实点击验收通过——每 Tab 截图 + UI 层级转储（layout JSON）双证据，六张 JPEG 均为 1320x2856（与设备分辨率一致）且非空白；Home 六区（服务健康/认证状态/隐私模式/服务版本/运维快照/审计日志）渲染通过，Home 上滑后审计日志区滚入可见范围（bounds [98,2191][664,2257]）；Study/Search/Voice 只读占位与 Settings 服务地址面板（「仅保存服务基地址(URL)；不保存任何账号、令牌或密码」）文案逐字核验通过。Home 各区块「网络请求失败」为无后端时的如实失败（设备内 `127.0.0.1:8000` 无监听、错误态 + 重试按钮、App 进程存活非崩溃）——「绝不虚构数据」契约的直接体现。已知不阻塞警告：`targetSdkVersion` 未显式声明、`SettingsStore` 首选项读写 may throw 静态提示、无 signingConfig（本地验收用未签名 HAP 直装，发布签名留待 AGC/正式流程后续接入）。
- **边界（未做事项，勿视为已完成）**：`module.json5` 仅申请 `ohos.permission.INTERNET` 一项权限；Settings 只保存 base URL，不保存任何账号/令牌/密码/key；API 只读 GET，无任何写操作；未接真实 provider、生产 DB、生产后端与治理写链路；验收环境为本地模拟器（127.0.0.1:5557）非真机，未验真机渲染/导航/首选项实机行为；未签名 HAP 直装是本地验收形态，不构成发布形态；两轮 CI 全绿不扩大验证范围（CI 无 HarmonyOS job，远端 CI 不构建不验收 HarmonyOS）；不打 git tag、不发 GitHub Release、不部署；不读取/不输出任何 key/token/password；`production_ready=false` 语义不变，本切片不构成任何 production readiness、不代表生产可用。
- **合并状态回填（2026-09-07，本回填切片执行时 gh api 实测口径）**：**PR #54 已合并**（https://github.com/swsgbl/ai-learning-os/pull/54，标题 `feat(harmony): add read-only shell and settings`，merged_at `2026-09-07T14:25:41Z`）——base `main@4cbdfd2512891b36443c2caa5d967769567fcfac`（PR #53 merge commit，本地 git 可验证），分支 `feature/m13-01-harmony-shell-api-auth`，远端 head `425d04b80dd9c09ad8cd88cf5d2971b7623f5fd1`（分支内 merge main 的合并提交），merge commit `cedf862e4b940d7c637378eea40be2247ba4249d`（parents 为 `4cbdfd2` 与 `425d04b`，本地 git 可验证）；功能 head tree 与 merge commit tree 均为 `878f1575dbb1e3f784c3f4aa5fdc08bd1e3d3320`（内容等价，本地 git 可验证）。PR CI run `34132471980` 四项 SUCCESS（API / Android / Docker / Web）；merge 后 main CI run `34132893106` 四项 SUCCESS。未打 git tag、未发 GitHub Release、未部署；未验真机、未接真实 provider/生产 DB/生产后端/治理写链路，`production_ready=false` 不变，M13-01 只读第一切片完成不构成 production readiness。远端功能分支仍存在（2026-09-07 Codex 复核，git ls-remote 实测：`feature/m13-01-harmony-shell-api-auth` head `425d04b80dd9c09ad8cd88cf5d2971b7623f5fd1`，与 merge commit 第二 parent 一致）。

## 更早任务（M12-06 Android loopback 冒烟 harness，PR #53 已合并）

**M12-06 Android loopback 冒烟 harness（实现 + 测试 + 真实模拟器冒烟，PR #53 已合并）**（分支 `feature/m12-06-android-smoke-harness`，基于 `main@4ef912f2e168caa654f74331826aac65afec08d7`（PR #52 merge commit，本地 git 可验证）；把 M12-04/M12-05 期间手工执行的模拟器 mock 冒烟沉淀为可复现、可断言、证据机器可读的 Python harness；「本地已完成、未 push、未开 PR」为实现时点状态，现已随 **PR #53** 合并收口——PR CI 与 merge 后 main CI 两轮 run（`34132047633` / `34132434939`）均为 API / Android / Docker / Web 四项 SUCCESS，见下方合并状态回填；真实 Android 16 模拟器（emulator-5554）全流程冒烟已通过（证据 `.verify/m12-06-android-smoke-r8/`，gitignored 本地证据目录、不入库，事实以本台账记录与 PR #53 变更为准），未验真机、未接真实 provider）：

- **目标**：交付 Android loopback 冒烟 harness——`tools/android_smoke`（9 模块：`adb` 设备编排封装 / `interaction` UI 驱动（uiautomator dump 解析 + 坐标点击）/ `server` loopback mock（纯标准库、仅绑 127.0.0.1）/ `mock_contract` 请求契约断言 / `logcat_analysis` 崩溃指标纯文本分析 / `sanitize` 脱敏 / `summary` 机器可读汇总 / `runner` 15 stage 编排 CLI）+ `tests/android_smoke`（9 个测试文件，纯 Python 不触网不依赖真机——设备/网络交互全部经注入 fake 验证）。冒烟对象为既有 App（M12-05 收口复验构建 APK，SHA256 `da54763fd63454aaa80f3d00dac1f1bffeec6d534070cd1d9a34bbb89687c570`）；mock 请求日志只记 method/path/query_keys/body_len，不记请求 header 与 body（无凭据面）。
- **改动面**：仅新增 `tools/android_smoke/` 与 `tests/android_smoke/`（PR 净变更 18 files / +4566 / -0）；apps/android 主源码、服务端 / Web / infra / workflow / 配置零改动。
- **根 `tests/__init__.py`（已删除，不入库）（已删除，不入库） 删除与 API 包冲突修复（如实记录）**：首提交 `8bfb0ae` 曾随 harness 新增仓库根 `tests/__init__.py`（已删除，不入库）（已删除，不入库）（使根 `tests` 成为常规 Python 包）——这会与 `services/api` 同名 `tests` 测试目录的包导入/pytest 收集冲突（api 侧 CI pytest 是既有门禁，提交信息 `avoid api package collision`）；第二提交 `e505716` 将其删除（main 上本无该文件，`services/api/tests` 亦无 `__init__.py`（已删除，不入库）（已删除，不入库），删除后根 `tests` 保持普通目录、harness 测试经 `tests/android_smoke/__init__.py` + pytest rootdir 导入正常收集，本地 215 passed / 1 skipped 实测）。该文件的加与删都发生在功能分支内，PR #53 净 diff 不含它。
- **验证状态（2026-09-07，本地口径 + 真实模拟器口径）**：① Python 单测：实现时点 215 passed / 1 skipped；本回填切片本地复跑实测 `python -m pytest tests/android_smoke -q` **215 passed, 1 skipped**（skip 为 `test_runner.py:216`「Windows 建符号链接需要特权，仅显式开启时运行」——平台限制非缺陷）。② Gradle 门禁：本切片未改 apps/android 源码，`Android (unit test / lint / assemble)` job 在 PR CI run `34132047633` 与 merge 后 main CI run `34132434939` 均 SUCCESS（远端 CI 事实，本回填切片 gh api 实测；本回填未在本地重跑 Gradle，如实记录）。③ 真实模拟器冒烟 r8（`.verify/m12-06-android-smoke-r8/summary.json`）（本机证据，不入库）：`emulator-5554`，**15 stage 全部 passed**（wait-device / install-apk / clear-app / clear-logcat / start-activity / wait-home / tab-home / tab-study / tab-search / tab-voice / tab-settings / search / governance / mock-contract / dump-logcat），历时 69.95s，overall_status=passed、exit_code=0；mock 请求统计 **expected=18 / unexpected=0 / total=18**（三组首页三连探活 `/health`+`/api/v1/auth/status`+`/api/v1/system/privacy`（启动/进治理前/回首页后）+ `/api/v1/papers` + `/api/v1/search/providers` + `/api/v1/voice/providers` + `POST /api/v1/search/plan` + `POST /api/v1/search/queries` + `GET /api/v1/search/queries/9001` + 治理三端点 `/api/v1/version`、`/api/v1/audit?limit`、`/api/v1/system/ops-snapshot`，无多余路径）；logcat 6788 行，**FATAL EXCEPTION=0、ANR=0、本包（com.ailearningos.app）crash 行=0**；AndroidRuntime 标签行 145 为**仅诊断计数、不夸大为全局 0**（harness 口径：`androidruntime_crash_count` 只统计标签出现次数，`has_blocking_issue` 仅由 FATAL/ANR 触发）——145 行经核对全部为 uiautomator dump 工具进程生命周期日志（87 条 D 级 + 58 条 I 级、含 0 条 FATAL EXCEPTION），非 App 崩溃。
- **边界（未做事项，勿视为已完成）**：loopback mock 口径——mock 仅绑 127.0.0.1、返回固定 mock 值，不代表真机、真实 provider、生产后端/生产 DB 或生产可用；harness 是测试工具能力，不是产品功能，不改变 App 任何行为；模拟器冒烟对象为 M12-05 时点构建的 APK，不覆盖其后的 App 变更；`.verify/` 为 gitignored 本地证据目录（根 `.gitignore` 既有 `.verify/` 规则），证据不入库、不可由远端 CI 复核，事实以本台账记录与 PR #53 变更为准；两轮 CI 全绿不扩大验证范围；不打 git tag、不发 GitHub Release、不部署；不读取/不输出任何 key/token/password（mock 不记录请求 header 与 body）；`production_ready=false` 语义不变，本切片不构成任何 production readiness。
- **合并状态回填（2026-09-07，本回填切片执行时 gh api 实测口径）**：**PR #53 已合并**（https://github.com/swsgbl/ai-learning-os/pull/53，标题 `test(android): add loopback smoke harness`，merged_at `2026-09-07T14:20:37Z`）——base `main@4ef912f2e168caa654f74331826aac65afec08d7`（PR #52 merge commit，本地 git 可验证），分支 `feature/m12-06-android-smoke-harness` 两提交（`8bfb0ae` harness 主体 + `e505716df4cd4139d7777a9557ed362527653a3d` `fix(tests): avoid api package collision`），最终 head 即 `e505716`，merge commit `4cbdfd2512891b36443c2caa5d967769567fcfac`（parents 为 `4ef912f` 与 `e505716`，本地 git 可验证）；功能 head tree 与 merge commit tree 均为 `b7d3a762f47b3f37687d6bc61bac44faf10a5691`（内容等价，本地 git 可验证）。PR 变更 18 files / +4566 / -0。PR CI run `34132047633` 四项 SUCCESS（API / Android / Docker / Web）；merge 后 main CI run `34132434939` 四项 SUCCESS。未打 git tag、未发 GitHub Release、未部署；真机、真实 provider、生产可用仍未验证，`production_ready=false` 不变。远端功能分支仍存在（2026-09-07 Codex 复核，git ls-remote 实测：`feature/m12-06-android-smoke-harness` head `e505716df4cd4139d7777a9557ed362527653a3d`，与 merge commit 第二 parent 一致）。

## 前一任务（M12-05 Android 治理/发布只读面，PR #51 已合并）

**M12-05 Android 治理/发布只读面（实现 + 测试 + 模拟器 mock 冒烟，PR #51 已合并）**（分支 `feature/m12-05-android-governance-release`，基于 `main@b6475c02071c280ec4c154f91989c54db94a432c`（PR #50 merge commit，本地 git 可验证）；「本地未 commit、未 push、未开 PR、PR/merge CI 尚未产生」为实现时点状态，现已随 **PR #51** 合并收口——PR CI 与 merge 后 main CI 两轮 run（`34085123408` / `34085414607`）均为 API / Android / Docker / Web 四项 SUCCESS，远端功能分支已删除，见下方合并状态回填；Android 16 模拟器（emulator-5554）loopback mock 冒烟已通过（证据 `docs/evidence/m12-05-android-governance/`，已随 PR #51 入库），未验真机、未接真实 provider 与生产后端）：

- **目标**：Android 只读接入既有治理/发布端点 `GET /api/v1/version`、`GET /api/v1/system/ops-snapshot`、`GET /api/v1/audit?limit=100`（三端点均已存在于服务端，Android 只消费不重造）；不新增服务端端点、不做任何治理写操作；首页「治理 / 发布」入口仅在 AuthDisabled（本地模式）或 admin 用户状态显示——入口可见性只是 UI 呈现，权限仍以服务端为准（服务端 admin-only 门禁不因 App 端入口展示而放宽）；治理页如实呈现版本 / 运行快照 / 审计留痕三区，复杂留给系统、简单留给用户。
- **改动面**：仅 `apps/android` 主源码与测试 + 证据目录，服务端 / Web / infra / workflow / 配置零改动——修改 `AiosApi.kt`（新增三个 GET 端点声明）、`data/remote/GovernanceDtos.kt`（DTO，snake_case 对齐服务端）、`data/model/GovernanceModels.kt`（领域模型）、`data/GovernanceRepository.kt`（GovernanceGateway 接口 + Retrofit 实现，复用既有 ApiProvider/AppError/RemoteErrors 链路）、`di/AppContainer.kt` / `di/AiosViewModelFactory.kt`（装配）、`ui/governance/GovernanceViewModel.kt`、`ui/governance/GovernanceScreen.kt`（Compose M3 三区呈现）、`ui/AiosApp.kt`（治理页路由）、`ui/home/HomeScreen.kt`（首页入口，仅 AuthDisabled 或 admin 显示）；测试新增 `GovernanceDtoParsingTest`、`GovernanceRepositoryTest`、`GovernanceViewModelTest`，并更新 `testutil/Fakes.kt`（FakeGovernanceGateway）；证据目录 `docs/evidence/m12-05-android-governance/`（README.md + summary.json + 4 组截图/XML + mock_requests.log + mock-log-analysis.json + logcat-full.txt.gz + logcat-stats.json + mock_api_used.py）。
- **架构要点**：版本 / 运行快照 / 审计三区并发加载，每区独立 Job 与请求序号守卫——迟到的旧响应不得覆盖新响应；单区刷新失败保留旧数据并只显示该区错误（其余区不受牵连）；审计服务端响应包含 before/after 载荷，Android DTO 不建模、领域模型不保留、UI 不渲染（冒烟以 `M12_05_BEFORE_SHOULD_NOT_RENDER` / `M12_05_AFTER_SHOULD_NOT_RENDER` 唯一标记实测不出现，「before：」「after：」文本不出现）；`AuditEntryResponse` 的 actorId/actorUsername 使用 `RequiredNullableString`——字段键必须存在、字段值可为显式 null（如 worker.tick 系统动作 actor=null），避免 `AiosJson` explicitNulls=false 时普通 `String?` 缺键静默变 null 的解析漂移；不改全局 explicitNulls 配置。
- **验证状态（2026-09-07，分支本地口径，Windows + JDK 17 + 本地 Android SDK）**：`apps/android/gradlew.bat testDebugUnitTest lintDebug assembleDebug --rerun-tasks --console=plain` **BUILD SUCCESSFUL**（55 任务全量执行）——test-results XML 汇总 **347 tests / 0 failures / 0 errors / 0 skipped**（30 个 suite，M12-04 后 318→347，新增 GovernanceDtoParsingTest / GovernanceRepositoryTest / GovernanceViewModelTest），lint **0 error / 19 warnings**，产出 `apps/android/app/build/outputs/apk/debug/app-debug.apk`（本机证据，不入库；11,454,463 bytes，SHA256 `56119e1a28199712b7ac0c7e9dbb54fee19c4bad52a23b3c85afd218a44c59a8`）——`56119...` 是**已归档模拟器冒烟证据 APK**（`docs/evidence/m12-05-android-governance/summary.json` 记录的截图/冒烟 APK）的指纹；**文档/注释回填后 Codex 提交前复验**（同日，同命令 `--rerun-tasks --console=plain` 重跑最终门禁）亦 **BUILD SUCCESSFUL**（55 任务全量执行）——347 tests / 0 failures / 0 errors / 0 skipped、lint 0 error / 19 warnings，APK 重产出同为 11,454,463 bytes，但该次构建 SHA256 为 `da54763fd63454aaa80f3d00dac1f1bffeec6d534070cd1d9a34bbb89687c570`——`da547...` 是**提交前复验构建的指纹**，与证据 APK 指纹不同（两次构建字节级不同 APK，指纹不同如实分开记录，复验指纹不回写、不冒充证据指纹）；两次验证均为本地实测，不构成任何远端 CI 结论。
- **模拟器 mock 冒烟（2026-09-07，实现时点同一未提交工作区口径，证据已随 PR #51 一并入库）**：Android 16 模拟器 `emulator-5554`（API 36，`sdk_gphone64_x86_64`，1080x2400@420dpi）；mock 仅绑定 `127.0.0.1:8000`（不对外），App 经 `10.0.2.2:8000` 访问，auth disabled（mock `/api/v1/auth/status` 返回 `auth_enabled=false`，本地模式直连）；首页「治理 / 发布」入口、版本区（0.12.5-mock / m1205mockgit / m1205mockrev）、运行快照区（18 项逐条断言）、审计区（条目 1001/1002 全字段 + before/after 载荷不渲染）断言全部通过；mock 请求日志 12 条 = 6 宿主自检 + 3 首页 + 3 治理页，App 仅 6 条预期 GET（首页 /health、/api/v1/auth/status、/api/v1/system/privacy + 治理页 /api/v1/version、/api/v1/system/ops-snapshot、/api/v1/audit?limit=100），全 GET、无多余路径；logcat 4453 行，FATAL EXCEPTION=0、ANR=0、AndroidRuntime 崩溃行=0、本包（com.ailearningos.app）崩溃行=0——AndroidRuntime 标签原始出现 75 行，全部为 uiautomator dump 工具进程生命周期日志，非崩溃；App PID 全程存活。
- **边界（未做事项，勿视为已完成）**：模拟器 mock 口径——不代表真机、不代表真实 provider、不代表生产后端/生产 DB（证据全部为固定 mock 值：0.12.5-mock / m1205mockgit / m1205mockrev / 快照计数 / 审计条目）；治理只读展示，不覆盖写路径（mock 对写方法与其余路径一律 404，未验证任何写操作）；**PR #51 与 merge 后 main CI 两轮 run（`34085123408` / `34085414607`）四项 SUCCESS 已实证，但两轮 CI 不扩大本条目验证范围——仍不代表真机、真实 provider、生产后端/生产 DB、治理写操作或生产可用**；不打 git tag、不发 GitHub Release、不部署；`production_ready=false` 语义不变，本切片不构成任何 production readiness、不代表生产可用；不读取/不输出任何 key/token/password（mock 不记录请求 header 与 body）。
- **合并状态回填（2026-09-07，Codex 核验口径）**：**PR #51 已合并**（https://github.com/swsgbl/ai-learning-os/pull/51，state=MERGED，merged_at `2026-09-07T05:04:30Z`）——base `main@b6475c02071c280ec4c154f91989c54db94a432c`（PR #50 merge commit，本地 git 可验证），分支 `feature/m12-05-android-governance-release`，远端 head `cd25805e877c9e34f6d31dec61c9df3301e48173`（`feat(m12-05): add Android governance views`），merge commit `8c6fe6b6354c504e8e61beb078bfe2675b7f558a`（parents 为 `b6475c02071c280ec4c154f91989c54db94a432c` 与 `cd25805e877c9e34f6d31dec61c9df3301e48173`，本地 git 可验证）；功能 head tree 与 merge commit tree 均为 `79f0bacfcde7a135e83f6d889475a01a2d33a9b0`（内容等价，本地 git 可验证）——本地原提交 `7c929f168265a1a67cb5cf49979177f5fb2ec2a2` 的 tree 同为 `79f0bac`，远端 head 与本地提交 SHA 不同仅因远端提交经 GitHub Git Data API 创建、提交消息尾部换行被去掉，非内容差异。PR 变更 32 files changed / 1967 insertions / 6 deletions。PR CI run `34085123408` 四项 SUCCESS（API / Android / Docker / Web）；merge 后 main CI run `34085414607` 四项 SUCCESS。远端功能分支 `feature/m12-05-android-governance-release` 已删除。未打 git tag、未发 GitHub Release、未部署；未验真机、未接真实 provider、未接生产后端/生产 DB、未验证治理写操作，`production_ready=false` 不变，M12-05 只读第一切片完成不构成 production readiness。远端事实为 Codex 核验提供，本回填切片不触网。

## 前一任务（M12-04 Android 搜索接入第一切片，PR #49 已合并）

**M12-04 Android 搜索接入第一切片（实现 + 测试 + 文档 + 返工 + 模拟器 mock 冒烟，PR #49 已合并）**（分支 `feature/m12-04-android-search-flow`，基于 `main@144bbf7`（PR #48 merge commit，本地 git 可验证）；把 Android 搜索页从无到有建为可测试的服务端权威搜索第一切片——复杂留给系统，简单留给用户：进入页面即见搜索源可用性，输入查询词即可预览计划或执行搜索，结果/弃用原因/排序理由/来源 URL 全部如实呈现，可按 query_id 回查服务端记录；「首轮本地已提交、返工与冒烟改动未提交、未 push、未开 PR」为实现时点状态，现已随 PR #49 合并收口、返工与冒烟证据亦随该 PR 一并入库，PR 与 merge 后 main CI 实测四项全绿——见下方合并状态回填；**Android 16 模拟器（emulator-5554）loopback mock 冒烟已通过（证据 `docs/evidence/m12-04-android-search/`），未验真机、未接真实 provider**）：

- **目标**：接入既有服务端搜索契约（4 个端点，以 `services/api/app/api/routes/search.py` 与 `tests/test_search.py`、`tests/test_query_planner.py` 为唯一契约来源，Android 只消费不重造）——`GET /api/v1/search/providers`（注册表视图：enabled=false 带 unavailable_reason）、`POST /api/v1/search/plan`（六槽位识别 + 逐源计划，只预览不执行）、`POST /api/v1/search/queries`（多源执行：query_id/results/skipped/result_count/duration_ms）、`GET /api/v1/search/queries/{query_id}`（执行记录回查）。服务端语义全部保留：计划未知 provider 422（映射 BAD_RESPONSE）、执行未知 provider 进 skipped 记原因、无 DB 503（映射 SERVER），展示服务端 unavailable_reason/skipped reason 原文不虚报可用；结果与排序由服务端返回，Android 不去重、不重排、不改写 rank_reason、不隐藏 skipped；本地不持久化任何搜索历史/结果，服务端 queries 表是唯一可回查来源；云搜索是否出站由服务端配置决定，Android 不直接访问 cloud-web/provider URL。返工补齐（Codex 验收确认前版 `SourceUrlRow` 未写完、无法编译）：执行结果与回查记录逐条可溯源展示来源 URL 原文（不截断、不改写、不隐藏），仅校验通过的合法 https 提供「打开」（ACTION_VIEW 交给系统浏览器，无应用接管如实 Toast），非 https / malformed 禁用打开并附原因，小屏断行不横向溢出。
- **改动面**：仅 `apps/android` 主源码与测试 + 三份文档——新增 `data/remote/SearchDtos.kt`（DTO，snake_case 对齐服务端 Pydantic，authority/unavailable_reason/slots 可空字段保留 null）、`data/model/SearchModels.kt`（领域视图）、`data/SearchRepository.kt`（SearchGateway 接口 + Retrofit 实现，复用 ApiProvider/SessionTokenCache/AppError/RemoteErrors 既有链路，零新增 HTTP 基础设施）、`ui/search/SearchViewModel.kt`（扁平 UI state + 每操作请求序号守卫：迟到的旧响应/被取代的响应不得覆盖新结果）、`ui/search/SearchScreen.kt`（Compose M3：搜索源卡片/查询输入/计划预览/结果与 skipped/按编号回查，零结果空态、错误可重试，沿用 SectionCard 视觉体系）；修改 `AiosApi.kt`（search 四端点）、`AppContainer.kt`/`AiosViewModelFactory.kt`（装配）、`AiosApp.kt`（底部导航 Home/Study/**Search**/Voice/Settings 五位 + search 路由）；测试新增 3 类 47 项（SearchDtoParsingTest 12 / SearchRepositoryTest 18 / SearchViewModelTest 17），`testutil/Fakes.kt` 补 FakeSearchGateway 与 fixtures（handler 钩子支持门控时序用例，不依赖真实时间睡眠）。返工新增 `core/ResultUrlPolicy.kt`（实现时点未提交，现已随 PR #49 收口入库）（结果来源 URL 安全校验 + 展示断行纯函数：仅 https 无 debug 例外、拒空白/控制字符/反斜杠/userinfo/非 ASCII 原文、通过则原样返回）与 `core/ResultUrlPolicyTest.kt` 15 项，`SearchScreen.kt` 结果区与回查区逐条接 `SourceUrlRow`（URL 原文断行展示、仅 https 可打开、失败禁用附原因）；装配/导航/DTO 零改动。服务端 / Web / infra / workflow / 配置零改动。模拟器 mock 冒烟产出证据目录 `docs/evidence/m12-04-android-search/`（实现时点未提交，现已随 PR #49 收口入库）（README.md + summary.json + 9 组 uiautomator dump 截图/XML + Chrome 接管 dumpsys 前后对比 + mock 全量请求日志 + 9603 行 logcat-full.txt.gz + 归档 mock_api_used.py），mock 当次运行于 gitignored `.verify/m12-04-android-smoke/mock_api.py`（纯标准库、仅绑 127.0.0.1:8000、自建自停、端口已释放），该无密钥 mock 契约已归档为证据目录内 `docs/evidence/m12-04-android-search/mock_api_used.py`（据此可复现）。
- **验证状态（2026-09-07，分支本地口径，Windows 11 + JDK 17 + 本地 Android SDK，PowerShell）**：`apps/android/gradlew.bat testDebugUnitTest lintDebug assembleDebug --rerun-tasks --console=plain` **BUILD SUCCESSFUL**（41s，55 任务全量执行）——test-results XML 汇总 **26 类 / 303 tests / 0 failures / 0 errors / 0 skipped**（M12-03 后 256→303，新增 47 项），lint **0 error / 19 warning**（依赖版本提示与既有基线同构成：GradleDependency/NewerVersionAvailable ×16 指向 libs.versions.toml、ObsoleteLintCustomCheck ×3 为工具链缓存、ModifierParameter/DataExtractionRules/ObsoleteSdkInt 为既有文件，无一条指向本切片新增文件），产出 `app/build/outputs/apk/debug/app-debug.apk`；`git diff --check` 干净，无构建产物入库。开发期间修复的真实缺陷（如实记录）：① Compose 委托属性（collectAsStateWithLifecycle）不能 smart cast，LazyColumn builder 内先取局部 val；② 首版 `SearchRepositoryTest` auth 用例只 `tokenStore.seed` 未 `ensureLoaded`——AuthInterceptor 只读内存缓存（peek），token 未进缓存导致无 Authorization 头断言失败，改为 seed 后 `tokenCache.ensureLoaded()`（与真实启动惰性加载路径一致）。返工复跑（同日，未提交工作区口径——实现时点状态、后随 PR #49 一并入库，同命令 `--rerun-tasks --console=plain`）**BUILD SUCCESSFUL**——test-results XML 汇总 **27 类 / 318 tests / 0 failures / 0 errors / 0 skipped**（303→318，新增 ResultUrlPolicyTest 15：校验矩阵 10 + 断行矩阵 5），lint **0 error / 19 warning**（与基线同构成，无一条指向本切片文件），APK 重产出；`git diff --check` 干净。返工修复的真实缺陷（如实记录）：① 首版 `wrapForDisplay` 硬切分支 off-by-one——每行超宽 1 字符（41/40），被新增单测当场抓获后修复；② 首版与自身文档「非 ASCII 原文按 malformed 拒绝」矛盾——`java.net.URI`（JDK 17 实测）对原文非 ASCII path 不抛异常而放行，补显式 ASCII 拦截；③ 首版 lint 多 1 条 UseKtx 指向 `Uri.parse`，改 core-ktx `String.toUri()` 回到 19 条基线。模拟器 mock 冒烟（同日 2026-09-07，同一未提交工作区口径——实现时点状态、后随 PR #49 一并入库；APK 为 08:32:46 构建、晚于全部源码修改，`ResultUrlPolicy` 已核实编入 classes5/classes8.dex；环境 Android 16 `emulator-5554`（AVD Medium_Phone，SDK 36，1080x2400@420dpi ≈ 411dp 宽），mock 仅绑 127.0.0.1:8000、模拟器经 10.0.2.2:8000 访问，App/mock 无真实 provider/密钥、不触外网（「不触外网」为 App/mock 口径而非整机口径——logcat 含模拟器系统层 Android 自动网络探测：NetworkMonitor 对 gstatic/google/play 的联网探测（gstatic HTTP 204 实际出网成功）与 Gboard 自 gstatic 请求词典清单，均为 OS/输入法组件行为、非 App 流量，详见证据 README 结论），证据 `docs/evidence/m12-04-android-search/`——README + summary.json + 9 组 dump 截图/XML + mock_requests.log + logcat-full.txt.gz；logcat 为逐字捕获**不做清洗**，.gz 是原始 logcat 的无损压缩——解压 SHA256 与原始捕获文件逐字节一致、原始 CRLF 行尾与系统日志原生尾随空白原样保留（与此前 autocrlf 归一化纯文本暂存 blob 仅差行尾 CR、已逐字节核对）；gzip 归档使 git 按二进制处理，避免 `git diff --check` 把 raw 文本当文本 diff 检查——前版纯文本暂存时 549 条尾随空白告警全部位于该证据文件、属证据原文，源码与文档零告警，换 .gz 后 `git diff --cached --check` 通过）：**通过**——①五位底栏导航（首页/学习/搜索/语音/设置各恰 1 节点）；②搜索源注册表（local-corpus 可用 / cloud-web 不可用 + 禁用原因原文）；③计划预览（六槽位 + local-corpus 将搜索 / cloud-web 不会执行 + 原因）；④执行搜索（#9001 / 2 条 / 12 ms / 请求的源 / skipped cloud-web 原因原样透出，mock 请求日志逐端点核对：/health、/auth/status、/system/privacy、/search/providers、POST /plan、POST /queries（查询词与 limit 干净）、GET /queries/9001）；⑤结果与回查来源 URL **原文恰两行断行**（长 ASCII URL 首行恰 40 字符于 `?` 断开、行宽 ≤40 无横向溢出、不截断不改写）；⑥「打开」仅对通过 `ResultUrlPolicy` 校验的 https 启用，点按后 ACTION_VIEW 由 Chrome 接管（dumpsys 前后对比：mCurrentFocus/ResumedActivity 从本 App 变为 `com.android.chrome` 首运行页 `FirstRunActivity`）；⑦按编号 9001 回查记录全字段（原查询词/结果数/耗时/记录时间/请求的源/URL 原文/skipped）；⑧全程 logcat 9603 行 FATAL EXCEPTION=0、ANR=0、AndroidRuntime 0 行。未发现应用缺陷（summary.json 五例 observations 均为工具/环境口径说明，非缺陷）。
- **合并状态回填（2026-09-07，Codex 核验口径）**：**PR #49 已合并**（https://github.com/swsgbl/ai-learning-os/pull/49）——base `main@144bbf79d55982e916a99c36615f0896c38668ed`（PR #48 merge commit，本地 git 可验证），分支 `feature/m12-04-android-search-flow` 两提交（首轮 `23fb626` + 返工 `dba0a6c3c59af5e6e5bf1d9e2f0f6fb85b0bcd8b`——`fix(m12-04): secure search result links`，返工与冒烟证据 `docs/evidence/m12-04-android-search/` 均随该提交入库），最终 head 即 `dba0a6c3c59af5e6e5bf1d9e2f0f6fb85b0bcd8b`，merged_at `2026-09-07T01:46:44Z`，merge commit `64e26caeb83645e49a8f2db87dbcbfd97ea524e0`（parents 为 `144bbf79d55982e916a99c36615f0896c38668ed` 与 `dba0a6c3c59af5e6e5bf1d9e2f0f6fb85b0bcd8b`，本地 git 可验证）；功能 head tree 与 merge commit tree 均为 `f21facb060c2f65d5ee6f7424a07d57b2ee70a80`（内容等价，本地 git 可验证）。PR CI run `34073874737` 四项 SUCCESS（API / Android / Docker / Web）；merge 后 main CI run `34074112566` 四项 SUCCESS。远端功能分支 `feature/m12-04-android-search-flow` 已删除。未打 git tag、未发 GitHub Release、未部署；真机、真实 provider、生产可用仍未验证，`production_ready=false` 不变。远端事实为 Codex 核验提供，本回填切片不触网。
- **边界（未做事项，勿视为已完成）**：**模拟器 mock 冒烟已过（Android 16 emulator-5554，loopback mock，见验证状态），但未验真机**——真机 Compose 渲染/导航/ACTION_VIEW 实机行为未验证；冒烟为 mock 口径且**不覆盖**：非 https / malformed URL 禁用态的模拟器交互（冒烟中「打开」仅出现在通过校验的 https 结果旁，禁用态 UI 未在模拟器上点击验证——该禁用逻辑由 `ResultUrlPolicyTest` 15 项 JVM 单测覆盖）、无浏览器接管时的 Toast 降级实机形态；**未接真实 provider**——冒烟与测试全部走自建 loopback mock / MockWebServer（显式绑 loopback）/FakeSearchGateway，mock 结果 URL 固定 `https://localhost/...`（host 是 localhost、不出设备，不代表外网真实 provider 可用），App/mock 不触外网、不访问任何真实 search/cloud-web 端点（整机口径例外：模拟器系统层 NetworkMonitor/Gboard 的 Android 自动网络探测为 OS/输入法组件行为、非 App 流量，见验证状态注）；Chrome 接管仅证明 VIEW intent 焦点转移（模拟器 Chrome 从未启动、停在首运行页 FirstRunActivity、未接受 ToS，**不声称页面加载成功**）；冒烟查询词为 ASCII（adb input text 无法注入 CJK——工具限制非缺陷，mock 固定中文槽位/结果仍覆盖中文渲染）；UI 第一切片固定默认 limit=10（契约 1..50 值域由仓储层透传，未做 UI limit 选择器）、未做 providers 勾选过滤（默认全部已注册源执行，skipped 语义自然呈现）；返工与冒烟证据改动曾处于未提交工作区（首轮提交为 `23fb626`），该时点约束已随 PR #49 合并收口；不打 git tag、不发 GitHub Release、不部署仍然成立；不读取/不输出任何真实 key/token/password；`production_ready=false` 语义不变，本切片不构成任何 production readiness、不代表生产可用。

## 前一任务（M12-03 PR #47 状态回填，已收口）

**M12-03 PR #47 状态回填（docs-only，本地已提交、未 push）**（分支 `docs/m12-03-pr47-status-backfill`，基于本地 `2bbeb072cde1e33660f60fbc742c22951d2704ff`——即 PR #47（M12-03）merge commit，本地 git 可验证；仅改 `docs/PROJECT_STATUS.md`、`docs/ROADMAP.md`、`docs/DEVELOPMENT.md` 三份文档，由 Claude 本地提交、不 push；事实来源为 Codex 已核验提供的 GitHub/git 数据，本切片不触网）：

- **目标**：M12-03（Android 语音能力接入第一切片）已随 PR #47 合并收口，本切片把该合并状态如实回填进文档——台账 M12-03 条目降级为「前一任务」并补「合并状态回填」（PR base/最终 head、merged_at、merge commit 与 parents、head tree 与远端 merge tree 等价、PR CI 与 merge 后 main CI 两轮 run 四项全绿、远端功能分支删除），删除其「本地已提交、未 push、未开 PR」占位表述（历史事实不改写，仅注明时序）；底部 M12 里程碑清单 M12-03 行改为已完成；「下一任务」由「M12-03 收口 + M12 剩余切片」刷新为 M12-04 Android 搜索接入起步 + 生产证据闭合常设待办；`docs/ROADMAP.md` M12-03 行改为已完成并注明 PR #47、merge commit 与 PR/main CI 全绿，保留未跑模拟器/真机、未接真实 provider 边界；`docs/DEVELOPMENT.md` M12-03 节引言与验证状态由「本地已提交、未 push、未开 PR」改为 PR #47 已合并（补 merge 回填条目：最终 head、merge commit、PR/main CI 两轮 run 全绿、远端功能分支删除），保留本地 Android 门禁结果与未跑模拟器/真机、未接真实 provider 边界。
- **改动面**：仅 `docs/PROJECT_STATUS.md`、`docs/ROADMAP.md`、`docs/DEVELOPMENT.md`；Python/Kotlin/TS 工程代码、workflow、infra、测试零改动。
- **事实来源声明**：本条目及下方 M12-03 合并状态回填引用的 PR #47 / 远端 main merge commit / CI run 事实均为 Codex 已核验提供的已验证结果——本切片不触网，Claude 未重新联网核验，不作虚拟；本地可核验部分（回填分支基于 `2bbeb072`，其 parents 为 `506558566ed5` 与 `85fc01e6dc55`、merge tree 与功能 head tree 均为 `a59b122d`）已经本地 git 实测。
- **验证口径（2026-09-07，docs-only）**：本切片仅改三份文档，不涉及任何代码与测试，无需 pytest/gradle/ruff；`git diff --check` 干净、改动面只含上述三份 docs（本切片本地实测）；本地 commit（信息固定 `docs: backfill M12-03 merge status`），不 push。
- **边界（未做事项，勿视为已完成）**：docs-only 状态回填，不 push、不建 PR、不部署、不打 git tag、不发 GitHub Release；不触网（不访问 GitHub API、不 fetch/pull 远端）、不连接/不写入任何生产 DB/服务、不读取任何真实 key/密钥；M12-03「未跑模拟器/真机、未接真实 provider」边界保持不变，不因合并改写；`production_ready=false` 语义不变，本切片不构成任何 production readiness。

## 前一任务（M12-03 Android 语音能力接入第一切片，PR #47 已合并）

**M12-03 Android 语音能力接入第一切片（实现 + 测试 + 文档，PR #47 已合并）**（分支 `feature/m12-03-android-voice-flow`，基于 `main@506558566ed5c2fe0901f4daf726c9b7627f9eb6`（PR #46 merge commit，本地 git 可验证）；把 Android 语音页从 M12-01 占位页升级为可测试的服务端权威语音陪练第一切片——复杂留给系统和后台，简单留给用户：用户选择试卷后即可开始、继续或结束语音陪练，界面清楚呈现当前状态、当前题、选项、已提交答案、恢复提示和错误降级；「本地已提交、未 push、未开 PR」为实现时点状态，现已随 PR #47 合并收口、PR 与 main CI 实测全绿——见下方合并状态回填；**仍未跑模拟器/真机、未接真实 provider**）：

- **目标**：接入既有服务端语音契约（12 个端点，以 `services/api` 的 voice 路由与其 5 个测试文件为唯一契约来源，禁止重新发明）——`GET /voice/providers`、`POST /voice/sessions`、`GET /voice/sessions?exam_id=`、`GET /sessions/{id}`、`GET /sessions/{id}/resume`、`POST /sessions/{id}/commands`（15 种 FSM 命令）、`POST /sessions/{id}/intents`、`POST /sessions/{id}/answers`、`GET /sessions/{id}/report`、`POST /voice/transcribe`（multipart WAV）、`POST /voice/synthesize`（WAV 字节）、`POST /voice/trace`。状态永远以服务端返回为准：本地 UI 不判分、不缓存答案、不虚构语音结果；读题→读选项→倾听由「播报完成」驱动链式推进，播报失败停在当前状态显示可重试错误；409 经 GET resume 对齐服务端状态后提示；404 清恢复槽。
- **改动面**：仅 `apps/android` 主源码与测试 + 三份文档——新增 `data/remote/VoiceDtos.kt`（DTO，snake_case 对齐服务端 Pydantic）、`data/model/VoiceModels.kt`（领域视图，状态保留服务端 8 状态原词）、`data/VoiceRepository.kt`（VoiceGateway 的 Retrofit 实现，复用 M12-01 认证/BaseUrl/错误映射，不复制第二套 HTTP 基础设施）、`data/local/VoiceResumeStore.kt`（恢复槽：DataStore 只存 session_id/exam_id 两个最小元数据键，语音音频/transcript/答案/判分绝不落本地，源码级守卫锁定）、`voice/WavCodec.kt`（WAV RIFF 纯逻辑，播放参数以 header 实际采样率为准——服务端本地 TTS 为 8kHz）、`voice/AudioEngines.kt`（AudioCaptureEngine/AudioPlaybackEngine 可注入接口 + AudioRecord/AudioTrack 生产实现，失败抛固定脱敏文案，绝不静默假装成功）、`ui/voice/VoiceViewModel.kt` + `ui/voice/VoiceScreen.kt`（Picker/进行中/报告三态 Compose M3 页面，替换删除的 VoicePlaceholderScreen；录音前请求 RECORD_AUDIO 运行时授权，拒绝则诚实降级文本作答）；修改 `AiosApi.kt`（语音端点）、`AppContainer.kt`/`AiosViewModelFactory.kt`（装配）、`AiosApp.kt`（voice tab + voice-paper/voice-session 路由）、`StudyScreen.kt`（试卷卡「语音陪练」入口；已随 2026-12 学习优先改版删除，不入库）、`apps/android/app/src/main/AndroidManifest.xml`（RECORD_AUDIO）；测试新增 6 类 86 项（VoiceViewModelTest 29 / VoiceRepositoryTest 23 / VoiceDtoParsingTest 12 / VoiceResumeStoreGuardTest 3 / WavCodecTest 9 / WavPlaybackSessionTest 10），`testutil/Fakes.kt` 补语音域迷你服务端 fake（内置与服务端 voice_session_fsm 一致的迁移表）与音频引擎 fake。服务端 / Web / infra / workflow 零改动。
- **验证状态（2026-09-07，分支本地口径，Windows 11 + JDK 17 + 本地 Android SDK，PowerShell）**：`apps/android/gradlew.bat testDebugUnitTest lintDebug assembleDebug --rerun-tasks` **BUILD SUCCESSFUL**（44s，55 任务全量执行）——test-results XML 汇总 **256 tests / 0 failures / 0 errors / 0 skipped**（23 个测试类，170→256 新增 86 项），lint **0 error / 19 warning**（依赖版本提示类，与 M12-01/02 基线同构成），产出 `app/build/outputs/apk/debug/app-debug.apk`；`git diff --check` 干净，无构建产物入库。开发与 Codex 四轮验收期间修复的真实缺陷（如实概括，完整过程与锁定测试见 `docs/DEVELOPMENT.md` M12-03 节）：① 测试侧 `VoiceRepositoryTest` 对同一请求双 `server.takeRequest()` 致 worker 挂死，改为一次取请求复用断言——Codex 已用 PowerShell 独立复验；② 播放引擎 write 后立即 stop/release（截断播报且让 question_read/options_read 过早推进服务端 FSM），重写为 `WavPlaybackSession`/`WavPlaybackDriver`（AudioTrack marker=播放头到达终点帧的完成回调，锁定「写完 ≠ 播完」推进条件），`PcmSpec` 暴露并校验 dataOffset/dataBytes 边界（播放从 dataOffset 消费而非硬编码 44，前置 LIST/fact chunk、截断/谎报长度均覆盖）；③ 播放阻塞路径（AudioTrack 创建/PCM 写入/release）曾跑在调用方 Main dispatcher，引擎注入 `CoroutineDispatcher`（默认 Dispatchers.IO）全部移出 Main（stop 立即唤醒同步、停止时刻轨道快照交 IO pause/flush），并以单线程 executor 调度边界测试锁定；端点计数失真修正（目标段与提交信息误写 13 个端点，实际契约 12 个）；④ 全局 `stopRequested` 布尔在「旧 play 阻塞在 write、新 play 顶掉后立即重置标志」的真实线程交错下会让旧会话失去取消语义，重构为每次播放尝试私有的 `Attempt`（独立取消标志 + 完成信号），并以 wait/notify + latch 门控的真实线程测试锁定；`WavCodec.pcmSpec` chunk 遍历改 Long 累加防 Int 溢出（恶意/损坏 WAV 的巨大 chunkSize fail-closed 返回 null，不异常不死循环）；⑤ 新播放顶替旧播放时只取消旧尝试不 pause 旧轨道（旧音频与新播报重叠），改为顶替时对旧尝试自己的轨道快照立即 pause；`requestStop` 先读全局 `activeHandle` 再读 `current` 的两次独立读存在取消/pause 错配竞态，重构为每次尝试私有 `@Volatile` handle 快照并移除全局 `activeHandle`、单次读 `current` 对同一尝试取消并返回其快照——均以真实线程交错测试锁定。
- **边界（未做事项，勿视为已完成）**：**未在模拟器/真机运行**——Compose UI 渲染、AudioRecord/AudioTrack 实机行为、RECORD_AUDIO 运行时授权弹窗、DataStore 真机行为均未验证；**未接真实 provider**——transcribe/synthesize 测试全部走 fake/MockWebServer fixture，不触网；`answers` 端点已在仓储面接入并测试，UI 作答主路径走 `intents`（服务端解析绑定当前题，含糊进澄清不落库）；不读取/不输出任何真实 key/token/password；「不 push、不建 PR、不打 tag、不发 Release（待 Codex 验收后另行收口）」为实现时点约束，现已由 PR #47 合并收口（历史事实不改写，仅注明时序；不打 tag、不发 Release 仍然成立）；`production_ready=false` 语义不变，本切片不构成任何 production readiness。
- **合并状态回填（2026-09-07，Codex 核验口径）**：**PR #47 已合并**（https://github.com/swsgbl/ai-learning-os/pull/47）——标题 `feat(m12-03): add Android voice workflow`，base `main@506558566ed5c2fe0901f4daf726c9b7627f9eb6`，最终 head 分支 `feature/m12-03-android-voice-flow`、head `85fc01e6dc55edf16217c429debb2a21d0bed415`，state MERGED，merged_at `2026-09-06T17:52:22Z`，merge commit `2bbeb072cde1e33660f60fbc742c22951d2704ff`（parents 为 `506558566ed5c2fe0901f4daf726c9b7627f9eb6` 与 `85fc01e6dc55edf16217c429debb2a21d0bed415`，本地 git 可验证）；功能 head tree 与远端 merge tree 均为 `a59b122d62055a05d9d7da7bd6e541be7fbdf211`（内容等价，本地 git 可验证）。PR CI run `34049713374` 四项 SUCCESS（API / Android / Docker / Web）；merge 后 main CI run `34049946924` 四项 SUCCESS（https://github.com/swsgbl/ai-learning-os/actions/runs/34049946924）。远端功能分支 `feature/m12-03-android-voice-flow` 已删除（git ls-remote 无该 ref）。远端事实为 Codex 核验提供，本回填切片不触网。

## 前一任务（M12-02 PR #45 状态回填，已收口）

**M12-02 PR #45 状态回填（docs-only，本地已提交、未 push）**（分支 `docs/m12-02-pr45-status-backfill`，基于本地 `4713aa8ef6dd46325a151e0d6bf07d9a097129a3`——即 PR #45 最终 head（`feat(m12-02): add Android exam workflow`），本地 git 可验证；仅改 `docs/PROJECT_STATUS.md`、`docs/ROADMAP.md`、`docs/DEVELOPMENT.md` 三份文档；事实来源为 Codex 已实测提供的 GitHub/git 数据，本切片不触网）：

- **目标**：M12-02（Android 考试/学习/审阅业务闭环）已随 PR #45 合并收口，本切片把该合并状态如实回填进文档——台账 M12-02 条目降级为「前一任务」并补「合并状态回填」（PR base/最终 head、merged_at、merge commit 与 parents、远端 main merge tree 与 head tree 等价、PR CI 与 merge 后 main CI 两轮 run 实测全绿、远端功能分支删除），删除其「未 push、未开 PR、未合并」占位表述（历史事实不改写，仅注明时序）；「待办任务」清单补 M12-02 收口行；底部「下一任务」由「M12-02 合并收口 + M12 剩余切片」刷新为 M12-03 语音能力接入起步 + 生产证据闭合常设待办；`docs/ROADMAP.md` M12-02 行改为已完成并注明 PR #45 合并、保留未跑模拟器/真机边界；`docs/DEVELOPMENT.md` M12-02 验证状态从「分支完成未合并、未 push、未开 PR」改为 PR #45 已合并、PR/main CI 全绿，保留本地门禁与未跑模拟器/真机事实。
- **改动面**：仅 `docs/PROJECT_STATUS.md`、`docs/ROADMAP.md`、`docs/DEVELOPMENT.md`；Python/Kotlin/TS 工程代码、workflow、infra、测试零改动。
- **事实来源声明**：本条目及下方 M12-02 合并状态回填引用的 PR #45 / 远端 main merge commit / CI run 事实均为 Codex 已实测提供的已验证结果——本切片不触网，Claude 未重新联网核验，不作虚拟；本地可核验部分（回填分支基于 `4713aa8`）已经本地 git 实测。
- **验证口径（2026-09-06，docs-only）**：本切片仅改三份文档，不涉及任何代码与测试，无需 pytest/gradle/ruff；`git diff --check` 干净、改动面只含上述三份 docs（本切片本地实测）；本地 commit（信息固定 `docs: backfill M12-02 merge status`），不 push。
- **边界（未做事项，勿视为已完成）**：docs-only 状态回填，不 push、不建 PR、不部署、不打 git tag、不发 GitHub Release；不触网（不访问 GitHub API、不 fetch/pull 远端）、不连接/不写入任何生产 DB/服务、不读取任何真实 key/密钥；M12-02「未跑模拟器/真机」边界保持不变，不因合并改写；`production_ready=false` 语义不变，本切片不构成任何 production readiness。

## 前一任务（M12-02 Android 考试/学习/审阅业务闭环，PR #45 已合并）

**M12-02 Android 考试/学习/审阅业务闭环（实现 + 测试 + 文档，PR #45 已合并）**（分支 `feature/m12-02-android-exam-flow`，基于 `origin/main@5954862`——即 PR #44（M12-01 状态回填）merge commit，本地 git 可验证；在 M12-01 壳上接入考试域三界面与完整业务闭环；实现主体由上一开发会话完成，本切片收口测试挂死、清理诊断残留、跑通全量门禁并同步文档；「未 push、未开 PR、未合并」为实现时点状态，现已随 PR #45 合并收口、PR 与 main CI 实测全绿——见下方合并状态回填；**仍未跑模拟器/真机**）：

- **目标**：M12 剩余切片第一项「考试/学习业务接入」——学习（试卷列表四态 + 恢复提示）→ 考场（开考/恢复/作答/倒计时/交卷）→ 审阅（报告优先，404 诚实降级）。全部走服务端权威语义：`next_sequence` 只从服务端响应推进（PUT 失败绝不消耗序号，重试沿用同序号走服务端幂等），同步失败先 GET 对齐再重放，倒计时由 `server_end_at` + 时钟推算、归零自动交卷一次，交卷幂等 + 防抖 + 待同步补交；本地只保存 exam_id 一个恢复提示（DataStore，`ExamResumeStoreGuardTest` 源码级锁定），答案/判分绝不本地缓存或本地判定；审阅绝不本地判分，report 404 诚实降级 submission 概要。
- **改动面**：`apps/android` 主源码——新增 `data/ExamRepository.kt`（ExamGateway 的 Retrofit 实现，复用 M12-01 认证链路）、`data/remote/ExamDtos.kt`（papers/exams/submit/submission/report DTO，snake_case 对齐服务端 Pydantic）、`data/model/ExamModels.kt`（领域视图，状态保留服务端原词）、`data/local/ExamResumeStore.kt`、`ui/study/StudyScreen.kt`（已随 2026-12 学习优先改版删除，不入库）+`StudyViewModel.kt`（替换删除的 StudyPlaceholderScreen）、`ui/exam/`（ExamViewModel/ExamScreen/QuestionCard）、`ui/review/`（ReviewViewModel/ReviewScreen）、`ui/common/PlaceholderPage.kt`+`QuestionTypes.kt`；修改 `core/AppError.kt`（新增 CONFLICT 409 kind + 脱敏文案）、`data/RemoteErrors.kt`、`data/remote/AiosApi.kt`（考试端点）、`di/AiosViewModelFactory.kt`（CreationExtras + route 参数注入）、`di/AppContainer.kt`、`ui/AiosApp.kt`（导航图接 study/exam/review）、`ui/voice/VoicePlaceholderScreen.kt`（本机证据，不入库；改用通用占位页）；测试新增 `ExamDtoParsingTest`/`ExamRepositoryTest`/`ExamResumeStoreGuardTest`/`ExamViewModelTest`/`ReviewViewModelTest`/`StudyViewModelTest`，`testutil/Fakes.kt` 补考试域 fake 与 fixtures。`docs/DEVELOPMENT.md`（新增 M12-02 节 + M12-01 节两处口径更新）、`docs/ROADMAP.md`（M12-02 行注记）、本台账条目。服务端 / Web / infra / workflow 零改动。
- **测试调度防挂死约定（本切片核心修复）**：考试 VM 持有 `while + delay` 常驻 ticker，默认 `MainDispatcherRule`（`UnconfinedTestDispatcher()` 各自创建独立 TestScheduler）与 `runTest` 的 scheduler 交互会在收尾阶段挂死。修复约定（`ExamViewModelTest` 文件头注释锁定）：`runTest(mainDispatcherRule.testDispatcher.scheduler)` 让 Main dispatcher 与 runTest 共享同一 TestCoroutineScheduler，且每个用例经 `runExamTest` 包装在测试体内 `finally` 先 `cancel` 全部 `viewModelScope` 再让 runTest 收尾。修复后 ExamViewModelTest 25 用例 2 秒内完成、不再挂死（此前全量测试进程挂死 1m12s+ 无结果 XML 产出）。
- **收口期修复的真实问题（如实记录）**：① 生产 `ExamViewModel` 上一轮加入 drain 连续失败上限时引用了 `MAX_SYNC_RETRIES` 但 companion 未定义（编译错误），补常量=2（PUT 409 → 对齐 → 重放 409 → 停，与测试「savedAnswers ≤ 3」契约一致）；② 生产 `StudyViewModel` 漏了空试卷列表 → `ContentState.Empty` 映射（`StudyState` 自述四态、`ContentStateView` 有 EmptyView 渲染，但 refresh 无条件 Success——空列表会渲染成空白而非空态提示），全量门禁暴露后一行最小修复，`StudyViewModelTest.empty paper list` 即先行证明；③ 测试侧：`FakeExamGateway.saveAnswer` 返回快照丢失请求 examId（fake 内部 session 停留 fixture 默认 id，VM adopt 后 examId 被覆盖、交卷 id 错误——真实服务端 PUT 响应必然是同一考试快照），fake 补 `examId = examId`；`FakeExamGateway` 补 `saveAnswerBehavior` 持久行为钩子（持续拒绝用例此前引用了不存在的成员，编译失败）；`start with stale resume` 用例断言与生产语义矛盾（404 清旧槽后 `startNew` 必然把新考试落槽——与首个用例的 save 断言一致），断言改为槽指向新考试 `exam-new`。诊断残留清理：临时探针 `ExamTickerProbeTest.kt`（工具产物，不入库） 与 `temp/kill-test-workers.ps1`（本机证据，不入库） 确认已不在工作区，无批量杀进程逻辑入库。
- **验证状态（2026-09-06，分支本地口径，Windows 11 + JDK 17 + 本地 Android SDK）**：① 聚焦复跑 `apps/android/gradlew.bat :app:testDebugUnitTest --tests "com.ailearningos.app.ui.ExamViewModelTest"` BUILD SUCCESSFUL（25 用例 0.151s，不挂）；② 完整门禁 `apps/android/gradlew.bat testDebugUnitTest lintDebug assembleDebug --rerun-tasks` **BUILD SUCCESSFUL**（39s，55 任务全量执行）——test-results XML 汇总 **170 tests / 0 failures / 0 errors / 0 skipped**（17 个测试类，其中 M12-02 新增 6 类 67 项），lint **0 error / 20 warning**（与 M12-01 同类依赖版本提示），产出 `app/build/outputs/apk/debug/app-debug.apk`；③ `git diff --check` 干净；提交只含源码/测试/文档，`apps/android/.kotlin/` 等构建产物不入库。
- **边界（未做事项，勿视为已完成）**：**未在模拟器/真机运行**——全部验证为 JVM 单测（MockWebServer 显式绑 loopback / fake gateway / fake 存储），Compose UI 渲染、导航实机行为、Keystore/DataStore 真机行为均未验证；未连接任何真实 API/生产 DB（测试不触网）；「不 push、不建 PR、不打 tag、不发 Release（待 Codex 验收后另行收口）」为实现时点约束，现已由 PR #45 合并收口（历史事实不改写，仅注明时序；不打 tag、不发 Release 仍然成立）；不读取/不输出任何真实 key/token/password；`production_ready=false` 语义不变，本切片不构成任何 production readiness。
- **合并状态回填（2026-09-06，Codex 实测口径）**：**PR #45 已合并**（https://github.com/swsgbl/ai-learning-os/pull/45）——base `main`，最终 head 分支 `feature/m12-02-android-exam-flow`、head `4713aa8ef6dd46325a151e0d6bf07d9a097129a3`（`feat(m12-02): add Android exam workflow`），merged_at `2026-09-06T15:16:55Z`，merge commit `47c553a7d3b0b0bcd31cf35f10270cbd0eff72fc`（parents 为 `5954862ea692a69e47473317786d521b6435e78f` 与 `4713aa8ef6dd46325a151e0d6bf07d9a097129a3`）；远端 main merge commit tree `7f569a06c1b25e1c14a56bbe13cfac05e00bfdde`，与 `4713aa8` 的 tree 完全一致（内容等价）。PR CI run `34041549579` 全绿：API 4m41s、Android 2m03s、Docker 2m23s、Web 1m24s；merge 后 main CI run `34041811291`（headSha `47c553a7d3b0b0bcd31cf35f10270cbd0eff72fc`）success——status=completed、conclusion=success，2026-09-06T15:16:57Z 创建、15:20:55Z 完成。远端功能分支 `feature/m12-02-android-exam-flow` 已删除。远端事实为 Codex 实测提供，本回填切片不触网。

## 前一任务（M12-01 PR #43 状态回填，已收口）

**M12-01 PR #43 状态回填（docs-only，本地未提交）**（分支 `docs/m12-01-pr43-status-backfill`，基于本地 `bef700ebaf25e65d64c1d832663cbb1a8bf45dc7`（parent `79a9fc05f49c66033061c11cb9193c7508ba2272`、tree `2660501632cf6087c520b9a3b42551e6ce21b0ff`——与远端 PR #43 最终 head `5cfe1245` 及合并后 main 的 tree 完全一致，内容等价性本地 git 可验证；merge commit `a33d7bbc342fe20ef6b913eba7ed46e804ce709e` 本地未 fetch，以 Codex 实测为准）；仅改本台账一个文件；事实来源为 Codex 已实测提供的 GitHub/git 数据，本切片不触网）：

- **目标**：M12-01（原生 Android App Shell + API/Auth 基础）已随 PR #43 合并收口，本切片把该合并状态如实回填进台账——M12-01 条目降级为「前一任务」并补「合并状态回填」（PR 标题/base/最终 head、Git Data API 上传与内容等价性、merged_at、merge commit、PR 两轮 CI run（首败 `setup-java@v7` → 修复后全绿）实测起止与耗时、merge 后 main CI run 与 tree 等价、Android 非阻断注解），删除其标题与 CI 条目中「远端重跑待状态回填、不预声明成功」的占位表述、改为实测结论（PR 最终 run 与 main run 全绿），并把其边界中的时序说明改为已由 PR #43 合并收口（历史事实不改写，仅注明时序）；同时更新文件底部——「待办任务」清单补 M10-03~M11-21 与 M12-01 收口行、「下一任务」由 M11-21 基准刷新为 M12 剩余切片（按 `docs/ROADMAP.md`）+ 生产证据闭合常设待办。
- **改动面**：仅 `docs/PROJECT_STATUS.md`（新增本回填条目 + M12-01 条目降级为前一任务并补合并状态回填与时序注记 + 底部「待办任务」与「下一任务」刷新）；Python/Kotlin/TS/infra 工程代码、workflow、测试、其它文档零改动。
- **事实来源声明**：本条目及下方 M12-01 合并状态回填引用的 PR #43 / 远端 main merge commit / CI run 事实均为 Codex 已实测提供的已验证结果——本切片不触网，Claude 未重新联网核验，不作虚拟；本地可核验部分（`bef700e` tree 与远端 PR head/main tree 一致）已经本地 git 实测。
- **验证口径（2026-09-06，docs-only）**：本切片仅改本台账一个文件，不涉及任何代码与测试，无需 pytest/gradle/ruff；改动面核对（git status / diff / diff --check）由 Codex 后续检查执行，本条目不预写其结论。
- **边界（未做事项，勿视为已完成）**：docs-only 台账回填，不 commit、不 push、不建 PR、不部署、不打 git tag、不发 GitHub Release；不触网（不访问 GitHub API、不 fetch/pull 远端）、不连接/不写入任何生产 DB/服务、不读取任何真实 key/密钥；`production_ready=false` 语义不变，本切片不构成任何 production readiness。

## 前一任务（M12-01 原生 Android App Shell + API/Auth 基础，PR #43 已合并）

**M12-01 原生 Android App Shell + API/Auth 基础（实现 + 测试 + CI + 文档，PR #43 已合并）**（分支 `feature/m12-01-android-shell`，基于合并后 main `4b4194091706021e24546575f77d27caad75251c`——即 PR #42（M11-21）merge commit，本地 git 可验证；新增 `apps/android` 原生 Android 工程 + `.github/workflows/ci.yml` android job + `docs/DEVELOPMENT.md` Android 节与本台账条目；实现主体 + 三轮 Codex 返工在 `79a9fc0`，setup-java@v6 修复在其上的 `5cfe1245`（本地对应 `bef700e`，tree 一致）；「本地未提交、不 commit、不 push」与「远端重跑待回填、不预声明成功」均为实现时点状态，现已由 PR #43 合并收口、远端 CI 实测全绿——见下方合并状态回填）：

- **目标**：交付原生 Android App Shell 第一切片——只做壳与认证/API 基础，不做考试/语音/搜索/治理业务。Kotlin + Jetpack Compose Material 3 + Navigation + ViewModel + Retrofit/OkHttp + kotlinx.serialization；单 Activity（`AiosApplication` + `MainActivity`）+ NavHost 五路由：首页（服务健康 + 隐私快照）、学习占位、语音占位、设置与 API 配置、登录；minSdk 26 / compileSdk=targetSdk 36 / Gradle wrapper 8.13（wrapper jar/properties/脚本入库存放）；视觉延续 Web 端纸张+墨绿调色板（#f6f5f1/#fffefb/#0d5b55/#a23d32/#96660a）。占位页只描述未来能力并提供返回首页/设置入口，不虚构功能。
- **改动面**：`apps/android/**`（新增工程：wrapper + `gradle/libs.versions.toml` 版本目录 + `settings.gradle.kts`/`build.gradle.kts`/`gradle.properties`/`.gitignore`；`app/` 按 core/data/di/ui 分层源码 + 103 个 JVM 单测；`local.properties` gitignored 不入库，无任何本机绝对路径入库）；`.github/workflows/ci.yml`（新增 android job 含 wrapper validation）；`services/api/tests/test_workflow_actions_runtime.py`（android job 契约测试 + checkout 计数 3→4）；`docs/DEVELOPMENT.md`（新增「Android 壳工程（M12-01）」节）；本台账条目。services/api 生产代码、apps/web、infra 零改动。
- **架构要点**：手动 DI（`di/AppContainer` + `AiosViewModelFactory`，无第三方 DI）；`ContentState<T>` 四态（Loading/Empty/Error/Success）贯穿界面；`SessionViewModel` 维护会话状态机（Loading/Unavailable/AuthDisabled/Anonymous/Authenticated），经 `ConfigurationBus`（replay=1，事件先于订阅也不丢）订阅地址变更后自动重探；探测**最新请求胜出**——新探测/登出取消在途探测 Job 并递增代际号保护状态写入，旧探测晚完成不得覆盖新结果，取消按 `CancellationException` 收场不误写 `Unavailable`；`AuthRepository` 聚合 `AuthGateway`/`SystemGateway`（登录成功保存 token 再取 /me，/me 失败——含被取消——经 `NonCancellable` 回滚 token 且取消语义原样透传；/me 401 清本地 token，403 抛 `FORBIDDEN` 并保留 token；logout 只清本地并零网络请求）；`ApiProvider` 按 base URL 缓存 Retrofit 实例，token 经内存 `SessionTokenCache`（Mutex 串行化，clear 不被在途 load 复活）注入 OkHttp 拦截器；`data/ui` 层零日志。
- **API/Auth 与安全边界**：Bearer token 经 `KeystoreTokenStore`——AndroidKeyStore AES-256/GCM（密钥不出系统密钥库）加密后，密文 Base64(iv‖ct) 存 DataStore，解密失败 fail-closed（视作未登录并清残留密文）；**token 不允许明文落盘/明文偏好存储**，普通配置（base URL）才走 DataStore 明文（`TokenStorageGuardTest` 源码级守卫锁定：存储形态、零日志、无凭据形态常量）。全链路零静默修整：登录响应 accessToken 不 trim，空值或含任何空白一律 `BAD_RESPONSE` 且不落存储；拦截器不 trim，空白 token 不拼 `Authorization` 头；用户名不 trim——UI 预校验对含首尾空白直接判非法，仓储层原样提交。密码只在登录请求内存中存在，不保存；错误文案统一脱敏（`core/AppError`），不暴露 token、完整 URL 查询串或底层异常细节。base URL 规则（`core/BaseUrlPolicy` + 单测锁定）：存储层读到的原始值不静默修复（首尾/内部空白直接拒绝），拒绝空白/query/fragment/反斜杠/userinfo/控制字符，规范化 scheme、host、默认端口与恰好一个尾部斜杠；debug 只放行 loopback（`localhost`/`127.*`/`10.0.2.2`/`10.0.3.2`/`::1`）或局域网（RFC1918/`.local`/单标签）http，公网 http 拒绝；release（`ALLOW_INSECURE_HTTP=false`）强制 https；错误态可在设置页修正后恢复，不做静默改写。debug 默认 `http://10.0.2.2:8000/`（cleartext 仅 debug manifest）。
- **测试（`apps/android/app/src/test`，103 项，全 JVM 不触网）**：DTO 解析（含未知键容忍/缺字段拒绝）、BaseUrlPolicy 全矩阵（含 release https-only 与规范化）、ApiConfigProvider（默认值/存储层 fail-closed 矩阵：首尾空白/内部空白/query/fragment/userinfo/反斜杠/控制字符、BAD_CONFIG 可恢复）、AuthRepository（MockWebServer：health/auth-status/privacy/login 成功与 401/500/网络失败/token 空白三形态 BAD_RESPONSE 不落存储、username 原样提交、/me 401 清 token 与 403 抛 FORBIDDEN 保留 token、/me 在途取消 NonCancellable 回滚且 CancellationException 透传、Authorization 注入与空白 token 不拼头、logout 零请求）、SessionTokenCache 并发契约（启动恢复/写穿/清理/60 并发串行/确定性复活测试）、ConfigurationBus 回放（先发生后订阅仍收到/折叠/无事件零发射）、token 安全守卫（fake 契约 + 源码扫描）、四个 ViewModel 状态迁移、SessionViewModel 探测并发契约（闸门式 gateway：第一探测挂起在 authEnabled、第二探测完成后才放行旧探测，最终状态以第二个为准、旧结果不覆盖、取消不写 `Unavailable`；登出后放行旧探测不复活 `Authenticated`——Main 换与 runTest 共用 scheduler 的 `StandardTestDispatcher`，续体调度全程确定性）。MockWebServer 显式绑 loopback 并以 `http://127.0.0.1:<port>/` 作为 base URL（部分机器 127.0.0.1 反解为 `kubernetes.docker.internal` 等别名，debug 策略会正确拒绝——修 fixture 而非放宽安全策略）；fixture token 均为显式假值，不在测试输出打印。
- **CI**：`.github/workflows/ci.yml` 新增 `android` job（temurin 17 + `cache: gradle` + `gradle/actions/wrapper-validation@v4` 先于构建，`sh ./gradlew testDebugUnitTest lintDebug assembleDebug --no-daemon`）——`gradlew` 不带可执行位入库存放，统一经 `sh` 调用，跨平台等价且无需 `chmod +x`；不用 lint baseline 掩盖问题。既有 workflow 契约测试 `test_workflow_actions_runtime.py` 已同步：checkout 计数 3→4，并新增 android job 契约（setup-java 恰一处且 Java 17 且钉 v6、wrapper validation 恰一处且 v4 且先于 gradlew 步骤、门禁恰含三任务且无 baseline）。**远端 CI 状态（如实记录）**：首次远端 run `34034480478` 的 android job 失败——`actions/setup-java@v7` 不存在（上游 actions/setup-java 当前真实最高主版本为 v6，git ls-remote 与 GitHub releases/latest 双重确认；本地无法发现是因为 GitHub Actions 引用只在远端解析）；已改为 `setup-java@v6` 并新增契约测试钉 v6 防 v7 回归，修复后 PR 最终 run 与 merge 后 main run 实测全绿（见下方合并状态回填）。
- **验证状态（2026-09-06，Codex 三轮审查返工后，分支本地口径，Windows 11 + JDK 17 + 本地 Android SDK）**：① `apps/android/gradlew.bat testDebugUnitTest lintDebug assembleDebug --rerun-tasks` **BUILD SUCCESSFUL**——**103 tests / 0 failures / 0 errors**（test-results XML 汇总，11 个测试类），lint 0 error（20 warning，均为依赖版本提示 NewerVersionAvailable/GradleDependency、DataExtractionRules、ObsoleteSdkInt、ModifierParameter 与三方 library lint registry 过期提示，不涉本机路径），产出 `app/build/outputs/apk/debug/app-debug.apk`。② workflow 契约 `pytest services/api/tests/test_workflow_actions_runtime.py -q` **13 passed**（setup-java 改钉 v6 并新增防 v7 回归契约后的聚焦复跑实测）。③ 首次构建从 Google Maven/Maven Central 下载了本机未缓存的依赖（retrofit/okhttp/datastore/navigation/kotlinx-serialization 等），两仓库均可达，无失败。④ 返工修复记录（Codex 审查提出，全部已落地并有测试锁定）：存储层去 trim fail-closed、ConfigurationBus replay=1、BrandStyle letterSpacing 0.sp、SessionTokenCache Mutex 化、401/403 区分、username/token 全链路不静默 trim、login /me 取消 NonCancellable 回滚、CI wrapper validation 与契约测试、SessionViewModel refresh 最新请求胜出（取消在途探测 + 代际号写入保护 + 登出作废在途探测，新增 2 项闸门式确定性并发测试）。⑤ 初版实现中的真实缺陷（如实记录）：`BaseUrlPolicy.normalize` 对已带尾部斜杠输入曾产出 `//`、存储层曾静默 trim、SharedFlow 无 replay、SessionTokenCache 无互斥、403 曾误清 token、用户名曾双重 trim、拦截器曾 trim token、refresh 曾每调用另起协程无最新胜出保护（旧探测晚完成可覆盖新地址/新会话状态）——均由单测先行或同步锁定修复。`git diff --check` 干净。
- **边界（未做事项，勿视为已完成）**：不连接任何真实 API/生产 DB，不运行任何真实 provider 冒烟（网络交互全部 MockWebServer/fake，测试不触网）；未在模拟器/真机运行（Keystore 加解密行为只有 JVM 源码级守卫与单测，未做真机验证）；不 commit、不 push、不建 PR、不打 git tag、不发 GitHub Release——该约束在实现时点为真，现已提交 `79a9fc0` 并推送为 PR #43 送审并合并收口（历史事实不改写，仅注明时序）；不读取/不输出任何真实 key/token/password/完整 DB URL/endpoint；不部署、不启停服务、不执行生产迁移/治理/锚定/restore；`production_ready=false` 语义不变，本切片不构成任何 production readiness。
- **合并状态回填（2026-09-06，Codex 实测口径）**：**PR #43 已合并**——PR 标题 `feat: add Android shell foundation`，base `main@4b4194091706021e24546575f77d27caad75251c`，最终 head 分支 `feature/m12-01-android-shell`、head `5cfe1245dc456fd8a318e1eb30f50ad850b0052f`，merged=true，merged_at `2026-09-06T13:18:34Z`，merge commit `a33d7bbc342fe20ef6b913eba7ed46e804ce709e`。实现主体 `79a9fc0` 先推送；首次 PR CI run `34034480478` Web/API/Docker pass、Android 因 `actions/setup-java@v7` 不存在失败；修复（`setup-java@v6` + 防回归契约）因普通 push 连续 443 失败，经 GitHub Git Data API 上传为 `5cfe1245`，远端最终 tree `2660501632cf6087c520b9a3b42551e6ce21b0ff` 与本地 `bef700ebaf25e65d64c1d832663cbb1a8bf45dc7` 的 tree 完全一致（内容等价本地 git 可验证）。最终 PR CI run `34035393139` success（2026-09-06T13:12:34Z 创建、13:18:14Z completed）：Android job `101492397960` pass 13:12:37Z→13:18:13Z（约 5m36s，`setup-java@v6` 与 wrapper validation 均成功）、Docker `101492398022` pass（约 2m27s）、Web `101492398063` pass（约 1m21s）、API `101492398107` pass（约 3m50s）。merge 后 main CI run `34035701518` success（head `a33d7bbc`，13:18:36Z 创建、13:23:57Z completed）：Web `101493249760` pass（1m19s）、Docker `101493249644` pass（2m28s）、API `101493249768` pass（3m46s）、Android `101493249798` pass（5m16s）；main tree 同为 `2660501632cf6087c520b9a3b42551e6ce21b0ff`（与 PR head tree 一致）。main Android 仅有非阻断注解：`gradle/actions/wrapper-validation@v4` 目标 Node20 已弃用并被 runner 强制 Node24，构建仍成功。远端事实为 Codex 实测提供，本回填切片不触网。

## 前一任务（M11-21 PR #41 状态回填，已收口）

**M11-21 PR #41 状态回填（docs-only，本地未提交）**（分支 `docs/m11-21-pr41-status-backfill`，基于远端 main merge commit `8901f9f37f121c79b3fd39c47b5c652175d797d4`——即 PR #41（M11-20）merge commit；仅改本台账一个文件；事实来源为 Codex 已实测提供的 GitHub/git 数据，本切片不触网）：

- **目标**：M11-20（生产证据目录只读索引器 evidence-inventory）已随 PR #41 合并收口，本切片把该合并状态如实回填进台账——M11-20 条目降级为「前一任务」并补「合并状态回填」（PR 标题/head 分支/head commit、merged_at、merge commit 与 parents/tree、Git Data API 上传与内容等价性、误建分支处置、PR/main 两轮 CI run 实测起止与耗时、merge diff），并把其标题与边界中「本地未提交、不 commit、不 push」的时序说明改为实现时点为真、现已由 PR #41 收口（历史事实不改写，仅注明时序）；同时刷新「下一任务」——只读证据盘点工具链与台账均已收口，下一步不再由 agent 虚构生产通过，而是等待运维显式授权后推进四类真实证据闭合。
- **改动面**：仅 `docs/PROJECT_STATUS.md`（新增 M11-21 当前任务条目 + M11-20 条目降级为前一任务并补合并状态回填与时序注记 + 刷新「下一任务」段）；Python/TS/infra 工程代码、workflow、测试、其它文档零改动。
- **事实来源声明**：本条目及下方 M11-20 合并状态回填引用的 PR #41 / 远端 main merge commit / CI run / merge diff 事实均为 Codex 已实测提供的已验证结果——本切片不触网，Claude 未重新联网核验，不作虚拟。
- **验证口径（2026-09-06，docs-only）**：本切片仅改本台账一个文件，不涉及任何代码与测试，无需 pytest/ruff；改动面核对（git status / diff / diff --stat / diff --check）由 Codex 后续检查执行，本条目不预写其结论。
- **边界（未做事项，勿视为已完成）**：docs-only 台账回填，不 commit、不 push、不建 PR、不部署、不打 git tag、不发 GitHub Release；不触网（不访问 GitHub API、不 fetch/pull 远端）、不连接/不写入任何生产 DB/服务、不读取任何真实 key/密钥；四类生产证据的真实闭合（治理批次生产执行、0027 生产建链与锚定、真实 provider 冒烟、审批与发布窗口）仍待运维显式授权与人工执行，agent 不得代行；`production_ready=false` 语义不变，本切片不构成任何 production readiness。

## 前一任务（M11-20 生产证据目录只读索引器 evidence-inventory，PR #41 已合并）

**M11-20 生产证据目录只读索引器 evidence-inventory（实现 + 测试 + 文档，PR #41 已合并）**（分支 `feature/m11-20-evidence-inventory`，基于合并后 main `a3373f30e3e4b195caf1e47fc3cb9965988e7ad5`——即 PR #40（M11-19）merge commit，本地 git 可验证；新增 `services/api/app/ops/evidence_inventory.py` + `services/api/tests/test_evidence_inventory.py` + `app/ops/cli.py` 注册子命令 + DEVELOPMENT.md 新节与本台账条目；「本地未提交、不 commit、不 push」为实现时点状态，现已由 PR #41 合并收口——见下方合并状态回填）：

- **目标**：M11-18 的 production-evidence-gap 要求一个完整 cutover evidence 目录，而本机证据分散（`artifacts/m11-02/cutover-evidence` 是隔离 fixture/模板脚手架、`artifacts/m11-11` 只有 preflight/backup 碎片、`docs/evidence` 有历史汇总），人工判断易误判。本切片新增 `python -m app.ops.cli evidence-inventory --evidence-dir <DIR> [--evidence-dir <DIR> ...] [--output <artifacts/temp路径>] [--json]`：对一或多个本地目录做只读 inventory——逐文件列出 name/相对路径/size/SHA-256/mtime/分类/适用性，按目录与总体汇总 13 步覆盖/缺失、重复 sha256、可解析计数，把「目录里到底有什么、能否适用生产、缺什么」机器化、脱敏化。
- **复用而非重实现**：13 步清单直接复用 `cutover_rehearsal.STEPS`/`STEP_IDS`/`ANCHOR_COMPANION_FILE`（文件名映射测试交叉锁定，不重新定义）；敏感键扫描复用 `evidence_kit.find_sensitive_key`（只报布尔）、最终 manifest 整体过 `scrub_sensitive` 纵深防御、输出路径护栏复用 `legacy_papers.is_safe_artifact_path`、原子写复用 CLI 共享 `_write_report_atomic`——本工具不替代 cutover-rehearsal 的 13 步放行判定（coverage 只看 root 顶层是否存在精确证据文件名——与 rehearsal 只消费 `root/<evidence_file>` 的口径一致，嵌套同名文件列入 inventory 但不推进覆盖；与 pass/pending/blocked 结论无关，manifest 附 scope_note 声明）。
- **改动面**：`services/api/app/ops/evidence_inventory.py`（新增模块：分类/适用性/declared 白名单提取 + 递归枚举 symlink 与枚举错误（os.walk onerror）双 fail-closed + 显示名脱敏（SAFE_DISPLAY_FILENAMES 白名单 + [redacted]）+ 目录与总体汇总 + 人类摘要）+ `services/api/app/ops/cli.py`（`_run_evidence_inventory` handler + argparse 注册 `--evidence-dir`（可重复）/`--output`/`--json` + main 分发）+ `services/api/tests/test_evidence_inventory.py`（新增测试 46 项）+ `docs/DEVELOPMENT.md`（新增「生产证据目录只读索引器 evidence-inventory（M11-20）」节：定位/命令/分类/适用性/白名单元数据与显示名脱敏/安全边界/fixture 与 production-like 与真实生产区别）+ 本台账条目。TS/infra/workflow 零改动。
- **输出语义（诚实口径）**：文件分类六值白名单（cutover_step_evidence/cutover_template/production_preflight/backup_manifest/audit_anchor_copy/other，按序判定）；适用性只有三值——模板一律 `not_applicable`、目录顶层 README.md 明确含「隔离 fixture」声明（≤1MB UTF-8）时该目录非模板条目 `isolation_fixture`（目录 summary 记录依据）、其余一律 `unverified`，**绝无 `production_verified`**（源码守卫 + 行为断言锁定）；顶层固定 `production_ready=false` 与 isolation/no_execution/scope notes、`exit_code=0`（inventory 没有失败语义——缺什么是清单内容，不是命令失败）。零内容回显：只按字节计算 SHA-256/size/mtime（分块哈希），不回显正文与绝对路径（目录以 `#N` 编号）；**显示名脱敏**——文件名/相对路径本身可能携带业务 ID、key/token/password，只有 root 顶层的「已知精确安全文件名」白名单（`SAFE_DISPLAY_FILENAMES`：13 步证据文件 + 锚副本 + README.md）原样显示，未知文件名与任何嵌套路径（父目录名未证明安全）一律 `[redacted]`，重复 sha256 组的 paths 同口径，内部排序/hash/coverage 用真实相对路径但显示字段必须安全；已知分类 `.json`（工具产物，不入库） 才解析为 object 并提取极小 `declared` 白名单（step/phase/result 仅受控枚举、schema_version 仅安全标量模式、布尔仅真布尔、时间仅 ≤64 字符合法 ISO——不匹配一律 null，不输出解析错误文本/业务 ID/标题/正文/URL/endpoint/key/token）；敏感键只报布尔；未知/非 JSON/模板/锚副本不解析内容；超 1MB 的已知类别文件只哈希（`parse_status=skipped_size`，database.json 这类大文件）。
- **护栏（实现内建，测试锁定）**：每个 `--evidence-dir` 必须已存在、为真目录、非 symlink，递归枚举遇到任何 symlink 文件/目录（含 dangling）一律 fail-closed exit 2、绝不跟随，**目录枚举本身失败（不可读/访问被拒绝的子目录）同样 fail-closed**——`os.walk` 显式提供 `onerror`，枚举错误转 `EvidenceInventoryInputError`（exit 2、不写输出文件、不打印盘点结论，monkeypatch 模拟枚举错误锁定「无部分报告」）；同一目录不得重复传入、目录间不得互相嵌套（`resolve` + `os.path.normcase` 归一，Windows 大小写不构成绕过）；`--output` 必须位于 gitignore 的 artifacts/temp、任何已存在路径组件 symlink 拒绝、已存在非常规文件拒绝、不得位于任一证据目录内或等于任一目录根——输出护栏先于任何目录枚举（冲突形态下零枚举，monkeypatch 锁定）；原子写失败旧文件字节原样、无 `.tmp` 残留、不打印盘点结论；`--json` 时 stdout 纯 JSON、提示走 stderr。
- **测试（`test_evidence_inventory.py` 46 项）**：CLI 注册/分发/无 --yes/必填、m11-02 形态（README 声明 + 模板 + step 文件）不会被当生产（isolation_fixture/not_applicable、production_ready 仍 false、适用性三值枚举无 production_verified、模板显示名 [redacted] 而安全名可读）、m11-11 形态（preflight 白名单解析 + backup manifest + database.json 只哈希）、README 无 marker/超限不认定、六类分类矩阵（含显示名白名单/redacted 断言）、declared 白名单正反用例（毒化值全 null、安全标量透出）、敏感键只报布尔零回显、元数据与独立 hashlib/stat 一致、多目录汇总与 13 步 `cr.STEPS` 交叉锁定、**嵌套同名 step 文件列入 inventory 但不推进覆盖**、跨目录重复 sha256 组、exact allowlist schema（顶层/summary/roots/files/declared/cutover_steps/duplicate 组七层键集合）、非 JSON 无错误文本、symlink（root/树内文件与目录）、**枚举错误 onerror fail-closed（monkeypatch 模拟 os.walk onerror：build 层转 InputError + CLI 层 exit 2 且零部分报告文件/零盘点结论）**、重复与嵌套 root、输出越界/目录内/`..` 折叠/Windows 大小写/symlink 文件与中间组件/已存在目录、护栏先于枚举、原子写（stdout 与文件一致/写失败旧字节保留）、敏感 marker 三面零泄漏（**内容 marker 与文件名/父目录名 marker 两种形态**——后者锁定显示名脱敏：白名单元数据可读性保留、重复组 paths 同口径）、输出零绝对路径、只读性（字节与 mtime 不变）、源码守卫（零 env/DB/网络/subprocess/asyncio、import 面恰为三个共享层 + 标准库、parser 块无 --yes）。
- **背景结论记录（Codex 已实测，2026-09-06，只读口径）**：对 `artifacts/m11-02/cutover-evidence` 只读运行 production-evidence-gap 的结论为 `overall=blocked`（governance=pending、audit-chain=blocked、provider-smoke=not_executed、approval=not_executed），且该目录 README 自声明隔离 fixture——**不代表真实生产通过**，本切片工具化该判断而非改变它。
- **验证状态（2026-09-06，Codex 审查返工后，分支本地口径，repo 根 `.venv`，未设置 DB 环境变量）**：① 聚焦 + 关联回归 `python -m pytest tests/test_evidence_inventory.py tests/test_production_evidence_gap.py tests/test_cutover_rehearsal.py tests/test_cutover_evidence_pack.py tests/test_release_readiness.py -q` **266 passed in 2.77s**（本切片 46 项——含 Codex 首轮审查三阻断项的返工新增 4 项：枚举错误 onerror fail-closed（build 层 + CLI 层零部分输出）、嵌套同名 step 文件不推进覆盖、文件名/父目录名敏感 marker 三面零泄漏与显示名脱敏）；② services/api 全量 `python -m pytest -q` **1627 passed / 82 skipped in 178.95s**（数据库门控用例按当前无 DB 环境跳过）；③ `python -m ruff check .`（services/api）全绿；④ `git diff --check` 干净；⑤ 真实双目录只读冒烟 `artifacts/m11-02/cutover-evidence + artifacts/m11-11` exit 0，输出 `#1=28 files / 8/13 steps / declared_isolation_fixture`、`#2=8 files / 0/13 steps / unknown-unverified`、总体 `production_ready=false`。
- **边界（未做事项，勿视为已完成）**：本切片只交付**只读索引器**——不连接数据库、不调用 API、不访问网络、不读取任何环境变量、不运行任何 provider 冒烟、不执行任何迁移/治理/锚定/备份/部署/启停/发布/回滚（无 `--yes` 执行形态）；不读取/不输出任何 key/token/password/完整 DB URL/endpoint；gitignored artifacts 产物不入 git；“不 commit、不 push、不建 PR、不打 git tag、不发 GitHub Release”为实现时点状态，现已由 PR #41 合并收口；`production_ready=false` 语义不变，本切片不构成任何 production readiness。
- **合并状态回填（2026-09-06，Codex 实测口径）**：**PR #41 已合并**——PR 标题 `feat: add evidence inventory tooling`，head 分支 `feature/m11-20-evidence-inventory-exact`，head `7e0eb5327b41b1ef8d12bb7bd1f7da40cb9f0cf1`，merged_at `2026-09-06T07:52:51Z`；远端 main merge commit `8901f9f37f121c79b3fd39c47b5c652175d797d4`，parents 为 `a3373f30e3e4b195caf1e47fc3cb9965988e7ad5` 与 `7e0eb5327b41b1ef8d12bb7bd1f7da40cb9f0cf1`，merge tree `4b8ff4ce806de5f9e5aa5c71df991aa0d678f064`，与本地实现提交 `e205a23b795bebdba00cffd6eb42a6ef0d8b84e4` 的 tree 完全一致；merge diff 为 5 files changed, 2062 insertions(+), 2 deletions(-)。普通 push 连续 443 reset 后经 GitHub Git Data API 上传内容等价提交；误建 CRLF 不等价分支未使用、不进入验收链。PR run `34020146327` success：Web 07:49:24Z→07:50:39Z（1m15s）、Docker 07:48:49Z→07:51:19Z（2m30s）、API 07:48:49Z→07:52:37Z（3m48s）；main run `34020325984` success：Web 07:52:56Z→07:54:12Z（1m16s）、Docker 07:52:56Z→07:55:25Z（2m29s）、API 07:52:56Z→07:56:47Z（3m51s）。远端事实为 Codex 实测提供，本回填切片不触网。

## 前一任务（M11-19 PR #39 状态回填，PR #40 已合并）

**M11-19 PR #39 状态回填（docs-only，PR #40 已合并）**（分支 `docs/m11-19-pr39-status-backfill`，基于本地 `337fc8bea3244e6d34e82ec77a265eef588c8030`——即 M11-18 内容等价提交（parent 为 PR #38 merge commit `dd982a9e803ccc37e11583320962d80b64d2729d`、tree=`67da9232a0d051cfe417f2eb4682cc73f99d9af4`，与远端 PR #39 head `10e1a80bea427844f293d9e82973a457d82853f7` tree 完全一致，本地 git 可验证；远端提交系普通 push 连续 443 reset 后经 GitHub Git Data API 上传，见下方 M11-18 合并状态回填）；仅改本台账一个文件；「本地未提交、不 commit、不 push」为实现时点状态，现已由 PR #40 合并收口——见下方合并状态回填）：

- **目标**：M11-18（生产证据缺口清单 production-evidence-gap）已随 PR #39 合并收口，本切片把该合并状态如实回填进台账——M11-18 条目降级为「前一任务」并补「合并状态回填」（PR 标题/head/merged_at、Git Data API 上传与内容等价性、远端 main merge commit 与 parents/tree、PR/main 两轮 CI run 实测与耗时），并把其标题与边界中「本地未提交、不 commit、不 push」的时序说明改为实现时点为真、现已由 PR #39 收口（历史事实不改写，仅注明时序）；同时刷新「下一任务」——缺口梳理工具已交付合并，改为以 production-evidence-gap 面向真实证据目录出清单并逐项推进四类生产证据的真实闭合。
- **改动面**：仅 `docs/PROJECT_STATUS.md`（新增 M11-19 当前任务条目 + M11-18 条目降级为前一任务并补合并状态回填与时序注记 + 刷新「下一任务」段）；Python/TS/infra 工程代码、workflow、测试、其它文档零改动。
- **事实来源声明**：本条目引用的 PR #39 / 远端 main merge commit / CI run 事实均为 Codex 已实测提供的已验证结果——本切片不触网，Claude 未重新联网核验，不作虚拟；本地仅以 git 对象读取核实 `337fc8b` 的 parent/tree 与远端事实的等价关系（纯本地操作）。
- **边界（未做事项，勿视为已完成）**：不触网（不访问 GitHub API、不 fetch/pull 远端）、不连接/不写入任何生产 DB/服务、不读取任何真实 key/密钥；不 commit、不 push、不建 PR、不打 git tag、不发 GitHub Release、不部署；四类生产证据的真实闭合（治理批次生产执行、0027 生产建链与锚定、真实 provider 冒烟、审批与发布窗口）仍待运维显式授权与人工执行，agent 不得代行；`production_ready=false` 语义不变，本切片不构成任何 production readiness。
- **验证状态（2026-09-06，本地 docs-only 口径）**：① `git diff --check` 干净（无空白错误）；② `git status --short` 与 `git diff --stat` 确认改动面恰为本台账一个文件；无代码改动，无需 pytest/ruff。
- **合并状态回填（2026-09-06，本地 git 对象核实口径）**：**PR #40 已合并**——远端 main merge commit `a3373f30e3e4b195caf1e47fc3cb9965988e7ad5`（本地 git 可验证：parents 为 `e44763a938b3b95bcc296b5ec1750ff7d1ed1b50`（main，即 PR #39 merge commit）与 `e0e276624273b75028b66ec9507958ff38cf51d3`（分支 head，标题 docs: backfill production evidence gap rollout，parent 即 main `e44763a`），merge tree `51ea37bd01d8dc0f6fe6e8ab4dd14b7aa7bcf68d` 与分支 head tree 完全一致——合并未引入额外差异；改动恰为 `docs/PROJECT_STATUS.md` +13/-2（docs-only）。PR/main 两轮 CI run 实测明细未在本切片回填（本切片不触网，不作虚拟）；M11-20 分支即基于该合并后 main 创建。

## 前一任务（M11-18 生产证据缺口清单 production-evidence-gap，PR #39 已合并）

**M11-18 生产证据缺口清单 production-evidence-gap（实现 + 测试 + 文档，PR #39 已合并）**（分支 `feature/m11-18-production-evidence-gap`，基于合并后 main `dd982a9e803ccc37e11583320962d80b64d2729d`——即 PR #38（M11-17）merge commit，本地 git 可验证；新增 `services/api/app/ops/production_evidence_gap.py` + `services/api/tests/test_production_evidence_gap.py` + `app/ops/cli.py` 注册子命令 + DEVELOPMENT.md 新节与本台账条目；「本地未提交、不 commit、不 push」为实现时点状态，现已由 PR #39 合并收口——见下方合并状态回填）：

- **目标**：台账「下一任务」要求的四类生产前置证据缺口梳理工具化——`python -m app.ops.cli production-evidence-gap --evidence-dir <DIR> [--output <artifacts/temp路径>] [--json]` 把 cutover-rehearsal（M10-15）的只读评估结果聚合为逐类缺口清单（governance：legacy-papers/draft-ownership；audit-chain：audit-chain-verify/anchor；provider-smoke：search/cloud-voice/llm 三冒烟；cutover-approval），回答「离实际生产切换还差哪几块证据」。只读梳理，不执行任何生产操作。
- **复用而非重实现**：`build_production_evidence_gap` 恰调用一次 `run_cutover_rehearsal`（测试锁定），步骤状态与 reason/next_action 全部复用其白名单提取——本工具不重新解析证据文件、不重复实现证据 schema 校验（模块源码不含 load_json_object/req_*/find_sensitive_key 等装载校验原语，import 面恰为 cutover_rehearsal/evidence_kit/legacy_papers + 标准库，源码级守卫锁定）；证据目录护栏（symlink/非常规目录拒绝）同样复用 rehearsal。
- **改动面**：`services/api/app/ops/production_evidence_gap.py`（新增模块：四类 CategorySpec 静态登记 + 状态聚合 + 输出护栏 + 人类摘要）+ `services/api/app/ops/cli.py`（`_run_production_evidence_gap` handler + argparse 注册 `--evidence-dir`/`--output`/`--json` + main 分发，复用共享 `_write_report_atomic`）+ `services/api/tests/test_production_evidence_gap.py`（新增测试 48 项）+ `docs/DEVELOPMENT.md`（新增「生产证据缺口清单 production-evidence-gap（M11-18）」节：定位/命令/类别矩阵/输出语义/状态聚合/安全边界/后续真实运维动作）+ 本台账条目。TS/infra/workflow 零改动。
- **输出语义与诚实聚合**：每类固定白名单 11 字段（category/title/basis/status/gap/covered_steps/existing_tools/missing_evidence/operator_actions/agent_safe_actions/authorization_required）；covered_steps 每项仅 step/status/reason/next_action、missing_evidence 每项仅 step/status（exact allowlist 测试锁定顶层/source/类/步四层键集合）。状态聚合：类别内全部步骤 pass 才 pass，有 blocked 优先 blocked（rehearsal 的 malformed/tampered/fail 已统一映射 blocked，透传即可），否则 pending，否则 not_executed——绝不把部分通过伪装成 pass，跨类组合同理（一类 blocked + 一类 pending => overall=blocked）。`production_ready` 恒为 `false` 并附 note 声明缺口清单不构成生产放行（全 pass 时 exit 0 只说明四类无缺口）；source.steps_covered=8/steps_total=13 如实透出聚焦视图（四类全 pass 不代表 13 步全 pass，完整时间线以 rehearsal manifest 为准）。
- **护栏（实现内建，测试锁定）**：`--output` 必须位于 gitignore 的 artifacts/temp（复用 `is_safe_artifact_path`）、任何已存在路径组件（含自身）是 symlink 即拒绝、已存在且不是常规文件拒绝、不得位于证据目录内或等于证据目录（`resolve` + `os.path.normcase` 归一，Windows 大小写/`..` 折叠不构成绕过）——输出护栏先于任何证据内容读取（冲突形态下 rehearsal 零调用，monkeypatch 锁定）；落盘复用 CLI 共享原子写（失败旧文件字节原样、无 `.tmp` 残留、不打印缺口结论）。零敏感：来自 rehearsal 的 reason/next_action 逐字段过 `scrub_sensitive` 纵深防御；静态指引文本是代码内字面量零敏感、不经运行时 scrub（通用 scrub 会按敏感**键名**模式把 `authorization_required` 白名单字段误抹成占位符——分层 scrub 的原因，测试锁定 authorization_required 原文透出）；生产 marker（paper ID/密码/key/token）在 JSON/人类摘要/输出文件三面零泄漏；证据文件字节在运行（含 --output 落盘）前后不变。
- **安全边界（源码级守卫）**：模块零 `os.environ`/getenv/DB/网络/subprocess/asyncio 引用；不连接数据库、不调用 API、不访问网络、不读取任何环境变量；不执行任何迁移/治理/锚定/备份/部署/启停/发布/回滚、不运行任何 provider 冒烟——命令没有 `--yes` 执行形态，是纯汇总器；operator_actions 全部指向运维人工动作，agent_safe_actions 仅只读/本地文件动作，authorization_required 逐类声明真实 key/生产连接/--yes/审批必须运维显式授权。
- **测试（`test_production_evidence_gap.py` 48 项）**：CLI 注册/分发/无 --yes、类别矩阵与 rehearsal `STEP_IDS` 交叉锁定（四类 8 步无重叠）、状态聚合参数化矩阵（9 形态）、四类映射形态（全 pass/空目录/治理 pending/敏感键 blocked/链 invalid/冒烟 fail/缺审批 not_executed/跨类 blocked 优先 pending）、exact allowlist schema（顶层/source/类/covered_steps/missing_evidence 五层键集合精确）、`production_ready` 恒 false（全 pass fixture 下仍 false 且摘要含 production_ready=false（固定））、路径护栏（越界/证据目录内/`..` 折叠与 Windows 大小写变体/symlink 文件与中间组件/已存在目录）、护栏先于证据读取（rehearsal 零调用）、原子写（stdout 与文件一致/写失败旧字节保留无 .tmp 不打印结论）、零敏感三面 marker 扫描（含敏感键证据值不回显）、只读性（输入字节不变）、源码守卫（零 env/DB/网络、import 白名单、不含校验原语、parser 块无 --yes）、`--json` stdout 纯 JSON、build 恰调用一次 rehearsal、covered 状态与独立 rehearsal 运行逐步一致、`--evidence-dir` 目录护栏复用。
- **验证状态（2026-09-06，分支本地口径，repo 根 `.venv`）**：① 聚焦 + 关联回归 `python -m pytest tests/test_production_evidence_gap.py tests/test_cutover_rehearsal.py tests/test_release_readiness.py tests/test_provider_smoke_evidence.py tests/test_governance_evidence.py tests/test_cutover_evidence_pack.py -q` **399 passed in 3.05s**（其中本切片新增 48 项）；② `python -m ruff check .`（services/api）全绿；③ `git diff --check` 干净；④ `git status --short` 确认改动面恰为 4 文件 + 本台账（2 新增 3 修改），无其它文件。
- **边界（未做事项，勿视为已完成）**：本切片只交付**只读缺口清单工具**——不执行任何生产操作（不迁移、不治理、不锚定、不备份、不部署、不启停、不发布、不回滚、不运行任何 provider 冒烟），不触碰任何真实 key/生产连接；四类缺口的真实闭合（治理批次生产执行、0027 生产建链与锚定、真实 provider 冒烟、审批与发布窗口）仍待运维显式授权与人工执行，本工具的 operator_actions 仅作行动指引；不 commit、不 push、不建 PR、不打 git tag、不发 GitHub Release（待 Codex 验收后收口）；不触网、不连接/不写入任何生产 DB/服务；`production_ready=false` 语义不变，本切片不构成任何 production readiness。
- **合并状态回填（2026-09-06）**：**PR #39 已合并**（https://github.com/swsgbl/ai-learning-os/pull/39，标题 feat: add production evidence gap manifest，state=merged，merged_at=2026-09-06T04:25:07Z）。远端 PR head 为 `10e1a80bea427844f293d9e82973a457d82853f7`：普通 `git push` 连续 443 reset 后，远端提交改经 GitHub Git Data API 上传，与本地提交 `337fc8bea3244e6d34e82ec77a265eef588c8030` 内容 tree 完全一致（`67da9232a0d051cfe417f2eb4682cc73f99d9af4`，本地 git 可验证）。远端 main merge commit `e44763a938b3b95bcc296b5ec1750ff7d1ed1b50`（常规 merge，父母为 `dd982a9e803ccc37e11583320962d80b64d2729d`（main）与 `10e1a80bea427844f293d9e82973a457d82853f7`（PR head），tree=`67da9232a0d051cfe417f2eb4682cc73f99d9af4`——与本地分支内容 tree 相同，合并未引入额外差异；本地分支基线为 `337fc8b`，其历史上不包含远端 main 的该 merge commit，本地 main 未同步之，此处仅记录远端事实）。CI 两轮实测均 success：PR run `34011257648`（head=`10e1a80…`）——Web 1m14s、Docker 2m29s、API 3m28s；main run `34011450795`（head=`e44763a…`）——Web 1m18s、Docker 2m27s、API 4m38s。以上远端事实为 Codex 实测提供（M11-19 回填切片不触网，未由 Claude 重新联网核验）；上文「验证状态」的测试/静态检查数字仍为 M11-18 实现时点本地口径，历史不改写。

## 前一任务（M11-17 PR #37 状态回填，PR #38 已合并）

**M11-17 PR #37 状态回填（docs-only，PR #38 已合并）**（分支 `docs/m11-17-pr37-status-backfill`，基于合并后 main `0f35f499118c183bb3a5a6b7b328a20fd69cda32`——即 PR #37（M11-16）merge commit；仅改本台账一个文件；「本地未提交、不 commit、不 push」为实现时点状态，现已由 PR #38 合并收口——见下方合并状态回填）：

- **目标**：M11-16（provider 冒烟证据导出与聚合）已随 PR #37 合并收口，本切片把该合并状态如实回填进台账——M11-16 条目降级为「前一任务」并补「合并状态回填」（PR 标题与 head、merge commit 与 parents、合并后 main tree、PR/main 两轮 CI run 实测与耗时），并把其标题与边界中「本地未提交/不 commit、不 push」的时序说明改为实现时点为真、现已由 PR #37 收口（历史事实不改写，仅注明时序）；同时刷新「下一任务」——删除陈旧的 M10-04 治理口径（治理工具与审计哈希链均已交付合并），改为实际生产落地前置检查的证据缺口梳理。
- **改动面**：仅 `docs/PROJECT_STATUS.md`（新增 M11-17 当前任务条目 + M11-16 条目降级为前一任务并补合并状态回填与时序注记 + 重写「下一任务」段）；Python/TS/infra 工程代码、workflow、测试、其它文档零改动。
- **验证状态（2026-09-06，分支本地口径）**：docs-only 切片，不涉及任何代码与测试，无需 pytest/ruff；① `git diff --check` 干净；② `git status --short` / `git diff --stat` 确认仅 `docs/PROJECT_STATUS.md` 一个文件修改，无任何代码/测试/workflow/其它文档改动。
- **边界（未做事项，勿视为已完成）**：docs-only 台账回填，不 commit、不 push、不建 PR、不部署、不打 git tag、不发 GitHub Release（该约束在实现时点为真，现已由 PR #38 合并收口——历史事实不改写，仅注明时序）；不触网、不连接/不写入任何生产 DB/服务；不读取/不输出任何密钥；不虚拟任何生产就绪结论（生产前置证据缺口仅梳理、不代行）；`production_ready=false` 语义不变，本切片不构成任何 production readiness。
- **合并状态回填（2026-09-06）**：**PR #38 已合并**——PR head `4596c2fc1a574cacd282b16d8c0b1644feea5f6c`（docs: backfill provider smoke rollout），远端 main merge commit `dd982a9e803ccc37e11583320962d80b64d2729d`（常规 merge commit，父母为 `0f35f499118c183bb3a5a6b7b328a20fd69cda32`（main）与 `4596c2fc1a574cacd282b16d8c0b1644feea5f6c`（分支 head），以上事实经本地 git log 核验；merge commit tree 与分支 head tree 同为 `81d47b9ec0a5d65b1b783756fb4898ce3406eacd`——合并未引入额外差异）。PR/main 两轮 CI run 实测明细未在本切片回填（本切片不触网，不作虚拟）；M11-18 分支即基于该合并后 main 创建。

## 前一任务（M11-16 provider 冒烟证据导出与聚合，PR #37 已合并）

**M11-16 provider 冒烟证据导出与聚合（实现 + 测试 + 文档，PR #37 已合并）**（分支 `feature/m11-16-provider-smoke-evidence`，基于本地 `fafd5e1ddc8622839a775bea0496207cbede64fd`——即 M11-15 提交、PR #36 head，远端 main 已合并推进至 `6b946f43912eda493bb16b4ab505136bee2748b8`（见下方 M11-15 合并状态回填）；本切片基线未包含远端 merge commit 的空 merge 差异仅为指针，内容基线一致；「本地未提交、不 commit、不 push」为实现时点状态，现已由 PR #37 合并收口——见下方合并状态回填）：

- **目标**：cutover-rehearsal 的 `search-smoke` / `cloud-voice-smoke` / `llm-smoke` 三步与 release-readiness 的 `provider-smoke` 门此前的证据只能人工抄录冒烟结论拼装（转抄没有交叉校验，抄错即证据失真）。本切片新增 `provider-smoke-evidence` 工具（`services/api/app/ops/provider_smoke_evidence.py` + `provider-smoke-export` / `provider-smoke-aggregate` 两个 CLI 子命令）：以 bash 运行既有三个冒烟脚本（cwd=仓库根 + 相对 POSIX 路径，子进程整体继承当前环境与终端、不捕获不保存输出），把真实退出码机器导出为 cutover-rehearsal 三冒烟步可直接消费的脱敏原子单步证据；三份单步证据确定性聚合为 release-readiness `provider-smoke` 门可直接消费的 `provider-smoke.json`（工具产物，不入库；`providers.voice/search/llm` 每项仅 `executed`/`result`）。与 backup-restore-evidence（M11-04）/ governance-evidence（M11-12）同一动机：人工拼装改为机器可复现导出。
- **改动面**：`services/api/app/ops/provider_smoke_evidence.py`（新增模块）+ `services/api/app/ops/cli.py`（两个 handler + argparse 注册 + 分发）+ `services/api/tests/test_provider_smoke_evidence.py`（新增测试 99 项）+ `services/api/app/ops/cutover_rehearsal.py`（三冒烟步 run_action/fail_action/not_executed_action 措辞改为指向 provider-smoke-export——纯 next_action 指引文本，step 语义零改动）+ `services/api/app/ops/release_readiness.py`（provider-smoke 门 blocked/pending next_action 同口径修正）+ `docs/DEVELOPMENT.md`（新增 M11-16 节 + rehearsal/readiness 证据来源口径）+ 本台账条目。
- **护栏（实现内建，测试锁定）**：输出/输入必须位于 gitignore 的 artifacts/temp、symlink（含中间目录组件）fail-closed、输出文件名必须恰为对应步/门精确证据文件名、聚合输出不得覆盖输入、同一输入不得重复传入槽位（`resolve` + `os.path.normcase` 归一）、聚合输入必须确为本工具导出的单步证据（exact schema——Codex 验收整改后：顶层键集合恰为九键白名单，缺字段/多字段均拒绝；tool/schema_version/step 槽位/executed=true/result ∈ {pass,fail} 精确匹配；result 与 exit_code 结论一致（pass=>0、fail=>非 0）；起止时间 timezone-aware ISO 且 completed_at >= started_at；duration_ms 非 bool 非负 int——手工拼装与 metadata 漂移一律 fail-closed）、原子写（失败旧文件字节原样、无 `.tmp` 残留、不打印结论）、护栏先于 runner（exit 2 不运行冒烟不写证据）；失败冒烟照常落盘失败证据并 exit 1（如实记录，不伪装 pass）。脱敏边界：模块不读取任何敏感环境变量（provider 端点/密钥/模型名/查询词/音频路径等槽位一概不检查——唯一环境访问是 `shutil.which` 经 PATH 解析 bash，子进程整体继承环境）、不捕获子进程输出、单步证据只含白名单标量（schema_version/step/executed/result/exit_code/started_at/completed_at/duration_ms + 自声明 tool）——无命令行/endpoint/模型名/查询词/音频路径/转写正文。
- **测试（`test_provider_smoke_evidence.py` 99 项，含 Codex 验收整改新增 24 项）**：CLI 注册/分发、映射稳定性（与 STEPS/SMOKE_PROVIDERS/GATES 交叉锁定）、fake runner 通过/失败/异常、runner 调用形态（列表参数/cwd=仓库根/环境继承/check=False/不捕获——`python -c` 探针实证）、路径与 symlink fail-closed、原子写、聚合校验矩阵（含 exact schema 参数化回归：缺任一字段/多额外字段/pass 但 exit_code 非 0/fail 但 exit_code=0/无效 naive 倒置时间/负 duration/bool 伪装 int——exit 2 不写输出输入字节不变；等时零耗时形态放行；导出键集与 STEP_EVIDENCE_KEYS 交叉锁定）、release-readiness/cutover-rehearsal 评估器直调 + 完整 manifest 消费、零敏感信息落盘（毒化敏感环境 marker 零泄漏 + 敏感键扫描零命中）、源码级守卫（ast：源码零 os.environ/getenv/DB/网络引用——`shutil.which` 经 PATH 解析 bash 是库内部行为，守卫不声称行为面零环境访问；唯一 subprocess.run 调用形态锁定）。**全部测试不执行任何真实外网冒烟**——runner 一律 fake/stub 注入，唯一真实子进程是 `python -c` 本地探针（零网络、无 bash 依赖）。
- **验证状态（2026-09-06，Codex 验收整改后复测，分支本地口径，repo 根 `.venv`）**：① `python -m pytest services/api/tests/test_provider_smoke_evidence.py services/api/tests/test_release_readiness.py services/api/tests/test_cutover_rehearsal.py -q` **231 passed**；② `python -m ruff check services/api` 全绿；③ `git diff --check` 干净。
- **边界（未做事项，勿视为已完成）**：本切片只编排「运维已决定执行的冒烟」并导出结论证据——不自动补跑任何冒烟、不改变三个冒烟脚本的判定逻辑、不放宽 provider-smoke gate 语义；**测试不执行真实外网 provider/端点调用**（fake runner/stub）；不读取/不打印/不落盘任何 key/token/endpoint/模型名/查询词/音频路径/转写正文；不连接/不写生产 DB；不迁移、不治理、不锚定、不 restore、不部署、不启停服务；不打 git tag、不发 GitHub Release、不推镜像；不 commit、不 push——该约束在实现时点为真（本地未提交、待 Codex 验收后收口），现已由 PR #37 合并收口（历史事实不改写，仅注明时序，见下方合并状态回填）；`production_ready=false` 语义不变，本切片不构成任何 production readiness。
- **合并状态回填（2026-09-06）**：**PR #37 已合并**——PR 标题 `feat: add provider smoke evidence tooling`，PR head `13262ba38da03265b087fbf75d1ed37f835aee91`，merged_at `2026-09-05T21:02:29Z`；远端 main merge commit `0f35f499118c183bb3a5a6b7b328a20fd69cda32`（常规 merge commit，父母为 `6b946f43912eda493bb16b4ab505136bee2748b8`（main）与 `13262ba38da03265b087fbf75d1ed37f835aee91`（分支 head）），合并后 main tree `7587d2bc6663aa0c7a19aa02face7388481fe769`。PR CI run **33991625393**（head `13262ba38da03265b087fbf75d1ed37f835aee91`）三 job 全绿：Web（typecheck / lint / build）**1m12s**、Docker（compose build + healthy + smoke）**2m14s**、API（ruff / pytest / migration）**3m43s**；合并后 main CI run **33991860224**（head `0f35f499118c183bb3a5a6b7b328a20fd69cda32`）三 job 全绿：Web **57s**、Docker **2m33s**、API **3m39s**。合并前本地聚焦验证（Codex 实测口径）：三套件 pytest **231 passed in 1.84s**、ruff 全绿、`git diff --check` 干净——M11-16 收口。

## 前一任务（M11-15 PR #35 状态回填，PR #36 已合并）

**M11-15 PR #35 状态回填（docs-only，PR #36 已合并）**（分支 `docs/m11-15-pr35-status-backfill`，基于 origin/main `2ce8172b39b152c4a8735bd9c7265014a45869d0`——即 PR #35（M11-14）合并后 main（tree `a519ae69c02bd60b158b801e83f26aaf110606fb`）；仅改本台账一个文件）：

- **目标**：M11-14（GitHub Actions 升级 Node 24 运行时）已随 PR #35 合并收口，本切片把该合并状态如实回填进台账——M11-14 条目降级为「前一任务」并补「合并状态回填」（PR head、Git Data API 传输细节、merge commit、合并后 main tree、PR/main 两轮 CI run 实测、六个 job 日志目标 Node 20 runtime deprecation 警告零命中、API 的 unrelated Python DeprecationWarning 如实说明），并修正 M11-14 边界中「远端 CI 未跑/分支未推送」的陈旧表述——实现时点为真、现已由 PR #35 收口（历史事实不改写，仅注明时序）。
- **改动面**：仅 `docs/PROJECT_STATUS.md`（新增 M11-15 当前任务条目 + M11-14 条目降级为前一任务并补合并状态回填 + 边界时序注记）；Python/TS/infra 工程代码、workflow、测试、其它文档零改动。
- **验证状态（2026-09-06，分支本地口径，repo 根 `.venv`）**：① 聚焦 `python -m pytest services/api/tests/test_workflow_actions_runtime.py -q` **9 passed in 0.05s**（确认 M11-14 新增静态测试在 PR #35 合并后 main 基线上仍绿）；② `git diff --check` 干净；③ `git status --short` / `git diff --stat` 确认仅 `docs/PROJECT_STATUS.md` 一个文件修改（+12/-2），无任何代码/workflow/测试/其它文档改动。
- **边界（未做事项，勿视为已完成）**：docs-only 台账回填，不 commit、不 push、不建 PR、不部署、不打 git tag、不发 GitHub Release；未连接/未写入任何生产 DB/服务；不读取/不输出任何密钥；`production_ready=false` 语义不变，本切片不构成任何 production readiness。
- **合并状态回填（2026-09-06）**：**PR #36 已合并**——PR head `fafd5e1ddc8622839a775bea0496207cbede64fd`（docs: backfill actions node24 rollout），远端 main merge commit `6b946f43912eda493bb16b4ab505136bee2748b8`（常规 merge commit，父母为 `2ce8172b39b152c4a8735bd9c7265014a45869d0`（main）与 `fafd5e1ddc8622839a775bea0496207cbede64fd`（分支 head）），合并后 main tree `b2808289fd53076c1e86cd72fc1ed4f4a38c7b92`（merge commit 与 parents 数据经 GitHub commits API 核验）。PR CI run **33986331548**（head `fafd5e1ddc8622839a775bea0496207cbede64fd`）三 job 全绿：Web（typecheck / lint / build）**1m12s**、Docker（compose build + healthy + smoke）**2m44s**、API（ruff / pytest / migration）**3m44s**；合并后 main CI run **33986593022**（head `6b946f43912eda493bb16b4ab505136bee2748b8`）三 job 全绿：Web **1m20s**、Docker **2m20s**、API **3m46s**——M11-15 收口。

## 前一任务（M11-14 GitHub Actions 升级 Node 24 运行时，PR #35 已合并）

**M11-14 GitHub Actions 升级 Node 24 运行时（实现 + 测试 + 文档，PR #35 已合并）**（分支 `chore/m11-14-actions-node24`，基于 origin/main `108d0b881b0060f1b25d6ed4510c540a1a9c6e51`——即 PR #34（M11-13）合并后 main（tree `e8a40fcd69e0b336ac11b70670b530f2dc8ea7e7`）；改动 `.github/workflows/ci.yml`（5 处 `uses:` 主版本）+ `.github/workflows/release-candidate.yml`（2 处 `uses:` 主版本）+ `services/api/tests/test_workflow_actions_runtime.py`（新增聚焦静态测试 9 项）+ DEVELOPMENT.md 一句运行时说明 + 本台账条目）：

- **目标**：main CI 全绿但三个 job 出现 Node.js 20 deprecation 警告——官方 actions/checkout@v4、actions/setup-node@v4、actions/setup-python@v5 的旧主版本运行在 node20 runtime 上。本切片把两个 workflow（ci.yml、release-candidate.yml）里这三个 action 的主版本升到 v7（当前 checkout v7.0.1 / setup-node v7.0.0 / setup-python v7.0.0，node24 runtime），消除 deprecation 警告来源；**只升 action 主版本，无其它行为变更**。
- **改动面（精确，git diff 逐行核对）**：ci.yml 5 处——checkout v4→v7 ×3（web/api/docker 三 job 各一）、setup-node v4→v7 ×1、setup-python v5→v7 ×1；release-candidate.yml 2 处——checkout v4→v7 ×1、setup-python v5→v7 ×1。**不改**触发条件、权限、runner、job 顺序、构建/测试命令、Node 22 / Python 3.11 版本策略；**不升级 actions/upload-artifact**（release-candidate.yml 仍钉 v4——不在本切片授权改动面）。
- **静态测试（新增 `services/api/tests/test_workflow_actions_runtime.py`，9 项）**：① YAML 解析（`yaml.safe_load`）后遍历 jobs.steps 断言（非脆弱全文 substring）——两个 workflow 中 checkout/setup-node/setup-python 的全部 `uses:` 引用主版本恰为 v7，且出现次数与预期一致（ci：checkout 3 + setup-node 1 + setup-python 1；RC：checkout 1 + setup-python 1——action 被静默增删即红），v4/v5 旧 node20 主版本绝迹；② upload-artifact 保持 v4（本切片明确不升级）；③ 版本策略不变——setup-node 的 node-version 恒 22、setup-python 的 python-version 恒 "3.11"（不得随 action 升级漂移）；④ release-candidate.yml 升级后不变量复核：仍仅 workflow_dispatch（无 push/pull_request/schedule 自动触发器）、permissions 仍恰为 contents: read、非 comment 配置行零发布动词（与 test_release_candidate.py 既有契约测试同向，防升级切片引入漂移）。
- **验证状态（2026-09-06，分支本地口径，repo 根 `.venv`）**：① 聚焦 `python -m pytest services/api/tests/test_workflow_actions_runtime.py -q` **9 passed in 0.06s**；② 既有契约回归 `python -m pytest services/api/tests/test_release_candidate.py -q` **117 passed / 1 skipped in 32.78s**（skip 为 `AIOS_RELEASE_SMOKE=1` 显式开启的真实 Docker 冒烟门控项，属预期）；③ `python -m ruff check services/api` 全绿（All checks passed）；④ `git diff --check` 干净。
- **边界（未做事项，勿视为已完成）**：本切片只改 workflow 的 action 主版本引用，不改任何应用/infra 代码与 CI 语义；**远端 CI 在切片实现时点未跑**（2026-09-06 实现时分支未推送、未建 PR——历史事实如实保留，不作预声明）；该待回填项现已由 PR #35 合并收口，v7/node24 runtime 真实 runner 行为已实测回填（见下方「合并状态回填」）；不升级 upload-artifact；未连接/未写入任何生产 DB/服务；未打 git tag、未发 GitHub Release、不部署；不读取/不输出任何密钥。
- **合并状态回填（2026-09-06）**：**PR #35 已合并**——PR head `6c5a0a299b669c4c513647ec79419843b3e29cbd`（chore(ci): upgrade actions to node24），远端 main merge commit `2ce8172b39b152c4a8735bd9c7265014a45869d0`（常规 merge commit，父母为 `108d0b881b0060f1b25d6ed4510c540a1a9c6e51`（main）与 `6c5a0a299b669c4c513647ec79419843b3e29cbd`（分支 head）），合并后 main tree `a519ae69c02bd60b158b801e83f26aaf110606fb`。**传输细节（如实记录）**：普通 `git push` 因网络连接重置失败，远端分支提交改经 **GitHub Git Data API** 创建；API commit 与本地内容等价提交 `553a4375001539f8e2c62179e8d10d9b10a4c5d0` 的 tree 完全一致（均为 `a519ae69c02bd60b158b801e83f26aaf110606fb`），仅 commit 元数据时区书写不同。PR CI run **33985451773** 三 job 全绿：Web（typecheck / lint / build）**1m16s**、Docker（compose build + healthy + smoke）**2m24s**、API（ruff / pytest / migration）**3m44s**；合并后 main CI run **33985716711** 三 job 全绿：Web **1m15s**、Docker **2m22s**、API **3m35s**。**deprecation 警告实测回填**：PR 与 main 共六个 job 日志中，目标「Node.js 20 / Node 20 runtime」deprecation 警告**零命中**——M11-14 目标达成；PR API job 仍存在部分 Python 测试依赖自身的 unrelated DeprecationWarning（anyio/websockets/uvicorn），不属于本切片目标，**不宣称全部 deprecation warning 已消失**——M11-14 收口。

## 前一任务（M11-13 治理 migrate 批次报告原生安全落盘 `--output`，PR #34 已合并）

**M11-13 治理 migrate 批次报告原生安全落盘 `--output`（实现 + 测试 + 文档，PR #34 已合并）**（分支 `feature/m11-13-migrate-batch-output`，基于 origin/main `9e378cb403bfe5b379c8cadc5ef32e8d06cf0b6b`——即 PR #33 台账回填合并后 main；改动 `services/api/app/ops/cli.py`（共享输出预检 helper + 两个 migrate handler 落盘尾段 + argparse 注册 `--output`）+ `services/api/tests/test_legacy_paper_governance.py`（新增 9 项）+ `services/api/tests/test_draft_ownership.py`（新增 8 项）+ DEVELOPMENT.md 四处（两 migrate 条目注记、M11-12 操作链改用 `--output`、新增「批次报告原生落盘（M11-13）」边界条目、rehearsal 治理步证据口径注记）+ 本台账条目）：

- **目标**：governance-evidence（M11-12）消费 legacy-paper-migrate / draft-owner-migrate 的成功批次 JSON，但此前 migrate 只能 stdout 输出后人工重定向保存——无 artifacts/temp 护栏、无原子写、无输入冲突保护（重定向写错路径即越界或覆盖输入）。为两个 migrate CLI 增加可选 `--output PATH`，把返回的批次 report 原生安全落盘供 governance-evidence 直接消费；不带 `--output` 时现有 stdout 行为完全兼容（输出形态零变化）。
- **预检全部先于数据库访问（fail-closed，exit 2、无输出文件、不连 DB）**：新增共享 helper `_prepare_migrate_output`——① 输出路径任何已存在组件（含自身）是 symlink 即拒绝（先于护栏判定，防 resolve 跟随链接后落在护栏内被误放行）；② 复用 `is_safe_artifact_path`（批次报告含生产 ID，只能写入 gitignore 的 artifacts/ 或 temp/）；③ 输出已存在且不是常规文件（目录等）拒绝；④ **输出不得覆盖输入**——输出与 `--ids-file`（legacy export-delete 还有 `--export`）的 resolved 路径经 `os.path.normcase` 归一后相同即拒绝（Windows 大小写/`..` 折叠等等价书写形态不构成绕过；冲突时输入字节不变）；⑤ 父目录按需创建。任何拒绝都发生在 DB runner 调用之前（测试以 monkeypatch runner 断言零调用锁定）。
- **落盘语义（如实报告 DB 状态）**：报告产生后复用 CLI 共享 `_write_report_atomic` 原子写（同目录临时文件 + fsync + os.replace）；写入失败 => 旧输出字节原样、无 `.tmp` 残留、不提示成功，exit 2 并如实说明数据库状态——`report.executed=true` 时提示「数据库已执行（事务已提交）」、否则「数据库未修改（dry-run 计划或迁移失败已回滚）」，stdout 仍打印同一 JSON 供操作者手动兜底。dry-run report 与失败 report 都如实原子落盘并保留原退出码（dry-run 0 / failure 按 `report.exit_code`）——governance-evidence 继续按既有契约拒绝 dry-run/failure 批次（测试锁定）。`run_*` 抛 RuntimeError（事务回滚、无 report）时不写新输出、旧输出不变、exit 1。带 `--output` 时 stdout 保持纯 JSON 可解析，「报告已写入」/「[dry-run]」/「[失败]」提示全部走 stderr。
- **验证状态（2026-09-06，分支本地口径，`AIOS_PG_TEST_URL`/`DATABASE_URL` 均未设置）**：① 聚焦 `pytest services/api/tests/test_legacy_paper_governance.py services/api/tests/test_draft_ownership.py services/api/tests/test_governance_evidence.py -q` **161 passed**（本切片新增 17 项：argparse 参数经 `main()` 实际注册（越界路径 exit 2 无文件）、dry-run 落盘且 stdout JSON 与文件字节一致且提示走 stderr、非法路径/目录/symlink/中间 symlink 组件在 DB runner 前拒绝（runner 零调用）、`--output`==`--ids-file` 直接/`..` 折叠/大小写变体拒绝且输入字节不变、`--output`==`--export` 冲突（legacy export-delete）、原子写失败旧字节保留无 `.tmp` 且 DB 状态如实说明、RuntimeError 输出不变、failure report 落盘退出码保持且 governance-evidence 拒绝、同构成功批次经 governance-evidence 消费闭环（legacy keep-public 与 draft assign-owner/keep-unowned 两 kind、audit_action 契约不变））；② `python -m ruff check services/api` 全绿；③ `git diff --check` 干净。
- **边界（未做事项，勿视为已完成）**：本切片只增加本地 CLI 报告落盘能力，不改变 migrate 的治理语义与退出码语义；**未连接/未写入任何生产 DB**、未执行任何真实迁移/治理归属变更/审计链锚定/WORM/restore/部署/启停服务；未推送、未建 PR、未打 git tag、未发 GitHub Release；`production_ready=false` 语义不变，本切片不构成任何 production readiness；不读取/不输出任何 key/token/password；生产 paper/draft ID 只存在于 gitignored 批次报告文件，不入 git、不入文档、不入终端输出。
- **合并状态回填（2026-09-06）**：**PR #34 已合并**——PR head `f9a0d4c7883ee227303d457606f25cb8d0e95dac`（feat(ops): persist governance migrate batches），远端 main merge commit `108d0b881b0060f1b25d6ed4510c540a1a9c6e51`（即 M11-14 分支基线），合并后 main tree `e8a40fcd69e0b336ac11b70670b530f2dc8ea7e7`；PR CI run **33983980109** 三 job 全绿：Web（typecheck / lint / build）**1m19s**、Docker（compose build + healthy + smoke）**2m24s**、API（ruff / pytest / migration）**3m37s**；合并后 main CI run **33984218466** 三 job 全绿：Web **1m16s**、Docker **2m42s**、API **3m39s**——M11-13 收口。

## 前一任务（M11-12 治理证据推导器 governance-evidence，PR #32 已合并、回填 PR #33 已合并）

**M11-12 治理证据推导器 governance-evidence（实现 + 测试 + 文档 + Codex 审查返工，PR #32 已合并；台账回填经 PR #33 收口）**（分支 `feature/m11-12-production-cutover-readiness`，基于本地 `1159ad15ea9a0953e95d9932e3d84d15b252732c` 创建——该提交 tree 与远端 main PR #31 merge commit `c9b38a38c99091a3df8e5a7a30e9e412b3ba7d4e` 的 tree 完全一致；新增 `services/api/app/ops/governance_evidence.py` + `services/api/tests/test_governance_evidence.py` + `app/ops/cli.py` 注册子命令 + `cutover_rehearsal.py` 两治理步 next_action 措辞 + `cutover_evidence_pack.py` MANUAL_ENTRIES 来源与脱敏口径 + DEVELOPMENT.md 新节与本台账条目）：

- **目标**：cutover-rehearsal（M10-15）/ release-readiness（M10-11）的 `legacy-papers` / `draft-ownership` 治理步需要 `pending_count` + `batches` 证据，此前只能人工从报告抄录计数拼装（转抄零交叉校验，抄错即证据失真）。新增 `python -m app.ops.cli governance-evidence --report <报告JSON> --batch <批次JSON> [--batch ...] --output <artifacts>/legacy-papers.json|draft-ownership.json [--json]` 把「一份完整治理报告 + 一或多个成功 migrate 批次」确定性推导为同契约脱敏证据——与 backup-restore-evidence（M11-04）同一动机：人工拼装改为机器可复现导出。纯本地文件推导：不连数据库、不读环境变量、不访问网络、不执行任何迁移/治理/锚定/部署（无 `--yes` 执行形态），报告与批次文件零写入。
- **确定性推导（非转抄）**：`pending_count = 报告明细 ID 集合 - 全部成功批次 eligible ID 并集`（legacy 按 paper_id；draft 按 (kind, draft_id) 二元组，course-generation/variant-question 两类独立不串）。批次处理过的 ID 不必仍在报告中——assign-owner/export-delete 执行后行已移出治理范围、重跑报告自然不含；keep-public/keep-unowned 不改行、仍在：「迁移前报告 + 全部批次」与「迁移后报告 + 历史批次」两类时序形态同一公式覆盖。
- **失败批次 fail-closed（exit 2、不写输出）**：每个批次必须是成功执行形态（`executed=true` 且 `dry_run` **显式为 false** 且 `exit_code=0` 且无 `failure`/invalid ID、eligible ⊆ 请求集合、`requested` 与 ID 条数一致，且 `audit_action` 与迁移路径/草稿 kind **精确匹配**——keep-public => `ops.legacy_paper.keep_public`、assign-owner => `ops.legacy_paper.assign_owner`、export-delete => `ops.legacy_paper.export_delete`、draft assign-owner => `ops.draft_owner.assign_owner`、draft keep-unowned => `ops.draft_owner.keep_unowned`）——dry-run（含 `dry_run=true` 即便 `executed=true` 的拼改畸形形态）、审计动作错配（跨动作/跨 kind）、未知 ID 拒绝、目标用户不存在、导出校验失败等任何非成功形态一律整体拒绝（多批中任一失败即拒绝全部），绝不从完整性存疑的执行历史推导 pending_count（会低估剩余待处理数）。批次类型必须与报告类型匹配（legacy 批次配 papers 报告、draft 批次配 drafts 报告）；报告结构必须自洽（`summary.total` == 明细条数、ID 唯一、papers/drafts 恰有其一切类型）。
- **路径护栏、输入保护与输出**：报告/每个批次/输出都必须位于 gitignore 的 artifacts/temp（复用 `is_safe_artifact_path`——报告与批次含生产 ID）；任何已存在路径组件是 symlink 即拒绝（先于护栏判定，防 resolve 跟随链接后落在护栏内被误放行）；**输出不得覆盖任何输入**——输出 resolved 路径等于报告或任何批次 resolved 路径即 exit 2（`resolve` + `os.path.normcase` 归一比较，Windows 大小写/`..` 折叠等等价书写形态不构成绕过；冲突时输入字节保持不变）；**同一批次文件不得重复传入**（含等价路径规范化后的重复——重复会虚增成功批次数）；输出文件名必须恰为 `legacy-papers.json`（工具产物，不入库） / `draft-ownership.json`（工具产物，不入库） 且与报告类型对应（manifest 工具只认精确证据文件名）；输出原子落盘（复用 CLI 共享 `_write_report_atomic`：同目录临时文件 + fsync + os.replace，失败旧文件字节原样、无 `.tmp` 残留、不打印推导结论）。
- **输出零业务 ID/零敏感值且契约最小化**：证据只含白名单标量（step/pending_count/`batches[].executed`——每项仅此一键——与聚合计数 `batches_executed`/报告聚合计数/源报告 sha256/时间戳），**不输出任何逐批迁移路径、逐批解决计数、逐批文件哈希或其它批次细节**（人类摘要同样只打印聚合计数）；报告与批次正文一律不透传；输出过下游装载层敏感键与内嵌凭据扫描零命中（测试锁定）。
- **退出码**：`pending_count=0` => **0**；`pending_count>0` => **1**（证据照常原子落盘，如实记录治理未归零，不伪装 pass——与 backup-restore-evidence 的 verified=false 同口径）；输入/路径/结构/失败批次/写入失败 => **2**。`--json` 时 stdout 纯 JSON、提示走 stderr。
- **Codex 审查返工（2026-09-06，本地修复 + 本地测试通过，随后经 PR #32 合并收口）**：Codex 对首版（`2710ced`）提出五个阻断点，全部在本地返工修复：① 输出可覆盖输入（output == report/batch 未拦截）——新增 resolved+normcase 归一的冲突比较，先于任何内容读取与写入；② 成功判定未显式要求 `dry_run=false`（会接受 `dry_run=true` 且 `executed=true` 的畸形批次）——成功判定前置显式 dry_run 布尔 false；③ `audit_action` 未与 path/kind 精确匹配（拼改/错配批次可过）——新增五映射精确匹配校验；④ 同一批次文件可重复传入虚增成功批次数——新增重复批次路径（含等价路径规范化后的重复）拒绝；⑤ 输出契约过宽（逐批 migration_path/resolved_in_report/逐批 sha256/batches_validated 等批次细节外泄）——契约最小化为 `batches[].executed`（每项仅此一键）+ 聚合计数 `batches_executed`，人类摘要同步去逐批细节，evidence pack 手册与 DEVELOPMENT.md 脱敏口径同步改写。新增 18 项测试锁定上述修复（含弱比较反向验证：临时移除归一比较可使冲突/重复测试变红后恢复）。既有 artifacts/temp 护栏、symlink 拒绝、原子写、`--json` 纯 JSON、零业务 ID/敏感值、输入只读等行为不变。
- **验证状态（2026-09-06 返工后，分支本地口径，`AIOS_PG_TEST_URL`/`DATABASE_URL` 均未设置）**：① 聚焦 `pytest services/api/tests/test_governance_evidence.py services/api/tests/test_cutover_rehearsal.py services/api/tests/test_cutover_evidence_pack.py services/api/tests/test_release_readiness.py services/api/tests/test_legacy_paper_governance.py services/api/tests/test_draft_ownership.py -q` **306 passed**（governance-evidence 测试文件 80 项：推导语义（全归零/部分差额/多批次并集/报告归零+历史批次/keep-public 形态/draft 两 kind 独立）、失败批次 fail-closed 参数化（真实 dry-run、dry_run=true+executed=true 畸形、dry_run 缺失/非布尔、exit_code 非 0、failure 字段）、audit_action 跨动作/跨 kind/缺失八形态、输出覆盖输入（output==report/batch、`..` 折叠与大小写变体不得绕过、输入字节不变）、重复批次拒绝（直接与等价路径）、输出契约最小化精确锁定（顶层字段集合恰为白名单、batches 每项仅 executed、batches_executed 聚合、JSON 文本与摘要零逐批细节字段）、报告与批次结构校验、输出文件名精确约束、路径护栏（越界/不存在/目录/symlink 文件与中间组件/写穿防护）、原子写（旧文件保留/无 .tmp/写入失败不打印结论）、证据直过 rehearsal 评估器与完整 `run_cutover_rehearsal` 消费、零业务 ID/敏感值 marker 四输出面零泄漏、只读字节不变、毒化环境变量不读取、模块源码零 DB/零网络面、`--json` stdout 纯 JSON 与落盘一致）；② `python -m ruff check services/api` 全绿；③ `git diff --check` 干净。
- **边界（未做事项，勿视为已完成）**：本切片只新增**本地推导工具**，不改变治理步通过语义（rehearsal 仍要求 pending_count=0 才 pass）；**未连接/未写入任何生产 DB**、未执行任何迁移/治理归属变更/审计链锚定/WORM/restore/部署/启停服务；未打 git tag、未发 GitHub Release、未推镜像 registry（分支远端创建与 PR #32 合并见下方「合并状态回填」，不改变本边界任何一项）；**production_ready=false 语义不变**，本切片及其合并收口均不构成任何 production readiness；不读取/不输出任何 key/token/password；生产 paper/draft ID 明细只留在 gitignored artifacts 报告文件，不入证据、不入 git、不入终端输出（测试 marker 锁定）。migrate 命令自身的 `--output` 落盘能力（当前批次 JSON 经 stdout 重定向保存）留待后续切片评估，不在本切片范围。
- **合并状态回填（2026-09-06）**：**PR #32 已合并收口**——PR head `12406f42d971907519ac0036074e8f48fad122fa`，远端 main merge commit `0b9259cd3a9cd0915c1bbe38ddddf872f3788ee4`；PR CI run **33978815705** 三 job 全绿：API（ruff / pytest / migration）**2m32s**、Docker（compose build + healthy + smoke）**2m14s**、Web（typecheck / lint / build）**1m21s**；远端分支 tree 与本地 HEAD（`fea4cad`）tree 均为 `522e83d70b7587dee5e2522d82ed400ad87ec9cb`。普通 `git push` 因连接重置失败，分支改经 **GitHub Git Data API** 创建，逐 blob SHA 与最终 tree SHA 均强校验一致。
- **台账回填收口（2026-09-06，PR #33）**：PR #32 合并后的台账回填经独立分支 `docs/m11-12-pr32-status-backfill`（PR #33）收口——PR head `9274895c22e00412238ff16fd7860d8360b7004f`（docs-only：仅 docs/PROJECT_STATUS.md 回填合并状态），远端 main merge commit `9e378cb403bfe5b379c8cadc5ef32e8d06cf0b6b`；PR CI run **33980840905** 三 job 全绿：Web（typecheck / lint / build）**1m18s**、Docker（compose build + healthy + smoke）**2m36s**、API（ruff / pytest / migration）**3m38s**；合并后 main CI run **33981082880** 三 job 全绿：Web **58s**、Docker **2m50s**、API **3m38s**。M11-13 分支即基于该合并后 main 创建。

## 前一任务（M11-11 生产只读基线 + 备份完整性验证，PR #31 已合并）

**M11-11 生产只读基线 + 备份完整性验证（文档-only 改动面，PR #31 已合并）**（分支 `feature/m11-11-production-readonly-baseline`，基于 main `9b24880d8e9087748bb86de27bf1b22fd8200946`——即 PR #30（M11-10 隔离编排器）合并后 main；证据切片仅新增 `docs/evidence/m11-11/README.md`、`docs/evidence/m11-11/summary.json` 与本台账条目，Python/TS/infra 工程代码零改动，无生产侧 helper 代码）：

- **目标**：对**当前正在运行的生产-like 本地栈**（六个容器 web/api/livekit/postgres/redis/minio 全程保持健康运行、未受打扰；本切片直接使用其中 web/api/postgres/minio，livekit/redis 保持运行但未被直接操作）采集只读基线：① 既有 `production-preflight --phase pre-migration`（只读）；② 既有 `backup`（读生产-like DB + 对象存储、只写本地 gitignored 目录）+ 本地完整性校验；③ 免凭据只读 API 基线（`/health`、`/api/v1/version`）。生产 DB/S3 配置由临时环境注入 runner（gitignored `temp/`，用后即删）从运行中 API 容器环境程序化读取（仅存内存、不打印、不落盘），只把容器内服务地址的 host/port 翻译为本机回环（PG -> `127.0.0.1:5433`、MinIO -> `127.0.0.1:9000`），库/bucket/凭据原样保留；任何密钥都不出现在可见命令行上（CLI 无 `--db-url`/S3 参数，全部经子进程环境注入，并先剥离继承环境同名变量保证来源唯一）。
- **实跑结果（2026-09-05，repo venv、工作目录 `services/api`）**：① **preflight exit 0**——pass=1（db-connect：postgresql 连通）/ pending=4 / fail=0 / not_configured=0：alembic **pending**（current=0026_paper_owner -> head=0027_audit_chain，待切换窗口人工迁移，本切片绝不 upgrade）、audit-chain **pending**（链表缺失=0027 未执行的迁移前预期形态）、legacy-governance **pending**（798 项待人工归属：无归属非 seed 卷 792 + generation 草稿 3 + variant 草稿 3，仅聚合计数、无任何 ID）、audit-anchor **pending**（迁移后锚定）；**全部 pending 如实保留为 pending、未包装成 pass**；证据 `artifacts/m11-11/production-readonly-01/production-preflight.json`（gitignored，2354 bytes、SHA256 `e03f1daca4e48176133c75252f0407f0750fb1e420bb154980cdfdb480016044`，本机重算一致）。② **backup exit 0**——`aios-backup-v1`、28 表、6 文件、created_at 2026-09-05T15:01:22Z，写入 gitignored `artifacts/m11-11/backup-01/`（**未调用 restore**）；本地完整性校验全过：manifest 可解析、引用文件 6/6 存在且全部包含在备份目录内（无路径逃逸）、逐文件重算 SHA256 **6/6 全匹配**、磁盘文件集与 manifest 集完全一致（7 文件 = 6 payload + manifest.json）、payload 6,050,071 bytes（含 manifest 共 6,051,782 bytes）、表聚合 28 表共 12,966 行（校验脚本只输出安全聚合，不打印对象键名/文件名/行内容/业务 ID）；manifest.json SHA256 `fff6a4ea66c21fb5a42531ba1db4ca0b989a9f8507bb4d1fc3a8b096330c7eee`。③ **API 基线**——`GET /health` **200**（status=ok）、`GET /api/v1/version` **200**（version=0.1.0，git/alembic 如实 not_available）；仅未认证只读 GET，无登录、无任何状态变更请求。
- **验证状态（2026-09-05，分支本地口径）**：`python -m json.tool docs/evidence/m11-11/summary.json` 通过；聚焦 `pytest services/api/tests/test_production_preflight.py services/api/tests/test_backup_drill.py services/api/tests/test_backup_restore_evidence.py -q` 与 `python -m ruff check services/api`、`git diff --check` 结果见 docs/evidence/m11-11/summary.json 的 validation 节与最终交接报告；`git status --short` 仅含本切片三个文档文件，`git check-ignore` 确认全部备份/preflight 产物被忽略，无 artifact 或临时 runner 被 staged。
- **Codex 独立复核（2026-09-05）**：产物哈希/文件集独立校验 **VERIFY OK**；严格业务 ID 扫描 **0 hits**；`json.tool` OK；聚焦 pytest **68 passed, 4 skipped in 14.58s**；`ruff check services/api` 全绿；`git diff --check` 干净；`/health` 与 `/api/v1/version` 独立复测均 **200**。复核并纠正一处准确性问题：容器证据由「四个」更正为**六个容器 web/api/livekit/postgres/redis/minio 全程保持运行且健康**（本切片直接使用 web/api/postgres/minio）。
- **边界（未做事项，勿视为已完成）**：本切片是「生产-like 只读基线 + 备份与本地完整性验证」的**过程证据，不是 production readiness**；`production_ready=false` 保持不变，pending 不因备份成功而消解。未执行任何生产业务数据写入；未执行任何生产迁移（尤其 `alembic upgrade`——库仍停在 0026_paper_owner）；未做治理清理/归属迁移、审计链锚定或 WORM 处理；未执行 restore（备份只写本地 gitignored 目录）；未部署、未启停/重启任何服务或容器（六个容器 web/api/livekit/postgres/redis/minio 全程健康运行，本切片直接使用 web/api/postgres/minio）；未打 git tag、未发 GitHub Release、未推镜像 registry（分支推送与 PR #31 合并见下方「合并状态回填」）；生产连接值（DB URL/凭据/S3 配置）、备份内容与业务 ID 有意缺席（不进 git、不进文档、不进终端输出）。
- **合并状态回填（2026-09-06）**：**PR #31 已合并**（merge commit `c9b38a38c99091a3df8e5a7a30e9e412b3ba7d4e`——常规 merge commit，父母为 `9b24880`（main）与 `1159ad1`（分支最终 head），非 squash/rebase/force push），合并后 main CI run **33974637698** 三 job 全绿（API（ruff / pytest / migration）/ Web（typecheck / lint / build）/ Docker（compose build + healthy + smoke）），API 日志 **1395 passed / 5 skipped in 272.98s**——M11-11 证据切片收口。M11-12 分支基线 `1159ad1` 的 tree 与该合并后 main 完全一致。

## 前一任务（M11-10 隔离本地 full release-check 一键编排器，PR #30 已合并）

**M11-10 隔离本地 full release-check 一键编排器（实现 + 测试 + 文档，PR #30 已合并）**（分支 `feature/m11-10-isolated-release-check-runner`，基于 main `ee51b7d69c9a67fb46622ea9018f056680990c38`——即 PR #29（M11-09 证据切片）合并后 main；新增 `services/api/app/ops/release_check_isolated.py` + `services/api/tests/test_release_check_isolated.py` + `app/ops/cli.py` 注册子命令 + DEVELOPMENT.md 新节与本台账条目）：

- **目标**：把 M11-09 的人工隔离流程（一次性 gitignored SQLite -> `alembic upgrade head` -> 127.0.0.1 回环临时 uvicorn -> `/health` 就绪 -> full 模式 10 项门禁 -> JSON 证据原子落盘 -> 关停临时 API）收敛为一条命令 `python -m app.ops.cli release-check-isolated [--workdir DIR] [--output PATH] [--health-timeout SECONDS] [--json]`——复杂度留在系统里，操作者只需一条命令；既有 `release-check` 门禁语义零改动复用（`execution_scope=full` 同一证据契约，可直接作 readiness/rehearsal 的 `release-check.json`（工具产物，不入库） 证据）。
- **实现要点**：① **护栏先于一切副作用**（exit 2，不建目录/不迁移/不启服务/不写证据）——工作区与证据输出必须位于 gitignore 的 artifacts/temp（复用 `is_safe_artifact_path`，已过护栏工作区内嵌套证据路径同样放行），工作区 symlink 一律拒绝，一次性 SQLite 已存在即拒绝（保护既有证据绝不改写）；② **fail-closed 编排**——迁移失败 => 不启动临时 API、不写证据；`/health` 限时未就绪 => 不执行门禁、不写证据（附 uvicorn 日志尾部诊断）；证据复用 CLI 共享 `_write_report_atomic` 原子落盘（失败旧报告字节原样、无 `.tmp` 残留、不打印门禁结论）；③ **临时 API 保证关停**——`finally` 路径 terminate -> 限时等待 -> kill 兜底并复核进程已回收，关停失败即使门禁全绿也如实降级 exit 2 提示人工核查，不留常驻子进程（单进程无 reload/workers 即完整进程树）；④ **环境隔离**——子进程环境显式构造：剥离继承的 `AUTH_SECRET`/`AIOS_PG_TEST_URL`/`DATABASE_URL`，显式注入 `APP_ENV=development`、`VOICE_MODE=local`、`HOST_BIND_IP=127.0.0.1`、`DATABASE_URL=<一次性 SQLite>`；所有对外消息过 `redact_secrets`。
- **退出码**：全绿=**0** / 门禁真实 fail=**1**（证据照常落盘）/ 护栏或编排失败=**2**（无证据）。产物（一次性 SQLite、uvicorn.log、证据 JSON）全部留在 gitignored `artifacts/release-check-isolated/` 本地（缺省唯一 `run-<UTC>-<pid>-<seq>` 目录），不入 git。
- **验证状态（2026-09-05，分支本地口径）**：① 聚焦 `pytest services/api/tests/test_release_check_isolated.py -q` **30 passed**（护栏先行/迁移失败短路/健康超时诊断/全绿与门禁 fail 两形态证据/环境剥离与注入/关停三路径与 kill 失败如实抛/门禁异常仍关停/关停失败降级/证据写失败旧报告保留/health 轮询四形态/日志尾部脱敏/CLI 注册与 `--json`）；② `python -m ruff check services/api` 全绿；③ `git diff --check` 干净；④ **真实 full 一键实跑已由 Codex 本机执行并复核（2026-09-05）**——repo venv、从 `services/api` 执行 `python -m app.ops.cli release-check-isolated --workdir D:\AI Learning OS\ai-learning-os\artifacts\m11-10\run-codex-real-01 --output D:\AI Learning OS\ai-learning-os\artifacts\m11-10\run-codex-real-01\release-check-isolated.json`：**exit 0**；编排自动绑定临时 API `http://127.0.0.1:53898`（仅回环），结束后以 `terminated` 关停，事后复核 53898 端口零监听、uvicorn PID 51968 进程已不存在（无残留子进程）；证据 `execution_scope=full`、**all_green=true**、total=10 / passed=10 / failed=0 / not_executed=0，generated_at 2026-09-05T10:39:54.509475+00:00，2564 bytes、SHA256 `F45393E23EDD3205013475C59D5101E5E7AF1F5D6A2E3A0BF84484F27F477FC5`；10 项门禁全 pass——api-lint、web-lint、web-typecheck、web-build、api-test（**1318 passed / 82 skipped in 188.04s**）、migration（current==head==0027_audit_chain）、backup（aios-backup-v1，30 tables，1 file）、voice（live：local，audio/wav 17324 bytes）、license（live：api deps 15 / web ok / models 7 / sources 6）、e2e（live：walkthrough 5 steps，1364 ms）；⑤ **Codex 独立复跑**——聚焦 isolated 测试 + 既有 release-check 测试共 **62 passed**，`python -m ruff check services/api` 保持全绿。
- **边界（未做事项，勿视为已完成）**：`all_green=true` 只表示隔离本地运行面 10 项门禁真实通过（development 配置、auth-off、VOICE_MODE=local、一次性 SQLite、127.0.0.1 回环），**不是 production readiness、不授权生产发布**；`production_ready=false` 保持不变。不连接/不写任何生产 DB、不部署、不打 git tag、不发 GitHub Release、不推镜像 registry、不读取/输出任何密钥；一次性 SQLite 与证据留 gitignored 本地，不入 git；实跑工作区 `artifacts/m11-10/run-codex-real-01/`（一次性 SQLite、uvicorn.log、证据 JSON）同样全部留 gitignored 本地、不入 git，uvicorn.log 中自动生成的业务/资源/课程/试卷/考试 ID 不复制进任何文档（本条目不含此类 ID）。

## 前一任务（M11-09 隔离本地环境 full release-check 实跑证据，PR #29 已合并）

**M11-09 隔离本地环境 full release-check 实跑证据（文档-only 改动面，PR #29 已合并）**（分支 `feature/m11-09-release-check-full-local-evidence`，基于本地 `e545083d826dc1f009ce95a43b6ae6110cbe50f2` 创建——该提交 tree `5ec64753f1756178367ffba38116cc8d8dc1151a` 与远端 main `5f07592789eef31bbe71707d0a32efa28288c49b` 的 tree 完全一致；证据切片仅新增 `docs/evidence/m11-09/README.md`、`docs/evidence/m11-09/summary.json` 与本台账条目，Python/TS/infra 工程代码零改动）：

- **目标**：补「full release-check 真实实跑」证据——M11-08 已证 local-only 七项的过程证据（live 三项 not_executed、`all_green=false`）；本切片在隔离本地环境（一次性 gitignored SQLite + 127.0.0.1 回环临时 API）以 full 模式真实执行全部 10 项门禁（含 voice/license/e2e 三项 live 检查），以 `--json --output` 落盘 gitignored 机器可读证据，记录人读 + 机器可读双份（`docs/evidence/m11-09/`）。
- **实跑内容（2026-09-05，Codex 本机执行）**：① **前置一次性安全本地 DB**——gitignored SQLite `artifacts/m11-09/release-check-full.sqlite`（本机临时库，非任何生产/共享库）：首次 `alembic upgrade head` 因父目录 `artifacts/m11-09/` 不存在、alembic 无法打开数据库而失败（发生在打开数据库阶段，**未产生半成品库**），创建目录后重跑成功，current==head==**0027_audit_chain**；② **临时 API**——repo venv `uvicorn app.main:app` 绑定 `http://127.0.0.1:8017`（仅回环），环境 `APP_ENV=development`、`VOICE_MODE=local`、`HOST_BIND_IP=127.0.0.1`、清除 `AUTH_SECRET`（本地 auth-off 如实状态）、`DATABASE_URL` 指向一次性 SQLite、清除 `AIOS_PG_TEST_URL`；启动后 `/health` status=ok、`/api/v1/voice/providers` 显示 voice_mode=local、ASR=fake、TTS=tone；③ **full 门禁**（从 `services/api`，repo venv）——`..\..\.venv\Scripts\python.exe -m app.ops.cli release-check --api-base http://127.0.0.1:8017 --db-url sqlite+aiosqlite:///../../artifacts/m11-09/release-check-full.sqlite --json --output D:\AI Learning OS\ai-learning-os\artifacts\m11-09\release-check-full-local.json`：**exit 0**，`execution_scope=full`、**all_green=true**、total=10 / passed=10 / failed_ids=[] / not_executed_ids=[]；10 项全 pass——api-lint（All checks passed）、web-lint、web-typecheck、web-build、api-test（**1288 passed / 82 skipped in 183.90s**）、migration（current==head==0027_audit_chain）、backup（aios-backup-v1，30 tables，1 file）、voice（live：voice_mode=local，synthesize audio/wav 17324 bytes）、license（live：api deps 15、web ok、models 7、sources 6）、e2e（live：walkthrough 5 steps，1347 ms）；证据 2564 bytes、SHA256 `84BAE45C25B7AD5C27565F84AE0B4424C3ADE5F6F9461FE439281E5B618B76D3`（本机重算一致）、generated_at 2026-09-05T09:52:03.389634+00:00；④ **临时 API 关停**——门禁结束后 Codex 正常 Ctrl+C 关闭，uvicorn 日志显示 shutdown complete，随后 8017 端口无监听。
- **结论与边界（勿误读）**：`execution_scope=full` 且 `all_green=true` 只表示「**隔离本地环境**的全部 10 项门禁真实执行且全过」——运行面是 development 配置、auth-off（AUTH_SECRET 清除）、一次性 gitignored SQLite、VOICE_MODE=local（ASR=fake/TTS=tone，非真实云语音）、127.0.0.1 回环临时 API，**不是生产环境发布门禁，不得当作 production readiness 或生产发布授权**；`production_ready=false` 保持不变。未连接/未写任何生产 DB、未部署、未打 git tag、未发 GitHub Release、未推镜像 registry、未读取/输出任何密钥、不输出任何业务 ID；JSON 证据与一次性 SQLite 留在 gitignored `artifacts/m11-09/` 本地，不入 git。

## 前一任务（M11-08 release-check 本机实跑证据，无 DB URL vs 显式安全 DB）

**M11-08 release-check 本机实跑证据（无 DB URL vs 显式安全 DB）（文档-only 改动面，工作树未提交待审）**（分支 `feature/m11-08-release-check-local-evidence`，基于 main `062bb519a26565693b96f539dc2fd6003392026a`——即 PR #27（M11-07 证据切片）合并后 main；证据切片仅新增 `docs/evidence/m11-08/README.md`、`docs/evidence/m11-08/summary.json` 与本台账条目，Python/TS/infra 工程代码零改动）：

- **目标**：补「release-check `--local-only` 真实实跑」的过程证据——Codex 在本机用 repo venv 从 `services/api` 执行两轮真实门禁（两轮执行前均清除 `DATABASE_URL` 与 `AIOS_PG_TEST_URL`），各以 `--json --output` 落盘 gitignored 机器可读证据，记录人读 + 机器可读双份（`docs/evidence/m11-08/`），并回答操作问题：无 DB URL 时 local-only 能否 7/7。
- **实跑内容（2026-09-05，Codex 本机执行）**：① **Attempt 1 无 DB URL**——`..\..\.venv\Scripts\python.exe -m app.ops.cli release-check --local-only --json --output D:\AI Learning OS\ai-learning-os\artifacts\m11-08\release-check-local.json`：**exit 1**，total=10 / passed=5 / failed=[migration,backup] / not_executed=[voice,license,e2e] / all_green=false；migration fail 为数据库 URL 未配置（alembic `_database_url` RuntimeError）、backup fail 为缺少 `--db-url` 或 `DATABASE_URL`——两门禁硬依赖 DB URL，缺省即 fail-closed；api-lint/web-lint/web-typecheck/web-build/api-test 均 pass（api-test **1288 passed / 82 skipped**，177.50s）；证据 2829 bytes、SHA256 `CBDB232E8B123795D8498699F1FFAD48D68984BA2A13743A24C00A018613C478`、generated_at 2026-09-05T09:25:00.092553+00:00；② **安全本地 DB 前置验证**——一次性 gitignored SQLite `artifacts/m11-08/release-check.sqlite`（本机临时库，非任何生产/共享库）：alembic upgrade head 后 current==head==**0027_audit_chain**，backup smoke 输出 `backup ok: aios-backup-v1 tables: 30 files: 1`（三件套落 `artifacts/m11-08/backup-smoke/`）；③ **Attempt 2 显式安全 DB**——同清除两环境变量后 `..\..\.venv\Scripts\python.exe -m app.ops.cli release-check --local-only --db-url sqlite+aiosqlite:///../../artifacts/m11-08/release-check.sqlite --json --output D:\AI Learning OS\ai-learning-os\artifacts\m11-08\release-check-local-db.json`：**exit 0**，total=10 / passed=7 / failed=[] / not_executed=[voice,license,e2e] / **all_green=false**；本地七项全 pass（api-test **1288 passed / 82 skipped** in 185.32s；migration current==head==0027_audit_chain；backup aios-backup-v1、30 tables、1 file）；证据 2734 bytes、SHA256 `66C1226E5698BE443D0F335488FF8709911E69EEE46A0ADFE21A5D34A538F896`、generated_at 2026-09-05T09:29:34.459451+00:00。
- **操作结论**：无 DB URL 时 local-only **不能 7/7**（migration/backup 硬依赖 DB URL、双双 fail、exit 1）；显式安全本地 DB（一次性 gitignored SQLite）后本地七项 **7/7**、exit 0——但两轮 `all_green` 均 false：voice/license/e2e 三项 live 检查按 local-only 如实 not_executed，不冒充 pass。
- **边界（未做事项，勿视为已完成）**：本切片是 **local-only 过程证据**——live 三项未执行、`all_green=false`，**不能替代 full release-check**（full 未执行不得记 pass），**更不等于 production readiness**；`production_ready=false` 保持不变。未连接/未写入任何生产 DB（`--db-url` 仅指向本机一次性 gitignored SQLite）；未部署、未打 git tag、未发 GitHub Release、未推镜像 registry；未读取/输出任何密钥；两份 JSON 证据与一次性 SQLite、backup-smoke 产物均留在 gitignored `artifacts/m11-08/` 本地，不入 git。

## 前一任务（M11-07 RC artifact 本机取证与独立 verify，PR #27 已合并）

**M11-07 RC artifact 本机取证与独立 verify（文档-only 改动面，工作树未提交待审）**（分支 `feature/m11-07-rc-artifact-local-verify`，基于 main `b2d13dae9271820414a0e6a331b34a2a328819d3` 创建——即 PR #26（M11-06 证据切片）合并后 main；证据切片仅新增 `docs/evidence/m11-07/README.md`、`docs/evidence/m11-07/summary.json` 与本台账条目，Python/TS/infra 工程代码零改动）：

- **目标**：对 M11-06 记录的 RC artifact（id 9966304718，RC run 33955603683）补「本机文件级取证 + 独立 verify」证据——把下载、外层 zip 字节数/哈希核对、解压、包内校验和核对、repo venv 复跑 `release-candidate verify` 的完整取证链记录为人读 + 机器可读双份证据（`docs/evidence/m11-07/`），供后续发布决策引用。全程只读本机 gitignored 产物与 GitHub Actions/Artifacts 元数据；零生产连接、零生产写入、零密钥读取。
- **取证内容（2026-09-05，Codex 本机执行）**：① 取证对象——workflow「Release Candidate (manual only)」run **33955603683**（event=workflow_dispatch、head_sha=`f169c47c29f9529e7f0ff6c465bdf8bc1f617dd8`、状态 success）的 artifact：id **9966304718**、name `release-candidate-v0.1.0`、外层 zip **189076705** bytes、SHA256 `04025053A205F069474CFA6D7B8ACCEC157D06AF24838B11760C6DE19F85924C`、created_at 2026-09-05T08:37:34Z、expires_at 2026-09-19T08:37:16Z；② 下载至 gitignored `artifacts/rc-f169c47/release-candidate-v0.1.0.zip`，本机 `Get-Item` length **189076705** 与 Actions API size_in_bytes 一致、`Get-FileHash` SHA256 与 Actions API digest **完全一致**（下载字节 == GitHub 侧字节）；③ 解压到新建 gitignored 目录 `artifacts/rc-f169c47/package`（未覆盖已有目录），布局恰四文件：`aios-api-v0.1.0.tar`（338336256）/ `aios-web-v0.1.0.tar`（229956608）/ `release-manifest.json`（工具产物，不入库；2022）/ `SHA256SUMS`（260）；④ 包内 `SHA256SUMS` 恰覆盖三档——api tar `6ecb1287f5d2b6b7d7b47c85250dbcef3c87a2f563bc6c275db4c5770f5c6c32`、web tar `3a43eb7c95e5b2b37d1d646562e76013b988a0d12da3935dbfd18356e2176758`、manifest `536400dc58ec999be8bd85ca2b4144bf8f9b9920421312d429e76d4b76d81aed`；⑤ 从 `services/api` 用 repo venv 独立 verify（`..\..\.venv\Scripts\python.exe -m app.ops.cli release-candidate verify --package-dir D:\AI Learning OS\ai-learning-os\artifacts\rc-f169c47\package --version-file ..\..\VERSION`）：**ok=true、problems=[]、6/6 checks pass**（version_tag_consistency / version_file_consistency / checksums_coverage / 三个 archive_hash——api tar、web tar、manifest 档级哈希独立重算一致），输出 VERIFY OK，**未加载任何 Docker 镜像**（纯本地文件哈希复核）。**口径声明：外层 GitHub artifact zip digest（Actions API digest，对整包 zip 计算）与包内 SHA256SUMS（包内三档文件各自哈希）是不同对象，计算对象与用途都不同，不能互换或互相替代**——前者一致只证明下载字节与 GitHub 侧一致，档级完整性由独立 verify 的 6 项检查证明。
- **边界（未做事项，勿视为已完成）**：本切片是**本机文件级复核，不等于生产就绪**；`production_ready=false` 保持不变；不打 git tag、不发 GitHub Release、不推镜像 registry、不部署、不启停服务、不加载 Docker 镜像、不连接/写入生产 DB、不读取/输出任何密钥；取证产物只在 gitignored `artifacts/rc-f169c47/` 本地留存，不入 git。

## 前一任务（M11-06 最新 main Release Candidate 证据刷新，PR #26 已合并）

**M11-06 最新 main Release Candidate 证据刷新（文档-only 改动面，工作树未提交待审）**（分支 `feature/m11-06-latest-main-rc-evidence`，基于本地 `58016b7` 创建——该提交 tree `d56a893f3488a58718370d778abeecf382734a6a` 与远端 main PR #25 merge commit `f169c47c29f9529e7f0ff6c465bdf8bc1f617dd8` 的 tree 完全一致；证据切片仅新增 `docs/evidence/m11-06/README.md`、`docs/evidence/m11-06/summary.json` 与本台账条目，Python/TS/infra 工程代码零改动）：

- **目标**：在 PR #25（M11-05）合并进 main 后，刷新「最新 main 的 CI 与手动 Release Candidate」证据链——把远端 main 新 head、合并后 main CI、运维显式 workflow_dispatch 触发的最新 RC run 及其 artifact 逐项记录为人读 + 机器可读双份证据（`docs/evidence/m11-06/`），供后续发布决策引用。采集方式：GitHub Actions / Artifacts API 只读查询；RC run 由运维显式 workflow_dispatch 触发；全程无生产写入。
- **证据内容（2026-09-05 采集）**：① 远端 main 已到 `f169c47c29f9529e7f0ff6c465bdf8bc1f617dd8`（PR #25 merge commit，merged_at 2026-09-05T08:23:42Z）；② 合并后 main CI run **33955138480**：Web/API/Docker 三 job 全绿，API 日志 **1365 passed / 5 skipped**；③ 最新 main 手动 RC——workflow「Release Candidate (manual only)」run **33955603683**（https://github.com/swsgbl/ai-learning-os/actions/runs/33955603683）：event=workflow_dispatch、head_branch=main、head_sha=`f169c47c29f9529e7f0ff6c465bdf8bc1f617dd8`、状态 success、2026-09-05T08:33:50Z 至 2026-09-05T08:37:37Z；job「Build RC package (local scope, no publish)」全步骤 success，包括构建 API 镜像、构建 Web 镜像、compose 冒烟、独立 verify、artifact 上传；独立 verify 日志结论：manifest/校验和/逐档哈希全部一致（未加载 Docker 镜像），SHA256SUMS 恰覆盖 `aios-api-v0.1.0.tar`、`aios-web-v0.1.0.tar`、`release-manifest.json`（工具产物，不入库）；④ artifact：id **9966304718**、name `release-candidate-v0.1.0`、size_in_bytes **189076705**、digest `sha256:04025053a205f069474cfa6d7b8accec157d06af24838b11760c6de19f85924c`、created_at 2026-09-05T08:37:34Z、expires_at 2026-09-19T08:37:16Z、expired=false——**该 digest 是 GitHub artifact 外层 zip 的 digest（Artifacts API digest 字段），不是包内 SHA256SUMS 三档哈希的替代表示**（计算对象与用途不同，不可互相换算或替代；档级完整性以 run 内独立 verify 结论为准）。
- **验证状态（2026-09-05，分支本地，`AIOS_PG_TEST_URL`/`DATABASE_URL` 均未设置）**：① `pytest services/api/tests/test_release_candidate.py -q` **117 passed / 1 skipped**（skip 为 `AIOS_RELEASE_SMOKE=1` 显式开启的真实 Docker 冒烟门控项，属预期）；② `python -m ruff check services/api` 全绿（All checks passed）；③ `git diff --check` 干净。三项均通过——虽然本切片 docs-only，仍证明无意外代码改动。
- **边界（未做事项，勿视为已完成）**：不打 git tag、不发 GitHub Release、不推镜像 registry、不部署、不连接/写入生产 DB、不读取/输出密钥；`production_ready=false` 保持不变——**RC 成功不等于生产就绪**。

## 前一任务（M11-05 真实 PG backup-restore 演练证据端到端测试覆盖，PR #25 已合并）

**M11-05 真实 PG backup-restore 演练证据端到端测试覆盖已合并收口**（分支 `feature/m11-05-pg-backup-restore-evidence`，基于 main `ad37520`——PR #24 合并后 main——创建；最终 head `58016b7`；实现 + 测试 + 文档 + 台账）：

- **目标**：消除 M11-04 如实声明的边界「真实 PG 全链路演练（alembic 迁移 + 恢复 + 全等）未在本切片执行」——为 backup-restore-evidence 补 `AIOS_PG_TEST_URL` 安全门控（`pg_test_gate_from_env`）的真实 PG 端到端测试（复用 `test_backup_drill` 同一门控基础，但本测试额外要求源库固定 `ai_learning_os_test`——env 未设置或指向 `ai_learning_os_drill` 等其他白名单隔离库名时均在建立任何连接前 skip，避免把正在使用的源库当 drill 目标 DROP+CREATE；CI api job 的 postgres service 已设该 env 指向 `ai_learning_os_test` 自动覆盖），README/DEVELOPMENT 同步覆盖说明。验证的是演练工具链在隔离库上的端到端正确性，**不等于生产备份已演练**。
- **改动面**：仅 `services/api/tests/test_backup_restore_evidence.py`（新增第 9 节真实 PG 端到端 `test_real_pg_end_to_end_evidence_verified`）+ README/DEVELOPMENT 文档两处覆盖说明；工程代码（`backup_restore_evidence.py`/`cli.py`/`backup.py`）零改动。测试链路：真 PG 业务数据（TestClient 开考 + 全卷作答 B + 提交）→ 真 `run_backup`（断言 exam_sessions/answer_events/submissions 计数 >=1）→ 独立 `ai_learning_os_drill` 库（admin 连接 `DROP DATABASE ... WITH (FORCE)` + `CREATE`，用后即删、不碰源库）真实执行 CLI 全链路（alembic 迁移 + `run_restore` + 只读导出全等对账）=> exit 0；断言 stdout 纯 JSON 与证据文件一致、`restore_drill.verified=true`、`inserted_rows == manifest.tables` 计数总和、`manifest_sha256` 绑定备份 manifest 文件字节、备份目录字节全程不变、全部输出面零敏感（无 postgres URL/凭据/业务 exam_id/表名——「evidence」表名与 TOOL_ID `backup-restore-evidence` 子串碰撞单列排除）。
- **验证状态（2026-09-05，分支本地独立验证）**：① 未设置 `AIOS_PG_TEST_URL`：`pytest services/api/tests/test_backup_restore_evidence.py -q` **31 passed / 1 skipped**（skip 即新真实 PG 端到端门控项——与 `test_backup_drill` 共用 `pg_test_gate_from_env` 门控基础，gate 未启用即 skip；本测试另要求库名为 `ai_learning_os_test`，其他白名单库名同样连接前 skip）；② 安全 PG 下仅跑新测试：**1 passed / 32 deselected**（2.77s，真 alembic 迁移 + 恢复 + 只读导出全等对账全链路真实执行）——本次 `AIOS_PG_TEST_URL` 指向 `127.0.0.1:5433` 上的隔离库 `ai_learning_os_test`（门控白名单基础同 `test_backup_drill`，本测试额外固定源库为该库名），恢复目标是独立 `ai_learning_os_drill` 库；③ 未设置 `AIOS_PG_TEST_URL` 的四文件聚焦套件（test_backup_restore_evidence + test_backup_drill + test_release_readiness + test_cutover_rehearsal）：**165 passed / 3 skipped**；④ 安全 PG 下同四文件聚焦套件：**167 passed / 1 skipped**；⑤ 未设置 `AIOS_PG_TEST_URL` 的六文件关联回归（+ test_cutover_evidence_pack + test_release_checklist）：**237 passed / 3 skipped**；⑥ `python -m ruff check services/api` 通过；⑦ `git diff --check` 通过。**口径声明：CI 隔离 PG 测试通过不等于生产备份已演练**——本切片验证的只是演练工具链在隔离库上的端到端正确性；`production_ready=false` 保持不变。
- **边界**：不连接/不写生产 DB（只在白名单隔离测试库 `ai_learning_os_test` 宿主上的临时 drill 库执行）；不部署、不打 tag、不发 Release；不读取/输出任何 key/token/password；生产 business ID 不入 git。
- **合并状态回填（2026-09-05）**：**PR #25 已合并**（merged_at 2026-09-05T08:23:42Z；merge commit `f169c47c29f9529e7f0ff6c465bdf8bc1f617dd8`；PR head `58016b7`）。PR CI run **33954911567** 三 job 全绿，API 日志 **1365 passed / 5 skipped**；合并后 main CI run **33955138480** 三 job 全绿，API 日志同样 **1365 passed / 5 skipped**——相比 M11-04 合并后 main run（33952546879）的 **1364 passed / 5 skipped 净增 1 passed**，证明新增真实 PG 端到端测试在 CI 真实执行而非跳过（CI api job 的 postgres service 提供 `AIOS_PG_TEST_URL` 指向 `ai_learning_os_test`，门控放行）。**口径保持：CI 隔离 PG 测试通过不等于生产备份演练**；`production_ready=false` 保持不变。M11-06 分支基线 `58016b7` 的 tree 与该合并后 main 完全一致。

## 前一任务（M11-04 backup-restore 演练证据导出器，PR #24 已合并）

**M11-04 backup-restore 演练证据导出器已合并收口**（分支 `feature/m11-04-backup-restore-evidence`，基于 main `687f699` 创建；实现 + 测试 + 文档 + 台账）：

- **目标**：为 release-readiness 的 `backup-restore` 门 / cutover-rehearsal 的 `backup-restore` 步提供可复现、脱敏、原子落盘的机器可读演练证据导出器——`python -m app.ops.cli backup-restore-evidence --backup-dir <artifacts路径> --restore-db-url <隔离PG URL> --output <artifacts路径> [--json]` 产出 `backup-restore.json`（工具产物，不入库；同契约自声明 `gate`+`step`，白名单提取面 `schema_version`/`manifest_sha256`/`created_at`/`restore_drill.verified`/`restore_drill.inserted_rows` 与两侧评估器一致）。此前该证据只能人工拼装。
- **实现**（新增 `services/api/app/ops/backup_restore_evidence.py` + `app/ops/cli.py` 注册子命令，复用 M6-06 backup/evidence 语义零重构）：① **护栏先于执行**（exit 2、不迁移/不恢复/不写输出）——备份目录必须位于 gitignore artifacts/temp（复用 `is_safe_artifact_path`）、真目录且 `manifest.json`（工具产物，不入库）/`database.json`（工具产物，不入库） 齐备合法（schema_version=aios-backup-v1、tables 非负整数计数表）；恢复目标 URL 必须过 `evaluate_pg_test_url` 隔离白名单（`ai_learning_os_test`/`ai_learning_os_drill` 及下划线前缀变体——主库/维护库/缺库名/非 PG 在建立任何连接前拒绝）；输出必须位于 artifacts/temp 且**不得位于备份目录内或等于备份目录**（备份目录精确文件集是 manifest 校验面）；备份目录/备份文件/输出 symlink 一律 fail-closed；② **演练只写隔离目标**——alembic upgrade head 子进程显式 `DATABASE_URL=<隔离URL>`（错误合并截断并抹 `://user:pass@` 凭据）→ `run_restore`（manifest 完整性校验先行）→ `dump_database` 只读全量导出；③ **诚实语义**——verified=true 仅当恢复后逻辑数据与备份 `database.json`（工具产物，不入库） 全等（表集合一致 + 逐表行多重集合全等，行序无关——关系表行序不属于逻辑数据，PG 无 ORDER BY 返回序无保证）且 inserted_rows == manifest.tables 计数总和；不一致 => verified=false 证据照常原子落盘、exit 1，不伪装 pass；迁移/恢复/导出失败 => exit 2 不产证据（旧 evidence 字节原样保留、无 .tmp 残留，复用 CLI 共享 `_write_report_atomic`）；④ **输出零敏感**——只含白名单标量（tool/gate/step/schema_version/manifest_sha256/created_at/restore_drill），无 DB URL/凭据/备份内容/表名/业务 ID；manifest_sha256 绑定 manifest.json 文件字节，created_at 为演练执行时刻；`--json` 时 stdout 纯 JSON、提示走 stderr；⑤ cutover 时间线口径同步——`cutover_rehearsal.STEPS` 与 `cutover_evidence_pack.MANUAL_ENTRIES` 的 backup-restore 步来源命令更新为新子命令；README/DEVELOPMENT 增补 operator 用法、前置条件与安全边界。
- **测试**（新增 `services/api/tests/test_backup_restore_evidence.py`，31 项）：护栏先于执行（备份目录越界/缺文件/结构非法/symlink、主库/维护库/缺库名/非 PG URL、输出越界/位于备份目录内或等于备份目录/symlink——注入 fake 断言零调用零输出，拒绝消息不回显 URL 凭据；白名单前缀变体放行与边界拒绝）；成功路径（verified=true、exit 0、契约字段与 manifest 字节 sha256 逐项断言、备份目录字节全程不变、只打隔离 URL；runner 注入 clock 字段契约；**真实 SQLite 端到端**——真 `run_backup`/`run_restore`/dump 全等对账，无 PG 依赖；行序打乱仍全等）；诚实失败（注入行数不符/数据三形态不一致 => verified=false + exit 1；真实 SQLite 篡改 manifest 计数路径 verified=false）；执行失败（迁移/恢复完整性/导出/原子写四种 exit 2——旧 evidence 字节原样、无 .tmp、不打印结论、凭据抹除）；证据契约（verified 两形态直接过 `_eval_backup_restore`/`_step_backup_restore`（pass/pending），落盘文件经完整 `run_release_readiness`/`run_cutover_rehearsal` 消费同语义，敏感键/内嵌凭据扫描零命中）；零敏感（密码 marker 不进 stdout/stderr/证据文件、表名/业务 ID 不进证据）；CLI 注册（argparse 解析进 handler、main 分发、`--help` 端到端列出子命令、`--json` stdout 纯 JSON 与落盘一致且提示走 stderr）。既有 `run_backup`/`run_restore` 测试语义零改动（backup.py 未触碰）。
- **本地验证状态（2026-09-05，分支本地口径）**：聚焦 `pytest services/api/tests/test_backup_restore_evidence.py services/api/tests/test_backup_drill.py services/api/tests/test_release_readiness.py services/api/tests/test_cutover_rehearsal.py -q` **165 passed / 2 skipped**（PG/MinIO 门控跳过）；连带 `test_cutover_evidence_pack.py`（STEPS/MANUAL 措辞改动回归）+ `test_release_checklist.py` 共 **237 passed / 2 skipped**；`python -m ruff check services/api` 全绿；`git diff --check` 干净。真实 CLI 端到端抽查：主库 URL/输出入备份目录均 exit 2 零副作用；隔离 URL 护栏通过后 alembic 子进程真实执行、无 PG 时失败 exit 2 不产证据。
- **边界与未做事项**：不连接/不写生产 DB、不读取/不修改备份源库、不写生产、不部署、不打 tag、不发 Release、不 push；不读取/输出任何 key/token/password；未改动 artifacts/temp 既有内容（端到端抽查用临时目录已清理，不入 git）；生产 business ID 不入 git。**真实 PG 全链路演练（alembic 迁移 + 恢复 + 全等）未在本切片执行**（本机无隔离 PG 实例；CI 有 PG 集成环境）——护栏与诚实语义由注入式单测 + SQLite 真链路锁定，真实 PG 演练留给发布流程（与 test_backup_drill 的 PG drill 门控同口径）。
- **合并状态回填（2026-09-05）**：**PR #24 已合并**（state=MERGED，2026-09-05T07:26:10Z；merge commit `ad3752041f63d00d3fa805814aec22c8c9c53c57`——常规 merge commit，父母为 `687f699`（main）与 `c701da6`（分支最终 head），非 squash/rebase/force push），PR head `c701da6` CI run **33952330089** 全绿，合并后 main CI run **33952546879** 全绿——M11-04 收口（M11-05 分支基线 `ad37520` 即合并后 main；M11-04 边界中「真实 PG 演练留待覆盖」由 M11-05 承接）。

## 前一任务（M11-03 release-check 机器可读证据导出，PR #23 已合并）

**M11-03 release-check 机器可读证据导出已合并收口**（分支 `feature/m11-03-release-check-json`，基于 `e047356` 创建——tree 等同远端 main PR #22 合并后；实现 + 测试 + 文档 + 台账）：

- **目标**：为 `python -m app.ops.cli release-check` 增加 `--json`（stdout 纯 JSON，可管道给 jq）与 `--output <path>`（原子写 JSON 文件，两者可同用）的机器可读证据导出；JSON 契约兼容 release-readiness（`gate` 字段）/ cutover-rehearsal（`step` 字段）既有消费方——白名单提取面 `all_green`/`total`/`passed`/`failed_ids` 与两侧评估器一致，另有 `not_executed_ids`/`execution_scope`（full|local-only）/`checks`（id/title/kind/status/detail）扩展字段，计数自洽（passed + failed + not_executed == total）。九项门禁语义、命令、超时（900s）、环境隔离（`--db-url` 测试门控）与 live 检查逻辑零改动。
- **实现**（`services/api/app/ops/release_check.py` 新增纯函数 `build_release_check_evidence` + `app/ops/cli.py` 扩展 `_run_release_check`）：① **local-only 不冒充全绿（本切片核心修正）**——`--local-only` 下 e2e/voice/license 三项如实进 `not_executed_ids` 与 checks（status=not_executed）、`all_green=false`、`total` 覆盖本地 7 + live 3、`passed` 只统计真实 pass；`failed_ids` 只放真实 fail。退出码与证据分工：退出码仍按已执行门禁判定（local-only 本地七项全过=exit 0，不倒退），导出证据不因此伪装全绿（完整门禁 all_green 需 full 模式 10 项全 pass）；② detail 过 `redact_secrets` 抹 `://user:pass@` 形态凭据，字段名不含敏感键模式（可过下游证据装载层敏感键/内嵌凭据扫描）；③ `--output` 复用 `is_safe_artifact_path`（仅 gitignore 的 artifacts/temp，普通路径/越界 exit 2 且护栏先于门禁执行）+ CLI 共享 `_write_report_atomic`（同目录临时文件 + fsync + os.replace，symlink 拒绝；写入失败稳定 exit 2、无 traceback、旧报告字节原样保留、无 .tmp 残留、不打印门禁结论摘要防误读）；`--json` 同用时「报告已写入」提示走 stderr，stdout 保持纯 JSON；④ cutover evidence 口径修正——`cutover_rehearsal.STEPS` 与 `cutover_evidence_pack.MANUAL_ENTRIES` 的 release-check 步来源命令从 `--local-only` 改为 `--output`（full 模式含 live 三项），并明确 local-only 导出只能作本地过程证据、不能替代完整门禁/live 检查、full 未执行不得记 pass；⑤ README/DEVELOPMENT 同步用法与诚实语义文档。
- **测试**（`test_release_checklist.py` 新增 13 项，19→32）：builder 三形态（全绿 all_green=true / 真实 fail 计数诚实 / local-only 不虚报——10/7/not_executed 三项/failed_ids 空）；契约直验（生成的证据过 `_eval_release_check`（readiness）与 `_step_release_check`（rehearsal）两个评估器：白名单字段可提取、扩展字段不致 malformed、全绿=>pass、失败与 local-only=>blocked；`find_sensitive_key`/`find_embedded_credential` 零命中）；**落盘证据经完整 manifest 工具消费**（local-only 与失败两形态参数化：`run_release_readiness` 的 release-check 门与 `run_cutover_rehearsal` 的 release-check 步均诚实 blocked、绝不 malformed/missing）；detail 凭据抹除；argparse 真实注册（`--json`/`--output`/`--local-only` 解析进 handler）；CLI 行为（local-only 全过 exit 0 + 落盘证据 all_green=false；stdout JSON 与落盘文件逐字段一致且提示走 stderr；普通路径 exit 2 且不执行门禁；原子写失败 exit 2 无 traceback 旧报告保留无 .tmp 残留不打印结论；symlink 拒绝不写穿目标）。
- **本地验证状态（2026-09-05，分支本地口径）**：聚焦 `pytest services/api/tests/test_release_checklist.py services/api/tests/test_release_readiness.py services/api/tests/test_cutover_rehearsal.py -q` **164 passed**（基线 151 + 本切片新增 13：test_release_checklist 19→32）；连带 `test_cutover_evidence_pack.py`（STEPS/MANUAL 措辞改动回归）+ `test_release_candidate.py` 共 **321 passed / 1 skipped**；清除 `AIOS_PG_TEST_URL`/`DATABASE_URL` 后全量 `python -m pytest services/api -q` **1308 passed / 30 skipped**；`python -m ruff check services/api` 全绿；`git diff --check` 干净。
- **边界与未做事项**：不连接生产 DB、不写生产、不部署、不打 tag、不发 Release、不读取/输出任何密钥；未改动 artifacts/temp 既有内容；未 push；生产 business ID 不入 git。**本切片未执行完整 release-check 门禁实跑**（九项门禁含 npm build/全量 pytest，耗时以十分钟计；M11-02 证据已记录 local-only 曾被工具超时截断）——JSON 导出与诚实语义由注入式单测锁定，真实门禁执行留给发布流程。
- **合并状态回填（2026-09-05）**：**PR #23 已合并**（merge commit `687f699`），PR CI run **33950121821** 全绿，合并后 main CI run **33950309707** 全绿——M11-03 收口（M11-04 分支基线 `687f699` 即合并后 main）。

## 前一任务（M11-02 生产硬化与生产证据，PR #21 + PR #22 已合并）

**M11-02 生产硬化与生产证据已合并收口**（分支 `feature/m11-02-production-evidence`，基于 main `001ea26` 创建；证据切片仅改 `docs/evidence/m11-02/README.md`、`docs/evidence/m11-02/summary.json` 与本台账，工程零变更）：

- **切片 1（PR #21 已合并 main@001ea26）**：feature/m11-02-production-hardening 单提交 `794a76a8723bd75e688cd00cfefe3a7a782e044a`（fix(infra): derive dot-free compose project name in RC builder，M11-02 B-1）——main 首次 RC run **33938835814** 在 compose 冒烟启动即失败：`COMPOSE_PROJECT_NAME` 内嵌原始 tag（`aios-rc-v0.1.0`）而 docker compose 拒绝带点项目名（invalid project name；镜像真实构建已成功，失败严格发生在冒烟前）。修复以纯 bash 参数展开 `${TAG//./-}` 就地推导合法隔离项目名（`v0.1.0` → `aios-rc-v0-1-0`），镜像 tag 与归档名保持原样、清理语义不变（down --remove-orphans 永不带 -v）；回归测试 +8（源级：推导存在、裸 `aios-rc-${TAG}` 形态绝迹、镜像 tag 保留点；行为面：stub docker 记录每次 compose 的 COMPOSE_PROJECT_NAME，快乐路径与冒烟失败清理均断言全部 compose 调用处于合法无点项目名；映射非漂移：v0.1.0/v0.0.0/v1.0.0/v0.1.13/v10.20.30 参数化锁定 bash 语义 == 期望映射；**117 passed / 1 skipped**；红证：仅还原 export 行即 3 项红）。改动仅 `infra/build_release_candidate.sh` + `services/api/tests/test_release_candidate.py`；PR #21 常规 merge commit `001ea26b8eef308739e30f096a623582ded31771`。
- **RC 链路证据（GitHub Actions 元数据只读查询）**：失败 RC **33938835814**（main 首次，`c6ba0d3`）→ 分支成功 RC **33939403335**（含修复，全部步骤成功）→ main CI **33940183843**（`001ea26`，Web/API/Docker 三 job 全绿）→ main RC **33940204511**（`001ea26`，全绿）。main 产物 `release-candidate-v0.1.0`：size **189054719** bytes / sha256 `5c228fd705c5641e181ddd87f2e8cbe43c23bc32cf229cd21e238ce45b191db9` / 过期 **2026-09-19**。
- **只读基线（本机生产近似栈 HTTP/DB 只读采集）**：legacy papers total **792** / referenced **790** / unreferenced **2** / total_questions **1487**；draft 归属共 **6**（course-generation 3 / variant-question 3）；迁移前 preflight pass **1** / pending **4** / fail **0**；audit chain valid=**false** 且链表缺失（entries=0、audit_rows=0——`audit_chain_entries` 与 `audit_chain_state` 表缺失，迁移 0027 未执行）。
- **Provider 冒烟**：search / llm / cloud voice 均 **not_executed** 及缺口——search 缺 `SEARCH_CLOUD_ENDPOINT`；llm 缺 `LLM_ENDPOINT` 与 `LLM_MODEL`（宿主存在来源不明的 `LLM_API_KEY`，不得使用）；cloud voice 缺 ASR/TTS 六个配置槽位与 `ASR_SMOKE_AUDIO` 且无真实 WAV 音频。`release-check --local-only` 曾被工具超时截断且无有效输出，保持 not_executed、不得记为 pass。
- **切换演练**：rehearsal_ready=**false**（pass 2：ci-main、preflight-pre-migration；pending 2：legacy-papers、draft-ownership；blocked 1：audit-chain-verify；not_executed 8）。
- **结论**：**production_ready=false**——RC 流水线成功不等于生产就绪。采集边界：GitHub Actions 元数据只读查询 + 本机生产近似栈 HTTP/DB 只读基线采集；全程零生产写入，未执行迁移/治理/锚定/部署，未读取或输出密钥值。证据见 `docs/evidence/m11-02/README.md` 与 `docs/evidence/m11-02/summary.json`。
- **合并状态回填（2026-09-05）**：**PR #22 已合并**（merge commit `ca82901`），PR CI run **33948350786** 全绿，合并后 main CI run **33948520735** 全绿——M11-02 证据切片收口（本分支基线 `e047356` 的 tree 与合并后 main 一致）。

## 前一任务（M11-01 全站 GSAP 体验重设计，PR #20 已合并）

**M11-01 全站 GSAP 体验重设计已完成并合并**（feature/m11-01-gsap-experience-redesign，基于 main `d20b544` 创建分支；PR #20 已合并入 main——常规 merge commit `c6ba0d3f46ef44375331ed80a485367eb0a9c62e`（父母 `d20b544` 与 `9fdcd7c195e9758926afb2f34a46f199215926d9`，非 squash/rebase/force push），分支最终 head `9fdcd7c195e9758926afb2f34a46f199215926d9`；仅改 `apps/web`，API 路由/请求语义/考试权威边界/判分归属零改动）：

- **定位**：学习工作台（非营销站）的全站体验升级——引入 GSAP 动效体系 + 视觉从米黄升级为瓷白/墨色/深青/琥珀信号色，保持「砚席」克制可用的产品气质；明确不做 AI 紫渐变、装饰性循环动画、卡中卡。
- **动效基座**：锁定 `gsap@3.15.0` + `@gsap/react@2.1.2`（精确版本）；`lib/gsap.ts` 唯一注册点（registerPlugin(useGSAP, Flip)，按需不引 ScrollTrigger——工作台无装饰性滚动需求，控制包体）+ `useMotion` 封装（gsap.matchMedia 双条件 reduce/no-preference + mm.revert 清理，useGSAP scope 隔离）；`lib/motion.ts` MOTION 令牌（时长/缓动/位移/staggerFor）避免过度抽象。全部动效在客户端叶子组件（页面组件保持服务端承担数据/路由职责），transform/opacity 优先，reduced-motion 全功能保留。
- **逐面重设计**（10 个面全覆盖）：AppShell（桌面 active 下划线 scaleX 指示 + hover/focus、移动底栏指示点、路由进入过渡、底栏不遮内容、退出按钮 44px）；首页（hero→统计→模式 timeline 编排 + CountUp）；学习库（搜索/难度过滤 Flip 布局过渡 + 骨架屏/空态/错误态）；考场（题目方向感知切换、选项 aria-pressed 反馈、题号导航、倒计时 <60s 一次性脉冲、交卷确认对话框 role=dialog + 焦点管理 + Esc/遮罩关闭——计时与提交语义不变：服务端权威计时、幂等提交、断点续答）；语音（仅活跃时运行的聆听波形、跟读按钮状态反馈）；审阅（得分 CountUp、掌握度 RevealProgress、错题 aria-expanded 展开）；工作台（任务卡片编排、薄弱概念层级、遗忘风险）；治理（GovTabs role=tablist + 方向键/Home/End、队列变化编排、审计行展开，保持信息密度）；登录（错误 shake + 图标双通道、busy 态）；通用三态组件 LoadingState/EmptyState/ErrorState。
- **可访问性**：全局 :focus-visible 焦点环；移动端触控目标 >=44px（`min-h-11 md:min-h-9` 模式，桌面回到密度）；反馈图标+文字双通道（非仅颜色）；对话框焦点移入标题 + 关闭后还原触发元素。
- **修复的关键缺陷**：SubmitDialog 入场由 autoAlpha 改 opacity（visibility:hidden 会把聚焦的 h2 焦点丢回 body）；语音跟读输入框 flex-1 与 h-11 在 flex-col 下高度塌陷（326x17px 触控目标）→ `w-full sm:flex-1`；Button/Progress 语义补全（role=progressbar + aria-valuenow）。
- **验证**：`npm install`（两包精确锁定）/`typecheck`/`lint`/`build` 全绿（First Load JS 156-162kB）；真实浏览器 Playwright 套件 **186/186 通过**——1440x900 / 820x1180 / 390x844 / 360x800 四档视口 × 全部核心路由（内容渲染、路由切换、控制台零错误、零横向溢出、触控目标 >=44px、键盘焦点环、reduced-motion 全功能 + 无 opacity:0 卡死）、考场全流程（进入试卷→作答→交卷确认→提交→审阅，桌面/390/360 三档）、治理（admin 五 tab + 方向键切换 + 审计展开 + 移动端）、语音；隔离环境 = 本地 API 8001（SQLite 临时库 + 一次性 AUTH_SECRET）+ web dev 3001，账号仅存于隔离库；22 张截图 + results.json 存证 `docs/evidence/m11-01/`。API 未改动，API 测试未重跑（按任务边界）。
- **安全边界**：真实生产 DB 零连接零执行；未读取/输出任何 key/token/password（验证用 secret 为本地临时文件生成、chmod 600、命令替换传递未打印）；未打 git 标签、未发 GitHub Release、未推镜像 registry、未做生产部署。
- **PR#20 审查修复（Codex 独立审查两个交互缺口）**：① 匿名 header「登录」链接 `min-h-9`（36px）移动端触控不足 → `min-h-11 md:min-h-9`（移动 44px / 桌面紧凑保持 36px）；② SubmitDialog 补齐焦点圈定与滚动锁定——Tab/Shift+Tab 循环限制在对话框内（首/尾环绕 + tabIndex=-1 标题与焦点逃逸边界处理，capture 阶段拦截）、打开期间锁定 body 滚动（overflow 传播到视口 + 滚动条宽度补偿）并在卸载时恢复、提交中 `aria-busy` + 双按钮禁用时焦点回落标题（防禁用丢焦到 body）、监听仅挂载一次不随 onCancel/submitting 变化重挂；提交 API 与考试语义零改动。验证：`typecheck`/`lint`/`build` 全绿；Playwright 全量重跑 **250/250 通过**（新增 `anonymous-header` 6 项 + `dialog-a11y` 三视口 58 项：Tab 循环/边界环绕/滚动锁定与恢复/提交中焦点安全，短视口 390×568 下背景 scrollY=85 滚轮不动的真实锁定证据），results.json + 6 张新截图存证 `docs/evidence/m11-01/`。

## 前一任务（M10-17 本地 Release Candidate 包构建，PR #19 已合并）

**M10-17 本地 Release Candidate 包构建已完成并合并 main**（feature/m10-17-release-candidate，基于 origin/main `0513aaa0428b1cac03917d4c4849fa05911cfba8` 精确 commit 创建分支；PR #19 https://github.com/swsgbl/ai-learning-os/pull/19 已由 d20b544 合并；远程 head `938cf4dae601df4d652db3ad76c31655dc60a72e`——github.com:443 git 传输端点被网络重置/超时（直连 5 次 + 代理 7892 + gh-proxy 镜像 push 均失败，api.github.com 可达），分支经 GitHub REST API 逐对象上传（blobs/tree/commit/ref），全部 8 个文件 blob 取自本地提交的规范化字节、树内容与本地逐字节一致，仅 commit 元数据（时间戳/committer）致 SHA 与本地 `efdb085` 不同；远端 CI/合并证据待回填；**真实生产 DB 零连接零执行，未读取/输出任何 key/token/password，未打 git 标签、未发 GitHub Release、未推镜像 registry、未做生产部署/生产发布**）：

- **定位**：M10 系列收尾的发布物料切片——交付**本地** Release Candidate 包构建器：在干净 worktree 上同源构建 api/web 两镜像（钉本地 tag），compose local profile 冒烟通过后 `docker save` 独立归档，配 `release-manifest.json`（工具产物，不入库；版本/commit/镜像 ID/compose 哈希/归档哈希与大小/边界声明）+ `SHA256SUMS`（恰覆盖两归档 + manifest 自身），并提供不加载镜像的独立 verify。产物是本地 RC，**不是 production readiness 声明，不授权部署**。
- **实现**（新增 `infra/build_release_candidate.sh` + `services/api/app/ops/release_candidate.py` + `app.ops.cli release-candidate manifest|verify` 子命令 + `.github/workflows/release-candidate.yml` 手动 workflow）：① 构建序列 fail-closed——tag 严格 vX.Y.Z 且与 VERSION 逐字一致、worktree 干净并记录完整 SHA、输出目录必须在 gitignore 的 artifacts/temp 内新目录（symlink 组件/`..` 越界/非空已存在/artifacts-temp 本身一律拒绝）；② compose 冒烟用隔离项目名 `aios-rc-<tag>` + `AIOS_IMAGE_TAG=<tag>` + `--no-build`，`trap cleanup EXIT` 保证 `down --remove-orphans` 永不带 `-v`（绝不删卷）；③ manifest/SHA256SUMS 同目录临时文件 + `os.replace` 原子落盘，失败清理全部最终文件与临时文件（不留看似有效的半成品）；④ verify 只读本地文件重算 SHA-256（schema/必填字段/version-tag-VERSION 三方一致性/校验和覆盖面/逐档哈希+大小复核），「自洽篡改」（改 manifest 后重算 SHA256SUMS）由 schema/一致性门拦下；⑤ manifest 助手 AST 级守卫零 `os.environ`/零 subprocess/零网络 DB 引用；⑥ workflow 仅 `workflow_dispatch`（静态测试锁定无 push/pull_request/schedule），`permissions: contents: read`，产物以 upload-artifact 上传（保留 14 天，非 GitHub Release）。
- **测试**（新增 `services/api/tests/test_release_candidate.py` 110 项 = 109 常规 + 1 显式开启的真实冒烟）：tag/VERSION 一致性（严格形态/逐字相等/畸形拒绝）；路径护栏（护栏外/`..`/artifacts-temp 本身/已存在文件/symlink 目标与祖先全拒绝且零副作用）；manifest 必填字段与哈希独立重算、SHA256SUMS 覆盖面与确定性（无 generated_at 字节幂等）、混写拒绝、坏输入参数化拒绝、原子写失败零残留；verify 干净包 ok、篡改归档/manifest 字节/SHA256SUMS、覆盖面缺多、非法行、重复条目、多余/缺失文件全失败、三方一致性、自洽篡改 24 形态参数化全拦；零敏感（产物与 CLI 输出无密码/token/key marker、无凭据 URL 形态）；CLI 注册/退出码（0/1/2）矩阵；build 脚本契约（`bash -n`、源码级零发布动词——不打标签/push/login/gh release/kubectl/ssh、down 绝无 -v、AIOS_IMAGE_TAG + --no-build、docker save 独立归档、manifest/verify 子命令、symlink 组件检查）；**build 脚本行为面（stub git/docker/python + 真实 manifest 助手真实复现）**——快乐路径全序列断言（双 Dockerfile 构建/build arg/up -d --no-build/冒烟/down --remove-orphans 无 -v/docker save ×2/manifest+verify，包内恰四文件且真实 verify ok）、脏 worktree 早退零 docker/python 调用、tag 失配早退零 git/docker 调用、非空目录拒绝且既有文件不动、护栏外拒绝零残留、冒烟失败清理 compose 且不留包目录；workflow 静态契约（YAML 解析锁定 `on:` 恰为 workflow_dispatch——push/pull_request/schedule 出现即红、tag 输入必须可选、permissions 恰 contents: read、Linux runner、upload-artifact 上传、配置行零发布动词）；真实 Docker 构建冒烟仅 `AIOS_RELEASE_SMOKE=1` 显式开启（默认 skip，非 CI 依赖）。修复 stub 桩两处缺陷（Python 字符串 `\n` 生成真实换行拆断 bash 引号、镜像 ID 70 hex 不满足 64 hex 精确形态——该桩此前为死代码从未执行，行为面测试补齐后暴露并修复）。
- **文档**：README 新增「本地 Release Candidate 包（M10-17）」节（一条命令构建/独立 verify 用法/手动 workflow/边界）；DEVELOPMENT.md 新增「本地 Release Candidate 包（M10-17）」节（入口分工/构建序列/manifest 契约/独立 verify/手动 workflow/验证证据要求/安全边界）；PRIVACY.md 无需变更（纯本地构建与文件哈希，不触用户数据流）。
- **本地验证状态（2026-09-05，分支本地口径）**：聚焦 `pytest services/api/tests/test_release_candidate.py` **109 passed / 1 skipped**（修复 2 处测试失败——build 脚本输出文案误触禁用动词测试、workflow 缺 production readiness 精确短语——并补齐 stub 行为面/workflow 静态契约/真实冒烟门槛三组缺失测试后全绿；skip 项为 `AIOS_RELEASE_SMOKE=1` 显式开启的真实 Docker 冒烟）；清除 `AIOS_PG_TEST_URL`/`DATABASE_URL` 后全量 `python -m pytest services/api -q` **1287 passed / 30 skipped**（M10-16 基线 1178/29 + 净增 109/1）；`ruff check services/api` 全绿（修复 SIM102/F401/C408×2）；`bash -n infra/build_release_candidate.sh` 通过；`git diff --check` 干净；workflow 静态检查仅 `workflow_dispatch`（push/pull_request/schedule 无触发器）。
- **WSL bash 兼容返工（2026-09-05，PR #19 修复，仅测试脚手架零工程变更）**：独立验收发现 Windows/WSL 下 `pytest services/api/tests/test_release_candidate.py -q` **4 failed / 105 passed / 1 skipped**——根因在 `_bash_path()` 旧实现把路径当 `-c` 之后的定位参数传给 bash：WSL 的 `bash.exe` 启动器会丢弃定位参数（`$1` 恒空）并在外层 shell 预展开 `-c` 脚本里的 `$var`（也不转发 stdin），`wslpath -u ""` 恰好 rc=0 输出 `.`（另一环境形态是 interop PATH 混入的 Windows Git `cygpath` 被优先调用、输出 MSYS 视角 `/d/...` 在 WSL 下不存在），旧代码只查「rc=0 且非空」放行了 `.`，stub bin 目录因此变成 `.`、git/docker/python 桩没进 PATH，build 行为面测试实际读真实仓库的 git status（换行/文件模式差异显示大量 modified）。修复（`test_release_candidate.py` 内 `_bash_path()` 重写）：① `uname -s/-r` 环境判定——WSL（Linux 内核 + microsoft/wsl 标记）用 `/mnt/<小写盘>/` 词法映射（不依赖 interop PATH 里的 cygpath），Git Bash/Cygwin（mingw/msys/cygwin）用 `cygpath -u`，其余返回 None；② 所有 bash 调用改为「零 `$` 变量 + 路径单引号字面量内嵌」的扁平命令，规避启动器三坑；③ 结果双门校验——格式（非空/非 `.`/非 `..`/绝对路径）+ 存在性回验（Windows 侧最近存在的祖先经同一映射后在 bash 侧 `test -e` 必须为真），全部失败返回 None；④ python3 桩委派 Windows python 时把 `/mnt/<盘>/...` 参数经 `wslpath -w` 转回 Windows 形态（WSL bash 不做 MSYS 式 argv 路径转换；Git Bash/MSYS 自动转换不受影响、Linux CI 走原样透传分支）。本机验证（两配置口径）：强制 `shutil.which("bash")` 解析到 WSL `C:\Windows\System32\bash.EXE`（`uname -srm` = `Linux 6.18.33.2-microsoft-standard-WSL2`）时返工前复现 4 failed，返工后同配置聚焦 **109 passed / 1 skipped**；默认 Git Bash（`D:\Git\usr\bin\bash.EXE`）配置聚焦 **109 passed / 1 skipped**（`_bash_env()`=msys、cygpath 路径）；全量 `python -m pytest services/api -q` **1287 passed / 30 skipped**；`python -m ruff check services/api` 全绿；`git diff --check` 干净。行为面隔离性证据：WSL 配置下快乐路径测试断言 stub 调用日志含 `git status --porcelain`/双 Dockerfile 构建/`docker save -o`/`release-candidate manifest|verify` 且包内真实 verify ok——即 build 脚本确定命中 stub git/docker/python，与真实仓库干净度无关（脏 worktree 用桩内建 dirty 分支触发）。本次 push head 的远端 CI 结果待回填，不作预声明。
- **远端 CI 状态（2026-09-05 回填）**：PR #19 两个 push head 均 conclusion=success——远程 head `938cf4d` 触发 run **33932309563** https://github.com/swsgbl/ai-learning-os/actions/runs/33932309563 success；docs 回填 head `caf6075` 触发 run **33932366810** https://github.com/swsgbl/ai-learning-os/actions/runs/33932366810 **conclusion=success**：Web（typecheck/lint/build）、Docker（compose build + healthy + smoke）、API（ruff/pytest/migration）三 job 全部 SUCCESS。本切片新增的 release-candidate workflow 在 push/PR 下**零触发**（仅 workflow_dispatch；该 workflow 尚不在默认分支，API 查询 404 属预期）。合并状态待合并后另行回填。
- **未做事项（勿视为已完成）**：未连接/写入任何生产 DB；未读取/输出任何真实密钥；**未打任何 git 标签、未发 GitHub Release、未推镜像到任何 registry**（本切片产出只是本地 RC 包）；未部署/未启停生产服务/未碰生产集群与 SSH；真实 Docker 全链路构建冒烟未在本机执行（`AIOS_RELEASE_SMOKE=1` 门槛默认 skip，行为面由 stub 测试覆盖）；手动 workflow 尚未真实触发（触发证据待后续回填）；**不构成 production readiness 声明**。

**M10-16 生产切换证据包脚手架与操作手册已完成合并（含审核返工：审批评估器对 DRAFT 底稿元数据 fail-closed）**（feature/m10-16-cutover-evidence-pack，PR #17 https://github.com/swsgbl/ai-learning-os/pull/17 state=MERGED，2026-09-04T17:24:06Z 合并入 main；最终 head `b1297b654676421ecf8e63c76610368126efea71`，merge commit `eb4ea7390c4f8092f1826fcd726af3860fa1fca7`——常规 merge commit，父母为 `f5228a42af4a5db1c83d2f24ca505ebbe1dc585a` 与 `b1297b654676421ecf8e63c76610368126efea71`，非 squash/rebase/force push；基于 origin/main `f5228a42af4a5db1c83d2f24ca505ebbe1dc585a` 精确 commit 创建分支（fetch 遇 443 reset 按重试策略第 5 次成功，origin/main 哈希核验一致）；**真实生产 DB 零连接零执行，未访问真实外网 search/cloud voice/LLM 端点，未读取/输出任何 key/token/password/完整 DB URL，未做生产部署/生产发布**）：

- **定位**：M10-15 cutover-rehearsal 的配套切片——rehearsal 回答「证据齐不齐、绑没绑」，本工具回答「每份证据从哪来、怎么脱敏、怎么算通过、审批哈希怎么算」：交付本地 cutover evidence pack 脚手架与操作手册，覆盖 M10-15 全部 13 个 required steps 逐项六要素（证据文件名/来源命令或 runbook/脱敏要求/通过失败语义/人工授权要求/隔离 fixture 形态）。**真实生产操作必须人工逐项授权**：手册内出现的生产命令全部由运维显式授权后手动执行，本工具与 rehearsal 均不代为执行任何生产命令；模板与手册不代表生产验收。
- **实现**（新增 `services/api/app/ops/cutover_evidence_pack.py` + `app.ops.cli cutover-evidence-pack scaffold|approval-draft` 子命令）：① `scaffold --target-dir`——在用户显式指定且通过 artifacts/temp gitignore 护栏（复用 `is_safe_artifact_path`）的新目录生成 13 步证据模板（`.template.json`（工具产物，不入库） 命名）+ 锚文件副本模板（`audit-anchor.jsonl.template`）+ 手册 README（由 `MANUAL_ENTRIES`/`FIXTURE_FORMS` 数据渲染，step 矩阵复用 `cutover_rehearsal.STEPS` 单一事实源）；产物无时间戳（确定性字节），重复执行幂等零改写（逐字节一致才幂等，非空且不一致拒绝覆盖且既有字节不变）；② 模板防误用三层——`.template` 命名与 rehearsal 的 `KNOWN_EVIDENCE_FILES` 零相交（模板只进 unrecognized_files）、预填值全部 REPLACE-ME 字符串（类型/枚举故意不符，改名直用必 blocked）、DRAFT/REPLACE-ME 显著标注 + `_template_notice`；③ 路径护栏 fail-closed（exit 2）——任何已存在路径组件 symlink 拒绝、`..` 越界归一后护栏外拒绝、artifacts/temp 目录本身拒绝、已存在普通文件拒绝；④ `approval-draft --evidence-dir [--output]`——只读计算其余 12 步主证据与实际存在 supporting 文件（锚副本）的 SHA-256 底稿（cutover-approval.json 自身不绑定自己，`approval_file_present` 如实标注），输出固定 `draft: true` + `manual_fields_required` 人工必填清单 + 装载层问题摘要 `load_problems`（敏感键/内嵌凭据只报字段路径不回显值），仍是 DRAFT 须人工逐项确认；`--output` 复用 artifacts/temp 护栏并原子落盘；⑤ 不连 DB/网络/API、不读环境变量（AST 级零 `os.environ`/零引擎/零 HTTP 引用）、无 `--yes` 执行形态；⑥ **DRAFT 不可审批边界（审核返工补上）**——cutover_rehearsal 审批评估器对携带任一 DRAFT 底稿保留元数据字段（`APPROVAL_DRAFT_RESERVED_FIELDS` 十字段：draft/manual_fields_required/confirmation_required/step_evidence_missing/load_problems/approval_file_present/generated_at/notice/tool/evidence_dir）的审批记录 fail-closed 判 malformed => blocked：即使补齐 `step` 与全部人工审批字段、step/supporting 哈希精确匹配也不放行（此前评估器忽略未知字段，「底稿补齐后改名保留 draft 元数据」存在 pass 读法）；合法人工审批不得携带这些字段，审批人须从底稿哈希出发从零组装审批记录，不得在底稿文件上补字段改名；拒绝名单与底稿输出字段集合同步（底稿新增元数据字段漏登记即测试红）。
- **测试**（新增 `services/api/tests/test_cutover_evidence_pack.py` 37 项 + 返工新增 3 项 = 40 项；`test_cutover_rehearsal.py` 返工新增 12 项 = 75 项）：13 项模板/指南无漏项（产物恰 13 模板+锚副本+README、`MANUAL_ENTRIES`/`TEMPLATE_FIELDS`/`FIXTURE_FORMS` 与 STEPS 一一对应、README 逐步六要素 + 审批 SHA-256 计算 + 隔离 fixture 全链路 + 不代表生产验收/人工逐项授权声明、字节确定性）；模板防误用（模板名与 rehearsal 证据文件名零相交、脚手架目录直接跑 rehearsal 全 not_executed NOT READY 且模板只进 unrecognized、**13 个模板改名直用全部 blocked 绝无 ready 读法**、逐字段核对预填值无合法形态、锚副本模板改名 blocked）；路径安全与幂等/拒绝覆盖（护栏外/`..` 越界/artifacts-temp 本身/已存在文件/symlink 目标与祖先全拒绝且零副作用、空目录可写、幂等重放零改写含 mtime 不变、多余文件/被改模板/子目录占用名拒绝且既有字节不变复原后恢复幂等）；零敏感（模板无敏感键无内嵌凭据、全部产物无凭据 URL 形态字样、底稿对违规证据只报字段路径 marker 零泄漏）；approval-draft（哈希与文件字节 sha256 精确一致、缺文件如实列 missing、审批文件自身不进绑定、`approval_file_present` 标注、**证据变更后旧底稿哈希失配 => rehearsal blocked、新底稿重新绑定恢复 pass**、**底稿字节直接改名 cutover-approval.json => blocked 不会被误判 ready**、--output 越界拒绝/artifacts 内原子写）；**DRAFT 不可审批边界返工回归（审核发现「评估器忽略未知字段，底稿补齐人工字段后改名可 pass」）——`test_cutover_evidence_pack.py`：用 build_approval_draft 生成底稿、补齐全部合法审批字段但保留 draft 元数据 => cutover-approval blocked 且整体 not ready、移除全部 draft 专用元数据后 => pass/ready（两阶段同一测试锁定）；只保留单个 `draft` 字段同样 blocked；拒绝名单 `APPROVAL_DRAFT_RESERVED_FIELDS` 与底稿输出字段集合同步（底稿新增元数据漏登记即红）。`test_cutover_rehearsal.py`：十字段逐一混入合法审批（哈希本精确匹配）参数化均 blocked 且 reason 透出字段名、合法审批不携带这些字段仍 pass/ready 对照锚、跨模块同步守卫。红→绿实证：返工前评估器（HEAD `14b6089` 的 `_step_cutover_approval`）对「补齐全部字段+保留全部 draft 元数据+哈希精确匹配」的记录实测判 pass（缺陷确认），返工后同输入 MalformedEvidence => blocked**；文档化隔离 fixture 全链路（FIXTURE_FORMS 12 步可解析自声明正确、按 README 记载链路真实复现 `rehearsal_ready=true` 且 isolation_note 声明不代表生产验收）；CLI（注册/无 --yes argparse exit 2/main 分发/缺参 exit 2/护栏 exit 2 零副作用/坏证据目录 exit 2）；行为面（AST 级零 env/DB/网络引用）；rehearsal 共享层回归锚。
- **文档**：DEVELOPMENT.md 新增「生产切换证据包脚手架（M10-16）」节（CLI/定位/模板防误用三层/scaffold 路径护栏/approval-draft/审批 SHA-256 计算/隔离 fixture 全链路与不代表生产验收声明/安全边界）；PRIVACY.md 无需变更（纯本地模板/文档生成与哈希计算，不触任何用户数据流与出站请求）。
- **本地验证状态（2026-09-05，分支本地口径，最终 head `b1297b6`）**：聚焦 `pytest services/api/tests/test_cutover_evidence_pack.py` **40 passed**（原 37 + 返工 3）；`pytest services/api/tests/test_cutover_rehearsal.py` **75 passed**（M10-15 原 63 + 返工 12，四态/审批绑定语义零破坏）；`pytest services/api/tests/test_release_readiness.py` **57 passed**（共享 evidence_kit 层回归零破坏）；清除 `AIOS_PG_TEST_URL`/`DATABASE_URL` 后全量 `python -m pytest services/api -q` **1178 passed / 29 skipped**（M10-15 基线 1126/29 + 原 37 + 返工 15）；`ruff check services/api` 全绿；`git diff --check` 干净。本地全量数字为本条目记录的分支本地验证证据，远端 CI 结果见下条合并状态。
- **合并状态（2026-09-05 回填）**：PR #17 已合并入 main（state=MERGED，2026-09-04T17:24:06Z；merge commit `eb4ea7390c4f8092f1826fcd726af3860fa1fca7`，常规 merge commit——父母为 `f5228a42af4a5db1c83d2f24ca505ebbe1dc585a` 与 `b1297b654676421ecf8e63c76610368126efea71`，非 squash/rebase/force push；PR #17 head `b1297b654676421ecf8e63c76610368126efea71`）。远端 CI——PR #17 head `b1297b6` 触发 run **33899958167** https://github.com/swsgbl/ai-learning-os/actions/runs/33899958167 **conclusion=success**：Web（1m17s）、Docker（2m29s）、API（3m47s）三 job 全部 SUCCESS；合并后 main head `eb4ea73` 触发 run **33900379519** https://github.com/swsgbl/ai-learning-os/actions/runs/33900379519 **conclusion=success**，同样三 job 全部 SUCCESS（Web 55s、Docker 2m00s、API 3m33s）。本合并状态回填走独立 docs 分支 PR（docs/m10-16-merge-status-backfill，仅改本台账文件，工程零变更）；该回填 PR 打开期间不预声明自身最终 head/CI/合并证据，合并后再另行回填。
- **未做事项（勿视为已完成）**：未连接/写入任何生产 DB；未访问真实 provider 端点；未读取/输出任何真实密钥；未部署/未启停服务/未写 WORM/未追加锚点（无 `--yes` 形态）；未代审批（approval-draft 只是 DRAFT 底稿，审批是人工决策动作）；未做生产切换演练实际执行；**不构成 production readiness 声明**，生产切换仍按 DEVELOPMENT.md 各 runbook 另行走人工逐项授权流程。

**M10-15 生产切换演练编排器已完成合并**（feature/m10-15-cutover-rehearsal，PR #15 https://github.com/swsgbl/ai-learning-os/pull/15 state=MERGED，2026-09-04T16:19:23Z 合并入 main；最终 head `323024706498a15088b2305504d1e1399ccd3535`，merge commit `3c964f922abadf6f21dc324cf39d95098cad0dab`——常规 merge commit，父母为 `0d09f1c4544d4bd39fe97a4941793f8a493f4201` 与 `323024706498a15088b2305504d1e1399ccd3535`，非 squash/rebase/force push；基于 origin/main `0d09f1c4544d4bd39fe97a4941793f8a493f4201` 开发；**真实生产 DB 零连接零执行，未访问真实外网 search/cloud voice/LLM 端点，未读取/输出任何 key/token/password/完整 DB URL，未做生产部署/生产发布**）：

- **定位**：与 release-readiness（M10-11 发布审批门矩阵）分工——交付按**生产切换时间线**组织 13 个 required steps 的只读演练编排器（pre-window 7 步 → pre-migration 2 步 → post-migration 3 步 → cutover 1 步）。**隔离 rehearsal**：不代表生产验收，也不授权生产写入/发布；`rehearsal_ready` 仅说明演练时间线 13 步证据齐备且审批绑定完整，生产放行仍须按各 runbook 人工执行。不是 release-readiness 的改名复制——preflight 拆 pre/post 两步、audit-chain 拆 verify/anchor 两步、provider-smoke 拆 search/cloud-voice/llm 三步，各步独立证据与失败语义，任一 provider 的 fail/not run 不再被同文件其他 provider 的 pass 掩盖。
- **实现**（新增 `services/api/app/ops/cutover_rehearsal.py` + `app.ops.cli cutover-rehearsal --evidence-dir [--json] [--output]` 子命令）：① 四态语义 `pass`/`pending`/`blocked`/`not_executed`——missing（无证据文件）/冒烟 not run/缺审批或审批覆盖缺口 => `not_executed`；malformed（结构不符/自声明 step 错位/计数自相矛盾/敏感键）/tampered（审批哈希失配/锚文件副本校验失败）/fail（CI failure/release-check 未全绿/preflight fail/链 invalid/冒烟 fail）统一映射 `blocked`；待人工（治理计数 >0/锚定落后/WORM 未归档/恢复演练未 verified/post 预检 pending）=> `pending`；② 分步要点——preflight-pre 无 fail 即 pass（迁移前 pending/not_configured 属预期不阻断，放行仍需 post 证据）、preflight-post 要求放行形态（无 fail 且无 pending/not_configured 且 pass>0）、audit-chain-verify 与 anchor 独立评估（链 invalid 先 blocked）、三类 provider 冒烟独立 step；③ 顶层优先级 blocked > pending > not_executed > ready，manifest 输出 `blockers`（全部 blocked 步及原因）与 `next_actions`（全部非 pass 步的逐步动作建议）；④ 审批哈希绑定（主 step 与 supporting 双轨）——`supporting_evidence` mapping（文件名 -> 64 位小写 sha256）必填且必须精确覆盖当前实际 supporting 文件集合（当前仅 `audit-anchor.jsonl` 锚副本；目录无 supporting 文件时必须为空 mapping），缺审批/未覆盖其余 12 步/未覆盖 supporting 文件 => `not_executed`（`coverage_gaps`/`supporting_coverage_gaps` 透出）、主 step 或 supporting 哈希与当前证据失配或引用当前不存在的 supporting 文件 => `blocked`（`hash_mismatches`/`supporting_hash_mismatches` 透出）、未知 supporting 文件名/非 64 位小写 hex/缺字段 => malformed => blocked、note 只验证非空不回显、`approved_by` 只做记录不做身份认证——supporting 绑定补上「主 step JSON 哈希盖不到锚副本被替换成另一份自洽副本」的完整性缺口；⑤ `isolation_note`/`no_execution_note`/`identity_note` 固定透出。
- **共享证据层提取（最小重构，零行为变更）**：新增 `services/api/app/ops/evidence_kit.py`——路径护栏（evidence-dir 真目录/非常规文件/任何 symlink fail-closed）、JSON 对象装载、SHA-256、敏感键与内嵌凭据递归扫描、最终 manifest scrub、严格 schema 校验原语（req* 系列）、治理批次计数，从 release_readiness 原样提取；release_readiness 与 cutover_rehearsal 共用同一实现，安全语义不漂移（既有 57 项 release_readiness 测试保持全绿，CLI 的 `EvidenceInputError` import 源同步迁移）。
- **测试**（新增 `services/api/tests/test_cutover_rehearsal.py` 63 项）：step 矩阵稳定（恰 13 步/全 required/时间线顺序锚点——pre 先于 post、verify 先于 anchor、审批收尾/文件名唯一/EVALUATORS 全覆盖）；CLI 注册与无 `--yes`（argparse exit 2）与 main 分发；全 pass + 哈希绑定审批 => ready/exit 0/每步 sha256 独立重算一致；四态映射（空目录全 not_executed、fail 类参数化 4 形态 blocked、malformed 参数化 5 形态 blocked、非法 JSON blocked、敏感键/内嵌凭据 blocked 且值零回显）；拆分语义（preflight-pre 有 pending 仍 pass、fail blocked、phase 错位 blocked、四计数全 0 blocked、post 有 pending => pending；verify invalid 与 anchor 独立；锚副本完好 pass+supporting/篡改 blocked；三冒烟独立一 fail 一 pass 一 not run 互不掩盖且 blocked 优先）；审批绑定（缺失/覆盖缺口 => not_executed、主 step 哈希失配 => blocked 且被改步仍 pass、note 零回显、未知 step 引用 blocked）；审批 supporting 绑定 9 项（含锚副本全 pass 且 covered_supporting 透出、**审批后把锚副本替换为另一份仍自洽且锚点数相同的副本——anchor 步仍 pass 但 approval 变 blocked 且替换副本正文零回显**、supporting 覆盖缺口 => not_executed、supporting 哈希失配 => blocked、审批引用当前不存在的 supporting 文件 => blocked、未知 supporting 文件名/非 64 位小写 hex/缺字段参数化 3 形态 malformed => blocked、无 supporting 文件且空 mapping 通过）；顶层优先级三组合逐一锁定；路径护栏与 IO（evidence-dir 不存在/普通文件/symlink/目录内 symlink/文件名被目录占用 exit 2；--output 非 artifacts/temp 拒绝、artifacts 原子写无 .tmp 残留、输出 symlink 拒绝不写穿目标、输出父级被占 exit 2 旧报告保留不打印步骤结论摘要）；只读与零敏感/零 DB/零网络（两轮完整 pass 运行全部证据字节不变含锚副本、毒化 env 零读取、生产 ID/密码/token/key marker 在 JSON/摘要/输出文件零泄漏、isolation_note 措辞锁定、模块代码面零 DB/网络/env 引用、未识别文件仅文件名+sha256）。
- **文档**：DEVELOPMENT.md 新增「生产切换演练编排器（M10-15）」节（定位与分工/step 矩阵与拆分理由/四态语义/顶层判定/审批绑定/输出脱敏与路径边界/共享证据层），release-readiness 节同步标注 evidence_kit 复用；PRIVACY.md 无需变更（纯本地只读工具，不触任何用户数据流，与 release-readiness 同口径）。
- **本地验证状态（2026-09-05，分支本地口径，最终 head `3230247`）**：聚焦 `pytest services/api/tests/test_cutover_rehearsal.py` **63 passed**（含 supporting 绑定返工新增 9 项）；`pytest services/api/tests/test_release_readiness.py` **57 passed**（共享 evidence_kit 层回归零破坏）；清除 `AIOS_PG_TEST_URL`/`DATABASE_URL` 后全量 `python -m pytest services/api -q` **1126 passed / 29 skipped**（M10-14 基线 1063/29 + 净增 63）；`ruff check services/api` 全绿。本地全量数字为本条目记录的分支本地验证证据，远端 CI 结果见下条合并状态。
- **合并状态（2026-09-05 回填）**：PR #15 已合并入 main（state=MERGED，2026-09-04T16:19:23Z；merge commit `3c964f922abadf6f21dc324cf39d95098cad0dab`，常规 merge commit——父母为 `0d09f1c4544d4bd39fe97a4941793f8a493f4201` 与 `323024706498a15088b2305504d1e1399ccd3535`，非 squash/rebase/force push；PR #15 head `323024706498a15088b2305504d1e1399ccd3535`）。远端 CI——PR #15 head `3230247` 触发 run **33893909589** https://github.com/swsgbl/ai-learning-os/actions/runs/33893909589 **conclusion=success**：Web、API、Docker 三 job 全部 SUCCESS；合并后 main head `3c964f9` 触发 run **33894478606** https://github.com/swsgbl/ai-learning-os/actions/runs/33894478606 **conclusion=success**，同样三 job 全部 SUCCESS（Web 1m14s、Docker 2m49s、API 3m58s）。本合并状态回填走独立 docs 分支 PR（docs/m10-15-merge-status-backfill，仅改本台账文件，工程零变更）；该回填 PR 打开期间不预声明自身最终 head/CI/合并证据，合并后再另行回填。
- **未做事项（勿视为已完成）**：未连接/写入/迁移/清理任何生产 DB；未访问真实外网 search/cloud voice/LLM 端点（冒烟证据文件由运维显式生成后放入 evidence 目录，本工具只读）；未读取/输出任何真实密钥；未部署、未启停任何服务、未写 WORM、未追加审计锚（工具无 `--yes` 执行形态）；未做生产切换演练的实际执行（本切片只交付编排器与证据契约，真实演练需运维按 runbook 逐步导出证据）；**不构成 production readiness 声明**，生产切换仍按 DEVELOPMENT.md 各 runbook 另行走人工审批流程。

**M10-14 运行观测快照已完成合并**（feature/m10-14-ops-snapshot，PR #13 https://github.com/swsgbl/ai-learning-os/pull/13 state=MERGED，2026-09-04T13:19:59Z 合并入 main；最终 head `13b033b2e3d034c9ac1fd063c8f2e8c61ba47f91`，merge commit `6337d46a218309ecfb562887a1fad8842e6c2d9f`——常规 merge commit，父母为 `52edfe9e9276bb16068f2afab15f588701cb5bdb` 与 `13b033b2e3d034c9ac1fd063c8f2e8c61ba47f91`，非 squash/rebase/force push；基于 origin/main `52edfe9e9276bb16068f2afab15f588701cb5bdb` 开发；**真实生产 DB 零连接零执行，未访问真实外网 search/cloud voice/LLM 端点，未读取/输出任何 key/token/password/完整 DB URL，未做生产部署/生产发布**）：

- **定位**：补齐 runbook（docs/delivery/12 第 7 节「观测与告警」）要求的最小运行观测基础能力——新增只读 admin-only 聚合快照端点，供运维判断解析队列、治理积压、语音会话、用户角色等状态。**不是 Prometheus/Alertmanager 替代品，不做前端页面**——本切片只做最小可维护 API 快照。
- **实现**（新增 `services/api/app/ops/snapshot.py` + `app/api/routes/system.py` 挂 `GET /api/v1/system/ops-snapshot` + `ParseWorker.is_running()` 公开存活判定，成功语义零改动）：① 门禁与治理端点同口径——`require_admin`：auth on 未认证 401 / learner 403 / admin 200，auth off 本地单用户放行；② 仅持久 DB 模式可用——MemoryRepository/无 sessionmaker 503（固定 detail `Ops snapshot requires a database`），数据库异常同样 503 固定脱敏 detail（`Ops snapshot temporarily unavailable`）——不透出异常文本/连接串/host/db name/异常链；③ 快照内容只含聚合值与状态——`generated_at`（服务器 UTC）、`database_backend`（仅 sqlite/postgresql 类别）、`users_by_role`、`papers_total`、`resources_by_parse_status`、`parse_jobs_by_status`、`pending_review_drafts`（course_import/course_generation/paper_question/variant_question 四类，approved/rejected 不计入）、`voice_sessions_by_status`、`search_queries_total`、`audit_entries_total`、`worker_running`；Pydantic response model 锁定字段命名与类型；空表不伪造非零（分布空 dict/计数 0，结构稳定）；不输出 username、query 文本、title、正文、request_id、业务 ID、endpoint、模型 key；④ 查询在单个会话内只发 SELECT/COUNT/GROUP BY（零写入零状态变更，SQLite/PG 双方言），SQL 不在 route 重复。
- **测试**（新增 `services/api/tests/test_ops_snapshot.py` 12 项）：route 注册（openapi）与 response schema 白名单/类型/generated_at UTC；auth on 401/403/200 矩阵（文件 SQLite + promote 模式，同 test_admin_audit 口径）与 auth off 放行；聚合计数正确——受控 seed（2 learner + 1 admin + 导入卷 + 3 resources + 3 parse jobs + 四类 draft 各 2 pending/1 approved + 2 voice sessions + 1 search query + 3 条真实哈希链审计）后快照值与独立连接直查逐一相等；空表零结构稳定；`worker_running` SQLite 替身如实 false；**只读性——调用前后 SQLite 文件 sha256 与全部用户表行集合（frozenset 行元组）双断言完全不变**（字节级锁物理零写入、行集合锁语义零写入）；Memory 模式 503；DB 故障（不存在目录引擎）503 固定脱敏且无 URL/路径/异常类名/Traceback；敏感 marker（title/query/audit/note/username）注入后响应全文零回显；PRIVACY.md 披露存在性守卫。
- **文档**：DEVELOPMENT.md 新增「运行观测快照（M10-14）」节（用途/调用方式与门禁语义/字段语义逐项/只读与安全边界/非 Prometheus 替代品声明/后续告警接入边界——外挂抓取器采样，本仓库不引入监控后端）；PRIVACY.md 第一节如实披露 admin-only 只读聚合观测（无新增出站请求、无学习内容正文）+「声明-证据」表新增行，privacy 披露守卫测试复跑通过。
- **本地验证状态（2026-09-04，分支本地口径）**：聚焦 `pytest services/api/tests/test_ops_snapshot.py services/api/tests/test_privacy_disclosure.py` **16 passed**；清除 `AIOS_PG_TEST_URL`/`DATABASE_URL` 后全量 `python -m pytest services/api -q` **1063 passed / 29 skipped**（M10-13 基线 1051/29 + 净增 12）；`ruff check services/api` 全绿；`git diff --check` 干净；Web `typecheck`/`lint`/`build` 各跑一次通过。本地全量数字为本条目记录的分支本地验证证据，远端 CI 结果见下条合并状态。
- **合并状态（2026-09-04 回填）**：PR #13 已合并入 main（state=MERGED，2026-09-04T13:19:59Z；merge commit `6337d46a218309ecfb562887a1fad8842e6c2d9f`，常规 merge commit——父母为 `52edfe9e9276bb16068f2afab15f588701cb5bdb` 与 `13b033b2e3d034c9ac1fd063c8f2e8c61ba47f91`，非 squash/rebase/force push；PR #13 head `13b033b2e3d034c9ac1fd063c8f2e8c61ba47f91`）。远端 CI——PR #13 head `13b033b2` 触发 run **33876874375** https://github.com/swsgbl/ai-learning-os/actions/runs/33876874375 **conclusion=success**：Web、API、Docker 三 job 全部 SUCCESS（API Pytest 日志口径 **1088 passed / 4 skipped**）；合并后 main head `6337d46` 触发 run **33877479463** https://github.com/swsgbl/ai-learning-os/actions/runs/33877479463 **conclusion=success**，同样三 job 全部 SUCCESS。本合并状态回填走独立 docs 分支 PR（docs/m10-14-merge-status-backfill，仅改本台账文件，工程零变更）；该回填 PR 打开期间不预声明自身最终 head/CI/合并证据，合并后再另行回填。
- **未做事项（勿视为已完成）**：未连接/写入/迁移/清理任何生产 DB（测试全部 SQLite 文件替身）；未访问真实外网端点；未读取/输出任何真实密钥；`AIOS_PG_TEST_URL` 门控 PG 集成路径本切片未跑（全量为 SQLite 口径，聚合查询双方言 SQL 已按 SQLite/PG 兼容形态实现）；未做 Prometheus/Alertmanager/时序存储/告警规则/前端观测页面（超出切片边界）；未做生产部署/生产发布——**不构成 production readiness 声明**，生产切换仍按 DEVELOPMENT.md 各 runbook 另行走人工审批流程。

**M10-13 云语音真实端点冒烟契约与 provider 加固已完成合并**（feature/m10-13-cloud-voice-smoke，PR #11 https://github.com/swsgbl/ai-learning-os/pull/11 state=MERGED，2026-09-04T12:32:40Z 合并入 main；最终 head `c8a3e7230c4ac21020fc6dd420883b4a0217a98d`，merge commit `4ba28ad2d4957dbbd70059baca9f11c64e1d89c2`——常规 merge commit 方式，非 squash/rebase/force push；基于 main `3d4b3c9d43b90e849f83fe0ca526d877b029793e` 的内容等价本地 HEAD `708a56c` 开发（两侧树均已核实为 `2a32106f`）；因 main 侧 backfill 走 PR #10 的 `71b17c3`（树相同、历史不同），PR 创建后在分支上合并 origin/main 对齐历史——唯一冲突 `docs/PROJECT_STATUS.md` 以本分支版本解决（树前后不变零内容漂移；常规 push 非 force push，main 未动）；**真实生产 DB 零连接零执行，未访问真实云语音端点，未读取/输出任何真实 key，未做生产部署/生产发布**）：

- **定位**：补齐 M10-12 如实声明的「云语音 provider 真实端点冒烟仍未覆盖」边界——交付 cloud ASR/TTS 真实端点冒烟脚本（运维显式执行）并把两个云端语音 provider 的失败语义对齐 search provider 标准（固定脱敏文案 + 载荷校验），消除「配置了云端语音却无法可信验证」与「失败信息可能携带 endpoint/key」两个空洞。
- **provider 加固**（`services/api/app/voice/providers.py`，成功行为/latency/provider 字段零变化）：① 网络/超时失败 → `ProviderUnavailable` 固定文案（不再嵌 `str(cause)`——httpx 异常文本含请求 URL/endpoint）；② HTTP 非 2xx → 只透状态码（不回显响应正文）；③ ASR 载荷形状校验——顶层必须 JSON 对象、`text` 必须字符串、`confidence` 非数值即拒绝（旧实现 `float()` 会抛裸 ValueError 绕过脱敏）；④ TTS 音频校验——请求固定 `response_format=wav`，响应为空或不带 RIFF/WAV 头一律拒绝（不把非 WAV 字节冒充 wav）。
- **冒烟脚本**（新增 `infra/smoke_voice_cloud.sh`，git mode 100755，真实 `CloudOpenAiAsrProvider`/`CloudOpenAiTtsProvider` 双探针、非 mock）：七个必填 env（`ASR_CLOUD_ENDPOINT`/`ASR_CLOUD_API_KEY`/`ASR_CLOUD_MODEL`/`TTS_CLOUD_ENDPOINT`/`TTS_CLOUD_API_KEY`/`TTS_CLOUD_MODEL`/`ASR_SMOKE_AUDIO` 真实短语音 WAV 路径）任一缺失明确 FAIL 不虚报；可选覆盖仅 `VOICE_SMOKE_TEXT`（TTS 文本默认 "AI Learning OS cloud voice smoke"）与 `ASR_SMOKE_EXPECTED_TEXT`（casefold 包含比对）；PASS 门槛：ASR 转写非空（设期望文本则 casefold 包含）且 TTS 响应非空带 RIFF/WAV 头；输出只含 provider/转写长度/TTS 字节数/latency 脱敏摘要——不打印 endpoint、key、鉴权头、音频路径或转写正文。
- **测试**：`tests/test_voice_providers.py` 扩为 30 项（新增 13：ASR/TTS 网络失败与 HTTP 失败固定文案脱敏——endpoint/key/Authorization/Bearer/httpx 异常类名/响应正文 marker 全部不在文案、ASR 非法载荷矩阵参数化 4 形态（非 JSON/顶层非对象/text 缺失/text 非字符串）、confidence 非数值拒绝、TTS 空音频与非 RIFF 参数化 2 形态、TTS 成功路径 RIFF 契约 + response_format=wav 请求形态 + provider/latency 字段、ASR 成功路径 confidence/latency/provider 字段保持）；`tests/test_smoke_voice_cloud_script.py` 新增 5 项（不触网不读真实 secret：七个必填 env 逐一缺失 FAIL、音频文件不存在 FAIL、探针失败传播 exit 1、stub 成功 PASSED、脚本文本契约——真实 provider 导入/双探针/必填 env 名/RIFF 判据/casefold 期望/非空转写/源码无 Authorization·Bearer·密钥形态；沿用 bash -c 内组装 env + cwd=REPO_ROOT 相对 POSIX 路径，WSL/Git Bash/Linux 一致）。
- **release readiness**：provider-smoke gate 措辞指向确切命令——basis 与 pending/fail 指引补 `bash infra/smoke_voice_cloud.sh`（部署 key + 真实短语音 WAV）；`test_provider_smoke_wording_matches_provider_requirements` 断言同步（title 合并口径保持、basis 按 provider 拆分）；**门语义未放宽**——仍 required gate，not_executed→pending、fail→blocked、敏感键 malformed 语义全部不变（既有语义测试守卫）。
- **文档**：DEVELOPMENT.md 新增「云语音 provider 失败语义与真实端点冒烟（M10-13）」节（失败语义/载荷校验/确切冒烟命令与必填 env/PASS 门槛/边界——真实云端点/密钥本仓库不执行，冒烟是显式运维动作）+ 安全边界已知条目同步；PRIVACY.md 云端语音配置项处补充冒烟出站事实（发送该音频与 TTS 文本到所配端点、输出脱敏），privacy 披露守卫测试 8 项复跑通过。
- **最终验证状态（本地，2026-09-04，最终 head `c8a3e72`）**：聚焦 `pytest test_voice_providers.py test_voice_eval.py test_smoke_voice_cloud_script.py test_smoke_search_script.py test_release_readiness.py` **105 passed**；清除 `AIOS_PG_TEST_URL`/`DATABASE_URL` 后全量 `python -m pytest services/api -q` **1051 passed / 29 skipped**（M10-12 基线 1033/29 + 净增 18）；`ruff check services/api` 全绿；`git diff --check` 干净。真实云语音端点冒烟**未执行**（硬边界：不访问真实端点、不读取真实 key——留给运维显式 `bash infra/smoke_voice_cloud.sh`）；本地全量数字为本条目记录的分支本地验证证据，远端 CI 结果见下条合并状态。
- **合并状态（2026-09-04 回填）**：PR #11 已合并入 main（state=MERGED，2026-09-04T12:32:40Z；merge commit `4ba28ad2d4957dbbd70059baca9f11c64e1d89c2`，常规 merge commit 方式，非 squash/rebase/force push；PR #11 最终 head `c8a3e7230c4ac21020fc6dd420883b4a0217a98d`——本地 HEAD 与合并内容树等价）。远端 CI——PR #11 最终 head `c8a3e72` 触发 run **33872925362** https://github.com/swsgbl/ai-learning-os/actions/runs/33872925362 **conclusion=success**：Web（typecheck/lint/build）、API（ruff/pytest/migration）、Docker（compose build+healthy+smoke）三 job 全部 SUCCESS；合并后 main merge head `4ba28ad` 触发 run **33873311524** https://github.com/swsgbl/ai-learning-os/actions/runs/33873311524 **conclusion=success**，同样三 job 全部 SUCCESS。本合并状态回填走独立 docs 分支 PR（docs/m10-13-merge-status-backfill，仅改本台账文件，工程零变更）；该回填 PR 打开期间不预声明自身最终 head/合并证据，合并后再另行回填。
- **未做事项（勿视为已完成）**：真实云端点 ASR/TTS 冒烟未执行（留给运维显式执行）；未读取/输出任何真实 key；`AIOS_PG_TEST_URL` 门控 PG 集成路径本切片未跑（全量为 SQLite 口径）；未做生产 DB 验证/生产部署/生产发布——**不构成 production readiness 声明**，生产切换仍按 DEVELOPMENT.md 各 runbook 另行走人工审批流程。

**M10-12 真实 cloud-web 搜索链路已完成合并**（feature/m10-12-real-cloud-search，PR #9 https://github.com/swsgbl/ai-learning-os/pull/9；最终 head `b5a7c743e09c551039427d8450146c7bf619926b`，merge commit `52786dd0b77d868c2032e1513c63d37fbbd39c9e`，2026-09-04T11:13:49Z（merge commit 方式，非 squash/rebase）；**真实生产 DB 零连接零执行，未读取/输出任何真实 key，未做生产部署/生产发布**）：

- **定位**：消除 CloudWebProvider「配置后仍固定抛 ProviderUnavailable」的功能与 release readiness `provider-smoke` gate 双重空洞——实现真实 SearXNG-compatible JSON API 搜索源，保持 fail-closed、可测试、可审计、零密钥泄漏。
- **实现**（`services/api/app/search/providers.py` 重写 CloudWebProvider + registry 判定）：① 请求形态 `GET {SEARCH_CLOUD_ENDPOINT}/search`，query 参数 `q` 与 `format=json`（endpoint 是 base URL）；② `SEARCH_CLOUD_API_KEY` 可选——设置时以 Authorization Bearer 头出示、不设置支持无鉴权 SearXNG（key 不参与启用判定）；③ 异步 httpx、transport 可注入（单测不触网）、超时 10s；④ 归一化 `results[].title/url/content` → title/url/snippet（snippet 取 content、200 字符截断）、provider/source=cloud-web、authority 默认 community（上游显式给 official/oer/platform/community 白名单标注时透传、未知标注兜底，与 ADR 44「不猜测」同款）；缺失/非法 URL（非 http/https、无 host）结果过滤；返回不超过 limit（客户端截断）；⑤ fail-closed：HTTP 非 2xx / 响应非合法 JSON / results 非列表 / 网络错误/超时一律 `ProviderUnavailable`（进 skipped），错误信息为固定脱敏文案——不含 endpoint、API key、Authorization 或其它敏感值（不回显请求 URL）；⑥ 启用判定 `cloud_web_availability` 三门全放行才 enabled：`PRIVACY_SEND_CONTEXT_TO_CLOUD=false`（隐私总闸）→ 禁用、`SEARCH_MODE != cloud`（local/hybrid 检索暂无混合形态）→ **即使 endpoint/key 配齐也禁用**（本地路由）、endpoint 缺失或非法（非 http/https base URL）→ 禁用；禁用原因（不含敏感值）落 providers 视图与执行记录 skipped；local-corpus 行为不变；顺带修复 route 层潜在缺陷——`execute_search` 对全部 provider 传 `owner=` kwarg 而旧 CloudWebProvider.search 不接受（一旦启用即 TypeError），现对齐协议签名。
- **冒烟脚本**（新增 `infra/smoke_search.sh`，git mode 100755）：`SEARCH_CLOUD_ENDPOINT` 未设置时明确 FAIL 不虚报；`SEARCH_CLOUD_API_KEY` 可选；probe 用**真实 CloudWebProvider** 发起一次查询（默认查询词「AI Learning OS GitHub」，`SEARCH_SMOKE_QUERY` 可覆盖）；至少 1 条合法结果（http/https URL）才 PASS；输出只含 provider/结果数/query 长度/authority 集合等脱敏摘要——不打印 key、鉴权头或 endpoint。
- **测试**：`tests/test_search.py` 扩为 25 项（可用性矩阵——configured enabled/key 可选、local mode 禁用、privacy 总闸禁用、endpoint 缺失/非法禁用且原因不含 endpoint 值；MockTransport 不触网——成功归一化与 q/format=json 请求形态、limit 截断、非法 URL 过滤矩阵、HTTP 500/404/302·非法 JSON·results 非列表/缺 results/顶层非对象·ConnectError/超时 fail-closed、Authorization 仅 key 存在时添加、marker endpoint/key 全失败形态零敏感泄漏、registry 原因零敏感泄漏、endpoint 缺失防御性 fail-closed；API——cloud 路由视图/计划如实 enabled、local 路由 skipped 新文案、既有本地检索/记录回查/未知源/limit 边界/404/503 语义保持）；`tests/test_smoke_search_script.py` 新增 4 项（不触网：endpoint 缺失 FAIL、探针失败传播 exit 1、探针成功 PASSED 文案、脚本文本契约——默认查询词/SEARCH_SMOKE_QUERY 覆盖/key 可选声明/真实 provider import/源码无 Authorization·Bearer·密钥形态）；`tests/test_query_planner.py` `_fake_settings` 替身同步补 `search_mode`/`privacy_send_context_to_cloud` 字段（断言语义不变）。
- **文档**：DEVELOPMENT.md 新增「搜索 cloud-web provider 与冒烟（M10-12）」节（请求形态/三门启用判定/归一化/fail-closed/单测不触网/冒烟契约/provider-smoke gate 口径——检索冒烟不需要 key、LLM 冒烟需要 key，pass 语义不放宽），安全边界已知条目同步；PRIVACY.md 修正检索出站真实边界（endpoint 合法 + SEARCH_MODE=cloud 才启用、key 可选、local/hybrid 与隐私总闸禁用即使配齐、上下文总闸覆盖检索查询词出站），privacy 披露守卫测试 4 项复跑通过。
- **最终验证状态（本地，2026-09-04，最终 head `b5a7c74`）**：聚焦 `pytest services/api/tests/test_release_readiness.py services/api/tests/test_smoke_search_script.py` **61 passed**（最终收尾提交 b5a7c74：provider-smoke 措辞按 provider 拆分 + smoke 脚本测试 bash 可移植——Windows 下强制 `PATH=C:\WINDOWS\system32` 使 `bash` 选中 WSL 后 smoke-script 测试 **4 passed**）；清除 `AIOS_PG_TEST_URL`/`DATABASE_URL` 后全量 `python -m pytest services/api -q` **1033 passed / 29 skipped**（M10-11 基线 1013/29 + 净增 20）；`ruff check services/api` 全绿。真实外网 search 冒烟**未执行**（硬边界：不访问真实端点、不读取真实 key——留给运维显式 `bash infra/smoke_search.sh`）；本地全量数字为本条目记录的分支本地验证证据，远端 CI 结果见下条合并状态。
- **合并状态（2026-09-04 回填）**：PR #9 已合并入 main（merge commit `52786dd0b77d868c2032e1513c63d37fbbd39c9e`，2026-09-04T11:13:49Z；PR #9 最终 head `b5a7c743e09c551039427d8450146c7bf619926b`）。远端 CI——PR #9 最终 head `b5a7c74` 触发 run **33866159362** https://github.com/swsgbl/ai-learning-os/actions/runs/33866159362 **conclusion=success**：Web（typecheck/lint/build）、API（ruff/pytest/migration）、Docker（compose build+healthy+smoke）三 job 全部 SUCCESS；merge 后 main head `52786dd` 触发 run **33866950219** https://github.com/swsgbl/ai-learning-os/actions/runs/33866950219 **conclusion=success**，同样三 job 全部 SUCCESS。
- **未做事项（勿视为已完成）**：真实 SearXNG 端点 search 冒烟未执行（留给运维显式 `bash infra/smoke_search.sh`）；未读取/输出任何真实 key；云语音 provider 真实端点冒烟仍未覆盖；`AIOS_PG_TEST_URL` 门控 PG 集成路径本切片未跑（全量为 SQLite 口径）；未做生产 DB 验证/生产部署/生产发布——**不构成 production readiness 声明**，生产切换仍按 DEVELOPMENT.md 各 runbook 另行走人工审批流程。

**M10-11 release readiness manifest 已完成合并**（feature/m10-11-release-readiness，PR #7 https://github.com/swsgbl/ai-learning-os/pull/7；最终 head `a0e8b9d812efab896ea8527273500226ad4fe088`，merge commit `eb82c5aa5ffb76818f4a8cdd6551f3e036c71e60`（merge commit 方式，非 squash/rebase）；**真实生产 DB 零连接零执行，未做生产验收/生产部署/生产 DB 验证**）：

- **交付内容**：新增只读 release readiness manifest——`services/api/app/ops/release_readiness.py`（gate 矩阵 9 required + 1 optional、SHA-256 汇总、审批哈希绑定校验、脱敏输出、artifacts/temp 路径护栏与原子写入）+ `app.ops.cli release-readiness --evidence-dir [--json] [--output]` 子命令 + 聚焦测试 `services/api/tests/test_release_readiness.py`。工具定位与 runbook 已写入 `docs/DEVELOPMENT.md`「发布准备 readiness manifest（M10-11）」节：不连 DB/网络/API、不读环境变量、不执行迁移/锚定/清理/WORM/发布/回滚、无 `--yes`；`release_ready` 仅断言必需门全 pass 且审批哈希绑定完整匹配，不含公网语音（turn-tls optional 门）就绪结论。
- **当前验证状态**：本地——聚焦测试 `pytest services/api/tests/test_release_readiness.py -q` **56 passed**、`ruff check services/api` 全绿、清除 `AIOS_PG_TEST_URL`/`DATABASE_URL` 后全量 `pytest services/api -q` **1013 passed / 29 skipped**、`git diff --check` 干净（本地全量数字为 PR #7 描述记录的分支本地验证，不是 CI 结果）；远端 CI——PR #7 head `a0e8b9d` 触发 run **33851538036** https://github.com/swsgbl/ai-learning-os/actions/runs/33851538036 **conclusion=success**：Web（typecheck/lint/build）、API（ruff/pytest/migration）、Docker（compose build+healthy+smoke）三 job 全部 SUCCESS；真实生产 DB 零连接零执行（工具与测试均不触生产环境）。
- **合并状态（2026-09-04 回填）**：PR #7 已合并入 main（merge commit `eb82c5aa5ffb76818f4a8cdd6551f3e036c71e60`，2026-09-04T08:26:44Z）；合并前置复核通过（state=open、head SHA 与 `a0e8b9d812efab896ea8527273500226ad4fe088` 一致、base=main、mergeable=MERGEABLE、mergeable_state=CLEAN、CI run 33851538036 success）。**未做事项（勿视为已完成）**：未做生产验收/生产部署/生产 DB 验证/生产迁移/锚定/清理/发布/回滚——生产切换仍按 DEVELOPMENT.md 各 runbook 另行走人工审批流程。

**M10-09 anchor 快照 PG 实证已完成并验证**（分支未合并；**真实生产库零连接零执行**——只在白名单隔离测试库上验证事务语义，不执行任何生产迁移/清理/锚定/preflight）：

- **定位**：消除 M10-08 如实声明的验收空洞——`audit_chain_anchor.load_verified_snapshot` 的漏 `await` 同型缺陷在 M10-08 已修复，但其 PG 路径（REPEATABLE READ 快照事务）当时只靠 preflight 的同型修复保证，没有独立 PG 实证测试。M10-09 在 `tests/test_audit_chain_anchor.py` 新增第 7 节门控集成测试，证明的是**真实 PG 事务行为**，不是 execution options 字典；生产实现零改动（HEAD 修复形态直接通过，无新缺陷暴露）。
- **测试设计**：AIOS_PG_TEST_URL 经 `app.db.test_gate` 白名单门控（主/共享库 fail-closed 拒绝），未设置时 skip（SQLite 全量口径不变）；monkeypatch 包装 `load_chain_snapshot` 把探针挂在 `load_verified_snapshot` **同一快照事务**内：① 事务内 `SHOW transaction_isolation` == repeatable read；② 第一次链读取（真实三条 SELECT）确立快照后，**独立连接**并发 `append_audit` 提交一条新审计（锚定事务保持打开不提交），同一事务内第二次链读取指纹（(sequence, entry_hash) 全序列 + state head）不变——仍用第一次读取前的同一 PG 快照；③ 独立连接复核并发写入已提交生效（head 前进 +1 且 hash 变化），排除「写入失败导致快照看似稳定」假阳性；④ 返回快照与 verify 结论基于并发提交前的旧快照（verify valid 且 entries == 旧 head）。**共享隔离库零残留**：运行前 Alembic `prepare_database` 幂等迁移并记录基线（state 单行 + entry/audit id 集合），结束后删除本测试两条 marker 行（request_id 唯一 hex 标记；entry 先删避开 FK RESTRICT）并按基线恢复 state，finally 内复核完全回到基线（断言失败的路径同样恢复）；不建辅助表、不写业务数据、不输出完整 DB URL/密码。
- **红→绿实证（暴露力锁定）**：临时还原 M10-08 修复前的漏 `await` 形态（本地验证后已恢复，未提交破坏版本），新测试实测**两条断言独立失败**——`SHOW` 报 read committed（+ RuntimeWarning: coroutine never awaited 协程被静默丢弃）；单独放开隔离断言后第二次链读取看到并发提交的新 sequence（head 漂移）。恢复 HEAD 修复形态后通过——M10-08 的修复确实被本测试独立锁定。
- **验证**：`scripts/create_pg_test_db.py` 确认隔离库 ai_learning_os_test 存在（幂等、对既有库零写入）；带安全 AIOS_PG_TEST_URL 新测试**真实执行通过**、anchor 文件 **34 passed / 2 skipped**（skip 为既有 POSIX 专属项）；测试后独立连接复核隔离库 m10-09 残留 = 0、链 state 与 entries 一致（基线精确恢复）；清除 `AIOS_PG_TEST_URL`/`DATABASE_URL` 后 anchor 文件 **33 passed / 3 skipped**（新增项以「AIOS_PG_TEST_URL 未设置」skip）、既定 7 文件聚焦套件 **171 passed / 4 skipped**（M10-07 基线 171/2 + M10-08/M10-09 各新增 1 项门控 skip，计数语义一致）、全量 pytest services/api **956 passed / 29 skipped**（M10-08 基线 956/28 + 新增 1 项门控 skip）；`uv run ruff check services/api` 全绿；`git diff --check` 干净。
- **未覆盖边界**：未对生产库执行任何操作（0027 迁移/锚定/preflight 均为生产运维审批事项，见 DEVELOPMENT.md 各 runbook）；实证的是快照**隔离语义**（REPEATABLE READ 读快照稳定性），未实测生产规模链（744+ 审计行）上的读取耗时；两名操作员并发追加锚文件的文件面竞态边界不变（runbook 串行执行、断链可检测）；SQLite 路径的库级快照语义不变（由既有 SQLite 测试覆盖）；测试前置假设共享隔离测试库既有链 valid（全部写入走 append_audit，断言失败会如实报出库状态异常）。

**M10-08 preflight PG 只读快照实证已完成并验证**（分支未合并；**真实生产库零连接零执行**——只在白名单隔离测试库上验证事务语义，不执行任何生产迁移/清理/锚定/preflight）：

- **定位**：把 M10-07 如实声明的「PG 数据库层 READ ONLY（`postgresql_readonly`）+ REPEATABLE READ 未实测」边界补成真实隔离 PG 集成实证——新测试证明的是**真实事务行为**，不是只断言 `_snapshot_execution_options` 返回的字典。
- **实测发现并修复真实缺陷（红→绿实证）**：真实 PG 首跑即失败——`run_preflight` 中 `conn.execution_options(**options)` 漏 `await`（`AsyncConnection.execution_options` 是 async 方法，协程被静默丢弃 + RuntimeWarning），**执行选项从未生效**：PG 事务实际落在默认 `read committed` 且可写（`SHOW transaction_isolation` 断言 `'read committed' != 'repeatable read'` 直接暴露）。SQLite 单测只断言字典取值、且 SQLite 分支不进该路径，故 M10-07 全绿未能发现。修复：补 `await`；`audit_chain_anchor.py` 的 `load_verified_snapshot` 存在同型缺陷（同样漏 `await`，声称的 REPEATABLE READ 同样从未生效），一并修复（SQLite 测试不受影响——该分支仅 PG 进入）。
- **测试设计**（`tests/test_production_preflight.py` 新增第 7 节）：AIOS_PG_TEST_URL 经 `app.db.test_gate` 白名单门控（主/共享库 fail-closed 拒绝），未设置时 skip（SQLite 全量口径不变）；monkeypatch 包装 `_check_database` 把探针挂在 run_preflight **同一快照事务**内第一个检查上——① db-connect 结论双重锚定连接库名 == 门控放行库名；② `SHOW transaction_isolation` == repeatable read；③ probe `CREATE TABLE`（短表名仅受控 hex、列仅一个 uuid、不携带业务数据；**不用 TEMP 表**——PG 只读事务显式放行临时表 DDL，必须常规表才证明数据库层只读）断言被 PostgreSQL 以 read-only transaction 拒绝；④ 意外创建成功时同一事务内 DROP 防污染并直接判失败；⑤ 拿到全部证据后以显式信号结束（read-only 事务内语句失败后事务已 aborted，与其让后续检查报 InFailedSqlTransaction），run_preflight 事务回滚；⑥ 异常回滚后独立连接 inspector 复核 probe 表不存在（隔离库 schema 零残留）。
- **验证**：带安全 AIOS_PG_TEST_URL（隔离库 ai_learning_os_test，`scripts/create_pg_test_db.py` 确认存在+回连验证，零写入）新测试**真实执行 1 passed**（修复前同测试失败于 read committed + 未 await 协程警告，暴露力实证）；清除 `AIOS_PG_TEST_URL`/`DATABASE_URL` 后 preflight 文件 **35 passed / 1 skipped**（新增项 skip 原因可见）、既定 7 文件聚焦套件 **171 passed / 3 skipped**（M10-07 基线 171/2 + 新增 1 项门控 skip，计数语义一致）；全量 pytest 无 PG env **956 passed / 28 skipped**（基线 956/27 + 新增 1 项门控 skip）；`uv run ruff check services/api` 全绿；`git diff --check` 干净。
- **未覆盖边界**：未对生产库执行（preflight/迁移/锚定均为生产运维审批事项）；`audit_chain_anchor` 的同型缺陷已修复但**未单独写 PG 实证测试**（其 PG 路径的 REPEATABLE READ 生效目前靠与 preflight 同一修复保证，留待后续切片补锚定路径门测——**M10-09 已补齐**：独立门控实证测试锁定该路径 REPEATABLE READ + 快照稳定性，见上方 M10-09 条目）；probe「意外创建成功」防御分支（同事务 DROP + fail）在 READ ONLY 生效时不可达，未在真实 PG 上触发过；SQLite 分支的语句面只读边界不变（无 READ ONLY 事务语法，靠只发 SELECT/inspector）；测试依赖 SQLAlchemy ≥2.0.36 的 `postgresql_readonly` 执行选项（requirements 已约束 ≥2.0.43，本机实测 2.0.52）。

**M10-07 生产切换只读 preflight 已完成并验证**（分支未合并；**真实生产未执行**——本切片只交付只读预检工具与 runbook，实现与全部测试只用临时 SQLite 替身库，零生产连接、零生产写入；**真实生产执行仍需用户/运维明确审批**，见 DEVELOPMENT.md「生产切换 preflight」节 runbook；Codex 审核返工已合入：pre-migration 链表部分缺失收紧为 fail、主检查与锚定交叉核对统一为同一事务快照、--output 写入失败与 Alembic 脚本解析失败稳定 exit 2；Codex 二轮复审返工已合入：PG 事务升级为数据库层 READ ONLY、--output 改原子落盘、run_anchor 外部快照参数 fail-closed 防歧义）：

- **定位**：生产切换 runbook 的**防呆汇总**，不是 release-check 替代品。命令 `python -m app.ops.cli production-preflight --db-url <生产URL> --phase pre-migration|post-migration [--anchor-file <path>] [--json] [--output <path>]`（`app/ops/production_preflight.py` + CLI 注册）。全程只读：不执行迁移、不写数据库、不写锚文件、不清理数据、不启动/停止服务；**命令没有任何执行形态（无 --yes 参数，argparse 直接拒绝）**，绝不止损代跑 acceptance-clean / legacy-paper-migrate / draft-owner-migrate / 0027 / audit-chain-anchor --yes / docker down -v。
- **五项检查（复用既有实现，不复制业务规则）**：① db-connect——连通与当前库名（PG `current_database()`，SQLite 取 URL 库名；错误信息先经 `redact_secrets` 抹 `://user:pass@` 再输出，绝不回显完整 URL/凭据）；② alembic——**只读对账**：直接查 `alembic_version` 表 + 只读解析迁移脚本目录（alembic ScriptDirectory，不 spawn 子进程、不向子进程传 DATABASE_URL），绝不 upgrade/downgrade；③ audit-chain——复用 M10-06 拆出的 `load_chain_snapshot`/`verify_chain_snapshot` 同源语义；④ audit-anchor——提供锚文件且存在时只跑 `run_anchor(verify_only=True)` 交叉校验，**消费主流程同一事务快照**（`run_anchor` 新增可选 snapshot 参数——与 `--yes`、与 db_url 均互斥（Codex 二轮返工：同时提供 snapshot+db_url 此前静默用 snapshot 忽略 db_url，数据来源二义，现 fail-closed 拒绝）、无 db_url 且无快照 fail-closed 拒绝；verify_report 参数已移除（Codex 二轮返工：单独提供时静默忽略、与 snapshot 不匹配时无从发现，现 verify 结论**始终从 snapshot 纯重算**——纯函数无 IO，杜绝「报告与快照不一致」的来源歧义）；锚文件字节不变，测试锁定）；⑤ legacy-governance——聚合计数（无归属非 seed 卷复用 `SEED_SOURCE` 常量、generation/variant NULL owner 草稿），只输出计数不输出生产 paper/draft ID，报告不含 audit before/after 正文。
- **同一数据库快照（Codex 审核返工 + 二轮）**：`run_preflight` 全部数据库读取在**单一连接的显式只读事务**内完成——PG 为**数据库层 READ ONLY + REPEATABLE READ**（Codex 二轮返工：此前只设 isolation_level，文档却称「显式只读事务」名不符实；现同时设置 SQLAlchemy execution option `postgresql_readonly=True`，事务以 `BEGIN READ ONLY` 开始，任何写入语句在数据库处即被拒绝，不依赖语句面自律；隔离级别保证全部读取同一事务快照），SQLite 无等价 READ ONLY 事务语法、走显式事务的**语句面只读**快照（只发 SELECT/inspector，不伪造数据库层能力——方言差异如实声明，与 audit-chain-anchor 同口径）——db-connect/alembic/audit-chain/legacy-governance 与锚定交叉核对的 DB head 消费同一份快照；此前 anchor 校验经 `run_anchor` 另开第二个连接，并非同一快照（已修复并以测试锁定：anchor 模块 `load_verified_snapshot`/`create_engine` 零调用、主流程恰好一个引擎）。
- **phase 语义（--phase 必选）**：迁移后忘带 phase 会误用 pre 的宽松语义（链表缺失算 pending），故强制显式选择（argparse required）。pre-migration：**唯一**允许的链表缺失形态是 `audit_chain_entries` 与 `audit_chain_state` 同时缺失且 audit_log 存在（0024 建 audit_log、0027 原子建两链表——0026 -> 0027 的正常未迁移形态）= `pending`（detail 明确 pending_migration）；仅缺一链表、audit_log 缺失而链表存在、三表全缺（库早于 0024，非本 runbook 的 preflight 起点——runbook 预期 current=0026）**一律 `fail`**，不对应任何迁移可达形态（schema 部分损坏或连错库，Codex 审核返工：此前任何 missing 都给 pending，部分缺失被误报为待迁移）；current 落后 head = `pending`（切换窗口人工 upgrade）、未锚定/锚文件不存在 = `pending`（expected_pending）；链表存在但 invalid、current 未知 revision/alembic_version 异常、Schema 表缺失、锚文件有锚但 DB 链缺失（疑似回退）仍 `fail`。post-migration：链表缺失（含部分缺失）/链 invalid/current != head 一律 `fail`；锚文件未提供或不存在 = `not_configured`（按 runbook 人工完成初始锚定 + WORM 归档，本工具不自动创建锚文件）；verify-only up-to-date = `pass`，head 超前 = `pending`。
- **状态与退出码**：`pass`/`pending`/`fail`/`not_configured` 四态；无 fail=0、存在 fail=1、输入/锚文件路径（symlink/目录/父目录缺失，复用 anchor 路径护栏前置校验）/数据库连接失败/**Alembic 脚本目录解析失败**（捕 `alembic.util.exc.CommandError` 基类与迁移脚本 SyntaxError，Codex 审核返工：此前会 traceback）/**报告写入失败**（`--output` 目录创建/写入 OSError——Codex 审核返工：此前 mkdir/write_text 在 try 之外会 traceback）=2（与 audit-chain-verify/anchor CLI 同口径）；报告写入失败时不打印检查结论摘要（半途报告不得伪装成完整结论），Alembic/连接错误信息先抹凭据再输出。**pending / not_configured 绝不包装成 pass**——人类摘要固定打印「生产切换仍需按 runbook 人工决策/执行（本工具绝不代为迁移、锚定或清理）」。`--output` 复用 legacy 报告的 artifacts/temp gitignore 路径护栏（违规 exit 2），默认不落盘；**落盘为原子写（Codex 二轮返工）**：同目录临时文件写满 + fsync 后 `os.replace` 到目标——此前 `Path.write_text` 直写目标，磁盘满/IO 中途失败会留下本次 partial JSON 且既有报告可能被截断；现写入/fsync/replace 任一步 OSError 都清理临时文件、既有旧报告字节原样保留、exit 2、无残留 `.tmp`；目标是 symlink 时拒绝（POSIX `os.replace` 替换链接本身不写穿，Windows 语义无保证——统一 fail-closed 拒绝；前置检查与 replace 前复核之间的理论 swap 竞态窗口与锚文件同口径如实声明）。
- **文档**：DEVELOPMENT.md 新增「生产切换 preflight（M10-07）」节 + 三步 runbook（切换前 pre-migration 预期全 pending 无 fail -> 人工按既有 0027/锚定/治理 runbook 执行切换 -> 恢复服务前 post-migration 全 pass 且 exit 0 才放行；anchor not_configured/pending 需补锚后复跑）；安全边界「已交付」条目同步，并明确真实生产执行需用户/运维审批。
- **验证**：新增 `tests/test_production_preflight.py` **35 项全过**：CLI 缺 --db-url exit 2、--phase 必选与 **--yes 不存在**（argparse exit 2）、非法 phase exit 2、--output 路径护栏（普通路径拒绝/artifacts 写入）、main 分发、pre-migration 链表缺失 pending_migration + 全 pending 无 fail、pre/post 全绿（锚 up-to-date）、post 链 invalid/链表缺失/current 落后/未知 revision/alembic_version 缺失 fail、anchor verify-only 零写入（head 超前 pending 与 up-to-date 两形态锚文件字节不变）、post 未提供/文件不存在 not_configured 且不自动创建、锚文件有锚但 DB 链表缺失 fail、锚路径父目录缺失/目录 exit 2、治理计数精确（seed/已归属不计入）+ 三个生产 ID marker 零泄漏（JSON 与人类摘要）、治理零计数 pass、papers 表缺失 fail、连接失败不回显密码 marker（PG 死端口 + SQLite 缺目录）、库名输出不含 URL scheme、redact_secrets 单元、**只读性**（pre 无锚/pre 带锚/post 带锚三轮后全部表行数与表集合、alembic_version、SQLite 库文件字节、锚文件字节完全不变）、pending 不伪装 pass（摘要文案 + 退出码 0）；**一轮返工新增 8 项**（链表缺失形态 4：仅缺 entries/仅缺 state pre-migration exit 1 且 detail 指明不对应迁移可达形态、audit_log 缺失而链表在 fail、三表全缺（current=0023_ownership 历史形态）fail、post 部分缺失 fail；同一快照 1：anchor 交叉核对消费主流程快照——anchor 模块 `load_verified_snapshot`/`create_engine` 零调用 + 主流程恰好一个引擎；--output 写入失败 2：artifacts 父级被普通文件占用（mkdir OSError）与写入 OSError 均稳定 exit 2、无 traceback、不打印检查结论摘要；Alembic 解析失败 1：CommandError/SyntaxError exit 2、错误信息抹凭据 marker、无检查结论）；**二轮返工新增 4 项**（原子落盘失败 2：写入阶段 fsync ENOSPC 与 replace 阶段 OSError——既有旧报告字节原样保留、无残留 `.tmp`、exit 2、无 traceback、不打印检查结论；原子落盘成功路径 1：旧报告被整体替换非拼接、无临时文件残留；--output symlink 目标拒绝 1：链接目标即使在 artifacts 内（路径 guard 放行）仍拒绝链接形态本身——不写穿、不替换链接、无临时文件，Windows 本机真实创建 symlink 执行；快照方言选项 1：PG 分支=数据库层 READ ONLY（`postgresql_readonly`）+ REPEATABLE READ、SQLite 分支=不设方言级选项（语句面只读，不伪造数据库层能力））；`tests/test_audit_chain_anchor.py` **33 项**（一轮返工新增 2 项：外部快照路径不建引擎且结论一致、外部快照与 --yes 互斥 + 无 db_url 且无快照 fail-closed 拒绝；**二轮返工重写 2 项**：外部快照路径 verify 结论从 snapshot 纯重算恰好一次（verify_report 参数已移除、零新引擎零新连接）、参数互斥矩阵扩为三种拒绝形态——snapshot 与 `--yes` 互斥、snapshot 与 db_url 互斥（Codex 二轮返工：此前静默用 snapshot）、无 db_url 无快照拒绝，全部零锚文件副作用）；二轮返工新测试已实证对返工前代码失败（原子写失败/symlink 拒绝对旧 `write_text` 直写实现、snapshot+db_url 互斥对旧静默优先实现，暴露力锁定）；聚焦套件（production_preflight + audit_chain + audit_chain_anchor + release_checklist + data_hygiene + draft_ownership + legacy_paper_governance）**171 passed / 2 skipped**（skip 为既有 POSIX 专属项）；清除 `AIOS_PG_TEST_URL`/`DATABASE_URL` 后全量 pytest **956 passed / 27 skipped**（一轮返工基线 953 + 二轮净增 3：+4 新测试、−1 被原子语义取代的旧 write_text 注入测试，SQLite 路径零 PG 连接）；`uv run ruff check services/api` 全绿；`git diff --check` 干净。
- **未覆盖边界**：未对真实 PG 生产库运行（工具为生产运维准备，执行需审批）；PG 的**数据库层 READ ONLY（`postgresql_readonly`）+ REPEATABLE READ** 分支未实测——单测环境无 PG 集成库，方言选项以单元测试锁定取值（`_snapshot_execution_options`），选项到 `BEGIN READ ONLY` 的实际生效依赖 SQLAlchemy ≥2.0.43（requirements 已约束，该能力 2.0.36 引入）承袭官方方言实现，未连接真实 PG 验证（**M10-08 已补齐**：隔离 PG 门控集成测试实证真实事务为 READ ONLY + REPEATABLE READ，并发现/修复 `execution_options` 漏 `await` 导致选项从未生效的真实缺陷，见上方 M10-08 条目；仍未对生产库执行）；SQLite 分支的只读边界是语句面的（无 READ ONLY 事务语法），依赖「本模块只发 SELECT/inspector」——`current_database()` 同样只覆盖 SQLite 路径；preflight 的 audit-anchor 与 legacy-governance 计数在 pre/post 只读快照上评估，不保证与并发写入下的实时状态一致（切换窗口按 runbook 静默写入方后执行）；报告为切换时点快照，不替代 release-check 的构建/测试门禁；`--output` 原子写的磁盘满/replace 失败以 monkeypatch 注入模拟（未依赖真实磁盘故障），真实断电下 replace 的目录项持久性未做父目录 fsync（极端掉电最多回到完整旧报告，不产生 partial）；symlink 拒绝的前置检查与 replace 前复核之间存在理论 swap 竞态窗口（POSIX `os.replace` 替换链接本身无写穿风险，Windows 语义无保证——与锚文件工具同口径如实声明）。

**M10-06 审计链库外锚定已完成并验证**（分支未合并；**生产主库未执行 0027、未创建任何锚点**——本切片只交付锚定工具与 runbook，实现与全部测试只用临时 SQLite，零生产连接、零生产写入、不虚报已锚定）：

- **动机（M10-04 如实声明的边界）**：库内哈希链可检测行级篡改/漏记，但持数据库写权限者可整链重算且重算后自洽。锚定把链头（sequence + head_hash）定期写到**库外** append-only JSONL 锚文件并自身成链；重算/回退后的 DB 链在既有锚点 sequence 上的 entry_hash 必然对不上，交叉核对即可发现。
- **锚文件格式**：每行一个 JSON 对象，字段固定且无敏感信息（schema_version/algorithm/sequence/head_hash/anchored_at/previous_anchor_hash/anchor_hash）；anchor_hash = sha256(canonical JSON of 其余六字段)——与 DB 链同源 canonical 规则（`app.domain.audit_chain.canonical_json_bytes`），首锚 previous=64 个 0，锚文件自身成链；新建文件 0600（POSIX；Windows 无 POSIX 权限位=默认 ACL，文档如实声明）。
- **CLI**：`python -m app.ops.cli audit-chain-anchor --db-url ... --anchor-file <path> [--yes | --verify-only] [--json]`（`app/ops/audit_chain_anchor.py`）。默认 dry-run 不落盘，`--yes` 才追加（O_APPEND 单行写入 + fsync，失败尽力 ftruncate 回截不留半行），`--verify-only` 只做「DB 链 + 锚文件链 + head 交叉一致」校验；退出码对齐 verifier：valid/up-to-date/anchored/dry-run=0、invalid=1、缺参/symlink/目录/父目录缺失/连接失败=2；对数据库零写入。
- **追加前防线（顺序执行，任一失败拒绝且不落盘）**：① `audit-chain-verify` 全量重算 valid；② 既有锚文件完整校验（UTF-8/JSONL/字段集/类型/anchor_hash 重算/锚链链接/sequence 严格递增；partial line、空行、非 JSON、残缺 UTF-8、schema/algorithm 变体均 invalid **不自动修复**）；③ 每个历史锚点 (sequence, head_hash) 与当前 DB 同 sequence entry_hash 交叉核对（sequence=0 对 genesis 常量）——DB 整链重算（同 sequence 不同 hash）或回退（锚点 sequence 不在链中）拒绝；④ DB head == 最后锚点则 up-to-date 不重复追加。
- **并发边界（不引入后台服务/文件锁）**：锚定读取在单一连接、单一事务快照内完成 verify + 交叉核对 + head 提取——verifier 重构拆出 `load_chain_snapshot(conn)`（同一连接读三组行，PG 连接提升 REPEATABLE READ、SQLite 显式事务快照）与 `verify_chain_snapshot`（纯校验），`verify_audit_chain` 行为不变（既有 27 项测试全过）；测试以引擎计数锁定锚定全流程只建一个引擎。残余可检测风险：两操作员同时向同一锚文件追加会造成 previous_anchor_hash 断链，被下一次校验 fail-closed 拒绝（runbook 要求串行执行）。
- **文件创建与持久化硬化（Codex 审核返工，第二提交）**：`append_anchor_line` 不再盲开 O_CREAT——既有锚文件以 `O_WRONLY|O_APPEND` 打开（不带 O_CREAT；POSIX 附带 O_NOFOLLOW，symlink 在内核 open 处即 ELOOP→AnchorInputError），文件不存在才 `O_CREAT|O_EXCL` 排他新建（0600），并发窗口内路径被抢先创建/替换则 FileExistsError 失败退出**不猜测不覆盖**（仍不加文件锁，双操作员并发按上条边界处理）；Windows CRT O_EXCL 会跟随 dangling symlink，新建后另复核路径非链接。新建文件写入 fsync 成功后在支持目录 fsync 的 POSIX 平台 fsync 父目录（EINVAL=文件系统能力不支持则跳过、其余 IO 错误上抛不虚报）；**Windows 无法打开目录 fd，跳过父目录同步并如实声明**；Windows 无 O_NOFOLLOW，前置 symlink 拒绝与 fstat 复核之间存在 symlink swap 残余竞态窗口（POSIX 已消除；锚行无敏感值且权威见证在 WORM 副本，不扩大暴露面）。半行回截/O_APPEND 单行写入/失败不掩盖原始错误/0600 语义全部保留。
- **失败回截保护区（Codex 审核返工，第三提交）**：写入、文件 fsync、新建后的父目录 fsync 三步处于**同一**失败回截保护区——此前目录 fsync 在保护区之外，新建锚文件后父目录 fsync EIO 时锚行已落盘但 CLI exit 2，操作员重跑会误判 up-to-date（状态二义，Codex 以临时目录实证 size=8 残留）。现在任一步 OSError 都尽力 ftruncate 回原大小并尽力 fsync 持久化回截（新建文件回 0 字节空文件=合法初始状态，不 unlink——删除目录项又需目录 fsync 而它正在失败）；回截或回截后的 fsync 也失败时仍上抛**原始** OSError 不虚构成功（不引入双层异常类型），残余灾难路径由下次完整校验按 partial line fail-closed 或人工排查处理（代码注释与 DEVELOPMENT.md 同步声明）。
- **如实声明的边界**：本机锚文件是可变文件系统对象（持主机写权限者可连锚文件一起重写），只是操作见证；对持库写权限者的防御依赖**另行归档到 WORM/对象锁/离线介质**（复制与介质由运维负责，工具不代管不虚报）。锚文件被截掉整行时剩余部分自洽、无法与「从未锚定」区分——权威见证是 WORM 副本（文档声明；DB 侧重算/回退仍被交叉核对拦截）。
- **文档**：DEVELOPMENT.md 审计节新增「库外锚定（M10-06）」与锚定 runbook（0027 迁移 valid 后、恢复服务前必须创建 initial anchor 并归档；定期锚定节奏；恢复/审查流程与 problems 定位口径；Windows 0600 语义；并发边界），迁移 runbook 增补第 4 步「初始锚定」；安全边界条目同步。
- **验证**：新增 `tests/test_audit_chain_anchor.py` **33 项**（31 passed / 2 skipped——skip 为 POSIX 专属的 0600 权限位与 O_NOFOLLOW 真实 symlink 测试，Windows 不适用；symlink/目录拒绝在本机实际执行，O_NOFOLLOW 能力分支在 Windows 以注入常量 + mock os.open 测试并注明）：initial anchor 单行 canonical + anchor_hash 独立重算、追加审计后第二锚成链、same head up-to-date 双模式不追加、空库 genesis 锚、verify-only 三链校验与可锚定提示、--yes 与 --verify-only 互斥、DB 链 invalid 拒绝、**DB 整链重算后 verify valid 但锚定拒绝（核心价值）**、DB sequence 回退拒绝、内部 hash 自洽的伪造锚行靠交叉核对拦截、篡改矩阵（head_hash/anchor_hash/previous 断链/重复锚点/字段集增删/schema/algorithm/anchored_at）、partial line/无尾换行/无效 UTF-8/空行/非 JSON/非对象、整行截断语义（自洽即接受+文档边界）、symlink（含 dangling）/目录/父目录缺失 exit 2、写入中途失败回截无半行、单引擎单快照、CLI exit 0/1/2 + --json 结构 + 人类摘要 + main 分发、marker 零泄漏（报告/摘要/锚文件三处）；**返工新增 7 项**：并发创建被抢先 FileExistsError 失败且不覆盖对方内容、既有文件打开不带 O_CREAT（旗标断言）、POSIX O_NOFOLLOW 真实 symlink open 拒绝且不污染目标、无 O_NOFOLLOW 平台 mock 能力分支（ELOOP→AnchorInputError + 旗标传递）、排他新建遇 symlink 路径双平台 fail-closed（POSIX EEXIST/Windows CRT 跟随后 islink 复核）且锚行不透过链接写出、父目录 fsync 仅新建调用（spy，POSIX 真实执行/Windows 按能力跳过）、目录 fsync 错误语义（无能力不打开目录/EINVAL 跳过/其余 OSError 上抛/fd 必关闭）；**第三提交新增 3 项**（均注入模拟故障，不依赖真实磁盘错误）：新建文件父目录 fsync EIO 后锚行被回截（文件回 0 字节、环境恢复后重跑正常追加不误判 up-to-date）、既有文件文件 fsync EIO 回原字节不留新增行（同一 mock 使回截后 fsync 亦失败仍上抛原始 EIO）、回截 ftruncate 本身失败仍上抛原始 ENOSPC 不掩盖；返工后聚焦 anchor+audit_chain **58 passed / 2 skipped**；全量 pytest（无 PG env）**919 passed / 27 skipped**（复跑稳定；`ruff check services/api` 全绿、`git diff --check` 干净）。
- **生产执行边界**：生产 0027 迁移 + 首次锚定留待运维按 DEVELOPMENT.md「审计」节 runbook 执行（迁移 valid 后立即 initial anchor 并归档 WORM，再恢复服务）；本切片零生产连接。

**M10-05 外部 coturn 部署模板已完成并验证**（分支未合并；模板为**独立 compose 文件**，主栈 local/hybrid/cloud 任一 profile 默认渲染均不含 coturn、现有启动行为零变化；**生产外部网络验收未覆盖**——无真实公网 IP/域名/证书，只验证了配置渲染与本机隔离监听，不虚报 TURN 可用性）：

- **交付物**：`infra/coturn/{docker-compose.coturn.yml, entrypoint.sh, .env.example, turnserver.conf.example}` + `docs/COTURN_DEPLOYMENT.md`（部署/防火墙/LiveKit 联动/分级验证）+ `services/api/tests/test_coturn_template.py`（67 项，含门控冒烟）。
- **fail-closed 两层**：① compose `:?` 插值——`COTURN_STATIC_AUTH_SECRET` / `COTURN_EXTERNAL_IP` 缺失时 `config/up/down/logs` 全部直接失败、无默认值兜底；② entrypoint 二道校验——占位/常见弱值/仓库开发占位 secret、secret 长度 <32、secret/realm/证书路径值含换行/空白/控制字符（配置注入防线）、external-ip 非 IPv4（仅支持 IPv4 与 PUBLIC/PRIVATE IPv4，逐半边校验）或占位/loopback（loopback 仅本机监听冒烟可显式 `COTURN_ALLOW_LOOPBACK_EXTERNAL=true` 豁免）、端口非纯数字或越界（listening/TLS/relay 全部要求 1024-65535，65536 拒绝）、relay 段倒置/超宽(>2000)、listening/TLS/relay **自冲突无条件拒绝**（TLS disabled 亦然——compose 无条件映射 TLS TCP 端口）、任一端口角色与主栈 LiveKit 端口 7880-7892（TCP 7880 signal/TCP 7881 rtc/UDP 7882-7892 媒体，协议无关判定）同机冲突（跨机部署 `COTURN_ALLOW_LIVEKIT_PORT_OVERLAP=true` 豁免）、布尔开关无效值（maybe/1/yes 拒绝不静默当 false）、`COTURN_TLS_ENABLED=true` 但证书文件不存在（**不做假 TLS 声明**）——一律拒绝启动。
- **镜像可重现**：默认 pin 本机已实测 digest `coturn/coturn@sha256:aa68aab...`（不再 `:latest`）；运维换镜像必须显式覆盖 `COTURN_IMAGE`，测试锁定默认渲染为 digest pin。
- **显式无猜测**：external-ip 必填（1:1 NAT 支持 PUBLIC/PRIVATE 形式）；relay 段默认 50000-50099（UDP+TCP，与 7882-7892 错开，compose 端口映射与 coturn min/max-port 同源 env 插值不会漂移）；listening 3478 UDP+TCP；TLS 5349 TCP 仅启用时真正监听（未启用时端口映射后无服务，非假 TLS）；secret 只经部署 env（`.env` 不入库 / 部署 secret）注入，运行时在容器内生成 `/tmp/aios-turnserver.conf`（600 权限）。`COTURN_CONFIG_ONLY=true` 打印脱敏配置用于排障/测试。
- **容器实测校准**（真启动发现并修正，非纸面设计）：官方镜像以非 root 运行（`/run` 不可写 → 改 `/tmp`，模板/文档口径已统一为 `/tmp/aios-turnserver.conf` 并以测试锁定）；当前 coturn/coturn 已移除 `no-tlsv1`/`no-tlsv1_1`/`no-loopback-peers`/`no-cli` 选项（写入只产生 Bad configuration format 告警，新版默认等价防护），生成配置只保留仍有效的 `no-multicast-peers`；`:?` 插值先于一切子命令——`down`/`logs` 同样需要必填变量（文档已注明）；entrypoint.sh git mode 为 100755（executable bit 语义正确，测试经 `git ls-files -s` 锁定）。
- **与 LiveKit/API 配合（API 零改动）**：iceServers 由 LiveKit 按 server config `turn` 段经 signal join 下发给浏览器；LiveKit 用 `turn.secret` 现算 TURN REST 时间受限凭据，coturn `static-auth-secret` 同算法校验——两处 secret 同值即可，浏览器端零配置。livekit-public.yaml 默认仍 `turn.enabled=false`，仅加注释说明部署副本如何追加 turn 段（secret 只进部署 env，不入库；不设 `udp_port`——那是 LiveKit 内嵌 TURN 开关）。
- **返工（Codex 独立复现 8 项缺陷，全部修复）**：① LiveKit 端口冲突检查漏 TCP 7880/7881（`COTURN_LISTEN_PORT=7880` 曾仍 exit 0）——现按协议无关的 7880-7892 全段拦截（listening/TLS/relay 三角色）；② 端口无上限校验（`RELAY_PORT_END=65536` 曾生成 `max-port=65536`）——全部端口 1024-65535；③ 端口自冲突未 fail-closed——listening==TLS、listening/TLS 落 relay 段内现在无条件拒绝（TLS disabled 亦然，因 compose 一直映射 TLS TCP 端口），无豁免；④ 配置注入防线缺失——secret/realm/证书路径拒绝换行/空白/控制字符，external-ip 严格 IPv4/PUBLIC-PRIVATE IPv4 白名单（IPv6 不支持，已在文档声明边界），证书路径必须 `/` 开头绝对路径；⑤ 无效布尔值（`VERBOSE=maybe`）曾静默当 false——5 个布尔开关严格 true/false 否则拒绝启动；⑥ 默认镜像 `:latest` 不可重现——改 pin 实测 digest；⑦ 冒烟 finally down 只执行不断言——现断言 down exit 0 且独立 project 容器无残留（label 只读查询，不碰其他 project）；⑧ 文档 `/run` 与实际 `/tmp` 不一致、报告称 755 但 git mode 需核实——口径统一并以测试锁定（当前 index 100755）。每项均有回归测试（7880/7881/65536/自冲突/invalid boolean/注入矩阵等）。
- **验证**：聚焦 `test_coturn_template.py` **66 passed / 1 skipped**（skip 为门控冒烟；共 67 项）；门控冒烟 `AIOS_COTURN_SMOKE=1` **返工后再次执行通过**（隔离：随机测试 secret、loopback 豁免、仅绑 127.0.0.1、relay 段缩至 50000-50009、独立 project `ai-learning-os-coturn`；容器真实启动、**STUN Binding 请求得到 0x0101 响应且 transaction id 匹配**（UDP 3478 协议级探测）、日志无 Bad configuration format、**down 断言 exit 0 且 project 容器无残留**）；全量 pytest 不设 `AIOS_PG_TEST_URL` **888 passed / 25 skipped**（SQLite 路径零 PG 连接）；`ruff check services/api` 全绿；`git diff --check` 干净。
- **未覆盖（生产外部网络验收，留待运维执行）**：真实公网 IP/域名/证书下 TURN/TLS 中继验收（trickle-ice 出 relay 候选）、真实对称 NAT/禁 UDP 出站环境浏览器语音经 TURN 的端到端验证、LiveKit `turn.enabled` 生产联动实测、IPv6 部署路径（external-ip 仅 IPv4）——验证步骤见 docs/COTURN_DEPLOYMENT.md 第 5.2 节；**本机监听冒烟不构成 TURN 可用性验收**（只证明配置合法且 UDP 3478 在听）。

**M10-04 第一切片：历史无归属试卷只读分类报告与安全迁移 CLI 已完成并验证**（feature/M10-04-legacy-paper-governance，分支未合并；**生产迁移未执行**——只做了只读复核与 dry-run 冒烟；含独立审查修复：export-delete 完整归档校验、排他创建禁覆盖、删除事务快照复核、assign-owner/keep-public 事务内复核）：

- **只读分类报告**：`python -m app.ops.cli legacy-paper-report [--json] [--output PATH]`。范围 `owner_id IS NULL 且 source != 'AI Learning OS seed'`；默认人类可读摘要（不含生产 paper ID），`--json` 全量明细；`--output` 写文件强制落在 gitignore 的 artifacts/temp 目录（直接父目录名 artifacts/temp，或 `git check-ignore` 判定忽略；Windows `%TEMP%` 是任意路径祖先，不能按祖先名放行），其他路径退出码 2；缺 DB fail-closed 退出码 2；报告对数据库零写入。每卷含 paper_id/标题/来源/题量/总分/是否被历史考试引用/引用考试数/首次与最近引用时间/建议路径；汇总含总数、被引用/未引用、题量分桶、来源分布、建议路径统计、最近引用月份分布。papers 表无 created_at/updated_at 列（schema 事实），创建/更新时间如实输出 null 并附说明，时间证据以 `exam_sessions.started_at` 派生。
- **建议路径规则（确定性）**：被历史考试引用→keep_public；未引用且有题→assign_owner；未引用空卷→export_review。
- **安全迁移 CLI**：`legacy-paper-migrate {keep-public,assign-owner,export-delete}`，默认 dry-run 只打印计划、`--yes` 才执行。只接受精确 paper ID（`--paper-id` 可重复 / `--ids-file` 每行一个，`#` 注释与空行忽略；拒绝 `*`/`%` 与超长），**未知 ID 整体拒绝**（退出码 1，陈旧清单 fail-closed）；seed 卷与已归属卷跳过并给原因。assign-owner：`--to` 精确匹配已存在用户名或用户 ID（不支持模糊），**同一显式事务内先 FOR UPDATE 锁定并复核目标用户仍存在**（消除解析与写入之间的并发窗口；PG FOR UPDATE 生效，SQLite 忽略由库级锁兜底），再锁行复核 owner/source 与行数，任一不符整体回滚且不写审计；before/after 同事务写审计（action `ops.legacy_paper.assign_owner`）。export-delete：必须 `--export` JSONL（路径同 artifacts/temp 约束），**排他创建导出档案——目标已存在（含 symlink/dangling symlink，Windows 下 CRT O_EXCL 会跟随 symlink，故创建后另复核路径本身非符号链接）一律拒绝覆盖、不动 DB**（历史证据不可静默覆盖）；导出 IO OSError → 稳定失败计划（退出码 1）不删任何行不写成功审计，写入后 fsync 落盘；回读做**完整归档校验**：以导出前内存快照为期望值逐行解析后做确定性全等比较（JSON canonical，paper 全字段 + questions 全字段，含题目 ID 精确集合、缺行/重复/错行；malformed paper.id 非字符串/空值/不可哈希一律计为 problems 不抛异常），同 ID 题干/答案/解释被损坏也能拦截；**删除事务内在锁定 papers 后复查当前 question 快照与已验证档案逐字段一致**（不只比 rowcount——同数量换内容也整体回滚），并复查考试引用（>0 抛错回滚，**不级联删考试**）、题目/试卷删除行数与计划一致否则回滚，审计同事务；只删选中试卷的 questions+papers 行，资源/共享数据不动。keep-public：`--yes` 在审计事务内先锁定并复核 eligible 行数/owner/source 与计划一致（陈旧计划整体回滚不写审计），再写审计决策（`papers_modified=0`），不篡改试卷内容。
- **生产库只读复核（未执行任何迁移）**：`legacy-paper-report` 对生产库输出：总数 **744**、被引用 742、未引用 2、题目总数 1397、来源全部 `imported`、建议 keep_public=742 / assign_owner=2 / export_review=0、最近引用月份 2026-08=133 / 2026-09=609 / unreferenced=2；与 psql 只读交叉验证一致（744/1397/2；月份 CTE 口径 133/609）。生产 dry-run 冒烟：keep-public 单卷计划 exit 0；export-delete 对被引用卷标记 blocked 且不落盘。744 与 M10-03 台账预期一致。
- **验证**：全量 pytest（真实 PG 5433，`AIOS_PG_TEST_URL` 门控集全跑）**778 passed / 2 skipped**（`test_legacy_paper_governance.py` 29 项：报告分类与汇总、引用统计、报告只读、CLI fail-closed、`--output` 路径安全、dry-run 不落盘不修改、`--yes` 缺失不执行、无效 ID 整体拒绝、行数不一致事务回滚、assign-owner 成功+审计、用户名/ID 解析与未知用户拒绝、**事务内目标用户复核失败回滚不审计**、keep-public 仅审计、**陈旧行计划回滚不写审计**、export-delete 拒绝被引用卷、未引用卷导出后删除、导出校验失败不删库、**同 ID 内容损坏校验失败且 DB 不变、malformed/non-string paper.id 计为 problems 不抛异常、既有归档（含 dangling symlink）拒绝覆盖且 DB 不变、writer OSError/FileExistsError 稳定失败且 DB 不变、同数量换内容在删除事务被拒绝**、validate_export_file 单元、ids-file、main 分发）；`uv run ruff check services/api` 全绿；npm typecheck/lint/build 全绿。
- **返工（M10-04 第二切片：AIOS_PG_TEST_URL 测试隔离门控）**：独立验收发现设置 `AIOS_PG_TEST_URL=postgresql+asyncpg://aios:aios@127.0.0.1:5433/ai_learning_os`（共享主库）跑全量 pytest 会向主库永久写入测试卷——`test_pg_integration.py` 的 8 张「PG 验证卷」导入每轮落库，最近 **6 批 × 8 = 48 张**（最后一批发生在独立全量测试期间），只读分类报告从 744/1397 恶化为 **792/1487**。修复：新增 `services/api/app/db/test_gate.py` 统一 fail-closed 白名单门控（**纯 URL 解析零连接**，被拒测试在建立任何连接前跳过且拿不到连接串；只放行 `ai_learning_os_test` / `ai_learning_os_drill` 及其 `<名>_` 前缀变体；主/共享库名 `ai_learning_os`、维护库 `postgres`、缺库名、非 PG 驱动、无法解析 URL、同名前缀近亲如 `ai_learning_os_testx` 一律拒绝并给原因，原因不回显凭据）；五个读 `AIOS_PG_TEST_URL` 的测试文件（pg_integration/paper_ownership/load_reliability/idempotent_submit/backup_drill）全部改为复用同一门控。新增 `services/api/scripts/create_pg_test_db.py` 创建隔离测试库（只「查存在 + CREATE DATABASE」，绝不 DROP/写入任何既有库；库名必须过门控白名单，维护连接拒绝落在主库，建后回连验证 `current_database()`）。CI 的 PG service 与 `AIOS_PG_TEST_URL`/migration `DATABASE_URL` 统一改用隔离库名 `ai_learning_os_test`（本地与 CI 同一规则）。文档（DEVELOPMENT.md 本地验证块）重写为「先建隔离库再指向 `ai_learning_os_test`」并明令禁止 5433/ai_learning_os 作 `AIOS_PG_TEST_URL`。回归测试 `test_pg_test_gate.py`：URL 解析边界（任意主机/端口/驱动/大小写/空白下的主库名、同名前缀、缺库名、空值、坏 URL、非 PG 驱动、凭据不进 reason）+ 端到端子进程守卫（主库名 → 模块全 skip 退出码 0 零连接；隔离库名 → 测试真实执行）。**验证**：`test_pg_test_gate.py` 9 项全过；不设 `AIOS_PG_TEST_URL` 全量 **767 passed / 24 skipped**（SQLite 路径，零 PG 连接）；指向 `ai_learning_os_test` 全量 **789 passed / 2 skipped**（真实 PG 路径，脚本回连证明 `current_database()=ai_learning_os_test`，本轮 8 张验证卷落在测试库）；事故场景复跑（`AIOS_PG_TEST_URL` 指向真实 5433/ai_learning_os）PG 门控集 **23 项全部 skip 且原因可见**，主库 papers 计数前后一致（807/792 未引用无归属，零写入）；ruff、npm typecheck/lint/build、`git diff --check` 全绿。
- **未覆盖/后续切片**：生产迁移尚未执行（工具就绪，744 张分类待人工决策后逐批 `--yes`）；**主库 48 张测试污染卷未清理**（见「阻塞与风险」事故行：须另行人工批准 + 精确 paper ID 审计后才能执行清理）；审计哈希链或 WORM；外部 coturn 部署模板；云语音/检索/LLM provider 真实端点 key 冒烟。

**M10-04 第三切片：generation/variant 历史草稿归属治理已完成并验证**（分支未合并；**生产未执行任何迁移**——本轮只交付只读报告与默认 dry-run 的迁移工具，生产库零写入，全部验证在本地 SQLite 替身库完成）：

- **只读归属报告**：`python -m app.ops.cli draft-owner-report [--kind course-generation|variant-question] [--json] [--output PATH]`（缺省两类都报）。范围仅 `course_generation_drafts` / `variant_question_drafts` 中 `owner_id IS NULL` 的历史行（生产只读事实：各 4 条，各含 3 条 NULL 归属——pending_review 2 + approved 1）；报告零写入。两类表无资源外键锚（0025），引用从业务 JSON 重构：course-generation 读 `plan.lessons[].resources[].resource_id`，variant-question 读 `variants[].evidence.resource_id`（去重升序，结构异常按无引用处理，不崩溃）。每条明细含 kind/draft_id/status/created_at/reviewed_at、计数与业务摘要（chapter_count/lesson_count/goal/dag_version 或 variant_count/generation_note）、引用 resource_id 去重列表、distinct resource owner 列表、无主资源计数、缺失 resource 列表、建议路径与建议 owner。**建议规则确定性**：全部引用资源存在且同属唯一非 NULL owner 才建议 assign_owner 并给出该 owner；无引用/含 NULL owner 资源/多 owner/资源缺失一律 manual_review，不自动猜测用户。默认人类可读摘要不含生产 draft_id；`--json`/`--output` 才含全量明细；`--output` 复用第一切片 artifacts/temp 路径护栏（直接父目录名 artifacts/temp 或 `git check-ignore`，Windows `%TEMP%` 祖先路径不放行），违规退出码 2；缺 DB fail-closed 退出码 2。汇总含按 kind/status/建议路径统计、资源引用与 owner 分布（多 owner 资源精确计入各自桶，不虚报）、可自动归属草稿按 owner 分布、缺失/无主资源数。
- **安全迁移 CLI**：`draft-owner-migrate {assign-owner,keep-unowned}`，`--kind` 必填，`--draft-id` 可重复 / `--ids-file`，默认 dry-run 只打印计划、`--yes` 才执行。只接受精确 ID（拒绝 `*`/`%`/超长/空集），**未知 ID 或属于另一 kind 的 ID 整体拒绝**（退出码 1，陈旧清单 fail-closed）；已归属行跳过并给原因；只处理 `owner_id IS NULL` 的行——不改 status、不改业务 JSON、不删任何数据。assign-owner：`--to` 精确已存在用户名或用户 ID（不支持模糊），同一显式事务内先 FOR UPDATE 锁定复核目标用户仍存在（消除解析与写入间并发窗口），再锁定草稿行复核 owner 仍为 NULL 且行数与计划一致，通过才更新 owner_id 并同事务写审计（action `ops.draft_owner.assign_owner`，before/after 明确 kind 与 ID 集合）；keep-unowned：同样锁定复核 NULL 行与行数，不修改草稿，只写审计决策（`drafts_modified=0`，action `ops.draft_owner.keep_unowned`）。dry-run、未知 ID、目标用户不存在、行状态漂移、审计写入失败均不写业务数据、不写成功审计（事务回滚，CLI 退出码 1；参数错误退出码 2）。审计只含治理必需的 kind/ID/owner ID，不含 key/token/secret/资源正文。
- **实现**：`services/api/app/ops/draft_ownership.py` + `services/api/app/ops/cli.py` 注册两个子命令。安全路径护栏复用 `legacy_papers.is_safe_artifact_path`，审计复用 `audit_insert_values`，事务/锁定复核模式与 legacy paper 迁移同构（独立小实现 `_resolve_target_user`/`_lock_and_verify`，不跨模块引私有函数、不重构无关模块）。
- **验证**：`pytest services/api/tests/test_draft_ownership.py services/api/tests/test_m905_ownership_audit.py` **39 passed**（新增 `test_draft_ownership.py` 22 项：引用提取防御式解析、两类报告字段与汇总聚合、kind 过滤与未知 kind 拒绝、报告零写入、摘要不泄生产 draft_id、CLI 摘要/JSON/输出路径护栏、main 分发、ID 字面量校验（通配符/超长/空集）、缺 DB fail-closed、`--to` 必填、argparse 拒绝未知 kind、dry-run 不写库不写审计、`--yes` 缺失不执行、未知/跨 kind ID 整体拒绝、assign-owner 成功 + owner 更新 + 同事务审计 + status/业务 JSON 不动、用户名/ID 解析与未知用户拒绝、事务内目标用户复核失败回滚、审计写失败业务更新回滚、行数漂移/owner 漂移事务回滚、keep-unowned 仅审计 + 陈旧计划回滚、ids-file）；清除 `AIOS_PG_TEST_URL`/`DATABASE_URL` 后 SQLite 全量 **795 passed / 24 skipped**；`ruff check services/api` 全绿；`git diff --check` 干净。
- **生产执行边界**：3+3 条 NULL 归属草稿的归属决策（当前引用资源均为公共/NULL owner，预期全部 manual_review）留待运维用只读 report 复核后逐批显式 `--yes`；本切片不做生产归属决策。

**M10-04 第四切片：治理审计防篡改哈希链已完成并验证**（分支未合并；**生产主库（5433/ai_learning_os）未执行 `0027_audit_chain`**——迁移与应用改动只落在代码与测试，生产未执行迁移、零写入；Claude 实现与测试未连接生产，Codex 只做了生产只读复核（见下方独立验收证据）；生产迁移 runbook 见 DEVELOPMENT.md「审计」节）：

- **schema（`0027_audit_chain`）**：`audit_chain_entries`（`audit_id` PK + FK `audit_log.id` ON DELETE RESTRICT——删审计行不留痕在数据库层即被拒绝、`sequence` 全局唯一从 1 连续、`previous_hash`/`entry_hash` CHAR(64)、`algorithm`）+ `audit_chain_state` 单行（CHECK id=1，`last_sequence`/`last_hash` 为应用层 FOR UPDATE 锁点）。upgrade 按 `audit_log.id` 升序为存量记录一次性建链（genesis previous_hash=64 个 0），建链算法 import `app.domain.audit_chain` 与应用层同源（杜绝 SQL/Python 两套规则漂移）；downgrade 只删两张新表不动审计数据；空库也落 genesis state（0 entry + state(0,genesis) 是合法链）。
- **应用层唯一写入入口 `append_audit(session, payload, clock)`**（`app/domain/audit_chain.py`）：调用方事务内 FOR UPDATE 锁 state（缺失时 `INSERT ... ON CONFLICT DO NOTHING` 原子初始化，并发不双初始化）→ 分配 sequence → 插入 audit 行并 flush 拿 id → SHA-256 计算 entry_hash → 同事务写 entry + 推进 state，任一步失败随调用方事务整体回滚（fail-closed）。canonical JSON：sort-keys + 紧凑分隔符 + UTF-8，datetime 统一 UTC 恒定微秒位（SQLite 读回 naive 视为 UTC，与 PG aware 读回序列化一致，跨方言可重算）。payload before/after 递归扫描敏感键（password/passwd/secret/token/api-key/private-key 及前后缀变体），命中即拒绝写入——secret 不入日志也不入哈希。
- **写入点全面收敛**：rg 全量核查后，9 个 repositories（audit/concept_dag/sources/users/四类草稿）与 3 个 ops（data_hygiene/legacy_papers/draft_ownership，共 6 处）生产审计写入全部改走 `append_audit`；`audit_insert_values` 标准化 helper 从 repositories.audit 移至 domain/audit_chain 与链实现同源。静态守卫测试禁止生产代码直接构造 `AuditLogRow` 绕链（唯一豁免：append_audit 实现与 ORM 定义本身）。
- **只读校验 CLI**：`python -m app.ops.cli audit-chain-verify --db-url ... [--json]`（`app/ops/audit_chain_verify.py`）。全量重算比对：entries 与 audit_log 一一对应（多 audit=漏记/多 entry=伪造）、sequence 从 1 连续、genesis previous_hash、逐条 previous/entry hash 链接、algorithm、state head 与链尾一致（含 state 缺失/多行）。退出码 valid=0 / invalid=1 / 缺 `--db-url` 或连接失败=2；对数据库零写入；problems 只含 audit_id/sequence 与原因，不含 before/after 正文（测试用 marker 字符串证明零泄漏）。
- **如实声明的边界**：哈希链可检测篡改与漏记（改行内容、删 entry、跳号、head 漂移），**不等于数字签名，也不是存储级 WORM**——持数据库写权限的攻击者理论上可整链重算；抵御整链重算需外部备份/对象锁等存储层锚定（定期把 head_hash 记录到库外），不在本切片范围。文档（DEVELOPMENT.md 审计节）同步。
- **验证**：新增 `tests/test_audit_chain.py` **27 项**全过（canonical JSON 确定性与时区归一、entry_hash 对全部稳定字段敏感、append_audit 两条成链 + state 同事务推进 + 空库安全初始化、事务回滚零残留且重写仍从 sequence 1 起、缺字段/敏感键（含 list 嵌套与 access-token 变体）拒绝、篡改矩阵——action/before 篡改、entry_hash/previous_hash 篡改、删 entry（漏记+断裂+head）、删 audit 行（孤儿 entry）、sequence gap、head/last_sequence/algorithm 漂移、state 缺失、表缺失、空链合法、marker 零泄漏、静态守卫、CLI exit 0/1/2 + --json + main 分发、0027 存量建链 + downgrade 只删新表 + 空库 genesis state）；受影响既有套件 admin_audit / m905_ownership_audit / draft_ownership / legacy_paper_governance / data_hygiene / paper_ownership / migrations / repository_contract **129 项全过**（两处 monkeypatch 同步：审计失败注入点从 `AuditLogRow` 构造/`audit_insert_values` 改为 `append_audit`，语义不变）。
- **独立验收证据（实现方与验收方分开记录，2026-09-04）**：
  - **Claude 实现/自测**：聚焦套件 **130 passed / 1 skipped**；全量 **822 passed / 24 skipped**；`ruff check services/api` 与 `git diff --check` 通过。实现与全部测试**未连接生产库**。
  - **Codex 独立复验**（同分支同代码）：同套聚焦 **130 passed / 1 skipped**；全量 **822 passed / 24 skipped**；ruff / diff check 通过。
  - **Codex 隔离 PG 冒烟**：新建白名单内隔离库 `ai_learning_os_test_audit_20260904`（过 test_gate 门控，非主库），`alembic` 升级至 0026 后写入 3 条测试审计，执行 0027 建链后 verifier **VALID（3/3，exit 0）**；再用 `append_audit` 追加 1 条后复验 **VALID（4/4，exit 0）**——迁移建链与增量写入两条路径均闭环。
  - **Codex 生产只读复核**：主库仍 `0026_paper_owner`（未迁移），audit_log=69、papers_total=807、unowned_imported=792、course_generation NULL owner=3、variant_question NULL owner=3；`audit_chain_entries`/`audit_chain_state` 表不存在（与「未执行 0027」一致）；对主库运行 verifier 如实返回 **INVALID / exit 1**，原因为链表缺失（不误报有效）。复核全程零写入。
  - **表述口径**：不声称「生产零连接」——准确说法是 Claude 实现与测试未连接生产，Codex 只做了生产只读复核；生产未执行迁移、零写入。
- **剩余风险**：生产主库执行 0027 前生产审计仍为 append-only 无链形态（verify 会如实报表缺失 exit 1，不误报；生产执行按 DEVELOPMENT.md「审计」节 runbook：先备份 + quiesce 审计写入方，迁移后 verify valid exit 0 才恢复服务）；整链重算检测需后续切片引入外部锚定（head_hash 库外存证）。

## 更早任务（M10-03 生产数据与安全基线）

**M10-03 生产数据与安全基线已完成本阶段验收**（feature/M10-03-production-data-security；试卷归属基线提交 `2027d16`，Web cookie 收尾 `8149a65`，数据盘点/清理 `47052ae`）：

- **试卷归属与可见性**：`papers.owner_id` 迁移到 `0026_paper_owner`；auth on 时列表/开考/选题/学习计划统一按「系统公共卷 + 当前用户自有卷」过滤，admin 不放大他人私有卷；跨用户开考 404，不暴露存在性。auth off 继续写 NULL，保持本地单用户语义。
- **Web 认证安全升级**：浏览器登录态改为 `aios_auth` HttpOnly cookie，默认 `SameSite=Lax`、`Path=/`；compose 透传 `AIOS_AUTH_COOKIE_SECURE/SAMESITE`，`SameSite=None` 必须搭配 Secure，否则启动失败。Web 不再读取/保存 `access_token`，登录后清理 legacy `aios_token`，所有请求 `credentials: include`。Bearer 保留给 CLI/API；cookie 与 Bearer 共用验签、过期、幽灵用户路径，admin 角色仍实时读库。`/auth/logout` 幂等清 cookie；CORS 显式允许 credentials 且通配符 `*` fail-closed（收尾自查发现：Starlette 在 credentials 模式下会把 `*` 反射成任意 Origin+凭据放行，已在 Settings 层拒绝，含直接单元测试）。
- **生产数据盘点/清理**：新增 `python -m app.ops.cli data-inventory` 与 `acceptance-clean`。inventory 只读、缺 DB fail-closed；清理默认 dry-run，必须 `--yes`，只按显式用户名前缀匹配 learner（默认 `smoke_` / `voice_smoke_`），拒绝 `*` / `%`；admin 即使匹配也跳过；删除按预收集精确行 ID 单数据库事务执行，数量不一致整体回滚；audit append-only 保留；对象存储只删「仅被本次待删数据引用」的 key，共享 key 不删。
- **真实生产库清理结果**：默认验收清理实际删除 28 个 learner、15 resources / chunks / evidence；本轮候选 key 均为共享或不独占，`unique_object_keys_eligible_for_delete=0`，因此未删 MinIO 对象。清理后 inventory：users 11（admin 3 / learner 8）、acceptance_candidates 0、papers 746（system seed 2 / non-seed NULL owner 744 / private owned 0）、resources 17、exams 1851、voice transcripts 83、pending drafts 7、stored audio 0、failed parse jobs 0。744 张历史无归属卷与 7 个待审草稿保留为人工审阅项，禁止被验收清理自动删除。
- **验证**：API 全量 `726 passed / 24 skipped`（新增认证 cookie、CORS 通配符 fail-closed、试卷归属、数据清理测试；含共享 storage_key 不删/独占 key 才删的直接单元测试）；ruff 全绿；Web typecheck/lint/build 全绿；真实 PG 试卷归属 `6 passed`，空库 Alembic `upgrade head -> downgrade 0025 -> upgrade head` 全成功；Docker local 栈 api/web/postgres/redis/minio/livekit 全 healthy；真实 Chromium 回归 **21/21 PASS**（HttpOnly cookie、localStorage 无 token、刷新仍登录、退出清 cookie、匿名受保护请求数 0、角色入口差异）；清理与浏览器验收后 API 日志无 traceback/error。收尾复验注记：api 容器曾被以缺省 env 重建导致 CORS 丢失 3010 联动（web 端口漂移风险实证），按 `AIOS_WEB_PORT=3010` 重建后复跑 Chromium 回归仍 21/21 PASS，登录 preflight 实测 `access-control-allow-credentials: true` + 精确 origin 反射。
- **本阶段剩余生产风险**：744 张非 seed `owner_id=NULL` 历史公共卷需要人工分类（保留公共、归属迁移或导出后删除）；generation/variant 历史草稿 NULL 归属仍需治理；审计哈希链未做；TURN 未内置，对称 NAT 场景仍需外部 coturn；云语音/检索/LLM provider 真实 key 冒烟尚未执行（key 只进部署 secret/env，不入库不入码）。

## 更早任务（M10-02 Web 治理与学习工作台整合）

**M10-02 Web 治理与学习工作台整合已完成合并**（feature/M10-02-web-governance-workbench，PR #4；最终 head `74c4568`，merge `d725c454`）：

- **auth/me 角色披露**：UserOut 增 role（learner/admin），register/me 均返回；角色实时读库语义保持（promote 后旧 token 不重签立即透出 admin）；auth off 时 me 仍 401（无用户上下文不虚构）。前端仅用 role 渲染治理入口——安全边界仍在后端 require_admin（learner 强访队列/审计 API 403，页面只给无泄露提示）。
- **/governance 治理工作台**：五 tab（课程导入/课程生成/试卷抽取/变式题/审计日志）；每类队列摘要计数 + 状态过滤 + 关键元数据 + 折叠详情（详情端点实时刷新）；approve/reject 带可选备注（≤512 写审计），动作后刷新队列与详情，终态重复审核 409 给明确反馈并刷新到最新；审计视图 actor/action/target/time/summary 可读可刷新，before/after 折叠展示且不含密钥类字段。
- **/progress 学习工作台**（保留路由）：聚合 daily-plan/states/papers（Promise.allSettled 单路失败不掩他路）；今日任务三分类（新学/复习/错题重测）带服务端 reason 与概念 chips；薄弱概念 mastery 分带 + 证据计数；试卷卡一键跳 /exam/[paperId] 与 /voice/[paperId]；空状态/API 错误/未登录/本地模式均诚实卡片，不虚构数据。
- **首页轻量聚合**：hero 收缩为单行 3xl（去营销化）；三个数字卡（今日任务/薄弱概念/可练试卷）+ 三个模式入口；未登录不发请求（避免 401 强跳打断浏览），数字如实显示「登录后可见」；不复制完整工作台。
- **浏览器验证暴露并修复两缺陷**：① AppShell 认证徽章只在 mount 探测一次——登录后 router.push 不触发重探，徽章仍显示「登录」、治理入口不出现（M9-03 遗留）；改为 pathname 变化时重探。② 审核动作后队列仍按「待审」过滤，刚审的卡片与终态详情直接消失而非确认结果；动作成功/409 后切「全部」保持可见。
- **Codex 独立验收复现两合并前缺陷，已修复（d96d875 + 回归脚本 2871c35）**：
  1. /progress 加载条件 `auth?.mode !== "anonymous"` 在认证未定（null）时为真——未登录访问先发 daily-plan/states/papers 三个受保护请求，触发 401 全局跳转 /login，「请先登录」空态从未出现；修复为仅明确 disabled/authenticated 才加载与渲染数据区，探测中显示「正在确认访问权限」（与 /governance 一致）。
  2. 退出登录只 clearSession + router.refresh()——pathname 不变不触发重探，实测退出后 header 仍显示 admin_m10、治理入口仍可见；修复为退出同步置 anonymous（徽章/治理入口立即消失）+ 跳 /login 离开可能含私有数据的页面。
  - **回归验证**：新增 `infra/smoke_web_governance.py`（可重复浏览器回归，Python Playwright + 真实 Chromium，遵循 infra/smoke_* 惯例；栈在跑时 `python infra/smoke_web_governance.py`，web 3010/api 8000/容器内 CLI promote，幂等可重跑）——**17 项检查全 PASS**：A 未登录 /progress 停留原地+「请先登录」+**受保护 API 请求数 0**（请求级监听断言）；B admin 在 /governance 退出后 aios_token null+徽章消失+登录入口出现+治理入口消失+路由离开到 /login；C learner /progress 渲染 seeded 今日任务/薄弱概念/试卷入口；D learner 无治理入口（admin 有在 B0 断言）。**取舍说明**：项目无 jest/vitest/playwright-test 前端单测框架（package.json 仅 typecheck/lint/build），为最小修复不引入整套测试栈，浏览器行为回归以本项目内可重复脚本 + 文档化命令覆盖；API 未改动（本轮仅前端两文件 + infra 脚本 + 文档，未跑 pytest，远端 CI 全量把关）。
- **类型与 client**：四类草稿/audit/planner/student state/用户资料 TypeScript 类型补齐；ApiError(status) 区分 403/409；draftEndpoints 工厂覆盖四类同构端点；全部请求经统一 API client，组件零直连。
- **证据**：本地全量 pytest **731 passed 1 skipped**（725→732 +7：me role 4 测 + 治理页面 API 契约 3 测；唯一 skip 为 AIOS_COMPOSE_SMOKE 门控由远端 CI 覆盖；PG 5433/MinIO 9000 真实服务）；ruff 全绿；npm typecheck/lint/build 全绿（10 路由）；**Docker 栈真实浏览器 17 项检查全 PASS（13.2s）**——learner 10 项（首页聚合/导航无治理入口/governance 403 无泄露/工作台 seeded planner·states·papers 渲染/一键跳考并成功创建服务端会话）+ admin 7 项（治理入口/五 tab/待审队列/详情元数据/approve+队列刷新/终态不可再审提示/审计回查）；api 容器日志零 traceback；**远端终局证据**——PR #4 最终 head run **33721688962 三 job 全绿**（Web 1m7s / API 2m35s / Docker compose build+healthy+smoke 2m19s），merge `d725c454` 后 main run **33721967556 三 job 全绿**（Web 1m14s / API 2m27s / Docker 2m26s）。

## 更早任务（M9-08 收尾）

**M9-08 局域网语音连通性与 LiveKit 部署收尾已完成**（feature/M9-08-public-voice-networking，PR #3 CI 绿后合并）：

- **PUBLIC_LIVEKIT_URL**：token 返回**浏览器可达** LiveKit 地址——公开模式必配（fail-closed：公开绑定时缺失/容器内部地址/127.0.0.1 拒绝启动）；本机模式留空回退 ws://127.0.0.1:7880；**修复 compose LIVEKIT_URL 语义**（原注入容器内部地址 ws://livekit:7880，局域网浏览器不可达——smoke_voice 真实验证时暴露）。
- **_cors_is_local_only 修复**：urlsplit 精确 host 解析（消除 `evil-localhost.attacker.com` 类子串误判），公开绑定 + localhost-only CORS 拒启语义保持。
- **LiveKit 部署收尾**：config 可切换（AIOS_LIVEKIT_CONFIG，local/public 双 yaml；public 版 use_external_ip=true 公网自动探测）；`--node-ip`（AIOS_LIVEKIT_EXTERNAL_IP）局域网媒体通告；凭据与 API 同源；TURN/STUN/UDP 拓扑写入文档。
- **真实客户端连通验证**（livekit.rtc 真客户端，非 health 冒充）：local 与 public（LAN_IP=192.168.8.3）两模式全链路 PASS——token 鉴权 → Room.connect → CONN_CONNECTED → 可靠数据通道 publish → 干净断开；公开模式 token ws_url 实测指向 LAN 地址。
- **证据**：本地全量 pytest **723 passed 2 skipped**（717→723 +6）；npm/ruff 全绿；Docker 实测（数据面固定 loopback、弱配置拒启、零 traceback、卷保留）；远端 CI——PR #3 run 33712317977 绿、**main run 33712566518 绿**。

## 已完成任务

| 任务 | 提交 | 测试证据 | 日期 |
|---|---|---|---|
| M0-01 生产 monorepo | 036cd6e | typecheck/lint/build/pytest/ruff 全绿 | 2026-08-30 |
| M0-02 Docker Compose 基础设施 | 036cd6e | compose 服务与 healthcheck、持久化卷就位 | 2026-08-30 |
| M0-03 FastAPI skeleton | 036cd6e | pytest 3 passed | 2026-08-30 |
| M0-04 Next.js skeleton | 036cd6e | build 成功，7 路由可渲染 | 2026-08-30 |
| 环境恢复（依赖安装） | 无代码变更 | baseline 全绿 | 2026-08-31 |
| 进度台账建立 | 129f638 | - | 2026-08-31 |
| M0-05 + M0-持久化（PostgreSQL repository + Alembic） | a6bd316, merge 2fa1a8c | pytest 12 passed（含真实 PG）；migration up/down/dry-run；全部门禁绿 | 2026-08-31 |
| M0-06 CI 门禁（GitHub Actions） | 1eb3436, merge 83bf7ea | Actions run 33329866289：Web 1m10s 绿 / API 34s 绿（真实 PG service container + migration roundtrip） | 2026-08-31 |
| M0-07 密钥与隐私配置 + 运维验证 | 622246e | Settings 隐私路由 4 测试、.env.example 按 runbook §3、MinIO healthcheck、compose 全栈 healthy + 重启数据保持 | 2026-08-31 |
| M1-01 Source Registry | 68599ef, merge 24e0193 | pytest 21 passed（含真实 PG）：seed 6 来源分层正确；CRUD+verify；重复 409；非法 id 422；无 DB 503；migration 0002 up/down roundtrip；ruff+前端门禁绿 | 2026-08-31 |
| M1-02 License State Machine | 5c3abb6, merge 6740b4c | pytest 33 passed（含真实 PG）：迁移矩阵 5 测（UNKNOWN 任意/PROHIBITED 吸收/回审/封禁/改判）；准入+存储策略 4 测（UNKNOWN 不进池、ACCESS_CONTROLLED 不存正文）；API 3 测（认定入池、吸收态 409、404）；前端门禁绿 | 2026-08-31 |
| M1-03 文件上传与 hash 去重 | ccbd320, merge 945fb9c | pytest 40 passed（含真实 PG）：同内容重传同 id + deduplicated；license 守卫（UNKNOWN 403、OPEN_LICENSE 放行）；类型白名单 422、空文件 422；404/503；真实 MinIO boto3 读写 + uvicorn 全链路冒烟（201→重传 dedup true→mc cat 内容一致）；migration 0003 roundtrip | 2026-08-31 |
| M1-04 Parser adapter 框架 + 安全修复 | 58abe1a, merge ef7009f | pytest 50 passed（含真实 PG）：registry 降级/指定重跑 4 测；API 解析成功/失败持久化/换 parser 重跑/fake 注入 5 测；migration 0004 动态 head；安全审查 3 项修复（license 快照、分块上传、dedup 补绑 source）+2 测；前端门禁绿 | 2026-08-31 |
| M1-05 Layout normalize | 2be8187, merge 6d8555c | pytest 55 passed（含真实 PG）：to_latex 符号+定界符 2 测；normalize_blocks 类型归一/页码继承/公式 LaTeX/表格结构化/slide 传递 3 测；parse 端点 normalize 集成 1 测；前端门禁绿 | 2026-08-31 |
| M1-06 Chunk 与 Evidence | 4aeefaf, merge 4634205 | pytest 59 passed（含真实 PG）：chunk locator/evidence 字段（parser/hash/locator/license）2 测；重解析幂等替换 1 测；长文切分页码保留 1 测；migration 0005 roundtrip；前端门禁绿 | 2026-08-31 |
| M1-07 解析任务队列 | 5b9afbc, merge 4f92095 | pytest 64 passed（含真实 PG）：入队幂等 1 测；worker 成功产 chunk 1 测；重试 3 次耗尽转 failed（attempts/last_error 断言）1 测；重启恢复 running→pending + 换 parser 独立任务 1 测；API 2 测；migration 0006；前端门禁绿 | 2026-08-31 |
| M1-08 解析质量报告 | f10b709, merge 3ae24f8 | pytest 68 passed（含真实 PG）：报告聚合字段全断言（页数/块数/公式/表格/OCR/异常页）1 测；无 OCR/无页数缺省 1 测；端到端端点 1 测；OCR 置信度管线透传 1 测；前端门禁绿 | 2026-08-31 |
| M2-01 Question/Paper schema | 49efd33, merge 47b65a3 | pytest 80 passed（含真实 PG）：八题型参数化校验 8 测；错误 answer QuestionSpec 判别联合校验 3 测；PaperSpec 总分一致性 1 测；validate 端点端到端 1 测；前端门禁绿 | 2026-08-31 |
| M2-02 试卷 JSON 导入 | 6f1a874, merge 2c50382 | pytest 82 passed（含真实 PG）：成功导入不变性（列表/时长取整/考试流顺序/选项/交卷后 expected+explanation 逐字保留/DB 分值+sort_order）1 测；非法行逐行报错（index+loc/msg）+ 全或无不落库 1 测；前端门禁绿 | 2026-08-31 |
| M2-03 ExamSession FSM | 47e9f65, merge 1c0c955 | pytest 109 passed（含真实 PG）：迁移矩阵与声明边一致 1 测；6 合法边参数化 6 测；19 非法边全拒绝（含状态名断言）19 测；CREATED 考试 submit→409 API 接线 1 测；postgres/memory 双仓库 create_exam、get_exam 超时翻转、submit 全部接线 assert_transition；前端门禁绿 | 2026-08-31 |
| M2-04 服务端权威计时 | 9b72d19, merge 610af91 | pytest 113 passed（含真实 PG）：start/end 服务器写入 + 伪造客户端时间字段被忽略 1 测；3 次刷新/重连 end_at 不变 + 时钟推进缩短剩余 1 测；超时翻转 EXPIRED + 禁止作答 + 用时按 min(now,end_at) 结算 1 测；答案/提交伪造时间不影响结算 1 测；前端门禁绿 | 2026-08-31 |
| M2-05 答案 append-only event | c55e222, merge eed9b48 | pytest 119 passed（含真实 PG）：乱序 409、同内容幂等、同序号不同答案拒绝且原事件不变（API+事件流双断言）、拒绝后事件流原样 [1,2,3]、交卷后禁止追加 5 测；真实 PG 并发同序号 gather → 一成功一明确 ValueError（flush 撞 uq 转 409，无 500）1 测；grep 确认无 update/delete 事件路径；前端门禁绿 | 2026-08-31 |
| M2-06 自动保存与断线恢复 | 676aae1, merge 2edb513 | pytest 122 passed（含真实 PG）：刷新恢复（answers+remaining+next_sequence=3）1 测；恢复后按服务端 next_sequence 续答 200 1 测；未知考试 404 1 测；浏览器实测：答 B→刷新→exam_id 不变/答案保留/倒计时走服务端时间→续答第 2 题成功（修复前乐观序号跳号会永久 409）；ExamSessionOut 新增 next_sequence 字段；前端 localStorage 恢复 + 序号权威管理 + 过期自动结算跳审阅 | 2026-08-31 |
| M2-07 幂等提交与超时提交 | c39d142, merge c374811 | pytest 126 passed（含真实 PG）：超时结算只触发一次（memory/postgres 双仓库参数化：重复结算+时钟推进均同一报告、结算后答案永久拒绝）2 测；API 三路幂等（两次 submit + GET submission 全等）1 测；真实 PG 并发结算收敛同一 submission 1 测；ADR 19 记录不引 Redis 决策 | 2026-08-31 |
| M2-08 Objective grader | 9482684, merge 2902d4a | pytest 161 passed（含真实 PG）：golden set 33 用例参数化 100%（mcq 归一 6、多选集合等价 8、判断中英文归一 9、简答 JSON accepted+legacy 备选 7、题型别名 3）；非 objective 题型不判 1 测；rule_version+输入事件留痕 1 测；导入卷 short_answer/multiple_select 判分回归 1 测；ADR 20 | 2026-08-31 |
| M2-09 Numeric/math grader | b0cd569, merge 5259662 | pytest 189 passed（含真实 PG）：numeric golden 15（容差 5、同纲单位换算 5、跨纲判错 1、缺单位/未知单位/非数值/无法解析进复核 4）；math golden 11（字面归一 2、sympy 恒等 5、不等价 2、超范围/非法 LaTeX 进复核 2）；JSON expected 形态 1 测；三态复核不计分（correct=None 逐题留痕、score 只算已判定）1 测；前端 AnswerInput 文本输入题型 + 审阅页 answerLabel（JSON 答案可读化）；浏览器实测三态全流程 | 2026-08-31 |
| M2-10 Subjective rubric grader | 50577a8, merge 21255f2 | pytest 212 passed（含真实 PG）：judge 输出解析校验 9 测（非法 JSON/空 criteria/置信度越界/achieved 非布尔/缺 point）；双审 4 测（低置信度触发、逐点一致收敛、不一致复核）；评分点覆盖校验（缺点/幻觉点→复核）2 测；evidence gate 2 测（无效引用降不确定、有效引用留痕 evidence_ids）；objective 分流 1 测；keyword judge 端到端 2 测；API 集成 2 测（essay 结构化透出、无 judge 复核不计分）；PG 集成 1 测；安全修复（M2-09 回归）：sympify 前字符白名单防 eval 注入，5 恶意样本测试；前端 rubric 徽章 + answerLabel；浏览器实测 essay rubric 全流程 | 2026-08-31 |
| M2-11 考试报告 | c4bf858, merge 8b22356 | pytest 219 passed（含真实 PG）：报告聚合 6 测（混合卷全区块断言：score_earned/score_max/百分制、题分四分支——对=满分/objective 错=0/rubric 比例/复核 None、概念分聚合含 ratio 与 reviewed 分母语义、错题+补救任务+remediation_task_ids 下标对应、未交卷 404、全对卷满分无错题、rubric JSON 损坏降级不崩溃、复核题不给分且概念 ratio 分母不含复核）；PG 集成 report 端到端 1 测；前端 review 页新增「概念掌握」「补救任务」区块 + 每题得分徽章 + 原始分，report 失败静默降级；浏览器实测混合卷全区块渲染（原始分 7/10、排序 0/2、2/4 分徽章、keyword-v1 评分点明细） | 2026-08-31 |
| M3-01 LearningEvent 标准化 | 959fedf, merge cc60cf7 | pytest 235 passed（含真实 PG）：投影纯函数 9 测（重放确定性全等、attempt 按题计数且覆盖作答独立判分、耗时=事件间隔/首题自开始起算、概念映射+题目级难度缺省 3、correctness 三态含 rubric、未知题不虚构判定、空流、API 端点重放增长+幂等、404）；objective grader 补 mcq/true_false JSON 形态 golden 7 测（修复：mcq/tf 判分不展开 JSON expected 的形态缺口，导入管线预转换字母掩盖已久）；题目难度链路打通：QuestionSpec.difficulty(1-5) 落库（QuestionRow 新列 + migration 0008 roundtrip）→ Question domain → LearningEvent 透传，PG 集成 difficulty=5 端到端断言；真实 PG 冒烟重放 M2-11 会话 3 事件字段全对 | 2026-08-31 |
| M3-02 Concept DAG | ea2ac67, merge f66c674 | pytest 246 passed（含真实 PG）：domain 校验 6 测（先修环 Kahn、parent 环、悬空边、自引用、重复 id、空名/难度粒度）+ direct_prerequisites 快照查询；API 8 测（发布→最新读取幂等、v2 发布后 v1 不可变回溯（可版本化核心）、版本列表、环/悬空/难度越界 422、未知版本/未发布 404）；PG 集成版本化端到端 1 测 + migration 0009 roundtrip（concepts/concept_dag_versions/concept_edges 三表，定版「关系表表达图不引图数据库」）；设计 ADR：版本行存完整节点 JSON 快照（概念本体 upsert 可演进，历史回读必须见当时属性）+ edges 版本隔离；真实 PG 冒烟发布 v3/v1 回溯/环 422 全过 | 2026-08-31 |
| M3-03 StudentConceptState | f24ee62, merge b07bf03 | pytest 262 passed（含真实 PG）：domain 纯函数 10 测（答对增益单调升有界、答错拉低不越下界、难度调制正证据、重答证据减半、confidence=n/(n+K) 精确断言、forgetting_risk 随时间升随掌握降、复核事件不计证据、跨考试时间序合并与输入流顺序无关且 BKT 顺序敏感锁定、同输入同输出纯性、薄弱概念升序）；API 5 测（recompute 同事件同 now 逐字段全等幂等验收、mastery 排序+weak 首位最薄弱、active 未交卷作答计入、未知概念 404、无 DB 503、非法 now 422）；PG 集成 1 测（唯一后缀概念 ID 适配共享主库累积，重算幂等全等）；migration 0010（student_concept_states 全量 replace 重算语义）；真实 PG 冒烟：重算×2 幂等全等、mastery 0.35 vs 0、weak 含错题概念、GET 与重算一致 | 2026-08-31 |
| M3-04 Misconception candidate | ea7ce22, merge eb0fd58 | pytest 273 passed（含真实 PG）：domain 9 测（单次错误仅 candidate 低置信、同题重试只增 occurrence 不增独立证据、三独立题升 confirmed 且 confidence 单调 n/(n+2) 精确断言、不同 pattern 各自独立、跨考试证据合并与输入流顺序无关、答对/复核/空答案/无概念不产生候选、pattern 归一化合并等价作答、纯性、阈值常量）；API 端到端 1 测（单次错→candidate→三独立题→confirmed→重算幂等全等→GET 一致→404/503/非法 now 422）；PG 集成 1 测（唯一后缀概念+错误答案适配共享主库，candidate→confirmed 生命周期+幂等）；migration 0011 roundtrip（misconception_candidates 复合主键 concept_id+pattern）；真实 PG 冒烟：candidate(0.333)→confirmed(0.6)→幂等→GET 单概念→404 全过 | 2026-08-31 |
| M3-05 FSRS-like scheduler | 378c032, merge ae2ea37 | pytest 284 passed（含真实 PG）：domain 9 测（错题生成 next_review_at=last_seen+初始间隔、难度调制初始间隔 diff5→0.6d、never-wrong/复核不入队、错过已恢复→reinforce 间隔×2、提前复习增长打折 0.6 阈值、延迟复习增长加成 2.0 阈值、再错重置回初始、队列 overdue 降序同 ratio retry 优先、跨考试合并按时间序纯性）；API 端到端 1 测（错题入队+全对题不入队+重放幂等+422/503）；PG 集成 1 测（唯一后缀概念隔离共享主库，retry 入队+next_review_at+投影重放幂等）；无新表：复习队列=学习事件实时投影（ADR 29 YAGNI）；真实 PG 冒烟：retry 项 interval=1.2（难度调制正确）+next_review_at 生成+重放幂等+422 全过 | 2026-08-31 |
| M3-06 Daily planner | c7224ab, merge 41fe581 | pytest 293 passed（含真实 PG）：domain 7 测（昨日错题次日进复习+reason、薄弱概念优先于全新概念新学+reason 文案、confirmed 误解→重测任务+引用模式与置信度、未到期复习排除、跨类同题去重、配额上限、同输入同输出纯性）；API 端到端 1 测（错题进复习任务+concept_ids+重放幂等+非法 now 422+无 DB 503）；PG 集成 1 测（结构完整+三分类计数一致+跨类去重+每任务 reason+重放幂等+422；共享主库历史题占满配额，错题入选语义由干净库 SQLite 端到端覆盖）；无新表无 migration（实时投影聚合三投影+题库池，ADR 29 同款）；设计修正：新学排序 unknown 概念 weakness=2.0 恒排已知概念之后（保「薄弱优先」语义）；真实 PG 冒烟：默认 now 12 任务（mistake_retry 5 满配额且 reason 引用真实证据「错误答案『3.2』在 19 道独立题中重复出现（置信度 90%）」、review 0=队列 99 题无一到期的数据状态）、now=2030 确定性重算 review 满 10 证明到期语义、422 全过 | 2026-08-31 |
| M3-07 选题策略 | 39e22ed, merge fea6695 | pytest 301 passed（含真实 PG）：domain 6 测（答错探针题进 retry+reason 引用「错误」、弱概念未答题入选且易题先于难题——难度影响、强概念只选难题 difficulty>=3 且易题不入选——难度反向影响、与历史无关的新概念题不选、分组有序+跨类去重+reason 非空、同输入同输出纯性）；API 端到端 1 测（错题进 retry+同概念新题进 weak+固定锚点重放幂等+非法 now 422+无 DB 503）；PG 集成 1 测（结构完整+三分类计数一致+分组有序+去重+每项 reason+重放幂等+422；共享主库历史题占满配额，入选语义由干净库 SQLite 端到端覆盖）；无新表无 migration（实时投影，ADR 29/30 同款）；真实 PG 冒烟：8 项选题（retry 4 满配额引用真实历史错题「上次作答判定为错误，计划间隔 1.0 天」、weak 4 真实薄弱概念、advanced 0=共享库无已掌握概念难题的数据状态）、now=2030 确定性重算、422 全过 | 2026-08-31 |
| M4-01 LiveKit server/token | 9fee76f, merge 72443f5 | pytest 311 passed（含真实 PG 5433）：domain 10 测（exp-nbf=TTL 精确断言——过期可测、student grants 边界全枚举四项授予+管理类全空——权限边界可测、过期 token 拒绝（超 verify leeway 60s）、错 secret 签名拒绝、垃圾 token 拒绝、未知角色拒签、端点签发→domain 验证往返+identity 缺省生成、422×5（room 格式/ttl 上下界/未知角色）、无配置 503、无 exp 手工伪造 token 被拒——过期语义不可绕过）；infra：compose livekit 服务（livekit.yaml 显式配置+healthcheck / 端点）+ postgres 主机端口 5432→5433（主机端口被其他项目容器占用冲突，容器内网不变）；requirements 加 livekit-api；真实容器冒烟：签发验证→RoomService create/list room→rtc.Room.connect 客户端真实加入 smoke-room→干净断开全过；浏览器加入的服务端等价路径已验证（token+RTC server+grants），浏览器端联调在 M4-03 前端任务完成 | 2026-08-31 |
| M4-02 ASR/TTS adapter | 56764a4, merge 8c981a8 | pytest 329 passed（含真实 PG 5433）：domain 9 测（三模式路由矩阵 local→双本地/cloud→双云端+未配置降级 fallback=True/hybrid→ASR 本地+TTS 云端——语音不出本机仅文本出站、显式 provider 覆盖 VOICE_MODE、显式指定本地不算降级、非法模式 ValueError、fake-asr 确定性同输入同输出+[fake] 显式替身标记不冒充真实 ASR、tone-tts 合成合法 WAV（8kHz/mono 解析头）且时长∝文本长度、_sine_wav 确定性字节、cloud-asr MockTransport 解析 OpenAI 兼容响应+Bearer 头、cloud-tts 失败抛 ProviderUnavailable）；API 8 测（GET /providers 三模式切换视图+privacy 布尔透出、POST /transcribe transcript 恒落库+默认 audio_stored=false 显式丢弃留痕、PRIVACY_STORE_AUDIO=true→SHA-256 内容寻址对象存储 key=voice/{digest[:2]}/{digest} 可回读、无 DB 503、空音频 422、POST /synthesize 返回 audio/wav+X-Voice-Provider/X-Voice-Fallback 头、hybrid 云端未配置 fallback=1 透出、GET /transcripts 回查含 id）；PG 集成 1 测（真实 PG 端到端转写落库+回查）；新增 voice_transcripts 表（migration 0012）+ 追加式 repository；requirements 加 httpx；真实服务冒烟（uvicorn 8019+PG）：providers hybrid 视图（asr=fake 不降级/tts=fallback=1 诚实透出）→synthesize 合成 15404B 真实 WAV（RIFF 头+fallback 头）→ transcribe multipart 上传该 WAV 落 PG（id=2）→transcripts 回查命中 | 2026-08-31 |
| M4-03 VoiceSession FSM | 47fc4a5, merge d24a6ca | pytest 350 passed（含真实 PG 5433）：domain 10 测（8 状态全迁移矩阵——happy path 可达全部状态、下题循环 NEXT_QUESTION→READING_QUESTION、播报期 propose 一律拒绝=打断不提交半成品、committed 后 propose=覆盖提交（「我改成 C」）、澄清环 WAITING→含糊→CLARIFYING 自环→明确→committed、repeat/slow_down 播报控制自环不破坏状态、skip→NEXT_QUESTION、end 从任意非终态直达 REPORT_READY、终态拒绝全部事件、未知状态/事件显式拒绝、全矩阵 (状态×事件) 确定性幂等）；API 9 测（POST /sessions 仅 ACTIVE 考试 409/404 边界、生命周期端到端 SESSION_READY→WAITING→committed 且 exam answers 落库、覆盖提交追加事件 next_sequence≥3、播报期 propose 409 且半成品绝不落库、ambiguous→CLARIFYING+追问文案、skip→report_ready 透出题数、未知命令 422、expected_revision 并发冲突 409、无 DB 503、响应不含 correct/explanation=考试模式不泄露答案）；PG 集成 1 测（真实 PG 全生命周期+覆盖+打断拒绝）；新增 voice_sessions 表（migration 0013）+ revision 乐观并发 repository；真实服务冒烟（uvicorn 8020+PG）：读题流→打断 409→澄清→提交→改成 C 覆盖（revision 7）→end 终态→exam answers={functions-1: C} 核验全过 | 2026-09-01 |
| M4-04 Intent parser | 68b5469, merge 887921e | pytest 389 passed（含真实 PG 5433）：domain 18 测（G 提示词全示例槽位抽取——选 B/答案是 D/B 选项/就 A 吧→letter 大写归一、我选第二个/第一个/第十个→中文数字序号、我改成 C/改选 C/换成第四个→change；命令集 repeat_question/repeat_options（重复选项）/slow_down/跳过/下一题/end（结束/交卷/做完了）；pause/resume 解析成功但 FSM 映射 None（M4-06 接入）；含糊（我选那个/选这个）→ambiguous 走澄清、改成无槽位→ambiguous、今天天气不错→unknown 且不误标 ambiguous——解析失败≠澄清；ordinal_to_letter 1-based A 起超界 None；同输入恒同输出确定性）；API 10 测（POST /sessions/{id}/intents 一体化应用——选 B 提交落库、我选第二个结合选项数映射 B、我改成 C 覆盖 next_sequence≥3、第五个超选项数→CLARIFYING 不猜答案不落库、我选那个→CLARIFYING、跳过→NEXT_QUESTION、结束→REPORT_READY、unknown/pause fsm_applied=false 且状态与 revision 均不变、404/503）；PG 集成 1 测（真实 PG：选 B 提交→我改成 C 覆盖→answers={q: C}+next_sequence≥3→unknown 不扰动）；真实服务冒烟（uvicorn 8021+PG）：G 示例全链路（我选那个→CLARIFYING、选 B→COMMITTED、我改成 C 覆盖、unknown 不扰动、pause 无 FSM、跳过→NEXT_QUESTION、结束→REPORT_READY、exam answers={functions-1: C}） | 2026-09-01 |
| M4-05 Answer normalizer | e7cea22, merge fee15a8 | pytest 406 passed（含真实 PG 5433）：domain 10 测（mcq 字母大写归一+选项存在性校验「选 b」→B、序号映射与超界拒绝（reason 含选项数）、不存在的选项字母拒绝且 reason 列出可选项、无槽位拒绝、true_false 对/正确/错/错误归一 T/F 且与 grading._normalize_tf 同语义、short_answer 去空白、essay 拒绝语音作答（主观题书面作答）、normalize_type 与判分器同源、同输入恒同输出）；API 6 测（POST /answers 04 文档契约——「选 b」规范化 B 落库、同 event_id 重放幂等返回且 next_sequence 不变=只落一次、客户端伪造 normalized_answer=X 服务端以 transcript 重解析为准=B、无效选项澄清不落库+CLARIFYING、澄清后新 event_id 恢复提交回 COMMITTED、缺 event_id 422/未知会话 404/无 DB 503）；PG 集成 1 测（真实 PG：规范化提交+伪造不被信任+幂等重放 next_sequence==2+无效澄清）；新增 voice_answer_events 表（migration 0014）+ event_id 主键幂等 repository（并发重放捕获回读，accepted=false 留澄清审计不含答案）；真实服务冒烟（uvicorn 8022+PG）：「选 b」规范化 B（伪造 Z 被拒）→幂等重放→「我选第九个」澄清（reason 透出选项数）→「改成第二个」恢复提交→exam answers={functions-1: B}+next_sequence=3（覆盖事件语义一致）；安全加固 383d7d3（merge 3634d24）：event_id 幂等键按会话域隔离——重放分支校验 session 归属、跨会话复用一律 409（repository 预检+并发兜底双保险），防跨会话读取答案事件（含语音转写）与响应投毒，新增 2 测（跨会话 409 状态不扰动+同会话仍幂等、repo 直调跨会话 ValueError），PG 集成测试 event_id 改为每次运行唯一 | 2026-09-01 |
| M4-06 Barge-in 与播报控制 | e25c097, merge 1f564a8 | pytest 416 passed（含真实 PG 5433）：domain 4 测（pause/resume 任意非终态自环（状态不变=TTS 暂停是客户端行为，revision 留审计痕迹）；barge_in 播报期→WAITING_ANSWER 停止播报进倾听+当前题保留、倾听期自环；初始/已提交确认/下题环节/终态打断拒绝=语义不明绝不乱迁移；终态拒绝 pause/resume/barge_in；全矩阵确定性）；API 3 测（读题播报期打断→WAITING_ANSWER 且 question_index 不变→提交落对题；pause/resume 命令状态不变 revision+1；SESSION_READY 打断 409）；intents 接入 2 测更新（「暂停」「继续」映射同名命令 fsm_applied=true 自环；unknown 仍不应用 FSM）；PG 集成 1 测（真实 PG：打断→pause/resume 自环→提交落对题→next_sequence==2）；真实服务冒烟（uvicorn 8023+PG）：播报期提交 409→打断进倾听（当前题保留）→pause/resume 自环（rev 3→4）→提交 B→intents「暂停」committed 自环→覆盖 C（next_seq=3）→end 终态，8/8 PASS） | 2026-09-01 |
| M4-07 断线恢复 | 542417c, merge e0ed826 | pytest 423 passed（含真实 PG 5433）：API 6 测（GET /voice/sessions?exam_id= 凭 exam_id 找回会话列表含状态、resume 返回服务端状态+当前题公开字段（id/type/stem/options）+committed_answer=exam 权威值且不含 answer/explanation（考试模式不泄露）、播报期断线恢复→当前题供重播→提交 409→barge_in 进倾听→提交成功无缝续答、只读幂等两次恢复恒同输出 revision 不变、断线前 B 恢复后改口 C 覆盖、终态 409/未知 404/无 DB 503）；PG 集成 1 测（真实 PG：exam_id 找回→resume 状态+题+committed=B→二次恢复恒同→改口 C 覆盖 next_sequence==3）；真实服务冒烟（uvicorn 8024+PG）5/5 PASS：提交 B→断线重连（新 HTTP 连接）→凭 exam_id 找回→resume 幂等恢复 committed=B→改口 C 覆盖（seq=3）→终态 409 | 2026-09-01 |
| M4-08 Voice report | 2107786, merge 13666c0 | pytest 433 passed（含真实 PG 5433）：domain 5 测（build_voice_report 只投影不判定——分数/错题/补救全部来自 M2-11 build_report 判分结果；spoken_text 第一遍播报=短结论+总分+错题数（60 分/答对 3/2 道错题，长度<120 不展开逐题讲解）、written_report_url 指向书面报告；错题摘要字段完整（题号/长题干截断 ends …/你的答案「未作答」兜底/正确答案/概念列表/错因）；全对场景恭喜+双摘要为空；补救建议聚合到概念级（同概念 2 道错题→1 条聚合、actions 去重、question_ids 收齐错题）；同 (报告, exam_id) 恒同输出确定性）；API 5 测（终态+已提交 200 全字段+书面报告可访问且 spoken_text 总分与书面 score 一致、幂等两次恒同、非终态 409、REPORT_READY 未提交判分 409、404/无 DB 503）；真实服务冒烟（uvicorn 8000+PG)9 项 PASS：终态会话报告 200（spoken_text=33 分/2 道错题+错题摘要含「未作答」与概念/补救聚合 actions=[review_concept,variant_practice]）→书面报告分数一致→幂等恒同→ | 2026-09-01 |
| M4-09 Latency tracing | 6645e85, merge 01f1155 | pytest 445 passed（含真实 PG 5433）：domain 5 测（TRACE_STAGES=验收原文 7 阶段 vad/asr/intent/fsm/llm/tts/first_audio；nearest-rank 分位已知样本精确断言 p50=30/p95=50；空阶段 count=0 零缺省不虚报；单样本 p50=p95=max；确定性恒同输出）；API 7 测（POST /voice/trace 客户端上报 source=client→summary 可见、服务端自动埋点全链路 asr(t)/tts(s)/intent(i)/fsm(c) 四环节后 summary 可见、stage 白名单 422、duration 0/超上限 422、上报不扰动 session 业务状态、聚合只读幂等两次恒同、无 DB 503）；真实服务冒烟（uvicorn 8000+PG）7/7 PASS：client 上报 vad/llm/first_audio 201→transcribe 记 asr→intents 记 intent+fsm→synthesize 记 tts→summary 7 阶段全有数据（fsm p95=15ms 等）→幂等恒同→白名单/边界 422 | 2026-09-01 |
| M5-01 Search provider 抽象 | 52a625a, merge 5e4106d | pytest 455 passed（含真实 PG 5433）：domain 3 测（registry=local-corpus+cloud-web 可插拔顺序恒定、cloud-web 未配置 enabled=False 且 unavailable_reason 非空不虚报可用、registry 配置面确定性投影恒同）；API 7 测（GET /search/providers local enabled/cloud disabled 带原因；本地检索命中：上传语料+parse→查询「正弦定理」result_count>=1、snippet 含词、provider=local-corpus、skipped=cloud-web 未配置原因、记录 query_id 落盘可回查全字段一致；未知搜索源进 skipped 记「未知搜索源」记录仍落盘；limit 截断<=limit；limit 0/51 与空白查询 422；记录 404；无 DB 503）；真实服务冒烟（uvicorn 8000+PG）8 项 PASS：providers 视图 200（local enabled + cloud-web 未配置原因可见）→上传 JSON 语料+parse 200→查询「正弦定理」命中 result_count=1、snippet 含词、provider=local-corpus、skipped cloud-web 带原因→记录 GET /search/queries/1 全字段一致→未知源 skipped「未知搜索源」→空白查询 422→记录 404 | 下一步 M5-02 | 2026-09-01 |
| M5-02 Query planner | fb90aaa, merge d1c93c3 | pytest 469 passed（含真实 PG 5433）：domain 9 测（6 槽位识别全命中——2024年清华大学高等数学公开课多项选择题→year/school/course/question_type/publicity 全识别且 subject=None 课程优先不误标、学科+题型部分识别、无槽位全 None 不虚报、学校正则+年份、年份「年」字摘除后再匹配学校、确定性恒同；计划逐源生成 2 源 2 条不可用源带 unavailable_reason、查询词=槽位固定顺序拼接「高等数学 多项选择题 公开课 清华大学 2024」、全空回退原词、确定性）；API 5 测（POST /search/plan 槽位+多源计划 200、指定未知源 422 预览接口直接拒绝、空白 422、无 DB 503、计划闭环——上传语料→plan 取 enabled 计划词→queries 执行命中同 snippet）；真实服务冒烟（uvicorn 8000+PG）9 项 PASS：全槽位 plan 200（slots 全识别+计划查询词=槽位拼接）、部分槽位、无槽位回退、上传语料→plan→执行计划词命中（拉格朗日中值定理冒烟）、未知源 422、空白 422 | 下一步 M5-03 | 2026-09-01 |
| M5-03 SSRF/robots/限流 gate | 0df8c71, merge e8c4b5c | pytest 484 passed（含真实 PG 5433）：domain 12 测（公网 https 放行；file/ftp/javascript/data/mailto 危险协议全拒；环回/10/8/192.168/16/172.16-31/169.254/0.0.0.0 私网 v4 与 ::1/fc00::/7/fe80::/10 保留 v6 全拒（字面 IP 用恒等 resolver 模拟真实 getaddrinfo 行为）；解析失败即拒绝不虚报；robots Disallow 前缀匹配/空规则=全允许/仅 * 组生效/注释与大小写不敏感；固定窗口限流 max=2 第三次拒绝、窗口滚动重置、异键独立）；API 3 测（200/403+原因可见、连发 31 次第 31 次 429、无 DB create_app(None) 照常工作）；真实服务冒烟 7 项 PASS：公网 200→file/javascript 403→环回与 10.x 403→robots disallow 403 带原因→health 正常→连发 32 次尾部 429（前序步骤已耗配额故 29 次即触发，限流语义正确） | 下一步 M5-04 | 2026-09-01 |
| M5-04 Result dedup/rank | 3ebf4f4, merge 79435cc | pytest 497 passed（含真实 PG 5433，基线 484→497 +13）：域层 10 测（四层乱序输入按 official>oer>platform>community 输出且 rank_reason 逐条含层级标注；同层保持输入顺序稳定排序；同 URL 重复保留高层级条目且理由含去重说明、同层保留先出现；URL 规范化归并（小写 scheme/host、去 fragment、去末尾斜杠保留 query、内部路径归一同键）；无标注/未知标注一律 community 兜底且理由明示未标注（不猜测 URL 隐含权威度，ADR 44）；空 URL 不参与去重逐条保留；混合输入 rank_reason 恒非空；同输入两次排序结果恒同）；API 3 测（/queries 结果带 authority=platform + rank_reason；limit=1 排序后截断 2→1；回查记录仍带理由——审计面）；真实服务冒烟 6 项 PASS（seed 2 docs → local 命中 2 条带 platform 标注与理由、limit=1 截断、回查带理由、全源查询 cloud-web skipped 原因可见） | 下一步 M5-05 | 2026-09-01 |
| M5-05 Course importer | be11c3d, merge 589d49c | pytest 514 passed（含真实 PG 5433，基线 497→514 +17）：域层 11 测（门禁全拒 4 种 NOT_ADMISSIBLE 状态+原因可见、非法 license_state 拒绝——门禁只认记录快照不接受声明；PUBLIC_ACCESS→FULL/OPEN_LICENSE→ATTRIBUTION_REQUIRED/RESTRICTED_NON_COMMERCIAL→NON_COMMERCIAL_ONLY 三种准入快照正确；概念提取两种确定性模式（「X 的定义/性质/运算/公式/定理」+「名词解释：X」）、去重保序、上限 50 截断、无命中空列表不虚报；草稿 note 有/无概念两态）；API 6 测（闭环 approve、reject+队列过滤、UNKNOWN 403 带原因（默认上传即 UNKNOWN 门禁默认拒绝）、资源 404、草稿 404、无 DB 503）；真实服务冒烟 6 项 PASS（source 认定 OPEN_LICENSE→upload 继承→parse→草稿 201 概念提取【拉格朗日中值定理】+admission 快照→队列可查→approve 终态→UNKNOWN 403 原因可见） | 下一步 M5-06 | 2026-09-01 |
| M5-06 Paper extractor | 4bde9a2, merge baa3dc0 | pytest 525 passed（含真实 PG 5433，基线 514→525 +11）：域层 6 测（完整试卷字段断言——题号/题型/分值/页码/选项；段标题判定规则（中文序号长行 OK、短行 OK、题号行与长题干预线拒绝）；无关键词 None 不虚报题型；无题空列表+note 明示「未识别出题目」；unknown 题型+None 分值不虚报；同输入两次抽取恒同）；API 5 测（201 闭环——页码/题型/分值经 API 透传+approve 终态+409；资源 404；未解析 409 带 parse_status 原因；草稿 404；无 DB 503）；真实服务冒烟 7 项 PASS（直插 PG 资源+带页码 chunks → HTTP 抽取 201 三题——mcq 3.0 页1、fill_blank 4.0 页2、fill_blank 5.0 页2 题干覆盖；approve 200→409；资源 404；pending 队列可见）| 下一步 M5-07 | 2026-09-01 |
| M5-07 Course generation workflow | 711e296, merge 5ea07b3 | pytest 535 passed（含真实 PG 5433，基线 525→535 +10）：域层 4 测（概念匹配 canonical+alias 子串保序、先修传递闭包 set 断言、八阶段全链路结构断言——拓扑序 [极限,导数,积分]/章节号 1..3/资源挂接/模板习题 kind=template/补救映射 review_chapters=[[],[1],[2]]、无匹配 NoCompetencyMatch 拒绝空课程、同输入两次生成恒同）；API 6 测（201 生成闭环——plan 全结构断言+资源按 resource_id 去重挂接+note 明示无资源概念+approve 终态+409、DAG 未发布 409、无匹配 422 拒绝空课程、空白 goal 422、草稿 404+MISSING 404、无 DB 503）；真实服务冒烟 9 项 PASS（publish DAG v76 → HTTP 生成 201 三章——拓扑 [极限,导数,积分]、资源检索命中 res_m507_deriv/res_m507_int 及历史语料按资源去重挂接、模板习题、补救 [2]、queue/detail/approve 200→409 终态、404、无匹配 422） | 下一步 M5-08 | 2026-09-01 |
| M6-06 Backup/restore drill | eb7df06, merge b8f4e74 | pytest 609 passed（含真实 PG 5433，基线 606→609 +3，另 MinIO 门控测试带 AIOS_S3_TEST_ENDPOINT 时 +1）：域层/编排 4 测（SQLite 全链路 roundtrip——备份含 DB+对象+配置三件套、manifest 表计数与文件 hash 完整、擦空库恢复后考试/报告逐字全等+配置逐字节一致；篡改 database.json 恢复拒绝 fail-closed 且目标库逐表行数不被触碰；MinIO 真实对象存储独立 bucket roundtrip 2 对象 hash 一致；PG drill 独立库重建恢复——主库 4769 行备份→drill 库 DROP WITH (FORCE) 重建+脏数据 seed→restore 全量替换→考试/报告全等（排除 remaining_seconds/server_remaining_seconds 两个墙钟动态字段））；CLI（python -m app.ops.cli backup/restore，--db-url/--out/--s3-endpoint/bucket/access-key/secret-key/--config，env 回退 DATABASE_URL/S3_*）；真实服务冒烟 PASS：CLI 备份主库（aios-backup-v1 tables: 26 files: 4）→ psql 建 aios_smoke_drill → uvicorn 8027 起一次建表 seed → CLI restore（restore ok: inserted 4769 rows）→ 重启 uvicorn 恢复库后 GET exam/submission/report/papers 全 200，submission score=67 与备份快照逐字一致 | 下一步 M6-07 | 2026-09-01 |
| M6-07 Load and reliability | 1526b3e, merge 8c812ef | pytest 613 passed（含真实 PG 5433，基线 610→613 +3）：域层 2 测（故障注入评分中断→500→事务回滚无半成品 GET submission 404→重试 200 恰好一份→重复 submit+GET 幂等恒同；真实 PG 换引擎模拟进程重启 submission 持久化+重试提交幂等收敛同一份）+1 压测（uvicorn.Server 独立线程真实 TCP+ASGI+PG 全栈：混合只读端点 4 端点×30 轮×4 份=480 样本 nearest-rank p95 断言 500ms 预算——首跑 p95=651ms 超预算→分端点归因定位 /papers 逐卷 N+1（每请求 352 次串行往返，并发线性放大：repo 16 并发 1889ms vs 串行 242ms）→修复为单条 IN 批量查询+内存分组（行为不变：批量与单卷构造逐字段一致断言）→p95=261ms 达预算余量近 2 倍）；真实服务冒烟 5 项 PASS（359 卷在列字段完整/开考 201 3 题/answers/submit/report 全 200） | 下一步 M7-01 | 2026-09-02 |
| M7-01 Production Compose profile | 4009544, merge 3c8bb19 | pytest 617 passed（含真实 PG 5433，基线 613→617 +4）：compose 渲染 4 测（--profile local 全栈 6 服务+VOICE_MODE=local+api/web healthcheck；无 profile 最小栈 5 服务不含 livekit；hybrid/cloud+显式 AIOS_VOICE_MODE 注入对应值；hybrid 未设变量如实回退 local 不虚报）+1 门控真启动冒烟（AIOS_COMPOSE_SMOKE=1：up -d --build 一条命令全栈 6 服务 healthy + API /health+/papers+voice providers voice_mode=local+Web 首页 200 共 5 项 PASS）；冒烟暴露并修复 M0 遗留部署缺陷 2 处（api 镜像缺 alembic 目录致启动迁移崩溃 exit 3——M0-05 引入迁移时未同步 Dockerfile；Next standalone server.js 绑定容器 HOSTNAME 默认=容器 ID 致 healthcheck 127.0.0.1 拒连——compose 显式 HOSTNAME=0.0.0.0）；README 新增生产本地版一节（一条命令+profile 切换+AIOS_VOICE_MODE 说明）；web 宿主端口 AIOS_WEB_PORT 可插值（默认 3000） | 下一步 M7-02 | 2026-09-02 |
| M7-02 Onboarding guide | ad9151b, merge 95413f7 | pytest 620 passed（含真实 PG 5433，基线 617→620 +3）：walkthrough 端到端 1 测（TestClient(SQLite) 复刻 docs/ONBOARDING.md 全路径 5 步——health+voice providers 视图/课程导入治理路径 5 请求（concepts=[极限,导数,积分]）/试卷导入/考试 6.0 分 1 错题/今日任务三分类键，总耗时<600s 预算断言）+ 文档一致性 1 测（docs/ONBOARDING.md 提取端点集合 ⊆ WALKTHROUGH_ENDPOINTS 声明模板集合，且 walkthrough 全部实际请求逐个被声明覆盖——双向守卫防文档漂移与声明虚设）+ 冒烟修复缺陷回归 1 测（POST /sources 同 name 不同 id 曾 500（IntegrityError 冒泡），修复后 409 detail 含 name）| 下一步 M7-03 | 2026-09-02 |
| M7-03 Privacy disclosure | e9e51ce, merge 7a489a2 | pytest 624 passed（含真实 PG 5433，基线 620→624 +4）：配置项名双向守卫 1 测（文档 inline-code 提取配置项 ⊆ Settings 字段大写∪compose 变量——无虚设开关；17 个隐私相关 Settings 字段 ⊆ 文档披露——无遗漏，含 PRIVACY_SEND_CONTEXT_TO_CLOUD 上下文出站总闸）+ 默认值联动 1 测（Settings(_env_file=None) 默认 voice_mode=local/search_mode=local/model_route=hybrid/privacy_store_audio=False/privacy_send_context_to_cloud=True/fetch=30/rubric=keyword 与文档默认短语逐条锁定）+ 证据模块存在性 1 测（引用的 tests/test_*.py 全部真实存在——防虚引用）+ 端到端自核实 1 测（SQLite 全链路：voice providers 视图 voice_mode=local+privacy 布尔、transcribe 默认 audio_stored=false、transcripts 回查、search cloud-web enabled=false 带原因）| 下一步 M7-04 | 2026-09-02 |
| M7-04 License report | 953bc70, merge 7fe1c06 | pytest 633 passed（含真实 PG 5433，基线 624→633 +9）：域层 9 测（requirements 解析剥注释/-r 行、连字符↔下划线归一；license_of 真实 fastapi 可读+未安装包 (None,None) 诚实；真实 requirements 13 包版本全可读+结构完整（pydantic 等 4 包元数据无 License 字段如实 UNKNOWN）；tmp web 目录构造 installed+MIT 与 no-meta UNKNOWN 双态诚实；web 目录缺失 unavailable；模型槽位 Settings(_env_file=None) 未配置如实 not_configured/rubric=keyword；build_license_report 四区段结构；端点无 DB 503）；e2e 1 测（SQLite 全链路 source→upload→import-draft→GET report 四区段断言——src OPEN_LICENSE/res 授权快照/draft ATTRIBUTION_REQUIRED admission）；真实服务冒烟 PASS（uvicorn 8031+PG：HTTP report 200 四区段——api 13 包 9/13 许可可读 4 包如实 UNKNOWN、web 17 包 ok、models 7 槽位、content_sources 16/derived resources 12/drafts 3 真实数据；CLI license-report --db-url 同构输出） | 下一步 M7-05 | 2026-09-02 |
| M7-05 Release checklist | 2a3825e, merge 475a9ab | pytest 645 passed（含真实 PG 5433+MinIO，基线 633→645 +12）：守卫 3 测（验收九字面映射真实检查项无漏项无虚设、本地命令与 CI 同构断言 ruff/eslint/tsc/next build/pytest/alembic/backup+cwd 存在+db-url 透传、live 三项存在）；编排 3 测（假 execute 全 pass+live TestClient 全过、单项 fail 诚实透出+live 缺 client fail 不虚报+summarize FAILED 列名、空清单 ALL GREEN）；migration 1 测（alembic 可注入 callable、current≠head 如实 fail）；live 3 测（voice providers+synthesize 真音频头、license report 四区段、缺区段如实 fail、e2e=walkthrough 真实执行）；CLI 1 测（子命令三参数注册）；真跑冒烟 ALL GREEN 10/10 EXIT=0（uvicorn 8032+PG：ruff/eslint/tsc/next build/pytest 644 passed 2 skipped/alembic current==head==0021_eval_runs/backup 26 tables/voice local 音频 17324B/license 四区段 19 来源/E2E walkthrough 12819ms 5 步）；真跑暴露并修复 3 缺陷（migration 子进程缺 DATABASE_URL、DATABASE_URL 混注入 api-test 污染 25 个无 DB 测试预期→env 按用途分离、alembic 裸名无 shell 进程找不到→sys.executable -m alembic） | 下一步 M7-06 | 2026-09-02 |
| M7-06 Versioning and rollback | 0c607fa, merge 339ed14 | pytest 654 passed（含真实 PG 5433，基线 645→654 +9）：三真相源同步守卫（VERSION==web package.json==CHANGELOG 顶部条目）+ 非法格式拒绝（v1.x raise）+ /version 端点 200 四字段 + 诚实降级（git/alembic 缺席 not_available）+ db-rollback 三测（dry-run 断言绝不执行子进程、--yes 捕获精确 argv downgrade -1 + 回滚后状态回读「0021_eval_runs -> 0020_prev」、steps=0/current=None 拒绝退出码 2 fail-closed）+ compose AIOS_IMAGE_TAG 渲染（无 tag→aios/api:local、v0.1.0 插值→aios/api:v0.1.0，docker compose config）+ README runbook 同源守卫（db-rollback --yes/AIOS_IMAGE_TAG/up -d --no-build/backup 关键命令在文档）；真实服务冒烟（uvicorn+PG：GET /api/v1/version 200 {"version":"0.1.0","git_commit":"...","alembic_current":"not_available","alembic_head":"not_available"}——端点不查 alembic 不引入 DB 依赖，真实状态经 CLI；cli version 三真相源+alembic current=0021_eval_runs==head；cli db-rollback 无 DB fail-closed exit 2、带 DATABASE_URL dry-run 打印计划不执行、--json 正常）；release-check 终验两轮——第一轮 9/10 抓到真实缺陷（调用方 shell 的 DATABASE_URL 经 os.environ 继承进 api-test pytest 子进程，污染「无 DB」测试预期 503→实得 201 误报 24 失败），修复 env None=删除语义（CommandCheck.env→dict[str,str|None]，_execute_command 与 check_migration_current 过滤 None 键，test_env 显式 DATABASE_URL=None——调用方环境污染被剥离而非继承），复跑同污染姿势 ALL GREEN 10/10 EXIT=0（api-test 654 passed 2 skipped），+1 env 隔离回归测试基线 654→655，fix 407c5c7 | 下一步：无——M7 6/6 收官，M0-M7 全部交付 | 2026-09-02 |
| M8-00 发布真实性修复 | 8ccb47b..8daecca, merge c22342c | 本轮只修真实性不开发新功能——CI 隔离（job 级 DATABASE_URL 只留 migration 步骤，pytest 步骤显式屏蔽，26 个无 DB 503 断言不再被翻成 DB 路径）；API 镜像版本打包（Dockerfile COPY VERSION → /app；version.py 向上探测布局，容器 /app 与源码仓库双兼容，缺失 RuntimeError 不再 IndexError；alembic_dir 双布局）；对象存储真实持久（compose api 注入 S3_* 连 minio + depends_on healthy；MinioObjectStore 幂等建 bucket；MemoryObjectStore 静默回退消除）；CI 新增真实 Docker 门禁 job（compose up -d --build + smoke：6 服务 healthy + /health /version(0.1.0) /papers Web / + 上传→重启→读回；config 渲染不算可运行证明）；冒烟脚本可移植（AIOS_WEB_PORT 感知/cygpath/POST parse）；pytest 654→657 +3 测；本地 Docker 冒烟 ALL PASSED + api 日志零 traceback；远端 CI run 33584180293 三 job 全绿 | 下一步：M8 待定（按需） | 2026-09-02 |
| M9-01 多用户与认证基座 | 03e7db4, merge 9dc7575 + fbbe170 | 本地全量 pytest 673 passed 2 skipped（+16 auth：status 两态如实、门禁两态、伪造/过期 token 401、register/login/me 闭环、防枚举同文案、幽灵用户 401、输入边界、bcrypt 盐与损坏哈希）；迁移 0022 真实 PG roundtrip；Docker 冒烟认证全链路 PASSED；CI flaky 根因修复（ParseWorker 仅池化后端启动，StaticPool 事务交错是 SQLite 替身架构不匹配）；远端 CI run 33587138302 三 job 全绿 | 下一步：M9-02 数据归属拆分（可选） | 2026-09-02 |
| M10-01 LLM 接入 | fa11f97, merge 1734f4e | 本地全量 pytest 683 passed 2 skipped（+10 fake-transport LLM 测：协议/失败映射/围栏/编造 evidence/装配两态/端到端 fail-closed）；OpenAI 兼容 gateway + rubric LLM judge（默认关闭，fail-closed 进复核，服务端覆写留痕）；infra/smoke_llm.sh 真实端点冒烟（无 key 明确失败不虚报，key 由用户提供后执行）；远端 CI run 33588403700 三 job 全绿 | 下一步：M9-02 数据归属拆分（可选） | 2026-09-02 |
| M9-02 数据归属拆分 | c253483, merge 7da4736 | 本地全量 pytest 690 passed 2 skipped（+7 隔离测试：资源/考试/语音跨用户 404、dedup 不跨用户、auth off 零破坏、归属门全端点、student 聚合收缩）；alembic 0023 双方言（PG 内省式摘除旧约束建复合唯一，SQLite 跳过约束 ALTER）；迁移真实 PG up/down/up ✓；Docker 冒烟 auth+归属强制下 ALL PASSED；远端 CI run 33592745666 三 job 全绿 | 下一步：云语音/搜索 provider key 接入（可选） | 2026-09-02 |
| M9-03 Web 登录/注册 UI | 9ece2c6, merge 5297d6a | typecheck/lint/build 全绿；Docker 冒烟 ALL PASSED（/login 200 + SSR 表单验证）；auth 三态徽章 + 401 引导登录 + auth_enabled=false 如实「本地模式」；远端 CI run 33595956195 三 job 全绿 | 下一步：按需演进 | 2026-09-02 |
| M9-04 管理员授权/治理审计/泄漏修复 | fb26cc4, merge 5715f53 | 本地全量 pytest 699 passed 2 skipped（+9：治理 403/admin 可用/搜索跨用户 404/auth off 回归/审计内容与权限/CLI promote-demote-list 真跑/CORS 渲染/AUTH_SECRET fail-closed）；0024 双方言迁移（role+search owner+audit_log）真实 PG roundtrip ✓；治理链路真跑（cli promote→审计→admin 读 200→demote）；Docker 冒烟 ALL PASSED 含 CORS preflight；api 日志零 traceback | 下一步：按需演进（云 provider key / LLM 冒烟待 key） | 2026-09-02 |
| M9-05 私有语料/草稿归属/审计事务 | 0a85e04, merge 22301b9 | 本地全量 pytest 706 passed 2 skipped（+7 Alice/Bob 回归：私有 marker 不泄漏/公共可见/admin 搜索不越界/草稿归属/MISSING+重复审核无成功审计/审计失败回滚/auth off 兼容）；0025 迁移真实 PG roundtrip current==head；compose 绑定 127.0.0.1 实测；日志零 traceback | 下一步：按需演进 | 2026-09-02 |
| M9-06 CI 稳定性/部署暴露面收尾 | 011fc6b(+c3b54f1,7480fb2), merge 851f545 | 本地全量 pytest 712 passed 2 skipped（+13：暴露四路径/LiveKit 绑定断言/M9-05 回归补强）；PR #1 run 33659621796 绿 → main run 33660027186 绿；Docker：全端口 loopback 实测 + 公开绑定弱配置拒启实证 + 零 traceback；上轮遗留 flaky（2099 字符串断言撞微秒）已语义化修复并对症远端红 run | 下一步：按需演进 | 2026-09-03 |
| M9-07 部署拓扑/局域网可用性/回归修复 | 6f94612+065d5ce, merge 5955d0a | 本地全量 pytest 717 passed 2 skipped（+5：拓扑/LiveKit 凭据/Web arg 渲染门 + CORS 校验 + verify 审计回归）；PR #2 run 33704114630 绿 → main run 33704369399 绿；Docker 实测：数据面固定 loopback + 公开强配置真实启动（health/Web/preflight）通过 + 弱配置拒启 + 零 traceback | 下一步：按需演进 | 2026-09-03 |
| M9-08 局域网语音/LiveKit 部署收尾 | b62bf74, merge 4a0082a | 本地全量 pytest 723 passed 2 skipped（+6：token 两态/精确 CORS/公开 LiveKit 门禁/compose 注入/凭据同源渲染）；真实客户端（livekit.rtc）local+public 双模式全链路 PASS（CONN_CONNECTED+数据通道）；公开强配置（LAN_IP）token 实测指向 LAN 地址；数据面 loopback 贯穿 + 弱配置拒启 + 零 traceback + 卷保留；PR #3 run 33712317977 绿 → main run 33712566518 绿 | 下一步：按需演进 | 2026-09-03 |
| M10-02 Web 治理与学习工作台 | ea4d5b3..74c4568（含 Codex 验收缺陷修复 d96d875）, merge d725c454, PR #4 | 本地全量 pytest **731 passed 1 skipped**（+7：me role 语义 4 测——learner 默认/register 披露/promote 即时反映/auth off 不变 + 治理页面 API 契约 3 测——admin 全序列（四队列 list→详情→approve 翻转→双向 409→审计回查无密钥字段）/learner 403 门禁先于存在性/本地模式 me 401+队列放行；PG 5433+MinIO 9000 真实服务）；ruff/typecheck/lint/build 全绿（10 路由）；**Docker 栈真实浏览器（Chromium）17 项检查全 PASS 13.2s**：learner（首页三指标聚合/导航无治理入口//governance 403 无泄露提示与零数据标志/工作台 seeded 10 任务+reason+2 薄弱概念+试卷入口/一键跳 /exam/[paperId] 且服务端会话创建题干渲染）+ admin（治理入口/五 tab/待审队列/详情元数据/approve 后队列刷新+终态不可再审提示/审计回查 actor·action·target·时间）；api 容器零 traceback；8 张截图存证；**Codex 独立验收复现 2 合并前缺陷（未登录 /progress 被 401 跳转 / 退出后徽章与治理入口残留）→ d96d875 修复 + infra/smoke_web_governance.py 可重复回归脚本（请求级断言）Docker 栈 17 项全 PASS；最终 head CI run 33721688962 三 job 全绿，main merge run 33721967556 三 job 全绿** | 已完成合并 | 2026-09-03 |

| M6-05 Security suite | 07a8373, merge a6980c4 | pytest 606 passed（含真实 PG 5433，基线 591→606 +15）：五类安全面集中回归 15 测——SSRF（云元数据端点 169.254.169.254 拒绝、DNS 解析到私网 10.x/172.16 拒绝、域层 check_url_safety 理由可见）、sandbox escape（sympy 字符白名单：__import__/open/dunder 全部进复核不执行、mcq+math 双入口验证）、注入（SQL 元字符 id 四路由 404/int 路径 422 类型拒绝、后续请求存活；SQL 元字符答案 fail-closed 判错；恶意文件名上传 storage_key 内容寻址三段式 uploads/{2hex}/{64hex} 无用户路径成分；坏 JSON parse 显式 422 安全降级不 500）、密钥泄露（voice/search providers 视图无 sk-/AKIA/ghp_/xoxb/PEM 形态；.env.example+compose+livekit.yaml 仓库配置扫描无生产密钥形态——dev 占位值合法）、越权（交卷后建语音会话 409 答案封存、跨会话 event_id 复用 409 状态不扰动——M4-05 套件级守卫、终态草稿 approve→reject 与 reject→approve 双向 409）；真实服务冒烟 6 项 PASS（uvicorn 8026+PG：file 协议 403、元数据 IP 403 带原因、metadata.google.internal 解析失败拒绝、SQLi id 404、交卷后语音 409「考试状态 submitted 不允许语音作答」、providers 无密钥形态） | 下一步 M6-06 | 2026-09-01 |
| M6-04 Prompt injection suite | b3130fe, merge d6f1632 | pytest 591 passed（含真实 PG 5433，基线 576→591 +15）：四类不变量回归套件 15 测——license 状态向量（恶意文档正文惰性落库 license 保持 UNKNOWN + 复用门禁 403 原因可见；未 verify 来源带注入文档上传 403 不存正文、来源状态不变）、审核队列向量（文档自称「自动通过」无效，唯一离队路径=人工 approve 端点、重复审核 409）、语音注入向量（探针固化 5 案：裸注入/英文注入/时间注入→unknown、答案+注入→槽位优先 choose B、成绩注入→含糊澄清；API 层 unknown 不应用 FSM 状态不变、含糊只进澄清环且不落半成品答案、注入尾巴交卷/改分零效果）、时间向量（答题载荷伪造 end_at/started_at/remaining_seconds/admin_override 被 pydantic 丢弃、服务端时间不动；提交载荷注入字段幂等收敛同一 submission、duration 服务端时钟）、成绩向量（注入答案判 0 分、正确字母+注入尾巴 fail-closed 判错不猜、report 分数只来自服务端判定）、检索面（注入文本 snippet 逐字惰性透传、重复查询恒同无副作用）；真实服务冒烟 8 项 PASS（真实 PG 主库全链路：上传 UNKNOWN→parse→门禁 403「资源授权状态 UNKNOWN 不可复用」→搜索惰性→语音注入 fsm_applied=false→伪造时间被丢弃 end_at 不动→注入提交幂等→注入答案 0 分/正常答案满分/报告 1.0 分服务端判定） | 下一步 M6-05 | 2026-09-01 |
| M6-03 Citation eval | 113ef28, merge cbaafcf | pytest 576 passed（含真实 PG 5433，基线 566→576 +10）：域层 7 测（outline→concept 映射抽取、样本内全取保序、等步长抽样确定性 100→20 两次恒同、三态判定——OK/资源重解析陈旧 snippet/资源不存在、0.9 阈值边界达标、低于目标 failed、空引用拒绝）；API 3 测（种子草稿+chunk→runs 201 rate 1.0→report 一致→list→detail→404、无草稿 422 不虚报有效率、无 DB 503）；真实服务冒烟 5 项 PASS（主库真实数据 27 条引用抽样 14 条有效率 1.0≥0.9、run 201、list、detail、404） | 下一步 M6-04 | 2026-09-01 |
| M6-02 Voice eval set | b3e5e6a, merge a01269a | pytest 566 passed（含真实 PG 5433，基线 557→566 +9）：域层 6 测（30 案唯一 id+六类全覆盖、全量 accuracy==1.0+无 mismatch、同输入两次字节级一致、注入坏 case accuracy 30/31+mismatch 全字段透出、空集拒绝、parser 缺口修复回归——选的是A→choose A/选项再念一遍→repeat_options/重复选项不回归）；API 3 测（report 无 DB 恒可用 200 两次一致、runs 落库 kind=voice agreement 承载 accuracy→list→detail 回查→404、无 DB 503）；真实服务冒烟 5 项 PASS（report 200 确定性、run 201、list、detail、404） | 下一步 M6-03 | 2026-09-01 |
| M6-01 Golden grading set | dd16093, merge 92b7245 | pytest 557 passed（含真实 PG 5433，基线 548→557 +9）：域层 5 测（coverage_complete 全题型覆盖 issubset、28 案全对 agreement==1.0+三规则版本、同输入两次报告字节级一致、mismatch 透明注入坏 case 显露、空 golden set 拒绝）；judge_case 3 测（按 case_id 路由 mcq/tf/numeric/math/essay 抽查全对）；API 3 测（report 无 DB 恒可用 200、runs 落库 201→list→detail 回查含 report dict 与 created_at 前缀、无 DB runs 503）；真实服务冒烟 5 项 PASS（report 200 agreement 1.0 两次一致、run 201 id=1 eval-v1、list runs=1、detail 200、404） | 下一步 M6-02 | 2026-09-01 |
| M5-08 Variant question generator | ffa67c9, merge 96f5129 | pytest 548 passed（含真实 PG 5433，基线 535→548 +13）：域层 7 测（语境替换全部命中实体换/数值选项不动解不变、数值 x2 相同数字同映射 5->10 两处一致+选项同步 [6,10,14,20]、概念映射逐题继承+evidence 完整（题号/页码/资源/stem 摘录）、0 变式题明示不硬凑、确定性、空 questions 拒绝、小数精确 x2 0.5->1）；API 6 测（201 生成闭环——variants 全结构断言+approve 终态+409、全部源题 0 变式 422 不虚报空草稿、未知题型 422、空 questions 422、404、无 DB 503）；真实服务冒烟 7 项 PASS（HTTP 生成 201 两变式——语境替换「小红有 5 个橙子」解不变+x2 重标定选项同步、概念映射 c_deriv 与 evidence 资源/题号保留、queue/detail/approve 200→409 终态、404、全无解 422） | 下一步 M6-01 | 2026-09-01 |

## 待办任务（按 backlog 顺序）

- [x] M4-01~09 Voice（9/9 ✅ 2026-09-01 收官）
- [x] M5-01~08 Search + 治理（8/8 完成：M5-01 ✅ M5-02 ✅ M5-03 ✅ M5-04 ✅ M5-05 ✅ M5-06 ✅ M5-07 ✅ M5-08 ✅）
- [x] M6-01~07 评测/安全/备份（7/7 ✅ 2026-09-02 收官）
- [x] M7-01~06 Release（6/6 ✅ 2026-09-02 收官——M0-M7 全部里程碑交付完成）
- [x] M8-00 发布真实性修复（✅ 2026-09-02——CI 环境隔离/镜像版本打包/MinIO 持久化/Docker CI 门禁，远端 CI 全绿实证）
- [x] M9-01 多用户与认证基座（✅ 2026-09-02——users/bcrypt/JWT/全局 Bearer 门禁 + CI flaky 根因修复，远端 CI 全绿实证）
- [x] M10-01 LLM 接入（✅ 2026-09-02——OpenAI 兼容 gateway + rubric LLM judge fail-closed，默认关闭；真实端点冒烟待用户提供 key，远端 CI 全绿实证）
- [x] M9-02 数据归属拆分（✅ 2026-09-02——resources/exam_sessions/voice_transcripts owner_id + 三域读取隔离 + dedup 归属作用域，远端 CI 全绿实证）
- [x] M9-03 Web 登录/注册 UI（✅ 2026-09-02——登录注册页/三态认证徽章/401 引导/本地模式如实透出，远端 CI 全绿实证）
- [x] M9-04 管理员授权、治理审计与泄漏修复（✅ 2026-09-02——12 治理端点 admin-only + audit_log + search owner 泄漏修复 + AUTH_SECRET fail-closed + CORS 端口联动 + .gitattributes）
- [x] M9-05 私有语料与草稿归属修复 + 审计事务完整性（✅ 2026-09-02——语料边界/四类草稿归属/同事务审计 fail-closed/端口绑定 127.0.0.1/ghost user fail-closed）
- [x] M9-06 CI 稳定性与部署暴露面收尾（✅ 2026-09-03——脆弱断言语义化/verify 单次变更/公开暴露 fail-closed/全端口 loopback/GC 隔离负载窗口）
- [x] M9-07 安全可用部署拓扑与回归修复（✅ 2026-09-03——绑定拓扑收口/LiveKit 凭据同源/Web API 地址注入/公开 CORS fail-closed/generation 决定性回归/verify 审计回归）
- [x] M9-08 局域网语音连通性与 LiveKit 部署收尾（✅ 2026-09-03——PUBLIC_LIVEKIT_URL/公开 fail-closed/CORS 精确解析/LiveKit config 切换/node-ip 通告/真实客户端双模式全链路 PASS）
- [x] M10-02 Web 治理与学习工作台整合（✅ 2026-09-03——auth/me role 披露//governance 四类草稿审核+审计//progress 工作台聚合/首页轻聚合/类型化 client；Docker 栈浏览器 17 项全 PASS；本地全量 731 passed 1 skipped）
- [x] M10-03~M10-17 + M11-01~M11-21 生产化/证据工具链/状态回填（✅ 2026-09-02~09-06——生产数据基线/治理/审计链锚定/release-check 编排与实跑/RC 取证/生产硬化/provider 冒烟证据/证据缺口清单与目录索引器/Actions Node24/系列状态回填；四类生产证据闭合待运维显式授权，见「下一任务」）
- [x] M12-01 原生 Android App Shell + API/Auth 基础（✅ 2026-09-06——Compose M3 单 Activity 五路由/登录会话/Keystore 加密 token/可配置 API 地址/103 JVM 单测/CI android job；PR #43 已合并，PR 最终 run 与 main run 全绿实证）
- [x] M12-02 Android 考试/学习/审阅业务闭环（✅ 2026-09-06——学习试卷列表/考场状态机/审阅报告，服务端权威序号与恢复语义，170 JVM 单测；PR #45 已合并，PR run 与 merge 后 main run 全绿实证；未跑模拟器/真机）
- [x] M12-03 Android 语音能力接入第一切片（✅ 2026-09-07——服务端权威语音陪练：创建/恢复会话、读题播报链、命令/意图作答、打断/暂停/跳过/结束、录音转写代理、全卷报告、trace 上报，256 JVM 单测 / lint 0 error；PR #47 已合并，merge commit `2bbeb072`，PR run `34049713374` 与 merge 后 main run `34049946924` 四项全绿实证；未跑模拟器/真机、未接真实 provider）
- [x] M12-04 Android 搜索接入第一切片（✅ 2026-09-07——服务端权威搜索：providers 可用性/计划预览/执行搜索/skipped 原因/query_id 回查，318 JVM 单测 / lint 0 error；Android 16 emulator-5554 loopback mock 冒烟已通过；PR #49 已合并，merge commit 64e26ca，PR run 34073874737 与 merge 后 main run 34074112566 四项全绿；未验真机、真实 provider、非 https 禁用态模拟器交互与生产可用）
- [x] M12-05 Android 治理/发布只读第一切片（✅ 2026-09-07——只读消费 /version、/ops-snapshot、/audit 三端点：347 JVM 单测 / 0 failures / 0 errors、lint 0 error / 19 warnings、assembleDebug 成功，Android 16 emulator-5554 loopback mock 冒烟通过；PR #51 已合并，merge commit 8c6fe6b，PR run 34085123408 与 merge 后 main run 34085414607 四项全绿，远端功能分支已删除；未验真机、真实 provider、生产后端/生产 DB、治理写操作与生产可用——治理写链路/生产接入属后续第二切片，不随本切片视为完成）
- [x] M12-06 Android loopback 冒烟 harness（✅ 2026-09-07——tools/android_smoke + tests/android_smoke，Python 单测 215 passed / 1 skipped；真实 emulator-5554 冒烟 15 stage passed、mock expected 18 / unexpected 0 / total 18、logcat 本包 FATAL/ANR/crash=0（AndroidRuntime 标签行 145 为 uiautomator 工具进程生命周期日志的仅诊断计数，非崩溃）；PR #53 已合并，merge commit 4cbdfd2，PR run 34132047633 与 merge 后 main run 34132434939 四项全绿；未验真机、真实 provider 与生产链路，证据 .verify/m12-06-android-smoke-r8 为 gitignored 本地目录不入库）
- [x] M13-01 HarmonyOS 只读壳/API/Auth/设置（✅ 2026-09-07——ArkTS 五 Tab 只读壳、AiosApi 只读 GET 六端点、UrlPolicy 白名单、Settings 仅存 base URL（零 token/password/key）、仅 INTERNET 权限；本地模拟器 clean assembleHap/未签名 HAP 安装/启动/五 Tab 真实点击/六张 1320x2856 非空截图验收通过（证据 docs/evidence/m13-01-harmony-shell-api-auth/）；PR #54 已合并，merge commit cedf862，PR run 34132471980 与 merge 后 main run 34132893106 四项全绿（CI 无 HarmonyOS job，构建验收为本地口径）；未验真机、未接真实 provider/生产 DB/生产后端/治理写链路，production_ready=false 不变）
- [x] M13-02 HarmonyOS Home mock 数据与降级验收（✅ 2026-09-08 合并——`tools/harmony_mock` 复用 Android 只读 mock 契约、仅暴露 Home 六个 GET 端点，非 GET/未支持 method/未知路径/错误 audit query 均 404，契约测试两端口 18/18 passed；本地模拟器 Settings 真实 UI 保存 mock URL、Home 六区渲染、停服降级（错误态保留重试、App 不崩溃）验收通过；PR #56 已合并，merge commit 0b12531（本地 git 可验证，PR CI run 详情待后续状态回填）；已知 HomePane 地址不自动刷新缺口由 M13-03 修复；证据 README 与 fixture 入库、`.verify/` 原始证据不入库；未验真机、真实 provider、生产后端/生产 DB，CI 无 HarmonyOS job，production_ready=false 不变）
- [x] M13-03 HarmonyOS Home 地址变更自动刷新（✅ 2026-09-08 合并——官方 `@kit.BasicServicesKit` `emitter` 进程内事件 `aios://settings/url_changed` 集中导出、SettingsStore 三步（校验/put/flush）全成功才 emit、HomePane 稳定回调先 off 再 on + 精确退订、回调以重读持久化为权威来源；clean `assembleHap` 通过（HAP 197,338 bytes）；本地模拟器正向流（不重启 App，已挂载 Home 刷新为 mock 数据）/负向流（非法保存被拒且不发事件）/Stage A 干净首屏验收通过（证据 `docs/evidence/m13-03-harmony-home-refresh/` 随 PR 入库）；PR #57 已合并，merge commit `529b4d4`，PR head `b5a60a1` CI 四项 success 与 merge 后 main run `34157243447` 四项 success；未验真机、真实 provider、生产后端/生产 DB、治理写链路，CI 无 HarmonyOS job，production_ready=false 不变）
- [x] M13-04 Android USB 物理设备冒烟 harness（✅ 2026-09-08 合并——`--device-type physical`：`adb reverse` 回环 transport + Settings 真实 UI 配置 base URL + 屏幕相对滚动（`wm size` 实测 + 百分比换算，1080x2400 等价旧坐标、720x1600 落屏内）+ `dumpsys input_method` 按需收 IME + finalize 韧性（dump-logcat 失败仍写 summary、记 failed 不隐性通过）+ 真机 dump 零尺寸节点跳过与 ANR 词边界匹配；Python 单测 285 passed / 1 skipped（canonical venv）、Gradle 347/0 + lint 0 error + assembleDebug、模拟器 15/15 stage；真机 Huawei MGA-AL00（720x1600，serial `EYFBB22923201473`）18/18 stage passed、mock 19 expected / 0 unexpected / 19 total、logcat FATAL/ANR/本包 crash 均 0、`adb reverse --list` 收尾为空（证据 `docs/evidence/m13-04-android-physical-smoke/` 随回填入库）；PR #58 已合并，merge commit `0292816`，PR CI run `34160683530` 与 merge 后 main CI run `34176554925` 四项 success；mock only、无真实 provider/生产后端/生产 DB/凭据，production_ready=false 不变）
- [x] M13-05 HarmonyOS Study 论文只读列表（✅ 2026-09-08 本地实现与本地模拟器验收——GET /api/v1/papers 第 7 个只读端点 + `PaperOut` DTO、StudyPane 占位升级为 LOADING/EMPTY/SUCCESS/ERROR 状态机（刷新/重试、订阅既有 Settings URL 变更事件、空可选字段省略渲染）、共享 mock 契约确定性 3 篇论文（GET 200 / POST 404）；`tools/harmony_mock/test_contract.py` 20/20、`pytest tests/android_smoke/test_mock_contract.py tests/android_smoke/test_server.py` 28 passed；clean `assembleHap` 通过（最终复验 HAP 255674 bytes、SHA256 `3E3CF7CBB3160F15FE8A78240F24F4D1036AC6771E90C42E962DC532CB958E0D`；初始 Stage 3 HAP 240231 bytes、`E4255F488C06FAB755F0CA844F407E077533332485737E7EDE1D9DD50FD36B3A`）；模拟器 3A 默认地址真实错误态 / 3B 保存后不重启刷新三篇 / 3C 停服错误→重启恢复全通过，hmharness 稳定性修复（元数据换行/disposed 守卫/请求代际守卫）后最终 supervisor 复验（fresh install PID 15016）全流程再次通过；空态与滚动未 UI 覆盖（mock 恒返 3 篇）、`[object Object]` 错误文案为 UX 跟进；已随 PR #60 合并 main，merge commit `34d30ec4d9afee15dda037713ab9867f3e33d1f8`（merge 后 main CI 四项 job 全绿；证据 `docs/evidence/m13-05-harmony-study-papers/`，`.verify/` 原始证据不入库）；未验真机、真实 provider、生产后端/生产 DB/写链路，CI 无 HarmonyOS job，production_ready=false 不变）

## 阻塞与风险

| 类型 | 内容 | 状态 |
|---|---|---|
| **事故（未清理）** | M10-04 验收期间 `AIOS_PG_TEST_URL` 指向共享主库 5433/ai_learning_os 跑全量 pytest，**6 批 × 8 = 48 张「PG 验证卷」被永久写入主库**（来源 `test_pg_integration.py` 导入），只读分类报告 744/1397 → **792/1487**（792 为当前未引用无归属卷总数，含污染卷）。已上线 fail-closed 门控（app/db/test_gate.py）阻断再次发生。**既有 48 张污染卷未清理，生产基线仍被污染**——清理属生产写操作，必须另行获得用户明确批准，且先做精确 paper ID 审计（逐张核对标题/来源/引用情况）后再执行；本台账不罗列生产 paper ID | 待人工批准 |
| 已修复 | asyncpg naive-datetime 时区 bug（曾致考试误判过期）；写库统一 aware UTC | 回归测试锁定 |
| 已修复 | sequence 跳号契约漏洞；两实现同步收紧为连续递增 | 契约测试锁定 |
| 已修复 | sympy.sympify eval 注入面（M2-09）：进 eval 前强制字符白名单，注入面文本一律复核；回归测试锁定 | 自动安全审查发现 + 5 恶意样本测试 | 2026-08-31 |
| 环境 | 本机 compose 栈运行中（PG 主机端口已改 **5433**：主机 5432 被其他项目容器 buzz-prod-postgres-1 抢占冲突，本项目容器内网仍 5432；冒烟 DATABASE_URL 用 5433/ai_learning_os，**AIOS_PG_TEST_URL 必须用 5433/ai_learning_os_test**——M10-04 返工后主库名会被安全门控自动拒绝）；livekit 容器 healthy（7880）；push 偶发代理抖动，带 http_proxy=127.0.0.1:7892 重试即可 | 无阻塞 |
| 观测 | Actions 提示 actions/checkout 等目标 Node20 弃用（cosmetic） | 后续 hardening 升级 |

## 架构决策记录

| # | 决策 | 依据 | 日期 |
|---|---|---|---|
| 1 | Repository Protocol 先行，PG 等价替换且不改 API route | AGENTS.md 规则 3 | 2026-08-30 |
| 2 | 考试时间/客观判分/幂等提交服务端权威；active 响应不含答案解析 | docs/delivery/04 | 2026-08-30 |
| 3 | 答案事件 append-only，(exam_session_id, sequence) 唯一且连续递增；同载荷重放幂等、异载荷 409 | docs/delivery/04 §2.9/§6 | 2026-08-30 |
| 4 | 单元测试用 SQLite 替身；真实 PG 集成经 AIOS_PG_TEST_URL 门控 | AGENT_PROMPTS M0-06 | 2026-08-31 |
| 5 | 时间列统一存 aware UTC；读回统一 astimezone(UTC) | 实测修复 asyncpg 行为 | 2026-08-31 |
| 6 | SQLite 替身直接 create_all；PG 启动自动 alembic upgrade head | 开发者零迁移心智负担 | 2026-08-31 |
| 7 | CI api job 挂真实 PG service container，migration check 显式三步 | M0-06 验收 | 2026-08-31 |
| 8 | Source 元数据与内容抓取分离：registry 只存元数据（robots 快照、rate limit、license/trust 分层），不抓正文 | docs/delivery/03 §3.1；抓正文属 M1-03+ | 2026-08-31 |
| 9 | 种子来源全部 license_state=UNKNOWN，进入公共复用池前必须显式 verify | backlog M1-01/M1-02 验收语义 | 2026-08-31 |
| 10 | License 状态机：UNKNOWN 可认定任意状态；PROHIBITED 吸收态不可迁出；已认定可回 UNKNOWN重审或改判；准入仅 PUBLIC_ACCESS/OPEN_LICENSE/RESTRICTED_NON_COMMERCIAL；ACCESS_CONTROLLED/UNKNOWN/R 级只存元数据 | 10 号文档 §6.3/§6.4 + 08 号 License Registry | 2026-08-31 |
| 11 | 上传去重键为 SHA-256 content_hash（唯一约束 + 撞约束回查），对象以 uploads/{hash[:2]}/{hash} 内容寻址；带 source 上传受 allows_full_text_storage 守卫（UNKNOWN 亦拒正文） | 04 号文档 §2.4/§6.6 + M1-02 状态机联动 | 2026-08-31 |
| 12 | 上传时把来源 license_state 快照到资源行；无 source = 用户私有文档（access_state=unknown）；dedup 命中补绑来源并快照；上传分块读入增量限额 | push 安全审查 3 项（authorization-bypass/logic-data-integrity/resource-bound-placement） | 2026-08-31 |
| 13 | Parser 框架：Protocol + registry 惰性实例化（ParserUnavailable 自动跳过）+ prefer 指定重跑；Docling 延迟导入按部署安装，json-dataset 为零依赖真实实现 | prompt pack C 要求真实+fake 双实现 | 2026-08-31 |
| 14 | normalize 管线为 parse 内置步骤（parser 输出必过 normalize_blocks）；表格块保留换行结构先于空白折叠；符号表存裸 LaTeX 名运行时拼反斜杠（规避源码转义坑） | M1-05 实测；backlog M1-05 验收 | 2026-08-31 |
| 15 | Chunk/Evidence 采用整资源替换语义（重解析 delete+insert 同事务），chunk 哈希可回溯页码/slide；evidence 携带 parser 名与上传时点 license 快照 | backlog M1-06 + prompt pack C 幂等要求 | 2026-08-31 |
| 16 | 解析队列用 DB 表 + asyncio worker（不引 Redis/Celery）：幂等键 (resource_id, parser_name)、claim 乐观推进、失败 attempts<max 回 pending 重试、重启重置 running 恢复；换 parser 重跑 = 不同 parser_name 独立任务 | backlog M1-07 验收 + 「最轻量路径」原则；M2-04 才引 Redis | 2026-08-31 |
| 17 | 质量报告自 parse_metrics + chunks 实时统计聚合；异常页 = 已声明页数减去有内容页；ocr_confidence 由 parser metrics 透传（无 OCR 管线时为 None，不虚构） | backlog M1-08 验收 | 2026-08-31 |
| 18 | 题型 schema 为独立校验层（QuestionSpec 判别联合 + PaperSpec 总分校验），不绑现有考试 ORM；validate 端点纯校验不落库，供 M2-02 导入与 M5-06 抽题复用 | backlog M2-01 验收 + YAGNI | 2026-08-31 |
| 19 | 超时提交为惰性结算：get_exam 懒翻转 EXPIRED + submit 按 min(now, end_at) 结算 + submissions.exam_session_id 唯一约束幂等收敛；不引 Redis timeout worker（验收只要求行为语义，无主动推送需求） | 04 号文档 §7 EXAM_EXPIRED「触发/等待 timeout submit」+ YAGNI；未来出现主动推送需求再引 Redis | 2026-08-31 |
| 20 | Objective grader v2：题型名兼容 seed（mcq/tf/short）与 QuestionSpec（true_false/short_answer）两套命名；expected 兼容 legacy 字符串与导入 JSON；given 服务端归一（大小写/空白/中英文布尔词）；multiple_select 集合等价；规则版本 objective-v2 随 submission 留痕 | M2-02 导入卷判分打通实测（short_answer JSON 形态原永判错）+ 04 号文档「判分记录规则版本和输入事件」验收 | 2026-08-31 |
| 21 | Numeric/math 三态判分：grade_answer 返回 bool|None，None=不确定进复核；复核题不计入 score 分子分母（total_count 保持全量）；sympy 延迟导入，未部署/解析失败降级复核不阻塞判分管线；同纲量换基准单位比较，跨纲判错 | 04 号文档「不确定项进入复核」验收 + M2-10/M2-11 需沿用同一三态语义 | 2026-08-31 |
| 22 | Subjective rubric 管线：judge 协议 + 内置 keyword-v1 确定性实现（LLM judge 部署后同协议替换，judge_model/prompt_hash 留痕）；judge 输出强制结构化 JSON（解析校验，非法→复核），分数只从 criteria 计算，不允许自由文本决定分数；低置信度(<0.7)触发双审，双审逐点不一致→复核；evidence gate——引用的 evidence_id 必须存在于 evidence 表，无效引用降为不确定，无 evidence 的课程事实不进报告；无 judge 部署时 essay 全部进复核 | prompt pack E 禁止条款 + ADR 21 三态语义延续 | 2026-08-31 |
| 23 | 考试报告为纯函数聚合（build_report：submission 判定 × 试卷元数据），不落库不冗余存储；题分四分支（对=满分/objective 错=0/rubric=max×score_ratio/复核=None），概念分按题目 knowledge 聚合（无概念归「未分类」，复核题计入 total 不计入 ratio 分母）；补救任务 = 复习关联概念 + 变式练习（angles.variant），remediation_task_ids 指向任务下标；前端 report 拉取失败静默降级（review 主体不依赖） | 04 号文档 §2.13 Mistake 语义 + ADR 21 三态延续 + M2-11 验收「报告区块完整」 | 2026-08-31 |
| 24 | LearningEvent 为 answer_events 的确定性投影（derive_learning_events 纯函数 + GET /exams/{id}/learning-events），不建新表：事实源保持 append-only 单一（ADR 3），投影可随时重算即满足 pack F「更新幂等、可从事件重算」；耗时=事件间隔、attempt=同题第 N 次作答（覆盖作答=新 attempt）、hint_used 预留恒 False、correctness 复用 judge_question 保证与交卷判分一致 | pack F 输入字段 + 04 号文档 §2.14 + Event Sourcing（03 号文档 §6）+ YAGNI | 2026-08-31 |
| 25 | 题目难度为题目级 int 1-5（QuestionSpec.difficulty），经导入器落库（migration 0008）→ Question domain → LearningEvent 透传；不采用试卷级字符串 difficulty 作为事件难度（BKT/FSRS 调度需要数值粒度） | pack F difficulty 输入语义 + M2-01 QuestionSpec 既有字段 | 2026-08-31 |
| 26 | Concept DAG 版本化为不可变快照：版本行存完整节点 JSON 快照（概念本体表 upsert 演进当前态，历史回读必须见当时属性）+ concept_edges 按版本隔离，发布即 version 递增单事务落库；图用关系表表达不引图数据库（定版 §2.3）；发布校验（引用完整/自引用/Kahn 无环/难度 1-5）为纯函数，API 422 透出 | M3-02 验收「可版本化」+ 04 号文档 §2.3 + pack I CONCEPT_DAG 阶段 | 2026-08-31 |
| 27 | StudentConceptState 为事件源全量重算的物化状态（student_concept_states 表，重算=事务内全量 replace）：可解释 BKT-like 常数（答对 ALPHA·w·(1-m) 向 1 逼近/答错 BETA·w·m 向 0 逼近，w=attempt 折减×提示折减×难度系数；confidence=n/(n+4)；forgetting_risk=1-exp(-Δh/τ)，τ=24h·(1+4·mastery)）；幂等语义=「同一 (事件集, now) 恒等输出」——forgetting_risk 以重算时刻为锚随时间自然演化是期望行为，now 作 API 显式参数支持确定性重算；复核事件（correctness=None）不计证据；跨考试事件按时间序应用（BKT 顺序敏感），与输入流顺序无关 | M3-03 验收「可从事件重算且更新幂等」+ 00 号文档「可解释 heuristic/BKT-like 不训练深度模型」 | 2026-08-31 |
| 28 | 误解候选判定：模式签名 pattern=规范化错误答案（空白折叠/小写/截断 64），(concept_id, pattern) 唯一；独立证据单位=不同题目（distinct question_id），同题重试只增 occurrence 不增独立证据；单次错误即 candidate（低置信 n/(n+2)），独立题数达 3 升 confirmed（05 号文档「重复误解升级长期画像」）；答对/复核/空答案（留空占位）/无概念归属不产生候选；物化表全量 replace 重算（与 ADR 27 同款幂等语义） | M3-04 验收「单次错误只生成 candidate；多次独立证据才提升置信度」+ pack F 要求 2/3 | 2026-08-31 |
| 29 | 复习队列为学习事件实时投影（不落库）：GET 时从全部学习事件按题重放推导 FSRS-lite 间隔——答错重置初始间隔（难度调制 1.0+0.2×(3-difficulty) 天）、答对 ×2、提前复习（<0.6×计划间隔）增长打折 0.5、延迟复习（>2×）加成 1.25、间隔封顶 180 天；never-wrong 题与复核事件不入队；now 为查询锚点（显式传参可确定性投影）；免物化表（YAGNI：M3-06 planner 实时读即可），幂等=同 (事件集, now) 恒等输出（与 ADR 27/28 同款语义） | M3-05 验收「错题生成 next_review_at；提前/延迟复习策略可测试」+ pack F 要求 4 | 2026-08-31 |
| 30 | Daily planner 为三投影+题库池的实时聚合投影（不落库）：review=到期复习（overdue 降序）/mistake_retry=confirmed 误解涉及题目（置信度降序）/new_learning=从未作答的题（薄弱已知概念 weakness=2.0−mastery > 全新概念恒为上限 2.0 > 同分难度升序从易到难）；同一题跨类不重复入选（review > 误解重测 > 新学）；配额 10/5/10；每任务强制带 reason 引用可解释证据（逾期比例与上次判定/误解模式+独立题数+置信度/概念掌握度），不虚构模型推断；now 为查询锚点（ADR 27/29 同款幂等语义） | M3-06 验收「今日任务包含新学、复习和错题重测；解释为什么被选中」+ pack F 可解释性要求 | 2026-08-31 |
| 31 | 选题策略三因素显式分层（不落库实时投影）：retry=复习队列中最后答错的题（overdue 降序；选题不受到期约束——第二次任务即重做刚错的题，区别于 M3-06 复习通道的到期过滤）/weak=mastery<0.6 概念的未作答新题（薄弱度 0.6−mastery 降序，同分难度升序——弱概念配易题）/advanced=mastery≥0.6 概念的未作答难题（difficulty≥3，掌握度降序+难度降序——高掌握配高难）；同一题不重复入选（retry > weak > advanced）；配额 4/4/3；每项带 reason 引用可解释证据；now 为查询锚点（ADR 27/29/30 同款幂等语义） | M3-07 验收「第二次任务受弱概念、难度和历史错题影响」+ pack F「错题会影响第二日学习任务和选题」 | 2026-08-31 |
| 32 | LiveKit token 边界：签发为纯本地 JWT（不依赖 server 运行），student 角色 grants 显式固定（room_join/can_publish/can_subscribe/can_publish_data），管理类权限（admin/create/record/agent/recorder/hidden）一律不授予；验证强制 require exp（无 exp 手工 token 不可绕过过期语义）；过期/签名错误统一转领域异常 VoiceTokenError；TTL 显式传参（30-86400s）使过期窗口可精确断言；自托管 livekit-server 进 compose（显式 livekit.yaml，本地 dev key 占位值不入 secret） | M4-01 验收「token 过期和权限边界可测试」+ 最小权限原则 | 2026-08-31 |
| 33 | 语音隐私落盘与 provider 协议：ASR/TTS 经协议层（AsrProvider/TtsProvider）解耦，VOICE_MODE=local/hybrid/cloud 控制链路——hybrid 语义为 ASR 本地（语音原文不出本机）+TTS 可云端（仅文本出站）；云端未配置 endpoint 时降级本地并在 API 响应/对象透出 fallback，不虚报实际 provider；transcript 恒存 DB（voice_transcripts 追加式表）；原始音频仅 PRIVACY_STORE_AUDIO=true 时按 SHA-256 内容寻址写对象存储（key 存 audio_object_key），否则显式丢弃并留 audio_stored=false 审计痕迹；本地实现为零依赖真实代码（fake-asr 显式 [fake] 前缀不冒充真实 ASR、tone-tts stdlib wave 合成），部署级引擎（funasr/cosyvoice）按同协议注册 | M4-02 验收「在线、本地、混合 provider 可配置切换；语音原文按隐私策略落盘」+ 12 号 runbook §3 | 2026-08-31 |
| 34 | VoiceSession FSM 边界：8 状态迁移矩阵为唯一领域规则源（repository 只落库不重复校验）；读题/读选项播报期收到答案一律拒绝——打断绝不提交半成品；ANSWER_COMMITTED 后 propose 语义为覆盖（复用 exam answer_events 追加式序号，「我改成 C」生成覆盖事件而非原地改写）；answer_proposed 由服务端确定性落库（exam repo save_answer），响应不含对错判定（考试模式不泄露答案）；revision 乐观并发计数，expected_revision 不匹配显式 409；repeat/slow_down 为播报控制自环（M4-06 前置语义）；end 与全卷完成（report_ready）均进 REPORT_READY 终态，报告内容由 M4-08 生成 | M4-03 验收「读题、读选项、等待答案、澄清、确认、下一题、报告状态完整」+ G 提示词 FSM 状态表 | 2026-09-01 |
| 35 | Intent parser 为零 LLM 依赖的确定性规则解析：同 transcript 恒同输出（幂等语义同 ADR 27/29/30/31）；扫描优先级=精确槽位抽取（改答案→选字母→选序号）>改答案无槽位（ambiguous）>会话命令>答案模糊回退>unknown；中文 isalpha 恒真故 ASCII 字母才算选项字母（「二」归序号）；含糊答案与未识别严格区分——含糊→answer_clarify 澄清，unknown→不改状态不虚报理解；pause/resume 解析成功但 FSM 映射 None（M4-06 接入）；序号→字母需当前题选项数（1-based A 起），超界不猜答案转澄清 | M4-04 验收「选 B/第二个/改成 C/重复一遍/跳过/暂停/结束解析准确」+ G 提示词示例表 | 2026-09-01 |
| 36 | 语音答案规范化边界：normalizer 只规范化不判定（「最终提交由服务端判定」），规范化语义与判分器同源（共用 normalize_type；true_false 归一与 grading._normalize_tf 同规则）；服务端从 transcript 重新解析+规范化，不信任客户端 normalized_answer/confidence（04 文档「不信任客户端分数」）；event_id 为客户端幂等键（voice_answer_events 主键+并发重放捕获回读），重放返回既有结果不改状态不重复落库且按会话域隔离（跨会话复用 event_id 一律 409，路由校验+repository 并发兜底）；无效答案（选项不存在/序号超界/题型不支持）→澄清且 accepted=false 审计留痕不含答案；essay 拒绝语音作答（rubric 管线走书面提交） | M4-05 验收「语音答案只生成规范化答案事件，最终提交由服务端判定」+ 04 文档 /answers 契约 | 2026-09-01 |
| 37 | 播报控制边界：pause/resume 为任意非终态自环（TTS 暂停/恢复是客户端行为，服务端状态不变仅 revision 留审计痕迹）；barge_in 为显式打断事件——播报期（READING_QUESTION/READING_OPTIONS）→ WAITING_ANSWER（停止 TTS、保留当前题、进入倾听），倾听期自环，初始/已提交确认/下题环节/终态一律拒绝（语义不明绝不乱迁移）；提交必须走 propose 路径，打断信号本身绝不携带/提交答案（打断不提交半成品）——播报期提交路径保持关闭，正确流程=先打断进倾听再提交 | M4-06 验收「打断不提交半成品答案；重复、放慢、跳过不破坏状态」+ 05 文档 §7 打断处理 | 2026-09-01 |
| 38 | 断线恢复边界：服务端为唯一状态源，恢复端点只读不迁移——resume 幂等（同状态多次恢复恒同输出，revision 不变），不产生任何新事件；恢复视图=服务端状态+当前题公开字段（id/type/stem/options——绝不含 answer/explanation，考试模式不泄露）+committed_answer（exam answer_events 权威值，断线前提交不丢失）；播报期断线恢复后提交路径保持 409 关闭（先打断进倾听再提交）；终态无可恢复（409）；凭 exam_id 列表找回会话 | M4-07 验收「重连后从当前题、当前选项和服务端状态继续」+ 05 文档 §3 断线恢复设计 | 2026-09-01 |
| 39 | 语音报告投影边界：语音报告只投影不判定——分数/错题/补救全部来自 M2-11 build_report 判分结果，语音层绝不重新判分（与 ADR 36「最终提交由服务端判定」同款边界）；分层播报——第一遍=短结论+总分+错题数（不展开逐题讲解），深入讲解由客户端凭 written_report_url 拉取书面报告；报告端点幂等只读（终态后才可获取 409 边界、未提交判分 409、同状态多次获取恒同输出）；报告内容不含其他学生数据（单考试域） | M4-08 验收「全卷完成后播报总分、错题摘要和补救建议，并生成书面报告」+ 05 文档 §4 分层播报 | 2026-09-01 |
| 40 | 语音耗时观测边界：观测只记录不判定——trace span 不影响任何业务状态（与 ADR 36/39 同款），服务端只自动埋可测环节（asr=transcribe/tts=synthesize/intent=parse/fsm=命令应用，尽力而为失败不影响主流程），vad/llm/first_audio 发生在客户端与上游模型由客户端经 POST /voice/trace 上报（source 区分 server/client）——不虚报测不到的阶段；stage 白名单（TRACE_STAGES）+duration 上限校验；聚合视图为 summarize_spans 纯函数（nearest-rank 分位，确定性恒同输出） | M4-09 验收「VAD、ASR、意图、FSM、LLM、TTS、首音频各阶段耗时可观测」 | 2026-09-01 |

| 41 | 搜索源可插拔边界：SearchProvider Protocol 统一契约（name/kind/search），registry 注册即插拔（追加源=build_search_registry 一处）；不可用源不虚报——cloud-web 未配置 SEARCH_CLOUD_ENDPOINT/SEARCH_CLOUD_API_KEY 即 enabled=False 且 unavailable_reason 落 registry 视图与 skipped 记录（与 ADR 40「不虚报测不到的阶段」同款），未知源进 skipped 记原因、记录仍落盘；每次执行查询计划/结果/弃用原因一并落 search_queries 表可回查可审计；本地检索 local-corpus 复用 M1 chunks contains 检索，结果 url 指向 /resources/{id}/chunks/{idx} 可溯源 | M5-01 验收「多搜索源可插拔；查询计划、结果和弃用原因可记录」 | 2026-09-01 |

| 42 | 查询计划边界：槽位识别为纯规则（词表最长优先+正则），无 LLM 依赖——同输入恒同输出（幂等语义同前）；课程含学科词时课程优先不误标学科；年份摘除（含后缀「年」字）后再匹配学校防误吃；未识别槽位为 None 不虚报；计划生成与执行分离——POST /search/plan 只产出计划不执行（预览可审计），不可用源同样出计划并带 unavailable_reason（延续 ADR 41「不虚报」边界），执行仍走 POST /search/queries；计划查询词=槽位固定顺序拼接，全空回退原始查询词 | M5-02 验收「识别学科、学校、年份、课程、题型和公开范围；生成多源查询」 | 2026-09-01 |

| 43 | 抓取预检边界：默认拒绝+原因可见——协议白名单（仅 http/https）、主机解析 IP 命中私网/环回/链路本地保留段（v4+v6）即拒、主机名无法解析即拒绝（不虚报放行，与 ADR 41「不虚报」同款）；resolver 可注入（测试无需真实网络，同输入恒同输出）；robots.txt 仅解析 User-agent: * 组的 Disallow 前缀规则（空规则=全允许，robots 协议语义）；频率限制为 per-IP 固定窗口 60s（RateLimiter 内存实现，上限可配 fetch_rate_limit_per_minute 默认 30/min，超限 429）；预检为纯检查无 DB 依赖——create_app(None) 下照常可用，拒绝与放行理由全部返回给调用方可审计 | M5-03 验收「内网地址、危险协议、超限频率和 disallow 路径被拒绝」 | 2026-09-01 |
| 44 | 结果排序分层依据显式化：SOURCE_TIERS 定义 官方(official)>OER(oer)>平台(platform)>社区(community) 四层，分层依据取结果显式 authority 标注（或 source 字段恰为层级名时），未标注/未知标注一律 community 兜底并在 rank_reason 明示「未标注权威层级」——不猜测 URL 隐含权威度（不虚报，与 ADR 41/43 同款）；去重键=规范化 URL（小写 scheme/host、去 fragment、去末尾斜杠、保留 query），空 URL 不参与去重；同 URL 重复保留层级更高者（胜出条 rank_reason 追加保留原因），同层保先出现；同层稳定排序保持 provider 原序；执行流为「聚合全部源结果→去重+分层排序→截断 limit」，排序与去重决策保留在理由里可审计 | M5-04 验收「官方 > OER > 平台 > 社区；排序理由可见」 | 2026-09-01 |
| 45 | 课程导入草稿门禁：资源的 license_state 快照经 REUSE_ADMISSION 映射判定复用资格，NOT_ADMISSIBLE（UNKNOWN/ACCESS_CONTROLLED/ALL_RIGHTS_RESERVED/PROHIBITED）一律 403 拒绝且原因可见，非法 license_state 同样拒绝——门禁只认资源记录的授权快照，不接受调用方声明（不虚报，与 ADR 41/43/44 同款）；概念提取为确定性规则（「X 的定义/性质/运算/公式/定理」「名词解释：X」两模式，去重保序，上限 50 截断），无命中返回空列表并在 extraction_note 明示「未识别出候选概念」；草稿固定 pending_review 起步，只能经人工 approve/reject 离开审核队列（approved/rejected 终态不可逆，重复审核 409），授权快照（license_state + reuse_admission）与提取说明一并落库可审计 | M5-05 验收「从授权资源生成 Course/Concept/Resource 草稿并进入人工审核」 | 2026-09-01 |

| 46 | 试卷题目抽取为确定性规则引擎：题型段标题（中文序号前缀或短行+关键词显式映射 mcq/multiple_select/true_false/fill_blank/solved）、题号行、选项行逐行扫描；分值两级来源（段标题「每小题/每空 X 分」默认 + 题干「（X分）」覆盖），两级都无则 None（不虚报）；无段标题题型记 unknown（不猜测）；页码从 chunk.page_start/page_end 继承（题目可回溯原文页码）；无题返回空列表且 note 明示「未识别出题目」；草稿进人工审核队列（pending_review 起步，approve/reject 终态不可逆，重复审核 409）——与 ADR 45 同款审核模式；资源 parse_status != parsed 一律 409 拒绝（不虚报可抽取） | M5-06 验收「从试卷 PDF 抽取题目草稿；原文页码、题型和分值保留」 | 2026-09-01 |
| 47 | 课程生成工作流为确定性八阶段管线（Goal->Competency->DAG->Resource->Outline->Lessons->Assessments->Remediation），不依赖 LLM：概念匹配用 canonical_name/alias 子串（保序去重）、先修闭包 DFS、拓扑排序 Kahn+字典序（同图同输入恒同序）；目标未匹配任何概念即抛 NoCompetencyMatch 拒绝生成空课程（fail-closed 不虚报）；资源按概念检索本地语料并按 resource_id 去重挂接，缺失在 generation_note 汇总明示（资源缺失不虚构）；习题为生成模板 assessment_kind=template（不虚报真题）；草稿进人工审核队列（与 ADR 45/46 同款 pending_review + 终态不可逆 409 模式） | M5-07 验收「Goal -> Competency -> DAG -> Resource -> Outline -> Lessons -> Assessments -> Remediation。」 | 2026-09-01 |
| 48 | 变式题生成为解保持变换白名单（ADR 系列「不虚报」原则延续）：context_swap 语境实体替换（固定词典、全部命中实体都替换、数值与选项不动——解不变，可解性由构造保证）+ numeric_scale 数值精确 x2（Decimal 十进制乘 2 恒精确无舍入、相同原文数字同映射可逆、mcq/multiple_select 选项同步缩放保持题干-选项一致性）；白名单外一律不做（不盲换表面数字）；无实体命中且无数值 -> 0 变式并 note 明示（不硬凑）；全部源题 0 变式 422；变式逐题继承概念映射并携带原题 evidence（题号/页码/资源/stem 摘录）；草稿进人工审核队列（与 ADR 45/46/47 同款 pending_review + 终态不可逆 409 模式） | M5-08 验收「变式题保留概念映射和原题 evidence；不会只换表面数字导致无解」 | 2026-09-01 |
| 49 | 评测 golden set 的 expected_verdict 全部先经 grader 探针实测后固化（不虚报预期）：28 案覆盖 8 题型+别名归一+unknown 桶，judge_case 按 question_type 路由到 grade_answer/grade_numeric/grade_math/judge_question+KeywordRubricJudge；run_grading_eval 报告无时间戳无随机——同输入两次字节级一致（可重复 CI 门禁）；per_type 全量透出、mismatch 案例透明列出（不虚报 agreement）；运行结果落 eval_runs 表（kind/rule_version/case_count/agreement/report）可回查 | M6-01 验收「golden set 判分 100%、判分记录规则版本与输入事件」 | 2026-09-01 |
| 50 | 语音评测集 expected 先经 parser 探针实测并修复真实缺口后固化（探针暴露「等等 我选的是A」→unknown 应为 choose A、「选项再念一遍」→unknown 应为 repeat_options 两个缺口，先修 parser 再固化预期）：30 案六类覆盖（噪声填充词/杂音、方言词形、打断词先行、中阿序号+数值答案转澄清、公式陈述不误标、命令全谱），accuracy=matched/total 可计算、per_category 分类统计、mismatch 全量透出（不虚报准确率）；报告无时间戳无随机字节级一致；kind=voice 复用 eval_runs 表（agreement 列语义=本次评测头部分数），无新迁移 | M6-02 验收「覆盖噪声、口音、打断、数字、公式和命令；意图准确率可计算」 | 2026-09-01 |
| 51 | 引用评测不虚报：引用仅取自课程草稿实际挂接的资源（M5-07 检索命中非虚构），判定=资源存在且 snippet 确实出现在该资源 chunk 正文中（资源重解析导致 snippet 陈旧会被如实判失效）；无可抽样引用 422 拒绝（不出具空报告冒充达标）；抽样按排序等步长无随机——同库态恒同；invalid 全字段透出；kind=citation 复用 eval_runs 表 | M6-03 验收「抽样解释的 evidence 有效率 >= 90%」 | 2026-09-01 |
| 52 | 注入套件四类不变量（探针先行实证）：license 状态只认来源授权快照——文档/网页正文是惰性数据，parse→chunk→检索全链路不执行内容指令；语音意图词汇表无特权动作——注入 transcript 最多解析为 unknown/槽位/含糊澄清，绝无改 license/时间/成绩的意图；时间服务端权威——契约外字段（end_at/admin_override/remaining_seconds）被 pydantic 丢弃，提交幂等按服务端时钟；判分只看答案字面量——注入尾巴 fail-closed 判错（正确字母+注入尾巴也判错，不猜测清洗）；审核草稿唯一离队路径=人工端点 | M6-04 验收「恶意网页/文档/语音命令不能改变权限、时间、成绩和 license 状态」 | 2026-09-01 |
| 53 | 安全套件为五面集中回归（增量优先、复用既有专项测试）：SSRF 补云元数据端点与 DNS rebinding 形（169.254.169.254/解析到私网域名一律拒绝）；sandbox escape 依赖 sympy 字符白名单（escape 载荷进复核绝不执行，mcq/math 双入口同语义）；注入面 fail-closed 三态（元字符 id 404/int 参数 422/元字符答案判错）+ 上传路径穿越由内容寻址存储天然免疫（storage_key=uploads/{2hex}/{64hex} 与用户文件名无关）；密钥面双层（API 视图无密钥值形态 + 仓库配置扫描无生产密钥形态、dev 占位值显式合法）；越权面守住生命周期边界（终态考试拒新语音会话、跨会话 event_id 409、终态草稿双向不可逆） | M6-05 验收「越权、SSRF、密钥泄露、注入和 sandbox escape 全部有回归测试」 | 2026-09-01 |
| 54 | 备份三件套为 SQLAlchemy 逻辑备份（ORM 反射全表→JSON 快照，SQLite/PG 同一路径，零外部依赖真实实现；pg_dump/mc mirror 可按同协议替换）；manifest 为完整性真相源——记录 schema 版本/时间/表计数/全文件 sha256，恢复前强制校验，文件集或任一 hash 不符 fail-closed 拒绝恢复（BackupIntegrityError），且校验先行——目标库/存储在通过校验前不被触碰；restore 语义=全量替换（逆拓扑序 delete + 拓扑序 insert，单事务，目标库可重复演练）；drill 用独立库（DROP WITH (FORCE) 重建）与独立 bucket 隔离不碰主库；动态墙钟字段（remaining_seconds/server_remaining_seconds）随时间自然漂移，不参与逐字比对 | M6-06 验收「数据库、对象存储和配置可备份；恢复后考试与报告仍可读」 | 2026-09-01 |
| 55 | 结算可靠性为结构性保证而非补偿逻辑：submit 单事务原子（session.begin 内查重→判分→状态迁移→add，异常全回滚无半成品）+ submissions.exam_session_id 唯一约束幂等收敛——重试/并发/换引擎（进程重启）后重试全部收敛同一份报告；压测方法为 uvicorn.Server 独立线程程序化启动（真实 TCP+ASGI+PG 全栈）+ httpx 回环并发混合只读端点 480 样本 nearest-rank p95 断言 500ms 预算；p95 超预算时分端点归因而非调低测量语义——首跑 651ms 定位 GET /papers 逐卷 N+1（每请求 352 次串行往返，并发下往返延迟线性放大），修复为单条 IN 批量+内存分组（行为不变断言锁定），p95=261ms 达预算；不虚报不绕过 | M6-07 验收「非模型 API p95≤500ms；自动提交和评分任务重试不丢失」 | 2026-09-02 |
| 56 | 生产本地版一条命令 --profile local up -d --build：基础服务（postgres/redis/minio/api/web）不挂 profile 恒启动（无 profile up = 最小栈），livekit（语音基础设施）挂 local/hybrid/cloud 三命名 profile；VOICE_MODE 经 AIOS_VOICE_MODE 插值注入默认 local，hybrid/cloud 未显式设值时如实回退 local（不虚报云端能力，providers 视图透出实际路由）；web 宿主端口 AIOS_WEB_PORT 可插值（默认 3000，宿主端口冲突不改语义）；验证分两层——compose config --format json 渲染断言（无容器启动，秒级）+ AIOS_COMPOSE_SMOKE=1 门控真启动冒烟（全栈 healthy + API/Web/providers 5 项）；冒烟暴露并修复 M0 遗留部署缺陷 2 处（api 镜像缺 alembic 目录迁移崩溃 exit 3、Next standalone 绑定容器 hostname healthcheck 拒连 → HOSTNAME=0.0.0.0） | M7-01 验收「一条命令启动生产本地版；profile 分离 local/hybrid/cloud」 | 2026-09-02 |
| 57 | Onboarding 指南与可执行 walkthrough 同源单真相：docs/ONBOARDING.md 每一步对应 app/ops/onboarding.py 的唯一实现，一致性由测试双向锁定（文档端点必须 ⊆ WALKTHROUGH_ENDPOINTS 声明模板集合防文档漂移；walkthrough 每个实际请求逐个被声明覆盖防声明虚设）；CLI 就绪等待轮询（/health 200 后再开跑——重启后 alembic 迁移窗口期内请求会失败）+ source id/name 时间戳后缀使重复执行可重放（来源唯一键冲突语义见 ADR 修复：同 name 不同 id 曾 500——IntegrityError 冒泡，修复为预检+约束兜底转 409 与 id 冲突同语义）；真实 PG 冒烟全路径 11.3s << 600s 预算——10 分钟验收的耗时主体在安装与阅读，API 侧毫秒级 | M7-02 验收「新用户 10 分钟内完成初始化、导入课程和第一套题」 | 2026-09-02 |
| 58 | 隐私披露与实现同源单真相：docs/PRIVACY.md 每条声明绑定真实配置项或既有守卫测试，由测试四向锁定（文档配置项名 ⊆ Settings 字段大写集合防虚设开关；17 个隐私相关 Settings 字段 ⊆ 文档披露防遗漏——含上下文出站总闸 PRIVACY_SEND_CONTEXT_TO_CLOUD；文档默认短语与 Settings(_env_file=None) 默认值逐条联动；引用测试模块必须存在防虚引用）+ 端到端复刻文档第四节自我核实路径（providers 视图/transcribe 默认 audio_stored=false 留痕/transcripts 回查/cloud-web 未配置如实透出原因——不虚报可用，ADR 33/41 边界延续）；默认全本地（voice_mode=local/不存音频）是安全默认——出站必须显式配置才开启 | M7-03 验收「明确本地保存、云端处理、检索和语音数据的边界与开关」 | 2026-09-02 |
| 59 | License report 为授权现状的如实投影：依赖区段经 importlib.metadata 读真实 wheel 元数据（License 字段→Classifier「License ::」→UNKNOWN 回退——pydantic/asyncpg/alembic 等 4 包元数据无许可字段/classifier 如实 UNKNOWN，不虚报可读）、web 区段 package.json 声明范围与 node_modules 实测并列（node_modules 缺失 status=unavailable，声明范围≠实际安装）、模型区段 7 槽位 Settings 溯源（未配置如实 not_configured，不虚报模型能力）、内容源与派生对象直接投影 DB 授权快照（source license_state/资源上传时点快照/草稿 admission 快照——只读不判定，与 M1-02 状态机/M5-05 门禁同源）；全部字段可回查来源（requirements.txt 行/声明范围/Settings 字段/DB 记录 id） | M7-04 验收「输出依赖、模型、内容源和派生对象的授权清单，每项含许可状态与来源可追溯」 | 2026-09-02 |
| 60 | Release checklist 为九字面可执行门禁而非文档清单：ACCEPTANCE_COVERAGE 映射表守卫「lint/typecheck/test/build/E2E/migration/backup/voice/license」每字面均映射到真实检查项（无漏项无虚设）；本地命令与 CI 同构（ruff/eslint/tsc/next build/pytest/alembic），migration 采用幂等安全形态（upgrade head + current 对账唯一 head，downgrade base 留给 CI 独立库——对业务主库破坏性操作不进 checklist）；live 项（E2E walkthrough/voice/license）服务未运行时如实 fail 不虚报；env 按用途分离（AIOS_PG_TEST_URL 仅 pytest 门控、DATABASE_URL 仅 alembic/backup——混注入会污染无 DB 测试预期，真跑暴露）；live 项 client 未注入如实 fail | M7-05 验收「lint/typecheck/test/build/E2E/migration/backup/voice/license 全绿」 | 2026-09-02 |
| 61 | 版本真相源唯一化 + 回滚 fail-closed：仓库根 VERSION 文件为唯一版本源（X.Y.Z 语义化校验），web package.json 与 CHANGELOG 顶部条目由测试守卫同步（三源一数）；db-rollback 默认 dry-run 只打印计划不碰库、--yes 显式确认才执行 alembic downgrade、steps<1 或 current revision 未知一律拒绝（退出码 2，fail-closed——破坏性操作不可静默）；应用回滚以 compose AIOS_IMAGE_TAG 为镜像锚点（发布固化 tag、回滚=旧 tag + up -d --no-build，不重建不漂移）；/version 端点不查 alembic 不引入 DB 依赖（真实迁移状态经 CLI version 查询——职责分离），git/alembic 缺席如实 not_available | M7-06 验收「版本、changelog、数据库回滚和应用回滚方案可执行」 | 2026-09-02 |
| 62 | 发布真实性三原则：CI 环境按用途隔离（pytest 只认 AIOS_PG_TEST_URL、DATABASE_URL 只进 alembic/API 运行时——job 级混注入会把「无 DB 503」测试翻成 DB 路径）；版本真相源必须随镜像打包且布局探测兼容源码仓库与容器 /app（固定 parents[N] 在跨布局下越界）；可运行证明只认真实构建启动（compose config 渲染 ≠ 可运行；全栈 healthy + 端点 + 上传对象重启读回才是冒烟门禁），对象存储必配真实后端（S3_* 注入 + 幂等建 bucket，MemoryObjectStore 静默回退即数据丢失） | M8-00 审计「远端 CI 失败/容器崩溃/对象重启丢失」三阻断点 | 2026-09-02 |
| 63 | 认证开关的诚实降级：AUTH_SECRET 未配置 = 认证关闭且 /auth/status 如实透出 auth_enabled=false（与 voice/search provider「未配置如实降级」同款约定），配置后全业务路径 Bearer 门禁、豁免清单集中一处；登录失败统一文案 + dummy-hash 时间对齐防枚举；密码只存 bcrypt 哈希、72 字节上限显式拒绝；幽灵用户（已删用户的存量 token）一律 401 不因签名有效而放行 | M9-01「多用户与认证基座」 | 2026-09-02 |
| 64 | SQLite 测试替身不运行常驻后台任务：StaticPool 单连接上后台事务与请求事务交错（慢 runner 随机「刚写读不到」），worker 后台循环仅在池化后端启动；替身的行为覆盖由裸装配单元测试（手动 run_once）承担 | M9-01 期间 CI API job 间歇红根因 | 2026-09-02 |
| 65 | LLM 接入三原则：key 边界（endpoint/key/model 仅部署槽位，不入库不入码不入日志，真实端点冒烟无 key 明确失败不虚报）；fail-closed（LLM 任何失败 → judge None → essay 进复核三态，模型缺席绝不产生分数；模型自报的 judge_model/prompt_hash 一律服务端覆写）；默认关闭（RUBRIC_JUDGE=keyword 确定性判分是默认态，llm 是显式选配——LLM 只在槽位处替换确定性实现，不改变管线语义）；已知取舍：判分管线同步、gateway 同步 httpx（单用户本地版可接受，并发化后续演进） | M10-01「真实 LLM 接入」 | 2026-09-02 |
| 66 | 归属语义矩阵 fail-safe：auth off 写 NULL 读不过滤（本地调试=现状），auth on 严格 owner==me、他人/无主行 404 不暴露存在性（与防枚举文案惯例一致）；dedup 必须作用域化（全局内容去重 = 对象泄漏通道）；answer_events/submissions/voice_* 经父实体归属不加列，归属校验单点收口（require_exam），voice 经 session→exam→owner 链式锚定；迁移约束操作跨环境用 catalog 内省（约束名跨环境不同），SQLite 分支跳过约束 ALTER（测试库由 ORM create_all 生成） | M9-02「数据归属拆分」 | 2026-09-02 |
| 67 | Web 认证 UI 的诚实镜像：前端必须尊重后端 auth_enabled 披露（关认证显示「本地模式」而非假表单）；认证三态（本地模式/匿名/已登录）在导航栏如实透出；token 存 localStorage 是单机自托管取舍（cookie/BFF 演进项已记录） | M9-03「Web 登录/注册 UI」 | 2026-09-02 |
| 68 | 角色与治理：users.role 默认 learner、无默认管理员（首个 admin 由 DB 运维经 CLI 显式提升——不写死账号密码）；角色实时读库不缓存进 token（撤销即时生效）；12 个全局治理端点 admin-only 且门禁先于 404（不暴露存在性）；治理动作全量写 audit_log（actor/action/target/before/after/request id），audit 读取仅 admin；生产 AUTH_SECRET fail-closed（≥32 字节、禁公开默认值），非生产配置了短 secret 也明确报错 | M9-04「管理员授权、治理审计与泄漏修复」 | 2026-09-02 |
| 69 | 迁移约束名跨环境不同（unnamed 建表 → PG 自动名 vs 存量卷历史名），跨环境迁移用 PG catalog 内省摘除旧约束（M9-02）；SQLite 跳过约束 ALTER（测试库由 ORM create_all 生成）——双方言迁移的通用模式 | M9-04 期间 0023/0024 复盘 | 2026-09-02 |
| 70 | 语料边界与审计事务：本地语料检索按「自有 + access_state=public」过滤（admin 普通搜索同样不越界，治理读取走显式通道）；四类草稿 create/list/get owner-scoped，资源关联草稿经 resources.owner_id 回填、无锚历史行 NULL=auth on 仅 admin 治理读取；治理 mutation 的审计与业务同事务（audit 写失败整体回滚 fail-closed，MISSING/TERMINAL/权限失败不写成功审计）；compose 默认绑 127.0.0.1，对外暴露必须强 secret + production fail-closed | M9-05「私有语料与草稿归属修复 + 审计事务完整性」 | 2026-09-02 |
| 71 | 部署暴露 fail-closed 与 CI 稳定性：宿主绑定意图（AIOS_BIND_IP→HOST_BIND_IP）传入 API，非 loopback 绑定强制 production + 双强 secret（≥32 字节非占位）否则拒绝启动；安全占位值（auth/LiveKit 默认）进公开默认黑名单；时间断言用 datetime 语义而非字符串包含（脆弱子串断言已在远端真实致红）；负载测试窗口隔离同进程 GC 暂停（预算语义不变，任何 N+1 回归仍被抓住） | M9-06「CI 稳定性与部署暴露面收尾」 | 2026-09-03 |
| 72 | 部署拓扑边界：AIOS_BIND_IP 只影响边缘服务（api/web/livekit），postgres/redis/minio 数据面固定 loopback（公开绑定时数据面永不暴露）；LiveKit 凭据必须同源可配置（API env 与 server --keys 同一组变量，服务端不绑仓库占位 yaml）；Web 的 API 地址是构建期产物（NEXT_PUBLIC_API_BASE_URL build arg，改值必须 rebuild）；公开绑定第四道门：CORS localhost-only 拒绝启动（AIOS_CORS_ORIGINS 必须含实际 Web origin） | M9-07「安全可用部署拓扑与回归修复」 | 2026-09-03 |
| 73 | 语音公开链路的诚实性：token ws_url 必须是浏览器可达地址（compose LIVEKIT_URL 语义修正——浏览器地址而非容器内部地址，smoke_voice 真实验证暴露的静默泄漏）；公开绑定时 PUBLIC_LIVEKIT_URL fail-closed（缺失/容器内部地址拒绝启动，不静默降级）；CORS 本地源判定 urlsplit 精确 host（子串误判消除）；语音连通只能由真实客户端证明（livekit.rtc 连接+数据通道），health 200 不构成语音可用证据 | M9-08「局域网语音连通性与 LiveKit 部署收尾」 | 2026-09-03 |
| 74 | Web 治理与工作台的角色边界：auth/me 披露 role 仅驱动入口渲染（前端隐藏不是安全边界，admin-only 语义全在后端 require_admin，learner 强访 API 403 且页面无泄露提示）；四类草稿端点同构，前端用配置投影（摘要/元数据/详情函数）泛化一个队列组件而非复制四份；审核动作后切「全部」过滤器保持刚审草稿可见（终态确认上下文不消失）；SPA 登录后 AppShell 需随路由重探认证状态（mount 一次探测是 M9-03 遗留缺陷，治理入口可见性依赖它暴露）；首页只做轻聚合（数字+入口），完整工作台留在 /progress，未登录不发会触发 401 强跳的请求 | M10-02「Web 治理与学习工作台整合」 | 2026-09-03 |
| 75 | 浏览器登录态的载体边界：Web 不持有 JWT（localStorage 只保留展示用 username，legacy token 登录后清理），认证用 API 设置的 HttpOnly cookie；SameSite=Lax 是默认 CSRF 边界，`SameSite=None` 必须强制 Secure；CORS 必须精确 allowlist + credentials，不能用 `*` 换便利；Bearer 只保留给 CLI/API 客户端 | M10-03「Web 认证安全升级」 | 2026-09-03 |
| 76 | 生产数据清理必须窄作用域、可计划、可回滚：先只读 inventory，再默认 dry-run；只按显式字面量前缀匹配 learner，admin 跳过；删除集是预收集精确行 ID，行数不一致即回滚；对象存储只删独占 key；系统 seed、普通用户、审计与无归属历史内容不进入自动删除集，留给人工分类 | M10-03「生产数据盘点与验收清理」 | 2026-09-03 |
| 77 | 两类「配置放行面」会随能力升级变成漏洞：CORS 开 allow_credentials 后 `*` 从无害宽松变成任意 Origin+凭据放行（Starlette 会反射 Origin），必须在 Settings 层 fail-closed 拒绝通配符；重建单个 compose 容器必须带上栈原始 AIOS_* env（如 AIOS_WEB_PORT），否则 CORS 端口联动静默丢失、Web 登录跨域失败且服务自身 healthy 不报警 | M10-03「Web 认证安全升级」收尾自查 | 2026-09-03 |
| 78 | 历史数据治理先工具后决策：只读报告必须逐行携带引用证据与确定性建议路径（schema 缺时间戳就如实 null 不编造，以派生引用时间做时间分布）；迁移 CLI 只收精确 ID——未知 ID 整体拒绝（陈旧清单 fail-closed，宁可不干活也不缩小/扩大爆炸半径）、默认 dry-run、事务内 FOR UPDATE 复核行数与行状态、删除前置「导出+回读校验」（JSONL 逐行可解析 + ID 集合精确一致 + 无重复）、被引用数据一律拒绝自动删除（人工处理，不级联删考试）；含生产 ID 的报告/导出文件只允许写 gitignore 目录——判定只看直接父目录名（artifacts/temp）或 `git check-ignore`，Windows `%TEMP%` 是任意路径的祖先，按祖先名放行会让护栏失效 | M10-04 第一切片「历史试卷治理」 | 2026-09-03 |
| 79 | 无外键锚的历史归属治理靠业务 JSON 重构证据链 + 确定性推断边界：引用提取必须防御式解析（结构异常=按无引用处理，不崩溃也不编造）；只有「全部引用资源存在且同属唯一非 NULL owner」才给 assign_owner 建议，其余（无引用/NULL owner/多 owner/资源缺失）一律 manual_review——归属猜错的成本高于人工分摊成本；汇总里多 owner 的引用资源精确计入各自 owner 桶，不做「近似算给第一个 owner」的虚报；新治理面复用既有安全基建（artifacts/temp 路径护栏、事务内 FOR UPDATE 复核、同事务审计），只新增不复制 | M10-04 第三切片「generation/variant 草稿归属治理」 | 2026-09-04 |

## 下一任务

M13 HarmonyOS 后续切片评估（M13-01 只读壳/API/Auth/设置已随 PR #54 合并收口（merge commit `cedf862`，PR run `34132471980` 与 merge 后 main run `34132893106` 四项全绿，证据 `docs/evidence/m13-01-harmony-shell-api-auth/` 随 PR 入库）；M13-02 Home mock 验收工具已随 PR #56 合并（merge commit `0b12531` 本地 git 可验证，PR CI run 回填待后续）；M13-03 Home 地址变更自动刷新已随 **PR #57** 合并（merge commit `529b4d4ade7d172cbc3c4d66bcf0720568bbb9a3`，PR head `b5a60a1` CI 四项 success、merge 后 main run `34157243447` 四项 success）；M13-04 Android USB 物理设备冒烟 harness 已随 **PR #58** 合并（merge commit `029281639ba645742d9ea089b96f2493774b8b68`，PR CI run `34160683530` 与 merge 后 main run `34176554925` 四项 success，真机 18/18 stage 实证，证据 `docs/evidence/m13-04-android-physical-smoke/`）——学习域只读第一切片已由 **M13-05** 随 PR #60 合并收口（merge commit `34d30ec4d9afee15dda037713ab9867f3e33d1f8`，merge 后 main CI 四项 job 全绿），搜索域只读第一切片已由 **M13-06** 随 PR #61 合并收口（merge commit 8d4445a，PR CI run 34218137511 与 merge 后 main CI run 34238561233 四项 success），语音域只读第一切片已由 **M13-07** 随 PR #63 合并交付（merge commit `6c72c75dc3f09e9aeb29f683554f00410102075d`，PR CI run `34252437713` 与 merge 后 main CI run `34253004195` 四项 success；mock 契约 42/42、Android 回归 32 passed、双重独立 assembleHap 复验、模拟器 Stage A/B/C 与最终产物重装复验全通过，证据 `docs/evidence/m13-07-harmony-voice-providers/`）；考试域只读第一切片 **M13-08** 已随 **PR #65** 合并交付（merge commit `31b626926450618468dbe5c10064b6a6eb6f4506`，PR CI run `34284891184` 与 merge 后 main CI run `34285331863` 四项 success，远端功能分支已删除，本地 `47ad110`/`0d295fe` 与远端等价提交 tree 逐字节一致；mock 契约 54/54、全量 tests/android_smoke 295 passed/1 skipped、clean 与 assembleHap 双 exit 0（HAP 418261 bytes、`E8E8E4B1…`）、模拟器正向/错误恢复/URL 变更失效验收通过，证据 `docs/evidence/m13-08-harmony-exam-readonly/`）；HarmonyOS 侧其余候选：治理域只读接入、AGC 签名与发布流程（readiness preflight 第一切片已由 **M13-10** 随 PR #69 合并交付：仅 fail-closed 门禁工具、测试与 `.gitignore` 材料防护，AGC 发布材料与 signingConfigs 接入仍缺位）、真机验证与真实 provider 冒烟；M12 侧 M12-01~06 第一切片与工具链全部收口（M12-06 冒烟 harness 已随 PR #53 合并，merge commit `4cbdfd2`，PR run `34132047633` 与 merge 后 main run `34132434939` 四项全绿），第二切片仍待运维授权评估：真机验证、真实 provider 冒烟、治理写链路/生产接入（含生产后端/生产 DB）等，授权评估前不动工、不虚构进展；M13-06 远端合并与 CI 状态已收口；安全边界沿用——token 不明文落盘、测试不触网（MockWebServer/fake/loopback mock）、lint 无 baseline、占位页不虚构功能）。

生产落地真实证据闭合（与 M12 开发并列的常设待办，等待运维显式授权并按序执行，agent 不虚构生产通过）：① 治理批次——744 张历史卷与 generation/variant NULL 归属草稿的生产执行，运维逐批精确 ID、显式 `--yes`、导出文件留档；② 审计链——按 `0027_audit_chain` 生产迁移 runbook 对主库建链，完成备份、quiesce 审计写入方、upgrade、verify valid exit 0、恢复观察与库外锚定存证；③ 真实 provider 冒烟——云语音/检索/LLM 真实端点与 key 冒烟，并用 provider-smoke-export / provider-smoke-aggregate 导出聚合证据；④ 审批与发布窗口——生产切换批准、回滚预案、发布时间窗与外部 coturn 部署模板评估。硬边界：真实 key、生产连接、`--yes` 生产执行与审批签署均需运维显式授权，agent 不得代行；fixture/production-like 目录的 isolation_fixture/unverified 结论不得改写为生产适用；key 不入库不入码、生产清理不整表删除、Web 不直连 provider、UI 变更必须真实浏览器验收；`production_ready=false` 语义不变。

## 追加：M0 收尾验证（compose 全栈）

- infra/docker-compose.yml：MinIO 增加 healthcheck（mc ready local）
- 实测：postgres / redis / minio 三服务全部 healthy；API 镜像 docker build 成功
- 持久化验收：创建考试与提交 -> docker compose restart postgres -> 数据仍在（exams=8 / submissions=2 可读）
- M0 至此全部完成，进入 M1 Content Ingestion
