# 数据格式

## 完整状态（导出/备份）

```json
{
  "version": 6,
  "settings": {},
  "persona": {},
  "memories": [],
  "worldbook": {"entries": []},
  "sessions": [],
  "activeId": "s_...",
  "diary": {"entries": {}},
  "album": {"photos": []},
  "savedAt": 0
}
```

导入完整状态会**覆盖**当前会话、记忆和设置。

## 会话包（追加）

```json
{
  "format": "maobian-sessions-v1",
  "activeId": "ds_...",
  "sessions": [
    {
      "id": "ds_...",
      "title": "标题",
      "messages": [],
      "summary": "",
      "summaryAt": 0,
      "createdAt": 0,
      "updatedAt": 0
    }
  ]
}
```

应用检测到 `format` 后**追加**会话，保留当前设置、记忆、主题和相册。

## 消息

```json
{
  "id": "m_...",
  "role": "user | assistant",
  "content": "正文",
  "ts": 0,
  "reasoning": "思维链",
  "reasoningOpen": false,
  "attachments": [],
  "toolRuns": [],
  "voice": null,
  "usage": null,
  "proactive": false,
  "error": false
}
```

附件：

```json
{"id":"att_...","kind":"image|text|file","name":"...","type":"...","size":0,"data":"data:image/..."}
```

语音：

```json
{"text":"转写","audio":"data:audio/wav;base64,...","mime":"audio/wav","duration":3,"only":true,"pending":false}
```

## 兼容性

- `version < 6` 会做一次品牌名迁移；
- 导入时所有消息会经过 `normalizeSession`，未知字段会被丢弃；
- 图片/语音数据会优先进入 IndexedDB，localStorage 只保留文字备份。
