# Wait, WHAT? — video engine (restore in a fresh session)

1. Library: `git clone https://github.com/lemomo-ai/lemo-opuscar /root/lemo-opuscar`, then install core+voice+music deps
   (the lemo-opuscar skill's `scripts/setup.sh deps core voice music`, run from the skill folder; or follow the library's AGENTS.md).
2. Engine into place (scripts expect these exact paths):
   cp -r engine/universe /home/claude/universe
   cp engine/*.part engine/*.py engine/produce.sh /home/claude/
3. New film `P`:
   mkdir -p /home/claude/P/vo /home/claude/P/out; cp -r engine/fonts /home/claude/P/fonts; cp engine/master.sh engine/CREDITS /home/claude/P/
   write P/vo/lines.json (voice bm_george, speed 0.93; last line "Wait... what? Follow for more.")
   cd /root/lemo-opuscar && .venv/bin/python core/tts/tts.py /home/claude/P/vo/lines.json /home/claude/P/vo
   film.part = cat engine/kit.part + engine/ast.part (astronaut films) or engine/money.part (money films) + the film code (see templates/)
   python3 /home/claude/assemble.py P "Title"
   sh /home/claude/produce.sh P file-name '<mix cfg json, one entry per stop>'   (see templates/produce_examples.txt)
4. Style rules: narrator top-right (default), astronaut = "you", caps: 'kinetic', outro: true, hook card from frame 0,
   keep scenes inside world y -300..+300, 30–40 s total (5–6 stops), facts verified with sources in FACTS.md.
5. Checks: readcheck ok, voice−music ≈ 10–12 dB, −14 LUFS, blackdetect 0, look at review/sheet.jpg.
6. Upload: copy mp4 to videos/, push, then Windsor youtube upload_video with
   video_url https://raw.githubusercontent.com/svetkouna/waitwhat-videos/main/videos/<file>.mp4, privacy private,
   made_for_kids false. Never make public / schedule without the user's explicit yes.

## IMPORTANT: final file
The final video WITH SOUND is <project>/<name>.mp4 (made by master.sh). <project>/out/video.mp4 is the silent picture only: never upload it. Before uploading, check: ffprobe -select_streams a shows an audio stream.
