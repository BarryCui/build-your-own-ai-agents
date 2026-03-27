# Day 18: Docker容器化 — 打包你的应用

## 🎯 今日目标

经过三天的开发，你的 AI Agent 已经是一个完整的系统了。今天我们将学习如何用 **Docker** 打包你的应用，实现「Build Once, Run Anywhere」。

**今日任务：**
1. 理解 Docker 核心概念（容器 vs 虚拟机）
2. 编写 Dockerfile
3. 使用 docker-compose 编排多容器
4. 掌握多阶段构建（开发 vs 生产）
5. 优化 Docker 镜像大小和安全

---

## 🐳 Docker是什么

### 传统部署的问题

```
传统部署：
┌─────────────────────────────────────┐
│           物理服务器                 │
│  ┌─────────────────────────────┐    │
│  │     操作系统                 │    │
│   ┌─────────────────────────┐  │    │
│  │   应用程序 A (依赖混乱)     │  │    │
│  └─────────────────────────┘  │    │
│  ┌─────────────────────────┐  │    │
│  │   应用程序 B (版本冲突)     │  │    │
│  └─────────────────────────┘  │    │
│  ┌─────────────────────────┐  │    │
│  │   应用程序 C (端口占用)     │  │    │
│  └─────────────────────────┘  │    │
│                                  │
│  问题：                          │
│  - 环境依赖冲突                   │
│  - 资源争抢                       │
│  - 部署麻烦                       │
│  - 难以迁移                       │
└─────────────────────────────────────┘
```

### 容器 vs 虚拟机

```
┌─────────────────────────────────────────────────────────┐
│                    虚拟机架构                            │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐        │
│  │   App A     │ │   App B     │ │   App C     │        │
│  ├─────────────┤ ├─────────────┤ ├─────────────┤        │
│  │   Libs A    │ │   Libs B    │ │   Libs C    │        │
│  ├─────────────┤ ├─────────────┤ ├─────────────┤        │
│  │   Guest OS  │ │   Guest OS  │ │   Guest OS  │        │
│  ├─────────────┤ ├─────────────┤ ├─────────────┤        │
│  │   Hypervisor│ │   Hypervisor│ │   Hypervisor│        │
│  └──────┬──────┘ └──────┬──────┘ └──────┬──────┘        │
│         └───────────────┴───────────────┘             │
│                    Host OS / Hardware                   │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                    容器架构                              │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐        │
│  │   App A     │ │   App B     │ │   App C     │        │
│  ├─────────────┤ ├─────────────┤ ├─────────────┤        │
│  │   Libs      │ │   Libs      │ │   Libs      │        │
│  ├─────────────┤ ├─────────────┤ ├─────────────┤        │
│  │   Container  │ │   Container  │ │   Container  │        │
│  └──────┬──────┘ └──────┬──────┘ └──────┬──────┘        │
│         └───────────────┴───────────────┘             │
│                    Docker Engine                        │
│                    Host OS / Hardware                   │
└─────────────────────────────────────────────────────────┘
```

### 核心区别

| 特性 | 虚拟机 | 容器 |
|------|--------|------|
| 启动时间 | 分钟级 | 秒级 |
| 资源占用 | 大（完整OS） | 小（共享内核） |
| 隔离性 | 完全隔离 | 进程级隔离 |
| 移植性 | 较好 | 极好 |
| 性能 | 有开销 | 几乎无开销 |

---

## 📦 Dockerfile写法

### 基础语法

Dockerfile 是一个包含指令的文本文件，Docker 根据这些指令构建镜像。

```dockerfile
# 语法格式: 指令 大写  arguments

# 1. FROM - 指定基础镜像
FROM python:3.11-slim

# 2. LABEL - 添加元数据
LABEL maintainer="your@email.com"
LABEL version="1.0"
LABEL description="AI Agent Service"

# 3. WORKDIR - 设置工作目录
WORKDIR /app

# 4. COPY - 复制文件
COPY requirements.txt .

# 5. RUN - 执行命令
RUN pip install --no-cache-dir -r requirements.txt

# 6. COPY - 复制应用代码
COPY src/ ./src/

# 7. EXPOSE - 声明端口
EXPOSE 8000

# 8. ENV - 设置环境变量
ENV PYTHONUNBUFFERED=1
ENV LOG_LEVEL=INFO

# 9. CMD - 容器启动命令
CMD ["python", "src/main.py"]
```

