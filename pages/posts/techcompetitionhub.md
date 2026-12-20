---
title: TechCompetitionHub：把“参加什么竞赛”变成一份可执行的成长路线
date: 2026-12-21 00:10:00
updated: 2026-12-21 00:10:00
categories: 项目复盘
tags:
  - 开源项目
  - 科技竞赛
  - React
  - TypeScript
  - GitHub Pages
excerpt: 一个面向大学生的开源科技竞赛成长平台：可追溯的竞赛目录、可解释的评分、技能图谱与规则式成长规划。
---

大学里关于“要不要参加竞赛、参加哪一个”的讨论，经常停留在两种回答：一种是“这个比赛含金量高”，另一种是“先参加再说”。但这两种回答都没有解决更具体的问题：**这个比赛到底比什么、我需要先会什么、我现在的投入能换回什么、信息从哪里来、什么时候该止损。**

[TechCompetitionHub](https://techcompetitionhub.github.io/) 想做的就是把这些问题放进一个可以查询、可以核对、可以规划的公开站点里。

![TechCompetitionHub 首页](/images/posts/techcompetitionhub-home.webp)

## 它想回答的三个问题

- **有哪些竞赛值得关注？** 竞赛目录记录稳定 ID、类别、赛道、设备要求、官方来源、最后核验日期与状态。按仓库 README 的 2026-11-01 快照，目录中有 35 条竞赛记录，其中 27 条已核验；未知的信息写 `null`，不用 0 或“暂无”含糊带过。
- **这些竞赛怎么比较？** 平台用六个维度做可解释的编辑初评，评分模型带版本、权重之和为 1；正式排名要求六个维度齐全、评分经过审核、置信度至少 medium，并且核验时间在 18 个月内。它明确不是主办方、不是官方排名，也不能拿来预测保研或就业结果。
- **我该按什么顺序学？** 技能图谱用 L0–L4 的行为描述拆分技能，给出前置依赖和练习任务；再配合路线模板、学习资源和指南，把“想参加”拆成可以逐项完成的学习计划。

## 为什么是“可追溯”

竞赛信息最怕的不是少，而是不知道哪条信息过期了、哪条来自官方、哪条只是二手转述。平台的每条公开竞赛记录都保留来源、核验日期与更新时间，状态区分 `draft`、`needs_review`、`verified`、`stale`、`rejected`。评分方法、数据模型和验证记录都放在仓库里，而不是只存在于某个页面的一句宣传。

同样重要的是边界：社区评价、项目成果和外部目录引用分开处理。参赛者可以提交自述评分，但需要审核；项目成果目录在没有真实提交时保持空状态，不拿示例项目冒充成果。外部“A 类”目录只作为检索线索，不参与平台评分。

## 技术选择：为什么先做成静态站点

首版刻意不上后端、不建数据库、不要求注册、不调用付费 API：

- 前端：React 19 + TypeScript + Vite 7 + Tailwind CSS 4 + React Router 7；
- 数据：仓库内 JSON，使用 Zod 校验，并生成 JSON Schema；
- 部署：GitHub Pages + GitHub Actions，主站点与项目镜像由同一提交部署；
- 社区：Issues、Pull Requests 与 GitHub Discussions。

这带来一些限制，比如搜索只能在浏览器里完成、复杂审核依赖 GitHub 流程；但好处是每个数据改动都能在 PR 里 review，站点本身也能被 fork、离线检查和回滚。对一个以“公开、可核对”为目标的项目来说，这个取舍是值得的。

## 以及，它还很不完整

35 条竞赛、35 项技能、23 个学习资源、50 家企业入口只是起步；当前只有 8 条竞赛进入正式评分，很多技能和赛道信息还需要领域评审复核。它的价值不在于“已经给出了标准答案”，而在于把方法、边界和数据公开出来，让后来的人能补充、纠正和复用。

- 站点：[techcompetitionhub.github.io](https://techcompetitionhub.github.io/)
- 源码：[TechCompetitionHub/TechCompetitionHub](https://github.com/TechCompetitionHub/TechCompetitionHub)
- 讨论区：[GitHub Discussions](https://github.com/TechCompetitionHub/TechCompetitionHub/discussions)

如果你也做竞赛、愿意核对数据或补充技能与资源，欢迎从 Issue 或 PR 开始。
