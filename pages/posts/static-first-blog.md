---
title: 静态优先：从 Hexo 到 Valaxy 的个人站点实践
date: 2026-12-20 23:56:00
updated: 2026-12-22 00:36:00
categories: 经验分享
tags:
  - Valaxy
  - GitHub Pages
  - 静态站点
  - 个人网站
  - DigitalPlat
  - Altare
excerpt: 从 Hexo 到 Valaxy，从 GitHub Pages 到自定义域名：为什么继续选择静态优先，以及静态博客如何用一个轻量后端接上登录、评论和社区。也感谢域名、后端与主题提供方。
---

我的个人网站最早是 Hexo 搭的“半杯凉白开”，后来迁到 Valaxy + valaxy-theme-yun。最近把站点绑定了自定义域名 [wusi321.dpdns.org](https://wusi321.dpdns.org/)，又接入了登录、评论和一个独立的[社区页](/community)，也顺手把作品集、项目卡片、首页精选和浅色主题重新整理了一遍。

## 为什么还是静态站点

- 内容都是 Markdown，Git 版本管理，改动可审查、可回滚；
- 页面由 GitHub Pages 静态托管，成本低、访问稳定；
- 页面是预渲染的，SEO 和首屏表现都不错；
- 需要动态能力时，再按需接一个轻量后端或第三方服务。

边界也很清楚：账号、评论、社区这类数据需要服务端。我的做法是让博客主体继续静态托管，把需要登录和数据持久化的部分单独放到一个小后端里——前端在 GitHub Pages，后端在 Altare 的服务器上。这样动态能力不会拖慢或拖垮静态页面，数据也掌握在自己手里。

## 技术栈

- **Valaxy 0.27 + valaxy-theme-yun 0.27**：Vue 3 + Vite，Markdown + Vue 组件；
- **GitHub Actions**：推送 `master` 后自动安装依赖、构建 `build:ssg` 并部署到 `gh-pages`；
- **自定义域名**：DigitalPlat 提供的 `wusi321.dpdns.org`，配合 `public/CNAME` + DNS；
- **动态后端**：Altare Sandbox + Altare Tunnels；Python 标准库 + SQLite，提供登录、评论、帖子、回复和管理员公告；
- **内容**：作品集、项目列表、相册、友情链接、博客文章、社区。

## 做了哪些定制

- 作品集长文：插图、视频预览、项目章节、GitHub 置顶仓库卡片；
- 项目列表：分组、标签、技术栈、Star 数和 Fork 标记；
- 首页：Banner、精选作品区、文章列表、本地语录、阅读进度条；
- 视觉：深浅主题、卡片动效、移动端图片竖排、浅色主题下的卡片/页脚层级；
- 文章页：代码块、表格、引用块、图片、文章目录和阅读进度。
- 评论与登录：用户名 + 密码账号，文章底部评论 / 回复，作者和管理员可删除；
- 独立社区页：管理员公告区、发帖区、讨论区，支持帖子与回复。

## GitHub Pages 上踩过的坑

- **尾斜杠**：`/posts/`、`/posts/xxx/` 在 GitHub Pages 上找不到 `index.html` 时会 404，站内链接统一改成无尾斜杠，并覆盖了主题里几个硬编码 `/posts/`、`/tags/` 的组件；
- **自定义域名**：`public/CNAME` 要进构建产物，Pages 也要指向正确的 Actions 工作流；
- **缓存**：改完样式或组件后要确认构建产物真的更新了，别只看本地 dev；
- **路由**：深层链接刷新后能否直接打开，要在生产环境逐条检查。

## 特别感谢

- **域名提供方**：[DigitalPlat](https://dashboard.digitalplat.org/) 提供 `wusi321.dpdns.org` 的域名支持，让这个站点有了长期稳定的地址。
- **后端提供方**：[Altare](https://altare.gg/) 提供 Altare Sandbox 与 Altare Tunnels。登录、评论和社区后端运行在它的服务器上，并通过隧道以 HTTPS 对外提供接口。
- **主题提供方**：感谢 [YunYouJun](https://www.yunyoujun.cn/) 创作并维护的 [valaxy-theme-yun](https://yun.valaxy.site/) 与 [Valaxy](https://valaxy.site/)。本站的页面结构、视觉风格和许多组件都来自这套开源主题，我只在其上做了个人化定制。
- 也感谢 GitHub Pages 的静态托管和所有开源项目贡献者。

## 一点感受

个人网站是一个长期项目。写得慢没关系，重要的是每次写完都能被检索、被引用、被自己重新读到。静态站点不炫技，但它把“记录—整理—发布”这条路径变得足够短，适合长期维护。现在再加一个小小的动态后端，静态与动态各做自己擅长的事，也算找到了适合我的平衡。
