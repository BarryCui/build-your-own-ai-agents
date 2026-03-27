#!/usr/bin/env python3
"""
Day 19: 生产部署 — Nginx、云服务器、域名
包含 Nginx 配置模板、部署脚本、证书申请脚本等
"""

import os
import sys
from pathlib import Path
from datetime import datetime

# ============================================================
# 第一部分：Nginx 配置文件模板
# ============================================================

NGINX_CONFIG_TEMPLATE = '''# ===========================================
# AI Agent - Nginx 反向代理配置
# ===========================================

# HTTP 服务器（强制跳转 HTTPS）
server {
    listen 80;
    server_name {domain};
    
    # Let's Encrypt 验证
    location /.well-known/acme-challenge/ {
        root /var/www/html;
        allow all;
    }
    
    # 其他请求跳转到 HTTPS
    location / {
        return 301 https://$server_name$request_uri;
    }
}

# HTTPS 服务器
server {
    listen 443 ssl http2;
    server_name {domain};
    
    # -----------------------------------------
    # SSL 证书配置（Certbot 自动管理）
    # -----------------------------------------
    ssl_certificate /etc/letsencrypt/live/{domain}/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/{domain}/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;
    
    # SSL 优化
    ssl_session_timeout 1d;
    ssl_session_cache shared:SSL:50m;
    ssl_session_tickets off;
    
    # 现代 TLS 配置
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    
    # HSTS
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    
    # 安全头
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
    
    # -----------------------------------------
    # 日志配置
    # -----------------------------------------
    access_log /var/log/nginx/{domain}.access.log;
    error_log /var/log/nginx/{domain}.error.log;
    
    # -----------------------------------------
    # Gzip 压缩
    # -----------------------------------------
    gzip on;
    gzip_vary on;
    gzip_proxied any;
    gzip_comp_level 6;
    gzip_types text/plain text/css text/xml application/json application/javascript 
               application/xml application/xml+rss text/javascript application/x-javascript;
    gzip_min_length 1000;
    
    # -----------------------------------------
    # 主应用代理
    # -----------------------------------------
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        
        # 请求头转发
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Host $host;
        proxy_set_header X-Forwarded-Port $server_port;
        
        # 超时配置
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
        
        # 缓冲配置
        proxy_buffering on;
        proxy_buffer_size 4k;
        proxy_buffers 8 4k;
        proxy_busy_buffers_size 8k;
        
        # WebSocket 支持
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        
        # 缓存控制
        proxy_cache_bypass $http_upgrade;
    }
    
    # -----------------------------------------
    # 健康检查端点（独立，不走代理）
    # -----------------------------------------
    location /health {
        proxy_pass http://127.0.0.1:8000/health;
        proxy_http_version 1.1;
        access_log off;
        
        # 健康检查不计入日志
        keepalive_timeout 0;
    }
    
    # -----------------------------------------
    # 静态文件（如果有）
    # -----------------------------------------
    location /static {
        alias /app/static;
        expires 30d;
        add_header Cache-Control "public, immutable";
        
        # 安全
        add_header X-Content-Type-Options "nosniff" always;
    }
    
    # -----------------------------------------
    # 媒体文件
    # -----------------------------------------
    location /media {
        alias /app/media;
        expires 7d;
        add_header Cache-Control "public";
    }
    
    # -----------------------------------------
    # API 限流
    # -----------------------------------------
    location /api/ {
        limit_req zone=api_limit burst=20 nodelay;
        proxy_pass http://127.0.0.1:8000;
        # ... 其他 proxy_set_header ...
    }
    
    # -----------------------------------------
    # Let's Encrypt 验证
    # -----------------------------------------
    location /.well-known/acme-challenge/ {
        root /var/www/html;
        allow all;
    }
    
    # -----------------------------------------
    # 禁止访问的文件
    # -----------------------------------------
    location ~ /\\. {
        deny all;
    }
    
    location ~* \\.(env|git|htaccess|htpasswd|ini|log|sh|sql|conf|bak)$ {
        deny all;
    }
}

# ===========================================
# HTTP/2 服务器（可选，备用）
# ===========================================
# server {
#     listen 8443 ssl http2;
#     server_name {domain};
#     # ... 类似配置 ...
# }
'''

