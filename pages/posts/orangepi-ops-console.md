---
title: 把串口、SSH 与 Agent API 放进一个本地面板：Orange Pi 运维台
date: 2026-12-21 00:00:00
updated: 2026-12-21 00:00:00
categories: 技术笔记
tags:
  - Orange Pi
  - 嵌入式 Linux
  - 运维
  - Agent
excerpt: 面向 Orange Pi AI Pro 8T 的本地 Web 运维台：串口 + SSH 双链路、NPU/ROS2 诊断、WiFi/PWM 风扇控制与 REST/SSE API。
---

Orange Pi AI Pro 8T（Atlas 200I A2 / Ascend 310B4）平时要用 USB-TTL 串口和 SSH 分别操作：串口能进底层，但交互不便；SSH 方便，但 NPU、ROS2、WiFi、风扇这些板端状态要另找入口。我想把两条链路放进同一个本地 Web 面板，同时给 AI Agent 留一套稳定的本地 API。

项目：[wusi321/orangepi-ops-console](https://github.com/wusi321/orangepi-ops-console)

![Orange Pi 运维台](/images/portfolio/orangepi-ops-console-overview.webp)

## 双链路

- **串口**：自动识别 `login:` / `Password:`，支持重连接管已登录 shell；只读巡检用 23 条固定命令覆盖系统、CPU、内存、磁盘、网络、APT、NPU、软件栈、systemd 与开发工具。
- **SSH**：电脑侧用 Paramiko 登录，浏览器里用 xterm.js 打开真实 PTY；支持多标签、Ctrl-C 与全屏程序。

## 安全边界

服务默认只绑定 `127.0.0.1`；默认只读，切换到管理员模式需要确认。管理员模式才能执行完整命令、打开 SSH、修改 WiFi/风扇/电源；切回只读会关闭 SSH 并恢复串口过滤。WiFi 密码不写入代码或报告，串口 shell 关闭 bash history，关机/重启要二次确认。

## 给 Agent 的接口

除了给人用的页面，服务还提供本地 REST + SSE：巡检结果、诊断结论、终端流都能被脚本或 Agent 调用。默认只读，危险操作需要显式确认。这比“让 Agent 直接 SSH 到板子上执行任意命令”更容易审计，也更容易限制权限。

## 技术栈与取舍

后端是 Python 标准库 `ThreadingHTTPServer` + `pyserial` + `Paramiko`；前端是原生 HTML/CSS/JS + 本地打包的 xterm.js，没有构建步骤。巡检结果写入 `data/`，串口字节日志写入 `logs/`，这些运行数据不提交到仓库。

它不是一个生产级带外管理平台，但把“看状态、查问题、改外设、给 Agent 用”这几件小事放进了一个可离线运行的本地工具里。
