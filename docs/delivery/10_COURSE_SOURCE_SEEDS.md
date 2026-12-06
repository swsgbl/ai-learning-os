# 课程与真题来源种子 v2.3

日期：2026-12-06（v2.2 为 2026-08-30）  
用途：Search Service / Source Registry 的初始种子，不等于内容再分发白名单。实际导入仍必须逐项执行 robots、访问控制、许可条款和人工复核。

> v2.3 变更：新增附录 A「K12 开放课程与教学资源」，每一行都读过官方许可页或条款页。正文 §1–§6 的编号与内容未动（`app/domain/license.py` 的注释引用 §6.3 / §6.4）。

## 1. 来源分层

| Tier | 定义 | 默认动作 |
|---|---|---|
| S | 学校、院系、图书馆、出版社或项目官方入口。 | 优先收录目录、链接、公开元数据和官方说明。 |
| A | OpenStax、OER Commons、OpenLearn 等明确 OER 平台，或官方开放教材。 | 读取具体许可后进入私有学习库。 |
| B | 课程平台、MOOC、edX/Coursera 等官方聚合页。 | 收录课程入口；正文、视频和习题按平台条款处理。 |
| C | 社区仓库、攻略、笔记、转载站。 | 仅作发现线索，不默认导入或再分发。 |
| U | 未识别来源。 | 只保留 URL 和摘要线索，进入人工审核。 |

## 2. 中国大陆与香港官方入口

| 来源 | URL | 初始状态 | 用途 |
|---|---|---|---|
| 国家高等教育智慧教育平台 | https://higher.smartedu.cn/ | S / platform terms | 中国高校课程目录和官方入口发现。 |
| 清华 MOOC Platform | https://www.tsinghua.edu.cn/en/Admissions/Online_Education/MOOC_Platform.htm | S / platform terms | 清华课程与 XuetangX 入口。 |
| XuetangX | https://www.xuetangx.com/ | B / platform terms | 清华发起的 MOOC 聚合平台。 |
| 北大 Global Open Courses | https://www.oir.pku.edu.cn/goc/Application1/Global_Open_Courses1.htm | S / application terms | 北大全球开放课程目录。 |
| 北大英文官网在线课程导航 | https://english.pku.edu.cn/admissions.html | S / navigation | edX、Coursera、MOOC 与官方课程入口发现。 |
| HKU Online Learning | https://tl.hku.hk/hkuonline/ | S / platform terms | HKU 官方 MOOC 与证书课程入口。 |
| HKU ExamBase FAQ | https://lib.hku.hk/FAQ/Research/index.html | S / access controlled | 只提供授权入口与使用说明，不绕权抓取。 |
| HKU ExamBase LibGuide | https://libguides.lib.hku.hk/c.php?g=766114&p=5501362 | S / access controlled | 部分历年试卷的官方图书馆入口。 |
| HKUST CEI MOOC | https://cei.hkust.edu.hk/en-hk/education-innovation/mooc | S / platform terms | HKUST 官方 MOOC 入口。 |
| 中国大学 MOOC | https://www.icourse163.org/ | B / platform terms | 国内课程发现入口，正文按平台条款处理。 |

## 3. 西方大学与 OER 官方入口

| 来源 | URL | 初始状态 | 用途 |
|---|---|---|---|
| MIT OpenCourseWare | https://ocw.mit.edu/ | S / CC BY-NC-SA + AI terms | 讲义、作业、考试、视频和课程结构。 |
| CMU OLI | https://oli.cmu.edu/ | S / page license | Learning-by-doing、即时反馈和学习目标设计。 |
| Stanford Online free courses | https://online.stanford.edu/free-courses | S / course terms | 免费课程目录。 |
| Stanford CS224N | https://web.stanford.edu/class/cs224n/ | S / course terms | AI 课程 schedule 与 assignments。 |
| Harvard CS50x | https://cs50.harvard.edu/x/ | S / course terms | 编程课程和 problem sets。 |
| Berkeley CS61A | https://cs61a.org/ | S / course terms | CS 基础课公开材料。 |
| Open Yale Courses | https://oyc.yale.edu/ | S / page terms | 公开讲座与课程资源。 |
| OpenStax | https://openstax.org/ | A / CC BY-NC-SA 4.0 | 开放教材与章节结构。 |
| OER Commons | https://www.oercommons.org/ | A / per-item license | OER 资源检索与逐项许可识别。 |
| The Open University OpenLearn | https://www.open.edu/openlearn/free-courses | A / per-course terms | 免费短课程与学习单元。 |
| TU Delft OCW | https://ocw.tudelft.nl/ | A / CC BY-NC-SA | 欧洲大学课程材料。 |
| University of Oxford Podcasts | https://podcasts.ox.ac.uk/open | A / CC per-item | 公开讲座和 OER 音频。 |
| Cambridge PACE short online courses | https://www.pace.cam.ac.uk/course-type/short-online-courses | S / enrollment terms | 继续教育课程入口。 |

