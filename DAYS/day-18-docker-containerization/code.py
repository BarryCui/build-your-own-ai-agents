#!/usr/bin/env python3
"""
Day 18: Docker容器化 — 打包你的应用
包含 Dockerfile, docker-compose.yml, .dockerignore 示例
"""

import os
import sys
from pathlib import Path

# ============================================================
# 第一部分：Dockerfile 模板
# ============================================================

DOCKERFILE_PRODUCTION = '''# ===========================================
# AI Agent - 生产环境 Dockerfile
# ===========================================

# 阶段1: 依赖安装
FROM python:3.11-slim AS builder

WORKDIR /app

# 安装构建依赖
RUN apt-get update && \\
    apt-get install -y --no-install-recommends \\
        gcc \\
        libffi-dev \\
        curl \\
        && rm -rf /var/lib/apt/lists/*

# 复制并安装 Python 依赖
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# 阶段2: 生产镜像
FROM python:3.11-slim AS production

# 创建非 root 用户（安全加固）
RUN groupadd -r appgroup && \\
    useradd -r -g appgroup appuser

WORKDIR /app

# 从 builder 阶段复制已安装的依赖
COPY --from=builder /root/.local /root/.local
COPY --from=builder /app/src ./src

# 复制静态文件和配置
COPY static/ ./static/
COPY templates/ ./templates/
COPY config/ ./config/

# 设置环境变量
ENV PATH=/root/.local/bin:$PATH \\
    PYTHONUNBUFFERED=1 \\
    PYTHONDONTWRITEBYTECODE=1 \\
    PYTHONPATH=/app \\
    LOG_LEVEL=INFO \\
    ENVIRONMENT=production

# 创建必要目录
RUN mkdir -p /app/logs /app/data && \\
    chown -R appuser:appgroup /app

# 切换到非 root 用户
USER appuser

# 暴露端口
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \\
    CMD curl -f http://localhost:8000/health || exit 1

# 启动命令
CMD ["python", "src/main.py"]
'''

DOCKERFILE_DEVELOPMENT = '''# ===========================================
# AI Agent - 开发环境 Dockerfile
# ===========================================

FROM python:3.11-slim

WORKDIR /app

# 安装开发依赖
RUN apt-get update && \\
    apt-get install -y --no-install-recommends \\
        git \\
        curl \\
        vim \\
        && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .
COPY requirements-dev.txt .

# 安装所有依赖（包含开发依赖）
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir -r requirements-dev.txt

# 复制源码
COPY src/ ./src/

# 环境变量
ENV PYTHONUNBUFFERED=1
ENV DEBUG=1
ENV LOG_LEVEL=DEBUG

# 挂载卷用于热重载（在 docker-compose 中配置）
VOLUME ["/app"]

# 开发命令（带热重载）
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
'''

# ============================================================
# 第二部分：docker-compose.yml
# ============================================================

