import sys
import json
from pathlib import Path
from http.cookiejar import MozillaCookieJar
import browser_cookie3

if len(sys.argv) < 2:
    print("用法: python cookie_fetch.py <domain> [browser]")
    print("示例: python cookie_fetch.py newrank.cn")
    print("      python cookie_fetch.py newrank.cn firefox")
    sys.exit(1)

DOMAIN = sys.argv[1]
BROWSER = sys.argv[2] if len(sys.argv) > 2 else "chrome"

name = DOMAIN.split(".")[0]
out_dir = Path(name)
out_dir.mkdir(exist_ok=True)

fetcher = getattr(browser_cookie3, BROWSER, None)
if fetcher is None:
    print(f"不支持的浏览器: {BROWSER}，可选: chrome / firefox / edge")
    sys.exit(1)

cj = fetcher(domain_name=DOMAIN)

items = []
for c in cj:
    items.append({
        "name": c.name,
        "value": c.value,
        "domain": c.domain,
        "path": c.path,
        "secure": c.secure,
        "expires": c.expires,
        "rest": getattr(c, "_rest", {}),
    })

# 1) 保存成 JSON
(out_dir / f"{name}_cookies.json").write_text(
    json.dumps(items, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

# 2) 保存成 Cookie 请求头字符串
cookie_header = "; ".join(f"{c.name}={c.value}" for c in cj)
(out_dir / f"{name}_cookie_header.txt").write_text(
    cookie_header,
    encoding="utf-8"
)

# 3) 保存成 Netscape cookie 文件
netscape = MozillaCookieJar(str(out_dir / f"{name}_cookies.txt"))
for c in cj:
    netscape.set_cookie(c)
netscape.save(ignore_discard=True, ignore_expires=True)

print(f"已保存 {len(items)} 个 cookies（domain={DOMAIN}，browser={BROWSER}）")
print(f"生成目录：{out_dir}/")
print(f"  - {name}_cookie_header.txt")
print(f"  - {name}_cookies.json")
print(f"  - {name}_cookies.txt")
