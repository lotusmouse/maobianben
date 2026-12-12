# 毛边本 · Deckle Edge

<p align="center">
  <img src="assets/hero.png" alt="毛边本 · 一本会记住你的单文件 AI 聊天手账" width="920">
</p>

<p align="center">
  <b>一本会记住你的单文件 AI 聊天手账。</b><br>
  聊天、长期记忆、日记、热力图、世界书、相册、语音条、语音通话和联网搜索，都在一个 HTML 里。
</p>

<p align="center">
  <img alt="single file" src="https://img.shields.io/badge/build-single%20HTML-b7a58f">
  <img alt="no build" src="https://img.shields.io/badge/no%20build-just%20open%20it-9fb6c9">
  <img alt="license" src="https://img.shields.io/badge/license-MIT-d9a6b2">
</p>

---

## 这是什么

毛边本是一个**本地优先**的 AI 聊天手账：整个应用就是一个 `index.html`，没有后端、没有构建步骤、没有账号系统。打开它，填入你自己的 OpenAI 兼容接口（或 DeepSeek），它就像一本有毛边的纸本，会陪你聊天，也会记住你告诉它的小事。

它想做的不是“更快的聊天工具”，而是一本可以慢慢翻的电子手账：有纸张、便签、胶带、日记本、贴纸相册和一点点手写感。

> 这是 v0.1.0 的首个公开版本。接口、数据格式和 UI 仍可能变化；请先备份你的数据。

## 功能

- **单文件应用**：一个 HTML，双击打开；无需 npm、无需构建、无需服务器。
- **聊天**：流式输出、思维链折叠、Markdown、代码块、消息编辑/删除/重写、上下文压缩。
- **长期记忆**：手动/自动整理，支持分类、置顶、召回、冷却；AI 也可以通过工具新增、修改、删除记忆。
- **日记本**：每日一页、心情、AI 代写、聊天时参考最近日记。
- **聊天热力图**：把说过话的日子种成一年慢慢盛开的小花园。
- **世界书**：关键词触发的设定书签，作为系统资料附在对话里。
- **四格贴纸相册**：图片收藏；AI 可以决定把本轮图片贴进相册。
- **语音条**：录音、转写、播放、展开文字；AI 可以决定额外发一条语音条。
- **语音通话**：语音识别 + TTS 的轻量通话界面。
- **联网搜索**：DeepSeek 服务端 `deepseek_web_search` / `deepseek_read_url`；也支持公开接口兜底。
- **主题与纸张**：多套低饱和蓝粉纸本主题、背景纸、气泡颜色。
- **导入/导出**：完整状态 JSON、Markdown、追加式会话导入；支持把 DeepSeek 聊天记录转换后追加。
- **本地存储**：文字在 localStorage，图片等大对象优先在 IndexedDB；没有遥测。

## 快速开始

1. 下载或克隆本仓库；
2. 用 Chrome / Edge 打开 `index.html`；
3. 点右上角「接口」，填入：
   - Base URL（OpenAI 兼容，例如 `https://api.deepseek.com` 或 `https://api.openai.com/v1`）
   - API Key
   - 模型名（例如 `deepseek-flash`、`gpt-4o-mini`）
4. 开始聊天。

### 建议用本地 HTTP 打开

`file://` 也能聊天，但**麦克风、语音识别、部分跨域接口**在 `file://` 下会受浏览器限制。推荐：

```bash
python -m http.server 8080
# 打开 http://localhost:8080
```

或者直接部署到 GitHub Pages（见 [docs/SELF_HOSTING.md](docs/SELF_HOSTING.md)）。

## DeepSeek 原生工具（可选）

如果你有 DeepSeek API Key，可以在「设置 → DeepSeek 原生工具」中填入：

