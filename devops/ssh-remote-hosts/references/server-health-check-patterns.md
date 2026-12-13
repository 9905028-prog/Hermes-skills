# Server Health Check Patterns

Patterns for running parallel diagnostics across multiple SSH-accessible remote hosts.

## Quick parallel health check

```bash
for alias in remote1 remote2; do
  ssh -o ConnectTimeout=10 -o BatchMode=yes $alias "sudo bash -s" << 'SCRIPT'
echo "=== OS ==="
cat /etc/os-release | head -4
uname -a
echo
echo "=== CPU ==="
lscpu | grep -E "Architecture|CPU\(s\)|Model name|CPU MHz"
echo
echo "=== Memory ==="
free -h
echo
echo "=== Disk ==="
df -h | grep -v tmpfs
echo
echo "=== Uptime ==="
uptime
echo
echo "=== Ports ==="
ss -tlnp 2>/dev/null || netstat -tlnp
echo
echo "=== Running services ==="
systemctl list-units --type=service --state=running --no-pager | head -15
echo
echo "=== Last errors ==="
journalctl -p err --no-pager -n 10
echo
echo "=== ZOMBIE ==="
ps aux | awk '{if($8=="Z") print}' | wc -l
echo
echo "=== UPDATES ==="
if command -v yum &>/dev/null; then
  yum check-update --quiet 2>/dev/null | wc -l
elif command -v apt &>/dev/null; then
  apt list --upgradable 2>/dev/null | wc -l
fi
echo
echo "=== TOP PROCESSES ==="
ps aux --sort=-%mem | head -8
SCRIPT
done
```

## What each check means

| Check | Alert threshold |
|-------|----------------|
| CPU load | > 2x CPU cores for 1-min average |
| Available memory | < 200MB for <2GB systems |
| Swap used | > 1GB (means OOM pressure) |
| Disk | > 90% usage |
| ZOMBIE processes | > 0 |
| Updates | any available (especially on EOL distros) |
| SSH auth errors | frequent "maximum authentication attempts exceeded" = brute force attack |

## Common EOL concerns

- CentOS 7 EOL June 2024 — no more security updates from upstream
- yum repos may redirect to vault.centos.org
- `yum check-update` may return 0 updates even with known CVEs because repos are dead

## Known-good diagnostic one-liner

```bash
ssh $alias "echo 'CPU:' \$(nproc) 'Mem:' \$(free -m | awk '/Mem:/{print \$7}' ) 'Disk:' \$(df -h / | awk 'NR==2{print \$5}') 'Uptime:' \$(uptime -p 2>/dev/null || uptime | awk -F',' '{print \$2}') 'Load:' \$(cat /proc/loadavg | awk '{print \$1}') 'Zombie:' \$(ps -eo stat | grep -c Z)"
```
