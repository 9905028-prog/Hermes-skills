#!/usr/bin/env python
"""CDP full-page screenshot helper — single websocket sends commands & receives responses.

Usage:
  python cdp_fullpage_screenshot.py --url <http://...> --output <path>

Prerequisites:
  - Chrome CDP on port 9224 with --remote-allow-origins=*
  - websocket-client: pip install websocket-client
"""
import json, base64, time, sys, threading, queue, argparse

try:
    import websocket
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "websocket-client"])
    import websocket

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--cdp-port", default="9224")
    args = parser.parse_args()

    import urllib.request
    with urllib.request.urlopen(f"http://127.0.0.1:{args.cdp_port}/json", timeout=5) as r:
        targets = json.loads(r.read())
    page = next((t for t in targets if t["type"] == "page"), None)
    if not page:
        print("ERROR: no page target")
        sys.exit(1)
    ws_url = page["webSocketDebuggerUrl"]

    ws = websocket.create_connection(ws_url, timeout=15)
    responses = queue.Queue()

    def listen():
        while ws.sock and ws.sock.fileno() != -1:
            try:
                raw = ws.recv()
                data = json.loads(raw)
                if "id" in data:
                    responses.put(data)
            except Exception:
                break
        ws.close()
    threading.Thread(target=listen, daemon=True).start()
    time.sleep(0.3)

    cid = 1
    def send(method, params=None):
        nonlocal cid
        msg = {"id": cid, "method": method}
        if params: msg["params"] = params
        ws.send(json.dumps(msg))
        cid += 1
        try:
            return responses.get(timeout=8)
        except queue.Empty:
            print(f"ERROR: timeout {method}")
            sys.exit(1)

    send("Page.enable")
    send("Page.navigate", {"url": args.url})

    for _ in range(15):
        r = send("Runtime.evaluate", {"expression": "document.readyState"})
        if r.get("result",{}).get("result",{}).get("value") == "complete":
            break
        time.sleep(0.5)

    r = send("Page.captureScreenshot", {
        "format": "png",
        "captureBeyondViewport": True
    })
    if "result" in r and "data" in r["result"]:
        img = base64.b64decode(r["result"]["data"])
        with open(args.output, "wb") as f:
            f.write(img)
        print(f"SAVED: {args.output} ({len(img)} bytes)")
    else:
        print(f"ERROR: {r}")
        sys.exit(1)

if __name__ == "__main__":
    main()
