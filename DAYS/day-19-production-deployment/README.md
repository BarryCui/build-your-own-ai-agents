# Day 19: 生产部署 — Nginx、云服务器、域名

## 🎯 今日目标

恭喜你！经过 18 天的学习，你的 AI Agent 已经完整了。今天我们将把它部署到云服务器上，让全世界都能访问！

**今日任务：**
1. 选择并购买云服务器
2. 配置 Nginx 反向代理
3. 申请 Let's Encrypt 免费 HTTPS 证书
4. 配置 DNS 域名解析
5. 编写自动化部署脚本

---

## 🖥️ 云服务器选择

### 推荐云服务商

| 服务商 | 推荐产品 | 价格范围 | 特点 |
|--------|---------|---------|------|
| 阿里云 | 轻量应用服务器 | ¥60-200/月 | 国内访问快，稳定 |
| 腾讯云 | 轻量应用服务器 | ¥60-200/月 | QQ/微信登录方便 |
| AWS | EC2 Lightsail | $3.5/月起 | 全球节点，功能全 |
| Vultr | Cloud Compute | $6/月起 | 性价比高 |

### 服务器配置建议

**最低配置（学习/测试）：**
- CPU: 1核
- 内存: 1-2GB
- 硬盘: 40GB SSD
- 带宽: 1Mbps

**生产配置（小规模用户）：**
- CPU: 2核
- 内存: 4GB
- 硬盘: 80GB SSD
- 带宽: 5Mbps

### 操作系统选择

推荐 **Ubuntu 22.04 LTS** 或 **Debian 12**：
- 稳定可靠
- 社区支持好
- Docker 兼容性好

---

## 🌐 Nginx反向代理配置

### 什么是反向代理？

```
用户请求 → Nginx (80/443) → Docker容器 (8000)
              ↓
         静态文件 /health
              ↓
         其他请求转发到后端
```

### 安装 Nginx

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install nginx

# 启动并设置开机自启
sudo systemctl start nginx
sudo systemctl enable nginx

# 检查状态
sudo systemctl status nginx
```

### Nginx 配置文件

```nginx
# /etc/nginx/sites-available/ai-agent

server {
    listen 80;
    server_name your-domain.com;  # 替换为你的域名
    
    # 日志
    access_log /var/log/nginx/ai-agent.access.log;
    error_log /var/log/nginx/ai-agent.error.log;
    
    # Gzip 压缩
    gzip on;
    gzip_types text/plain application/json application/javascript text/css;
    gzip_min_length 1000;
    
    # 代理配置
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        
        # 请求头转发
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 超时设置
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
        
        # WebSocket 支持（如果需要）
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
    
    # 静态文件（如果有）
    location /static {
        alias /app/static;
        expires 30d;
    }
    
    # 健康检查端点
    location /health {
        proxy_pass http://127.0.0.1:8000/health;
        access_log off;
    }
}
```

### 启用配置

```bash
# 创建软链接
sudo ln -s /etc/nginx/sites-available/ai-agent /etc/nginx/sites-enabled/

# 测试配置
sudo nginx -t

# 重载 Nginx
sudo systemctl reload nginx
```

---

## 🔒 HTTPS配置（Let's Encrypt）

### 为什么需要 HTTPS？

1. **安全**：加密传输，防止中间人攻击
2. **信任**：浏览器显示安全锁
3. **SEO**：搜索引擎偏好 HTTPS
4. **功能**：某些浏览器 API 需要安全上下文

### Certbot 安装

```bash
# Ubuntu
sudo apt update
sudo apt install certbot python3-certbot-nginx

# 或者使用 Snap
sudo snap install certbot --classic
```

### 申请证书

```bash
# 自动配置 Nginx
sudo certbot --nginx -d your-domain.com

# 只申请证书，不修改 Nginx
sudo certbot certonly --nginx -d your-domain.com
```

### 证书续期

Let's Encrypt 证书有效期为 90 天，Certbot 自动配置续期：

```bash
# 测试自动续期
sudo certbot renew --dry-run

# 手动续期
sudo certbot renew
```

### 续期 Cron 任务

```bash
# 编辑 crontab
sudo crontab -e

# 添加（每天凌晨2点检查续期）
0 2 * * * certbot renew --quiet
```

---

## 📝 DNS域名解析

### DNS 记录类型

| 记录类型 | 用途 | 示例 |
|---------|------|------|
| A | 域名指向 IPv4 | @ → 123.45.67.89 |
| AAAA | 域名指向 IPv6 | @ → 2001:db8::1 |
| CNAME | 域名别名 | www → @ |
| MX | 邮件服务器 | @ → mail.example.com |
| TXT | 文本记录（验证） | @ → "v=spf1 ..." |

### 添加 DNS 记录

以阿里云 DNS 为例：

```
记录类型：A
主机记录：@
记录值：你的服务器IP
TTL：600（10分钟）
```

### 验证 DNS

```bash
# 检查 DNS 解析
nslookup your-domain.com

# 或
dig your-domain.com

# 检查传播（全球 DNS 节点）
dig @8.8.8.8 your-domain.com
```

### 完整 HTTPS 配置

申请证书后，Nginx 配置会自动更新：

```nginx
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;  # 强制 HTTPS
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    # SSL 证书（Certbot 自动添加）
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;
    
    # 安全头
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        # ... 其他代理配置
    }
}
```

---

## 🔄 自动化部署脚本

### 部署脚本 deploy.sh

```bash
#!/bin/bash
# ===========================================
# AI Agent 自动化部署脚本
# ===========================================

set -e  # 遇到错误退出

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# 项目配置
PROJECT_DIR="/opt/ai-agent"
DOMAIN="your-domain.com"
BACKUP_DIR="/opt/backups"

