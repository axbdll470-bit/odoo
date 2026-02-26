#!/usr/bin/env python3
# Writes diagnostic NDJSON to .cursor/debug-e5274b.log for loyalty_program visibility debug.
# Run from project root after Odoo is up and after "Update Apps List" in the UI.

import json
import subprocess
import sys
import time

LOG_PATH = ".cursor/debug-e5274b.log"
MODULE_LOAD_LOG = "addons/loyalty_program/debug_load.ndjson"
SHELL_CODE = """
import json, time
import odoo.modules as _modules
mods = env['ir.module.module'].search([('name', '=', 'loyalty_program')])
m = mods[0] if mods else None
addons_path = str(odoo.tools.config.get('addons_path', ''))
manifests = list(_modules.Manifest.all_addon_manifests())
has_in_manifest = any(getattr(x, 'name', None) == 'loyalty_program' for x in manifests)
print(json.dumps({"sessionId":"e5274b","location":"diagnostic","message":"db_and_manifest","data":{"module_state": m.state if m else "NOT_IN_DB","application": getattr(m, "application", None) if m else None, "addons_path": addons_path, "in_manifest_list": has_in_manifest},"timestamp":int(time.time()*1000),"hypothesisId":"H2"}))
"""

def main():
    base = "/Users/husseinghazala/samxodoocu"
    log_full = base + "/" + LOG_PATH
    module_log = base + "/" + MODULE_LOAD_LOG
    with open(log_full, "a") as f:
        try:
            with open(module_log) as mf:
                for line in mf:
                    line = line.strip()
                    if line:
                        f.write(line + "\n")
        except FileNotFoundError:
            pass
    cmd = [
        "docker", "compose", "-f", "docker-compose.local.yml", "exec", "-T", "web",
        "odoo", "shell", "-d", "live", "--db_host=db", "--db_user=odoo", "--db_password=odoo_local_dev", "--no-http",
    ]
    try:
        result = subprocess.run(
            cmd,
            input=SHELL_CODE.strip(),
            capture_output=True,
            text=True,
            cwd="/Users/husseinghazala/samxodoocu",
            timeout=60,
        )
        out = (result.stdout or "").strip()
        err = (result.stderr or "").strip()
        if result.returncode != 0:
            line = json.dumps({"sessionId": "e5274b", "location": "diagnostic", "message": "shell_error", "data": {"returncode": result.returncode, "stderr": err[:500]}, "timestamp": int(time.time() * 1000), "hypothesisId": "H2"}) + "\n"
        elif out:
            line = out + "\n" if not out.endswith("\n") else out
        else:
            line = json.dumps({"sessionId": "e5274b", "location": "diagnostic", "message": "no_stdout", "data": {"stderr": err[:500]}, "timestamp": int(time.time() * 1000), "hypothesisId": "H2"}) + "\n"
        with open(log_full, "a") as f:
            f.write(line)
        print("Diagnostic written to", log_full)
    except Exception as e:
        line = json.dumps({"sessionId": "e5274b", "location": "diagnostic", "message": "script_error", "data": {"error": str(e)}, "timestamp": int(time.time() * 1000), "hypothesisId": "H2"}) + "\n"
        with open(log_full, "a") as f:
            f.write(line)
        print("Error:", e, file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
