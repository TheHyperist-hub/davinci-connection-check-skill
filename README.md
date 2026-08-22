# DaVinci Resolve Studio Connection Check for Codex

DaVinci Resolve Studio sometimes looks offline to Codex even when the app is
running.
This skill checks the connection properly before anyone changes Resolve settings.

## Compatibility

Tested with DaVinci Resolve Studio 21.0.4 on macOS. The helper also includes
standard paths for Linux and Windows, but those platforms and older Resolve
versions have not been verified.

The usual cause is the Codex command sandbox. It blocks localhost sockets and
process listing, so a healthy Resolve connection can look completely broken.
Before asking anyone to change Resolve preferences or restart the application,
this skill checks the connection through MCP or an unsandboxed helper script.

## What it checks

- Prefers the `davinci-resolve` MCP connection resource when available.
- Falls back to a standard-library Python checker outside the sandbox.
- Separates these outcomes: connected, no scripting object, Resolve not running,
  unknown/blocked, and scripting import failure.
- Supports standard installs on macOS, Linux, and Windows.
- Allows custom install locations with `RESOLVE_SCRIPT_API` and
  `RESOLVE_SCRIPT_LIB`.
- Distinguishes Resolve Free from Resolve Studio so the Free edition is not
  treated as a Studio preference problem.

## Install

Clone the repository and copy the skill into your Codex skills directory:

```bash
git clone https://github.com/TheHyperist-hub/davinci-connection-check-skill.git
mkdir -p "$HOME/.codex/skills"
cp -R davinci-connection-check-skill/skills/davinci-connection-check "$HOME/.codex/skills/"
```
Restart Codex, or start a new session, and then invoke:

```text
$davinci-connection-check
```

On Windows PowerShell:

```powershell
git clone https://github.com/TheHyperist-hub/davinci-connection-check-skill.git
New-Item -ItemType Directory -Force "$HOME\.codex\skills" | Out-Null
Copy-Item -Recurse -Force davinci-connection-check-skill\skills\davinci-connection-check "$HOME\.codex\skills\"
```

## Non-standard Resolve install

Set both variables before running the checker. `RESOLVE_SCRIPT_API` must be the
directory that contains `Modules`, not the `Modules` directory itself.

```bash
RESOLVE_SCRIPT_API="/path/to/Scripting" \
RESOLVE_SCRIPT_LIB="/path/to/fusionscript.so" \
python3 "$HOME/.codex/skills/davinci-connection-check/scripts/check_resolve_connection.py"
```

On Windows, use `fusionscript.dll` for `RESOLVE_SCRIPT_LIB`.

## Verdicts

| Verdict | Meaning |
|---|---|
| `CONNECTED` | The external scripting API is reachable. |
| `NO_OBJECT` | Resolve is running, but the scripting object is unavailable. Check external scripting settings, or use the embedded Console with Resolve Free. |
| `NOT_RUNNING` | No Resolve process was found outside the sandbox. |
| `UNKNOWN` | The run was probably sandboxed; the result is unusable. |
| `IMPORT_FAIL` | The scripting module or library could not be loaded. |

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT
