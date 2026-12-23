from pathlib import Path
import html, yaml, re, hashlib
from collections import Counter
ROOT=Path(__file__).resolve().parent.parent
def read(name):
    return yaml.safe_load((ROOT/'data'/f'{name}.yaml').read_text(encoding='utf-8'))
def e(v): return html.escape(str(v or ''),quote=True)
def lines(v): return e(v).replace('\n','<br>')
profile=read('profile'); work=read('work'); personal=read('personal'); career=read('career')
assert isinstance(profile,dict) and all(isinstance(x,list) for x in [work,personal,career])
assert all(x.get('skill') and x.get('level') for x in work)
assert all(x.get('skill') and x.get('level') for x in personal)
assert all(x.get('project') and re.fullmatch(r'\d{4}-\d{2}',x['start']) for x in career)
assert len({x['skill'] for x in work})==len(work),'duplicate work skill'
# Stable intra-page anchors. Aliases use longest-match-first and never link
# ambiguous career titles or a row back to itself.
def anchor_id(kind, value):
 suffix=hashlib.sha1(value.encode('utf-8')).hexdigest()[:10]
 slug=re.sub(r'[^a-z0-9]+','-',value.lower()).strip('-')[:36].rstrip('-')
 return '-'.join(x for x in (kind,slug,suffix) if x)
for item in work: item['anchor']=anchor_id('work',item['skill'])
for item in personal: item['anchor']=anchor_id('personal',item['skill'])
for item in career: item['anchor']=anchor_id('career',item['project']+' '+item['start'])

def alias_map(items):
 aliases={}
 for item in items:
  skill=item['skill']
  aliases[skill.casefold()]=item['anchor']
 for item in items:
  skill=item['skill']
  clean=re.sub(r'\s*[（(].*?[）)]','',skill).strip()
  for name in [clean]+re.split(r'\s+/\s+',clean):
   name=name.strip()
   if len(name)>=2 and name.casefold() not in {'api','ai','web','shell'}:
    aliases.setdefault(name.casefold(),item['anchor'])
 return aliases

work_alias=alias_map(work)
personal_alias=alias_map(personal)
def add_alias(aliases, alternate, skill, items):
 target=next((i['anchor'] for i in items if i['skill']==skill),None)
 if target: aliases[alternate.casefold()]=target
for alternate,skill in {
 'RAG':'ベクトルRAG / Embedding','ベクトル検索':'ベクトルRAG / Embedding',
 'Gemini Embedding':'ベクトルRAG / Embedding','OpenAPI':'API 設計・型定義（OpenAPI / Swagger）',
 'Swagger':'API 設計・型定義（OpenAPI / Swagger）','GitHubActions':'GitHub Actions',
 'Material-ui':'Material-UI (v3)','Material UI':'Material-UI (v3)',
 'ReactHookForm':'React Hook Form','react-hook-form':'React Hook Form',
 'ChakraUI':'Chakra UI','SQLServer':'SQL Server','React Router':'React Router',
 'React Testing Library':'Jest / React Testing Library','MCP':'MCP 連携（Jira / Confluence / Slack / Figma / Google Sheets）',
 'Yjs':'Yjs（CRDT）による同時編集','Claude Code':'Claude Code / Cursor / GitHub Copilot',
 'Artifacts':'Claude / Artifacts','Claude Artifacts':'Claude / Artifacts'
}.items(): add_alias(work_alias,alternate,skill,work)
for alternate,skill in {'AppRouter':'Next.js(AppRouter)','App Router':'Next.js(AppRouter)',
 'Pillow':'Python / Pillow','Remotion':'Node.js / FFmpeg / Remotion',
 'FFmpeg':'Node.js / FFmpeg / Remotion','OpenAI API':'OpenAI API',
 'Tweepy':'TweePy(TwitterAPI)'}.items(): add_alias(personal_alias,alternate,skill,personal)
counts=Counter(x['project'] for x in career)
career_alias={x['project'].casefold():x['anchor'] for x in career if counts[x['project']]==1}
grant=next(x['anchor'] for x in career if x['project']=='補助金案内アプリ')
career_alias['補助金アプリ']=grant
maps={'work':{**personal_alias,**work_alias,**career_alias},'personal':{**work_alias,**personal_alias,**career_alias}}
def matcher(aliases):
 patterns=[]
 for word in sorted(aliases,key=len,reverse=True):
  escaped=re.escape(word)
  if word[0].isascii() and word[0].isalnum(): escaped=r'(?<![a-zA-Z0-9_-])'+escaped
  if word[-1].isascii() and word[-1].isalnum(): escaped+=r'(?![a-zA-Z0-9_-])'
  patterns.append(escaped)
 return re.compile('|'.join(patterns),re.I)
