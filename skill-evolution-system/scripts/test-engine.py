#!/usr/bin/env python3
"""技能自进化引擎测试脚本"""

import sys
from pathlib import Path

# 添加技能目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "skill-evolution-system"))

from skill_evolution_engine import SkillEvolutionEngine, record_skill_use, get_skill_stats

def test_engine():
    """测试核心引擎"""
    print("🧪 技能自进化引擎测试")
    print("=" * 60)

    # 测试记录技能使用
    print("\n1. 测试记录技能使用...")
    record_skill_use("hermes-agent", success=True)
    record_skill_use("browser-automation", success=True)
    record_skill_use("send_message", success=False)
    print("   ✅ 成功记录3个技能使用")

    # 测试获取技能统计
    print("\n2. 测试获取技能统计...")
    stats = get_skill_stats("hermes-agent")
    print(f"   hermes-agent: {stats['use_count']}次, 成功率: {stats['success_rate']:.2%}")
    print("   ✅ 统计获取成功")

    # 测试获取所有技能摘要
    print("\n3. 测试获取所有技能摘要...")
    engine = SkillEvolutionEngine()
    summary = engine.get_all_skills_summary()
    print(f"   共 {len(summary)} 个技能:")
    for s in summary[:5]:
        print(f"     - {s['name']}: {s['status']} ({s['use_count']}次)")
    print("   ✅ 摘要获取成功")

    print("\n✅ 所有测试通过")

if __name__ == "__main__":
    test_engine()
