#!/usr/bin/env python3
"""Fail closed when automated downloads produce incomplete or malformed artifacts."""
from pathlib import Path
import ipaddress
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
RULES = ROOT / "rules"
ICONS = ROOT / "assets" / "icons"
ZSTD_MAGIC = b"\x28\xb5\x2f\xfd"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
DOMAIN_RE = re.compile(r"^(?:\+\.)?[a-z0-9_](?:[a-z0-9_.-]*[a-z0-9_])?$", re.I)

# Deliberately conservative regression floors, not exact counts. They catch an
# empty response, an HTML error page, or a severely truncated upstream file
# while allowing the upstream lists to grow or shrink normally.
MINIMUMS = {
    "ai-services.domain.list": 150,
    "apple.domain.list": 1000,
    "bahamut.domain.list": 3,
    "category-speedtest.domain.list": 200,
    "custom_direct.domain.list": 600,
    "custom_proxy.domain.list": 16,
    "dev.domain.list": 40,
    "direct-all.domain.list": 90000,
    "direct-all.ip.list": 4000,
    "game-platforms.domain.list": 800,
    "gfw.domain.list": 3000,
    "github-all.domain.list": 90,
    "global-streaming.domain.list": 1500,
    "global-streaming.ip.list": 80,
    "google-all.domain.list": 700,
    "google-all.ip.list": 5000,
    "instant-messaging.domain.list": 100,
    "instant-messaging.ip.list": 8,
    "microsoft.domain.list": 500,
    "paypal.domain.list": 150,
    "social-media.domain.list": 400,
    "social-media.ip.list": 100,
    "spotify.domain.list": 20,
    "tiktok.domain.list": 30,
}

errors = []


def check(condition, message):
    if not condition:
        errors.append(message)


for path in sorted(RULES.glob("*.list")):
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    check(len(lines) >= MINIMUMS.get(path.name, 1),
          f"{path.name}: only {len(lines)} entries")
    check(path.read_bytes().endswith(b"\n"), f"{path.name}: missing final newline")
    if path.name.endswith(".ip.list"):
        for line in lines:
            try:
                ipaddress.ip_network(line, strict=False)
            except ValueError:
                errors.append(f"{path.name}: invalid CIDR {line!r}")
                break
    elif path.name.endswith(".domain.list"):
        for line in lines:
            if not DOMAIN_RE.fullmatch(line):
                errors.append(f"{path.name}: invalid domain pattern {line!r}")
                break

for path in sorted(RULES.glob("*.list")):
    output = path.with_name(
        path.name.replace(".domain.list", ".mrs").replace(".ip.list", "-ip.mrs")
    )
    check(output.exists(), f"missing generated artifact {output.name}")
    if output.exists():
        data = output.read_bytes()
        check(len(data) > 16 and data.startswith(ZSTD_MAGIC), f"{output.name}: not a Zstandard MRS")

for path in sorted(ICONS.glob("*.png")):
    data = path.read_bytes()
    check(data.startswith(PNG_MAGIC) and len(data) > 100, f"{path.name}: invalid PNG")
check(len(list(ICONS.glob("*.png"))) >= 22, "too few icon files")

if errors:
    for error in errors[:50]:
        print(f"::error::{error}", file=sys.stderr)
    raise SystemExit(1)

print(f"Validated {len(MINIMUMS)} rule lists/MRS pairs and {len(list(ICONS.glob('*.png')))} PNG icons.")
