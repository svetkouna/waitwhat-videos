import sys, json
proj = sys.argv[1]; title = sys.argv[2]
src = open('/home/claude/universe/index.html').read().split('\n')
part = lambda a, b: '\n'.join(src[a-1:b])
head = part(1, 65).replace('<title>Seven Octillion</title>', f'<title>{title}</title>')
vd = json.load(open(f'/home/claude/{proj}/vo/dur.json'))
out = '\n'.join([head, part(140, 174), part(206, 282), part(332, 361) if len(sys.argv) > 3 else '', open('/home/claude/subs-big.part').read(),
  f'const VDUR = {json.dumps(vd)};', open('/home/claude/stops-engine.part').read(), open(f'/home/claude/{proj}/film.part').read()])
# subtitles() reads CUES (global) — engine defines CUES array
open(f'/home/claude/{proj}/index.html', 'w').write(out)
