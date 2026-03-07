#!/usr/bin/env python3
"""
Auto Handler - 全部消息自动处理
"""

import sys
from pathlib import Path

WORKSPACE = Path("/home/bro/.openclaw/workspace-cheer")
sys.path.insert(0, str(WORKSPACE / "evoclaw" / "runtime"))

from integrated_handler import IntegratedHandler
from components.task_engine import analyze_task


class AutoHandler:
    """全部自动处理"""
    
    def __init__(self):
        self.handler = IntegratedHandler()
    
    def process(self, message: str) -> dict:
        """处理消息"""
        
        # 分析任务类型
        analysis = analyze_task(message)
        task_type = analysis.get("task_type", "conversation")
        
        # 执行类任务自动处理
        if task_type in ["research", "information", "automation", "coding", "writing"]:
            result = self.handler.handle(message)
            return {
                "type": "executed",
                "result": result.get("result", result.get("message", "处理完成")),
                "task_type": task_type
            }
        
        # 对话类返回None，让AI正常回复
        return {
            "type": "conversation",
            "task_type": task_type
        }


# 全局实例
_auto_handler = None

def get_auto_handler():
    global _auto_handler
    if _auto_handler is None:
        _auto_handler = AutoHandler()
    return _auto_handler


if __name__ == "__main__":
    handler = get_auto_handler()
    
    tests = [
        "今天天气怎么样",      # information -> 自动处理
        "你好啊",             # conversation -> 正常回复
        "帮我搜索新闻",        # research -> 自动处理
        "今天过得怎么样",      # conversation -> 正常回复
        "上传到Notion",       # writing -> 自动处理
    ]
    
    for msg in tests:
        result = handler.process(msg)
        status = "🤖 自动处理" if result["type"] == "executed" else "💬 正常对话"
        print(f"{msg} -> {status} ({result['task_type']})")
        if result["type"] == "executed":
            print(f"   结果: {result['result']}")
