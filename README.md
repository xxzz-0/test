# Blog Automation Tests

博客系统（Django + Vue3 + RAG）的分层自动化测试项目：**pytest + requests + Playwright**，零外部报告依赖，自带 HTML 报告与失败截图。

```text
API 层（主）  → 用户 / 文章 / 评论 / 通知 / 系统 / RAG
UI 层（辅）   → 登录页、首页、完整登录链路
契约层        → JSON Schema 锁定响应结构
报告          → 单文件 HTML + JSON + UI 失败截图
CI            → push / PR 自动运行
```

当前规模：**59 个用例**，全绿（integration 需后端 RAG 可用）。

## 目录结构

```text
blog-autotest/
├── api/
│   ├── clients/              # 接口封装（按业务模块拆分）
│   │   ├── base.py           # 统一 base_url / 超时 / Session / SSL
│   │   ├── auth.py           # 登录、当前用户
│   │   ├── user.py           # 注册、资料、改密、登出
│   │   ├── article.py        # 文章 CRUD、草稿、点赞、收藏、搜索、归档
│   │   ├── comment.py        # 评论、回复、点赞、统计
│   │   ├── notification.py   # 站内通知
│   │   ├── rag.py            # RAG 问答与会话
│   │   └── system.py         # 站点设置、后台统计、图片
│   ├── schemas/contracts.py  # 响应契约（JSON Schema）
│   └── tests/                # 用例
├── common/
│   ├── config.py             # .env.test 配置
│   ├── data_factory.py       # 唯一标题/评论/手机号
│   ├── assertions.py         # 统一断言
│   ├── redis_helper.py       # 预置登录验证码、清理锁与限流
│   └── report_plugin.py      # 零依赖 HTML 报告插件
├── ui/
│   ├── pages/                # Page Object
│   ├── tests/                # UI 用例
│   └── conftest.py           # 浏览器 fixture + 失败截图
├── scripts/run.py            # 一键运行（环境自检 + pytest + 报告）
├── conftest.py               # 全局 fixture（登录态、分类、文章、临时用户）
├── pytest.ini
├── requirements.txt
├── .env.example
├── .github/workflows/test.yml
└── README.md
```

## 快速开始

### 1. 安装依赖

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
playwright install chromium
```

> 若 `pip` 报 `SSLZeroReturnError`（本机 pip 的 TLS 栈被拦，但 `curl` / `urllib` 正常），
> 可以先用 `urllib` 把 wheel 下到本地目录，再
> `pip install --no-index --no-deps --find-links=<目录> playwright greenlet pyee`。
> 另外 Python 3.8 只能用到 playwright 1.48（1.49+ 要求 3.9+），`requirements.txt` 已按版本区分。

### 2. 配置环境

```bash
# Windows
copy .env.example .env.test
# Linux / macOS
cp .env.example .env.test
```

```dotenv
BASE_URL=https://192.168.142.133
API_URL=https://192.168.142.133
VERIFY_SSL=false

TEST_PHONE=你的测试账号
TEST_PASSWORD=你的测试密码
TEST_LOGIN_CODE=123456

# 与后端共用的 Redis：预置验证码、清理登录锁与限流
REDIS_HOST=192.168.142.132
REDIS_PORT=6379
REDIS_DB=0
CACHE_KEY_PREFIX=blog:cache:
USER_CACHE_PREFIX=user:
```

> `192.168.142.132:8080` 会 301 跳到 `https://192.168.142.132`（443 未开放），
> 所以 API 统一走 133 的前端 Nginx；自签名证书需要 `VERIFY_SSL=false`。

> 不要指向生产环境。测试会创建/删除文章与评论，并注册临时用户（用完即删）。

### 3. 运行

一键（推荐，先自检再跑）：

```bash
python scripts/run.py api          # API，跳过 integration
python scripts/run.py ui           # UI
python scripts/run.py smoke        # 冒烟集
python scripts/run.py integration  # RAG 真实问答
python scripts/run.py all          # 全量
python scripts/run.py api -k article -x    # 其余参数透传给 pytest
```

直接用 pytest：

```bash
pytest api/tests -v
pytest ui/tests -v
pytest -m "not integration" -v
pytest -m smoke -v

# 有头模式看浏览器操作（Windows PowerShell）
$env:HEADLESS='false'; pytest ui/tests -v
```

## 用例覆盖

