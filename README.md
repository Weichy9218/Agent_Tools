# Agent Tools

个人常用工具集，主要用于 AI Agent 开发和日常自动化场景。每个工具独立成目录，支持命令行脚本和 MCP Server 两种使用方式。

## 工具列表

| 目录 | 功能 | MCP 支持 |
|---|---|---|
| [cookie_fetch](./cookie_fetch/) | 从本地浏览器读取指定域名的登录 Cookie | ✅ |

## 使用方式

每个工具目录下均有独立的 `README.md`，包含安装和使用说明。

### 通用依赖安装

```bash
cd <工具目录>
uv pip install -r requirements.txt
```

### MCP Server 统一配置（Claude Desktop）

编辑 `~/Library/Application Support/Claude/claude_desktop_config.json`，按需添加：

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

## 注意事项

- Cookie 输出文件（`*_cookies.json`、`*_cookie_header.txt`、`*_cookies.txt`）已在 `.gitignore` 中排除，**不会被提交到 Git**
- 各工具按需安装依赖，不共享 venv