matchers={key:matcher(aliases) for key,aliases in maps.items()}

def linked(value,context='work',exclude=None):
 raw=str(value or '')
 aliases=maps[context]
 out=[]; prev=0
 for m in matchers[context].finditer(raw):
  out.append(e(raw[prev:m.start()]))
  target=aliases[m.group().casefold()]
  label=e(m.group())
  out.append(label if target==exclude else f'<a class="xref" href="#{target}">{label}</a>')
  prev=m.end()
 out.append(e(raw[prev:]))
 return ''.join(out).replace('\n','<br>')

def ai_item(x):
 return f'<li class="ai-case"><strong>{linked(x["title"])}</strong><p><strong>課題：</strong>{linked(x["challenge"])}</p><p><strong>改善：</strong>{linked(x["improvement"])}</p></li>'

def lead(x):
 return f'<li><strong>{linked(x["title"])}</strong><p>{linked(x["description"])}</p></li>'
def aut(x):
 return f'<li><strong>{linked(x["title"])}（{e(x["label"])}）</strong><p>{linked(x["body"])}</p><small>{linked(x["tech"])}</small></li>'
def badge(level):
 class_='strong' if level in ('自走・実装可能','実装可能','活用・制作可能') else 'review' if level=='レビュー・確認' else 'neutral'
 return f'<span class="badge {class_}">{e(level)}</span>'
def tbl_row(item):
 a=item['anchor']
 return f'<tr id="{a}" data-kind="{e(item["level"])}"><th scope="row">{e(item["skill"])}</th><td>{badge(item["level"])}</td><td>{linked(item["experience"],exclude=a)}'+(f'<details class="approach"><summary>実装時の意識</summary><p>{linked(item["approach"],exclude=a)}</p></details>' if item['approach'] else '')+'</td></tr>'
def personal_text(raw):
 # Each name in the prose is itself a stable, linkable destination.
 by_name={x['skill']:x['anchor'] for x in personal}
 parts=[]; prev=0
 for m in re.finditer(r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]',raw):
  parts.append(e(raw[prev:m.start()]))
  key=m.group(1); label=m.group(2) or key
  parts.append(f'<span class="personal-skill" id="{by_name[key]}">{e(label)}</span>')
  prev=m.end()
 parts.append(e(raw[prev:]))
 return ''.join(parts)
def details_text(s,exclude=None):
 parts=[]
 for p in s.split('\n\n'):
  p=p.strip()
  if not p:continue
  if p.startswith('### '):parts.append(f'<h4>{linked(p[4:],exclude=exclude)}</h4>')
  elif p.startswith('## '):parts.append(f'<h4>{linked(p[3:],exclude=exclude)}</h4>')
  elif p.startswith('- '):parts.append('<ul>'+''.join(f'<li>{linked(x[2:] if x.startswith("- ") else x,exclude=exclude)}</li>' for x in p.splitlines())+'</ul>')
  else:parts.append(f'<p>{linked(p,exclude=exclude)}</p>')
 return ''.join(parts)
def pj(item):
 a=item['anchor']
 flags=[]
 if item.get('from_initial') is True:flags.append('初期参画')
 extra=''.join(f'<span class="tag">{e(f)}</span>' for f in flags)
 d=f'<details><summary>担当内容の詳細</summary>{details_text(item["details"],a)}</details>' if item.get('details') else ''
 return f'<article class="job" id="{a}"><div class="job-meta">{e(item["start"])} – {e(item["end"])}<div>{extra}</div></div><div><h3>{e(item["project"])}</h3><p>{linked(item["role"],exclude=a)}</p><p class="muted">{linked(item["notes"],exclude=a)}</p><div class="tech">{linked(item["technologies"],exclude=a)}</div>{d}</div></article>'
levels=['自走・実装可能','実装可能','活用・制作可能','実務経験あり','個人開発経験あり','レビュー・確認','補助的に使用','学習・試作','学習・資格取得']
def level_key(x):
 return (levels.index(x['level']) if x['level'] in levels else 99, x['skill'].casefold())
