# 前端筛选/清除按钮 Bug 排查与修复

> 2026-07-23 sales-dashboard 筛选 bug 实战记录

## 症状

1. 用户在表单下拉中选了"区域=武汉"等筛选项
2. 右上角"已联动筛选·清除"提示**不出现**
3. 手动点击"清除"按钮**无效果**，筛选仍然生效

## 根因

两个函数覆盖范围不完整，都只处理了**图表联动筛选**（`chartSet`、`drill.*`），忽略了**表单下拉筛选**（门店类型/区域/门店/大类/中类/小类）。

```javascript
// ❌ 有问题的写法
function updateDrillTip() {
  const active = chartSet.size > 0 || !!drill.payment_method || (drill.hour !== null) || !!drill.date;
  // 只检查图表联动，不检查表单下拉
}
function clearLinkage() {
  // 只清空 chartSet/drill.*，不清空表单下拉
}
```

## 修复方案

### updateDrillTip() — 增加表单下拉检查

```javascript
function updateDrillTip() {
  const chartActive = chartSet.size > 0 || !!drill.payment_method || (drill.hour !== null) || !!drill.date;
  const sel = document.getElementById('f-store-type').value ||
              document.getElementById('f-store').value ||
              document.getElementById('f-region').value ||
              document.getElementById('f-category').value ||
              document.getElementById('f-category-l2').value ||
              document.getElementById('f-category-l3').value;
  const active = chartActive || !!sel;
  document.getElementById('drill-tip').style.display = active ? 'inline' : 'none';
}
```

### clearLinkage() — 同时清空图表联动 + 表单下拉

```javascript
function clearLinkage() {
  let changed = false;
  // 清空图表联动筛选
  if (chartSet.has('store_id')) { document.getElementById('f-store').value=''; chartSet.delete('store_id'); changed=true; }
  if (chartSet.has('region'))   { document.getElementById('f-region').value=''; chartSet.delete('region'); changed=true; }
  if (drill.payment_method) { drill.payment_method=null; changed=true; }
  if (drill.hour !== null) { drill.hour=null; changed=true; }
  if (drill.date) { drill.date=null; changed=true; }
  // 清空表单下拉筛选（非空即重置）
  ['f-store-type','f-store','f-region','f-category','f-category-l2','f-category-l3']
    .forEach(id => { const el = document.getElementById(id); if (el && el.value) { el.value=''; changed=true; } });
  if (changed) { updateDrillTip(); onFilterChange(); }
}
```

## 修复验证

1. 打开页面 → 所有下拉默认 → "已联动筛选"提示不出现 ✅
2. 选"区域=武汉" → "已联动筛选·清除"提示出现 ✅
3. 点击"清除" → 所有下拉回到默认 → 提示消失 → 数据恢复全量 ✅
4. 通过图表点击联动筛选 → 同样提示出现，清除也有效 ✅

## 通用排查流程

1. 先用 curl 验证后端 API 正常：`curl "URL?region=武汉"` 返回 200 + 正确数据
2. 后端正常 → 问题在前端 JS
3. 搜索 `updateDrillTip` / `clearLinkage` / `resetFilters` / `removeFilter`
4. 检查每个函数是否覆盖了**所有筛选维度**（图表联动 + 表单下拉）
5. 确保清除后触发 `onFilterChange()` 重新拉取数据