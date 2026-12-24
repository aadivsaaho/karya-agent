"""Independently verify exported KARYA audit JSON and optional artifact."""
import argparse, json
from pathlib import Path
from engine import verify_chain, digest
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("audit",type=Path)
p.add_argument("--trusted-head",help="A separately retained expected SHA-256 chain head")
p.add_argument("--artifact",type=Path,help="Optional generated artifact to verify bytes")
a=p.parse_args()
d=json.loads(a.audit.read_text())
ok=verify_chain(d["events"],a.trusted_head or d["head"])
print("Chain:", "MATCH" if ok else "INVALID")
if not a.trusted_head: print("Note: self-contained check only, not externally anchored.")
if a.artifact:
    receipt=d.get("receipt")
    artifact_ok=bool(receipt and digest(a.artifact.read_bytes())==receipt["sha256"])
    print("Artifact:","MATCH" if artifact_ok else "INVALID")
    ok=ok and artifact_ok
raise SystemExit(0 if ok else 1)
