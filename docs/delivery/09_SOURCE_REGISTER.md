# 来源登记表

访问与核验日期：2026-08-30（§1–§4）；2026-12-06（§5–§6）  
验证方式：官方站点/官方文档/官方 GitHub 或权威机构页面优先；上传报告仅作候选线索。

## 1. E1 官方开源项目

| 来源 | URL | 核验事实 | 用途 |
|---|---|---|---|
| DeepTutor GitHub | https://github.com/HKUDS/DeepTutor | v1.6.1；Apache-2.0；约 37.9k stars；能力含 lifelong tutoring、Courses、Quiz、Mastery Path、Knowledge Center、LightRAG/GraphRAG 等。 | 学习工作台与 RAG 参考。 |
| DeepTutor Releases | https://github.com/HKUDS/DeepTutor/releases | v1.6.1 发布于 2026-08-30。 | 版本定版。 |
| DeepTutor paper | https://arxiv.org/abs/2604.26962 | 论文入口。 | 方法参考，效果数据按论文实验条件理解。 |
| OpenMAIC GitHub | https://github.com/THU-MAIC/OpenMAIC | v1.0.0；MIT；约 22.9k stars；Agent workbench、durable sessions、材料、20 skills、PostgreSQL、provider-neutral routing。 | 课程生成与会话持久化参考。 |
| OpenMAIC changelog | https://github.com/THU-MAIC/OpenMAIC/blob/main/CHANGELOG.md | 版本历史。 | 版本定版。 |
| LiveKit Agents docs | https://docs.livekit.io/agents/ | realtime voice agents、STT-LLM-TTS、turn detection、interruption、tool use、自托管/云。 | 语音架构。 |
| LiveKit Voice AI quickstart | https://docs.livekit.io/agents/start/voice-ai/ | Python/Node quickstart、pipeline 类型和部署路径。 | 语音实现。 |
| Pipecat | https://github.com/pipecat-ai/pipecat | 开源语音 Agent 框架。 | 备选语音编排。 |
| Qwen3-ASR | https://github.com/QwenLM/Qwen3-ASR | Apache-2.0；streaming 当前仅 vLLM backend。 | 本地 ASR 候选。 |
| FunASR | https://github.com/modelscope/FunASR | MIT；streaming ASR、VAD、标点、说话人分离、OpenAI-compatible/MCP serving。 | 本地 ASR 候选。 |
| CosyVoice | https://github.com/FunAudioLLM/CosyVoice | Apache-2.0；多语言、zero-shot TTS。 | 本地 TTS 候选。 |
| EduStudio | https://github.com/HFUT-LEC/EduStudio | MIT；认知诊断与 Knowledge Tracing。 | Student Model 参考。 |
| pyKT | https://github.com/pykt-team/pykt-toolkit | MIT；深度 KT benchmark/library。 | 离线评测。 |
| FSRS | https://github.com/open-spaced-repetition/fsrs4anki | 开源间隔复习调度。 | 复习排程参考。 |
| OATutor | https://github.com/CAHLR/OATutor | MIT；BKT、自适应选题、提示阶梯；内容库声明 CC BY 4.0。 | ITS 和 Student Model 参考。 |
| OLI Torus | https://github.com/Simon-Initiative/oli-torus | MIT；OLI 下一代课程创作与交付平台。 | Course Runtime 参考。 |
| MinerU | https://github.com/opendatalab/MinerU | PDF/图片/DOCX/PPTX/XLSX 文档解析。 | 解析 adapter。 |
| MinerU license | https://github.com/opendatalab/MinerU/blob/master/LICENSE.md | Apache-2.0 + 商业阈值和在线服务署名附加条款。 | 依赖审批。 |
| Docling | https://github.com/docling-project/docling | MIT；文档转换/RAG。 | 解析 adapter。 |
| olmOCR | https://github.com/allenai/olmocr | Apache-2.0；PDF linearization/OCR。 | 解析 adapter。 |
| Crawl4AI | https://github.com/unclecode/crawl4AI | Apache-2.0；LLM-friendly crawler。 | Search executor。 |
| LightRAG | https://github.com/HKUDS/LightRAG | 开源 graph RAG 框架。 | 概念与证据检索实验候选。 |
| FSRS core | https://github.com/open-spaced-repetition/free-spaced-repetition-scheduler | 跨端 FSRS 调度算法库。 | 复习排程实现候选。 |
| Open edX Platform | https://github.com/openedx/openedx-platform | 开源在线学习创作与交付平台。 | LMS/CMS 结构参照。 |

