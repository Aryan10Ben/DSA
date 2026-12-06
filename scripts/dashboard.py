"""Deterministic, offline archive index. Never runs submitted code or reads credentials."""
from pathlib import Path
from collections import Counter, defaultdict
from urllib.parse import quote
import argparse
import html
import json
import re

EXT = {'.py':'Python','.cpp':'C++','.cc':'C++','.cxx':'C++','.c':'C','.sql':'SQL','.java':'Java','.js':'JavaScript','.ts':'TypeScript','.go':'Go','.rs':'Rust','.kt':'Kotlin','.cs':'C#','.rb':'Ruby','.swift':'Swift','.php':'PHP','.scala':'Scala','.sh':'Shell'}
SKIP = {'scripts','tests','docs','workflows-review','.github','assets','data'}
START, END = '<!-- DASHBOARD:START -->', '<!-- DASHBOARD:END -->'

def plain(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]*>', '', s)).split())

def cell(s):
    return html.escape(str(s), quote=False).replace('|', '&#124;').replace('[','&#91;').replace(']','&#93;').replace(chr(96),'&#96;').replace('\n',' ')

def link(path):
    return quote(path.as_posix(), safe='/')

def read_text(p):
    if not p.is_file() or p.is_symlink() or p.stat().st_size > 2_000_000:
        return ''
    return p.read_text(encoding='utf-8', errors='replace')

def scan(root):
    rows = []
    for folder in sorted(root.iterdir(), key=lambda p:p.name.casefold()):
        if not folder.is_dir() or folder.is_symlink() or folder.name.startswith('.') or folder.name in SKIP:
            continue
        files = sorted(p for p in folder.iterdir() if p.is_file() and not p.is_symlink() and p.suffix.lower() in EXT and p.stat().st_size > 0)
        if not files:
            continue
        desc = read_text(folder/'README.md')
        lc_url = re.search(r'(?i)https://leetcode\.com/problems/([a-z0-9-]+)/?', desc[:1500])
        gfg_url = re.search(r'(?i)https://(?:www\.)?geeksforgeeks\.org/problems/([a-z0-9-]+)/?', desc[:1500])
        match_lc = re.match(r'^(\d+)[.-][ -]*(.+)$', folder.name)
        match_cf = re.match(r'^(\d+[A-Za-z]\d*)\.\s+(.+)$', folder.name)
        if folder.name.endswith(' - GFG') or gfg_url:
            platform, title = 'GFG', folder.name.removesuffix(' - GFG')
        elif lc_url or match_lc:
            platform, title = 'LeetCode', match_lc.group(2) if match_lc else folder.name
        elif match_cf:
            platform, title = 'Codeforces', match_cf.group(2)
        else:
            platform, title = 'Unclassified', folder.name
        difficulty_match = re.search(r'(?im)^\s*(?:#{1,6}\s*(?:Difficulty:\s*)?|<h[1-6]>\s*(?:Difficulty:\s*)?)(Easy|Medium|Hard)\b', desc)
        if not difficulty_match:
            difficulty_match = re.search(r'(?i)\bDifficulty\s*:\s*(?:</?\w+>\s*)*(Easy|Medium|Hard)\b', desc[:1500])
        difficulty = difficulty_match.group(1).title() if difficulty_match else 'Unknown'
        tags = re.search(r'(?is)Topic Tags:\s*</strong>\s*(?:<br\s*/?>)?\s*(.*?)(?:</p>|$)', desc)
        topics = sorted(set(plain(t) for t in re.findall(r'<code>(.*?)</code>', tags.group(1), re.S|re.I) if plain(t))) if tags else []
        meta_text = read_text(folder/'metadata.json')
        if meta_text:
            meta = json.loads(meta_text)
            if not isinstance(meta, dict):
                raise ValueError(f'Invalid metadata object: {folder.name}')
            if meta.get('platform') in {'LeetCode','GFG','Codeforces'}:
                if platform != 'Unclassified' and platform != meta['platform']:
                    raise ValueError(f'Platform conflict: {folder.name}')
                platform = meta['platform']
            if isinstance(meta.get('title'), str) and meta['title'].strip(): title = meta['title']
            if meta.get('difficulty') in {'Easy','Medium','Hard','Unknown'}: difficulty = meta['difficulty']
            if isinstance(meta.get('topics'), list) and all(isinstance(t,str) for t in meta['topics']): topics = sorted(set(t.strip() for t in meta['topics'] if t.strip()))
        title = title.replace('-', ' ') if match_lc and '.' not in folder.name.split(' ',1)[0] else title
        rows.append({'platform':platform,'title':title,'difficulty':difficulty,'topics':topics,'folder':folder.name,'languages':sorted(set(EXT[p.suffix.lower()] for p in files)), 'files':[p.name for p in files]})
    return rows