### 常用指令详解

#### FROM — 选择基础镜像

```dockerfile
# 官方 Python 镜像（推荐 slim 版本，体积小）
FROM python:3.11-slim

# Alpine 版本（更小，但兼容性稍差）
FROM python:3.11-alpine

# 带 CUDA 的深度学习镜像
FROM nvidia/cuda:11.8-cudnn8-runtime-ubuntu22.04
```

#### RUN — 执行命令

```dockerfile
# 单行命令
RUN pip install flask

# 多行命令（减少镜像层）
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        curl \
        vim \
        git && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# 清理缓存（减小镜像体积）
RUN pip install --no-cache-dir -r requirements.txt
```

#### COPY vs ADD

```dockerfile
# COPY - 复制本地文件（推荐，简单明确）
COPY requirements.txt /app/
COPY src/ /app/src/

# ADD - 更复杂的功能（解压缩、远程URL）
ADD app.tar.gz /app/           # 自动解压缩
ADD https://example.com/file.jar /app/  # 远程文件
```

#### ENV — 环境变量

```dockerfile
# 设置环境变量
ENV PYTHONUNBUFFERED=1
ENV NODE_ENV=production

# 多行设置
ENV APP_HOME=/app \
    DATA_HOME=/data \
    CONFIG=/app/config.json
```

#### EXPOSE — 声明端口

```dockerfile
# 声明容器监听的端口（文档作用）
EXPOSE 8000
EXPOSE 8080 8443
```

#### CMD vs ENTRYPOINT

```dockerfile
# CMD - 容器默认命令（可被 docker run 参数覆盖）
CMD ["python", "main.py"]
CMD ["--help"]

# ENTRYPOINT - 固定的入口点
ENTRYPOINT ["python", "main.py"]
# docker run 会把参数传给 main.py

# 组合使用
ENTRYPOINT ["python", "main.py"]
CMD ["--port", "8000"]  # 默认参数
```

### 实战 Dockerfile 示例

```dockerfile
# ===========================================
# AI Agent Dockerfile - 生产环境
# ===========================================

# 阶段1: 构建
FROM python:3.11-slim AS builder

WORKDIR /app

# 安装构建依赖
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        gcc \
        libffi-dev \
        && rm -rf /var/lib/apt/lists/*

# 复制依赖文件并安装
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# 阶段2: 生产镜像
FROM python:3.11-slim

# 创建非 root 用户（安全）
RUN groupadd -r appgroup && useradd -r -g appgroup appuser

WORKDIR /app

# 从构建阶段复制
COPY --from=builder /root/.local /root/.local
COPY --from=builder /app/src ./src
COPY --from=builder /app/models ./models

# 设置环境变量
ENV PATH=/root/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# 切换到非 root 用户
USER appuser

# 暴露端口
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 启动命令
CMD ["python", "src/main.py"]
```

---

## 🔧 docker-compose.yml

### 什么是 docker-compose？

docker-compose 是一个工具，用于定义和运行多容器 Docker 应用。通过一个 YAML 文件，你可以配置应用的所有服务。

### 基本结构

```yaml
# docker-compose.yml

version: "3.8"  # docker-compose 文件版本

services:  # 定义服务（容器）
  app:
    build: .  # 构建上下文
    ports:
      - "8000:8000"  # 端口映射 主机:容器
    environment:
      - ENV=production
    depends_on:
      - redis
      - postgres
    restart: unless-stopped
    networks:
      - backend

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped
    networks:
      - backend

  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: agent_db
      POSTGRES_USER: agent_user
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    secrets:
      - db_password
    restart: unless-stopped
    networks:
      - backend

networks:  # 定义网络
  backend:
    driver: bridge

volumes:  # 定义数据卷
  redis_data:
  postgres_data:

secrets:  # 定义密钥
  db_password:
    file: ./secrets/db_password.txt
```

