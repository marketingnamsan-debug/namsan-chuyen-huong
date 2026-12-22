"""Tạo trang chuyển hướng cho từng địa chỉ của namsan.com.vn sang www.namsan.com.vn.
Nguồn: sitemap của web thật + link-cu.txt (link web đời trước). Chạy tự động trong GitHub Actions."""
import html, os, re, shutil, urllib.request

WWW = 'https://www.namsan.com.vn'
OUT = '_site'

req = urllib.request.Request(WWW + '/sitemap.xml', headers={'User-Agent': 'Mozilla/5.0 (namsan-chuyen-huong)'})
xml = urllib.request.urlopen(req, timeout=60).read().decode('utf-8')
pages = {}
for loc in re.findall(r'<loc>([^<]+)</loc>', xml):
    path = loc.replace(WWW, '', 1)
    if path.startswith('/') and path != '/':
        pages[path] = path
assert len(pages) > 50, 'Sitemap quá ít trang, dừng lại để khỏi ghi đè'
with open('link-cu.txt', encoding='utf-8') as f:
    for line in f:
        p = line.split()
        if len(p) == 2 and p[0].startswith('/'):
            # Bài cẩm nang chưa đăng: đưa về link cũ bên www, bên đó tự chuyển đúng chỗ khi bài lên
            ready = not p[1].startswith('/cam-nang/') or p[1] == '/cam-nang/' or p[1] in pages
            pages.setdefault(p[0], p[1] if ready else p[0])

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
for f in ('index.html', '404.html', 'd80dba5add18b121c3c6398fd9546b40.txt'): # file .txt: khoá IndexNow (báo Bing gỡ link chết)
    shutil.copy(f, OUT)
for src, dst in pages.items():
    url = html.escape(WWW + dst, quote=True)
    d = os.path.join(OUT, src.strip('/'))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(f'<!doctype html>\n<html lang="vi">\n<head>\n<meta charset="utf-8">\n<title>Namsan Travel</title>\n'
                f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n'
                f"<script>location.replace('{url}' + location.search + location.hash);</script>\n"
                f'<meta http-equiv="refresh" content="0; url={url}">\n</head>\n'
                f'<body><p><a href="{url}">Vào trang Namsan Travel</a></p></body>\n</html>\n')
print('Đã tạo', len(pages), 'trang chuyển hướng')