# Rate Limiting 配置
NGINX_RATE_LIMIT = '''
# /etc/nginx/conf.d/ratelimit.conf

# 限制区域定义
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;
limit_req_zone $binary_remote_addr zone=login_limit:10m rate=1r/s;

# 连接限制
limit_conn_zone $binary_remote_addr zone=addr:10m;
'''

# ============================================================
# 第二部分：部署脚本
# ============================================================

DEPLOY_SCRIPT = '''#!/bin/bash
# ===========================================
# AI Agent - 生产环境部署脚本
# ===========================================

set -e  # 遇到错误立即退出

# -----------------------------------------
# 颜色定义
# -----------------------------------------
RED='\\033[0;31m'
GREEN='\\033[0;32m'
YELLOW='\\033[1;33m'
BLUE='\\033[0;34m'
NC='\\033[0m' # No Color

# -----------------------------------------
# 日志函数
# -----------------------------------------
log_info() { echo -e "${GREEN}[INFO]${NC} $(date '+%Y-%m-%d %H:%M:%S') $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $(date '+%Y-%m-%d %H:%M:%S') $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $(date '+%Y-%m-%d %H:%M:%S') $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $(date '+%Y-%m-%d %H:%M:%S') $1"; }

# -----------------------------------------
# 配置变量
# -----------------------------------------
PROJECT_DIR="/opt/ai-agent"
BACKUP_DIR="/opt/backups"
DOCKER_COMPOSE_FILE="docker-compose.yml"
DOMAIN="{domain}"
EMAIL="{email}"
PORT={port}

# -----------------------------------------
# 备份函数
# -----------------------------------------
backup() {
    log_info "开始备份..."
    
    TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    BACKUP_PATH="$BACKUP_DIR/backup_$TIMESTAMP"
    
    mkdir -p "$BACKUP_PATH"
    
    if [ -d "$PROJECT_DIR" ]; then
        # 备份代码和配置
        cp -r "$PROJECT_DIR/src" "$BACKUP_PATH/" 2>/dev/null || true
        cp -r "$PROJECT_DIR/$DOCKER_COMPOSE_FILE" "$BACKUP_PATH/" 2>/dev/null || true
        cp -r "$PROJECT_DIR/.env" "$BACKUP_PATH/" 2>/dev/null || true
        
        # Docker 镜像备份（可选）
        if command -v docker &> /dev/null; then
            log_info "备份 Docker 镜像..."
            docker save -o "$BACKUP_PATH/image.tar" ai-agent:latest 2>/dev/null || true
        fi
        
        log_success "备份完成: $BACKUP_PATH"
    else
        log_warn "项目目录不存在，跳过备份"
    fi
    
    # 清理旧备份（保留最近 7 天）
    find "$BACKUP_DIR" -type d -name "backup_*" -mtime +7 -exec rm -rf {} \\; 2>/dev/null || true
}

# -----------------------------------------
# 代码拉取函数
# -----------------------------------------
pull_code() {
    log_info "拉取最新代码..."
    
    cd "$PROJECT_DIR"
    
    if [ -d ".git" ]; then
        git fetch origin main
        LOCAL=$(git rev-parse HEAD)
        REMOTE=$(git rev-parse origin/main)
        
        if [ "$LOCAL" = "$REMOTE" ]; then
            log_warn "代码已是最新，无需更新"
            return 0
        fi
        
        log_info "正在拉取更新..."
        git pull origin main
        
        # 检测依赖变化
        if [ -f "requirements.txt" ]; then
            log_info "检测到依赖文件变化"
        fi
    else
        log_warn "不是 Git 仓库，跳过拉取"
    fi
}

# -----------------------------------------
# Docker 构建函数
# -----------------------------------------
build_image() {
    log_info "构建 Docker 镜像..."
    
    cd "$PROJECT_DIR"
    
    # 使用 BuildKit 加速构建
    export DOCKER_BUILDKIT=1
    
    docker build \\
        --target production \\
        --tag ai-agent:latest \\
        --cache-from ai-agent:latest \\
        --network=host \\
        .
    
    log_success "镜像构建完成: ai-agent:latest"
}

# -----------------------------------------
# 服务管理函数
# -----------------------------------------
stop_services() {
    log_info "停止旧服务..."
    
    cd "$PROJECT_DIR"
    
    docker-compose down --remove-orphans || true
    
    # 确保端口空闲
    if netstat -tuln | grep -q ":$PORT "; then
        log_warn "端口 $PORT 仍被占用，尝试清理..."
        fuser -k $PORT/tcp 2>/dev/null || true
        sleep 2
    fi
}

start_services() {
    log_info "启动新服务..."
    
    cd "$PROJECT_DIR"
    
    # 构建并启动
    docker-compose up -d --build
    
    # 等待启动
    log_info "等待服务启动..."
    sleep 15
}

# -----------------------------------------
# 健康检查函数
# -----------------------------------------
health_check() {
    log_info "执行健康检查..."
    
    MAX_RETRIES=30
    RETRY_INTERVAL=2
    
    for i in $(seq 1 $MAX_RETRIES); do
        # HTTPS 检查
        if curl -sf --max-time 5 "https://$DOMAIN/health" > /dev/null 2>&1; then
            log_success "✅ 健康检查通过 (https://$DOMAIN)"
            return 0
        fi
        
        # HTTP 检查（备用）
        if curl -sf --max-time 5 "http://127.0.0.1:$PORT/health" > /dev/null 2>&1; then
            log_success "✅ 健康检查通过 (http://127.0.0.1:$PORT)"
            return 0
        fi
        
        echo -ne "\\r 等待服务启动... ($i/$MAX_RETRIES) "
        sleep $RETRY_INTERVAL
    done
    
    echo ""
    log_error "❌ 健康检查失败"
    
    # 显示日志
    log_error "--- 最近日志 ---"
    docker-compose logs --tail=20 app
    
    return 1
}

# -----------------------------------------
# Nginx 重载函数
# -----------------------------------------
reload_nginx() {
    log_info "重载 Nginx..."
    
    if command -v nginx &> /dev/null; then
        nginx -t && systemctl reload nginx
        log_success "Nginx 重载完成"
    else
        log_warn "Nginx 未安装"
    fi
}

# -----------------------------------------
# SSL 证书检查函数
# -----------------------------------------
check_ssl() {
    log_info "检查 SSL 证书..."
    
    CERT_PATH="/etc/letsencrypt/live/$DOMAIN/fullchain.pem"
    
    if [ -f "$CERT_PATH" ]; then
        EXPIRY=$(openssl x509 -in "$CERT_PATH" -noout -enddate 2>/dev/null | cut -d= -f2)
        log_info "证书到期时间: $EXPIRY"
    else
        log_warn "SSL 证书不存在，请先申请: certbot --nginx -d $DOMAIN"
    fi
}

# -----------------------------------------
# 清理函数
# -----------------------------------------
cleanup() {
    log_info "清理临时文件..."
    
    # 清理 Docker 构建缓存
    docker builder prune -f --filter "until=24h" 2>/dev/null || true
    
    # 清理日志
    find "$PROJECT_DIR/logs" -name "*.log" -mtime +7 -delete 2>/dev/null || true
}

# -----------------------------------------
# 主流程
# -----------------------------------------
main() {
    echo "=========================================="
    echo "   🚀 AI Agent 部署脚本"
    echo "   域名: $DOMAIN"
    echo "   时间: $(date)"
    echo "=========================================="
    echo ""
    
    # 前置检查
    if [ "$EUID" -eq 0 ]; then
        log_warn "建议不要使用 root 用户运行"
    fi
    
    # 执行部署步骤
    check_ssl
    backup
    pull_code
    stop_services
    build_image
    start_services
    reload_nginx
    
    if health_check; then
        cleanup
        echo ""
        echo "=========================================="
        log_success "✅ 部署完成！"
        echo "=========================================="
        echo ""
        echo "访问地址: https://$DOMAIN"
        echo "健康检查: https://$DOMAIN/health"
        echo "日志查看: docker-compose logs -f app"
        echo ""
    else
        echo ""
        echo "=========================================="
        log_error "❌ 部署失败，请检查日志"
        echo "=========================================="
        exit 1
    fi
}

# 执行
main "$@"
'''

