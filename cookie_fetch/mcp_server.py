"""
Cookie Fetch MCP Server

从本地浏览器读取指定域名的登录 Cookie，供 AI Agent 直接调用。
"""

import json
import browser_cookie3
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("cookie-fetch")


@mcp.tool()
def fetch_cookies(domain: str, browser: str = "chrome") -> str:
    """从本地浏览器读取指定域名的登录 Cookie。

    Args:
        domain:  目标域名，例如 newrank.cn / bilibili.com
        browser: 浏览器类型，支持 chrome / firefox / edge，默认 chrome

    Returns:
        JSON 字符串，包含：
        - cookie_header: 可直接用于 HTTP 请求头的字符串
        - count:         cookie 数量
        - cookies:       完整 cookie 列表
    """
    fetcher = getattr(browser_cookie3, browser, None)
    if fetcher is None:
        return json.dumps(
            {"error": f"不支持的浏览器: {browser}，可选: chrome / firefox / edge"},
            ensure_ascii=False,
        )

    try:
        cj = fetcher(domain_name=domain)
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)

    cookies = [
        {
            "name": c.name,
            "value": c.value,
            "domain": c.domain,
            "path": c.path,
            "secure": c.secure,
            "expires": c.expires,
        }
        for c in cj
    ]

    cookie_header = "; ".join(f"{c['name']}={c['value']}" for c in cookies)

    return json.dumps(
        {
            "domain": domain,
            "browser": browser,
            "count": len(cookies),
            "cookie_header": cookie_header,
            "cookies": cookies,
        },
        ensure_ascii=False,
        indent=2,
    )


@mcp.tool()
def fetch_and_save_cookies(
    domain: str, browser: str = "chrome", output_dir: str = "."
) -> str:
    """从本地浏览器读取指定域名的 Cookie 并保存到本地文件。

    文件保存在 <output_dir>/<domain前缀>/ 目录下，生成三个文件：
    - <name>_cookies.json         完整 cookie 结构
    - <name>_cookie_header.txt    HTTP 请求头格式
    - <name>_cookies.txt          Netscape 格式（供 curl 使用）

    Args:
        domain:     目标域名，例如 newrank.cn
        browser:    浏览器类型，支持 chrome / firefox / edge，默认 chrome
        output_dir: 输出根目录，默认当前目录
    """
    import json
    from pathlib import Path
    from http.cookiejar import MozillaCookieJar

    fetcher = getattr(browser_cookie3, browser, None)
    if fetcher is None:
        return json.dumps(
            {"error": f"不支持的浏览器: {browser}"},
            ensure_ascii=False,
        )

    try:
        cj = fetcher(domain_name=domain)
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)

    name = domain.split(".")[0]
    out_dir = Path(output_dir) / name
    out_dir.mkdir(parents=True, exist_ok=True)

    items = [
        {
            "name": c.name,
            "value": c.value,
            "domain": c.domain,
            "path": c.path,
            "secure": c.secure,
            "expires": c.expires,
            "rest": getattr(c, "_rest", {}),
        }
        for c in cj
    ]

    (out_dir / f"{name}_cookies.json").write_text(
        json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    cookie_header = "; ".join(f"{c['name']}={c['value']}" for c in items)
    (out_dir / f"{name}_cookie_header.txt").write_text(cookie_header, encoding="utf-8")

    netscape = MozillaCookieJar(str(out_dir / f"{name}_cookies.txt"))
    for c in cj:
        netscape.set_cookie(c)
    netscape.save(ignore_discard=True, ignore_expires=True)

    return json.dumps(
        {
            "domain": domain,
            "browser": browser,
            "count": len(items),
            "output_dir": str(out_dir),
            "files": [
                f"{name}_cookies.json",
                f"{name}_cookie_header.txt",
                f"{name}_cookies.txt",
            ],
        },
        ensure_ascii=False,
        indent=2,
    )


if __name__ == "__main__":
    mcp.run()
