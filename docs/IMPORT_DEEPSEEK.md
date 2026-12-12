# 导入 DeepSeek 官方导出

## 格式

DeepSeek 导出的 ZIP 通常包含：

```text
manifest.json
chat_session_index.json
chat_sessions/<uuid>.json
chat_sessions/<uuid>_files/...
```

会话 JSON 的 `messages` 是树（`parent_id` / `current_message_id`），包含 `REQUEST`、`RESPONSE`、`THINK`、`FILE`、`TOOL_SEARCH`、`READ_LINK`、`TOOL_OPEN` 等 fragment。

## 转换

```bash
pip install Pillow
python tools/deepseek_export_to_maobian.py \
  --zip deepseek_data-YYYY-MM-DD.zip \
  --out 毛边本-DeepSeek聊天记录.json
```

默认：

- 只取 `current_message_id` 的**当前分支**（编辑/重生成分叉不会混进来）；
- `THINK` → 思维链；
- `REQUEST` / `RESPONSE` / `TEMPLATE_RESPONSE` → 正文；
- `FILE` 图片压缩到最长边 1100、JPEG 80；
- `TOOL_SEARCH` / `READ_LINK` / `TOOL_OPEN` → 工具记录。

## 导入

在毛边本里点「导入 JSON」，选择转换后的文件；检测到 `format: maobian-sessions-v1` 会提示「追加」，不会覆盖现有设置。

## 注意

- 转换在本地完成，不会上传 ZIP；
- 图片会显著增加 JSON 体积；
- 分支消息默认不导入；需要完整分支可修改脚本；
- 分享转换文件前先确认里面没有私人聊天。
