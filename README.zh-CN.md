# DaVinci Resolve Studio Connection Check for Codex

有时候 DaVinci Resolve Studio 明明开着，Codex 却认为它离线。这个 skill 先做
可靠的连接检查，再决定要不要改 Resolve 设置。

## 兼容性

已在 macOS 上的 DaVinci Resolve Studio 21.0.4 实测。脚本也包含 Linux 和
Windows 的常见路径，但这些平台以及旧版本 Resolve 未验证，不保证可用。

常见原因是 Codex 的命令沙箱。沙箱会阻止 localhost 连接和进程列表查询，让一个
正常的 Resolve 连接看起来像坏了。这个 skill 会先通过 MCP 或沙箱外脚本确认
连接，再决定要不要调整 Resolve 设置或重启应用。

## 它检查什么

- 优先读取 `davinci-resolve` MCP 的连接状态资源。
- MCP 不可用时，在沙箱外运行一个只依赖标准库的 Python 检查脚本。
- 区分已连接、脚本对象不可用、Resolve 未运行、沙箱导致未知、模块导入失败。
- 支持 macOS、Linux、Windows 的常见安装路径。
- 支持用 `RESOLVE_SCRIPT_API` 和 `RESOLVE_SCRIPT_LIB` 指定非默认安装位置。
- 区分 Resolve Free 和 Resolve Studio，避免把 Free 版缺少外部脚本 API 误判成
  Studio 的设置问题。

## 安装

```bash
git clone https://github.com/TheHyperist-hub/davinci-connection-check-skill.git
mkdir -p "$HOME/.codex/skills"
cp -R davinci-connection-check-skill/skills/davinci-connection-check "$HOME/.codex/skills/"
```

重启 Codex 或开启新会话后调用：

```text
$davinci-connection-check
```

Windows PowerShell：

```powershell
git clone https://github.com/TheHyperist-hub/davinci-connection-check-skill.git
New-Item -ItemType Directory -Force "$HOME\.codex\skills" | Out-Null
Copy-Item -Recurse -Force davinci-connection-check-skill\skills\davinci-connection-check "$HOME\.codex\skills\"
```

## 非默认安装位置

先设置两个变量。`RESOLVE_SCRIPT_API` 应指向包含 `Modules` 的目录，不要指向
`Modules` 本身。

```bash
RESOLVE_SCRIPT_API="/path/to/Scripting" \
RESOLVE_SCRIPT_LIB="/path/to/fusionscript.so" \
python3 "$HOME/.codex/skills/davinci-connection-check/scripts/check_resolve_connection.py"
```

Windows 下 `RESOLVE_SCRIPT_LIB` 使用 `fusionscript.dll`。

## 输出含义

| 输出 | 含义 |
|---|---|
| `CONNECTED` | 外部脚本 API 可用。 |
| `NO_OBJECT` | Resolve 在运行，但脚本对象不可用。检查外部脚本设置；Resolve Free 请使用内置 Console。 |
| `NOT_RUNNING` | 沙箱外没有找到 Resolve 进程。 |
| `UNKNOWN` | 很可能在沙箱里运行，结果不可用。 |
| `IMPORT_FAIL` | 脚本模块或动态库加载失败。 |

## 测试

```bash
python3 -m unittest discover -s tests -v
```

## 许可证

MIT
