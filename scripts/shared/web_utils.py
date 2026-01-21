#!/usr/bin/env python3
"""
共享的网页抓取工具
"""

import subprocess
import sys

class NetworkError(Exception):
    """网络请求失败异常"""
    pass

def fetch_html(url):
    """
    使用curl获取HTML内容
    返回HTML字符串
    失败时抛出 NetworkError
    """
    try:
        result = subprocess.run(
            ["curl", "-s", "-L", "-A", "Mozilla/5.0", url],
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode == 0:
            return result.stdout
        else:
            error_msg = result.stderr.strip() if result.stderr else "Unknown curl error"
            raise NetworkError(f"curl failed: {error_msg}")

    except subprocess.TimeoutExpired:
        raise NetworkError(f"Timeout fetching {url}")
    except Exception as e:
        if isinstance(e, NetworkError):
            raise
        raise NetworkError(f"Error fetching {url}: {e}")

def extract_links(html, pattern):
    """
    从HTML中提取匹配pattern的链接
    pattern: 正则表达式
    返回: 链接列表
    """
    import re
    return re.findall(pattern, html)
