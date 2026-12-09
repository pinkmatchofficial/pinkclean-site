"""핑크홈클린 페이지 생성기: tpl.html + 지역 목록 → 메인, 업종 4개, 지역(시도·시군구·동·역) 페이지"""
import json,os,sys,hashlib,shutil,html
B=os.path.dirname(os.path.abspath(__file__))
repo,host=sys.argv[1],sys.argv[2]
noindex = host!='pinkclean.kr'
VERIFY = '<meta name="naver-site-verification" content="23076b0129a79a9f6ad6094be1f1082de9567770">\n' if host=='pinkclean.kr' else ''
tpl=open(f'{B}/tpl.html').read()
os.makedirs(f'{repo}/static',exist_ok=True)
for f in ['clean.css','clean.js']: shutil.copy(f'{B}/{f}',f'{repo}/static/{f}')
shutil.copy(f'{B}/rg.json',f'{repo}/static/rg.json')
h=lambda p: hashlib.sha1(open(p,'rb').read()).hexdigest()[:10]
CSSV,JSV=h(f'{repo}/static/clean.css'),h(f'{repo}/static/clean.js')
rows=json.load(open(f'{B}/regions.json'))
CATS={'ipju':('입주청소','입주청소,<br>새 집 그대로<br>깨끗하게','이삿짐 들이기 전,<br>입주청소는 핑크홈클린','공사 분진, 창틀, 샷시 레일, 수납장 안쪽까지'),
 'sinchuk':('신축 입주청소','신축 아파트<br>입주청소,<br>분진까지 싹','새 아파트 입주 전,<br>신축 입주청소는 핑크홈클린','공사 분진, 실리콘 자국, 스티커 자국까지'),
 'isa':('이사청소','이사청소,<br>나가는 집도<br>들어갈 집도','짐 빼고 난 빈 집,<br>이사청소는 핑크홈클린','원상복구 청소부터 들어갈 집 정리까지'),
 'geoju':('거주청소','거주청소,<br>사는 그대로<br>대청소','미뤄둔 대청소,<br>거주청소는 핑크홈클린','주방 기름때, 욕실 물때, 창틀 먼지까지')}
SVC={'ipju':'입주청소','sinchuk':'입주청소','isa':'이사청소','geoju':'거주청소'}
def page(path,v):
    import html as _h
    _a=_h.unescape(v.get('AREA1',''))
    v.setdefault('BADGE',(v['AREA1']+' 할인 적용 지역') if 0<len(_a)<=4 and _a!='우리 동네' else '할인 적용 지역')
    s=tpl
    for k,val in v.items(): s=s.replace('{{'+k+'}}',val)
    s=s.replace('{{VERIFY}}',VERIFY)
    s=s.replace('{{CSSV}}',CSSV).replace('{{JSV}}',JSV)
    assert '{{' not in s, path
    d=f'{repo}/{path}' if path else repo
    os.makedirs(d,exist_ok=True); open(f'{d}/index.html','w').write(s)
R='<meta name="robots" content="noindex">\n' if noindex else ''
def pc(**k): return json.dumps(k,ensure_ascii=False)
urls=[]
page('',dict(TITLE='입주청소 이사청소 거주청소 | 핑크홈클린',DESC='입주청소, 이사청소, 거주청소 전문 핑크홈클린. 창틀, 샷시 레일, 수납장 안쪽, 욕실 줄눈까지 직접 청소합니다. 평수와 일정에 맞춰 무료 견적.',
  ROBOTS=R,CANON=f'https://{host}/',HDR='입주 이사 거주청소',MCLS='',BIG='',AREA1='우리 동네',CAT='입주청소',H1='<span class="nw"><span class="h1c">입주청소</span>,</span><br><span class="nw">고객님 일정에 맞춰</span> <span class="nw">꼼꼼하게 청소해요.</span>',LEAD='창틀, 샷시 레일, 수납장 안쪽, 욕실 줄눈까지',AREA='',PC=pc(slug='',label='',short='')))
urls.append('')
for k,(t,big,h1,lead) in CATS.items():
    page(k,dict(TITLE=f'{t} | 핑크홈클린',DESC=f'{t} 전문 핑크홈클린. {lead} 직접 청소합니다. 평수와 일정에 맞춰 무료 견적.',ROBOTS=R,CANON=f'https://{host}/{k}/',HDR=t,MCLS=f' s-{k}',BIG='',AREA1='우리 동네',CAT=SVC[k],H1='<span class="nw">'+SVC[k]+',</span><br><span class="nw">고객님 일정에 맞춰</span> <span class="nw">꼼꼼하게 청소해요.</span>',LEAD=lead,AREA='',PC=pc(slug='',label='',short='',cat=k)))
    urls.append(k+'/')
for slug,label,sido,gu,gshort in rows:
    sub='/' in slug
    if sub or (label.endswith(('동','역','읍','면')) and label!=sido): short=label; area=f'{sido} {gu} {label}'.replace('  ',' ') if gu!=sido else f'{sido} {label}'
    else: short=gshort if label!=sido else sido; area=f'{sido} {gshort}' if label!=sido else sido
    if short.endswith('역'): area=f'{sido} {gu}' if gu!=sido else sido
    full=f'{gu} {label}' if (sub and gu and gu!=label) else short
    e=html.escape
    page(slug,dict(TITLE=e(f'{full} 입주청소 이사청소 | 핑크홈클린'),DESC=e(f'{full} 입주청소, 이사청소, 거주청소 핑크홈클린. 창틀, 샷시 레일, 수납장 안쪽까지 직접 청소합니다. 평수와 일정에 맞춰 무료 견적.'),
      ROBOTS=R,CANON=f'https://{host}/{slug}/',HDR=e(f'{short} 입주 이사청소'),MCLS=(' xlong' if len(short)>=9 else (' long' if len(short)>=7 else (' mid' if len(short)>=5 else ''))),BIG='',AREA1=e(short),CAT='입주청소',H1=e(short)+' <span class="nw"><span class="h1c">입주청소</span>,</span><br><span class="nw">고객님 일정에 맞춰</span> <span class="nw">꼼꼼하게 청소해요.</span>',
      LEAD='창틀, 샷시 레일, 수납장 안쪽, 욕실 줄눈까지',AREA=e(area),PC=pc(slug=slug,label=label,short=short)))
    urls.append(slug+'/')
if not noindex:
    open(f'{repo}/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://{host}/{u}</loc></url>' for u in urls)+'</urlset>')
    open(f'{repo}/robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: https://{host}/sitemap.xml\n')
else:
    open(f'{repo}/robots.txt','w').write('User-agent: *\nDisallow: /\n')
print(host,len(urls),'pages',CSSV,JSV)
