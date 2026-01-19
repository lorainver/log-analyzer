#!/bin/bash
cd /root/log-analyzer
source venv/bin/activate
python3 log_analyzer.py "$@"
