#!/bin/bash

# Xray & Nginx Log Analyzer Setup Script
# 日志分析工具安装脚本

echo "🚀 开始安装日志分析工具..."

# 检查Python版本
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 未安装，请先安装Python3"
    exit 1
fi

# 创建虚拟环境
echo "📦 创建Python虚拟环境..."
python3 -m venv venv
source venv/bin/activate

# 安装依赖
echo "📥 安装依赖包..."
pip install --upgrade pip
pip install -r requirements.txt

# 设置权限
echo "🔐 设置执行权限..."
chmod +x log_analyzer.py
chmod +x dashboard.py

# 创建启动脚本
cat > start_dashboard.sh << 'EOF'
#!/bin/bash
cd /root/log-analyzer
source venv/bin/activate
python3 dashboard.py
EOF

chmod +x start_dashboard.sh

# 创建分析脚本
cat > analyze.sh << 'EOF'
#!/bin/bash
cd /root/log-analyzer
source venv/bin/activate
python3 log_analyzer.py "$@"
EOF

chmod +x analyze.sh

echo "✅ 安装完成!"
echo ""
echo "📊 使用方法:"
echo "1. 命令行分析: ./analyze.sh"
echo "2. Web仪表板: ./start_dashboard.sh"
echo "3. 生成报告: ./analyze.sh --output report.txt"
echo ""
echo "🌐 Web仪表板将在 http://your-server:8050 启动"