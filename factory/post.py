#!/usr/bin/env python3
"""완성된 에피소드를 Make 웹훅으로 보내 인스타 릴스로 올린다.

사용법:
    MAKE_WEBHOOK_URL=https://hook.us2.make.com/... python3 factory/post.py episodes/001-franklin <공개 영상 URL>

웹훅 주소는 그 주소만 알면 누구나 회원님 계정에 올릴 수 있으므로 저장소에 넣지 않는다.
"""
import json
import os
import sys
import urllib.request
from pathlib import Path


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    hook = os.environ.get("MAKE_WEBHOOK_URL")
    if not hook:
        sys.exit("MAKE_WEBHOOK_URL 환경변수가 없어요.")
    ep_dir, video_url = Path(sys.argv[1]), sys.argv[2]
    ep = json.loads((ep_dir / "episode.json").read_text())
    u = ep["upload"]
    caption = f"{u['caption']}\n\n{' '.join(u['hashtags'])}\n\n📚 {u['source']}"
    body = {"video_url": video_url, "caption": caption[:2200], "thumb_offset": 0}
    req = urllib.request.Request(hook, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        print(r.status, r.read().decode())


if __name__ == "__main__":
    main()
