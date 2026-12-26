"""Narrow agenda time-block parser used by synthetic quality checks.

Accept conventional bullets, numbered lists and tables; do not guess from
arbitrary prose, ranges, total rows or multiple durations in one line. Counts
and sums are diagnostics, not a general semantic correctness guarantee.
"""
import re
import unicodedata

WORDS = {
 "five":5,"ten":10,"fifteen":15,"twenty":20,"twenty-five":25,"twenty five":25,"thirty":30,"thirty-five":35,"thirty five":35,"forty":40,"forty-five":45,"forty five":45,
 "ఐదు":5,"అయిదు":5,"పది":10,"పదిహేను":15,"ఇరవై":20,"ఇరవై ఐదు":25,"ముప్పై":30,"ముప్పై ఐదు":35,"నలభై":40,"నలభై ఐదు":45,
 "पाँच":5,"पांच":5,"दस":10,"पंद्रह":15,"पन्द्रह":15,"बीस":20,"पच्चीस":25,"तीस":30,"पैंतीस":35,"चालीस":40,"पैंतालीस":45,
}
UNITS=r"(?:minutes?|mins?|నిమిష(?:ాలు|ాల|ం|ా|ల)?|मिनट(?:ों)?|मिनिट)"
NUM=r"(?:\d{1,3}|"+"|".join(re.escape(w) for w in sorted(WORDS,key=len,reverse=True))+r")"
DURATION=re.compile(r"(?<![\w])("+NUM+r")\s*"+UNITS+r"(?![\w])",re.I)
ROW=re.compile(r"^\s*(?:[-*+•–—]\s+|\d+[.)]\s+|\|)")
TOTAL=re.compile(r"\b(?:total|duration|overall|sum)\b|మొత్తం|వ్యవధి|\bकुल\b|अवधि",re.I)
RANGE=re.compile(r"\d+\s*[-–—]\s*\d+\s*"+UNITS,re.I)

def normalize(s):
    return "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c
                   for c in unicodedata.normalize("NFC",s).casefold()
                   if c not in ("\u200c","\u200d"))

def agenda_block_minutes(text):
    values=[]
    for row in normalize(text).splitlines():
        if not ROW.match(row) or TOTAL.search(row) or RANGE.search(row):
            continue
        clean=ROW.sub("",row,count=1).replace("**","").replace("__","").replace("`","")
        hits=list(DURATION.finditer(clean))
        if len(hits)!=1:
            continue
        hit=hits[0]
        activity=clean[:hit.start()]+clean[hit.end():]
        if not re.search(r"[^\W\d_]",activity):continue
        token=hit.group(1)
        value=int(token) if token.isdecimal() else WORDS[token]
        if not 1<=value<=60:continue
        values.append(value)
    return values

def verify_agenda_minutes(text,expected=45):
    blocks=agenda_block_minutes(text)
    return len(blocks)>=3 and sum(blocks)==expected, {"blocks":len(blocks),"minutes_sum":sum(blocks)}