### 启动和停止

```bash
# 启动所有服务
docker-compose up -d

# 带日志输出启动
docker-compose up

# 停止所有服务
docker-compose down

# 停止并删除数据卷
docker-compose down -v

# 重新构建镜像
docker-compose up -d --build

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f app
```

### 开发环境配置

```yaml
# docker-compose.dev.yml
version: "3.8"

services:
  app:
    build:
      context: .
      target: development
    volumes:
      - ./src:/app/src  # 热重载
      - ./logs:/app/logs
    environment:
      - DEBUG=true
      - LOG_LEVEL=DEBUG
    ports:
      - "8000:8000"
      - "5678:5678"  # debugger
    command: python -m debugpy --listen 0.0.0.0:5678 -m uvicorn main:app --reload
```

---

## 🏗️ 多阶段构建

### 为什么需要多阶段构建？

```
┌─────────────────────────────────────────────────────┐
│                 单阶段构建问题                        │
│  - 包含构建工具（gcc, git）                          │
│  - 包含源码和敏感文件                                 │
│  - 镜像体积大（可能 1GB+）                           │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                 多阶段构建优势                        │
│  - 最终镜像只包含运行时需要的内容                     │
│  - 不包含构建工具和源码                               │
│  - 镜像体积小（可能 100MB-）                         │
└─────────────────────────────────────────────────────┘
```

### Python 多阶段构建示例

```dockerfile
# ===========================================
# 多阶段构建：开发 vs 生产
# ===========================================

# ---- 阶段0: 依赖安装 ----
FROM python:3.11-slim AS deps

WORKDIR /app

# 只复制依赖文件
COPY requirements.txt .

# 安装到独立目录
RUN pip install --no-cache-dir --user -r requirements.txt

# ---- 阶段1: 开发环境 ----
FROM python:3.11-slim AS development

WORKDIR /app

# 复制依赖
COPY --from=deps /root/.local /root/.local

# 复制源码
COPY src/ ./src/

ENV PATH=/root/.local/bin:$PATH
ENV DEBUG=1

# 开发命令（带热重载）
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# ---- 阶段2: 生产环境 ----
FROM python:3.11-slim AS production

# 安全：创建非 root 用户
RUN groupadd -r appgroup && useradd -r -g appgroup appuser

WORKDIR /app

# 复制依赖
COPY --from=deps /root/.local /root/.local

# 复制编译后的代码
COPY --from=deps /app/src ./src/

# 设置环境
ENV PATH=/root/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DEBUG=0

# 切换用户
USER appuser

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 生产命令
CMD ["python", "src/main.py"]
```

### 构建时指定阶段

```bash
# 构建开发镜像
docker build --target development -t my-agent:dev .

# 构建生产镜像
docker build --target production -t my-agent:prod .

# 构建所有阶段（默认最后一个）
docker build -t my-agent:latest .
```

---

## 💾 Docker最佳实践

### 1. 减少镜像大小

```dockerfile
# ✓ 使用 alpine/slim 镜像
FROM python:3.11-slim

# ✓ 合并 RUN 命令减少层数
RUN apt-get update && \
    apt-get install -y package1 package2 package3 && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# ✓ 使用 --no-cache-dir
RUN pip install --no-cache-dir -r requirements.txt

# ✓ .dockerignore 排除不必要文件
```

### 2. .dockerignore 示例

```dockerfile
# Git
.git
.gitignore
.gitattributes

# Python
__pycache__
*.pyc
*.pyo
*.pyd
.Python
*.egg-info/
.eggs/
dist/
build/

# 测试和文档
tests/
docs/
*.md

# IDE
.vscode/
.idea/
*.swp
*.swo

# 环境文件
.env
.env.local
secrets/

# 日志
*.log
logs/

# 其他
Dockerfile
docker-compose*.yml
.dockerignore
```

### 3. 安全最佳实践

