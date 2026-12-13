# Vision Tools Troubleshooting

> **Session:** 2026-06-06 — vision_analyze + browser_vision both failed
> **Root cause:** Environment configuration issues (region restriction + missing browser)

---

## Error Patterns

### Pattern 1: vision_analyze 403 Region Restriction

```
Error code: 403 - {'error': {'message': 'This model is not available in your region.', 'code': 403}}
```

**Diagnosis:**
- The auxiliary vision model used by `vision_analyze` is region-locked
- This is a **provider-side restriction**, not a local config issue
- Common with Chinese-region deployments using international model providers

**Fix options:**
1. Configure a region-available vision provider in `~/.hermes/config.yaml`
2. Use `browser_vision` instead (requires Chrome installed)
3. Ask user to describe the image content directly

### Pattern 2: browser_vision Chrome Launch Failure

```
Auto-launch failed: Chrome exited early (exit code: 0) without writing DevToolsActivePort
Chrome exited before providing DevTools URL (no stderr output from Chrome)
```

**Diagnosis:**
- Sandbox environment does not have Chrome/Chromium installed
- Headless browser dependency missing

**Fix options:**
1. **Windows host:** Install Chrome via PowerShell:
   ```powershell
   Start-BitsTransfer -Source "https://dl.google.com/chrome/install/latest/chrome_installer.exe" -Destination "$env:TEMP\chrome_installer.exe"
   Start-Process "$env:TEMP\chrome_installer.exe" -ArgumentList "/silent /install" -Wait
   ```

2. **Linux sandbox:** Install chromium-browser:
   ```bash
   apt-get update && apt-get install -y chromium-browser
   # or
   yum install -y chromium
   ```

3. **Alternative:** Use `vision_analyze` with a properly configured provider

---

## Verification Steps

Before attempting vision tools, verify:

### 1. Check image file validity
```bash
file /path/to/image.jpg
# Expected: "JPEG image data, JFIF standard..."
```

### 2. Check Chrome availability
```bash
which google-chrome chromium-browser chromium
# Should return a path if installed
```

### 3. Check vision provider config
```bash
cat ~/.hermes/config.yaml | grep -A5 vision
# Should have provider, model, and api_key configured
```

---

## Fallback Workflow

When vision tools fail, use this fallback chain:

```
1. Verify image file is valid (file command)
2. Ask user to describe image content
3. If user provides description, proceed with analysis
4. If user cannot describe, offer to retry after config fix
```

---

## Key Insight

**Vision tools are environment-dependent.** Unlike text-based tools, they require:
- A vision-capable model provider (for `vision_analyze`)
- A Chrome/Chromium browser (for `browser_vision`)

When both fail, the issue is **infrastructure**, not the agent's approach. Report the diagnosis clearly and offer concrete fix steps.
