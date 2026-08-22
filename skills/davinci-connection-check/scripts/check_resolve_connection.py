#!/usr/bin/env python3
"""Check whether DaVinci Resolve's external scripting API is reachable.

MUST be run outside the Codex sandbox (the sandbox blocks localhost sockets,
which always makes scriptapp return None). Prints exactly one verdict line:

  CONNECTED   | <version> | project: <name>
  NO_OBJECT   | <detail>   (process runs but scriptapp failed)
  NOT_RUNNING | <detail>   (no Resolve process found)
  UNKNOWN     | <detail>   (scriptapp failed AND process listing was blocked,
                            typical for sandboxed runs — verdict unusable)
  IMPORT_FAIL | <detail>   (scripting module could not load)

Exit code is 0 only when CONNECTED. Verdicts from a sandboxed run are never
trustworthy: the sandbox blocks both localhost sockets and process listing.
"""

import os
import subprocess
import sys

DEFAULT_SCRIPT_PATHS = {
    "darwin": (
        "/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting",
        "/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so",
    ),
    "linux": (
        "/opt/resolve/Developer/Scripting",
        "/opt/resolve/libs/Fusion/fusionscript.so",
    ),
    "win32": (
        r"C:\Program Files\Blackmagic Design\DaVinci Resolve\Developer\Scripting",
        r"C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll",
    ),
}

PROCESS_CHECKS = {
    "darwin": (
        ["pgrep", "-f", "DaVinci Resolve.app/Contents/MacOS/Resolve"],
    ),
    "linux": (
        ["pgrep", "-f", "/opt/resolve/bin/resolve"],
        ["pgrep", "-x", "resolve"],
    ),
    "win32": (
        ["tasklist", "/FI", "IMAGENAME eq Resolve.exe", "/FO", "CSV", "/NH"],
    ),
}

PROCESS_CHECK_TIMEOUT = 3


def configure_scripting_paths():
    """Set Resolve's scripting paths, allowing environment overrides."""
    default_api, default_lib = DEFAULT_SCRIPT_PATHS.get(sys.platform, ("", ""))
    script_api = os.environ.get("RESOLVE_SCRIPT_API") or default_api
    script_lib = os.environ.get("RESOLVE_SCRIPT_LIB") or default_lib

    if script_api:
        script_api = os.path.abspath(script_api)
        os.environ["RESOLVE_SCRIPT_API"] = script_api
        sys.path.insert(0, os.path.join(script_api, "Modules"))
    if script_lib:
        script_lib = os.path.abspath(script_lib)
        os.environ["RESOLVE_SCRIPT_LIB"] = script_lib

    return script_api, script_lib


def one_line_detail(value):
    return " ".join(str(value).split()) or "(no detail)"


def run_process_check(command):
    try:
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=PROCESS_CHECK_TIMEOUT,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None


def resolve_process_state():
    """Return 'running', 'absent', or 'unknown' (process listing blocked)."""
    saw_absent = False
    for command in PROCESS_CHECKS.get(sys.platform, ()):
        result = run_process_check(command)
        if result is None:
            return "unknown"
        if result.returncode == 0:
            if sys.platform == "win32":
                if "Resolve.exe" in result.stdout:
                    return "running"
                if "INFO:" in result.stdout or not result.stdout.strip():
                    saw_absent = True
                    continue
                return "unknown"
            return "running"
        if result.returncode == 1 and not result.stderr.strip():
            saw_absent = True
            continue
        return "unknown"
    return "absent" if saw_absent else "unknown"


def main():
    script_api, _ = configure_scripting_paths()
    try:
        import DaVinciResolveScript as dvr
    except Exception as e:
        print(
            f"IMPORT_FAIL | {one_line_detail(e)} "
            f"| platform: {sys.platform} | RESOLVE_SCRIPT_API: {script_api or '(not set)'}"
        )
        return 2

    scriptapp_error = None
    try:
        app = dvr.scriptapp("Resolve")
    except Exception as e:
        app = None
        scriptapp_error = e
    if app is None:
        failure = (
            f"scriptapp raised {one_line_detail(scriptapp_error)}"
            if scriptapp_error
            else "scriptapp returned None"
        )
        state = resolve_process_state()
        if state == "running":
            print(
                f"NO_OBJECT | Resolve process is running but {failure} "
                "| cause: external scripting disabled, or preference change needs Resolve relaunch"
            )
        elif state == "absent":
            print("NOT_RUNNING | no Resolve process found")
        else:
            print(
                f"UNKNOWN | {failure} and process listing is blocked "
                "| likely a sandboxed run; rerun outside the sandbox"
            )
        return 1

    try:
        version = app.GetVersionString()
    except Exception:
        version = "unknown version"
    try:
        project = app.GetProjectManager().GetCurrentProject()
        project_name = project.GetName() if project else "(no project open)"
    except Exception:
        project_name = "(unknown)"
    print(f"CONNECTED | {version} | project: {project_name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