```dockerfile
# ✓ 不使用 root 用户运行
RUN groupadd -r appgroup && useradd -r -g appgroup appuser
USER appuser

# ✓ 不在镜像中存储密钥
# 错误 ❌
ENV API_KEY=sk-xxxx

# 正确 ✓ 使用运行时注入
ENV API_KEY_FILE=/run/secrets/api_key
COPY secrets/api_key.txt /run/secrets/api_key.txt

# ✓ 定期更新基础镜像
# 使用 Renovate 或 dependabot
FROM python:3.11-slim  # 定期更新版本

# ✓ 使用多阶段构建分离敏感内容
```

### 4. 性能优化

```dockerfile
# ✓ 复制依赖文件在先，源码在后
# 利用 Docker 缓存
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/  # 源码改变时，这行之后会重新执行

# ✓ 使用 COPY 而非 ADD
COPY . /app  # 简单明确

# ✓ 设置正确的工作目录
WORKDIR /app
```

### 5. 健康检查

```dockerfile
# HTTP 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# TCP 健康检查
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD nc -z localhost:8000 || exit 1

# Shell 健康检查
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD wget --quiet --tries=1 --spider http://localhost:8000/health || exit 1
```

---

## 🐛 常见Docker错误

### 1. 端口冲突

```bash
# 错误：端口已被占用
# Error: port is already allocated

# 解决：查看占用端口的进程
netstat -tulpn | grep 8000

# 或修改 docker-compose.yml 中的端口
ports:
  - "8001:8000"  # 主机8001映射到容器8000
```

### 2. 权限问题

```bash
# 错误：Permission denied
# 解决：修改文件权限
chmod -R 755 ./src

# 或在 Dockerfile 中创建用户
RUN groupadd -r appgroup && useradd -r -g appgroup appuser
USER appuser
```

### 3. 镜像构建失败

```bash
# 常见原因及解决：

# 1. 找不到 requirements.txt
COPY requirements.txt .
# 确保 requirements.txt 在项目根目录

# 2. pip 安装失败
RUN pip install --no-cache-dir -r requirements.txt
# 检查包的兼容性和版本

# 3. 找不到源码
COPY src/ ./src/
# 确保路径正确

# 查看构建日志
docker build -t my-app . --progress=plain
```

### 4. 容器无法启动

```bash
# 查看容器日志
docker-compose logs app

# 交互式进入容器排查
docker-compose run --rm app /bin/bash

# 检查容器状态
docker-compose ps

# 重新构建
docker-compose up -d --build
```

### 5. 内存不足

```bash
# 错误：OOMKilled
# 解决：增加 Docker 内存
# Docker Desktop → Settings → Resources → Memory
```

---

## ✅ 验收标准

完成 Day 18 的标志是：

1. **Dockerfile 可构建成功**
2. **docker-compose.yml 可启动完整系统**
3. **多阶段构建正确配置**
4. **.dockerignore 正确配置**
5. **镜像体积优化（< 500MB）**
6. **健康检查配置正确**
7. **非 root 用户运行**

### 自检清单

```
□ Dockerfile 存在且语法正确
□ docker-compose.yml 存在且可启动
□ .dockerignore 文件存在
□ 多阶段构建配置（dev/prod）
□ 使用非 root 用户
□ 健康检查已配置
□ 镜像成功构建
□ docker-compose up -d 成功
□ docker-compose logs 无错误
□ docker-compose down 可正常停止
```

---

## 🚀 今日作业

1. **必做**：为你的项目编写 Dockerfile
2. **必做**：编写 docker-compose.yml（包含所有依赖服务）
3. **必做**：创建 .dockerignore 文件
4. **必做**：实现多阶段构建（dev/prod）
5. **必做**：构建镜像并验证可运行

---

## 📚 扩展阅读

- [Docker 官方文档](https://docs.docker.com/)
- [Dockerfile 最佳实践](https://docs.docker.com/develop/develop-images/dockerfile_best-practices/)
- [docker-compose 文档](https://docs.docker.com/compose/)
- [Docker 安全指南](https://docs.docker.com/engine/security/)

---

**Day 18 完成！**
明天我们将学习如何在云服务器上部署你的应用！☁️

---

*课程进度：███████████████████████████████░░░░░░ 86% (18/21)*
