"""일본어 화면 뜻 채점용 읽기 표: 한자 단어 → 가나 읽기.
presets/ja-*.json 의 [단어, 읽기, ...] 에서 뽑는다. 다시 만들기: python3 tools/ja_yomi/gen.py"""
import json, re, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KJ = re.compile(r'[㐀-鿿々〆]')
out = {}
for f in ['ja-n5', 'ja-n4', 'ja-n3', 'ja-n2', 'ja-n1', 'ja-travel']:
    d = json.load(open(os.path.join(ROOT, 'presets', f + '.json'), encoding='utf-8'))
    for it in d['items']:
        w, r = str(it[0]).strip(), str(it[1] or '').strip()
        if r and KJ.search(w) and w not in out:
            out[w] = r
json.dump(out, open(os.path.join(ROOT, 'data', 'ja_yomi.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(out))
