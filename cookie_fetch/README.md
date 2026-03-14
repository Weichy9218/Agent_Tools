# cookie_fetch

从本地浏览器（Chrome / Firefox / Edge）读取指定域名的登录 Cookie，支持命令行脚本和 MCP 工具两种用法。

## 原理

`browser_cookie3` 直接读取浏览器在本地磁盘上的 Cookie 数据库（SQLite），无需网络抓包，只要你在浏览器里登录过即可。

**macOS 注意：** Chrome 用 Keychain 加密 Cookie，首次运行会弹出系统授权弹窗，点「始终允许」即可。

## 安装依赖

```bash
uv pip install browser_cookie3 "mcp[cli]"
# 或
pip install -r requirements.txt
```

## 用法一：命令行脚本

```bash
# 基本用法（默认 Chrome）
python cookie_fetch.py newrank.cn

# 指定浏览器
python cookie_fetch.py bilibili.com firefox
```

输出文件保存在以域名前缀命名的子目录下：

```
newrank/
├── newrank_cookies.json         # 完整 cookie 结构（含过期时间等）
├── newrank_cookie_header.txt    # HTTP 请求头格式，可直接粘贴
└── newrank_cookies.txt          # Netscape 格式，供 curl / wget 使用
```

> **这些文件已在 `.gitignore` 中排除，不会被提交。**

## 用法二：MCP Server（供 AI Agent 调用）

### 启动

```bash
python mcp_server.py
```

### 提供的工具

| 工具名 | 说明 |
|---|---|
| `fetch_cookies` | 读取 Cookie 并直接返回 JSON，适合 Agent 在内存中使用 |
| `fetch_and_save_cookies` | 读取 Cookie 并保存到本地文件，适合需要持久化的场景 |

### 在 Claude Desktop 中配置

编辑 `~/Library/Application Support/Claude/claude_desktop_config.json`：

```json
{
  "mcpServers": {
    "cookie-fetch": {
      "command": "python",
      "args": ["/Users/weichy/code/Agent_Tools/cookie_fetch/mcp_server.py"]
    }
  }
}
```

配置后重启 Claude Desktop，即可在对话中直接让 Claude 调用 `fetch_cookies` 工具。

### 示例调用

```
请帮我获取 newrank.cn 的登录 Cookie
```

Claude 会自动调用 `fetch_cookies(domain="newrank.cn")`，返回 cookie_header 字符串，可直接用于 HTTP 请求。

## 支持的浏览器

| 参数值 | 浏览器 |
|---|---|
| `chrome`（默认） | Google Chrome |
| `firefox` | Mozilla Firefox |
| `edge` | Microsoft Edge |

## 前提条件

1. 已在对应浏览器中登录目标网站
2. Cookie 尚未过期
3. 运行时浏览器最好处于关闭状态（避免数据库锁定）
4. macOS：Terminal 需要有「完整磁盘访问权限」（系统设置 → 隐私与安全）
