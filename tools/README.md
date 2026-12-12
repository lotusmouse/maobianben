# 工具

## deepseek_export_to_maobian.py

把 DeepSeek 官方数据导出 ZIP 转成毛边本可追加导入的 JSON。

```bash
pip install Pillow
python tools/deepseek_export_to_maobian.py --zip deepseek_data-YYYY-MM-DD.zip --out history.json
```

参数：

- `--max-side`：图片最长边，默认 1100；
- `--quality`：JPEG 质量，默认 80；
- `--no-images`：跳过图片；
- `--all-branches`：包含所有分支（默认只导当前分支）。

脚本只读本地 ZIP，不上传任何内容。
