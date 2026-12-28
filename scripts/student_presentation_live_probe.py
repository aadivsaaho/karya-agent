"""One bounded, synthetic native-Telugu student presentation provider probe."""
import io,json,os
from urllib.request import build_opener, HTTPRedirectHandler
import sarvam
from presentation_contract import student_presentation_contract, student_presentation_issues

GOAL="మా కాలేజీ సౌరశక్తి ప్రాజెక్ట్ ప్రెజెంటేషన్ డిసెంబర్ 29 ఉదయం 10 గంటలకు ఉంది. ముగ్గురు విద్యార్థులు, ఐదు స్లైడ్లు, ₹500 గరిష్ఠ బడ్జెట్. ప్రెజెంటేషన్ వ్యవధి నిర్ధారించలేదు. స్లైడ్ రూపురేఖలు, బృంద బాధ్యతలు, చివరి తనిఖీ జాబితా ఇవ్వండి."
LANG="te-IN"
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise RuntimeError("Unexpected redirect; no retry")
def main():
    spec=student_presentation_contract(GOAL)
    assert spec=={"slides":5,"members":3,"duration_unprovided":True}
    key=os.environ.get("SARVAM_API_KEY")
    assert key,"Missing existing secret"
    count=0;captured=None
    opener=build_opener(NoRedirect())
    def open_fn(req,timeout):
        nonlocal count,captured
        assert count==0 and req.full_url==sarvam.ENDPOINT
        count+=1
        with opener.open(req,timeout=timeout) as result:
            captured=result.read(128001)
        return io.BytesIO(captured)
    try:
        actions=sarvam.plan(GOAL,key,open_fn=open_fn,output_language=LANG)
        assert count==1
        print(json.dumps({"status":"accepted","attempted":count,"language":LANG,"goal":GOAL,"outputs":[{"title":a.title,"content":a.content,"caveat":a.caveat,"issues":student_presentation_issues(a.content,spec)} for a in actions]},ensure_ascii=False))
    except sarvam.SarvamError as exc:
        evidence=[]
        if captured and len(captured)<=128000:
            try:
                parsed=sarvam.strict_loads(captured)
                rows=sarvam.strict_loads(parsed["choices"][0]["message"]["content"])["candidates"]
                for row in rows[:2]:
                    content=row.get("content","")
                    if isinstance(content,str):evidence.append({"title":str(row.get("title",""))[:100],"content":content[:2600],"caveat":str(row.get("caveat",""))[:240],"issues":student_presentation_issues(content,spec)})
            except (KeyError,TypeError,ValueError,IndexError):pass
        print(json.dumps({"status":"rejected","attempted":count,"language":LANG,"goal":GOAL,"diagnostics":exc.diagnostics,"outputs":evidence},ensure_ascii=False))
        raise SystemExit("One synthetic call complete; no retry.")
if __name__=="__main__":main()