# ============================================================
# 第三部分：SSL 证书申请脚本
# ============================================================

CERTBOT_SCRIPT = '''#!/bin/bash
# ===========================================
# Let's Encrypt SSL 证书申请脚本
# ===========================================

set -e

DOMAIN="{domain}"
EMAIL="{email}"
WEBROOT="/var/www/html"

# 安装 Certbot
install_certbot() {
    echo "安装 Certbot..."
    
    if command -v certbot &> /dev/null; then
        echo "Certbot 已安装"
        return 0
    fi
    
    # Ubuntu/Debian
    if [ -f /etc/debian_version ]; then
        apt update
        apt install -y certbot python3-certbot-nginx
    # CentOS/RHEL
    elif [ -f /etc/redhat-release ]; then
        yum install -y epel-release
        yum install -y certbot python3-certbot-nginx
    else
        # Snap 方式（通用）
        snap install certbot --classic
        ln -sf /snap/bin/certbot /usr/bin/certbot
    fi
}

# 准备 Webroot
prepare_webroot() {
    echo "准备 Webroot..."
    mkdir -p "$WEBROOT"
    chmod -R 755 "$WEBROOT"
}

# 创建临时 Nginx 配置
create_temp_config() {
    echo "创建临时 Nginx 配置..."
    
    cat > /etc/nginx/sites-available/temp-certbot <<EOF
server {{
    listen 80;
    server_name {domain};
    
    location /.well-known/acme-challenge/ {{
        root {webroot};
        allow all;
    }}
    
    location / {{
        return 404 "Please use the certbot endpoint";
    }}
}}
EOF

    ln -sf /etc/nginx/sites-available/temp-certbot /etc/nginx/sites-enabled/temp-certbot 2>/dev/null || true
    
    # 测试并重载
    nginx -t && nginx -s reload
}

# 申请证书
obtain_cert() {
    echo "申请 SSL 证书..."
    
    certbot certonly \\
        --webroot \\
        -w "$WEBROOT" \\
        -d "$DOMAIN" \\
        --email "$EMAIL" \\
        --agree-tos \\
        --non-interactive \\
        --expand \\
        --keep-until-expiring
    
    echo "证书申请完成"
}

# 配置自动续期
setup_renewal() {
    echo "配置自动续期..."
    
    # 测试续期
    certbot renew --dry-run
    
    # 添加 cron 任务
    (crontab -l 2>/dev/null | grep -v "certbot renew"; echo "0 0 * * * certbot renew --quiet --deploy-hook 'systemctl reload nginx'") | crontab -
    
    echo "自动续期配置完成"
}

# 主函数
main() {
    echo "=========================================="
    echo "   🔒 Let's Encrypt SSL 证书申请"
    echo "   域名: $DOMAIN"
    echo "=========================================="
    echo ""
    
    install_certbot
    prepare_webroot
    create_temp_config
    obtain_cert
    setup_renewal
    
    echo ""
    echo "=========================================="
    echo "✅ 证书申请完成！"
    echo "=========================================="
    echo ""
    echo "证书位置: /etc/letsencrypt/live/$DOMAIN/"
    echo "请在 Nginx 配置中使用这些证书"
}

main "$@"
'''

