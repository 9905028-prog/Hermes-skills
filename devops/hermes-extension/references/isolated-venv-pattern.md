# Isolated Venv Pattern — C++ Extension Libraries on Windows

When integrating a third-party Python library with native C++ extensions (like PaddlePaddle, PyTorch, OpenCV) into Hermes on Windows, **never install into the Hermes venv**. Use this isolated venv pattern instead.

## Why

- Hermes `PYTHONPATH` is injected by the process and points to the main venv — `pip install` without clearing it installs to the wrong place
- C++ extension .pyd files can conflict with existing packages
- Large dependencies (PaddlePaddle 104MB, PyTorch 2GB) bloat the Hermes venv
- Hermes venv may have corrupted .pyd files from previous install/uninstall cycles

## The Pattern

### 1. Create isolated venv

```bash
# ⚠️ Must use Windows native path; MSYS /c/Users/... causes silent venv creation failure
/c/Users/Administrator/.workbuddy/binaries/python/versions/3.13.12/python.exe \
  -m venv "C:\Users\Administrator\.hermes\<name>"
```

### 2. Install with PYTHONPATH cleared

```bash
PYTHONPATH= /c/Users/Administrator/.hermes/<name>/Scripts/python.exe \
  -m pip install <package> -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 3. Create wrapper script

Path: `C:/Users/Administrator/AppData/Local/hermes/scripts/<name>.py`

The script must:
- Insert the venv's site-packages into `sys.path` at the top
- Set `PYTHONPATH=` in the env (or clear it programmatically) before imports
- Suppress C++ stdout noise using `os.dup2()` (file descriptor level, not just `sys.stdout` redirection)
- Handle numpy ndarray → JSON-serializable conversion
- Be callable from Hermes tools or cron jobs

### 4. Suppress C++ stdout noise

Native C++ libraries print directly to the stdout file descriptor, bypassing Python's `sys.stdout`. Use this pattern:

```python
import os, io, contextlib

def _silent_cpp(fn, *args, **kwargs):
    devnull = os.open(os.devnull, os.O_WRONLY)
    old_fd = os.dup(1)
    os.dup2(devnull, 1)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return fn(*args, **kwargs)
    finally:
        os.dup2(old_fd, 1)
        os.close(devnull)
        os.close(old_fd)
```

### 5. Verify

```bash
PYTHONPATH= /c/Users/Administrator/.hermes/<name>/Scripts/python.exe \
  /c/Users/Administrator/AppData/Local/hermes/scripts/<name>.py <test_file>
```

## Known Pitfalls

| Pitfall | Symptom | Fix |
|---------|---------|-----|
| MSYS path for venv | `-m venv` succeeds but dir is empty | Use `C:\Users\...` native path |
| PYTHONPATH not cleared | pip installs to Hermes venv, not isolated dir | Prepend `PYTHONPATH=` to pip command |
| PaddlePaddle 3.3.1 oneDNN | `ConvertPirAttribute2RuntimeAttribute` error | Downgrade to 3.2.2 |
| C++ output to stdout | `ReduceMeanCheckIfOneDNNSupport` noise | Use `os.dup2(devnull, 1)` fd-level redirect |
| numpy ndarray in output | `TypeError: Object of type ndarray is not JSON serializable` | Convert with `.tolist()` before json.dumps |