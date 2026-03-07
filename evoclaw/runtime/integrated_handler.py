#!/usr/bin/env python3
"""
Final Integrated Handler - Real Execution + Learning
"""

import json
import sys
from pathlib import Path

WORKSPACE = Path("/home/bro/.openclaw/workspace-cheer")
sys.path.insert(0, str(WORKSPACE / "evoclaw" / "runtime"))

from evoclaw_runtime import EvoClawRuntime
from components.task_engine import analyze_task
from components.real_executor import get_real_executor


class IntegratedHandler:
    """集成处理器"""
    
    def __init__(self):
        self.runtime = EvoClawRuntime()
        self.executor = get_real_executor()
    
    def handle(self, message: str) -> dict:
        """处理消息"""
        
        print(f"\n{'='*50}")
        print(f"[INPUT] {message}")
        print('='*50)
        
        # 分析任务
        analysis = analyze_task(message)
        task_type = analysis["task_type"]
        
        print(f"[ANALYSIS] Type: {task_type}, Tags: {analysis['tags']}")
        
        # 检查取消
        if any(w in message for w in ["取消", "cancel", "停止"]):
            return {"type": "cancelled", "message": "已取消"}
        
        # 执行类任务
        if task_type in ["research", "information", "automation", "coding", "writing"]:
            return self._execute_task(message, analysis)
        
        # 对话
        return {"type": "chat", "message": f"收到: {message}"}
    
    def _execute_task(self, message: str, analysis: dict) -> dict:
        """执行任务"""
        
        task_type = analysis["task_type"]
        
        # 映射到技能
        skill_map = {
            "research": "web_fetch_skill",
            "information": "weather_skill",
            "automation": "cron_scheduler",
            "coding": "coding_editor",
            "writing": "notion_api"
        }
        
        skill_id = skill_map.get(task_type, "web_fetch_skill")
        
        print(f"[EXECUTE] Skill: {skill_id}")
        
        # 执行
        result = self.executor.execute(skill_id, {"goal": message})
        
        # 记录到Runtime
        self._record_execution(analysis, skill_id, result)
        
        print(f"[RESULT] {result.get('message', result)}")
        
        return {
            "type": "executed",
            "task_type": task_type,
            "skill": skill_id,
            "result": result.get("message"),
            "success": result.get("success", True)
        }
    
    def _record_execution(self, analysis: dict, skill_id: str, result: dict):
        """记录执行"""
        
        try:
            # 启动runtime记录
            self.runtime.start(analysis.get("scenario", "task"))
            
            # 完成
            self.runtime.complete(
                result=json.dumps(result),
                error=None if result.get("success") else "failed"
            )
            
            # 学习
            self.runtime.learn()
            
        except Exception as e:
            print(f"[WARN] Recording failed: {e}")


if __name__ == "__main__":
    handler = IntegratedHandler()
    
    tests = [
        "今天天气怎么样",
        "搜索科技新闻", 
        "设置每天早上8点提醒",
        "上传到Notion"
    ]
    
    for msg in tests:
        result = handler.handle(msg)
        print(f"\n>>> {result.get('result')}")
