# WUSI321 博客评论 / 社区服务

一个只依赖 Python 标准库和 SQLite 的小型社区后端，部署在 Altare 的小服务器上。
前台是 Valaxy 博客里的 [YunComment.vue](../../components/YunComment.vue) 评论组件，
以及独立的 [/community 社区页](../../components/CommunityBoard.vue)（发帖区、讨论区、管理员公告区）。

## 当前部署

- 服务器：`ssh -p 25740 root@wusi321.go.tryaltare.ai`（Altare Sandbox，Ubuntu 24.04）
- 应用目录：`/opt/blog-comments`
- 公网 API：<https://t-5cmvanc2.go.altare.global>（Altare Tunnel，本机 `127.0.0.1:8787`）
- 进程：tmux session `wusi-blog-comments`（`api` + `tunnel` 两个窗口）
- 管理员账号：`wusi321`；初始密码保存在服务器 `/root/blog-admin-credentials.txt`（若已用 `manage.py reset-password` 改过密码，以新密码为准）

## 功能

- 用户名 + 密码注册 / 登录 / 退出（密码用 `scrypt` 加盐哈希，不保存明文）
- 登录后可评论、回复（回复只保留一层）
- 评论作者可以删除自己的评论；管理员可以删除任意评论
- 评论按页面路径存储，列表按时间正序返回
- 独立社区页 `/community`：发帖区（标题 + 正文）、讨论区（帖子列表、帖子详情、回复）、管理员公告区（公告展示、管理员发布/置顶/删除）
- 帖子作者 / 回复作者可以删除自己的内容，管理员可以删除任意帖子、回复和公告
- 内存级限流（登录、注册、评论频率）
- CORS 只允许 `ALLOWED_ORIGINS` 里的博客来源
- Token 通过 `Authorization: Bearer <token>` 传递，不使用跨站 Cookie

## 目录

```
server/blog-comments/
├── server.py           # HTTP API + SQLite，纯标准库
├── manage.py           # 创建用户 / 重置密码 / 查看用户和评论
├── run-api.sh          # 循环启动 API（tmux 窗口内使用）
├── run-tunnel.sh       # 循环启动 altr tunnel 8787
├── start.sh            # 启动 tmux 会话 wusi-blog-comments（api + tunnel）
├── stop.sh             # 停止 tmux 会话
├── status.sh           # 查看 health、日志和 tmux 状态
└── .env.example        # 环境变量示例；真实 .env 不上传 Git
```

运行时生成：

```
data/blog.db            # SQLite 数据库
logs/api.log
logs/tunnel.log
```

## 部署

在服务器上（当前是 `/opt/blog-comments`）：

```bash
python3 -m venv .venv                         # 本服务不需要额外 pip 包，venv 可选
cp .env.example .env
# 编辑 .env，至少设置 ADMIN_PASSWORD
chmod 600 .env
./start.sh
./status.sh
```

`start.sh` 需要 `tmux`、`python3`、`curl` 和已登录的 `altr`（Altare CLI）。
如果 `altr` 没登录，先在服务器上执行 `altr login --no-browser`，在浏览器批准它打印的链接。

设置开机/重启后自动启动：Altare Sandbox 没有 systemd 服务管理，重启后需要运行
`/opt/blog-comments/start.sh`；可以在 `/root/.bashrc` 里加一行来做交互式 SSH 登录自动拉起：

```bash
[ -x /opt/blog-comments/start.sh ] && /opt/blog-comments/start.sh >/dev/null 2>&1
```

## 环境变量

| 变量 | 默认 | 说明 |
| --- | --- | --- |
| `HOST` | `127.0.0.1` | 监听地址；经隧道访问用回环地址即可 |
| `PORT` | `8787` | 监听端口，与 `altr tunnel 8787` 对应 |
| `DB_PATH` | `./data/blog.db` | SQLite 文件 |
| `ALLOWED_ORIGINS` | 博客域名 + localhost | 逗号分隔的 CORS 来源 |
| `ADMIN_USERNAME` | 空 | 首次启动时自动创建的管理员用户名 |
| `ADMIN_PASSWORD` | 空 | 首次启动时自动创建的管理员密码；已有用户时不覆盖 |
| `SESSION_TTL_DAYS` | `30` | 登录会话有效天数 |
| `MAX_COMMENT_LENGTH` | `2000` | 单条评论最大字符数 |

## API

所有响应都是 JSON（UTF-8）。需要登录的接口加 `Authorization: Bearer <token>`。

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/health` | 健康检查 |
| POST | `/api/auth/register` | `{username, password}` → `{token, user}` |
| POST | `/api/auth/login` | `{username, password}` → `{token, user}` |
| POST | `/api/auth/logout` | 注销当前 token |
| GET | `/api/auth/me` | 当前用户 |
| POST | `/api/auth/password` | `{current_password, new_password}` 修改密码，并踢掉其它会话 |
| GET | `/api/comments?path=/posts/xxx` | 评论列表 `{comments, count, path}` |
| POST | `/api/comments` | `{path, content, parent_id?}`，需要登录 |
| DELETE | `/api/comments/:id` | 作者或管理员删除（软删除，保留占位） |
| GET | `/api/community` | 社区首页数据：公告、帖子摘要列表、统计数字 |
| GET | `/api/community/threads/:id` | 帖子正文 + 回复列表 |
| POST | `/api/community/threads` | `{title, content}`，需要登录 |
| DELETE | `/api/community/threads/:id` | 作者或管理员删除帖子（软删除） |
| POST | `/api/community/threads/:id/replies` | `{content}`，需要登录 |
| DELETE | `/api/community/replies/:id` | 作者或管理员删除回复（软删除） |
| POST | `/api/community/announcements` | `{title, content, pinned?}`，仅管理员 |
| DELETE | `/api/community/announcements/:id` | 仅管理员 |

评论对象结构：

```json
{
  "id": 1,
  "parent_id": null,
  "content": "写得不错",
  "status": "visible",
  "deleted": false,
  "created_at": 1797860000,
  "updated_at": 1797860000,
  "user": {"id": 1, "username": "alice", "role": "user"}
}
```

## 管理

```bash
cd /opt/blog-comments
python3 manage.py list-users
python3 manage.py list-comments --limit 20
python3 manage.py reset-password wusi321        # 生成新密码并打印
python3 manage.py create-user alice --password 'a-long-password'
```

重置密码会撤销该用户已有登录会话。

## 已知边界

- 没有邮箱验证和找回密码；忘记密码由管理员用 `manage.py` 重置。
- 评论与社区帖子均为纯文本显示，不支持 Markdown / 图片 / 附件（避免 XSS）。
- 当前只有内存限流，API 进程重启后计数重置。
- Altare Sandbox 实例重启后，应用进程不会由平台自动拉起，需要执行 `start.sh`。
- 生产使用前建议定期备份 `data/blog.db`（SQLite 在线备份或停服务后复制）。
