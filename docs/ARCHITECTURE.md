# 架构

## 一句话

一个 HTML 文件里包含：静态 UI、IIFE 应用逻辑、localStorage/IndexedDB 持久化、OpenAI 兼容聊天客户端、DeepSeek 原生工具客户端、浏览器语音/搜索兜底。

## 分层

```text
index.html
├─ <style>   纸本主题、布局、组件、响应式
├─ <body>    rail / topbar / chat / composer / drawer / diary / album / voice
└─ <script>  IIFE
   ├─ 常量与默认状态
   ├─ 存储（localStorage 文本 + IndexedDB 大对象）
   ├─ 渲染（sessions / chat / memory / diary / heat / album / look / api）
   ├─ 聊天 API（OpenAI 兼容 /chat/completions）
   ├─ 工具循环（记忆 / 相册 / 语音 / 搜索）
   ├─ DeepSeek 原生工具（Anthropic Messages / ASR / TTS）
   ├─ 语音输入 / 播放 / 通话
   ├─ 导入导出
   └─ init / bind*
```

## 持久化

- **localStorage**：`cream_journal_chat_v1`，保存去掉大图/语音后的状态，避免 iOS 配额；
- **IndexedDB**：保存完整状态（含图片、语音音频、相册）；
- 启动时若 IndexedDB 有更新状态，优先使用；
- 导出 JSON 是完整状态；分享前必须清理 Key 和私人内容。

## 聊天链路

1. `buildContext` 组装 system + 历史 + 时间/世界书尾巴；
2. 普通模式走 OpenAI 兼容 `/chat/completions`；
3. 智能搜索开启且 DeepSeek Key 可用时，走 `/anthropic/v1/messages` 的服务端 `deepseek_web_search` / `deepseek_read_url`；
4. 工具循环最多 5 轮：模型返回 tool_calls → 客户端执行 → tool 结果回填 → 继续；
5. 最终文本/思维链/工具记录写入消息，按需生成语音条。

## 语音链路

- 录音：`getUserMedia` + MediaRecorder（缓存麦克风流，避免重复授权）；
- 转写：优先 DeepSeek `/v1/tools/asr`（WAV），兜底 `/audio/transcriptions` 或浏览器识别；
- 朗读：优先 DeepSeek `/v1/tools/tts`（PCM 24k → WAV），兜底浏览器 `speechSynthesis`；
- 通话：复用麦克风流分段录音 + 原生 ASR + 原生 TTS。

## 搜索链路

- 原生搜索：DeepSeek Messages API + server tools；返回 text/thinking/server_tool_use/web_search_tool_result；
- 兜底：DuckDuckGo Instant Answer + 中文/英文维基 + Jina/Bing（并行、超时、缓存）。

## 设计取舍

- **单文件**：好分发、好备份、好改；代价是可维护性和测试成本。
- **本地优先**：没有后端，隐私好；代价是 CORS、Key 暴露面、跨设备同步缺失。
- **纸本 UI**：大量 CSS 手写；不引入 UI 框架。
