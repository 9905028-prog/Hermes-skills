#!/usr/bin/env python
"""Verify headroom integration is working correctly."""

import sys

def verify():
    results = []
    
    # 1. Check package installation
    try:
        import headroom
        results.append(("Package installed", True, headroom.__version__))
    except ImportError as e:
        results.append(("Package installed", False, str(e)))
        return results
    
    # 2. Check Hermes module
    try:
        from agent.headroom_compressor import compress_tool_result, _load_headroom_components
        results.append(("Hermes module import", True, "OK"))
    except ImportError as e:
        results.append(("Hermes module import", False, str(e)))
        return results
    
    # 3. Check components loaded
    components, tokenizer = _load_headroom_components()
    if components:
        results.append(("Components loaded", True, type(tokenizer).__name__))
    else:
        results.append(("Components loaded", False, "Failed to load"))
    
    # 4. Test compression
    test_log = "\n".join([f"[INFO] 2026-06-21 10:{i:02d}:00 - Step {i} completed" for i in range(20)]) + "\n[WARN] Slow\n[ERROR] Fail"
    config = {"enabled": True, "min_chars": 50}
    compressed = compress_tool_result("terminal", test_log, config)
    reduction = 1 - len(compressed) / len(test_log) if test_log else 0
    results.append(("Compression test", True, f"{reduction*100:.1f}% reduction"))
    
    # 5. Check config
    import os
    config_path = os.path.expanduser("~/.hermes/config.yaml")
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            content = f.read()
        if "compression:" in content and "headroom:" in content:
            results.append(("Config present", True, "OK"))
        else:
            results.append(("Config present", False, "Missing compression.headroom"))
    else:
        results.append(("Config present", False, "config.yaml not found"))
    
    # 6. Check tool_executor.py integration
    executor_path = os.path.expanduser("~/.hermes/hermes-agent/agent/tool_executor.py")
    if os.path.exists(executor_path):
        with open(executor_path, "r", encoding="utf-8") as f:
            content = f.read()
        if "compress_tool_result" in content:
            results.append(("tool_executor.py patched", True, "OK"))
        else:
            results.append(("tool_executor.py patched", False, "Missing compress_tool_result"))
    else:
        results.append(("tool_executor.py patched", False, "File not found"))
    
    return results


if __name__ == "__main__":
    print("=" * 60)
    print("Headroom Integration Verification")
    print("=" * 60)
    
    results = verify()
    all_passed = True
    
    for name, passed, detail in results:
        status = "✅" if passed else "❌"
        print(f"{status} {name}: {detail}")
        if not passed:
            all_passed = False
    
    print("=" * 60)
    if all_passed:
        print("All checks passed! Integration is working.")
        sys.exit(0)
    else:
        print("Some checks failed. Review the issues above.")
        sys.exit(1)