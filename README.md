# ReadLog API

一个用 **FastAPI + SQLAlchemy** 写的「阅读记录」REST API：可以把读过的书存进 SQLite，按状态筛选、分页浏览，并查看阅读统计。

这个项目是我在学习 FastAPI 和 ORM 时做的练习，代码刻意保持简单清晰，重点展示：分层结构、依赖注入、参数校验、测试驱动开发。

## 技术栈

- **FastAPI** — Web 框架，自动生成交互式 API 文档
- **SQLAlchemy 2.x** — ORM，操作 SQLite 数据库
- **Pydantic v2** — 请求/响应数据校验
- **pytest + TestClient** — 接口自动化测试
- **SQLite** — 零配置本地数据库，clone 下来即可运行

## 快速开始

```bash
# 1. 克隆并进入项目
git clone <你的仓库地址>
cd readlog-api

# 2. 创建虚拟环境
python -m venv .venv

# 3. 激活虚拟环境
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# 4. 安装依赖
pip install -r requirements.txt

# 5. 启动服务
uvicorn app.main:app --reload
```

启动后打开：

- 交互式 API 文档：<http://127.0.0.1:8000/docs>
- 接口列表：<http://127.0.0.1:8000/redoc>

数据库会在首次启动时自动创建，文件为项目根目录下的 `readlog.db`。

## 接口一览

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/books` | 新增一本书 |
| GET | `/books` | 列表，支持状态筛选与分页 |
| GET | `/books/{id}` | 查看某一本 |
| PUT | `/books/{id}` | 更新（只改传过来的字段） |
| DELETE | `/books/{id}` | 删除 |
| GET | `/stats` | 阅读统计：总数、各状态数量、平均评分 |

### 新增一本书

```bash
curl -X POST http://127.0.0.1:8000/books \
  -H "Content-Type: application/json" \
  -d '{"title":"The Pragmatic Programmer","author":"Andrew Hunt","status":"reading","rating":4.5}'
```

```json
{
  "id": 1,
  "title": "The Pragmatic Programmer",
  "author": "Andrew Hunt",
  "status": "reading",
  "rating": 4.5,
  "created_at": "2026-12-16T07:30:00"
}
```

`status` 取值为 `want`（想读）、`reading`（在读）、`done`（读完），`rating` 为 0–5 分。

### 筛选与分页

```bash
curl "http://127.0.0.1:8000/books?status=done&skip=0&limit=10"
```

### 阅读统计

```bash
curl http://127.0.0.1:8000/stats
```

```json
{
  "total": 3,
  "by_status": {"want": 1, "reading": 0, "done": 2},
  "average_rating": 3.0,
  "rated_count": 2
}
```

## 运行测试

```bash
pytest -q
```

测试使用**内存 SQLite** 和真实的 TestClient，不依赖本机数据库文件，也不会污染数据。覆盖了：增删改查、字段校验（空标题 / 超范围评分）、404 处理、状态筛选、分页、统计聚合。

## 项目结构

```
readlog-api/
├── app/
│   ├── main.py           # FastAPI 入口，注册路由
│   ├── database.py       # 数据库连接与 get_db 依赖
│   ├── models.py         # SQLAlchemy 数据模型（Book 表）
│   ├── schemas.py        # Pydantic 请求/响应模型
│   └── routers/
│       ├── books.py      # 图书 CRUD、筛选、分页
│       └── stats.py      # 统计接口
├── tests/
│   ├── conftest.py       # 测试夹具：内存数据库、TestClient
│   └── test_books.py     # 接口测试
├── requirements.txt
└── README.md
```

## 设计说明

- **分层**：路由只处理 HTTP，数据模型只管表结构，schema 只管校验，互不混在一起。
- **依赖注入**：通过 `Depends(get_db)` 管理数据库会话，测试时替换成内存库即可。
- **校验前置**：用 Pydantic 在边界处拦住非法输入，而不是写一堆 if。
- **测试驱动**：每个接口都是先写测试、看到失败、再写实现，测试即使用说明。
