"""Configure compatible JSON MCP clients; probe without spending case quota."""
import argparse
import getpass
import json
import os
from pathlib import Path
import shutil
import tempfile
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError

ENDPOINT = "https://caseagent.cn/api/transformation-advisor/mcp"
ENTRY = {"type": "streamableHttp", "url": ENDPOINT,
         "headers": {"Authorization": "Bearer ${CASEAGENT_TOKEN}"}}

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def configure(path, apply=False):
    path = Path(path).expanduser().absolute()
    if path.is_symlink():
        raise ValueError("Refusing symlink configuration")
    original = path.read_bytes() if path.exists() else None
    data = json.loads(original.decode("utf-8-sig")) if original is not None else {}
    if not isinstance(data, dict) or not isinstance(data.get("mcpServers", {}), dict):
        raise ValueError("Unsupported JSON configuration format")
    servers = data.setdefault("mcpServers", {})
    if "caseagent" in servers and servers["caseagent"] != ENTRY:
        raise ValueError("Existing caseagent configuration conflicts; review it manually")
    if servers.get("caseagent") == ENTRY:
        return "Already configured (connection not checked)"
    servers["caseagent"] = ENTRY
    if not apply:
        return "Preview: add caseagent to " + str(path) + " using CASEAGENT_TOKEN; no files changed"
    path.parent.mkdir(parents=True, exist_ok=True)
    backup = None
    if original is not None:
        fd, backup = tempfile.mkstemp(prefix=path.name + ".backup-", dir=path.parent)
        os.close(fd)
        shutil.copy2(path, backup)
    fd, temporary = tempfile.mkstemp(prefix=".caseagent-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            json.dump(data, out, ensure_ascii=False, indent=2)
            out.write("\n")
        # Do not overwrite a concurrent edit observed during preparation.
        if (path.read_bytes() if path.exists() else None) != original:
            raise ValueError("Configuration changed during setup; retry after review")
        if original is not None:
            shutil.copymode(path, temporary)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return "Configured " + str(path) + ("; backup: " + backup if backup else "") + "; enable in client and check connection"

def check(token, opener=None):
    if not token or token == "TOKEN_PLACEHOLDER":
        raise ValueError("Register and create your personal token first")
    opener = opener or build_opener(NoRedirect())
    def rpc(method, params, rid=None):
        body = {"jsonrpc": "2.0", "method": method}
        if rid is not None:
            body["id"] = rid
        if params is not None:
            body["params"] = params
        req = Request(ENDPOINT, data=json.dumps(body).encode(), headers={
            "Content-Type": "application/json", "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": "2025-06-18", "Authorization": "Bearer " + token})
        with opener.open(req, timeout=30) as response:
            raw = response.read(1048577)
        if rid is None:
            return {}
        if len(raw) > 1048576:
            raise ValueError("Unexpected oversized response")
        result = json.loads(raw)
        if not isinstance(result, dict) or "error" in result or result.get("id") != rid:
            raise ValueError("MCP request failed; inspect server status without exposing credentials")
        return result.get("result", {})
    init = rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
               "clientInfo": {"name": "caseagent-installer", "version": "1.0.0"}}, 1)
    if init.get("protocolVersion") != "2025-06-18":
        raise ValueError("Unsupported server protocol version")
    rpc("notifications/initialized", None)
    result = rpc("tools/list", {}, 2)
    names = [t.get("name") for t in result.get("tools", []) if isinstance(t, dict)]
    if not {"search_projects", "detail_projects"}.issubset(names):
        raise ValueError("Connected but project tools unavailable; check account permissions")
    return {"connected": True, "tools": names, "caseQueriesExecuted": 0}

def main():
    parser = argparse.ArgumentParser(description="Register at https://caseagent.cn/login.html first; never paste tokens in chat")
    parser.add_argument("--config", help="Confirmed compatible client JSON path")
    parser.add_argument("--apply", action="store_true", help="Write configuration; default is preview")
    parser.add_argument("--check", action="store_true", help="Initialize and discover tools only")
    args = parser.parse_args()
    if args.apply and not args.config:
        parser.error("--apply requires --config")
    if not args.config and not args.check:
        parser.print_help()
        return 0
    try:
        if args.config:
            print(configure(args.config, args.apply))
        if args.check:
            token = os.environ.get("CASEAGENT_TOKEN")
            if not token:
                token = getpass.getpass("Personal token (hidden input): ")
            print(json.dumps(check(token), ensure_ascii=False))
        return 0
    except HTTPError as exc:
        print("Connection failed: HTTP", exc.code, "(401 token; 403 permissions; 429 quota/rate; 404 endpoint). No automatic retry.")
    except (URLError, OSError):
        print("Network or file access failed; check connectivity and permissions. Credentials were not printed.")
    except (ValueError, EOFError) as exc:
        # JSON errors and raw server bodies can contain sensitive data; suppress details.
        print("Setup/check failed. Verify JSON format, existing caseagent conflicts, personal token and server protocol; no credentials printed.")
    return 1

if __name__ == "__main__":
    raise SystemExit(main())
