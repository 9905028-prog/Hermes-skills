#!/usr/bin/env python3
"""测试所有配置的模型是否可正常响应"""
import sys
import os
import time
from datetime import datetime

# 添加venv路径
sys.path.insert(0, '/Users/zhangqing/.hermes/installs/ff2b13d63cfa9054/environments/d23d2386865d46b591d0d4d6f62585c3/venv/lib/python3.14/site-packages')

from openai import OpenAI

# 从环境变量读取API密钥
PROVIDERS = {
    "agnes": {
        "api_key": os.environ.get('HERMES_AGNES_KEY', ''),
        "base_url": "https://api.agnes-ai.cn/v1",
        "timeout": 600
    },
    "agnes-30": {
        "api_key": os.environ.get('HERMES_AGNES_30_KEY', ''),
        "base_url": "https://api.agnes-ai.cn/v1",
        "timeout": 600
    },
    "sensenova": {
        "api_key": os.environ.get('HERMES_SENSENOVA_KEY', ''),
        "base_url": "https://token.sensenova.cn/v1",
        "timeout": 240
    },
    "longcat": {
        "api_key": os.environ.get('HERMES_LONGCAT_KEY', ''),
        "base_url": "https://api.longcat.chat/openai/v1",
        "timeout": 240
    },
    "openrouter": {
        "api_key": os.environ.get('HERMES_OPENROUTER_KEY', ''),
        "base_url": "https://openrouter.ai/api/v1",
        "timeout": 240
    },
}

TEST_MESSAGES = [
    {"role": "user", "content": "请用一句话回复：测试成功"},
]

MODELS_TO_TEST = [
    ("agnes-2.5-flash", "agnes", "飞书/微信主模型"),
    ("agnes-3.0-flash", "agnes-30", "全局默认模型"),
    ("sensenova-6.8-flash-lite", "sensenova", "企业微信模型"),
    ("LongCat-2.0", "longcat", "Fallback第2位"),
    ("openrouter/free", "openrouter", "QQBot模型"),
    ("nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free", "openrouter", "Fallback第3位"),
    ("deepseek-v4-flash", "sensenova", "Fallback第4位"),
]

def test_model(model_name, provider, description):
    """测试单个模型"""
    print(f"\n{'='*60}")
    print(f"测试: {description}")
    print(f"模型: {model_name} | 提供商: {provider}")
    print(f"{'='*60}")
    
    try:
        if provider not in PROVIDERS:
            print(f"❌ 未找到提供商配置: {provider}")
            return False
        
        cfg = PROVIDERS[provider]
        api_key = cfg["api_key"]
        
        if not api_key or api_key == '':
            print(f"❌ API密钥为空")
            return False
        
        client = OpenAI(
            api_key=api_key,
            base_url=cfg["base_url"],
            timeout=cfg["timeout"]
        )
        
        start_time = time.time()
        
        # openrouter需要额外header
        extra_headers = {}
        if provider == "openrouter":
            extra_headers = {"HTTP-Referer": "https://hermes-agent.nousresearch.com"}
        
        # kimi-k3不支持temperature参数
        kwargs = {
            "model": model_name,
            "messages": TEST_MESSAGES,
            "max_tokens": 50,
            "extra_headers": extra_headers
        }
        
        if model_name != "kimi-k3":
            kwargs["temperature"] = 0.1
        
        response = client.chat.completions.create(**kwargs)
        elapsed = time.time() - start_time
        
        choice = response.choices[0]
        content = choice.message.content
        if content is None:
            content = ""
        content = content.strip()
        
        if not content:
            print(f"⚠️ 响应为空")
            return False
        
        print(f"✅ 响应成功 ({elapsed:.2f}s)")
        print(f"   模型: {response.model}")
        print(f"   内容: {content[:80]}{'...' if len(content) > 80 else ''}")
        usage = response.usage
        if usage:
            print(f"   Token: in={usage.prompt_tokens} out={usage.completion_tokens} total={usage.total_tokens}")
        
        return True
        
    except Exception as e:
        error_msg = str(e)
        if len(error_msg) > 100:
            error_msg = error_msg[:100] + "..."
        print(f"❌ 失败: {type(e).__name__}: {error_msg}")
        return False

def main():
    print(f"Hermes 模型健康检查 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")
    
    results = []
    for model_name, provider, description in MODELS_TO_TEST:
        time.sleep(1)  # 避免速率限制
        success = test_model(model_name, provider, description)
        results.append({
            "description": description,
            "model": model_name,
            "provider": provider,
            "success": success
        })
    
    # 汇总
    print(f"\n{'='*60}")
    print("汇总报告")
    print(f"{'='*60}")
    
    total = len(results)
    passed = sum(1 for r in results if r['success'])
    failed = total - passed
    
    for r in results:
        status = "✅" if r['success'] else "❌"
        print(f"{status} {r['description']}: {r['model']}")
    
    print(f"\n总计: {passed}/{total} 通过, {failed}/{total} 失败")
    
    if failed > 0:
        print("\n需要调整的模型:")
        for r in results:
            if not r['success']:
                print(f"  - {r['description']} ({r['model']})")
    
    return failed == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
