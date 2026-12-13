# Offline Installation Guide for CLI-Anything

## 1. Obtain the source code
- Copy the repository via USB drive from a machine that has internet access.
- Alternatively, use a domestic mirror (e.g., Gitee) if accessible:
  ```bash
  git clone https://gitee.com/HKUDS/CLI-Anything.git
  ```
- Verify the directory contains:
  - `README.md`
  - `requirements.txt`
  - `package.json`
  - Subdirectories: `gimp/agent-harness`, `blender/agent-harness`, `inkscape/agent-harness`, `audacity/agent-harness`, etc.

## 2. Install dependencies
Ensure you have:
- Python 3.9+
- Node.js 18+
- Git (for submodules, if any)

In the CLI-Anything root:
```bash
pip install -r requirements.txt
npm install
```

## 3. Build each harness you intend to use
For each software (e.g., GIMP, Blender):
```bash
cd gimp/agent-harness
pip install -e .
```
Repeat for other harnesses.

## 4. Use with Hermes
The skill provides a runner script:
```
~/AppData/Local/hermes/scripts/cli-anything-runner.py
```
Example invocation:
```
/terminal python ~/AppData/Local/hermes/scripts/cli-anything-runner.py gimp "export --path C:/tmp/output.png"
```
Replace `gimp` and the command as needed.

## 5. Troubleshooting
- **Module not found**: Ensure you ran `pip install -e .` in the harness directory.
- **Permission errors**: Run the script with sufficient rights to access the target software.
- **No output**: Verify the harness is installed: `pip list | grep cli-anything-<software>`