DOCKER_COMPOSE_YML = '''version: "3.8"

# ===========================================
# AI Agent 服务编排
# ===========================================

services:
  # ---- 主应用服务 ----
  app:
    build:
      context: .
      dockerfile: Dockerfile
      target: production
    container_name: ai-agent-app
    ports:
      - "8000:8000"
    environment:
      - ENVIRONMENT=production
      - LOG_LEVEL=INFO
      - REDIS_HOST=redis
      - REDIS_PORT=6379
      - POSTGRES_HOST=postgres
      - POSTGRES_PORT=5432
      - POSTGRES_DB=${POSTGRES_DB:-agent_db}
      - POSTGRES_USER=${POSTGRES_USER:-agent_user}
      - POSTGRES_PASSWORD=${POSTGRES_PASSWORD:-changeme}
    depends_on:
      redis:
        condition: service_healthy
      postgres:
        condition: service_healthy
    restart: unless-stopped
    networks:
      - backend
    volumes:
      - ./logs:/app/logs
      - ./data:/app/data
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 10s

  # ---- Redis 缓存 ----
  redis:
    image: redis:7-alpine
    container_name: ai-agent-redis
    ports:
      - "6379:6379"
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    restart: unless-stopped
    networks:
      - backend
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 3

  # ---- PostgreSQL 数据库 ----
  postgres:
    image: postgres:15-alpine
    container_name: ai-agent-postgres
    ports:
      - "5432:5432"
    environment:
      POSTGRES_DB: ${POSTGRES_DB:-agent_db}
      POSTGRES_USER: ${POSTGRES_USER:-agent_user}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-changeme}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./scripts/init-db.sql:/docker-entrypoint-initdb.d/init.sql
    restart: unless-stopped
    networks:
      - backend
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER:-agent_user}"]
      interval: 10s
      timeout: 5s
      retries: 3

  # ---- Redis Commander (可选 - Redis GUI) ----
  redis-commander:
    image: rediscommander/redis-commander:latest
    container_name: ai-agent-redis-ui
    environment:
      - REDIS_HOSTS=local:redis:6379
    ports:
      - "8081:8081"
    depends_on:
      - redis
    restart: unless-stopped
    networks:
      - backend
    profiles:
      - tools  # 只在 docker-compose --profile tools 时启动

  # ---- pgAdmin (可选 - PostgreSQL GUI) ----
  pgadmin:
    image: dpage/pgadmin4:latest
    container_name: ai-agent-pgadmin
    environment:
      PGADMIN_DEFAULT_EMAIL: admin@example.com
      PGADMIN_DEFAULT_PASSWORD: admin
    ports:
      - "5050:80"
    depends_on:
      - postgres
    restart: unless-stopped
    networks:
      - backend
    profiles:
      - tools

networks:
  backend:
    driver: bridge

volumes:
  redis_data:
  postgres_data:
'''

DOCKER_COMPOSE_DEV_YML = '''version: "3.8"

# ===========================================
# AI Agent - 开发环境
# ===========================================

services:
  app:
    build:
      context: .
      dockerfile: Dockerfile.dev
      target: development
    container_name: ai-agent-dev
    ports:
      - "8000:8000"      # 主服务
      - "5678:5678"      # debugger
    environment:
      - DEBUG=1
      - LOG_LEVEL=DEBUG
      - REDIS_HOST=redis
      - REDIS_PORT=6379
      - POSTGRES_HOST=postgres
      - POSTGRES_PORT=5432
      - POSTGRES_DB=agent_dev
      - POSTGRES_USER=dev_user
      - POSTGRES_PASSWORD=dev_password
    depends_on:
      - redis
      - postgres
    volumes:
      - ./src:/app/src        # 源码热重载
      - ./logs:/app/logs
      - ./data:/app/data
    command: >
      python -m debugpy --listen 0.0.0.0:5678
      -m uvicorn src.main:app
      --host 0.0.0.0
      --port 8000
      --reload

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_dev_data:/data

  postgres:
    image: postgres:15-alpine
    ports:
      - "5432:5432"
    environment:
      POSTGRES_DB: agent_dev
      POSTGRES_USER: dev_user
      POSTGRES_PASSWORD: dev_password
    volumes:
      - postgres_dev_data:/var/lib/postgresql/data

volumes:
  redis_dev_data:
  postgres_dev_data:
'''

# ============================================================
# 第三部分：.dockerignore
# ============================================================