# ============================================================
# 第四部分：监控配置
# ============================================================

PROMETHEUS_CONFIG = '''# prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

alerting:
  alertmanagers:
    - static_configs:
        - targets: []

rule_files: []

scrape_configs:
  # Prometheus 自身
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  # AI Agent 应用
  - job_name: 'ai-agent'
    static_configs:
      - targets: ['app:8000']
    metrics_path: '/metrics'
    scrape_interval: 10s
'''

GRAFANA_DASHBOARD = '''# Grafana Dashboard JSON (部分)
{
  "dashboard": {
    "title": "AI Agent Monitor",
    "panels": [
      {
        "title": "Request Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(http_requests_total[5m])",
            "legendFormat": "{{method}} {{path}}"
          }
        ]
      },
      {
        "title": "Latency P99",
        "type": "graph", 
        "targets": [
          {
            "expr": "histogram_quantile(0.99, rate(http_request_duration_seconds_bucket[5m]))",
            "legendFormat": "P99"
          }
        ]
      },
      {
        "title": "Error Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(http_requests_total{status=~\"5..\"}[5m])",
            "legendFormat": "5xx Errors"
          }
        ]
      },
      {
        "title": "Token Usage",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(token_usage_total[1h])",
            "legendFormat": "Tokens/hour"
          }
        ]
      }
    ]
  }
}
'''

# ============================================================
# 第五部分：主程序 - 配置生成器
# ============================================================

