#!/usr/bin/env python3
"""
Enhanced before_task Hook - 完整版
执行时机：收到任务后、执行前
功能：任务理解、规则注入(完整)、经验检索(完整)
"""

import json
import sys
from datetime import datetime
from pathlib import Path

WORKSPACE = "/home/bro/.openclaw/workspace-cheer"
sys.path.insert(0, str(Path(__file__).parent.parent))

from components.task_engine import analyze_task
from components.rule_engine import get_rule_engine
from components.experience_recall import get_experience_recall


def run_before_task(message: str, context: dict = None) -> dict:
    """
    完整版 before_task hook
    1. 任务理解
    2. 规则注入
    3. 经验检索
    4. 生成上下文
    """
    
    print(f"\n[before_task] 分析任务: {message[:50]}...")
    
    # 1. 任务理解
    task_understanding = analyze_task(message, context)
    
    # 2. 规则注入
    rule_engine = get_rule_engine()
    rules = rule_engine.inject_rules(
        task_type=task_understanding["task_type"],
        risk_level=task_understanding["risk_level"],
        context=task_understanding
    )
    
    # 3. 经验检索
    experience_recall = get_experience_recall()
    experience = experience_recall.recall(
        task_type=task_understanding["task_type"],
        scenario=task_understanding.get("scenario", ""),
        tags=task_understanding.get("tags", []),
        recent_days=7
    )
    
    # 4. 生成上下文摘要
    context_summary = experience_recall.get_context_summary(experience)
    rule_description = rule_engine.get_rule_description(rules)
    
    # 构建完整输出
    result = {
        "hook": "before_task",
        "timestamp": datetime.now().isoformat(),
        "task": task_understanding,
        "rules": rules,
        "rule_description": rule_description,
        "experience": experience,
        "context_summary": context_summary,
        "ready_to_execute": task_understanding["uncertainty_level"] < 0.7
    }
    
    # 保存工作内存
    save_working_memory(task_understanding["task_id"], result)
    
    # 记录任务开始
    log_task_start(task_understanding["task_id"], task_understanding)
    
    # 打印摘要
    print(f"\n[before_task] 📋 {task_understanding['task_type']} | 风险:{task_understanding['risk_level']}")
    print(f"[before_task] 🔒 规则数: {len(rules['hard_rules'])}条硬规则, {len(rules['task_rules'])}条任务规则")
    print(f"[before_task] 📊 置信度: {experience.get('confidence', 0):.0%}")
    print(f"[before_task] 💡 经验: {len(experience.get('similar_tasks', []))}个相似任务")
    
    return result


def save_working_memory(task_id: str, data: dict):
    """保存工作内存"""
    
    memory_dir = Path(WORKSPACE) / "memory" / "working"
    memory_dir.mkdir(parents=True, exist_ok=True)
    
    memory_file = memory_dir / f"{task_id}.json"
    
    with open(memory_file, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def log_task_start(task_id: str, task_info: dict):
    """记录任务开始"""
    
    log_dir = Path(WORKSPACE) / "memory" / "tasks"
    log_dir.mkdir(parents=True, exist_ok=True)
    
    log_file = log_dir / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    
    entry = {
        "task_id": task_id,
        "event": "started",
        "timestamp": datetime.now().isoformat(),
        "task_type": task_info.get("task_type"),
        "scenario": task_info.get("scenario"),
        "risk_level": task_info.get("risk_level"),
        "tags": task_info.get("tags", []),
        "uncertainty": task_info.get("uncertainty_level")
    }
    
    with open(log_file, "a") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    # Test
    test_msg = "帮我搜索今天的科技新闻"
    result = run_before_task(test_msg)
    
    print("\n=== Task Analysis ===")
    print(f"Type: {result['task']['task_type']}")
    print(f"Risk: {result['task']['risk_level']}")
    print(f"Tags: {result['task']['tags']}")
    
    print("\n=== Rules ===")
    print(result['rule_description'])
    
    print("\n=== Experience ===")
    print(result['context_summary'])
