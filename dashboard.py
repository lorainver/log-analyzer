#!/usr/bin/env python3
"""
Web Dashboard for Log Analysis
日志分析Web仪表板
"""

import dash
from dash import dcc, html, Input, Output, callback
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from log_analyzer import LogAnalyzer
import dash_bootstrap_components as dbc

class LogDashboard:
    def __init__(self):
        self.analyzer = LogAnalyzer()
        # 性能优化：限制处理的数据量
        self.max_records = 10000  # 最多处理1万条记录
        self.app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
        self.setup_layout()
        self.setup_callbacks()
        
    def setup_layout(self):
        """设置布局"""
        self.app.layout = dbc.Container([
            dbc.Row([
                dbc.Col([
                    html.H1("🔍 Xray & Nginx 日志分析仪表板", 
                           className="text-center mb-4"),
                    html.Hr()
                ])
            ]),
            
            dbc.Row([
                dbc.Col([
                    dbc.Button("🔄 刷新数据", id="refresh-btn", 
                              color="primary", className="mb-3"),
                    html.Div(id="status-message")
                ], width=12)
            ]),
            
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("📊 基础统计", className="card-title"),
                            html.Div(id="basic-stats")
                        ])
                    ])
                ], width=12, className="mb-3")
            ]),
            
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("📈 流量趋势", className="card-title"),
                            dcc.Graph(id="traffic-trend")
                        ])
                    ])
                ], width=8, className="mb-3"),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("🛣️ 路由策略", className="card-title"),
                            dcc.Graph(id="routing-pie")
                        ])
                    ])
                ], width=4, className="mb-3")
            ]),
            
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("🌍 客户端IP地理位置", className="card-title"),
                            dcc.Graph(id="client-ips")
                        ])
                    ])
                ], width=6, className="mb-3")
            ]),
            
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("⏰ 每小时流量", className="card-title"),
                            dcc.Graph(id="hourly-traffic")
                        ])
                    ])
                ], width=12)
            ]),
            
            dcc.Interval(id="interval-component", interval=30*1000, n_intervals=0)
            
        ], fluid=True)
    
    def setup_callbacks(self):
        """设置回调"""
        @self.app.callback(
            Output("status-message", "children"),
            [Input("refresh-btn", "n_clicks"),
             Input("interval-component", "n_intervals")]
        )
        def update_status(refresh_clicks, n_intervals):
            try:
                self.analyzer.load_xray_logs()
                if not self.analyzer.xray_data:
                    return dbc.Alert("❌ 没有可分析的数据", color="danger")
                
                # 计算状态说明
                total_records = len(self.analyzer.xray_data)
                if total_records > self.max_records:
                    status_note = f"（显示最近 {self.max_records} 条）"
                else:
                    status_note = ""
                    
                return dbc.Alert(f"✅ 加载了 {total_records} 条日志数据{status_note}", color="success")
            except Exception as e:
                return dbc.Alert(f"❌ 数据加载失败: {str(e)}", color="danger")
        
        @self.app.callback(
            [Output("basic-stats", "children"),
             Output("traffic-trend", "figure"),
             Output("routing-pie", "figure"),
             Output("client-ips", "figure"),
             Output("hourly-traffic", "figure")],
            [Input("refresh-btn", "n_clicks"),
             Input("interval-component", "n_intervals")]
        )
        def update_dashboard(refresh_clicks, n_intervals):
            try:
                # 加载数据（读取更多历史数据以获取所有客户端IP）
                self.analyzer.load_xray_logs(max_lines=50000)  # 读取更多历史数据
                self.analyzer.load_nginx_logs()
                
                # 性能优化：限制数据量
                if len(self.analyzer.xray_data) > self.max_records:
                    self.analyzer.xray_data = self.analyzer.xray_data[-self.max_records:]
                    status_note = f"（显示最近 {self.max_records} 条）"
                else:
                    status_note = ""
                
                if not self.analyzer.xray_data:
                    return (dbc.Alert("❌ 没有可分析的数据", color="danger"), 
                           "", {}, {}, {}, {})
                
                df = pd.DataFrame(self.analyzer.xray_data)
                
                # 基础统计
                total_connections = len(df)
                unique_clients = df['client_ip'].nunique()
                unique_targets = df['target_domain'].nunique()
                unique_countries = df['country'].nunique()
                time_span = df['timestamp'].max() - df['timestamp'].min()
                
                basic_stats = html.Div([
                    dbc.Row([
                        dbc.Col([
                            html.H5(f"{total_connections:,}"),
                            html.P("总连接数", className="text-muted")
                        ], width=2),
                        dbc.Col([
                            html.H5(f"{unique_clients}"),
                            html.P("客户端数", className="text-muted")
                        ], width=2),
                        dbc.Col([
                            html.H5(f"{unique_targets}"),
                            html.P("目标域名", className="text-muted")
                        ], width=2),
                        dbc.Col([
                            html.H5(f"{unique_countries}"),
                            html.P("国家/地区", className="text-muted")
                        ], width=3),
                        dbc.Col([
                            html.H5(f"{time_span.total_seconds()/3600:.1f}h"),
                            html.P("时间跨度", className="text-muted")
                        ], width=3)
                    ])
                ])
                
                # 流量趋势图
                df['time'] = df['timestamp'].dt.floor('5min')
                trend_data = df.groupby('time').size().reset_index(name='count')
                trend_fig = px.line(trend_data, x='time', y='count', 
                                   title='流量趋势 (5分钟间隔)',
                                   labels={'count': '连接数', 'time': '时间'})
                trend_fig.update_layout(showlegend=False)
                
                # 路由策略饼图
                routing_data = df['routing'].value_counts()
                routing_fig = px.pie(values=routing_data.values, 
                                   names=routing_data.index,
                                   title='路由策略分布')
                
                # 热门域名
                domain_data = df['target_domain'].value_counts().head(10)
                domain_fig = px.bar(x=domain_data.values, y=domain_data.index,
                                   orientation='h',
                                   title='热门域名 (Top 10)',
                                   labels={'x': '访问次数', 'y': '域名'})
                domain_fig.update_layout(height=400)
                
                # 客户端IP地理位置分布 - 按IP分组显示详细信息
                ip_data = df.groupby(['client_ip', 'location', 'country', 'city', 'isp']).size().reset_index(name='count')
                ip_data = ip_data.sort_values('count', ascending=False).head(10)
                
                # 创建更详细的标签
                ip_data['display_label'] = ip_data.apply(lambda row: 
                    f"{row['client_ip']} ({row['city']}, {row['country']})", axis=1)
                
                client_fig = px.bar(ip_data, 
                                  x='count', 
                                  y='display_label',
                                  orientation='h',
                                  title='客户端IP分布 (Top 10)',
                                  labels={'count': '连接数', 'display_label': 'IP地址 (城市, 国家)'},
                                  color='count',
                                  color_continuous_scale='Viridis')
                client_fig.update_layout(height=450, yaxis={'categoryorder':'total ascending'})
                
                # 每小时流量
                df['hour'] = df['timestamp'].dt.hour
                hourly_data = df.groupby('hour').size().reset_index(name='count')
                hourly_fig = px.bar(hourly_data, x='hour', y='count',
                                  title='每小时流量分布',
                                  labels={'count': '连接数', 'hour': '小时'})
                hourly_fig.update_layout(xaxis=dict(tickmode='linear', tick0=0, dtick=1))
                
                status_msg = dbc.Alert("✅ 数据更新成功", color="success")
                
                return (basic_stats, trend_fig, routing_fig, 
                       client_fig, hourly_fig)
                
            except Exception as e:
                error_msg = dbc.Alert(f"❌ 数据加载失败: {str(e)}", color="danger")
                return ("", {}, {}, {}, {})

def main():
    dashboard = LogDashboard()
    dashboard.app.run_server(debug=True, host='0.0.0.0', port=8050)

if __name__ == "__main__":
    main()