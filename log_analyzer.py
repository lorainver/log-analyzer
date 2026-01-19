#!/usr/bin/env python3
"""
Xray & Nginx Log Analyzer
访问日志分析工具
"""

import os
import re
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
from collections import Counter, defaultdict
import pytz
import argparse
import os
import requests
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

class LogAnalyzer:
    def __init__(self):
        self.xray_data = []
        self.nginx_data = []
        self.beijing_tz = pytz.timezone('Asia/Shanghai')
        self.ip_cache = {}  # 缓存IP地理位置信息
        
    def get_ip_geolocation(self, ip):
        """获取IP地理位置信息"""
        if ip in self.ip_cache:
            return self.ip_cache[ip]
        
        try:
            # 使用ip-api.com免费API（增加缓存时间提示）
            response = requests.get(f'http://ip-api.com/json/{ip}?fields=status,country,countryCode,region,regionName,city,isp,org,as', timeout=1)
            if response.status_code == 200:
                data = response.json()
                if data['status'] == 'success':
                    geo_info = {
                        'country': data.get('country', 'Unknown'),
                        'country_code': data.get('countryCode', ''),
                        'region': data.get('regionName', 'Unknown'),
                        'city': data.get('city', 'Unknown'),
                        'isp': data.get('isp', 'Unknown'),
                        'org': data.get('org', 'Unknown')
                    }
                    self.ip_cache[ip] = geo_info
                    return geo_info
        except Exception as e:
            # 静默处理错误，避免打印过多错误信息
            pass
        
        # 默认值
        default_geo = {
            'country': 'Unknown',
            'country_code': '',
            'region': 'Unknown', 
            'city': 'Unknown',
            'isp': 'Unknown',
            'org': 'Unknown'
        }
        self.ip_cache[ip] = default_geo
        return default_geo

    def parse_xray_log(self, log_line):
        """解析Xray日志"""
        # 示例1: 2026/01/17 18:28:21.582771 from 116.168.13.148:0 accepted tcp:signaler-pa.clients6.google.com:443 [direct]
        # 示例2: 2026/01/18 11:23:58.322083 from tcp:8.137.117.134:0 accepted tcp:google.com:80 [direct]
        pattern = r'(\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2}\.\d+) from (?:tcp:)?(\d+\.\d+\.\d+\.\d+):\d+ accepted (\w+):(.+) \[(\w+)\]'
        match = re.match(pattern, log_line.strip())
        
        if match:
            timestamp_str, client_ip, protocol, target, routing = match.groups()
            timestamp = datetime.strptime(timestamp_str, '%Y/%m/%d %H:%M:%S.%f')
            timestamp = self.beijing_tz.localize(timestamp)
            
            # 获取IP地理位置信息
            geo_info = self.get_ip_geolocation(client_ip)
            
            return {
                'timestamp': timestamp,
                'client_ip': client_ip,
                'protocol': protocol,
                'target': target,
                'routing': routing,
                'target_domain': target.split(':')[0] if ':' in target else target,
                'target_port': target.split(':')[1] if ':' in target else 'N/A',
                'country': geo_info['country'],
                'country_code': geo_info['country_code'],
                'region': geo_info['region'],
                'city': geo_info['city'],
                'isp': geo_info['isp'],
                'location': f"{geo_info['city']}, {geo_info['country']}" if geo_info['city'] != 'Unknown' else geo_info['country']
            }
        return None
    
    def parse_nginx_log(self, log_line):
        """解析Nginx日志"""
        # 示例: 116.168.13.148 - - [17/Jan/2026:18:28:08 +0800] "GET /ONy90 HTTP/1.1" 101 6680 "-" "Go-http-client/1.1" "-"
        pattern = r'(\d+\.\d+\.\d+\.\d+) - - \[([^\]]+)\] "(\w+) ([^"]+) ([^"]+)" (\d+) (\d+) "([^"]*)" "([^"]*)" "([^"]*)"'
        match = re.match(pattern, log_line.strip())
        
        if match:
            client_ip, timestamp_str, method, path, protocol, status, size, referer, user_agent, forwarded = match.groups()
            timestamp = datetime.strptime(timestamp_str, '%d/%b/%Y:%H:%M:%S %z')
            
            # 获取IP地理位置信息
            geo_info = self.get_ip_geolocation(client_ip)
            
            return {
                'timestamp': timestamp,
                'client_ip': client_ip,
                'method': method,
                'path': path,
                'protocol': protocol,
                'status': int(status),
                'size': int(size),
                'user_agent': user_agent,
                'country': geo_info['country'],
                'country_code': geo_info['country_code'],
                'region': geo_info['region'],
                'city': geo_info['city'],
                'location': f"{geo_info['city']}, {geo_info['country']}" if geo_info['city'] != 'Unknown' else geo_info['country']
            }
        return None
    
    def load_xray_logs(self, log_file='/var/log/xray/access.log', max_lines=None):
        """加载Xray日志（可限制行数以提高性能）"""
        try:
            line_count = 0
            # 尝试加载多个日志文件
            log_files = []
            
            # 总是尝试加载归档文件（如果存在）
            archive_file = log_file + '.1'
            if os.path.exists(archive_file):
                log_files.append(archive_file)
            
            # 然后加载主文件
            if os.path.exists(log_file):
                log_files.append(log_file)
            
            for current_log_file in log_files:
                if not os.path.exists(current_log_file):
                    continue
                    
                # 从文件末尾开始读取，获取最新的日志
                with open(current_log_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    
                    for line in lines:
                        parsed = self.parse_xray_log(line)
                        if parsed:
                            self.xray_data.append(parsed)
                        line_count += 1
                        
                        # 如果达到最大行数限制，停止读取
                        if max_lines and line_count >= max_lines:
                            break
                    
            print(f"✅ 加载了 {len(self.xray_data)} 条Xray日志")
        except Exception as e:
            print(f"❌ 加载Xray日志失败: {e}")
    
    def load_nginx_logs(self, log_file='/var/log/nginx/access.log'):
        """加载Nginx日志"""
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    parsed = self.parse_nginx_log(line)
                    if parsed:
                        self.nginx_data.append(parsed)
            print(f"✅ 加载了 {len(self.nginx_data)} 条Nginx日志")
        except FileNotFoundError:
            print(f"❌ 文件未找到: {log_file}")
        except Exception as e:
            print(f"❌ 加载Nginx日志失败: {e}")
    
    def analyze_traffic_patterns(self):
        """分析流量模式"""
        if not self.xray_data:
            return
        
        df = pd.DataFrame(self.xray_data)
        
        print("\n📊 流量统计报告")
        print("=" * 50)
        
        # 时间范围
        time_range = df['timestamp'].max() - df['timestamp'].min()
        print(f"⏰ 时间范围: {df['timestamp'].min()} 到 {df['timestamp'].max()}")
        print(f"⏱️  总时长: {time_range}")
        
        # 客户端统计
        client_stats = df['client_ip'].value_counts()
        print(f"\n👥 客户端IP统计 (前5):")
        for ip, count in client_stats.head().items():
            print(f"   {ip}: {count} 次连接")
        
        # 路由策略统计
        routing_stats = df['routing'].value_counts()
        print(f"\n🛣️  路由策略统计:")
        for strategy, count in routing_stats.items():
            print(f"   {strategy}: {count} 次 ({count/len(df)*100:.1f}%)")
        
        # 目标域名统计
        domain_stats = df['target_domain'].value_counts()
        print(f"\n🌐 热门目标域名 (前10):")
        for domain, count in domain_stats.head(10).items():
            print(f"   {domain}: {count} 次")
        
        # 协议统计
        protocol_stats = df['protocol'].value_counts()
        print(f"\n📡 协议统计:")
        for protocol, count in protocol_stats.items():
            print(f"   {protocol}: {count} 次")
    
    def analyze_hourly_traffic(self):
        """分析每小时流量"""
        if not self.xray_data:
            return
        
        df = pd.DataFrame(self.xray_data)
        df['hour'] = df['timestamp'].dt.hour
        
        hourly_stats = df.groupby('hour').size()
        
        print(f"\n⏰ 每小时流量统计:")
        for hour, count in hourly_stats.items():
            print(f"   {hour:02d}:00 - {count} 次连接")
        
        # 找出最活跃时段
        peak_hour = hourly_stats.idxmax()
        print(f"\n🔥 最活跃时段: {peak_hour:02d}:00 ({hourly_stats[peak_hour]} 次连接)")
    
    def generate_report(self):
        """生成完整报告"""
        print("🔍 开始分析访问日志...")
        
        # 加载数据
        self.load_xray_logs()
        self.load_nginx_logs()
        
        if not self.xray_data and not self.nginx_data:
            print("❌ 没有可分析的数据")
            return
        
        # 分析报告
        self.analyze_traffic_patterns()
        self.analyze_hourly_traffic()
        
        # 安全分析
        self.security_analysis()
        
        print("\n✅ 分析完成!")
    
    def security_analysis(self):
        """安全分析"""
        if not self.xray_data:
            return
        
        df = pd.DataFrame(self.xray_data)
        
        print(f"\n🔒 安全分析报告")
        print("=" * 50)
        
        # 异常IP检测
        client_stats = df['client_ip'].value_counts()
        if len(client_stats) > 1:
            print(f"⚠️  检测到 {len(client_stats)} 个不同客户端IP")
            print("   客户端IP列表:")
            for ip in client_stats.index:
                print(f"   - {ip}")
        else:
            print(f"✅ 仅检测到1个客户端IP: {client_stats.index[0]}")
        
        # 可疑目标检测
        suspicious_targets = []
        for target in df['target'].unique():
            if any(keyword in target.lower() for keyword in ['malware', 'phishing', 'botnet']):
                suspicious_targets.append(target)
        
        if suspicious_targets:
            print(f"⚠️  检测到可疑目标:")
            for target in suspicious_targets:
                print(f"   - {target}")
        else:
            print("✅ 未检测到可疑目标")

def main():
    analyzer = LogAnalyzer()
    
    parser = argparse.ArgumentParser(description='Xray & Nginx Log Analyzer')
    parser.add_argument('--xray-log', default='/var/log/xray/access.log', 
                       help='Xray日志文件路径')
    parser.add_argument('--nginx-log', default='/var/log/nginx/access.log', 
                       help='Nginx日志文件路径')
    parser.add_argument('--output', help='输出报告到文件')
    
    args = parser.parse_args()
    
    # 生成报告
    if args.output:
        import sys
        original_stdout = sys.stdout
        with open(args.output, 'w', encoding='utf-8') as f:
            sys.stdout = f
            analyzer.generate_report()
            sys.stdout = original_stdout
        print(f"📄 报告已保存到: {args.output}")
    else:
        analyzer.generate_report()

if __name__ == "__main__":
    main()