## 2. E1/E2 课程与教学资源

| 来源 | URL | 核验状态 | 授权注意 |
|---|---|---|---|
| MIT OpenCourseWare | https://ocw.mit.edu/ | 免费讲义、作业、考试、视频，无需注册。 | 默认 CC BY-NC-SA 4.0，AI training 有额外限制。 |
| MIT OCW Terms | https://ocw.mit.edu/pages/privacy-and-terms-of-use/ | 许可条款入口。 | 不作为自由商用数据集。 |
| CMU OLI | https://oli.cmu.edu/ | learning by doing、即时反馈、学习目标。 | 页面声明 CC BY-NC-SA 4.0。 |
| CMU OLI About | https://oli.cmu.edu/about/ | 学习科学、数据驱动课程改进。 | 方法参照。 |
| Stanford CS224N | https://web.stanford.edu/class/cs224n/ | 课程站、schedule、assignments。 | 按课程条款使用。 |
| Harvard CS50x 2026 | https://cs50.harvard.edu/x/ | 2026 课程与 problem sets。 | 学术诚实和再使用限制需保留。 |
| Berkeley CS61A | https://cs61a.org/ | 公开课程材料。 | 按学期条款确认。 |
| Open Yale Courses | https://oyc.yale.edu/ | 公开课程资源。 | 按页面条款确认。 |
| OpenStax | https://openstax.org/ | 免费开放教材。 | CC BY-NC-SA 4.0。 |
| OpenStax licensing | https://help.openstax.org/s/article/Licensing-information-of-OpenStax-textbooks | 官方帮助页确认教材库使用 CC BY-NC-SA 4.0。 | OER 导入授权。 |
| OER Commons | https://www.oercommons.org/ | 公共 OER 数字图书馆。 | 资源授权逐项确认。 |
| OER Commons usage rights | https://help.oercommons.org/support/solutions/articles/42000046845-usage-rights | 官方说明资源可能为 public domain 或开放授权。 | OER 检索。 |
| The Open University OpenLearn | https://www.open.edu/openlearn/free-courses | 免费短课程和学习资源。 | 课程条款逐项确认。 |
| Open University OER page | https://university.open.ac.uk/open-educational-resources/openlearn/free-courses | 官方说明 OpenLearn 包含大量免费课程。 | OER 发现。 |
| TU Delft OCW | https://ocw.tudelft.nl/ | 免费大学课程材料。 | TU Delft 教学支持页说明 CC BY-NC-SA。 |
| University of Oxford Podcasts | https://podcasts.ox.ac.uk/open | Oxford 公开 OER/Podcast 入口。 | 单项 Creative Commons 条款确认。 |
| Cambridge PACE | https://www.pace.cam.ac.uk/course-type/short-online-courses | Cambridge 官方继续教育在线课程入口。 | 申请、付费和课程条款决定导入边界。 |
| Stanford Online free courses | https://online.stanford.edu/free-courses | 官方免费课程列表。 | 西方名校课程源。 |
| 国家高等教育智慧教育平台 | https://higher.smartedu.cn/ | 中国高校课程平台。 | 不推断课程内容可批量再分发。 |
| HKU Online Learning | https://tl.hku.hk/hkuonline/ | 官方页面：40+ MOOC、5 个 Professional Certificate，入口为 edX/Coursera。 | HKU 官方课程发现。 |
| HKU ExamBase FAQ | https://lib.hku.hk/FAQ/Research/index.html | HKU past examination papers 全文入口。 | 存在访问限制，不能绕权抓取。 |
| HKU ExamBase LibGuide | https://libguides.lib.hku.hk/c.php?g=766114&p=5501362 | 覆盖 1985 至今的部分试卷。 | 受限资源仅链接。 |
| HKU-MATH-Notes | https://github.com/Liu-Zhonglin/HKU-MATH-Notes | 社区课程资料仓库。 | 不代表学校授权。 |
| Tsinghua MOOC Platform | https://www.tsinghua.edu.cn/en/Admissions/Online_Education/MOOC_Platform.htm | 官方页面：XuetangX 由清华发起。 | 清华课程入口。 |
| XuetangX | https://www.xuetangx.com/ | MOOC 平台。 | 按平台条款链接或学习。 |
| HKUST CEI MOOC | https://cei.hkust.edu.hk/en-hk/education-innovation/mooc | HKUST CEI 官方 MOOC 页面。 | HKUST 课程发现。 |
| 中国大学 MOOC | https://www.icourse163.org/ | 中国 MOOC 聚合平台。 | 正文与习题按平台条款处理。 |
| PKU Global Open Courses | https://www.oir.pku.edu.cn/goc/Application1/Global_Open_Courses1.htm | 2026 Fall 申请制全球开放课程。 | 北大官方课程线索。 |
| PKU Online Courses | https://english.pku.edu.cn/admissions.html | 官方导航含 Coursera、edX、MOOC 和 Global Open Courses。 | 北大课程发现入口。 |
| lib-pku | https://github.com/lib-pku/libpku | 社区维护北大课程资料。 | 仅线索，不默认导入。 |
| REKCARC-TSC-UHT | https://github.com/PKUanonym/REKCARC-TSC-UHT | 社区维护清华计算机课程攻略。 | 仅线索，不默认导入。 |
| USTC-Course | https://github.com/USTC-Resource/USTC-Course | 社区维护中科大课程资源。 | 仅线索，不默认导入。 |

