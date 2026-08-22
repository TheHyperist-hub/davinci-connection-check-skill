---
name: davinci-connection-check
description: Diagnose DaVinci Resolve Studio scripting/MCP connection checks that report "Resolve not running" or scriptapp("Resolve") returning None, especially when Resolve is actually open. Supports standard macOS, Linux, and Windows installs plus environment-variable overrides. Tested on DaVinci Resolve Studio 21.0.4; older versions are unverified. Use before touching Resolve settings, restarting, or reinstalling anything based on such a check.
---

# DaVinci Resolve Connection Check

## Compatibility

This skill has been tested only with DaVinci Resolve Studio 21.0.4. The external
scripting API and installation paths may differ in older versions, so behavior
on those versions is unverified.

## The trap

Codex's command sandbox blocks ALL network access (including localhost) and
even process listing (`pgrep`/`tasklist` may fail). Resolve's external scripting API
(`DaVinciResolveScript.scriptapp`) communicates over a local socket, so a
sandboxed check ALWAYS reports failure even when Resolve is running perfectly.
MCP servers (davinci-resolve, resolve-conform) are spawned by Codex OUTSIDE the
sandbox and are not affected.

Therefore ANY verdict from a sandboxed run proves nothing — neither
"not running" nor "no object". Never tell the user to change Resolve
preferences, restart Resolve, or reinstall anything based on a sandboxed check.

## Required workflow

When any check reports Resolve as not running / no object:

1. STOP and ask the user first: "DaVinci Resolve 现在是不是开着的？" Do not
   conclude anything before the user answers. (Standing user instruction.)
2. If the user confirms Resolve is running, verify in this order:
   a. Prefer MCP tools — they bypass the sandbox. Read the
      `status://resolve_connection` resource from the `davinci-resolve` MCP
      server, or call `get_project_info` from the `resolve-conform` MCP server.
      A valid response means everything works; the sandbox was the only issue.
   b. If MCP tools are unavailable in this session, run the checker script
      OUTSIDE the sandbox with `sandbox_permissions: "require_escalated"`:
      `python3 <this-skill>/scripts/check_resolve_connection.py`
3. Interpret the verdict line:
   - `CONNECTED | <version> | project: <name>` — all good; the earlier
     "not running" was a sandbox artifact. Say so and move on.
   - `NO_OBJECT` (escalated run, process exists) — genuinely unreachable:
     external scripting is off or a preference change has not taken effect.
     Ask the user to check Preferences > General > External scripting = Local,
     then fully quit and relaunch Resolve (the setting is only read at launch).
     If the user is on Resolve Free, do not diagnose it as a Studio preference
     problem: the Free edition does not provide the external scripting API.
     Use Resolve's embedded Workspace > Console > Py3 route, or Resolve Studio
     for external scripting.
   - `NOT_RUNNING` — Resolve really is not running; ask the user to launch it.
   - `UNKNOWN` — the run was sandboxed; discard it and rerun escalated.

## Notes

- The "External scripting = Local" preference is only read when Resolve
  launches; after changing it, a full quit + relaunch is mandatory.
- The checker script uses plain python3 (no third-party packages) and standard
  paths on macOS, Linux, and Windows.
- For a non-standard install, set both variables before running the checker:
  `RESOLVE_SCRIPT_API=<Scripting directory>` and
  `RESOLVE_SCRIPT_LIB=<fusionscript.so or fusionscript.dll>`.
  `RESOLVE_SCRIPT_API` must be the directory containing `Modules`, not `Modules` itself.