## 4. 开源课程与技术课程

| 来源 | URL | 初始状态 | 用途 |
|---|---|---|---|
| Microsoft Generative AI for Beginners | https://microsoft.github.io/generative-ai-for-beginners/ | S / repository license | GenAI 基础课程结构和练习。 |
| Microsoft AI for Beginners | https://microsoft.github.io/AI-For-Beginners/ | S / repository license | AI 基础课程和测验样例。 |
| Open edX | https://openedx.org/ | S / open source | LMS/CMS 结构、课程对象和学习活动参照。 |
| LearnHouse | https://github.com/learnhouse/learnhouse | S / repository license | 开源课程平台与 AI 交互元素参照。 |
| Microsoft AI course repository | https://github.com/microsoft/AI-For-Beginners | S / repository license | 课程源码与课件结构。 |

## 5. 平台与搜索扩展

| 来源 | URL | 用途 | 边界 |
|---|---|---|---|
| edX | https://www.edx.org/ | 大学课程聚合发现。 | 不缓存受限课程正文。 |
| Coursera | https://www.coursera.org/ | 大学课程聚合发现。 | 审计权限与平台条款由用户持有。 |
| Class Central | https://www.classcentral.com/ | 课程元数据线索。 | C 级线索，需回链官方来源。 |
| GitHub | https://github.com/ | 课程仓库、讲义、实验和开源项目发现。 | 仓库 license 不覆盖内嵌教材和第三方材料。 |
| arXiv | https://arxiv.org/ | 论文、教程和方法线索。 | 引用与再分发按 license 和页面条款。 |

## 6. 种子源解析规则

1. 每个来源先落 `Source`，记录 `tier`、`access_state`、`license_state`、`robots_policy`、`rate_limit` 和 `last_verified_at`。
2. 课程目录和公开元数据可先索引；正文、视频字幕、习题、答案和试卷必须单独判定。
3. `ACCESS_CONTROLLED` 只返回入口、图书馆说明或用户已授权内容，不保存正文。
4. `UNKNOWN` 只允许出现在人工审核队列，不得进入公共复用池。
5. 搜索结果排序必须优先官方域名，其次 OER，再平台，最后社区线索。
6. 每个导入对象保留原 URL、retrieved_at、license text URL、content hash 和派生关系。

## 附录 A. K12 开放课程与教学资源（2026-12-06 核验）

`license_state` 是入库的**建议初值**（取值同 `app/domain/license.py`），不是再分发白名单——导入前仍按 §6 规则逐项执行 robots、访问控制、许可条款和人工复核。核验事实、条款原文出处与未确认事项见 `09_SOURCE_REGISTER.md` §5。

