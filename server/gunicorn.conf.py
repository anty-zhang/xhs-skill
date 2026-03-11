#!/bin/bash
# Gunicorn 生产环境配置

bind = "127.0.0.1:5000"
workers = 2
worker_class = "sync"
worker_connections = 1000
timeout = 120
keepalive = 5

# 日志
accesslog = "/var/log/xhs-login/access.log"
errorlog = "/var/log/xhs-login/error.log"
loglevel = "info"

# 进程管理
pidfile = "/var/run/xhs-login.pid"
daemon = False

# 安全
limit_request_line = 4096
limit_request_fields = 100
limit_request_field_size = 8190