# 1. 备份当前版本
backup() {
    log_info "备份当前版本..."
    BACKUP_NAME="backup_$(date +%Y%m%d_%H%M%S)"
    mkdir -p $BACKUP_DIR/$BACKUP_NAME
    
    if [ -d "$PROJECT_DIR" ]; then
        cp -r $PROJECT_DIR/* $BACKUP_DIR/$BACKUP_NAME/
        log_info "备份完成: $BACKUP_DIR/$BACKUP_NAME"
    fi
}

# 2. 拉取最新代码
pull_code() {
    log_info "拉取最新代码..."
    cd $PROJECT_DIR
    
    if [ -d ".git" ]; then
        git pull origin main
    else
        log_warn "不是 Git 仓库，跳过拉取"
    fi
}

# 3. 构建 Docker 镜像
build() {
    log_info "构建 Docker 镜像..."
    docker build -t ai-agent:latest $PROJECT_DIR
}

# 4. 停止旧容器
stop_old() {
    log_info "停止旧容器..."
    docker-compose -f $PROJECT_DIR/docker-compose.yml down || true
}

# 5. 启动新容器
start_new() {
    log_info "启动新容器..."
    docker-compose -f $PROJECT_DIR/docker-compose.yml up -d
}

# 6. 健康检查
health_check() {
    log_info "健康检查..."
    sleep 10
    
    for i in {1..30}; do
        if curl -sf https://$DOMAIN/health > /dev/null; then
            log_info "✅ 健康检查通过"
            return 0
        fi
        log_warn "等待服务启动... ($i/30)"
        sleep 2
    done
    
    log_error "❌ 健康检查失败"
    return 1
}

# 主流程
main() {
    log_info "🚀 开始部署 AI Agent..."
    
    backup
    pull_code
    build
    stop_old
    start_new
    health_check
    
    log_info "✅ 部署完成！访问 https://$DOMAIN"
}

main "$@"
```

### 服务器初始化脚本

```bash
#!/bin/bash
# ===========================================
# 服务器初始化脚本
# ===========================================

set -e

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

# 安装防火墙
apt install -y ufw
ufw default deny incoming
ufw default allow outgoing
ufw allow ssh
ufw allow http
ufw allow https
ufw enable

# 创建项目目录
mkdir -p /opt/ai-agent
cd /opt/ai-agent

# 克隆代码（或上传）
git clone https://github.com/your-repo/ai-agent.git .

# 配置环境变量
cp .env.example .env
nano .env  # 编辑配置

# 启动服务
docker-compose up -d

echo "✅ 服务器初始化完成！"
```

---

## 📊 监控和告警配置

### Prometheus + Grafana 监控

```yaml
# docker-compose.monitoring.yml
version: "3.8"

services:
  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'

  grafana:
    image: grafana/grafana:latest
    ports:
      - "3000:3000"
    volumes:
      - grafana_data:/var/lib/grafana
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin

volumes:
  prometheus_data:
  grafana_data:
```

### 告警规则

```yaml
# prometheus/alerts.yml
groups:
  - name: ai-agent
    rules:
      - alert: HighErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.05
        for: 5m
        annotations:
          summary: "High error rate detected"
          
      - alert: HighLatency
        expr: histogram_quantile(0.99, rate(http_request_duration_seconds_bucket[5m])) > 3
        for: 5m
        annotations:
          summary: "High latency detected"
```

---

## 🐛 常见生产环境问题

### 502 Bad Gateway

**原因**：Nginx 无法连接到后端服务

**解决**：
```bash
# 检查后端服务是否运行
docker-compose ps

# 检查容器日志
docker-compose logs app

# 检查端口
curl http://127.0.0.1:8000/health
```

### 504 Gateway Timeout

**原因**：后端处理超时

**解决**：
```nginx
# 增加超时时间
proxy_connect_timeout 300s;
proxy_send_timeout 300s;
proxy_read_timeout 300s;
```

### 内存不足 (OOM)

**原因**：服务器内存不够

**解决**：
```bash
# 查看内存使用
free -h
docker stats

# 增加 swap
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### 磁盘空间不足

```bash
# 查看磁盘使用
df -h

# 清理 Docker
docker system prune -a
docker volume prune

# 清理日志
journalctl --vacuum-time=7d
```

---

## ✅ 验收标准

完成 Day 19 的标志是：

1. **云服务器已购买并初始化**
2. **Nginx 反向代理已配置**
3. **Let's Encrypt HTTPS 证书已申请**
4. **域名已解析到服务器**
5. **Docker 容器可正常访问**
6. **部署脚本已编写**
7. **监控已配置（可选）**

### 自检清单

```
□ 云服务器已购买（Ubuntu 22.04）
□ SSH 可连接
□ Docker 已安装
□ Nginx 已安装并运行
□ 域名已购买并解析
□ HTTPS 证书已申请
□ Docker 镜像已构建
□ 服务可正常访问
□ 部署脚本已测试
```

---

## 🚀 今日作业

1. **必做**：购买云服务器并安装 Docker
2. **必做**：配置 Nginx 反向代理
3. **必做**：申请 HTTPS 证书
4. **必做**：部署你的 AI Agent
5. **选做**：配置 Prometheus 监控

---

## 📚 扩展阅读

- [Nginx 官方文档](https://nginx.org/en/docs/)
- [Let's Encrypt 指南](https://letsencrypt.org/getting-started/)
- [Certbot 文档](https://certbot.eff.org/)
- [Docker 生产指南](https://docs.docker.com/compose/production/)

---

**Day 19 完成！**
明天我们将学习性能优化技巧 🚀

---

*课程进度：████████████████████████████████░░░░░░ 90% (19/21)*
