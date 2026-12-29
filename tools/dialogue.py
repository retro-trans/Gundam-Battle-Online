"""Audit the seven voice groups of battle result dialogue, 16 variants each."""
import json
import hashlib
import sys
from disc import SOURCE, WORK

def audit():
    data = (SOURCE/"disc/DCNET_K00.BIN").read_bytes()
    english = json.loads((WORK/"translation/en/battle.en.json").read_text(encoding="utf8"))
    records = []
    for index in range(112):
        pos = 0x2100 + 80*index
        key = f"{pos:x}"
        raw = data[pos:pos+80].split(b"\0")[0]
        line = english[key]
        if len(line.encode("ascii")) >= 80 or raw.count(b"\n") != line.count("\n"):
            raise ValueError(key)
        records.append(dict(id=key, voice=index//16, variant=index%16,
                            jp=raw.decode("cp932"), en=line,
                            sha256=hashlib.sha256(raw).hexdigest(),
                            control="LF" if b"\n" in raw else "", bytes=79))
    print("Examined",len(records),"of 112. Preserved",sum(bool(row["control"]) for row in records),"line breaks.")
    print("Longest",max(len(row["en"]) for row in records),"bytes")
    if "--write" in sys.argv:
        (SOURCE/"battle.json").write_text(json.dumps(records,indent=2,ensure_ascii=False), encoding="utf8")

if __name__ == "__main__":
    audit()
