from pathlib import Path
import html, yaml, re
ROOT=Path(__file__).resolve().parent.parent
def read(name):
    return yaml.safe_load((ROOT/'data'/f'{name}.yaml').read_text(encoding='utf-8'))
def e(v): return html.escape(str(v or ''),quote=True)
def lines(v): return e(v).replace('\n','<br>')
profile=read('profile'); work=read('work'); personal=read('personal'); career=read('career')
assert isinstance(profile,dict) and all(isinstance(x,list) for x in [work,personal,career])
assert all(x.get('skill') and x.get('level') for x in work)
assert all(x.get('skill') for x in personal)
assert all(x.get('project') and re.fullmatch(r'\d{4}-\d{2}',x['start']) for x in career)
assert len({x['skill'] for x in work})==len(work),'duplicate work skill'
def metric(m):
 return f'<div class="metric"><strong>{e(m["value"])}</strong><span>{e(m["label"])}</span></div>'
def lead(x):
 return f'<article class="lead-card"><h3>{e(x["title"])}</h3><p>{e(x["description"])}</p></article>'
def aut(x):
 return f'<article class="skill-card"><span class="badge">{e(x["label"])}</span><h3>{e(x["title"])}</h3><p>{e(x["body"])}</p><small>{e(x["tech"])}</small></article>'
def tbl_row(item):
 level=item['level'];class_='strong' if level in ('コードレビュー可能','自走・実装可能') else 'review' if level=='レビュー・確認' else 'neutral'
 return f'<tr data-kind="{e(level)}" data-category="{e(item["category"])}"><th scope="row">{e(item["skill"])}</th><td><span class="tag">{e(item["category"])}</span></td><td>{e(item["period"])}</td><td><span class="badge {class_}">{e(level)}</span></td><td>{lines(item["experience"])}'+(f'<details class="approach"><summary>実装時の意識</summary><p>{lines(item["approach"])}</p></details>' if item['approach'] else '')+'</td></tr>'
def pers(item):
 return f'<tr><th scope="row">{e(item["skill"])}</th><td><span class="tag">{e(item["category"])}</span></td><td>{e(item["project"])}</td><td>{"学習・試作" if item["learning"] else "個人開発"}</td><td>{lines(item["experience"])}</td></tr>'
def details_text(s):
 parts=[]
 for p in s.split('\n\n'):
  p=p.strip()
  if not p:continue
  if p.startswith('### '):parts.append(f'<h4>{e(p[4:])}</h4>')
  elif p.startswith('## '):parts.append(f'<h4>{e(p[3:])}</h4>')
  elif p.startswith('- '):parts.append('<ul>'+''.join(f'<li>{e(x[2:] if x.startswith("- ") else x)}</li>' for x in p.splitlines())+'</ul>')
  else:parts.append(f'<p>{lines(p)}</p>')
 return ''.join(parts)
def pj(item):
 flags=[]
 if item.get('review') is True:flags.append('コードレビュー')
 if item.get('from_initial') is True:flags.append('初期参画')
 extra=''.join(f'<span class="tag">{e(f)}</span>' for f in flags)
 d=f'<details><summary>担当内容の詳細</summary>{details_text(item["details"])}</details>' if item.get('details') else ''
 return f'<article class="job"><div class="job-meta">{e(item["start"])} – {e(item["end"])}<div>{extra}</div></div><div><h3>{e(item["project"])}</h3><p>{lines(item["role"])}</p><p class="muted">{lines(item["notes"])}</p><div class="tech">{e(item["technologies"])}</div>{d}</div></article>'
