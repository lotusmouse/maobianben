# 自托管 / 部署

## 最简单：本地打开

双击 `index.html`。聊天可用；麦克风、语音识别和部分跨域接口在 `file://` 下可能被浏览器限制。

## 本地 HTTP

```bash
python -m http.server 8080
```

打开 `http://localhost:8080`。这是开发/语音测试的推荐方式。

## GitHub Pages

仓库自带 `.github/workflows/pages.yml`：

1. 推到 GitHub 的 `main`；
2. Settings → Pages → Source 选 **GitHub Actions**；
3. 等 workflow 完成，访问 `https://<user>.github.io/<repo>/`。

HTTPS 下麦克风权限更稳定。静态页面没有后端，所有数据仍在访问者浏览器里。

## 自定义域名

在 Pages 设置里绑定域名，并在仓库根放 `CNAME`。不要提交任何 Key。

## CORS

浏览器直接请求模型接口，需要接口允许跨域。若被拦截：

- 用支持 CORS 的中转地址；
- 或把应用部署到与接口同源的静态服务器；
- 或使用本地代理（注意不要把 Key 暴露给不可信代理）。

## 安全

这是单用户本地应用。不要把它直接部署成多用户服务而不加认证、隔离和内容安全审核。
