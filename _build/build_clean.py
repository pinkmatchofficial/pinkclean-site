"""핑크홈클린 페이지 생성기: tpl.html + 지역 목록 → 메인, 업종 4개, 지역(시도·시군구·동·역) 페이지"""
import json,os,sys,hashlib,shutil,html
B=os.path.dirname(os.path.abspath(__file__))
repo,host=sys.argv[1],sys.argv[2]
noindex = host!='pinkclean.kr'
VERIFY = '<meta name="naver-site-verification" content="23076b0129a79a9f6ad6094be1f1082de9567770">\n' if host=='pinkclean.kr' else ''
tpl=open(f'{B}/tpl.html').read()
os.makedirs(f'{repo}/static',exist_ok=True)
SVD=json.load(open(f'{B}/svc.json'))
shutil.copy(f'{B}/clean.css',f'{repo}/static/clean.css')
open(f'{repo}/static/clean.js','w').write(open(f'{B}/clean.js').read().replace('__SV__',json.dumps(SVD,ensure_ascii=False)))
shutil.copy(f'{B}/rg.json',f'{repo}/static/rg.json')
h=lambda p: hashlib.sha1(open(p,'rb').read()).hexdigest()[:10]
CSSV,JSV=h(f'{repo}/static/clean.css'),h(f'{repo}/static/clean.js')
rows=json.load(open(f'{B}/regions.json'))
CATS={'ipju':('입주청소','입주청소,<br>새 집 그대로<br>깨끗하게','이삿짐 들이기 전,<br>입주청소는 핑크홈클린','공사 분진, 창틀, 샷시 레일, 수납장 안쪽까지'),
 'sinchuk':('신축 입주청소','신축 아파트<br>입주청소,<br>분진까지 싹','새 아파트 입주 전,<br>신축 입주청소는 핑크홈클린','공사 분진, 실리콘 자국, 스티커 자국까지'),
 'isa':('이사청소','이사청소,<br>나가는 집도<br>들어갈 집도','짐 빼고 난 빈 집,<br>이사청소는 핑크홈클린','원상복구 청소부터 들어갈 집 정리까지'),
 'geoju':('거주청소','거주청소,<br>사는 그대로<br>대청소','미뤄둔 대청소,<br>거주청소는 핑크홈클린','주방 기름때, 욕실 물때, 창틀 먼지까지')}
SVC={'ipju':'입주청소','sinchuk':'입주청소','isa':'이사청소','geoju':'거주청소'}
NEW={'junggong':('준공청소','공사 분진, 페인트, 실리콘 자국, 창틀 레일까지'),'office':('사무실청소','이전 전후 사무실, 학원, 병원 바닥과 창틀까지'),
 'shop':('상가청소','오픈 전, 폐업 후, 인테리어 공사 뒤 매장까지'),'factory':('공장청소','작업장 바닥 기름때, 창고 먼지, 사무동까지'),
 'jul':('줄눈시공','욕실, 현관, 베란다 바닥과 벽 타일 줄눈까지'),'saejib':('새집증후군','열풍기로 새집 냄새와 유해물질을 빼내요'),
 'tansung':('탄성코트','베란다, 다용도실 벽 결로와 곰팡이를 막는 코팅까지'),'aircon':('에어컨청소','벽걸이, 스탠드, 천장형까지 분해해서 속까지'),
 'trash':('쓰레기집청소','쌓인 짐과 쓰레기 반출, 분리 배출, 마무리 청소까지'),'yupum':('유품정리','유품 분류, 정리, 폐기물 처리, 마무리 청소까지'),
'night':('야간청소','영업 끝난 뒤, 사람 없는 시간에 맞춰 진행해요'),'sameday':('당일청소','급한 일정도 가능한 날짜부터 먼저 확인해요')}
for k,(t,lead) in NEW.items():
    CATS[k]=(t,'','',lead); SVC[k]=t

