#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
代理服务器配置文件
可以根据需要修改这些配置
"""

# 服务器配置
SERVER_HOST = '0.0.0.0'  # 监听所有网络接口，0.0.0.0 表示所有 IP
SERVER_PORT = 8888        # 监听端口，可以根据需要修改

# 连接配置
MAX_CONNECTIONS = 100     # 最大并发连接数
CONNECTION_TIMEOUT = 10   # 连接超时时间（秒）
FORWARD_TIMEOUT = 60      # 数据转发超时时间（秒）

# 日志配置
LOG_LEVEL = 'INFO'        # 日志级别：DEBUG, INFO, WARNING, ERROR
LOG_FORMAT = '%(asctime)s [%(levelname)s] %(message)s'
LOG_DATE_FORMAT = '%Y-%m-%d %H:%M:%S'

# 安全配置（可选）
ALLOWED_IPS = []          # 允许的 IP 列表，空列表表示允许所有 IP
BLOCKED_DOMAINS = []      # 阻止的域名列表，空列表表示不阻止

# 性能配置
BUFFER_SIZE = 4096        # 数据缓冲区大小（字节）
ENABLE_COMPRESSION = False  # 是否启用压缩（暂未实现）

