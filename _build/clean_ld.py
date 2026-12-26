import re, json, html as _h
BIZ = "https://pinkclean.kr/#business"
def ld_for(s, host):
    """핑크홈클린 페이지에 AI·검색엔진용 구조화 데이터를 만들어 줌 (화면에는 안 보임)"""
    if 'name="robots" content="noindex' in s or 'application/ld+json' in s: return None
    canon = re.search(r'<link rel="canonical" href="([^"]+)"', s)
    if not canon: return None
    url = canon.group(1)
    title = _h.unescape(re.search(r"<title>(.*?)</title>", s).group(1)).split(" | ")[0]
    tel = re.search(r'href="tel:(\d+)"', s); tel = tel.group(1) if tel else "07080152684"
    faq = [(_h.unescape(re.sub(r"<[^>]+>", "", q)).strip(), _h.unescape(re.sub(r"<[^>]+>", "", a)).strip())
           for q, a in re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", s, re.S)]
    biz = {"@id": BIZ, "@type": "HomeAndConstructionBusiness", "name": "핑크홈클린", "url": f"https://{host}/",
           "telephone": f"+82-{tel[1:3]}-{tel[3:-4]}-{tel[-4:]}", "image": f"https://{host}/static/hero_clean.webp",
           "description": "입주청소·이사청소·거주청소 전문 핑크홈클린. 평수와 집 상태를 듣고 금액을 먼저 안내하고, 청소 후 고객과 함께 검수합니다. 상담·견적 무료, 24시간 상담 접수. 가사도우미·단순(1시간) 청소는 하지 않습니다.",
           "areaServed": {"@type": "Country", "name": "대한민국"},
           "knowsAbout": ["입주청소", "이사청소", "거주청소"]}
    g = [{"@type": "WebPage", "@id": url, "url": url, "name": _h.unescape(re.search(r"<title>(.*?)</title>", s).group(1)),
          "about": {"@id": BIZ}, "inLanguage": "ko"}, biz]
    path = url.split(host, 1)[1].strip("/")
    if path:
        g.append({"@type": "Service", "@id": url + "#service", "name": title, "provider": {"@id": BIZ}, "url": url})
    if faq:
        g.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False, separators=(",", ":")) + "</script>\n"
def inject(s, host):
    ld = ld_for(s, host)
    return s.replace("</head>", ld + "</head>", 1) if ld else s
if __name__ == "__main__":
    import sys, pathlib
    root, host = pathlib.Path(sys.argv[1]), sys.argv[2]; n = 0
    for f in root.rglob("index.html"):
        if "_build" in f.parts: continue
        s = f.read_text(encoding="utf-8"); s2 = inject(s, host)
        if s2 != s: f.write_text(s2, encoding="utf-8"); n += 1
    print("injected", n)