## 3. E1/E2 产品与方法

| 来源 | URL | 核验状态 | 吸收点 |
|---|---|---|---|
| OpenAI Study Mode | https://help.openai.com/en/articles/11780217-using-study-mode-in-chatgpt | 官方帮助中心。 | 分步引导、提问和思考，不直接给答案。 |
| OpenAI Study Mode 发布页 | https://openai.com/index/chatgpt-study-mode/ | 官方公告。 | 学习体验设计。 |
| Google LearnLM | https://cloud.google.com/solutions/learnlm | 官方产品页。 | 学习科学原则。 |
| LearnLM paper | https://arxiv.org/abs/2412.16429 | 论文。 | 评测与教学原则。 |
| Khanmigo | https://www.khanmigo.ai/ | 官方产品页。 | AI tutor 产品形态。 |
| Khan Academy 2026 blog | https://blog.khanacademy.org/how-khan-academy-is-building-a-better-ai-tutor-our-most-recent-learnings/ | 官方博客。 | 学生历史进入导师上下文。 |

## 4. 上传材料

| 文件 | 用途 | 处理 |
|---|---|---|
| `ChatGPT调研.docx` | 设计线索。 | 已提取；未核验事实不进入定版。 |
| `deepseek调研.docx` | 候选项目线索。 | 已提取；多处许可证/归属与官方不一致，以 E1 为准。 |
| `Gemini AI调研.docx` | 语音与架构线索。 | 已提取；固定延迟和硬件结论不进入定版。 |
| `mimo AI调研.docx` | 多智能体与语音线索。 | 已提取；未核验产品事实不进入定版。 |
| `豆包 调研.docx` | 三合一功能拆解。 | 已提取；项目能力描述按官方仓库重核。 |
| `千问调研：AI智能体学习助手调研.docx` | 双模语音和知识库。 | 已提取；商业指标不进入定版。 |
| `心流AI调研.docx` | 考试与检索流程。 | 已提取；绕权爬取策略剔除。 |
| `元宝调研：辅助学习AI智能体OS深度调研与实施方案.md` | 受控学习中枢和状态机。 | 作为 v1 设计输入。 |
| `AI_Learning_OS_2026_FINAL_DESIGN.md` | v1 长文草案。 | 已由 docs v2 拆分替代。 |
| `www.grok-sandbox.com.txt` | 无有效内容。 | 不作为依据。 |

## 5. K12 开放课程与教学资源（2026-12-06）

每行都读过官方许可页、条款页或官方仓库。标「复核」的行由维护者当天再次读取确认；其余行由调研代理读取官方页后记录。对应的入库建议初值见 `10_COURSE_SOURCE_SEEDS.md` 附录 A。

