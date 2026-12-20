import json,subprocess,base64,sys
lines=json.load(open("lines.json"))
idx=[int(a) for a in sys.argv[1:]] or range(len(lines))
for i in idx:
    t=lines[i]
    body={"contents":[{"parts":[{"text":"낮고 매혹적인 목소리의 한국어 게임 트레일러 내레이터처럼, 긴장감 있게 천천히 읽어주세요: "+t}]}],
      "generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Charon"}}}}}
    r=subprocess.run(["curl","-s","-X","POST","https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent","-H","x-goog-api-key: dummy","-H","Content-Type: application/json","--data-binary",json.dumps(body)],capture_output=True,text=True)
    try:
        d=json.loads(r.stdout)["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
    except Exception: print(i,r.stdout[:400]); continue
    open(f"audio/l{i}.pcm","wb").write(base64.b64decode(d))
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","s16le","-ar","24000","-ac","1","-i",f"audio/l{i}.pcm",f"audio/l{i}.wav"])
    print("ok",i)