- **原生搜索**：走 `/anthropic/v1/messages` 的 `deepseek_web_search` / `deepseek_read_url` 服务端工具；
- **原生语音**：ASR 走 `/v1/tools/asr`，TTS 走 `/v1/tools/tts`（Stella / Tide 音色）；
- 不填 Key 也能用：搜索退回公开接口，语音退回浏览器能力/兼容转写接口。

> 这些是 DeepSeek 的付费工具能力，按量计费；详见 [docs/PRIVACY.md](docs/PRIVACY.md) 与官方价格页。**不要把 Key 提交到仓库。**

## 数据与隐私

- 应用没有后端，聊天、记忆、日记、相册、API Key 都保存在**你自己的浏览器**里；
- 只有你配置的模型接口、搜索接口、DeepSeek 工具接口会收到相应请求；
- 没有埋点、没有遥测、没有账号；
- **导出的 JSON 会包含 API Key 和聊天内容**，分享前请检查；
- `file://` 的 localStorage/IndexedDB 以浏览器为准，换路径/换浏览器可能看不到旧数据。

详见 [docs/PRIVACY.md](docs/PRIVACY.md)。

## 项目结构

```text
index.html                 单文件应用（核心）
assets/hero.png            仓库封面图
docs/                      架构、隐私、自托管、数据格式、路线图
examples/demo-session.json 可追加导入的演示会话
tools/                     DeepSeek 导出转换工具
.github/                   Issue / PR 模板与 Pages 工作流
```

## 导入已有聊天记录

应用支持两种 JSON：

1. 完整的毛边本备份（会覆盖当前状态）；
2. `format: "maobian-sessions-v1"` 的会话包（会**追加**到当前手账，保留设置与记忆）。

DeepSeek 官方导出 ZIP 可以用 [tools/deepseek_export_to_maobian.py](tools/deepseek_export_to_maobian.py) 转换：

```bash
pip install Pillow
python tools/deepseek_export_to_maobian.py \
  --zip deepseek_data-YYYY-MM-DD.zip \
  --out 毛边本-DeepSeek聊天记录.json
```

详见 [docs/IMPORT_DEEPSEEK.md](docs/IMPORT_DEEPSEEK.md)。

## 兼容性

- Chrome / Edge 最新版：完整体验（语音、剪贴板、IndexedDB）。
- Safari：大部分功能可用；语音识别/TTS 取决于系统。
- Firefox：聊天/记忆/日记可用；语音能力较弱。
- 移动端：已做响应式，但窄屏仍有细节可打磨。

## 已知限制

- 单文件意味着代码集中、可维护性有限；这是有意的取舍，不是“还没工程化”。
- 语音、联网搜索依赖第三方接口；网络、CORS、地区可用性会影响体验。
- DeepSeek 前缀缓存是“尽力而为”，图片/时间变化/记忆变化都可能导致命中下降。
- AI 生成内容可能有误；请自行判断，尤其是搜索、价格、医疗、法律等信息。
- 项目没有自动化 UI 测试（只有 DOM/静态检查）；欢迎补测试。

## 路线图

见 [docs/ROADMAP.md](docs/ROADMAP.md)。欢迎在 Issues 里认领。

## 贡献

欢迎 Issue、PR、设计建议和真实使用反馈。请先读 [CONTRIBUTING.md](CONTRIBUTING.md)。

- 不要提交 API Key、聊天记录、个人图片；
- 不要为了“工程化”轻易破坏单文件约束；
- 改动 UI 时尽量保持纸张/手账的语气；
- 提交前至少做一次浏览器手测和 JS 语法检查。

## 许可证

[MIT](LICENSE)。你可以自由使用、修改、分发；请保留版权声明。

## 致谢

- [DeepSeek API](https://api-docs.deepseek.com/) 提供模型、搜索、ASR/TTS 能力；
- [Google Fonts](https://fonts.google.com/) 提供字体；
- 以及所有愿意把这本小书继续写下去的人。

---

<p align="center"><i>“纸有毛边，字有温度。”</i></p>