levels=['コードレビュー可能','自走・実装可能','実務経験あり','レビュー・確認','補助的に使用']
work=sorted(work,key=lambda x:(levels.index(x['level']) if x['level'] in levels else 99,x['category'],x['skill'].casefold()))
options=''.join(f'<option>{e(c)}</option>' for c in sorted({x['category'] for x in work}))
lopts=''.join(f'<option>{e(l)}</option>' for l in levels)
CSS="""
:root{--ink:#18232c;--muted:#5b6872;--rule:#dce4e9;--bg:#f6f8fa;--accent:#08786f;--pale:#e5f3ee;--navy:#153147;font-family:system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans JP','Yu Gothic',Meiryo,sans-serif;color:var(--ink);background:var(--bg);line-height:1.7}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0}a{color:var(--accent);text-underline-offset:3px}header,main,footer{max-width:1120px;margin:auto;padding-inline:24px}header{padding-top:42px;padding-bottom:28px}.eyebrow{font-size:.78rem;font-weight:700;letter-spacing:.12em;color:var(--accent);text-transform:uppercase}.intro{display:flex;justify-content:space-between;align-items:end;gap:20px}h1{font-size:clamp(2rem,5vw,3.4rem);letter-spacing:-.035em;margin:.15em 0 .1em;line-height:1.22}h2{font-size:clamp(1.45rem,2.4vw,1.9rem);letter-spacing:-.025em;margin:0 0 .7rem}h3{font-size:1.12rem;line-height:1.5;margin:.25em 0 .65em}h4{margin:1em 0 .3em}.subtitle{font-weight:700;color:var(--navy);font-size:1.12rem;margin:.35rem 0 1rem}.summary{max-width:790px;font-size:1.05rem;line-height:1.9;margin-bottom:24px}.updated{white-space:nowrap;color:var(--muted);font-size:.8rem}.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.metric{padding:17px;background:white;border:1px solid var(--rule);border-top:3px solid var(--accent);border-radius:8px}.metric strong{display:block;color:var(--navy);font-size:1.65rem;line-height:1.25}.metric span{display:block;font-size:.82rem;color:var(--muted);margin-top:8px}.nav{display:flex;gap:12px 22px;flex-wrap:wrap;margin-top:22px;font-size:.91rem}.nav a{text-decoration:none;font-weight:650}.section{border-top:1px solid var(--rule);padding:34px 0}.section-label{font-size:.78rem;color:var(--accent);font-weight:700;letter-spacing:.1em}.section-intro{color:var(--muted);max-width:850px;margin:.25rem 0 1.25rem}.lead-grid,.skill-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.lead-card,.skill-card{background:white;border:1px solid var(--rule);border-radius:10px;padding:20px}.lead-card p,.skill-card p{margin:.4em 0}.skill-card small{color:var(--muted);display:block;line-height:1.65;margin-top:11px}.badge{display:inline-block;border-radius:5px;padding:3px 8px;background:var(--pale);color:#0b655d;font-size:.76rem;font-weight:700;line-height:1.5;white-space:normal}.badge.review{background:#fff2df;color:#815512}.badge.neutral{background:#edf0f3;color:#586670}.tag{display:inline-block;background:#eef2f4;color:#465560;border-radius:4px;padding:2px 6px;font-size:.76rem;line-height:1.5}.table-wrap{overflow:auto;border:1px solid var(--rule);border-radius:9px;background:white;max-width:100%}table{border-collapse:collapse;table-layout:auto;width:100%;min-width:870px;font-size:.88rem;line-height:1.6}thead{background:var(--navy);color:white}th,td{padding:12px 11px;text-align:left;vertical-align:top;border-bottom:1px solid var(--rule)}tbody th{color:var(--navy);min-width:166px;max-width:220px;overflow-wrap:anywhere}tbody td{min-width:100px}tbody td:last-child{min-width:270px;max-width:480px}tbody tr:nth-child(even){background:#fafcfd}tbody tr[hidden]{display:none}.controls{display:flex;gap:12px;flex-wrap:wrap;align-items:end;margin:12px 0}.controls label{display:block;font-size:.8rem;font-weight:700;color:var(--muted)}input,select,button{font:inherit;border:1px solid #bcc9d0;border-radius:6px;padding:8px 10px;background:white;color:var(--ink);max-width:100%}input{width:250px}button{cursor:pointer;font-weight:650}.count{color:var(--muted);font-size:.85rem;margin-left:auto}details{margin-top:12px}summary{color:var(--accent);font-weight:650;cursor:pointer}details p{margin:.5em 0}.approach{font-size:.8rem}.approach p{color:var(--muted)}.job-list{display:grid;gap:12px}.job{display:grid;grid-template-columns:190px minmax(0,1fr);background:white;border:1px solid var(--rule);border-radius:10px;padding:18px 20px;gap:18px}.job-meta{color:var(--muted);font-size:.9rem;font-weight:650}.job-meta div{margin-top:8px;display:flex;gap:5px;flex-wrap:wrap}.job h3{margin:0 0 .3rem}.job p{margin:.35em 0}.muted{color:var(--muted);font-size:.9rem}.tech{font-size:.85rem;color:var(--accent);font-weight:650;margin-top:.5rem}.job details{border-top:1px solid var(--rule);padding-top:10px}.job details p,.job details li{font-size:.9rem}.ai-list{background:white;border:1px solid var(--rule);border-radius:10px;padding:18px 24px 18px 42px}.ai-list li{margin:6px 0}.note{font-size:.83rem;color:var(--muted);line-height:1.8}footer{border-top:1px solid var(--rule);padding-block:22px 45px}.skip{position:absolute;top:-100px;left:10px;background:white;padding:12px;z-index:5}.skip:focus{top:10px}
@media(max-width:720px){header,main,footer{padding-inline:16px}header{padding-top:24px}.intro{display:block}.updated{margin-top:8px}.metrics{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.metric{padding:12px}.metric strong{font-size:1.35rem}.lead-grid,.skill-grid{grid-template-columns:1fr}.section{padding:25px 0}.job{grid-template-columns:1fr;gap:8px;padding:14px}.controls{gap:9px}.controls>div{min-width:0;flex:1 1 145px}.controls input,.controls select{width:100%}.count{margin:0}.table-wrap{max-width:100%}}
@media print{:root{background:white;font-size:10pt}header,main,footer{max-width:none;padding-inline:0}header{padding-top:0}.nav,.controls,.skip{display:none}.section{padding:15px 0}.metrics,.lead-grid,.skill-grid,.job{break-inside:avoid}.table-wrap{overflow:visible;border:0}table{min-width:0;font-size:7.7pt}th,td{padding:6px}tbody th,tbody td,tbody td:last-child{min-width:0;max-width:none}.job{grid-template-columns:145px 1fr}.metric,.lead-card,.skill-card,.job{border:1px solid #ccc}a{color:inherit}.badge{white-space:normal}}
"""
JS="""
const rows=[...document.querySelectorAll('#work-rows tr')], search=document.getElementById('search'), category=document.getElementById('category'), level=document.getElementById('level'), count=document.getElementById('count');
function filter(){const q=search.value.trim().toLocaleLowerCase();let n=0;for(const row of rows){const match=(!q||row.textContent.toLocaleLowerCase().includes(q))&&(!category.value||row.dataset.category===category.value)&&(!level.value||row.dataset.kind===level.value);row.hidden=!match;if(match)n++}count.textContent=n+' / '+rows.length+' 件'}
for(const el of [search,category,level]){el.addEventListener('input',filter);el.addEventListener('change',filter)}
document.getElementById('reset').addEventListener('click',()=>{search.value=category.value=level.value='';filter();search.focus()});filter();
"""
content=f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{e(profile['name'])}の職務経歴とスキル：React・TypeScript、チームリーダー、生成AI・RAG"><title>{e(profile['name'])} | スキルシート</title><style>{CSS}</style></head>
<body><a class="skip" href="#content">本文へ</a><header><div class="eyebrow">ENGINEER PROFILE</div><div class="intro"><div><h1>{e(profile['name'])}</h1><p class="subtitle">{e(profile['title'])}</p></div><div class="updated">更新日 {e(profile['updated'])}</div></div><p class="summary">{e(profile['summary'])}</p><div class="metrics">{"".join(map(metric,profile["metrics"]))}</div><nav class="nav" aria-label="ページ内メニュー"><a href="#leadership">マネジメント</a><a href="#autonomous">自走できる技術</a><a href="#work">仕事のスキル一覧</a><a href="#career">職務経歴</a><a href="#ai">生成AI・RAG</a><a href="#personal">個人開発</a></nav></header>
<main id="content">
<section class="section" id="leadership"><span class="section-label">01 MANAGEMENT</span><h2>{e(profile['leadership']['title'])}</h2><p class="section-intro">{e(profile['leadership']['intro'])}</p><div class="lead-grid">{"".join(map(lead,profile['leadership']['items']))}</div></section>
<section class="section" id="autonomous"><span class="section-label">02 CORE SKILLS</span><h2>自走できる技術・担当できる範囲</h2><p class="section-intro">実装・レビュー・開発推進を担える領域を中心に、過去実務やレビュー・動作確認の範囲は明示しています。</p><div class="skill-grid">{"".join(map(aut,profile["autonomous"]))}</div></section>
<section class="section" id="work"><span class="section-label">03 WORK SKILL MATRIX</span><h2>スキルシート（仕事）</h2><div class="controls"><div><label for="search">技術を検索</label><input id="search" type="search" placeholder="React、RAG など"></div><div><label for="category">領域</label><select id="category"><option value="">すべて</option>{options}</select></div><div><label for="level">対応レベル</label><select id="level"><option value="">すべて</option>{lopts}</select></div><button id="reset" type="button">解除</button><span class="count" id="count" role="status" aria-live="polite">{len(work)} 件</span></div><div class="table-wrap" role="region" tabindex="0" aria-label="仕事のスキル表"><table><thead><tr><th>スキル</th><th>領域</th><th>経験期間</th><th>対応レベル</th><th>実務内容</th></tr></thead><tbody id="work-rows">{"".join(map(tbl_row,work))}</tbody></table></div></section>
<section class="section" id="career"><span class="section-label">04 CAREER</span><h2>職務経歴</h2><p class="section-intro">新しい順。実績の確認期間に基づいており、並行活動は別記しています。</p><div class="job-list">{"".join(map(pj,sorted(career,key=lambda r:r["end"],reverse=True)))}</div><p class="note">{e(profile['note'])}</p></section>
<section class="section" id="ai"><span class="section-label">05 AI & AUTOMATION</span><h2>生成AI・RAGの実績</h2><ul class="ai-list">{"".join(f"<li>{e(x)}</li>" for x in profile['ai'])}</ul></section>
<section class="section" id="personal"><span class="section-label">06 PERSONAL DEVELOPMENT</span><h2>スキルシート（個人開発）</h2><p class="section-intro">実務とは区別した個人開発・試作・学習の領域です。</p><div class="table-wrap" role="region" tabindex="0" aria-label="個人開発のスキル表"><table><thead><tr><th>技術</th><th>領域</th><th>開発例</th><th>経験の範囲</th><th>内容</th></tr></thead><tbody>{"".join(map(pers,personal))}</tbody></table></div></section>
<section class="section"><h2>資格</h2><p>{e(profile['qualification'])}</p></section>
</main><footer><span class="note">杉本 光一 | スキルシート　更新日 {e(profile['updated'])}</span></footer><script>{JS}</script></body></html>'''
dist=ROOT/'dist';dist.mkdir(exist_ok=True);(dist/'index.html').write_text(content,encoding='utf-8')
print(f'Built {dist / "index.html"}: {len(work)} work skills, {len(personal)} personal skills, {len(career)} career records')