| 来源 | URL | 初始状态 | 用途与边界 |
|---|---|---|---|
| 国家中小学智慧教育平台 | https://basic.smartedu.cn/ | S / `ACCESS_CONTROLLED` | 小初高全学段教材与课程的官方入口，只收录入口与公开元数据。用户协议禁止商用、禁止用爬虫等自动程序获取内容、禁止未经授权公开展示；协议没有授权下载与再分发。不抓取、不缓存正文。 |
| Khan Academy（中文站 `zh.khanacademy.org`） | https://www.khanacademy.org/ | B / `RESTRICTED_NON_COMMERCIAL` | 数学、科学、经济、编程的讲解与练习。内容为 CC BY-NC-SA，须署名并标注「All Khan Academy content is available for free at (www.khanacademy.org)」；条款限个人非商业使用，禁止抓取，禁止用其内容或数据训练、测试 AI 模型。只做链接与用户手动导入，不做自动抓取。中文站覆盖范围未确认。 |
| CK-12 | https://www.ck12.org/ | A / `RESTRICTED_NON_COMMERCIAL` | 数学、科学 FlexBook 与练习。官方条款：CC BY-NC 3.0 Unported，禁止商用；站内图库照片（Shutterstock / Getty）不得再分发。英文为主。 |
| PhET Interactive Simulations | https://phet.colorado.edu/ | A / `RESTRICTED_NON_COMMERCIAL`（历史版 `OPEN_LICENSE`） | 物理、化学、生物、数学的交互模拟。教学非商业使用免费；商用须向科罗拉多大学购买许可；署名格式为「Simulation by PhET Interactive Simulations, University of Colorado Boulder, licensed under CC BY-NC 4.0 (https://phet.colorado.edu)」；PhET 名称与 Logo 用于推广须另行许可。历史版模拟为 CC BY 4.0（见登记表 §5，入库前逐个核对所属版本）。代码仓库（如 `phetsims/scenery`）为 MIT。含中文界面与翻译。 |
| CS Unplugged（简体中文站 `csunplugged.org/zh-hans/`） | https://csunplugged.org/ | A / `OPEN_LICENSE` | 不插电的计算思维活动。官方 About 页：活动以 CC BY-SA 4.0 发布，可复制、分享、修改，含商用，须署名并以相同方式共享。中文版翻译完成度未确认。 |
| Illustrative Mathematics | https://illustrativemathematics.org/licensing/ | A / `OPEN_LICENSE`（v.360 为 `RESTRICTED_NON_COMMERCIAL`） | K–12 数学课程。IM K–12 Math（第一版）：商用与非商用均为 CC BY 4.0，须署名；IM v.360：仅非商用 CC BY-NC 4.0，商用须 Restricted Use License。IM 名称与 Logo 是注册商标，不在 CC 范围内。英文。 |
| Open Up Resources | https://www.openupresources.org/help-support/licensing-questions | A / `OPEN_LICENSE`（部分版本 `RESTRICTED_NON_COMMERCIAL`） | K–12 数学与英语语言艺术课程。OUR 6–8 Math 第 1、2 版，EL Education K–5 语言艺术 2017 版，Odell 高中读写数字版：CC BY 4.0。OUR 6–8 Math 第 3 版、K–5 Math、高中数学、Bookworms K–5 等：CC BY-NC 4.0。各单元评估题不在 CC 范围内（保留所有权利）。再分发须逐页标注「Download at openupresources.org」。英文。 |
| Scratch（源代码） | https://github.com/scratchfoundation | S / `OPEN_LICENSE`（注意 AGPL 义务） | `scratch-gui`、`scratch-vm`、`scratch-render`、`scratch-desktop` 为 AGPL-3.0，`scratch-blocks` 为 Apache-2.0。自建或 fork 须遵守 AGPL；Scratch 名称与角色形象是商标，第三方产品不得用来命名或推广，fork 须标注不是官方产品。Scratch 网站上的用户项目按现行服务条款仅供个人使用，不入库。 |
| Wikimedia Commons / Wikibooks | https://commons.wikimedia.org/ 、https://www.wikibooks.org/ | A / `OPEN_LICENSE`（逐项） | 自由许可的图片、音频与教科书。Commons 只收录自由许可或公有领域的内容；文字与教科书为 CC BY-SA 4.0，结构化数据为 CC0。每份文件按其页面标注的许可与署名要求处理（含商用）。中文 K12 成体系的内容少。 |
| 国家开放大学终身教育平台 / 学堂在线 | https://le.ouchn.cn/ 、https://www.xuetangx.com/ | U / `UNKNOWN` | 两站可访问，但许可条款页未能读取。只进人工审核队列，不列为开放许可来源。 |

导入口径：

- **可进私有学习库（正文）**：CC BY、CC BY-SA、CC0 的来源——CS Unplugged、Wikimedia、IM 第一版、Open Up Resources 的 CC BY 4.0 版本。CC BY-NC 的来源只在砚席保持非商用且逐项署名时可用。
- **只做入口**：国家中小学智慧教育平台（禁止抓取）、Khan Academy（禁止抓取与 AI 训练）。
- **许可会变**：PhET、Illustrative Mathematics、Open Up Resources 都在 2024–2026 年对新版本收紧过许可。`last_verified_at` 超过 180 天的来源必须重核后再导入。