import re as _re
_esc=lambda s: html.escape(s,quote=False)
def svc_static(s,k,label,lead):
    v=SVD.get(k)
    if not v: return s
    if v.get('chk'): s=s.replace('<h2 id="chkT">손이 잘 안 가는 곳부터 챙겨요</h2>','<h2 id="chkT">'+_esc(v['chk'])+'</h2>')
    if v.get('spot'):
        s=_re.sub(r'<ul class="spot">.*?</ul>','<ul class="spot">'+''.join('<li>'+_esc(t)+'</li>' for t in v['spot'])+'</ul>',s,count=1,flags=_re.S)
        s=s.replace('<div class="sphoto" aria-hidden="true">','<div class="sphoto" aria-hidden="true" hidden>')
        s=_re.sub(r'<p class="hint">집마다 상태가 달라서[^<]*</p>','<p class="hint">현장마다 상태가 달라서, 신경 쓰이는 곳을 말씀해주시면 더 꼼꼼히 봐드려요.</p>',s,count=1)
        if k not in ('junggong','jul','saejib'):
            s=s.replace('<p class="center reel-k">','<p class="center reel-k" hidden>').replace('<div class="reel" ','<div class="reel" hidden ')
    m=_re.search(r'<div class="why">(.*?)\n    </div>',s,_re.S)
    if m:
        divs=_re.findall(r'<div><i aria-hidden="true">.*?</span></div>',m.group(1),_re.S)
        def setd(d,b_,sp):
            d=_re.sub(r'<b>[^<]*</b>','<b>'+_esc(b_)+'</b>',d,count=1) if b_ is not None else d
            return _re.sub(r'<span>[^<]*</span></div>$','<span>'+_esc(sp)+'</span></div>',d)
        nd=list(divs)
        if v.get('why'): nd[1]=setd(nd[1],v['why'][0],v['why'][1])
        if v.get('team'): nd[2]=setd(nd[2],v['team'][0],v['team'][1])
        if v.get('price'): nd[0]=setd(nd[0],None,'현장 상태를 듣고 금액부터 알려드려요. 듣고 결정하셔도 됩니다.')
        inner=m.group(1)
        for a,c in zip(divs,nd): inner=inner.replace(a,c,1)
        s=s[:m.start(1)]+inner+s[m.end(1):]
    if v.get('price'):
        s=_re.sub(r'(<div class="howp">).*?(\n    </div>\n  </section>)',lambda m_: m_.group(1)+''.join('\n      <div><em>'+p[0]+'</em><p><b>'+_esc(p[1])+'</b>'+_esc(p[2])+'</p></div>' for p in v['price'])+m_.group(2),s,count=1,flags=_re.S)
        s=s.replace('<span class="tag">평수 듣고 <strong>즉시</strong></span>','<span class="tag">듣고 나서 <strong>바로</strong></span>')
    if v.get('size'):
        s=_re.sub(r'<span class="hint" id="pyLabel">평수 ','<span class="hint" id="pyLabel">'+_esc(v['size'][0])+' ',s,count=1)
        s=_re.sub(r'(<div class="chips" id="pyChips"[^>]*>).*?(</div>)',lambda m_: m_.group(1)+''.join('<button type="button" class="chip" aria-pressed="false">'+_esc(t)+'</button>' for t in v['size'][1])+m_.group(2),s,count=1,flags=_re.S)
    if v.get('faq'):
        m=_re.search(r'(<section class="sec faq"[^>]*>\s*<h2[^>]*>[^<]*</h2>\s*<div>)(.*?)(\n    </div>\n  </section>)',s,_re.S)
        if m:
            items=_re.findall(r'<details>.*?</details>',m.group(2),_re.S)
            keep=[d for d in items if _re.search('바로 예약|광고 문자',d)]
            add=['<details><summary>'+_esc(q)+'</summary><p>'+_esc(a)+'</p></details>' for q,a in v['faq']]
            new=(add+keep) if v.get('spot') else (add+items)
            s=s[:m.start(2)]+''.join('\n      '+d for d in new)+s[m.end(2):]
    if v.get('spot'):
        hit=('<a href="#form" data-svc="'+label+'" class="hit"><i><svg viewBox="0 0 24 24"><path d="M12 3l1.8 4.6L18.5 9l-4.7 1.6L12 15l-1.8-4.4L5.5 9l4.7-1.4z"/><path d="M18 15l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8z"/></svg></i>'
             '<span><b>'+label+'</b><span class="nw">'+_esc(lead)+'</span></span></a>')
        s=s.replace('<div class="svc">','<div class="svc">\n      '+hit,1)
        s=_re.sub(r'<a href="#form" data-svc="'+_re.escape(label)+r'"><b>[^<]*</b><span>[^<]*</span></a>','',s,count=1)
    # 업종에 안 맞는 공통 문구 정리
    if v.get('badge'):
        s=s.replace('<span class="w">친환경 세제 사용</span>','<span class="w">'+_esc(v['badge'])+'</span>',1)
        s=s.replace('<span class="b1">친환경 세제</span><span class="b2">전문 장비</span>','<span class="b1">'+_esc(v['badge'])+'</span><span class="b2">무료 견적</span>',1)
    m=_re.search(r'<div class="why">(.*?)\n    </div>',s,_re.S)
    if m:
        divs=_re.findall(r'<div><i aria-hidden="true">.*?</span></div>',m.group(1),_re.S)
        def setd2(d,p):
            d=_re.sub(r'<b>[^<]*</b>','<b>'+_esc(p[0])+'</b>',d,count=1)
            return _re.sub(r'<span>[^<]*</span></div>$','<span>'+_esc(p[1])+'</span></div>',d)
        nd=list(divs)
        if v.get('gear'): nd[3]=setd2(nd[3],v['gear'])
        if v.get('spot'):
            nd[4]=setd2(nd[4],['작업 전 상태 확인','시작 전에 현장 상태를 함께 확인하고, 끝나면 같이 둘러봐요.'])
            nd[5]=setd2(nd[5],v.get('redo') or ['미흡하면 다시','검수 때 아쉬운 곳이 보이면 그 자리에서 다시 작업해요.'])
        inner=m.group(1)
        for a,c in zip(divs,nd): inner=inner.replace(a,c,1)
        s=s[:m.start(1)]+inner+s[m.end(1):]
    if v.get('spot'):
        s=s.replace('<tr><td>청소 범위</td>','<tr><td>작업 범위</td>',1)
        s=s.replace('<span class="hint" id="svcLabel">청소 종류 ','<span class="hint" id="svcLabel">서비스 종류 ',1)
        s=s.replace('<label><span>희망 청소일 ','<label><span>희망 날짜 ',1)
    if v.get('step3'):
        s=s.replace('<b>청소 진행</b><span class="tag">날짜는','<b>'+_esc(v['step3'])+'</b><span class="tag">날짜는',1)
    # 접수 폼 기본 선택
    s=s.replace('<button type="button" class="chip" aria-pressed="true">입주청소</button>','<button type="button" class="chip" aria-pressed="false">입주청소</button>',1)
    s=s.replace('<button type="button" class="chip" aria-pressed="false">'+label+'</button>','<button type="button" class="chip" aria-pressed="true">'+label+'</button>',1)
    return s
