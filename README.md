# 智能教育客服系统

基于 LLM（通义千问）的智能客服系统，面向在线教育业务，可查询**课程/班次、报名与学习进度、订单与退费**等数据。客服后端通过 LLM 做意图路由，调用教育数据中台 `edu-data` 获取业务数据并生成自然语言回复。

## 项目架构

```
┌─────────────────────────┐
│ customer-service-frontend│  Vue 3 + Vite（端口 5174）
│  聊天区 + 右侧业务对象栏   │
└───────────┬─────────────┘
            │ /api/chat、/api/chat/history（聊天区）
            │ /edu/*（侧边栏，经 vite 代理直达 edu-data）
            ▼
┌─────────────────────────┐
│ customer-service-backend │  FastAPI + LangChain（端口 18082）
│  意图路由 + 对话引擎 + 流程 │
│  （task / knowledge /     │
│    chitchat 三条轨道）     │
└───────────┬─────────────┘
            │ HTTP（带 X-User-Id 头）
            ▼
┌─────────────────────────┐
│        edu-data          │  FastAPI 教育数据中台（端口 8000）
│  用户/课程/班次/订单/学习  │
└─────────────────────────┘
```

- **`edu-data`**：教育数据中台，提供 `/api/v1/*` 业务接口，数据存储在 MySQL `edu` 库。
- **`customer-service-backend`**：智能客服后端。通过 LLM 把用户消息路由到「业务流程 / 知识问答 / 闲聊」三条轨道，业务流程调用 `edu-data` 查数据。
- **`customer-service-frontend`**：客服前端。左侧聊天区 + 右侧业务对象栏（我的班次 / 我的订单）。
- **`ecommerce-service-backend`**：原电商客服的数据源（遗留模块），当前教育客服**不再依赖**它，可忽略。

## 目录结构

```
sz260331_ecommerce/
├── edu-data/                    # 教育数据中台
│   ├── app/                     # FastAPI 应用（routers/ 下按模块拆分）
│   ├── sql/edu.sql              # 建表脚本
│   ├── seeds/                   # 基础维度 CSV
│   ├── generate/                # 数据生成器（分层生成业务数据）
│   ├── init_db.py               # 建库建表脚本
│   └── .env                     # 数据库 / 端口配置
├── customer-service-backend/    # 智能客服后端
│   ├── atguigu/                 # 主包（api/engines/task/knowledge/...）
│   ├── flow_config/             # 业务流程配置（user_flows.yml 等）
│   ├── init_customer_service_db.py  # 初始化对话状态表
│   └── .env                     # LLM / 中台 / 数据库配置
└── customer-service-frontend/   # 客服前端
    ├── src/App.vue              # 主页面
    └── vite.config.js           # 代理配置
```

## 环境要求

| 依赖 | 版本 | 说明 |
|---|---|---|
| Python | ≥ 3.12 | 建议用 [uv](https://docs.astral.sh/uv/) 管理依赖 |
| Node.js | ≥ 18 | 前端构建工具 |
| MySQL | 8.x | 教育数据 + 对话状态存储 |
| 通义千问 API Key | — | 阿里云百炼，用于 LLM 路由与回复 |

## 快速启动

需要同时运行 3 个服务（建议开 3 个终端）。

### 1. 启动教育数据中台 `edu-data`（端口 8000）

```powershell
cd edu-data

# 1) 安装依赖
uv sync

# 2) 配置数据库连接（.env）
#    DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME=edu / APP_PORT=8000

# 3) 建库建表（注意：会 DROP 并重建 edu 库）
uv run init_db.py

# 4) 生成数据（smoke 为小规模，full 为全量）
uv run -m generate.main --profile smoke

# 5) 启动服务
uv run -m app.main
```

> Windows 上依赖 `tzdata`（已加入 `pyproject.toml`），无需额外处理。

### 2. 启动客服后端 `customer-service-backend`（端口 18082）

```powershell
cd customer-service-backend

# 1) 安装依赖
uv sync

# 2) 配置 .env
#    LLM_MODEL / LLM_BASE_URL / LLM_API_KEY（阿里云百炼）
#    EDU_API_BASE_URL=http://127.0.0.1:8000/api/v1
#    DATABASE_URL=mysql+aiomysql://root:你的密码@localhost:3306/edu

# 3) 初始化对话状态表（建到 edu 库的 dialogue_states 表）
uv run python init_customer_service_db.py

# 4) 启动服务
uv run -m atguigu.main
```

### 3. 启动前端 `customer-service-frontend`（端口 5174）

```powershell
cd customer-service-frontend

npm install
npm run dev
```

浏览器访问 `http://127.0.0.1:5174`。

## 使用说明

1. **sender_id**：右上角输入框填 edu-data 的用户 ID（数字，对应 `sys_user.id`）。默认是 `281`（一个有报名班次和订单的演示学员）。
2. **右侧业务对象栏**：
   - 「我的班次」：当前用户已报名的班次，点击「发送班次」可咨询该班次的学习进度。
   - 「我的订单」：当前用户的订单，点击「发送订单」可咨询订单状态与退费。
3. **聊天区**：直接输入即可，支持的业务能力：
   - 课程/班次查询：「有哪些课程」「我想学英语」
   - 报名与学习进度：「查一下我的学习进度」
   - 订单与退费：「查订单 1」「退费政策是什么」
   - 班次学习进度：点侧边栏班次后问「查这个班次的学习进度」

## 业务能力（当前已接入）

| 能力 | 触发方式 | 数据来源接口 |
|---|---|---|
| 课程/班次查询 | 文本对话 | `GET /series`、`GET /series/{id}/cohorts` |
| 报名与学习进度 | 文本对话 | `GET /me/cohorts`、`GET /me/learning-summary` |
| 订单与退费 | 文本对话 | `GET /orders`、`GET /orders/{id}` |
| 班次学习进度 | 点侧边栏班次 + 文本 | `GET /me/cohorts/{id}/progress` |
| 退费/报名政策咨询 | 文本对话 | 内置 FAQ |

## 常见问题

### 1. `No time zone found with key Asia/Shanghai`
Windows 缺少 IANA 时区库，在 `edu-data` 目录执行 `uv add tzdata` 即可。

### 2. `/api/chat` 返回 500，日志含 `Arrearage`
通义千问 API Key 欠费，去 [阿里云百炼控制台](https://bailian.console.aliyun.com/) 充值或更换 `.env` 里的 `LLM_API_KEY`。

### 3. 侧边栏报 `Unexpected end of JSON input` / 空白
说明 `edu-data`（8000 端口）没启动，确认教育中台服务已运行。

### 4. `Unknown database 'customer_service'` 或 `dialogue_states` 不存在
客服后端连的是 `edu` 库，需要先执行 `uv run python init_customer_service_db.py` 建表（该脚本从 `.env` 的 `DATABASE_URL` 读取连接，会建到对应库）。

### 5. 对话状态存哪里？
客服后端的对话状态存在 MySQL `edu` 库的 `dialogue_states` 表（与 edu-data 业务表共用同一个库，互不冲突）。

## 主要技术栈

- **edu-data**：FastAPI、PyMySQL、SQLAlchemy（同步）
- **customer-service-backend**：FastAPI、LangChain、LangChain-OpenAI、SQLAlchemy（aiomysql 异步）、PyYAML
- **customer-service-frontend**：Vue 3、Vite