| 来源 | URL | 核验事实 | 授权注意 |
|---|---|---|---|
| 国家中小学智慧教育平台 | https://basic.smartedu.cn/ | 教育部教育技术与资源发展中心（中央电化教育馆）主办，小初高全学段。 | 需登录；协议禁止商用、禁止自动程序获取内容、禁止未经授权公开展示；没有授权下载与再分发。 |
| 智慧教育平台用户协议 | `https://api.ykt.cbern.com.cn/zxx/agreement/smartedu/用户协议.html` | 原文：「未经我们及他人（如涉及）事先明确书面许可，自行或委托他人以任何方式（包括但不限于机器人软件、蜘蛛软件、爬虫软件等任何自动程序、脚本、软件）获取本平台的服务、内容、数据」。 | 只收录入口与公开元数据。 |
| Khan Academy 内容使用帮助 | https://support.khanacademy.org/hc/en-us/articles/202262954 | 内容为 CC BY-NC-SA；须署名并附「All Khan Academy content is available for free at (www.khanacademy.org)」。 | 非商业分享与改编可以；平台本身不对外授权。 |
| Khan Academy 条款说明 | https://support.khanacademy.org/hc/en-us/articles/42929097425037 | 「You may only use our Services for personal, non-commercial use」；禁止抓取；禁止用其内容或数据训练、测试 AI 模型。 | 只链接、不做自动抓取。中文站 `zh.khanacademy.org` 存在，覆盖范围未确认。 |
| CK-12 Terms of Use | https://info.ck12.org/terms-of-use-2013 | 「CK-12 content is released under Creative Commons Attribution-Noncommercial 3.0 Unported (CC BY-NC) License」。 | 商用须另签许可；图库照片不得再分发。 |
| PhET Licensing（复核） | https://phet.colorado.edu/en/licensing | 「all commercial use of PhET simulations requires a commercial license from the University of Colorado Boulder」；教学非商业使用免费；署名「Simulation by PhET Interactive Simulations, University of Colorado Boulder, licensed under CC BY-NC 4.0 (https://phet.colorado.edu)」。 | PhET 名称与 Logo 用于推广须另行许可。 |
| PhET 历史版模拟协议 | 官方 Historical Software Agreement 页（自 Licensing 页「Full Text Agreements」进入） | 调研记录：2026-03-29 之前发布的模拟为 CC BY 4.0，可商用；之后发布的为 CC BY-NC 4.0。 | 入库前逐个模拟程序核对所属版本。 |
| phetsims/scenery（复核） | https://github.com/phetsims/scenery | MIT。 | 代码许可，不代表模拟内容的许可。 |
| CS Unplugged About | https://csunplugged.org/en/about/ | 「they are released under a Creative Commons Attribution-ShareAlike licence, so you can copy, share and modify the material」（CC BY-SA 4.0）。 | 含商用，须署名、相同方式共享。 |
| CS Unplugged 简体中文 | https://csunplugged.org/zh-hans/ | 官方简体中文版存在。 | 翻译完成度未确认。 |
| Illustrative Mathematics Licensing（复核） | https://illustrativemathematics.org/licensing/ | 「Commercial and non-commercial uses are licensed under CC BY 4.0… No license is required from IM」；「Non-commercial uses are licensed under CC BY-NC 4.0」；v.360 商用须 Restricted Use License。 | IM 注册商标不在 CC 范围内。 |
| Open Up Resources Licensing Questions | https://www.openupresources.org/help-support/licensing-questions | OUR 6–8 Math 第 1、2 版等为 CC BY 4.0；第 3 版、K–5 Math 等为 CC BY-NC 4.0；单元评估「do not fall under the Creative Commons License… All rights reserved」。 | 再分发须逐页标注「Download at openupresources.org」。 |
| Scratch Foundation GitHub（复核） | https://github.com/scratchfoundation | `scratch-gui`、`scratch-vm`、`scratch-desktop` 为 AGPL-3.0，`scratch-blocks` 为 Apache-2.0。 | 自建须遵守 AGPL；商标指南限制第三方命名与推广。 |
| Scratch Terms of Service | https://mitscratch.freshdesk.com/en/support/solutions/articles/4000219182 | 调研记录：服务仅限个人非商业使用；其他用户的用户项目仅获个人使用许可。 | 网站内容不入库。 |
| Wikimedia Commons Licensing | https://commons.wikimedia.org/wiki/Commons:Licensing | 「Wikimedia Commons only accepts free content」；逐项自由许可或公有领域。 | 每个文件按其页面标注的许可与署名要求处理。 |
| 国家开放大学终身教育平台 / 学堂在线 | https://le.ouchn.cn/ 、https://www.xuetangx.com/ | 两站可访问；许可条款页为脚本渲染，未能读取。 | 未确认，进人工审核队列。 |

## 6. 参考项目与工具（2026-12-06）