BIZK=('junggong','office','shop','factory','night')
def page(path,v):
    import html as _h
    _a=_h.unescape(v.get('AREA1',''))
    v.setdefault('BADGE',(v['AREA1']+' 할인 적용 지역') if 0<len(_a)<=4 and _a!='우리 동네' else '할인 적용 지역')
    s=tpl
    for k,val in v.items():
        if not k.startswith('_'): s=s.replace('{{'+k+'}}',val)
    s=s.replace('{{VERIFY}}',VERIFY)
    s=s.replace('{{CSSV}}',CSSV).replace('{{JSV}}',JSV)
    s=s.replace('{{HKIND}}','청소' if v.get('_K') in BIZK or v.get('_HK')=='청소' else '홈클린')
    if v.get('_K'): s=svc_static(s,v['_K'],v['_L'],v['_LEAD'])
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
    _x=dict(_K=k,_L=t,_LEAD=lead) if k in NEW else {}
    if k in BIZK: _x['_HK']='청소'
    _d=f'{t} 핑크홈클린. {lead} 현장에 맞춰 직접 방문합니다. 상담과 견적은 무료입니다.' if k in NEW else f'{t} 전문 핑크홈클린. {lead} 직접 청소합니다. 평수와 일정에 맞춰 무료 견적.'
    page(k,dict(**_x,TITLE=f'{t} | 핑크홈클린',DESC=_d,ROBOTS=R,CANON=f'https://{host}/{k}/',HDR=t,MCLS=f' s-{k}',BIG='',AREA1='우리 동네',CAT=SVC[k],H1='<span class="nw">'+SVC[k]+',</span><br><span class="nw">고객님 일정에 맞춰</span> <span class="nw">꼼꼼하게 '+('진행해요' if k in NEW else '청소해요')+'.</span>',LEAD=lead,AREA='',PC=pc(slug='',label='',short='',cat=k)))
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
# 업종 전용 페이지: /{업종}/{시도 · 시군구}/ (본문을 처음부터 업종 내용으로)
for k,(t,lead) in NEW.items():
    if k in ('night','sameday'): continue
    for slug,label,sido,gu,gshort in rows:
        if '/' in slug: continue
        short=gshort if label!=sido else sido
        area=f'{sido} {gshort}' if label!=sido else sido
        e=html.escape
        page(f'{k}/{slug}',dict(_K=k,_L=t,_LEAD=lead,TITLE=e(f'{short} {t} | 핑크홈클린'),DESC=e(f'{short} {t} 핑크홈클린. {lead} 현장에 맞춰 직접 방문합니다. 상담과 견적은 무료입니다.'),
          ROBOTS=R,CANON=f'https://{host}/{k}/{slug}/',HDR=e(f'{short} {t}'),MCLS=f' s-{k}'+(' xlong' if len(short)>=9 else (' long' if len(short)>=7 else (' mid' if len(short)>=5 else ''))),BIG='',AREA1=e(short),CAT=t,
          H1=e(short)+f' <span class="nw"><span class="h1c">{t}</span>,</span><br><span class="nw">고객님 일정에 맞춰</span> <span class="nw">꼼꼼하게 진행해요.</span>',
          LEAD=e(lead),AREA=e(area),PC=pc(slug=slug,label=label,short=short,cat=k)))
        urls.append(f'{k}/{slug}/')
if not noindex:
    open(f'{repo}/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://{host}/{u}</loc></url>' for u in urls)+'</urlset>')
    open(f'{repo}/robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: https://{host}/sitemap.xml\n')
else:
    open(f'{repo}/robots.txt','w').write('User-agent: *\nDisallow: /\n')
print(host,len(urls),'pages',CSSV,JSV)