usage_priority={'current_project':0,'recent_parallel':1,'past_or_unconfirmed':2}
work=sorted(work,key=lambda x:(usage_priority.get(x.get('usage_group'),2),*level_key(x)))
primary_work=[x for x in work if x.get('usage_group') != 'past_or_unconfirmed']
other_work=[x for x in work if x.get('usage_group') == 'past_or_unconfirmed']
other_html='、'.join(f'<span class="other-skill" id="{x["anchor"]}">{e(x["skill"])}</span>' for x in other_work)
personal=sorted(personal,key=level_key)
lopts=''.join(f'<option>{e(l)}</option>' for l in levels if any(x['level']==l for x in primary_work))
CSS="""
:root{--ink:#18232c;--muted:#5b6872;--rule:#dce4e9;--bg:#f6f8fa;--accent:#08786f;--pale:#e5f3ee;--navy:#153147;font-family:system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans JP','Yu Gothic',Meiryo,sans-serif;color:var(--ink);background:var(--bg);line-height:1.7}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0}a{color:var(--accent);text-underline-offset:3px}header,main,footer{max-width:1120px;margin:auto;padding-inline:24px}header{padding-top:42px;padding-bottom:28px}.eyebrow{font-size:.78rem;font-weight:700;letter-spacing:.12em;color:var(--accent);text-transform:uppercase}.intro{display:flex;justify-content:space-between;align-items:end;gap:20px}h1{font-size:clamp(2rem,5vw,3.4rem);letter-spacing:-.035em;margin:.15em 0 .1em;line-height:1.22}h2{font-size:clamp(1.45rem,2.4vw,1.9rem);letter-spacing:-.025em;margin:0 0 .7rem}h3{font-size:1.12rem;line-height:1.5;margin:.25em 0 .65em}h4{margin:1em 0 .3em}.subtitle{font-weight:700;color:var(--navy);font-size:1.12rem;margin:.35rem 0 1rem}.summary{max-width:790px;font-size:1.05rem;line-height:1.9;margin-bottom:24px}.updated{white-space:nowrap;color:var(--muted);font-size:.8rem}.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.metric{padding:17px;background:white;border:1px solid var(--rule);border-top:3px solid var(--accent);border-radius:8px}.metric strong{display:block;color:var(--navy);font-size:1.65rem;line-height:1.25}.metric span{display:block;font-size:.82rem;color:var(--muted);margin-top:8px}.nav{display:flex;gap:12px 22px;flex-wrap:wrap;margin-top:22px;font-size:.91rem}.nav a{text-decoration:none;font-weight:650}.section{border-top:1px solid var(--rule);padding:34px 0}.section-label{font-size:.78rem;color:var(--accent);font-weight:700;letter-spacing:.1em}.section-intro{color:var(--muted);max-width:850px;margin:.25rem 0 1.25rem}.lead-grid,.skill-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.lead-card,.skill-card{background:white;border:1px solid var(--rule);border-radius:10px;padding:20px}.lead-card p,.skill-card p{margin:.4em 0}.skill-card small{color:var(--muted);display:block;line-height:1.65;margin-top:11px}.badge{display:inline-block;border-radius:5px;padding:3px 8px;background:var(--pale);color:#0b655d;font-size:.76rem;font-weight:700;line-height:1.5;white-space:normal}.badge.review{background:#fff2df;color:#815512}.badge.neutral{background:#edf0f3;color:#586670}.tag{display:inline-block;background:#eef2f4;color:#465560;border-radius:4px;padding:2px 6px;font-size:.76rem;line-height:1.5}.table-wrap{overflow:auto;border:1px solid var(--rule);border-radius:9px;background:white;max-width:100%}table{border-collapse:collapse;table-layout:auto;width:100%;min-width:580px;font-size:.88rem;line-height:1.6}thead{background:var(--navy);color:white}th,td{padding:12px 11px;text-align:left;vertical-align:top;border-bottom:1px solid var(--rule)}tbody th{color:var(--navy);min-width:166px;max-width:220px;overflow-wrap:anywhere}tbody td{min-width:100px}tbody td:last-child{min-width:245px;max-width:650px}tbody tr:nth-child(even){background:#fafcfd}tbody tr[hidden]{display:none}.controls{display:flex;gap:12px;flex-wrap:wrap;align-items:end;margin:12px 0}.controls label{display:block;font-size:.8rem;font-weight:700;color:var(--muted)}input,select,button{font:inherit;border:1px solid #bcc9d0;border-radius:6px;padding:8px 10px;background:white;color:var(--ink);max-width:100%}input{width:250px}button{cursor:pointer;font-weight:650}.count{color:var(--muted);font-size:.85rem;margin-left:auto}details{margin-top:12px}summary{color:var(--accent);font-weight:650;cursor:pointer}details p{margin:.5em 0}.approach{font-size:.8rem}.approach p{color:var(--muted)}.job-list{display:grid;gap:12px}.job{display:grid;grid-template-columns:190px minmax(0,1fr);background:white;border:1px solid var(--rule);border-radius:10px;padding:18px 20px;gap:18px}.job-meta{color:var(--muted);font-size:.9rem;font-weight:650}.job-meta div{margin-top:8px;display:flex;gap:5px;flex-wrap:wrap}.job h3{margin:0 0 .3rem}.job p{margin:.35em 0}.muted{color:var(--muted);font-size:.9rem}.tech{font-size:.85rem;color:var(--accent);font-weight:650;margin-top:.5rem}.job details{border-top:1px solid var(--rule);padding-top:10px}.job details p,.job details li{font-size:.9rem}.ai-list{background:white;border:1px solid var(--rule);border-radius:10px;padding:18px 24px 18px 42px}.ai-list li{margin:6px 0}.note{font-size:.83rem;color:var(--muted);line-height:1.8}footer{border-top:1px solid var(--rule);padding-block:22px 45px}.skip{position:absolute;top:-100px;left:10px;background:white;padding:12px;z-index:5}.skip:focus{top:10px}
.plain-list{padding-left:1.4em;margin:0}.plain-list li{margin:0 0 1em;padding-left:.2em}.plain-list p{margin:.2em 0}.plain-list small{color:var(--muted)}.plain-list strong{color:var(--navy);font-size:1rem}.section-label{letter-spacing:0}
.xref{color:var(--accent);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px}.xref:focus-visible{outline:2px solid var(--accent);outline-offset:2px}.job[id],tr[id],.personal-skill[id],#personal+section strong[id]{scroll-margin-top:24px}.personal-prose{max-width:900px}.personal-prose p{margin:.6em 0 1em}.personal-skill{font-weight:650}.personal-skill:target,#personal+section strong:target{background:var(--pale);outline:2px solid var(--accent);outline-offset:2px}.job:target{outline:2px solid var(--accent);outline-offset:3px;background:#f3fbf8}tr:target>th,tr:target>td{background:var(--pale)}
.other-skills{margin-top:20px}.other-skills h3{margin:0 0 6px}.other-skills p{margin:0;line-height:1.8}.other-skill{scroll-margin-top:20px}.other-skill:target{background:var(--pale);outline:2px solid var(--accent);outline-offset:2px}.ai-cases{max-width:1000px}.ai-case p{margin:.2em 0 .3em}.ai-case p strong{color:var(--ink);font-weight:700}
@media(max-width:720px){header,main,footer{padding-inline:16px}header{padding-top:24px}.intro{display:block}.updated{margin-top:8px}.metrics{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.metric{padding:12px}.metric strong{font-size:1.35rem}.lead-grid,.skill-grid{grid-template-columns:1fr}.section{padding:25px 0}.job{grid-template-columns:1fr;gap:8px;padding:14px}.controls{gap:9px}.controls>div{min-width:0;flex:1 1 145px}.controls input,.controls select{width:100%}.count{margin:0}.table-wrap{max-width:100%}}
@media print{:root{background:white;font-size:10pt}header,main,footer{max-width:none;padding-inline:0}header{padding-top:0}.nav,.controls,.skip{display:none}.section{padding:15px 0}.metrics,.lead-grid,.skill-grid,.job{break-inside:avoid}.table-wrap{overflow:visible;border:0}table{min-width:0;font-size:7.7pt}th,td{padding:6px}tbody th,tbody td,tbody td:last-child{min-width:0;max-width:none}.job{grid-template-columns:145px 1fr}.metric,.lead-card,.skill-card,.job{border:1px solid #ccc}a{color:inherit}.badge{white-space:normal}}
"""
JS="""
const rows=[...document.querySelectorAll('#work-rows tr')], search=document.getElementById('search'), level=document.getElementById('level'), count=document.getElementById('count');
function filter(){const q=search.value.trim().toLocaleLowerCase();let n=0;for(const row of rows){const match=(!q||row.textContent.toLocaleLowerCase().includes(q))&&(!level.value||row.dataset.kind===level.value);row.hidden=!match;if(match)n++}count.textContent=n+' / '+rows.length+' 件'}
for(const el of [search,level]){el.addEventListener('input',filter);el.addEventListener('change',filter)}
document.getElementById('reset').addEventListener('click',()=>{search.value=level.value='';filter();search.focus()});filter();
function revealTarget(id){const target=document.getElementById(id);if(!target)return false;if(target.hidden&&target.matches('#work-rows tr')){search.value=level.value='';filter()}return true}
function followHash(){const id=decodeURIComponent(location.hash.slice(1));if(revealTarget(id)){document.getElementById(id).scrollIntoView({block:'start'})}}
document.addEventListener('click',event=>{const a=event.target.closest('a.xref');if(a)revealTarget(a.hash.slice(1))});
window.addEventListener('hashchange',followHash); if(location.hash) followHash();
"""
content=f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{e(profile['name'])}の職務経歴とスキル：React・TypeScript、チームリーダー、生成AI・RAG"><title>{e(profile['name'])} | スキルシート</title><style>{CSS}</style></head>
<body><a class="skip" href="#content">本文へ</a><header><h1>{e(profile['name'])}</h1><p class="subtitle">{e(profile['title'])}</p><p class="summary">{linked(profile['summary'])}</p></header>
<main id="content">
<section class="section" id="leadership"><h2>{e(profile['leadership']['title'])}</h2><p class="section-intro">{e(profile['leadership']['intro'])}</p><ul class="plain-list">{"".join(map(lead,profile['leadership']['items']))}</ul></section>
<section class="section" id="ai"><h2>生成AI・RAGの実績</h2><ul class="plain-list ai-cases">{"".join(ai_item(x) for x in profile['ai'])}</ul></section>
<section class="section" id="autonomous"><h2>自走できる技術・担当できる範囲</h2><p class="section-intro">実装・レビュー・開発推進を担える領域を中心に、過去実務やレビュー・動作確認の範囲を明示。</p><ul class="plain-list">{"".join(map(aut,profile["autonomous"]))}</ul></section>
<section class="section" id="work"><h2>スキルシート</h2><div class="controls"><div><label for="search">技術を検索</label><input id="search" type="search" placeholder="React、RAG など"></div><div><label for="level">対応レベル</label><select id="level"><option value="">すべて</option>{lopts}</select></div><button id="reset" type="button">解除</button><span class="count" id="count" role="status" aria-live="polite">{len(primary_work)} 件</span></div><div class="table-wrap" role="region" tabindex="0" aria-label="仕事のスキル表"><table><thead><tr><th>スキル</th><th>対応レベル</th><th>実務内容</th></tr></thead><tbody id="work-rows">{"".join(map(tbl_row,primary_work))}</tbody></table></div><div class="other-skills"><h3>その他のスキル</h3><p>{other_html}</p></div></section>
<section class="section" id="career"><h2>職務経歴</h2><div class="job-list">{"".join(map(pj,sorted(career,key=lambda r:r["end"],reverse=True)))}</div></section>
<section class="section" id="personal"><h2>個人開発</h2><div class="personal-prose">{"".join(f"<p>{personal_text(x)}</p>" for x in profile["personal_summary"])}</div></section>
<section class="section"><h2>資格</h2><p><strong id="{next(x['anchor'] for x in personal if x['skill']=='Python3')}">{e(profile['qualification'])}</strong>　{e(profile['qualification_date'])}<br>{e(profile['qualification_reason'])}</p></section>
</main><footer><span class="note">{e(profile['name'])} | スキルシート</span></footer><script>{JS}</script></body></html>'''
dist=ROOT/'dist';dist.mkdir(exist_ok=True);(dist/'index.html').write_text(content,encoding='utf-8')
print(f'Built {dist / "index.html"}: {len(work)} work skills, {len(personal)} personal skills, {len(career)} career records')
