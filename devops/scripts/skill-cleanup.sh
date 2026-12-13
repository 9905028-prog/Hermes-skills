# 技能清理脚本

**用途**: 批量删除建议技能，生成清理报告。

## 使用方法
```bash
# 一键清理（危险，需确认）
bash ~/.hermes/skills/devops/scripts/skill-cleanup.sh --confirm

#  dry-run 模式（只显示要删除的）
bash ~/.hermes/skills/devops/scripts/skill-cleanup.sh --dry-run
```

## 脚本逻辑
1. 读取建议删除列表
2. 检查技能是否在使用中
3. 备份到 `.archive/` 目录
4. 删除技能目录
5. 生成清理报告

## 安全措施
- 默认 dry-run 模式
- 删除前检查使用记录
- 保留备份供恢复
- 生成完整报告
