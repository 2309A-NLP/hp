# WebUI 说明

本 WebUI 仅用于上交展示和测试证据导航，不代表完整生产前端。

## 启动方式

```powershell
python -m uvicorn webui.app:app --host 127.0.0.1 --port 18180
```

## 页面说明

- 首页：工单总览
- `/preview/readme`：README Markdown 预览
- `/ticket/03`
- `/ticket/04`
- `/ticket/12`
- `/ticket/14`
- `/ticket/15`
- `/ticket/16`
- `/ticket/17`

## 数据来源

- `README.md`
- `docs/工单对照审核表.md`
- 各工单 `测试/测试结果.md`
- `docs/screenshots/`
