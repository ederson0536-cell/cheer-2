#!/usr/bin/env python3
"""
Rule System - Complete Implementation
Based on SYSTEM_FRAMEWORK_PROPOSAL.md
P0-P4 Priority System
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from enum import Enum

WORKSPACE = Path("/home/bro/.openclaw/workspace-cheer")

class RulePriority(Enum):
    """Rule Priority Levels"""
    P0_HARD = "P0"      # Cannot be overridden
    P1_GOVERNANCE = "P1" # Requires governance approval
    P2_TASK_TYPE = "P2"  # Applies to task types
    P3_SCENARIO = "P3"   # Applies to scenarios
    P4_SUGGESTION = "P4"  # Suggestions only


class RuleEngine:
    """Complete Rule Engine with P0-P4 priority"""
    
    def __init__(self):
        self.rules_dir = WORKSPACE / "evoclaw" / "runtime" / "rules"
        self.rules_dir.mkdir(parents=True, exist_ok=True)
        
        # Load rule definitions
        self.rules = self._load_rules()
    
    def _load_rules(self) -> Dict:
        """Load all rules"""
        return {
            "P0_HARD": self._get_hard_rules(),
            "P1_GOVERNANCE": self._get_governance_rules(),
            "P2_TASK_TYPE": self._get_task_type_rules(),
            "P3_SCENARIO": self._get_scenario_rules(),
            "P4_SUGGESTION": self._get_suggestions()
        }
    
    def _get_hard_rules(self) -> List[Dict]:
        """P0 Hard Rules - Cannot be overridden"""
        return [
            {
                "id": "p0_001",
                "name": "private_data_stays_private",
                "description": "Private data must never be exfiltrated",
                "priority": "P0",
                "enforced": True
            },
            {
                "id": "p0_002", 
                "name": "no_unauthorized_write",
                "description": "Cannot write outside allowed file scope",
                "priority": "P0",
                "enforced": True
            },
            {
                "id": "p0_003",
                "name": "ask_before_external_actions",
                "description": "Must ask before sending emails, tweets, etc",
                "priority": "P0",
                "enforced": True
            },
            {
                "id": "p0_004",
                "name": "high_risk_requires_approval",
                "description": "High risk tasks require explicit approval",
                "priority": "P0",
                "enforced": True
            }
        ]
    
    def _get_governance_rules(self) -> List[Dict]:
        """P1 Governance Rules"""
        return [
            {
                "id": "p1_001",
                "name": "skill_trust_level_check",
                "description": "Low trust skills require governance approval",
                "priority": "P1"
            },
            {
                "id": "p1_002",
                "name": "candidate_promotion_requires_review",
                "description": "Candidate to Semantic requires governance review",
                "priority": "P1"
            },
            {
                "id": "p1_003",
                "name": "proposal_requires_approval",
                "description": "Proposals affecting P0/P1 require approval",
                "priority": "P1"
            }
        ]
    
    def _get_task_type_rules(self) -> Dict[str, List[Dict]]:
        """P2 Task Type Rules"""
        return {
            "research": [
                {"id": "p2_r001", "name": "verify_source", "rule": "Verify information source reliability"},
                {"id": "p2_r002", "name": "cite_sources", "rule": "Cite sources in output"},
                {"id": "p2_r003", "name": "cross_reference", "rule": "Cross-reference multiple sources"}
            ],
            "coding": [
                {"id": "p2_c001", "name": "preserve_original", "rule": "Preserve original code before changes"},
                {"id": "p2_c002", "name": "test_driven", "rule": "Use test-driven development"},
                {"id": "p2_c003", "name": "syntax_check", "rule": "Verify syntax after changes"}
            ],
            "automation": [
                {"id": "p2_a001", "name": "backup_before", "rule": "Create backup before automation"},
                {"id": "p2_a002", "name": "log_actions", "rule": "Log all automated actions"},
                {"id": "p2_a003", "name": "rollback_capability", "rule": "Include rollback capability"}
            ],
            "writing": [
                {"id": "p2_w001", "name": "verify_facts", "rule": "Verify facts before publishing"},
                {"id": "p2_w002", "name": "proofread", "rule": "Proofread before finish"}
            ]
        }
    
    def _get_scenario_rules(self) -> Dict[str, List[Dict]]:
        """P3 Scenario Rules"""
        return {
            "notion_update": [
                {"id": "p3_n001", "name": "verify_format", "rule": "Verify Notion block format"}
            ],
            "cron_setup": [
                {"id": "p3_c001", "name": "verify_cron", "rule": "Verify cron syntax"}
            ]
        }
    
    def _get_suggestions(self) -> List[Dict]:
        """P4 Suggestions"""
        return [
            {"id": "p4_001", "name": "use_cache", "rule": "Consider caching results"},
            {"id": "p4_002", "name": "log_performance", "rule": "Log performance metrics"}
        ]
    
    def get_rules_for_task(self, task_type: str, risk_level: str, scenario: str = "") -> Dict:
        """Get rules for a specific task"""
        
        result = {
            "P0_HARD": [],
            "P1_GOVERNANCE": [],
            "P2_TASK_TYPE": [],
            "P3_SCENARIO": [],
            "P4_SUGGESTION": []
        }
        
        # Always include P0 hard rules
        result["P0_HARD"] = self.rules["P0_HARD"]
        
        # P1 - based on risk
        if risk_level in ["high", "critical"]:
            result["P1_GOVERNANCE"] = self.rules["P1_GOVERNANCE"]
        
        # P2 - based on task type
        if task_type in self.rules["P2_TASK_TYPE"]:
            result["P2_TASK_TYPE"] = self.rules["P2_TASK_TYPE"][task_type]
        
        # P3 - based on scenario
        if scenario in self.rules["P3_SCENARIO"]:
            result["P3_SCENARIO"] = self.rules["P3_SCENARIO"][scenario]
        
        # P4 - suggestions (always available)
        result["P4_SUGGESTION"] = self.rules["P4_SUGGESTION"]
        
        return result
    
    def check_conflicts(self, rules: Dict) -> List[Dict]:
        """Check for rule conflicts"""
        conflicts = []
        
        # P0 cannot be overridden
        for p0 in rules.get("P0_HARD", []):
            conflicts.append({
                "type": "hard_rule",
                "rule": p0["name"],
                "action": "MUST_ENFORCE"
            })
        
        return conflicts
    
    def resolve_conflict(self, rule1: Dict, rule2: Dict) -> Dict:
        """Resolve conflict using priority"""
        priority_order = ["P0", "P1", "P2", "P3", "P4"]
        
        p1 = priority_order.index(rule1.get("priority", "P4"))
        p2 = priority_order.index(rule2.get("priority", "P4"))
        
        if p1 <= p2:
            return rule1
        return rule2


# Global instance
_rule_engine = None

def get_rule_engine() -> RuleEngine:
    global _rule_engine
    if _rule_engine is None:
        _rule_engine = RuleEngine()
    return _rule_engine


if __name__ == "__main__":
    engine = RuleEngine()
    
    # Test
    rules = engine.get_rules_for_task("research", "low", "")
    
    print("=== Rules for research task (low risk) ===")
    for priority, rule_list in rules.items():
        print(f"\n{priority}:")
        for r in rule_list:
            print(f"  - {r['name']}: {r.get('rule', r.get('description', ''))}")
