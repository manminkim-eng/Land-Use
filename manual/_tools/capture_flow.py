# -*- coding: utf-8 -*-
"""「📍 대지 값 받기」 그림 — usage: python -X utf8 capture_flow.py <도구 폴더(index.html)> <출력> <Land-Use|Building-Permit-Report|Building-Design-Review> <그림 번호>
   53 대지분석 저장값(가상 대지 — 익산시 시험동 12-3, 제2종일반주거 605㎡)을 넣고 창 · 채운 뒤 띠를 찍어 webp 와 _marks.json 항목(_flow.json)으로 남긴다."""
import sys, os, json, threading, functools, http.server
from playwright.sync_api import sync_playwright
from PIL import Image
REPO, OUT, TOOL, NO = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); os.makedirs(OUT, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=REPO)); threading.Thread(target=srv.serve_forever, daemon=True).start()
SITE = dict(v=1, tool='53 대지분석', saved='2026-12-17T09:20:00+09:00', addr='전북특별자치도 익산시 시험동 12-3', jibun='12-3', jimok='대', area=605, areaSrc='대장면적', sido='전북', sgg='익산시',
            zones=[dict(key='일반주거2', name='제2종일반주거지역', area=605, cov=60, far=250, src='조례')], mode='single', cov=60, far=250, parcels=[dict(jibun='12-3', jimok='대')])
FRZ = "(()=>{const T=new Date(2026,11,17,9,30).getTime(),D=Date;window.Date=class extends D{constructor(...a){a.length?super(...a):super(T)}static now(){return T}};localStorage.clear();localStorage.setItem('MANMIN_SITE_V1',%s)})()" % json.dumps(json.dumps(SITE, ensure_ascii=False))
HIDE = 'html,body{scroll-behavior:auto!important}#toast,.toast,#mm-toast,#pwa-banner,#ios-guide-modal,#pwa-install-bar,.pwa-install-banner{display:none!important}.mm-hdr{position:static!important}'
META = {}; W, Ht = 1440, 900
CARD = {'Land-Use': ('.mm-flow-bar', '#sel-sigungu'), 'Building-Permit-Report': ('.mm-flow-bar', '#siteLoc'), 'Building-Design-Review': ('.mm-flow-bar', '#siteRaw')}[TOOL]
with sync_playwright() as p:
    b = p.chromium.launch(); cx = b.new_context(viewport=dict(width=W, height=Ht), device_scale_factor=1.25, service_workers='block', locale='ko-KR', timezone_id='Asia/Seoul'); cx.add_init_script(FRZ)
    def page():
        g = cx.new_page(); g.on('pageerror', lambda e: print('ERR', e)); g.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html', wait_until='networkidle'); g.add_style_tag(content=HIDE); return g
    def shot(g, sid, clip, marks):
        c = {k: round(v) for k, v in clip.items()}; f = os.path.join(OUT, sid)
        g.screenshot(path=f + '.png', clip=c); Image.open(f + '.png').convert('RGB').save(f + '.webp', quality=82, method=6); m = []
        for n, (sel, t, at) in enumerate(marks, 1):   # at = 번호 자리: 글자 · 체크를 가리지 않게 요소 왼쪽 끝에서 at px(None = 오른쪽 끝)
            r = g.locator(sel).first.bounding_box(); r['x'] += r['width'] + 4 if at is None else at; r['width'] = 0; m.append(dict(n=n, label=t, x=round(100 * (r['x'] - c['x']) / c['width'], 2), y=round(100 * (r['y'] - c['y']) / c['height'], 2), w=round(100 * r['width'] / c['width'], 2), h=round(100 * r['height'] / c['height'], 2)))
        META[sid] = dict(w=c['width'], h=c['height'], marks=m)
    def dlg(g, sid, marks):
        g.click('.mm-flow-get'); g.wait_for_timeout(200); g.evaluate("document.activeElement.blur()"); r = g.locator('.mm-flow-dlg').bounding_box(); shot(g, sid, dict(x=r['x'] - 16, y=r['y'] - 16, width=r['width'] + 32, height=r['height'] + 32), marks)
    g = page()
    dlg(g, f's{NO}_flow', [('.mm-flow-dlg .mm-flow-note', '주소 · 저장 시각', 290), ('.mm-flow-dlg th:nth-child(1)', '체크', 14), ('.mm-flow-dlg th:nth-child(3)', '받을 값', 66), ('.mm-flow-dlg th:nth-child(4)', '지금 값', 66), ('.mm-flow-ok', '채우기', None)])
    g.click('.mm-flow-ok'); g.wait_for_timeout(300); g.locator('.mm-flow-bar').scroll_into_view_if_needed(); g.evaluate("scrollBy(0,-60)")
    q = g.evaluate("""([s,e])=>{const B=document.querySelector(s),E=document.querySelector(e),C=B.closest('.card')||B.parentNode,r=C.getBoundingClientRect(),t=B.getBoundingClientRect(),z=E.getBoundingClientRect();const PAD=e==='#siteRaw'?6:14;window.scrollTo(0,scrollY+t.top-70);const T=B.getBoundingClientRect(),Z=E.getBoundingClientRect();return {x:r.left,y:T.top-12,width:r.width,height:Math.min(Z.bottom+PAD,innerHeight)-T.top+12}}""", list(CARD))
    g.wait_for_timeout(300)
    shot(g, f's{NO+1}_flow_done', q, [('.mm-flow-get', '대지 값 받기', 2), ('.mm-flow-undo', '되돌리기', 2), ('.mm-flow-info', '채운 칸 수 · 시각', None)])
    if TOOL == 'Building-Permit-Report':
        g = page(); g.fill('#siteLoc', '전북특별자치도 군산시 예시동'); g.fill('#lotNo', '45-6번지'); dlg(g, f's{NO+2}_flow_other', [('.mm-flow-other', '다른 현장 안내', -4), ('.mm-flow-dlg th:nth-child(1)', '체크가 모두 꺼짐', 14)])
    b.close()
json.dump(META, open(os.path.join(OUT, '_flow.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1); print(json.dumps({k: [v['w'], v['h']] for k, v in META.items()}))