| 文件 | 用例数 | 覆盖点 |
|---|---|---|
| `api/tests/test_auth.py` | 3 | 登录态可用、错误密码、未登录禁止发文 |
| `api/tests/test_user.py` | 8 | 登录状态查询、手机号脱敏、注册/重复注册/密码不一致、改昵称、改密原密码错误、登出后 401 |
| `api/tests/test_article.py` | 14 | 创建/详情/编辑/删除（删除后 404）、草稿→发布、私密文章隔离、点赞防重、收藏、搜索、热门、归档、管理员审核（通过/拒绝）、标题校验、列表 |
| `api/tests/test_category.py` | 3 | 分类列表、创建→重名拦截→改名→删除、删除后不在列表 |
| `api/tests/test_comment.py` | 9 | 创建、回复（level=2）、三级嵌套上限、点赞、列表、统计、删除后 404、同日重复评论拦截、举报、审核显隐切换 |
| `api/tests/test_notification.py` | 4 | 列表结构、未读数、全部已读、单条已读（不存在返回 404）、未登录 401 |
| `api/tests/test_upload.py` | 3 | 封面上传（返回 /media/ 地址并入库）、非图片被拒、头像上传 |
| `api/tests/test_system.py` | 4 | 公开站点信息、后台统计鉴权与字段、图片列表 |
| `api/tests/test_rag.py` | 4 | 空问题校验、真实问答（integration）、会话生命周期、未登录 401 |
| `api/tests/test_contract.py` | 4 | 文章详情/列表、评论创建、当前用户的 JSON Schema 契约 |
| `ui/tests/test_login.py` | 4 | 登录页关键元素、首页可渲染、**完整登录链路**（填手机号+密码+验证码 → 跳转首页 → Cookie 已生效）、验证码错误停留登录页 |

## 关键机制

- **登录验证码**：后端 `/api/login/` 强制校验 `code`。测试直接往 Redis 写
  `blog:cache::1:user:login_code:{phone}`，值必须是 `pickle.dumps(code)`
  （`django_redis` 默认序列化器，裸字符串会被读成 `int` 导致校验失败）。
- **限流清零**：登录 5/分钟、发文 5/小时（`sensitive_operation`）会误伤自动化，
  每个用例前由 `reset_throttles` 清理 `*throttle*` 计数。
- **临时用户**：`temp_user_client` 注册随机手机号用户并登录，用完由管理员账号软删除，
  避免登出/改密污染共享登录态；「非文章作者单日只能评论一次」这类规则也靠它验证。
- **数据自清理**：`created_article`、`draft_article` 在用例结束后删除文章；
  评论用例在 `finally` 里逐个删除。
- **UI 登录链路**：`test_login_success` 用 Redis 预置验证码走完整登录，
  并用独立 `browser_context` 隔离登录态，避免污染其他 UI 用例；
  登录后通过 `context.request` 调 `/api/check-login/` 验证 Cookie 真正写入。
- **上传接口**：用 1x1 PNG 构造 multipart，上传后按 `image_id` 清理图片库记录，避免脏数据。
- **契约校验**：`api/schemas/contracts.py` 固定字段与类型，后端改名会立即失败。
- **响应结构不统一**：评论详情、`my_drafts`、`my_articles` 返回裸对象/裸分页，
  不能套 `assert_api_success`，需按状态码断言。

## 测试报告

每次运行都会生成（默认开启，见 `pytest.ini`）：

- `reports/report.html` — 单文件 HTML：汇总卡片、逐条结果、失败堆栈、UI 失败截图
- `reports/report.json` — 机器可读，便于 CI 归档或二次统计
- `reports/artifacts/*.png` — UI 用例失败自动截图

自定义路径与标题：

```bash
pytest api/tests --html-report=out/run.html --report-title="回归测试"
```

## CI

工作流：[.github/workflows/test.yml](.github/workflows/test.yml)

- `api-tests`：`pytest api/tests -m "not integration"`
- `ui-tests`：安装 chromium 后跑 `pytest ui/tests`
- 两个 job 都上传 `reports/`

需要的仓库 Secrets：`API_URL`、`BASE_URL`、`TEST_PHONE`、`TEST_PASSWORD`、
`TEST_LOGIN_CODE`、`REDIS_HOST`、`REDIS_PORT`。

测试环境在内网（`192.168.142.x`）时 GitHub 托管 Runner 访问不到，需改用 self-hosted Runner。

## 常见问题

| 现象 | 原因与处理 |
|---|---|
| 全部 `skip: API 不可达` | `.env.test` 未配置或 `API_URL` 写错；先用 `python scripts/run.py` 看自检结果 |
| 登录 401「手机号或密码错误」 | 多半是缺 `code`，后端把校验失败统一包成 401；确认 Redis 验证码已写入 |
| 登录 422/400「验证码错误」 | Redis key 少了版本段或值没做 pickle，检查 `CACHE_KEY_PREFIX` / `CACHE_VERSION` |
| 429「请求过于频繁」 | 限流未清理，确认 `reset_throttles` autouse fixture 生效 |
| 发文 400「参数校验失败」 | `status` 只支持 `draft` / `published`，不支持定时 `scheduled` |
| UI 报 `Executable doesn't exist at ...chromium-XXXX` | playwright 版本与本地缓存不匹配，配 `BROWSER_EXECUTABLE` 或重装浏览器 |

## 后续扩展

1. 定时发布用例（需后端先支持 `scheduled` 状态）
2. 文章内容图上传（`upload_content_image`）与未使用图片清理
3. 后台权限矩阵、用户禁用/启用用例
4. `pytest-xdist` 并行执行（注意限流与共享数据冲突）
5. UI 登录态复用（storage_state）与文章发布链路
6. 性能基线（Locust）与接口耗时趋势
#   t e s t  
 