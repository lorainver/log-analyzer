# Xray & Nginx 日志分析工具使用指南

## 📋 目录

- [项目简介](#项目简介)
- [安装与配置](#安装与配置)
- [快速开始](#快速开始)
- [功能详解](#功能详解)
- [Web仪表板](#web仪表板)
- [命令行使用](#命令行使用)
- [分析报告解读](#分析报告解读)
- [常见问题](#常见问题)
- [高级配置](#高级配置)

---

## 🚀 项目简介

### 功能特性

- **智能日志解析**: 自动解析Xray和Nginx日志格式
- **流量统计**: 连接数、客户端IP、目标域名统计
- **安全分析**: 异常IP检测、可疑目标识别
- **时间分析**: 每小时流量分布、活跃时段识别
- **Web仪表板**: 实时数据可视化，自动刷新
- **路由分析**: 直连/代理策略使用统计

### 技术栈

- **Python 3.x**: 核心分析引擎
- **Pandas**: 数据处理和分析
- **Plotly**: 数据可视化
- **Dash**: Web仪表板框架
- **Bootstrap**: UI组件库

---

## 📦 安装与配置

### 1. 系统要求

- Ubuntu 20.04+ / CentOS 7+
- Python 3.8+
- 足够的磁盘空间存储日志

### 2. 安装步骤

```bash
# 进入项目目录
cd /root/log-analyzer

# 运行安装脚本
chmod +x setup.sh
./setup.sh
```

### 3. 项目结构

```
log-analyzer/
├── log_analyzer.py      # 核心分析模块
├── dashboard.py         # Web仪表板
├── requirements.txt     # Python依赖
├── setup.sh            # 安装脚本
├── analyze.sh          # 分析脚本
├── start_dashboard.sh  # 仪表板启动脚本
├── venv/               # Python虚拟环境
└── README.md           # 项目说明
```

---

## ⚡ 快速开始

### 方法一：命令行快速分析

```bash
cd /root/log-analyzer

# 快速分析当前日志
./analyze.sh

# 生成报告文件
./analyze.sh --output report.txt
```

### 方法二：Web仪表板

```bash
# 启动Web仪表板
./start_dashboard.sh

# 访问 http://your-server:8050
```

### 方法三：手动启动

```bash
cd /root/log-analyzer
source venv/bin/activate

# 命令行分析
python3 log_analyzer.py

# Web仪表板
python3 dashboard.py
```

---

## 📊 功能详解

### 1. 流量统计分析

| 指标 | 说明 |
|------|------|
| 总连接数 | 分析时间段内的总连接次数 |
| 客户端IP | 访问服务器的所有IP地址 |
| 目标域名 | 通过代理访问的网站域名 |
| 协议分布 | TCP/UDP连接使用情况 |
| 路由策略 | 直连/代理策略使用统计 |

### 2. 时间维度分析

- **每小时流量**: 24小时流量分布图
- **活跃时段**: 识别流量高峰时间
- **时间趋势**: 流量变化趋势图
- **时间跨度**: 分析的时间范围

### 3. 安全监测

- **异常IP检测**: 识别非常用客户端IP
- **可疑目标**: 检测访问可疑域名
- **多IP告警**: 当检测到多个不同IP时发出警告
- **行为分析**: 分析访问模式是否异常

---

## 🌐 Web仪表板

### 访问地址

```
http://49.51.183.178:8050
```

### 仪表板功能

#### 📈 实时监控
- 每30秒自动刷新数据
- 实时显示连接统计
- 动态更新图表

#### 📊 可视化图表

1. **基础统计卡片**
   - 总连接数
   - 客户端数量
   - 目标域名数
   - 时间跨度

2. **流量趋势图**
   - 5分钟间隔的连接数变化
   - 折线图展示趋势
   - 可缩放时间轴

3. **路由策略饼图**
   - 直连vs代理比例
   - 百分比显示
   - 交互式图例

4. **热门域名柱状图**
   - Top 10访问域名
   - 水平柱状图展示
   - 访问次数排序

5. **客户端IP分布**
   - IP访问次数饼图
   - 识别主要用户

6. **每小时流量分布**
   - 24小时流量柱状图
   - 识别高峰时段

#### 📱 响应式设计

- 支持桌面端访问
- 手机端友好界面
- 自适应布局

---

## 💻 命令行使用

### 基础命令

```bash
# 基础分析
python3 log_analyzer.py

# 指定日志文件
python3 log_analyzer.py --xray-log /path/to/xray.log --nginx-log /path/to/nginx.log

# 生成报告文件
python3 log_analyzer.py --output report.txt

# 查看帮助
python3 log_analyzer.py --help
```

### 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--xray-log` | Xray日志文件路径 | `/var/log/xray/access.log` |
| `--nginx-log` | Nginx日志文件路径 | `/var/log/nginx/access.log` |
| `--output` | 输出报告文件路径 | 标准输出 |

### 脚本使用

```bash
# 使用便捷脚本
./analyze.sh                    # 基础分析
./analyze.sh --output r.txt     # 生成报告
./start_dashboard.sh            # 启动仪表板
```

---

## 📋 分析报告解读

### 示例报告分析

```
📊 流量统计报告
==================================================
⏰ 时间范围: 2026-01-17 15:11:44 到 2026-01-17 18:37:59
⏱️  总时长: 0 days 03:26:14

👥 客户端IP统计 (前5):
   116.168.13.148: 5721 次连接    ← 你的主要设备
   39.144.218.80: 107 次连接     ← 其他用户1
   14.105.105.62: 58 次连接      ← 其他用户2

🛣️  路由策略统计:
   direct: 5886 次 (100.0%)      ← 路由优化生效

🌐 热门目标域名 (前10):
   signaler-pa.clients6.google.com: 816 次    ← Google服务
   antigravity-unleash.goog: 482 次           ← YouTube等
   localhost: 263 次                         ← 本地服务
   sdk.split.io: 215 次                      ← 分析服务

📡 协议统计:
   tcp: 5758 次     ← 主要协议
   udp: 117 次      ← 辅助协议

⏰ 每小时流量统计:
   15:00 - 1903 次连接    ← 高峰时段
   16:00 - 1449 次连接    ← 正常时段
   17:00 - 1519 次连接    ← 正常时段
   18:00 - 1004 次连接    ← 下降时段

🔒 安全分析报告
==================================================
⚠️  检测到 3 个不同客户端IP
   - 116.168.13.148    ← 你的设备
   - 39.144.218.80     ← 需要确认的IP
   - 14.105.105.62     ← 需要确认的IP
✅ 未检测到可疑目标     ← 安全状态良好
```

### 关键指标解读

#### 🟢 正常状态指标
- **路由策略**: direct接近100%表示优化生效
- **客户端数量**: 1-3个为正常范围
- **流量分布**: 有规律的时间分布
- **目标域名**: 常见网站和服务

#### 🟡 需要关注的指标
- **多客户端IP**: 超过3个需要确认
- **异常时段**: 深夜大量连接
- **可疑域名**: 访问不常见的域名
- **路由策略**: proxy比例过高

---

## ❓ 常见问题

### Q1: Web仪表板无法访问？

**解决方案：**
```bash
# 检查进程状态
ps aux | grep dashboard.py

# 检查端口占用
netstat -tlnp | grep 8050

# 重启仪表板
pkill -f dashboard.py
cd /root/log-analyzer && ./start_dashboard.sh
```

### Q2: 日志文件权限问题？

**解决方案：**
```bash
# 检查权限
ls -la /var/log/xray/access.log
ls -la /var/log/nginx/access.log

# 修改权限
chmod 644 /var/log/xray/access.log
chmod 644 /var/log/nginx/access.log
```

### Q3: 虚拟环境激活失败？

**解决方案：**
```bash
# 重建虚拟环境
cd /root/log-analyzer
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Q4: 依赖安装失败？

**解决方案：**
```bash
# 更新pip
pip install --upgrade pip

# 使用国内镜像
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
```

### Q5: 内存使用过高？

**解决方案：**
```bash
# 清理虚拟环境
cd /root/log-analyzer
deactivate

# 限制仪表板内存
nohup python3 dashboard.py > dashboard.log 2>&1 &
```

---

## ⚙️ 高级配置

### 1. 自定义日志格式

编辑 `log_analyzer.py` 中的正则表达式：

```python
# Xray日志格式
XRAY_PATTERN = r'(\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2}\.\d+) from (\d+\.\d+\.\d+\.\d+):\d+ accepted (\w+):(.+) \[(\w+)\]'

# Nginx日志格式
NGINX_PATTERN = r'(\d+\.\d+\.\d+\.\d+) - - \[([^\]]+)\] "(\w+) ([^"]+) ([^"]+)" (\d+) (\d+) "([^"]*)" "([^"]*)" "([^"]*)"'
```

### 2. 时区配置

```python
# 修改时区设置
TIMEZONE = 'Asia/Shanghai'  # 修改为你的时区
```

### 3. 服务器配置

创建 systemd 服务：

```bash
# 创建服务文件
sudo tee /etc/systemd/system/log-analyzer.service > /dev/null <<EOF
[Unit]
Description=Log Analyzer Dashboard
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/log-analyzer
ExecStart=/root/log-analyzer/venv/bin/python dashboard.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# 启用服务
sudo systemctl enable log-analyzer
sudo systemctl start log-analyzer
```

### 4. 反向代理配置

Nginx 配置示例：

```nginx
server {
    listen 80;
    server_name logs.example.com;
    
    location / {
        proxy_pass http://127.0.0.1:8050;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 5. 自动化脚本

定时分析脚本：

```bash
#!/bin/bash
# daily_analysis.sh

cd /root/log-analyzer
source venv/bin/activate

# 生成日报
python3 log_analyzer.py --output "/root/reports/daily_$(date +%Y%m%d).txt"

# 清理旧报告 (保留7天)
find /root/reports -name "daily_*.txt" -mtime +7 -delete

echo "分析完成: $(date)"
```

添加到 crontab：

```bash
# 每天凌晨2点执行
0 2 * * * /root/log-analyzer/daily_analysis.sh
```

---

## 📞 技术支持

### 联系方式

- **项目地址**: `/root/log-analyzer/`
- **日志位置**: 
  - Xray: `/var/log/xray/access.log`
  - Nginx: `/var/log/nginx/access.log`
- **Web访问**: `http://49.51.183.178:8050`

### 常用命令速查

```bash
# 快速分析
cd /root/log-analyzer && ./analyze.sh

# 启动仪表板
./start_dashboard.sh

# 查看进程
ps aux | grep python

# 查看端口
netstat -tlnp | grep 8050

# 停止服务
pkill -f dashboard.py

# 查看实时日志
tail -f /var/log/xray/access.log
```

---

## 📝 更新日志

### v1.0.0 (2026-01-17)
- ✅ 初始版本发布
- ✅ 支持Xray和Nginx日志分析
- ✅ Web仪表板功能
- ✅ 安全监测功能
- ✅ 自动化脚本

---

## 📄 许可证

MIT License

---

*最后更新: 2026-01-17*