DOCKERIGNORE_CONTENT = '''# ===========================================
# Docker 构建忽略文件
# ===========================================

# ---- Git 版本控制 ----
.git
.gitignore
.gitattributes
.github/
.gitlab-ci.yml

# ---- Python ----
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
*.egg-info/
.eggs/
dist/
build/
*.egg
.venv/
venv/
ENV/
env/
.nox/

# ---- 测试和文档 ----
tests/
test/
*_test.py
*_tests.py
docs/
*.md
LICENSE
CHANGELOG*
CONTRIBUTING*

# ---- IDE 和编辑器 ----
.vscode/
.idea/
*.swp
*.swo
*~
.DS_Store
Thumbs.db

# ---- 环境文件（包含敏感信息）----
.env
.env.*
.env.local
*.env
secrets/
.keys/
*.pem
*.key
credentials/

# ---- 日志 ----
*.log
logs/
*.log.*

# ---- 临时文件 ----
tmp/
temp/
*.tmp
.cache/

# ---- Docker 相关（避免循环复制）----
Dockerfile*
docker-compose*.yml
.dockerignore

# ---- Node.js（如果有前端）----
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*
package-lock.json
yarn.lock

# ---- 其他 ----
*.bak
*.backup
*.swp
*.tmp
'''

# ============================================================
# 第四部分：辅助脚本
# ============================================================

BUILD_SCRIPT = '''#!/bin/bash
# ===========================================
# Docker 构建脚本
# ===========================================

set -e  # 遇到错误立即退出

# 颜色定义
RED='\\033[0;31m'
GREEN='\\033[0;32m'
YELLOW='\\033[1;33m'
NC='\\033[0m' # No Color

echo -e "${GREEN}🚀 开始构建 AI Agent Docker 镜像${NC}"

# 构建参数
IMAGE_NAME="ai-agent"
VERSION="${1:-latest}"
REGISTRY="${2:-}"

# 全量构建
echo -e "${YELLOW}📦 构建生产镜像...${NC}"
docker build \\
    --target production \\
    --tag "${IMAGE_NAME}:${VERSION}" \\
    --tag "${IMAGE_NAME}:latest" \\
    --file Dockerfile \\
    --progress=plain \\
    .

echo -e "${GREEN}✅ 生产镜像构建完成${NC}"

# 如果指定了 Registry，则推送
if [ -n "$REGISTRY" ]; then
    echo -e "${YELLOW}📤 推送镜像到 ${REGISTRY}...${NC}"
    docker tag "${IMAGE_NAME}:${VERSION}" "${REGISTRY}/${IMAGE_NAME}:${VERSION}"
    docker push "${REGISTRY}/${IMAGE_NAME}:${VERSION}"
    echo -e "${GREEN}✅ 推送完成${NC}"
fi

# 显示构建结果
echo ""
echo -e "${GREEN}📋 镜像信息:${NC}"
docker images "${IMAGE_NAME}"

echo ""
echo -e "${GREEN}✨ 构建成功！${NC}"
echo "使用以下命令启动:"
echo "  docker-compose up -d"
'''

DEPLOY_SCRIPT = '''#!/bin/bash
# ===========================================
# Docker 部署脚本
# ===========================================

set -e

RED='\\033[0;31m'
GREEN='\\033[0;32m'
YELLOW='\\033[1;33m'
NC='\\033[0m'

echo -e "${GREEN}🚀 AI Agent 部署脚本${NC}"

# 检查 docker 和 docker-compose
command -v docker >/dev/null 2>&1 || {
    echo -e "${RED}❌ Docker 未安装${NC}"
    exit 1
}

command -v docker-compose >/dev/null 2>&1 || {
    echo -e "${RED}❌ docker-compose 未安装${NC}"
    exit 1
}

# 环境检查
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  未找到 .env 文件，创建默认配置...${NC}"
    cat > .env << EOF
POSTGRES_DB=agent_db
POSTGRES_USER=agent_user
POSTGRES_PASSWORD=$(openssl rand -base64 32)
EOF
    echo -e "${GREEN}✅ .env 文件已创建，请编辑后重新运行${NC}"
    exit 1
fi

# 拉取最新代码（如果是在服务器上）
if [ -d ".git" ]; then
    echo -e "${YELLOW}📥 拉取最新代码...${NC}"
    git pull origin main
fi

# 构建并启动
echo -e "${YELLOW}🔨 构建镜像...${NC}"
docker-compose build --no-cache

echo -e "${YELLOW}🚀 启动服务...${NC}"
docker-compose up -d

# 等待服务健康
echo -e "${YELLOW}⏳ 等待服务启动...${NC}"
sleep 10

# 检查服务状态
echo ""
echo -e "${GREEN}📊 服务状态:${NC}"
docker-compose ps

# 检查健康状态
echo ""
echo -e "${GREEN}🏥 健康检查:${NC}"
curl -s http://localhost:8000/health || echo -e "${RED}❌ 服务不健康${NC}"

echo ""
echo -e "${GREEN}✅ 部署完成！${NC}"
echo "访问 http://localhost:8000"
'''

