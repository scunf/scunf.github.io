---
title: 我的小项目们
layout: projects
projects:
  ai:
    title: AI 与桌面
    emoji: 🛰️
    collection:
      - name: 岛仔 Daozai
        emoji: 🏝️
        color: '#6d28d9'
        desc: Rust + egui 的 Windows 桌面信息岛。在原作者版本上新增 AI 对话、本地语音唤醒、附件与设置。
        textColor: white
        github: https://github.com/wusi321/xiaotang-daozai
        url: /posts/liucunfu-portfolio#project-9
        badge: 二次开发
        fork: true
        lang: Rust · egui
        stars: 5
        featured: true
      - name: dsh-voice-wake
        emoji: 🎙️
        color: '#0ea5e9'
        desc: DeepSeek Harness 的 Windows 本地语音唤醒输入插件，KWS + SenseVoice + VAD，完全本地。
        textColor: white
        github: https://github.com/wusi321/dsh-voice-wake
        url: /posts/liucunfu-portfolio#project-10
        lang: Python
        stars: 1
        featured: true
      - name: Orange Pi AI 运维台
        emoji: 🍊
        color: '#f97316'
        desc: Orange Pi AI Pro 8T 本地 Web 运维台：串口 + SSH、NPU/ROS2 诊断、WiFi/PWM 风扇与 REST/SSE API。
        textColor: white
        github: https://github.com/wusi321/orangepi-ops-console
        url: /posts/liucunfu-portfolio#project-11
        lang: Python
        stars: 1
        featured: true
      - name: DeepSeek Harness Linux 桌面端
        emoji: 🐧
        color: '#334155'
        desc: 把 DeepSeek Harness 的完整桌面体验带到 Linux：AppImage 与 .deb 安装包，内置完整运行时与可复现构建。
        textColor: white
        github: https://github.com/wusi321/dsh_for_linux
        url: /posts/liucunfu-portfolio#project-12
        badge: NEW
        lang: Shell · Electron
        stars: 1
      - name: DSH 语音助手
        emoji: 🗣️
        color: '#7c3aed'
        desc: 跨平台、本地优先的 DSH 语音助手：连续对话、语音打断与桌宠联动（实验性）。
        textColor: white
        github: https://github.com/wusi321/dsh-voice-assistant
        lang: Python
      - name: dsh-stm32
        emoji: 🔧
        color: '#0891b2'
        desc: DSH 的 STM32 全流程插件：环境探测、.ioc、生成工程、编译、烧录与调试。
        textColor: white
        github: https://github.com/wusi321/dsh-stm32
        fork: true
        lang: DSH 插件
  robots:
    title: 机器人与比赛
    emoji: 🤖
    collection:
      - name: robocon 四足机器人
        emoji: ❄️
        color: '#4ddb88ff'
        desc: robocon 四足机器人
        textColor: white
        github: https://github.com/wusi321/robocon
        url: /project/robocon
      - name: 16DOF 轮足仿真
        emoji: 🦿
        color: '#0891b2'
        desc: 基于 MuJoCo 和 mjlab 的轮足机器人强化学习与 Sim2Sim 工程。
        textColor: white
        github: https://github.com/wusi321/RC_Legged_Training_Simulation
        url: /project/rc-legged-training-simulation
        lang: Python
        stars: 6
      - name: WheelLeg 全栈考核
        emoji: 🛞
        color: '#7c3aed'
        desc: 覆盖 CAD、ROS 2、控制器、MCU、CAN 和视觉的机器人综合工程。
        textColor: white
        github: https://github.com/wusi321/WheelLeg-FullStack-Challenge
        url: /project/wheelleg-fullstack-challenge
        lang: Python
        stars: 3
      - name: 2026 电赛 H 题
        emoji: ⚖️
        color: '#ea580c'
        desc: MaixCAM、MSPM0G3507 和 Web 调参台组成的车载平衡滚球系统。
        textColor: white
        github: https://github.com/wusi321/2026-H-TI
        url: /project/2026-h-ti
        lang: C
        stars: 3
      - name: AEPD
        emoji: 🔌
        color: '#dc2626'
        desc: 面向 AI Agent 的嵌入式 Linux、MCU 与硬件控制平台设计。
        textColor: white
        github: https://github.com/wusi321/AEPD
        url: /project/aepd
        lang: Python
        stars: 1
      - name: Agent Robot Framework
        emoji: 🤖
        color: '#0284c7'
        desc: Hermes Agent、Robot API 与 STM32 Runtime 组成的机器人中间件。
        textColor: white
        github: https://github.com/wusi321/AgentRobotFramework
        url: /project/agent-robot-framework
        lang: Python
      - name: Robot Hermes Skill
        emoji: 🐕
        color: '#9333ea'
        desc: 面向 8DOF 四足机器人的分层 Skill 与实时控制框架。
        textColor: white
        github: https://github.com/wusi321/RobotHermesSkill
        url: /project/robot-hermes-skill
        lang: Python
      - name: 软件杯目标检测
        emoji: 🎯
        color: '#16a34a'
        desc: 基于 PP-YOLOE 的电池、电路板和火焰目标检测训练工程。
        textColor: white
        github: https://github.com/wusi321/ruanjianbei
        url: /project/software-cup-object-detection
        lang: Python
        stars: 1
      - name: 软件杯火灾检测
        emoji: 🔥
        color: '#b91c1c'
        desc: 火灾检测数据清洗、标注转换、训练和推理分析工具集。
        textColor: white
        github: https://github.com/wusi321/ruanjianAB
        url: /project/software-cup-fire-detection
        lang: Python
      - name: Robot Viewer
        emoji: 🤖
        color: '#0a84ff'
        desc: 基于 Three.js 的机器人模型 3D 查看器，支持 URDF/Xacro/MJCF/USD 格式。
        textColor: white
        github: https://github.com/fan-ziqi/robot_viewer
        url: /project/robot_viewer
  tools:
    title: 工具与教程
    emoji: 🧰
    collection:
      - name: AUPT
        emoji: 📦
        color: '#ff6b35'
        desc: 统一 Linux 包管理调度工具，自动识别发行版并选择最优包管理器。
        textColor: white
        github: https://github.com/wusi321/aupt
        url: /project/aupt
        lang: Python
        stars: 1
      - name: wusiOS
        emoji: 🧠
        color: '#2563eb'
        desc: 面向本地 CLI Agent 的任务编排、终端托管与验证控制平面。
        textColor: white
        github: https://github.com/wusi321/AgentOS
        url: /project/agentos
        lang: TypeScript
      - name: Ollama 本地 Agent
        emoji: 🧠
        color: '#059669'
        desc: 基于 Ollama 的本地对话、文件阅读、代码和图片分析实验。
        textColor: white
        github: https://github.com/wusi321/ollama_ai
        url: /project/ollama-ai
        lang: Python
      - name: ExamGuard
        emoji: 🛡️
        color: '#475569'
        desc: 局域网考试监控系统的协议、客户端和逆向分析整理。
        textColor: white
        github: https://github.com/wusi321/ExamGuard
        url: /project/examguard
      - name: SolidWorks 设计集
        emoji: 🧩
        color: '#0f766e'
        desc: SolidWorks 零件、装配体、3D 打印文件和自动化导出工具。
        textColor: white
        github: https://github.com/wusi321/myswwork
        url: /project/solidworks-design-collection
      - name: Kali Tools
        emoji: 🔐
        color: '#1e293b'
        desc: Kali Linux 安全工具分类速查手册与 Codex skill。
        textColor: white
        github: https://github.com/wusi321/kali-tools
        url: /project/kali-tools-reference
      - name: 基于 Hexo 的个人博客搭建
        emoji: 🥘
        desc: 手把手教你搭建一个基于 Hexo 的个人博客
        color: '#16a34a'
        textColor: white
        url: https://wusi321.github.io/2026/01/16/%E4%B8%AA%E4%BA%BA%E5%8D%9A%E5%AE%A2/
      - name: AI 提示词
        emoji: 🧧
        desc: 科学的 AI 提示词
        color: '#44f3ffff'
        textColor: white
        gradient: false
        url: https://wusi321.github.io/2026/01/16/%E6%8F%90%E7%A4%BA%E8%AF%8D-%E4%B8%8Eai%E6%9C%89%E6%95%88%E4%BA%A4%E6%B5%81/
      - name: OpenClaw + Ollama
        emoji: 🧧
        desc: 基于 OpenClaw 和 Ollama 的本地 AI Agent
        color: '#429affff'
        textColor: white
        gradient: false
        url: https://wusi321.dpdns.org/project/openclaw/
  sites:
    title: 博客与站点
    emoji: 📁
    collection:
      - name: 半杯凉白开
        emoji: ☁️
        color: '#0078E7'
        desc: 半杯凉白开是我的个人博客，记录了我的学习过程和生活。
        textColor: white
        url: https://wusi321.github.io
      - name: WUSI321
        emoji: 📖
        color: '#0f3e69ff'
        desc: WUSI321 的个人博客（本站），记录机器人、AI 工具与学习过程。
        textColor: white
        github: https://github.com/scunf/scunf.github.io
        url: https://wusi321.dpdns.org/
        featured: true
      - name: GitHub · wusi321
        emoji: 🐙
        color: '#24292f'
        desc: 45 个公开仓库：机器人、AI 工具、桌面应用与早期站点。
        textColor: white
        github: https://github.com/wusi321
        url: https://github.com/wusi321
      - name: baibai
        emoji: ☁️
        color: '#7c02f5ff'
        desc: 哼哼，还有很多下次再整理！<br/> <del>我已经一滴也没有了。</del>
        textColor: white
---