def render(rows):
    platforms = Counter(r['platform'] for r in rows)
    difficulty = Counter(r['difficulty'] for r in rows)
    langs = Counter(l for r in rows for l in r['languages'])
    topics = defaultdict(list)
    for r in rows:
        for t in r['topics'] or ['Unclassified']:
            topics[t].append(r)
    result = ['## Archive dashboard','',f'**{len(rows)} archived problem folders** · {sum(len(r["files"]) for r in rows)} solution files','', 'Counts reflect files in this repository; acceptance and platform totals are not independently verified. A problem can have multiple languages or duplicate folders.','', '| Platform | Archived folders |','|---|---:|']
    result += [f'| {k} | {platforms[k]} |' for k in ['LeetCode','GFG','Codeforces','Unclassified']]
    result += ['', '| Easy | Medium | Hard | Unknown |','|---:|---:|---:|---:|', '| '+' | '.join(str(difficulty[k]) for k in ['Easy','Medium','Hard','Unknown'])+' |','', '**Languages:** '+(', '.join(f'{cell(k)} ({v})' for k,v in sorted(langs.items())) or 'None archived yet.'),'','[Browse the full problem and topic index](docs/INDEX.md)']
    index = ['# Problem index','','Generated from repository files. No external solved counts or acceptance claims.','','| Problem | Platform | Difficulty | Languages |','|---|---|---|---|']
    for r in rows:
        index.append(f'| [{cell(r["title"])}](../{link(Path(r["folder"]))}/) | {r["platform"]} | {r["difficulty"]} | {cell(", ".join(r["languages"]))} |')
    if not rows: index.append('| No archived problems yet | — | — | — |')
    index += ['','## Topic navigation']
    for topic, items in sorted(topics.items(),key=lambda t:t[0].casefold()):
        index += ['',f'### {cell(topic)}'] + [f'- [{cell(r["title"])}](../{link(Path(r["folder"]))}/)' for r in items]
    if not topics: index += ['','Topics will appear when problem metadata is available.']
    return '\n'.join(result)+'\n', '\n'.join(index)+'\n'

def generate(root, check=False):
    readme = root/'README.md'
    source = readme.read_text(encoding='utf-8')
    if source.count(START)!=1 or source.count(END)!=1 or source.index(START)>source.index(END):
        raise ValueError('README dashboard markers missing or invalid')
    dashboard,index = render(scan(root))
    expected = source.split(START)[0]+START+'\n'+dashboard+END+source.split(END)[1]
    files = {readme:expected,root/'docs'/'INDEX.md':index}
    changed = [p for p,data in files.items() if not p.exists() or p.read_text(encoding='utf-8')!=data]
    if not check:
        for p in changed:
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(files[p],encoding='utf-8')
    return changed

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    changed=generate(args.root,args.check)
    print('Stale files:' if args.check else 'Updated files:', ', '.join(x.name for x in changed) or 'none')
    return int(args.check and bool(changed))

if __name__=='__main__': raise SystemExit(main())
