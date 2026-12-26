"""One approved, synthetic, dynamic end-to-end HTTP route proof. No speech."""
import json, os, tempfile, threading
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from unittest.mock import patch
from engine import digest, verify_chain
from server import make_server
from scripts.agenda_blocks import verify_agenda_minutes
from scripts.structured_workshop import demo_workshop, UserReviewedWorkshop

FACTS = {"day":"Tuesday","headcount":24,"duration":60,"free_budget":True,
         "unknown_venue":True,"confirmed":True,"language":"te-IN"}
GOAL = "మంగళవారం 24 మందికి 60 నిమిషాల ఉచిత వర్క్‌షాప్ అజెండా. వేదిక ఇంకా ఖరారు కాలేదు."

def proof():
    reviewed = UserReviewedWorkshop.from_request(FACTS)
    assert not reviewed.goal_conflicts(GOAL)
    with tempfile.TemporaryDirectory(prefix="karya-route-") as folder:
        server = make_server(0, Path(folder))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = "http://127.0.0.1:" + str(server.server_address[1])
        def post(path, data):
            request = Request(base+path, json.dumps(data).encode(), {"Content-Type":"application/json"})
            try:
                with urlopen(request,timeout=100) as r: return json.load(r)
            except HTTPError as e:
                issue=json.load(e)
                print("HTTP",e.code,issue.get("error"),json.dumps(issue.get("diagnostics",{}),sort_keys=True))
                raise
        def reject(path,data):
            try: post(path,data)
            except HTTPError as e: assert e.code==400
            else: raise AssertionError("Expected rejection")
        def get(path):
            with urlopen(base+path,timeout=10) as r: return r.read()
        def calls():
            with server.store.connect() as c:
                return c.execute("SELECT COALESCE(SUM(count),0) FROM calls").fetchone()[0]
        try:
            payload={"goal":GOAL,"mode":"live","intent_source":"text","workshop_review":FACTS}
            reject("/api/plan",{**payload,"workshop_review":{**FACTS,"confirmed":False}})
            reject("/api/plan",{**payload,"workshop_review":{**FACTS,"headcount":15}})
            assert calls()==0
            print("PASS: invalid and contradictory input rejected before API")
            plan=post("/api/plan",payload)
            assert calls()==1 and plan["mode"]=="live" and plan["receipt"] is None
            assert plan["events"][0]["meta"]["workshop_review"]==FACTS
            agenda=next(x for x in plan["options"] if x["tool"]=="markdown")
            checklist=next(x for x in plan["options"] if x["tool"]=="checklist")
            for option in (agenda,checklist): assert reviewed.header() in option["content"]
            ok,timing=verify_agenda_minutes(agenda["content"],60)
            assert ok and timing["minutes_sum"]==60
            print("PASS: reviewed facts, generated agenda and checklist",json.dumps(timing))
            approval={"run":plan["id"],"action":agenda["id"]}
            reject("/api/execute",{**approval,"approve":False})
            assert not list(Path(folder).glob("*.md"))
            done=post("/api/execute",{**approval,"approve":True})
            assert done["valid_chain"] and verify_chain(done["events"],done["head"])
            raw=get(done["receipt"]["download"])
            assert raw==agenda["content"].encode() and digest(raw)==done["receipt"]["sha256"]
            audit=json.loads(get("/api/audit/"+plan["id"]))
            assert verify_chain(audit["events"],audit["head"]) and audit["receipt"]==done["receipt"]
            assert calls()==1
            print("PASS: explicit approval, actual file bytes, SHA-256 and independent audit; call count=1")
        finally:
            server.shutdown();server.server_close();thread.join(timeout=3)

if __name__=="__main__":
    import sys
    if sys.argv[1:]==["--offline"]:
        with patch.dict(os.environ,{"SARVAM_API_KEY":"fake","KARYA_MAX_CALLS_PER_DAY":"1"}),patch("scripts.structured_workshop.request_workshop",side_effect=lambda r,key,goal:demo_workshop(r)) as demo:
            proof();demo.assert_called_once()
        print("OFFLINE MOCK ONLY")
    elif sys.argv[1:]==["--live"] and os.getenv("KARYA_APPROVE_REVIEWED_ROUTE")=="once-9d5fa273" and os.getenv("SARVAM_API_KEY") and os.getenv("KARYA_MAX_CALLS_PER_DAY")=="1":
        proof()
        print("LIVE 105B ROUTE PASS: one call, no retries")
    else:
        raise SystemExit("NOT RUN: exact approval, cap and key required")
