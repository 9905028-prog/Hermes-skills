# Protocol Comparison

## VLESS vs VMess
| Feature | VLESS | VMess |
|---------|-------|-------|
| Overhead | Lower | Higher |
| Authentication | UUID only | UUID +alterId |
| Encryption | None (layered) | AES-128-GCM + ChaPoly |
| REALITY support | ✅ Yes | ❌ No |
| Future-proof | Better | Legacy |

## REALITY vs SSL
| Feature | REALITY | SSL/TLS |
|---------|---------|---------|
| Certificate | None needed | Required (Let's Encrypt etc.) |
| SNI spoofing | Supported | Not needed |
| DPI resistance | High | Medium |
| Setup complexity | Low | Medium |

## Recommended Protocols
- **Best for most users**: VLESS + REALITY (no cert, strong anti-DPI)
- **Legacy support**: VMess (still widely supported)
- **Low latency**: Trojan (TCP-only, simple)
- **QUIC support**: Hysteria2 (UDP-based, good for mobile)