# ============================================================
# 第五部分：示例 requirements.txt
# ============================================================

REQUIREMENTS_TXT = '''# ===========================================
# AI Agent 依赖
# ===========================================

# Web 框架
fastapi==0.109.2
uvicorn[standard]==0.27.1
starlette==0.36.3

# 数据验证
pydantic==2.6.1
pydantic-settings==2.1.0

# 数据库
sqlalchemy==2.0.25
asyncpg==0.29.0
alembic==1.13.1

# 缓存
redis==5.0.1
aioredis==2.0.1

# AI / LLM
openai==1.12.0
langchain==0.1.4
langchain-community==0.0.17

# 向量数据库
chromadb==0.4.22
sentence-transformers==2.3.1

# HTTP 客户端
httpx==0.26.0
aiohttp==3.9.3

# 日志和监控
python-json-logger==2.0.7
prometheus-client==0.19.0

# 安全
python-dotenv==1.0.1
bcrypt==4.1.2
python-jose[cryptography]==3.3.0

# 工具
python-multipart==0.0.9
pillow==10.2.0
'''

# ============================================================
# 第六部分：主程序 - 文件生成器
# ============================================================

def create_docker_files(project_path: Path):
    """创建所有 Docker 相关文件"""
    
    print("=" * 60)
    print("🐳 Docker 容器化 - 文件生成器")
    print("=" * 60)
    
    # 创建目录
    dirs = [
        project_path,
        project_path / "scripts",
        project_path / "static",
        project_path / "templates",
        project_path / "config",
    ]
    
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
        print(f"  ✅ 创建目录: {d}")
    
    # 创建 Dockerfile
    dockerfile_path = project_path / "Dockerfile"
    dockerfile_path.write_text(DOCKERFILE_PRODUCTION)
    print(f"  ✅ 创建: Dockerfile (生产环境)")
    
    dockerfile_dev_path = project_path / "Dockerfile.dev"
    dockerfile_dev_path.write_text(DOCKERFILE_DEVELOPMENT)
    print(f"  ✅ 创建: Dockerfile.dev (开发环境)")
    
    # 创建 docker-compose.yml
    compose_path = project_path / "docker-compose.yml"
    compose_path.write_text(DOCKER_COMPOSE_YML)
    print(f"  ✅ 创建: docker-compose.yml")
    
    compose_dev_path = project_path / "docker-compose.dev.yml"
    compose_dev_path.write_text(DOCKER_COMPOSE_DEV_YML)
    print(f"  ✅ 创建: docker-compose.dev.yml")
    
    # 创建 .dockerignore
    dockerignore_path = project_path / ".dockerignore"
    dockerignore_path.write_text(DOCKERIGNORE_CONTENT)
    print(f"  ✅ 创建: .dockerignore")
    
    # 创建 requirements.txt
    req_path = project_path / "requirements.txt"
    req_path.write_text(REQUIREMENTS_TXT)
    print(f"  ✅ 创建: requirements.txt")
    
    # 创建构建脚本
    build_script_path = project_path / "scripts" / "build.sh"
    build_script_path.write_text(BUILD_SCRIPT)
    build_script_path.chmod(0o755)
    print(f"  ✅ 创建: scripts/build.sh")
    
    # 创建部署脚本
    deploy_script_path = project_path / "scripts" / "deploy.sh"
    deploy_script_path.write_text(DEPLOY_SCRIPT)
    deploy_script_path.chmod(0o755)
    print(f"  ✅ 创建: scripts/deploy.sh")
    
    # 创建示例 .env 文件
    env_example_path = project_path / ".env.example"
    env_example_path.write_text('''# Environment Configuration
ENVIRONMENT=production
LOG_LEVEL=INFO

# Database
POSTGRES_DB=agent_db
POSTGRES_USER=agent_user
POSTGRES_PASSWORD=your_secure_password_here

# Redis
REDIS_HOST=redis
REDIS_PORT=6379

# Application
APP_HOST=0.0.0.0
APP_PORT=8000
''')
    print(f"  ✅ 创建: .env.example")
    
    # 创建数据库初始化脚本
    init_db_path = project_path / "scripts" / "init-db.sql"
    init_db_path.write_text('''-- AI Agent 数据库初始化脚本

-- 创建扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 创建表（根据项目需求调整）
CREATE TABLE IF NOT EXISTS conversations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id VARCHAR(255) NOT NULL,
    user_message TEXT NOT NULL,
    assistant_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_conversations_session ON conversations(session_id);
CREATE INDEX idx_conversations_created ON conversations(created_at);

-- 授予权限
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO agent_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO agent_user;
''')
    print(f"  ✅ 创建: scripts/init-db.sql")
    
    print("\n" + "=" * 60)
    print("✅ 所有 Docker 文件创建完成！")
    print("=" * 60)


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Day 18 Docker 容器化工具")
    parser.add_argument("--path", default=".", help="项目路径")
    parser.add_argument("--list", action="store_true", help="列出所有生成的配置")
    parser.add_argument("--validate", action="store_true", help="验证 Docker 环境")
    
    args = parser.parse_args()
    project_path = Path(args.path).resolve()
    
    if args.validate:
        # 验证 Docker 环境
        import subprocess
        print("=" * 60)
        print("🔍 验证 Docker 环境")
        print("=" * 60)
        
        tools = [
            ("Docker", ["docker", "--version"]),
            ("Docker Compose", ["docker-compose", "--version"]),
        ]
        
        all_ok = True
        for name, cmd in tools:
            try:
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    print(f"  ✅ {name}: {result.stdout.strip()}")
                else:
                    print(f"  ❌ {name}: 未安装或不可用")
                    all_ok = False
            except FileNotFoundError:
                print(f"  ❌ {name}: 未找到")
                all_ok = False
        
        if all_ok:
            print("\n✅ Docker 环境就绪！")
        else:
            print("\n⚠️ Docker 环境有问题，请先安装 Docker")
        
        return
    
    if args.list:
        print("=" * 60)
        print("📁 将创建的文件")
        print("=" * 60)
        files = [
            "Dockerfile (生产环境)",
            "Dockerfile.dev (开发环境)",
            "docker-compose.yml (生产编排)",
            "docker-compose.dev.yml (开发编排)",
            ".dockerignore",
            "requirements.txt",
            ".env.example",
            "scripts/build.sh",
            "scripts/deploy.sh",
            "scripts/init-db.sql",
        ]
        for f in files:
            print(f"  - {f}")
        return
    
    # 创建所有文件
    create_docker_files(project_path)
    
    print("\n" + "=" * 60)
    print("📝 使用方法")
    print("=" * 60)
    print("""
1. 构建生产镜像:
   ./scripts/build.sh

2. 启动所有服务:
   docker-compose up -d

3. 启动开发环境:
   docker-compose -f docker-compose.dev.yml up -d

4. 查看日志:
   docker-compose logs -f app

5. 停止服务:
   docker-compose down

6. 完全清理:
   docker-compose down -v
""")


if __name__ == "__main__":
    main()
