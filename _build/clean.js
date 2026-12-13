/* 핑크홈클린 공통 스크립트. 페이지별 값은 window.PC (build_clean.py가 넣음) */
(function () {
  var PC = window.PC || {};
  var $ = function (id) { return document.getElementById(id); };
  var Q = new URLSearchParams(location.search);
  var QTXT = ((Q.get('n_query') || '') + ' ' + (Q.get('n_keyword') || Q.get('utm_term') || '')).replace(/\s+/g, '');

  // 1) 검색어 지역과 페이지 지역이 다르면(확장검색) 검색어 지역 페이지로 옮김
  (function fixRegion() {
    if (Q.get('pm_rd') || PC.fixed) return;
    var q = (Q.get('n_query') || Q.get('utm_term') || '').replace(/\s+/g, '');
    var kw0 = (Q.get('n_keyword') || '').replace(/\s+/g, '');
    if ((!q || q.length < 3) && kw0.length < 3) return;
    var slug = PC.slug || '';
    var isSub = slug.indexOf('/') > 0;
    if (isSub && PC.label && (q.indexOf(PC.label) >= 0 || kw0.indexOf(PC.label) >= 0)) return;
    fetch('/static/rg.json').then(function (r) { return r.json(); }).then(function (RG) {
      var clean = function (t) { return t.replace(/입주청소|이사청소|거주청소|신축아파트|신축|입주|이사|거주|대청소|사이청소|청소업체|청소|업체|비용|가격|견적|추천|후기|아파트|원룸|오피스텔|빌라|줄눈|탄성코트|새집증후군|평당|전문|근처|잘하는곳|잘하는|저렴한/g, '|'); };
      var gHits = function (text) {
        var gk = Object.keys(RG.g).filter(function (k) { return k.length >= 2 && text.indexOf(k) >= 0; }).sort(function (a, b) { return b.length - a.length; });
        var g = gk.length ? RG.g[gk[0]] : [];
        if (g.length > 1) { var all = []; gk.forEach(function (k) { all = all.concat(RG.g[k]); }); var nw = all.filter(function (v, i, a) { return a.indexOf(v) !== i; }); if (nw.length) g = [nw[0]]; }
        return g;
      };
      var base = slug.split('/')[0];
      var sidoKey = base.split('-')[0];
      var findDong = function (text) {
        var g = gHits(text);
        var keys = Object.keys(RG.d).filter(function (k) { return k.length >= 2 && text.indexOf(k) >= 0 && !RG.g[k]; }).sort(function (a, b) { return b.length - a.length; });
        for (var i = 0; i < keys.length; i++) {
          var c = RG.d[keys[i]];
          if (g.length) c = c.filter(function (x) { return g.indexOf(x[1]) >= 0 || g.indexOf(x[0]) >= 0; });
          else if (base) { var h = c.filter(function (x) { return x[1] === base; }); c = h.length ? h : c.filter(function (x) { return (x[1] || x[0]).split('-')[0] === sidoKey; }); }
          if (c.length === 1) return c[0][0];
        }
        return '';
      };
      var target = findDong(clean(q));
      if (!target && kw0) target = findDong(clean(kw0));
      var gs = gHits(clean(q));
      if (!target && gs.length === 1) target = gs[0];
      if (target && target !== slug) {
        Q.set('pm_rd', '1');
        location.replace('/' + target + '/?' + Q.toString() + location.hash);
      }
    }).catch(function () {});
  })();

  // 2) 검색어에 맞춰 첫 화면 문구와 청소 종류 맞춤 (입주 · 신축 · 이사 · 거주 + 준공 · 사무실 · 상가 · 공장 · 줄눈 · 탄성코트 · 새집증후군 · 에어컨 · 특수청소)
  //    [키, 접수 종류, 검색어 규칙, 제목, 첫 화면 설명(없으면 기본)]
  var CATS = [
    ['yupum', '유품정리', /유품/, '유품정리', '유품 분류, 정리, 폐기물 처리, 마무리 청소까지'],
    ['trash', '쓰레기집청소', /쓰레기|저장강박|특수청소|고독사/, '쓰레기집청소', '쌓인 짐과 쓰레기 반출, 분리 배출, 마무리 청소까지'],
    ['jul', '줄눈시공', /줄눈/, '줄눈시공', '욕실, 현관, 베란다 바닥과 벽 타일 줄눈까지'],
    ['saejib', '새집증후군', /새집증후군|새집냄새|베이크아웃|피톤치드/, '새집증후군 시공', '열풍기로 새집 냄새와 유해물질을 빼내요'],
    ['tansung', '탄성코트', /탄성/, '탄성코트', '베란다, 다용도실 벽 결로와 곰팡이를 막는 코팅까지'],
    ['aircon', '에어컨청소', /에어컨/, '에어컨청소', '벽걸이, 스탠드, 천장형까지 분해해서 속까지'],
    ['factory', '공장청소', /공장|창고|물류센터/, '공장청소', '작업장 바닥 기름때, 창고 먼지, 사무동까지'],
    ['shop', '상가청소', /상가|매장|식당|카페|점포|음식점/, '상가청소', '오픈 전, 폐업 후, 인테리어 공사 뒤 매장까지'],
    ['office', '사무실청소', /사무실|오피스|학원|병원|어린이집|교회/, '사무실청소', '이전 전후 사무실, 학원, 병원 바닥과 창틀까지'],
    ['junggong', '준공청소', /준공|인테리어|리모델링|공사후|공사청소/, '준공청소', '공사 분진, 페인트, 실리콘 자국, 창틀 레일까지'],
    ['sinchuk', '입주청소', /신축/, '신축 입주청소'],
    ['ipju', '입주청소', /입주/, '입주청소'],
    ['isa', '이사청소', /이사|사이청소/, '이사청소'],
    ['geoju', '거주청소', /거주|대청소/, '거주청소'],
    ['night', '야간청소', /야간|새벽/, '야간청소', '영업 끝난 뒤, 사람 없는 시간에 맞춰 진행해요'],
    ['sameday', '당일청소', /당일|급청소|오늘청소|급한청소/, '당일청소', '급한 일정도 가능한 날짜부터 먼저 확인해요']
  ];
  var cat = null;
  if (PC.cat) { CATS.forEach(function (c) { if (c[0] === PC.cat) cat = c; }); }
  else if (QTXT) { for (var i = 0; i < CATS.length; i++) if (CATS[i][2].test(QTXT)) { cat = CATS[i]; break; } }
  function setSvc(v) { [].forEach.call(document.querySelectorAll('#svcChips .chip'), function (x) { x.setAttribute('aria-pressed', String(x.textContent === v)); }); }
  if (cat) {
    // 기본 3종(입주 · 이사 · 거주)에 없는 종류면 접수 폼에 그 종류 버튼을 맨 앞에 추가
    var sc = $('svcChips');
    if (sc && ![].some.call(sc.querySelectorAll('.chip'), function (x) { return x.textContent === cat[1]; })) {
      var nb = document.createElement('button'); nb.type = 'button'; nb.className = 'chip'; nb.textContent = cat[1];
      nb.setAttribute('aria-pressed', 'false'); sc.insertBefore(nb, sc.firstChild);
    }
    setSvc(cat[1]);
    var mc = $('mcard'); if (mc && !PC.cat) mc.classList.add('s-' + cat[0]);
    if (!PC.cat && $('hbCat')) $('hbCat').textContent = cat[1];
    if (!PC.cat) [].forEach.call(document.querySelectorAll('.h1c'), function (x) { x.textContent = cat[1]; });
    if ($('heroKind')) {  // 첫 화면 카드: '○○ 전문 / 프리미엄 / {서비스} 브랜드'
      $('heroKind').textContent = cat[1];
      if (mc) { mc.classList.remove('k5', 'k6'); if (cat[1].length >= 5) mc.classList.add(cat[1].length >= 6 ? 'k6' : 'k5'); }
    }
    if (cat[4]) { var lb = document.querySelector('.lead b'); if (lb) lb.textContent = cat[4]; }
    if (cat[4]) { var hd = document.querySelector('.hdr .small, header .small'); if (hd && !PC.cat) hd.textContent = (PC.short ? PC.short + ' ' : '') + cat[1]; }
  }

  // 3) 업종별 본문 맞춤 (신규 업종으로 들어오면 체크 목록 · 이유 · 진행 · 금액 안내 · 크기 항목 · 자주 묻는 질문을 그 업종 내용으로)
  var SV = __SV__;
  var PYL = '평수';
  (function () {
    var k = cat && cat[0], v = k && SV[k];
    if (!v) return;
    var q = function (s) { return document.querySelector(s); };
    if (v.chk && $('chkT')) $('chkT').textContent = v.chk;
    // 업종에 안 맞는 공통 문구 정리 (배지 · 장비 · 상태 확인 · 다시 작업 · 진행 단계 · 접수 항목 이름)
    if (v.badge) { var bw = q('.bd .w'); if (bw) bw.textContent = v.badge; var b1 = q('.badges .b1'), b2 = q('.badges .b2'); if (b1) b1.textContent = v.badge; }
    var wd0 = document.querySelectorAll('.why > div');
    var setw = function (d, p) { if (d && p) { d.querySelector('b').textContent = p[0]; d.querySelector('span').textContent = p[1]; } };
    if (v.gear) setw(wd0[3], v.gear);
    if (v.spot) {
      setw(wd0[4], ['작업 전 상태 확인', '시작 전에 현장 상태를 함께 확인하고, 끝나면 같이 둘러봐요.']);
      setw(wd0[5], v.redo || ['미흡하면 다시', '검수 때 아쉬운 곳이 보이면 그 자리에서 다시 작업해요.']);
      [].forEach.call(document.querySelectorAll('.vs td'), function (t) { if (t.textContent === '청소 범위') t.textContent = '작업 범위'; });
      var sl = $('svcLabel'); if (sl && sl.firstChild) sl.firstChild.nodeValue = '서비스 종류 ';
      var dl = $('fDate') && $('fDate').parentNode.querySelector('span'); if (dl && dl.firstChild) dl.firstChild.nodeValue = '희망 날짜 ';
    }
    if (v.step3) { var s3 = q('.fb-row li:nth-child(3) b'); if (s3) s3.textContent = v.step3; }

    if (v.spot && ['junggong', 'jul', 'saejib'].indexOf(k) < 0) [].forEach.call(document.querySelectorAll('.reel, .reel-k'), function (x) { x.hidden = true; });
    if (v.spot) {
      var ul = q('ul.spot'); if (ul) ul.innerHTML = v.spot.map(function (t) { return '<li>' + t + '</li>'; }).join('');
      var ph = q('.sphoto'); if (ph) ph.hidden = true;
      var hn = ul && ul.nextElementSibling; if (hn && hn.classList.contains('hint')) hn.textContent = '현장마다 상태가 달라서, 신경 쓰이는 곳을 말씀해주시면 더 꼼꼼히 봐드려요.';
    }
    var wd = document.querySelectorAll('.why > div');
    [[v.why, 1], [v.team, 2]].forEach(function (p) { var d = wd[p[1]]; if (p[0] && d) { d.querySelector('b').textContent = p[0][0]; d.querySelector('span').textContent = p[0][1]; } });
    if (v.price) {
      var hp = q('.howp'); if (hp) hp.innerHTML = v.price.map(function (p) { return '<div><em>' + p[0] + '</em><p><b>' + p[1] + '</b>' + p[2] + '</p></div>'; }).join('');
      var ft = q('.fb-row li:nth-child(2) .tag'); if (ft) ft.innerHTML = '듣고 나서 <strong>바로</strong>';
      var w0 = wd[0] && wd[0].querySelector('span'); if (w0) w0.textContent = '현장 상태를 듣고 금액부터 알려드려요. 듣고 결정하셔도 됩니다.';
    }
    if (v.size) {
      PYL = v.size[0];
      var pl = $('pyLabel'); if (pl) pl.textContent = v.size[0];
      var pc = $('pyChips'); if (pc) pc.innerHTML = v.size[1].map(function (t) { return '<button type="button" class="chip" aria-pressed="false">' + t + '</button>'; }).join('');
    }
    if (v.faq) {
      var fq = q('.faq > div');
      if (fq) {
        var keep = [].slice.call(fq.querySelectorAll('details')).filter(function (d) { return /바로 예약|광고 문자/.test(d.textContent); });
        var add = v.faq.map(function (f) { return '<details><summary>' + f[0] + '</summary><p>' + f[1] + '</p></details>'; }).join('');
        if (v.spot) { fq.innerHTML = add; keep.forEach(function (d) { fq.appendChild(d); }); }
        else fq.insertAdjacentHTML('afterbegin', add);
      }
    }
    // 서비스 영역: 들어온 업종을 맨 위 큰 카드로
    var s2 = q('.svc2 a[data-svc="' + cat[1] + '"]'), sv = q('.svc');
    if (s2 && sv && v.spot) {
      var a = document.createElement('a'); a.href = '#form'; a.dataset.svc = cat[1]; a.className = 'hit';
      a.innerHTML = '<i><svg viewBox="0 0 24 24"><path d="M12 3l1.8 4.6L18.5 9l-4.7 1.6L12 15l-1.8-4.4L5.5 9l4.7-1.4z"/><path d="M18 15l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8z"/></svg></i><span><b>' + cat[1] + '</b><span class="nw">' + (cat[4] || '') + '</span></span>';
      a.addEventListener('click', function () { setSvc(cat[1]); });
      sv.insertBefore(a, sv.firstChild); s2.remove();
    }
  })();

  // 0) 상담 시간(오전 8시~밤 12시, 한국 시간) 밖에는 전화 대신 접수 폼으로. 내일 오전에 먼저 연락한다고 안내
  var KH = (new Date().getUTCHours() + 9) % 24;
  var OFF = Q.get('pc_off') === '1' || (Q.get('pc_off') !== '0' && (KH < 8));
  if (OFF) {
    var tom = '오늘 오전';
    document.documentElement.classList.add('pc-off');
    [].forEach.call(document.querySelectorAll('a[href^="tel:"]'), function (a) {
      a.setAttribute('href', '#form'); a.removeAttribute('aria-label');
      var b = a.querySelector('.c2-t b'), sm = a.querySelector('.c2-t small');
      if (b) b.textContent = '상담 예약 남기기';
      if (sm) sm.textContent = tom + ' 9시에 먼저 연락드려요';
      var CAL = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/></svg>';
      var ico = a.querySelector('.c2-ic'); if (ico) ico.innerHTML = CAL;
      if (a.id === 'dockCall') { a.innerHTML = CAL.replace(/24/g, '18') + '상담 예약'; }
    });
    var cw = $('callWrap');
    if (cw) {
      var hint = cw.querySelector('.hint');
      if (hint) { hint.innerHTML = '지금은 상담 시간(오전 8시~밤 12시)이 아니에요.<br>남겨주시면 <b>' + tom + '에 가장 먼저</b> 연락드릴게요.'; hint.hidden = false; }
    }
    var dn = $('doneCard') && $('doneCard').querySelector('p');
    if (dn) dn.textContent = '상담 시간이 아니라 ' + tom + ' 9시 이후 가장 먼저 연락드릴게요. 견적만 받아보셔도 됩니다.';
  }

  // 3) 칩 · 폼
  function grp(id) { var el = $(id); if (!el) return; el.addEventListener('click', function (e) { var b = e.target.closest('.chip'); if (!b) return; [].forEach.call(el.children, function (x) { x.setAttribute('aria-pressed', String(x === b)); }); }); }
  function pick(id) { var b = document.querySelector('#' + id + ' .chip[aria-pressed="true"]'); return b ? b.textContent : ''; }
  grp('svcChips'); grp('pyChips');
  (function () { var mb = $('svcMore'), sc = $('svcChips'); if (!mb || !sc) return; mb.addEventListener('click', function () { sc.classList.add('open'); mb.hidden = true; });
    var cur = sc.querySelector('.chip[aria-pressed="true"]'); if (cur && [].indexOf.call(sc.children, cur) >= 3) sc.insertBefore(cur, sc.firstChild); })();
  [].forEach.call(document.querySelectorAll('.svc a,.svc2 a,.fit a'), function (a) { a.addEventListener('click', function () { setSvc(a.dataset.svc); }); });
  // 유입 출처: 핑크배관 랜딩과 같은 규칙 (네이버 광고 꼬리표가 있으면 '네이버 파워링크', 매체 번호는 ref에 남김). 마지막 유입 기준으로 30일 기억
  var src = (function () {
    var g = function (k) { return (Q.get(k) || '').slice(0, 100); };
    var ref = document.referrer && document.referrer.indexOf(location.hostname) < 0 ? document.referrer : '';
    var host = ''; try { host = ref ? new URL(ref).hostname : ''; } catch (e) {}
    var now = { kw: g('n_keyword') || g('utm_term') || g('keyword'), query: g('n_query'),
      campaign: [g('n_campaign') || g('utm_campaign'), g('n_ad_group')].filter(Boolean).join(' / '),
      cid: g('pm_cid') || g('utm_id'), gid: g('n_ad_group') || g('pm_gid'), media: '',
      ref: (g('n_media') ? 'n_media=' + g('n_media') + ' ' : '') + ref.slice(0, 180),
      device: /Mobi|Android|iPhone/i.test(navigator.userAgent) ? '모바일' : 'PC' };
    if (g('n_media') || g('n_keyword') || g('n_query')) now.media = g('n_campaign_type') === '2' ? '네이버 쇼핑검색' : '네이버 파워링크';
    else if (g('gclid') || g('gad_source')) now.media = '구글 광고';
    else if (g('utm_source')) now.media = g('utm_source') + (g('utm_medium') ? ' / ' + g('utm_medium') : '');
    else if (/naver\./.test(host)) now.media = '네이버 검색(자연)';
    else if (/google\./.test(host)) now.media = '구글 검색(자연)';
    else if (/daum\.|kakao\./.test(host)) now.media = '다음·카카오';
    else if (host) now.media = host;
    var saved = null; try { saved = JSON.parse(localStorage.getItem('pc_src') || 'null'); } catch (e) {}
    if (saved && Date.now() - (saved.t || 0) > 30 * 864e5) saved = null;
    var out = now.media ? now : (saved || now);
    if (!out.media) out.media = '직접 방문';
    out.device = now.device;
    try { localStorage.setItem('pc_src', JSON.stringify(Object.assign({}, out, { t: now.media ? Date.now() : (saved ? saved.t : Date.now()) }))); } catch (e) {}
    var r = {}; for (var k in out) if (k !== 't') r[k] = out[k]; return r;
  })();
  function err(t) { var e = $('formErr'); e.textContent = t; e.hidden = !t; }
  function fmt(p) { return p.length === 11 ? p.slice(0, 3) + '-' + p.slice(3, 7) + '-' + p.slice(7) : p.slice(0, 3) + '-' + p.slice(3, 6) + '-' + p.slice(6); }
  var busy = false;
  var form = $('leadForm');
  if (form) form.addEventListener('submit', function (e) {
    e.preventDefault(); if (busy) return;
    var p = $('fPhone').value.replace(/\D/g, '');
    var area = $('fArea').value.trim().split(/\s+/).filter(Boolean);
    if (area.length < 2) { err('청소 지역을 시, 구까지 적어주세요'); return; }
    if (!pick('pyChips')) { err(PYL + ' 항목을 골라주세요'); return; }
    if (!$('fDate').value) { err('희망 날짜를 골라주세요'); return; }
    if (!/^01\d{8,9}$/.test(p)) { err('휴대폰 번호를 확인해주세요'); return; }
    if (!$('fAgree').checked) { err('개인정보 동의에 체크해주세요'); return; }
    err(''); busy = true; $('submitBtn').disabled = true;
    var note = [PYL + ': ' + (pick('pyChips') || '미선택'), '희망일: ' + ($('fDate').value || '미정')].join(', ');
    fetch('https://app.pinkmatch.kr/api/leads', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({
      category: '청소', name: $('fName').value.trim(), phone: fmt(p), sido: area[0].slice(0, 20), sigungu: (area[1] || '').slice(0, 30), dong: (area.slice(2).join(' ')).slice(0, 30),
      addr: area.join(' ').slice(0, 200), req: pick('svcChips') || '입주청소', note: note, landing: (location.hostname + location.pathname).slice(0, 100), source: 'form', src: src, website: $('website').value }) })
      .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); })
      .then(function (x) {
        if (!x.ok) throw new Error((x.d && x.d.detail) || '접수에 실패했어요');
        $('formCard').hidden = true; $('doneCard').hidden = false; $('doneCard').scrollIntoView({ behavior: 'smooth', block: 'center' });
        if (!(x.d && x.d.status === 'free' && x.d.reason === '중복 문의') && window.pmNaverConv) window.pmNaverConv('lead');  // 네이버: 폼 접수 (중복 제외)
      })
      .catch(function (e) { err(typeof e.message === 'string' && e.message.length < 60 && !/fetch/i.test(e.message) ? e.message : '접수가 잠시 안 되고 있어요. 잠시 후 다시 시도해주세요'); })
      .finally(function () { busy = false; $('submitBtn').disabled = false; });
  });

  // 전화 버튼 클릭 기록 (통화 기록과 시간으로 맞춰 키워드 추정)
  [].forEach.call(document.querySelectorAll('a[href^="tel:"]'), function (a) { a.addEventListener('click', function () {
    var body = JSON.stringify({ landing: 'clean:' + (PC.slug || PC.cat || 'main'), src: src });
    try { if (!navigator.sendBeacon('https://app.pinkmatch.kr/api/click', new Blob([body], { type: 'text/plain' }))) throw 0; }
    catch (e) { fetch('https://app.pinkmatch.kr/api/click', { method: 'POST', mode: 'no-cors', headers: { 'Content-Type': 'text/plain' }, body: body, keepalive: true }).catch(function () {}); }
    if (window.pmNaverConv) window.pmNaverConv('custom001');  // 네이버: 전화 버튼 클릭
  }); });

  // 4) 상담원 메시지 팝업: 전화번호(tel:)가 있을 때만. 1.5초 뒤 등장 → 10초 뒤 아이콘으로 접힘
  (function msgPop() {
    var tel = document.querySelector('a[href^="tel:"]');
    if (!tel && !OFF) return;
    if (!document.querySelector('.call2')) return;
    try { if (sessionStorage.getItem('pc_msgpop')) return; } catch (e) {}
    var el = document.createElement('div');
    el.className = 'msgpop'; el.id = 'msgPop'; el.hidden = true;
    var ic = '<svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>';
    var MSG = OFF ? '지금은 상담 시간이 아니에요.<br><strong>남겨주시면</strong> ' + tom + '에 먼저 연락드릴게요 😊' : '편하게 <strong>문의</strong>해주세요!<br>친절하게 상담해드릴게요 😊';
    var CTA = OFF ? '누르면 상담 예약 화면으로 가요' : ic + '누르면 바로 전화 연결돼요';
    el.innerHTML = '<a class="mp-body" href="' + (OFF ? '#form' : tel.getAttribute('href')) + '" aria-label="' + (OFF ? '상담 예약 남기기' : '전화 상담 연결') + '"><span class="mp-av" aria-hidden="true" style="background-image:url(/static/face_clean.jpg)"><i></i></span><span class="mp-txt"><span class="mp-top"><b>핑크홈클린 상담원</b><small>방금</small></span><span class="mp-msg">' + MSG + '</span><span class="mp-cta">' + CTA + '</span></span></a><button type="button" class="mp-x" aria-label="닫기">×</button>';
    document.body.appendChild(el);
    var body = el.querySelector('.mp-body');
    var done = function () { try { sessionStorage.setItem('pc_msgpop', '1'); } catch (e) {} };
    var foldT = 0;
    var fold = function () { el.classList.add('mini'); };
    body.addEventListener('click', function (e) {
      if (el.classList.contains('mini')) { e.preventDefault(); el.classList.remove('mini'); clearTimeout(foldT); foldT = setTimeout(fold, 10000); return; }
      done();
      if (OFF) { e.preventDefault(); var t = $('formCard'); if (t) t.scrollIntoView({ behavior: 'smooth', block: 'start' }); el.classList.remove('show'); }
    });
    el.querySelector('.mp-x').addEventListener('click', function () { done(); el.classList.remove('show'); setTimeout(function () { el.hidden = true; }, 300); });
    setTimeout(function () { el.hidden = false; requestAnimationFrame(function () { el.classList.add('show'); }); foldT = setTimeout(fold, 10000); }, 1500);
  })();
})();
