# 숏폼 공장

episode.json 한 개 → 3D 장면(Blender) + AI 내레이션(Gemini TTS) + 자막 → 세로 릴스 mp4

## 준비 (새 작업 환경마다 한 번)
```bash
python3 -m venv /home/user/.venv-blender
/home/user/.venv-blender/bin/pip install bpy      # Blender 파이썬 모듈 (약 400MB)
```
Gemini 키는 환경의 Network secrets에 `generativelanguage.googleapis.com` / 헤더 `x-goog-api-key`로 저장되어 있다.

## 만들기
```bash
GEMINI_API_KEY=x python3 factory/make.py episodes/001-franklin          # 실제 키는 프록시가 넣어줌
/home/user/.venv-blender/bin/python factory/blender/render_scenes.py episodes/001-franklin --preview   # 장면 구도만 빠르게 확인
```

## 파일
- `make.py` — 전체 조립 (3D 렌더 호출, TTS, 자막, 용어 카드, ffmpeg)
- `blender/kit.py` — 캐릭터(윤재, 서아, 엑스트라, 프랭클린 등), 조명, 카메라
- `blender/sets.py` — 세트(교실, 칠판, 방, 18세기 서재, 노을길)와 소품
- `blender/render_scenes.py` — episode.json의 `scene3d`를 읽어 장면 PNG 렌더
- `post.py` — Make 웹훅으로 업로드 (선택)
- `WORKFLOW.md` — 댓글 요청 → 영상 → 업로드 → 답글 운영 절차

## 무료 한도
- Gemini TTS: 모델마다 하루 10회 (영상 1편 = 8회). 막히면 `TTS_MODEL`로 다른 TTS 모델 지정.
- Gemini 이미지 생성: 무료 0회 → 그래서 3D는 Blender로 직접 렌더링.
