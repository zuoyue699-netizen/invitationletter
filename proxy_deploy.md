# Web服务器 + 代理服务器部署指南

## 快速开始

### 1. 上传文件到服务器

把以下文件上传到你的服务器：
- `web_proxy_server.py` - 主程序（Web服务器 + 代理）
- `index.html` - 邀请函页面
- `styles.css` - 样式文件
- `script.js` - JavaScript文件
- 所有图片文件（背景1.jpg, 背景2.jpg, 背景3.jpg, 学校logo.jpg, 系大logo.jpg, 序号.png等）
- `1.mp3` - 背景音乐（如果有）

### 2. 安装 Python（如果还没装）

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip

# CentOS/RHEL
sudo yum install python3 python3-pip

# 检查版本
python3 --version
```

### 3. 运行服务器

#### 方法 1：直接运行（最简单）

```bash
# 给脚本执行权限
chmod +x web_proxy_server.py

# 运行（默认端口 8888）
python3 web_proxy_server.py

# 或者指定端口
python3 web_proxy_server.py -p 9999

# 后台运行
nohup python3 web_proxy_server.py -p 8888 > server.log 2>&1 &
```
```

#### 方法 2：使用 systemd（推荐，开机自启）

创建服务文件 `/etc/systemd/system/web-proxy.service`：

```ini
[Unit]
Description=Web Server + Proxy Server
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/path/to/your/project
ExecStart=/usr/bin/python3 /path/to/your/project/web_proxy_server.py -p 8888
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

然后：

```bash
# 重载 systemd
sudo systemctl daemon-reload

# 启动服务
sudo systemctl start web-proxy

# 设置开机自启
sudo systemctl enable web-proxy

# 查看状态
sudo systemctl status web-proxy

# 查看日志
sudo journalctl -u web-proxy -f
```

### 4. 配置防火墙

```bash
# Ubuntu/Debian (ufw)
sudo ufw allow 8888/tcp
sudo ufw reload

# CentOS/RHEL (firewalld)
sudo firewall-cmd --permanent --add-port=8888/tcp
sudo firewall-cmd --reload

# 或者直接关闭防火墙（不推荐，仅测试用）
sudo ufw disable  # Ubuntu
sudo systemctl stop firewalld  # CentOS
```

### 5. 测试服务器

#### 访问邀请函页面

在浏览器中打开：
```
http://你的服务器IP:8888
```

应该能看到你的邀请函页面。

#### 测试静态文件

```
http://你的服务器IP:8888/index.html
http://你的服务器IP:8888/styles.css
http://你的服务器IP:8888/script.js
http://你的服务器IP:8888/背景1.jpg
```

#### 测试代理功能（可选）

如果需要使用代理功能，可以通过查询参数：

```
http://你的服务器IP:8888/?proxy_url=http://目标网站.com
```

#### 使用 curl 测试

```bash
# 测试访问邀请函
curl http://你的服务器IP:8888

# 测试静态文件
curl http://你的服务器IP:8888/styles.css
```

## 命令行参数

```bash
python3 web_proxy_server.py [选项]

选项：
  -H, --host HOST           监听地址 (默认: 0.0.0.0)
  -p, --port PORT           监听端口 (默认: 8888)
  -v, --verbose            详细日志输出
  -h, --help               显示帮助信息
```

## 使用示例

```bash
# 默认配置（监听 0.0.0.0:8888）
python3 web_proxy_server.py

# 指定端口
python3 web_proxy_server.py -p 9999

# 指定监听地址和端口
python3 web_proxy_server.py -H 192.168.1.100 -p 8888

# 开启详细日志
python3 web_proxy_server.py -p 8888 -v
```

## 常见问题

### Q1: 端口被占用怎么办？

```bash
# 查看端口占用
netstat -tulpn | grep 8888
# 或
lsof -i :8888

# 杀死占用进程
kill -9 <PID>

# 或者换个端口
python3 web_proxy_server.py -p 9999
```

### Q2: 连接被拒绝或页面无法访问？

1. 检查防火墙是否开放端口
2. 检查服务器安全组规则（云服务器）
3. 检查服务器是否正在运行：`ps aux | grep web_proxy_server.py`
4. 检查文件是否存在：确保 `index.html` 和服务器程序在同一目录
5. 查看日志：检查是否有错误信息

### Q3: 如何查看日志？

```bash
# 如果用了 nohup
tail -f server.log

# 如果用了 systemd
sudo journalctl -u web-proxy -f

# 实时查看
python3 web_proxy_server.py -v
```

### Q4: 如何停止服务器？

```bash
# 如果前台运行，按 Ctrl+C

# 如果后台运行
ps aux | grep web_proxy_server.py
kill <PID>

# 如果用了 systemd
sudo systemctl stop web-proxy
```

### Q5: 页面显示404或文件找不到？

1. **检查文件位置**：确保所有文件（index.html, styles.css, script.js, 图片等）和 `web_proxy_server.py` 在同一目录
2. **检查文件权限**：`chmod 644 index.html styles.css script.js`
3. **检查文件名**：确保文件名大小写正确（Linux区分大小写）
4. **查看日志**：运行 `python3 web_proxy_server.py -v` 查看详细日志

### Q6: 性能优化建议

1. **使用更快的服务器**：选择网络好的服务器
2. **配合 Nginx**：可以用 Nginx 做反向代理，提高性能
3. **启用 Gzip 压缩**：可以修改代码添加压缩功能
4. **CDN加速**：静态资源可以放到CDN

## 安全建议

1. **不要监听 0.0.0.0**：如果只需要内网访问，监听内网 IP
2. **使用防火墙**：只开放必要的端口
3. **添加认证**：可以修改代码添加用户名密码认证
4. **使用 HTTPS**：如果需要，可以配置 SSL/TLS
5. **限制 IP**：修改代码添加 IP 白名单

## 监控和维护

### 查看连接数

```bash
# 实时查看连接
netstat -an | grep :8888 | wc -l

# 查看进程状态
ps aux | grep proxy_server.py
```

### 重启服务

```bash
# systemd 方式
sudo systemctl restart proxy

# 手动方式
kill <PID>
python3 proxy_server.py -p 8888 &
```

## 注意事项

1. **不要在生产环境直接暴露**：建议配合 Nginx 反向代理
2. **注意服务器资源**：监控 CPU 和内存使用
3. **定期检查日志**：发现异常及时处理
4. **备份配置**：保存好配置文件

