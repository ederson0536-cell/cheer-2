#!/usr/bin/env python3
"""
EvoClaw Main Entry Point
Run the complete framework
"""

import sys
sys.path.insert(0, 'evoclaw/runtime')

from evoclaw.runtime.components.task_engine import analyze_task
from evoclaw.runtime.components.rule_engine import get_rule_engine
from evoclaw.runtime.components.skill_registry import get_registry
from evoclaw.runtime.components.planner import get_decomposer
from evoclaw.runtime.components.skill_router import get_router
from evoclaw.runtime.components.config_center import get_config
from evoclaw.runtime.components.failure_taxonomy import get_failure_taxonomy
from evoclaw.runtime.components.governance import get_governance_gate
from evoclaw.runtime.components.passive_learning import get_passive_learner
from evoclaw.runtime.components.active_learning import get_active_learner


def run(message: str, context: dict = None) -> dict:
    """Run full pipeline for a message"""
    
    print(f"\n{'='*60}")
    print(f"🐲 EvoClaw Processing: {message[:40]}...")
    print('='*60)
    
    # 1. Task Understanding
    print("\n[1] 📋 Task Understanding")
    task = analyze_task(message)
    print(f"    Type: {task['task_type']}, Risk: {task['risk_level']}, Complexity: {task['complexity_level']}")
    
    # 2. Rule Injection
    print("\n[2] 📜 Rule Injection")
    rule_engine = get_rule_engine()
    rules = rule_engine.get_rules_for_task(
        task['task_type'], 
        task['risk_level'], 
        task.get('scenario', '')
    )
    total_rules = sum(len(v) for v in rules.values())
    print(f"    Loaded {total_rules} rules (P0-P4)")
    
    # 3. Experience Recall
    print("\n[3] 🧠 Experience Recall")
    print(f"    Uncertainty: {task.get('uncertainty_level', 0.0):.2f}")
    
    # 4. Task Decomposition
    print("\n[4] 🎯 Task Decomposition")
    decomposer = get_decomposer()
    plan = decomposer.decompose(
        task['task_type'],
        task['complexity_level'],
        {"task_id": task['task_id']}
    )
    print(f"    {plan['total_subtasks']} subtasks, order: {plan['execution_order']}")
    
    # 5. Skill Routing
    print("\n[5] 🛤️ Skill Routing")
    router = get_router()
    routing = router.route(task)
    print(f"    Skill: {routing['skill_name']}, Score: {routing['routing_score']:.3f}")
    print(f"    Ready: {routing['ready_to_execute']}")
    
    # 6. Config Check
    print("\n[6] ⚡ Auto-Execute Check")
    config = get_config()
    can_exec, reason = config.can_auto_execute(
        routing['routing_score'],
        task.get('uncertainty_level', 0.0),
        task['risk_level'],
        task.get('trust_level', 'medium')
    )
    print(f"    Can execute: {can_exec} ({reason})")
    
    print(f"\n{'='*60}")
    print(f"✅ Complete!")
    print('='*60)
    
    return {
        "task": task,
        "rules": rules,
        "plan": plan,
        "routing": routing,
        "can_execute": can_exec
    }


def heartbeat():
    """Run heartbeat cycle"""
    print("\n💓 EvoClaw Heartbeat")
    
    # Passive learning
    print("\n[Passive Learning]")
    learner = get_passive_learner()
    result = learner.run_cycle()
    print(f"    Analyzed: {result['stats']['total_tasks']} tasks")
    print(f"    Success rate: {result['stats']['success_rate']:.0%}")
    
    # Active learning
    print("\n[Active Learning]")
    active = get_active_learner()
    al_result = active.run_cycle()
    print(f"    Validated: {len(al_result['validation']['validated'])} candidates")
    
    # Governance
    print("\n[Governance]")
    gate = get_governance_gate()
    stats = gate.get_stats()
    print(f"    Pending: {stats['pending']}, Published: {stats['published']}")
    
    print("\n💓 Heartbeat complete")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "heartbeat":
            heartbeat()
        else:
            run(" ".join(sys.argv[1:]))
    else:
        # Demo
        tests = [
            "今天天气怎么样",
            "搜索科技新闻",
            "帮我写代码"
        ]
        
        for msg in tests:
            result = run(msg)
