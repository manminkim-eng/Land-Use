# -*- coding: utf-8 -*-
"""MM-FLOW v1.3 「🗂 현장 파일」 매뉴얼 그림 — usage: python -X utf8 capture_flow4.py <루트(44 · 49 폴더)> <출력>
   가상 현장(만민 근린생활시설 신축공사 · 전북특별자치도 익산시 시험동 12-3): 49 「📤 계획 면적 보내기」로 계획 면적을 저장하고
   대지 값 · 주차대수 · 건물개요는 가상 값으로 넣은 뒤, 44에서 ① 「🗂 현장 파일」 창 → 파일 저장 → ② 빈 브라우저에서 불러오기 미리보기를 찍는다."""
import sys, os, json, threading, functools, http.server
from playwright.sync_api import sync_playwright
ROOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f'http://127.0.0.1:{srv.server_address[1]}/'
PROJ, LOC = '만민 근린생활시설 신축공사', '전북특별자치도 익산시 시험동 12-3'
FRZ = "(()=>{const T=new Date(2026,11,18,14,0).getTime(),D=Date;window.Date=class extends D{constructor(...a){a.length?super(...a):super(T)}static now(){return T}}})()"
HIDE = 'html,body{scroll-behavior:auto!important}#toast,.toast,#mm-toast,#pwa-banner,#ios-guide-modal,#pwa-install-bar,.pwa-install-banner,.mm-install{display:none!important}.mm-hdr{position:static!important}'
ST = '2026-12-18T09:30:00+09:00'
SITE = dict(v=1, saved=ST, addr=LOC, jibun='12-3', area=605, zones=[dict(key='일반주거2', area=605)], mode='single', sido='전북', sgg='익산시')
PARK = dict(v=1, saved='2026-12-18T09:40:00+09:00', proj=PROJ, loc=LOC, total=9, legal=9, basis='시행령')
PJ = {'사업명': PROJ, '위치': LOC, '연면적': '1,000.00', 'updated': '2026-12-18 09:45', 'from': '44 허가조서'}
META = {}; ERR = []
def shot(g, sid, marks):
    g.evaluate("document.activeElement&&document.activeElement.blur()"); g.wait_for_timeout(150)
    r = g.locator('.mm-flow-dlg').bounding_box(); c = {k: round(v) for k, v in dict(x=r['x'] - 16, y=r['y'] - 16, width=r['width'] + 32, height=r['height'] + 32).items()}
    f = os.path.join(OUT, sid); g.screenshot(path=f + '.png', clip=c); m = []
    for n, (sel, t, at) in enumerate(marks, 1):
        q = g.locator(sel).first.bounding_box(); x = q['x'] + (q['width'] + 4 if at is None else at if at >= 0 else q['width'] + at)
        m.append(dict(n=n, label=t, x=round(100 * (x - c['x']) / c['width'], 2), y=round(100 * (q['y'] - c['y']) / c['height'], 2), w=0, h=round(100 * q['height'] / c['height'], 2)))
    META[sid] = dict(w=c['width'], h=c['height'], marks=m)
with sync_playwright() as p:
    b = p.chromium.launch()
    def ctx():
        cx = b.new_context(viewport=dict(width=1440, height=900), device_scale_factor=1.25, service_workers='block', locale='ko-KR', timezone_id='Asia/Seoul', accept_downloads=True); cx.add_init_script(FRZ); return cx
    def page(cx, n):
        g = cx.new_page(); g.on('pageerror', lambda e: ERR.append(f'{n}: {e}')); g.goto(U + n + '/index.html', wait_until='networkidle'); g.add_style_tag(content=HIDE); return g
    cx = ctx(); g = page(cx, '49'); g.evaluate("localStorage.clear()"); g.fill('#projectName', PROJ); g.fill('#siteLoc', LOC); g.click('.mm-flow-send'); g.wait_for_timeout(200)
    g.check('input[name="mm-flow-w"][value="1"]'); g.click('.mm-flow-ok'); g.wait_for_timeout(200)
    g.evaluate("d=>{for(const k in d)localStorage.setItem(k,d[k])}", {'MANMIN_SITE_V1': json.dumps(SITE, ensure_ascii=False), 'MANMIN_RESULT_V1': json.dumps(PARK, ensure_ascii=False), 'MANMIN_PROJECT_V1': json.dumps(PJ, ensure_ascii=False)})
    g = page(cx, '44'); g.click('.mm-flow-file'); g.wait_for_timeout(200)
    shot(g, 'flow_file', [('.mm-flow-dlg .mm-flow-note', '이 기기 · 이 브라우저 · 이 프로필에만 있는 값', -16), ('.mm-flow-dlg table tr:nth-child(2) th', '대지 값 · 계획 면적 · 주차대수 · 건물개요 — 지금 저장값과 저장 시각', -16),
                          ('.mm-flow-clear', '이 브라우저 저장값 지우기(4가지만)', None), ('.mm-flow-load', '「📂 불러오기」 — 다른 브라우저에서 저장한 파일', None), ('.mm-flow-dlg .mm-flow-ok', '「💾 파일로 저장」 — .json 내려받기', None)])
    with g.expect_download() as di: g.click('.mm-flow-dlg .mm-flow-ok')
    dl = di.value; fp = os.path.join(OUT, '_bundle.json'); dl.save_as(fp); name = dl.suggested_filename
    cx2 = ctx(); h = page(cx2, '49'); h.click('.mm-flow-file'); h.wait_for_timeout(150)
    with h.expect_file_chooser() as fc: h.click('.mm-flow-load')
    fc.value.set_files(fp); h.wait_for_timeout(300)
    shot(h, 'flow_import', [('.mm-flow-dlg .mm-flow-note', '파일 이름 · 저장한 도구 · 저장 시각', -16), ('.mm-flow-dlg table tr:nth-child(2) td', '받을 값 — 체크한 것만 이 브라우저에 저장', 2),
                            ('.mm-flow-dlg table tr:nth-child(2) td:last-child', '지금 이 브라우저 값(비어 있음)', -16), ('.mm-flow-dlg .mm-flow-ok', '「저장」 — 저장 뒤 각 도구의 받기로 채움', None)])
    print(h.evaluate("document.querySelector('.mm-flow-dlg').innerText"))
    b.close()
json.dump(META, open(os.path.join(OUT, '_flow4.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
print(name, json.dumps({k: [v['w'], v['h'], len(v['marks'])] for k, v in META.items()}, ensure_ascii=False), '오류', ERR)
