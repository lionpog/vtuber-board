"""從 Holodex 抓直播資料，存成 data.json。只用 Python 內建套件。

用法：先設定環境變數 HOLODEX_API_KEY，再執行 python fetch.py
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = os.environ.get("HOLODEX_BASE", "https://holodex.net/api/v2")


def get(path, key, **params):
    url = f"{BASE}{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(
        url, headers={"X-APIKEY": key, "User-Agent": "vtuber-board/1.0"}
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as res:
                return json.load(res)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                sys.exit(f"Holodex 拒絕存取（{e.code}），請檢查 API 金鑰。")
            if attempt == 2 or (e.code != 429 and e.code < 500):
                raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise
        time.sleep(5 * (attempt + 1))


def simplify(video, org=""):
    channel = video.get("channel") or {}
    channel_id = channel.get("id") or video.get("channel_id") or ""
    return {
        "id": video["id"],
        "title": video.get("title") or "",
        "channel": channel.get("name") or channel_id,
        "channel_en": channel.get("english_name") or "",
        "channel_id": channel_id,
        "org": org or channel.get("org") or "",
        "status": video["status"],
        "start": video.get("start_actual")
        or video.get("start_scheduled")
        or video.get("available_at"),
        "viewers": video.get("live_viewers") or 0,
    }


def main():
    key = os.environ.get("HOLODEX_API_KEY", "").strip()
    if not key:
        sys.exit("找不到 HOLODEX_API_KEY，請先設定 API 金鑰。")
    config = json.loads((HERE / "config.json").read_text(encoding="utf-8"))

    found = {}

    def add(videos, org=""):
        for v in videos:
            if v.get("status") in ("live", "upcoming") and v.get("type") == "stream":
                item = simplify(v, org)
                if item["start"]:
                    found.setdefault(item["id"], item)

    for org in config.get("orgs", []):
        add(get("/live", key, org=org, type="stream",
                max_upcoming_hours=config.get("upcoming_hours", 168)), org)
        time.sleep(1)
    if config.get("channels"):
        add(get("/users/live", key, channels=",".join(config["channels"])))

    out = {
        "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "streams": sorted(found.values(), key=lambda s: s["start"]),
    }
    (HERE / "data.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(f"完成，共 {len(found)} 筆直播。")


if __name__ == "__main__":
    main()
