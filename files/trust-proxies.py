"""Make Home Assistant trust the ingress controller as a reverse proxy.

Home Assistant keeps its HTTP settings in <config>/.storage/http and ignores an
`http:` block in configuration.yaml, so they are written here before it starts.
Only use_x_forwarded_for and trusted_proxies are changed on an existing file.
"""

import json
import os
import sys
from datetime import datetime, timezone
from ipaddress import ip_network

path = os.path.join(sys.argv[1], ".storage", "http")
proxies = [str(ip_network(p)) for p in json.loads(os.environ["TRUSTED_PROXIES"])]

if os.path.exists(path):
    with open(path) as f:
        store = json.load(f)
else:
    store = {
        "version": 3,
        "minor_version": 2,
        "key": "http",
        "data": {
            "stable": {
                "server_port": 8123,
                "ssl_peer_certificate_remote": False,
                "cors_allowed_origins": ["https://cast.home-assistant.io"],
                "login_attempts_threshold": -1,
                "ip_ban_enabled": True,
                "ssl_profile": "intermediate_v6",
                "use_x_frame_options": True,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "error": None,
                "error_message": None,
            },
            "pending": None,
            "yaml_migration_done": False,
        },
    }

data = store["data"]
# Version 1 files hold the settings directly; later ones have stable and pending.
slots = [data["stable"], data.get("pending")] if "stable" in data else [data]
changed = not os.path.exists(path)
for slot in slots:
    if slot is None:
        continue
    current = slot.get("trusted_proxies") or []
    wanted = current + [p for p in proxies if p not in current]
    if slot.get("use_x_forwarded_for") is not True or wanted != current:
        slot["use_x_forwarded_for"] = True
        slot["trusted_proxies"] = wanted
        changed = True

if not changed:
    print("Trusted proxies already set")
    sys.exit()

os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path + ".tmp", "w") as f:
    json.dump(store, f, indent=2)
os.chmod(path + ".tmp", 0o600)
os.replace(path + ".tmp", path)
print("Trusted proxies set:", ", ".join(proxies))