def create_deployment_files(project_path: Path, domain: str = "example.com", email: str = "admin@example.com"):
    """创建所有部署相关文件"""
    
    print("=" * 60)
    print("☁️  生产部署配置生成器")
    print("=" * 60)
    
    # 替换变量
    nginx_config = NGINX_CONFIG_TEMPLATE.format(domain=domain, webroot="/var/www/html")
    deploy_script = DEPLOY_SCRIPT.format(domain=domain, email=email, port=8000)
    certbot_script = CERTBOT_SCRIPT.format(domain=domain, email=email, webroot="/var/www/html")
    
    # 创建目录
    dirs = [
        project_path,
        project_path / "deploy",
        project_path / "nginx",
        project_path / "monitoring",
        project_path / "scripts",
    ]
    
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
        print(f"  ✅ 创建目录: {d}")
    
    # Nginx 配置
    nginx_path = project_path / "nginx" / f"{domain}.conf"
    nginx_path.write_text(nginx_config)
    print(f"  ✅ 创建: nginx/{domain}.conf")
    
    # Nginx 限流配置
    ratelimit_path = project_path / "nginx" / "ratelimit.conf"
    ratelimit_path.write_text(NGINX_RATE_LIMIT)
    print(f"  ✅ 创建: nginx/ratelimit.conf")
    
    # 部署脚本
    deploy_path = project_path / "deploy" / "deploy.sh"
    deploy_path.write_text(deploy_script)
    deploy_path.chmod(0o755)
    print(f"  ✅ 创建: deploy/deploy.sh")
    
    # Certbot 脚本
    certbot_path = project_path / "deploy" / "setup-ssl.sh"
    certbot_path.write_text(certbot_script)
    certbot_path.chmod(0o755)
    print(f"  ✅ 创建: deploy/setup-ssl.sh")
    
    # Prometheus 配置
    prom_path = project_path / "monitoring" / "prometheus.yml"
    prom_path.write_text(PROMETHEUS_CONFIG)
    print(f"  ✅ 创建: monitoring/prometheus.yml")
    
    # Grafana Dashboard
    grafana_path = project_path / "monitoring" / "dashboard.json"
    grafana_path.write_text(GRAFANA_DASHBOARD)
    print(f"  ✅ 创建: monitoring/dashboard.json")
    
    # systemd 服务文件
    systemd_service = f'''[Unit]
Description=AI Agent Service
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory={project_path}
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
'''
    
    systemd_path = project_path / "deploy" / "ai-agent.service"
    systemd_path.write_text(systemd_service)
    print(f"  ✅ 创建: deploy/ai-agent.service")
    
    # 服务器初始化脚本
    init_script = f'''#!/bin/bash
# 服务器初始化脚本

set -e

echo "开始服务器初始化..."

# 更新系统
apt update && apt upgrade -y

# 安装 Docker
curl -fsSL https://get.docker.com | sh
systemctl enable docker

# 安装 Docker Compose
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# 安装 Nginx
apt install -y nginx certbot python3-certbot-nginx

# 配置防火墙
ufw default deny incoming
ufw default allow outgoing
ufw allow ssh
ufw allow http
ufw allow https
ufw --force enable

# 创建项目目录
mkdir -p {project_path}

# 下载项目
git clone https://your-repo/ai-agent.git {project_path}

echo "初始化完成！请运行:"
echo "  cd {project_path}"
echo "  ./deploy/setup-ssl.sh"
echo "  ./deploy/deploy.sh"
'''
    
    init_path = project_path / "deploy" / "init-server.sh"
    init_path.write_text(init_script)
    init_path.chmod(0o755)
    print(f"  ✅ 创建: deploy/init-server.sh")
    
    print("\n" + "=" * 60)
    print("✅ 所有部署文件创建完成！")
    print("=" * 60)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Day 19 生产部署配置工具")
    parser.add_argument("--path", default=".", help="项目路径")
    parser.add_argument("--domain", default="example.com", help="域名")
    parser.add_argument("--email", default="admin@example.com", help="管理员邮箱")
    
    args = parser.parse_args()
    project_path = Path(args.path).resolve()
    
    create_deployment_files(project_path, args.domain, args.email)
    
    print("\n" + "=" * 60)
    print("📝 部署步骤")
    print("=" * 60)
    print("""
1. 在云服务器上运行初始化脚本:
   ./deploy/init-server.sh

2. 申请 SSL 证书:
   ./deploy/setup-ssl.sh --domain your-domain.com

3. 部署应用:
   ./deploy/deploy.sh

4. 检查状态:
   docker-compose ps
   nginx -t
   systemctl status nginx
""")


if __name__ == "__main__":
    main()