用户 2026-12-06 提出的参考清单，逐项核实后的结论。标「复核」的行经 GitHub API 再次确认许可证、star 数与最近推送日期。

| 来源 | URL | 核验事实 | 吸收点与边界 |
|---|---|---|---|
| 小马错题本（fork） | https://github.com/margrop/wrong-notebook | MIT（复核）；735 stars；最近推送 2026-12-06；Next.js 16 + React 19 + SQLite。 | 拍照识题走云端多模态模型（自带 Key）；艾宾浩斯固定间隔 1、2、4、7、15、30 天；组卷打印（A/B 卷、答案页开关、存 PDF）；导出 JSON / Excel / Word。 |
| 小马错题本（原仓库） | https://github.com/wttwins/wrong-notebook | 没有 LICENSE 文件（复核）；893 stars；最近推送 2026-11-06。 | 只作功能参考，不复用代码。 |
| DeepStudent | https://github.com/helixnow/deep-student | AGPL-3.0（复核）；489 stars；最近推送 2026-12-06；Electron + React。 | 自带 Key 接 15 个模型渠道与本地 Ollama；本地优先（SQLite + LanceDB）；教材阅读带标注与出处回跳；FSRS-6 间隔复习，`.apkg` 双向导入导出；13 种题型 9 种练习模式；作文按 10 种量规批改。 |
| Umi-OCR | https://github.com/hiroi-sora/Umi-OCR | MIT（复核）；49,265 stars；最近推送 2025-11-20。 | 完全离线，内置 PaddleOCR-json 与 RapidOCR-json，提供 HTTP 接口。砚席的扫描件解析链用的就是同一引擎家族（RapidOCR）。 |
| LeechBlock NG | https://github.com/proginosko/LeechBlockNG | MPL-2.0（复核）；1,109 stars；Firefox / Chrome / Edge 扩展。 | 站点分组、按时段与时长屏蔽、锁定模式、密码保护；官方声明不适用于家长控制。 |
| Anki | https://github.com/ankitects/anki | 桌面端 AGPL-3.0-or-later（LICENSE 原文含 BSD-3 例外条款，GitHub API 无法自动归类）；33,290 stars；最近推送 2026-12-05。 | 同步服务器开源、可自建，但同步协议不是稳定接口；收藏文件 `.anki2` 是 SQLite。 |
| py-fsrs | https://github.com/open-spaced-repetition/py-fsrs | MIT（复核）；544 stars；最近推送 2026-11-29。 | 砚席的 FSRS 复习适配层用的就是它；错题本的状态判定走 FSRS-lite 重放，与复习队列同一口径。 |
| Scratch 3.0 源代码 | https://github.com/scratchfoundation | 见 §5。 | 图形化编程启蒙的参照；AGPL 与商标限制决定了只能自建、不能借名。 |
| Python | https://github.com/python/cpython | 仓库 LICENSE 为 PSF License Version 2（GitHub API 无法自动归类）。 | 编程学习入门语言。 |
| VS Code | https://github.com/microsoft/vscode | 源码 MIT（复核）。 | 微软官方发行的二进制按微软软件许可条款，不等同开源许可；VSCodium 是 MIT 许可的构建。 |
| AIMistakeTracker | https://apps.microsoft.com/detail/9nd05z0wmq3n | 只找到 Microsoft Store 页面；没有官网、公开仓库或许可声明。 | 未确认，不列为参考。 |
| PotPlayer | https://potplayer.tv | 闭源免费软件；EULA：未经许可不得用于商业服务，禁止再分发与逆向。 | 非开源。 |
| VLC | https://www.videolan.org/vlc/ | 官方法律页写明 GNU GPL v2。 | 开源。 |
| 豆包 / 讯飞星火 PC 版 | https://www.doubao.com/download/desktop 、https://xinghuo.xfyun.cn/desk | 专有免费客户端，非开源。 | — |
| Windows 家庭安全 | https://www.microsoft.com/en-us/microsoft-365/family-safety | 随 Microsoft 账户免费，内置；网页过滤要求用 Edge；免费与订阅的边界官方页未逐项列明。 | 系统自带的家长管控。 |
| Cold Turkey | https://getcoldturkey.com | 非开源；有免费版，Pro 为一次性买断。 | 更正：它不是开源软件。 |
| FocusOn | — | 找不到可与「桌面管控工具」对应的权威项目。 | 更正：从参考清单中剔除。 |
