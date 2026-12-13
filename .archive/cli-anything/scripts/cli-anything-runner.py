import subprocess
import sys

def run_cli_anything(software: str, command: str):
    """
    software: e.g., 'gimp', 'blender', 'inkscape'
    command: the command to send to the harness REPL
    """
    cmd = [
        sys.executable,
        "-m",
        f"{software}.agent_harness.repl",
        "--cmd",
        command,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout, result.stderr, result.returncode

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: cli-anything-runner.py <software> <command>")
        sys.exit(1)
    software = sys.argv[1]
    command = " ".join(sys.argv[2:])
    out, err, code = run_cli_anything(software, command)
    print(out)
    if err:
        print(err, file=sys.stderr)
    sys.exit(code)