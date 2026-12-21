---
title: 关于本站
---

WUSI321 的个人站点，记录机器人、嵌入式、AI 工具和一些学习与生活。

- 站点地址：<https://wusi321.dpdns.org/>
- 源码仓库：<https://github.com/scunf/scunf.github.io>
- 站点内容：个人作品集、机器人 / AI 工具项目、学习笔记与生活记录。

## 本站是怎么运行的

本站以静态站点为主：内容写在 Markdown 里，由 [Valaxy](https://valaxy.site/) 构建，部署在 GitHub Pages；界面使用 YunYouJun 维护的 [valaxy-theme-yun](https://yun.valaxy.site/) 主题。作品集、项目卡片、首页精选、评论区与[社区页](/community)，都是在这套主题之上做的定制。

需要账号和数据持久化的部分由一个轻量自建后端负责：Python 标准库 + SQLite，提供注册 / 登录、评论、发帖、回复和管理员公告。服务运行在 Altare Sandbox 中，并通过 Altare Tunnels 暴露为 HTTPS 接口。这样静态页面仍由 GitHub Pages 承担，动态功能则拥有自己的服务器和数据。

## 特别感谢

- **域名提供方**：[DigitalPlat](https://dashboard.digitalplat.org/) 提供 `wusi321.dpdns.org` 域名支持。
- **后端提供方**：[Altare](https://altare.gg/) 提供 Altare Sandbox 和 Altare Tunnels；没有这份服务器与隧道资源，登录、评论和社区页就不会存在。
- **主题提供方**：感谢 [YunYouJun](https://www.yunyoujun.cn/) 创作并维护 [Yun 主题](https://yun.valaxy.site/)（valaxy-theme-yun）与 [Valaxy](https://valaxy.site/) 框架。本站的页面结构、视觉风格和许多基础组件都来自这套开源主题。
- 也感谢 GitHub Pages 提供静态托管，GitHub Actions 负责自动构建与发布，以及所有被本站使用的开源项目及其贡献者。

最后更新：2026-12-22
