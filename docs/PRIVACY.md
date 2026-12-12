# 隐私与数据

## 数据在哪里

| 数据 | 位置 |
|---|---|
| 会话、消息、记忆、日记、世界书、设置 | 浏览器 localStorage |
| 图片、语音音频、完整状态 | IndexedDB（优先） |
| API Key | 浏览器 localStorage（设置里） |
| 导出的 JSON | 你选择的本地文件 |

没有服务器、没有账号、没有遥测。

## 会请求哪些第三方

只有你配置的接口会收到数据：

- OpenAI 兼容 `/chat/completions`；
- 可选 `/audio/speech`、`/audio/transcriptions`；
- 可选 DeepSeek `/anthropic/v1/messages`、`/v1/tools/asr`、`/v1/tools/tts`；
- 兜底搜索会请求 DuckDuckGo / Wikipedia / Jina。

请求内容取决于你开启的功能：聊天会发送上下文；搜索会发送查询；语音会发送音频；图片会发送给支持视觉的模型。

## Key

- Key 只存在本地浏览器；
- 导出的 JSON **包含 Key**；
- 公开部署时，任何能执行同源脚本的人都能读取 localStorage 里的 Key；
- 不要把 Key 写进 HTML、Issue、截图或仓库；
- 怀疑泄露时去平台重置。

## 删除数据

- 设置 → 数据 → 清空全部；
- 或清除该站点的 localStorage / IndexedDB；
- 删除导出的 JSON 和原始 DeepSeek 导出包。

## DeepSeek 工具费用

原生搜索/ASR/TTS 是 DeepSeek 的付费能力，按量计费；价格以官方页面为准。应用本身不收费。

## 儿童与敏感内容

这是一个通用聊天客户端；请遵守你所在地区法律和所用模型的服务条款。不要用它处理你无权处理的他人数据。
