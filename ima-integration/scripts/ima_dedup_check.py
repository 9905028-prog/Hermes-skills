#!/usr/bin/env python3
"""IMA 知识库去重检查脚本。

在上传前拉取 IMA 全量标题归一化集合，过滤掉已在库内的文章。
只输出被跳过的 title，调用方据此过滤待上传列表。

用法：python3 ima_dedup_check.py <sogou_recent.json>
输出：JSON {kept, skip_existing, skipped_titles, all_titles_count, total_articles}
"""
import json, os, re, subprocess, sys

KB_ID = '50MNuV6S1liAnIMi-HmR15FggB80HViMtm3_SkNi8Rw='
API = os.path.expanduser('~/.hermes/skills/ima/ima_api.cjs')


def norm(s):
    """归一化标题用于去重比对（去空白、小写）"""
    return re.sub(r'\s+', ' ', s or '').strip().lower()


def load_env():
    """从 ~/.hermes/.env 读取 IMA 凭证"""
    env = {}
    for line in open(os.path.expanduser('~/.hermes/.env')):
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        k, v = line.split('=', 1)
        env[k.strip()] = v.strip()
    return env


def ima_call(path, payload, creds):
    args = ['node', API, path, payload, json.dumps(creds)]
    r = subprocess.run(args, capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        raise RuntimeError(f'ima_call failed: {r.stderr}')
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        return {}


def main():
    if len(sys.argv) < 2:
        print(json.dumps({'error': 'usage: ima_dedup_check.py <sogou_recent.json>'}))
        return
    articles = json.load(open(sys.argv[1]))
    # 取最新一轮（sogou_recent.json 可能有多页数据，取 articles 字段）
    if 'articles' in articles:
        articles = articles['articles']

    creds = load_env()
    client_id = creds.get('IMA_OPENAPI_CLIENTID', '')
    api_key = creds.get('IMA_OPENAPI_APIKEY', '')
    if not client_id or not api_key:
        print(json.dumps({'error': 'IMA credentials missing in ~/.hermes/.env'}))
        return
    creds_obj = json.dumps({'clientId': client_id, 'apiKey': api_key})

    # 分页拉取全量标题
    all_titles_norm = set()
    offset = 0
    page_size = 50
    while True:
        payload = json.dumps({
            'knowledge_base_id': KB_ID,
            'offset': offset,
            'limit': page_size,
        })
        result = ima_call('openapi/wiki/v1/get_knowledge_list', payload, creds_obj)
        items = result.get('data', {}).get('list', [])
        for item in items:
            t = item.get('title', '') or item.get('media_name', '')
            if t:
                all_titles_norm.add(norm(t))
        total = result.get('data', {}).get('total_count', offset)
        if offset + page_size >= total:
            break
        offset += page_size

    # 过滤
    skip = []
    keep = []
    for a in articles:
        t = a.get('title', '')
        if norm(t) in all_titles_norm:
            skip.append(t)
        else:
            keep.append(a)

    out = {
        'kept': keep,
        'skip_existing': skip,
        'skipped_titles': skip,
        'all_titles_count': len(all_titles_norm),
        'total_articles': len(articles),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
