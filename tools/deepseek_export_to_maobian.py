#!/usr/bin/env python3
"""Convert a DeepSeek data export ZIP into a maobian-sessions-v1 JSON.

Usage:
  pip install Pillow
  python tools/deepseek_export_to_maobian.py --zip deepseek_data.zip --out history.json

The converter runs locally, never uploads the archive, and only reads the
current branch of each conversation by default.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import io
import json
import os
import sys
import zipfile
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

try:
    from PIL import Image, ImageOps
except ImportError:
    print("Please install Pillow: pip install Pillow", file=sys.stderr)
    raise SystemExit(1)


def iso_ts(value: str) -> int:
    if not value:
        return 0
    try:
        return int(dt.datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp() * 1000)
    except Exception:
        return 0


def text_of(fragment: dict[str, Any]) -> str:
    return str(fragment.get("content") or "").strip()


def compress_image(zf: zipfile.ZipFile, path: str, max_side: int, quality: int) -> str | None:
    try:
        raw = zf.read(path)
    except KeyError:
        return None
    try:
        image = Image.open(io.BytesIO(raw))
        image = ImageOps.exif_transpose(image)
        if image.mode in ("RGBA", "LA") or "transparency" in image.info:
            rgba = image.convert("RGBA")
            background = Image.new("RGB", rgba.size, (255, 251, 242))
            background.paste(rgba, mask=rgba.split()[-1])
            image = background
        else:
            image = image.convert("RGB")
        if max(image.size) > max_side:
            image.thumbnail((max_side, max_side), Image.LANCZOS)
        out = io.BytesIO()
        image.save(out, "JPEG", quality=quality, optimize=True, progressive=True)
        encoded = base64.b64encode(out.getvalue()).decode("ascii")
        return "data:image/jpeg;base64," + encoded
    except Exception:
        return None


def current_chain(session: dict[str, Any]) -> list[dict[str, Any]]:
    messages = session.get("messages") or []
    by_id = {str(m.get("id")): m for m in messages}
    current = by_id.get(str(session.get("current_message_id")))
    if current is None:
        return list(messages)
    chain: list[dict[str, Any]] = []
    seen: set[str] = set()
    while current is not None and str(current.get("id")) not in seen:
        chain.append(current)
        seen.add(str(current.get("id")))
        parent = current.get("parent_id")
        current = by_id.get(str(parent)) if parent is not None else None
    chain.reverse()
    return chain


def convert_session(
    zf: zipfile.ZipFile,
    session: dict[str, Any],
    *,
    max_side: int,
    quality: int,
    include_images: bool,
    all_branches: bool,
) -> tuple[dict[str, Any], dict[str, int]]:
    if all_branches:
        messages = sorted(session.get("messages") or [], key=lambda m: str(m.get("inserted_at") or ""))
    else:
        messages = current_chain(session)

    image_cache: dict[str, str | None] = {}
    stats = {"messages": 0, "images": 0, "failed_images": 0, "tools": 0}
    out_messages: list[dict[str, Any]] = []

    for message in messages:
        role = "user" if message.get("role") == "USER" else "assistant"
        texts: list[str] = []
        thoughts: list[str] = []
        attachments: list[dict[str, Any]] = []
        tools: list[dict[str, Any]] = []

        for fragment in message.get("fragments") or []:
            kind = fragment.get("type")
            if kind in ("REQUEST", "RESPONSE", "TEMPLATE_RESPONSE"):
                value = text_of(fragment)
                if value:
                    texts.append(value)
            elif kind == "THINK":
                value = text_of(fragment)
                if value:
                    thoughts.append(value)
            elif kind == "FILE":
                for file in fragment.get("files") or []:
                    name = str(file.get("file_name") or "附件")
                    file_id = str(file.get("id") or name)
                    if file.get("is_image") and include_images:
                        path = str(file.get("export_path") or "")
                        if path not in image_cache:
                            image_cache[path] = compress_image(zf, path, max_side, quality)
                        data = image_cache[path]
                        if data:
                            attachments.append({
                                "id": "att_" + file_id,
                                "kind": "image",
                                "name": name,
                                "type": "image/jpeg",
                                "size": len(data),
                                "data": data,
                            })
                            stats["images"] += 1
                        else:
                            stats["failed_images"] += 1
                            attachments.append({
                                "id": "att_" + file_id,
                                "kind": "file",
                                "name": name,
                                "type": "image/jpeg",
                                "size": int(file.get("file_size") or 0),
                            })
                    else:
                        attachments.append({
                            "id": "att_" + file_id,
                            "kind": "file",
                            "name": name,
                            "type": "",
                            "size": int(file.get("file_size") or 0),
                        })
            elif kind == "TOOL_SEARCH":
                queries = fragment.get("queries") or []
                results = fragment.get("results") or []
                detail = " / ".join(str(q) for q in queries)[:120]
                if results:
                    detail = (detail + " · " if detail else "") + str(len(results)) + " 条"
                tools.append({
                    "name": "web_search",
                    "label": "联网搜索",
                    "ok": fragment.get("status") != "FAILED",
                    "detail": detail,
                })
                stats["tools"] += 1
            elif kind == "READ_LINK":
                results = fragment.get("results") or []
                title = results[0].get("title") if results and isinstance(results[0], dict) else ""
                tools.append({"name": "read_url", "label": "读了网页", "ok": True, "detail": str(title or "")[:100]})
                stats["tools"] += 1
            elif kind == "TOOL_OPEN":
                tools.append({
                    "name": "open_page",
                    "label": "打开网页",
                    "ok": fragment.get("status") != "FAILED",
                    "detail": str(fragment.get("title") or "")[:100],
                })
                stats["tools"] += 1

        content = "\n\n".join(texts).strip()
        reasoning = "\n\n".join(thoughts).strip()
        failed = message.get("status") == "FAILED"
        if failed and not content:
            content = "（DeepSeek 导出：这条回复失败）"
        if not content and not attachments and not reasoning and not tools:
            continue

        out_messages.append({
            "id": "dsm_" + str(session.get("id", ""))[:8] + "_" + str(message.get("id")),
            "role": role,
            "content": content,
            "ts": iso_ts(str(message.get("inserted_at") or "")),
            "excluded": False,
            "reasoning": reasoning,
            "reasoningOpen": False,
            "attachments": attachments,
            "toolRuns": tools,
            "proactive": False,
            "error": failed,
        })
        stats["messages"] += 1

    first_ts = out_messages[0]["ts"] if out_messages else iso_ts(str(session.get("inserted_at") or ""))
    last_ts = out_messages[-1]["ts"] if out_messages else iso_ts(str(session.get("updated_at") or ""))
    session_id = "ds_" + str(session.get("id", ""))[:18]
    converted = {
        "id": session_id,
        "title": str(session.get("title") or "DeepSeek 聊天记录"),
        "messages": out_messages,
        "summary": "",
        "summaryAt": 0,
        "createdAt": first_ts,
        "updatedAt": last_ts,
    }
    return converted, stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert a DeepSeek export ZIP to maobian-sessions-v1 JSON.")
    parser.add_argument("--zip", required=True, help="DeepSeek data export .zip")
    parser.add_argument("--out", required=True, help="output JSON path")
    parser.add_argument("--max-side", type=int, default=1100, help="max image side (default 1100)")
    parser.add_argument("--quality", type=int, default=80, help="JPEG quality (default 80)")
    parser.add_argument("--no-images", action="store_true", help="skip image data")
    parser.add_argument("--all-branches", action="store_true", help="include all messages, not just current branch")
    args = parser.parse_args()

    if not os.path.isfile(args.zip):
        print("ZIP not found: " + args.zip, file=sys.stderr)
        return 1

    with zipfile.ZipFile(args.zip) as zf:
        names = set(zf.namelist())
        index_name = "chat_session_index.json"
        if index_name in names:
            index = json.loads(zf.read(index_name).decode("utf-8"))
        else:
            index = []
        entries = []
        for item in index:
            sid = str(item.get("id") or "")
            path = "chat_sessions/" + sid + ".json"
            if path in names:
                entries.append((path, item))
        if not entries:
            for name in sorted(names):
                if name.startswith("chat_sessions/") and name.endswith(".json"):
                    entries.append((name, {}))
        if not entries:
            print("No chat_sessions/*.json found in ZIP", file=sys.stderr)
            return 1

        sessions: list[dict[str, Any]] = []
        total = {"messages": 0, "images": 0, "failed_images": 0, "tools": 0}
        for path, item in entries:
            session = json.loads(zf.read(path).decode("utf-8"))
            converted, stats = convert_session(
                zf,
                session,
                max_side=max(200, args.max_side),
                quality=max(10, min(95, args.quality)),
                include_images=not args.no_images,
                all_branches=args.all_branches,
            )
            if not converted["messages"]:
                continue
            sessions.append(converted)
            for key in total:
                total[key] += stats[key]
            print("converted {}: {} messages, {} images, {} tools".format(
                converted["title"], stats["messages"], stats["images"], stats["tools"]
            ))

        if not sessions:
            print("No importable messages", file=sys.stderr)
            return 1

        out = {
            "format": "maobian-sessions-v1",
            "exportedAt": dt.datetime.now(dt.timezone.utc).isoformat(),
            "activeId": sessions[0]["id"],
            "sessions": sessions,
            "meta": {
                "source": "deepseek-export",
                "messages": total["messages"],
                "images": total["images"],
                "toolRuns": total["tools"],
            },
        }
        with open(args.out, "w", encoding="utf-8") as handle:
            json.dump(out, handle, ensure_ascii=False, separators=(",", ":"))
        print("wrote {} ({:.2f} MB), {} sessions, {} messages, {} images".format(
            args.out, os.path.getsize(args.out) / 1024 / 1024, len(sessions), total["messages"], total["images"]
        ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
