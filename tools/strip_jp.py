"""Export only the English field of local reviewed records. Keep IDs stable."""
import json
import re
from disc import WORK

def export():
    records = json.loads((WORK/"source/preview.json").read_text(encoding="utf8"))
    from build import GROUPS
    for name, group in GROUPS:
        path = WORK / "translation/en" / (group+".en.json")
        keys = json.loads(path.read_text(encoding="utf8"))
        rows = {r["id"]:r["en"] for r in records if r["file"] == name and r["id"] in keys}
        if any(re.search("[ぁ-ヿ一-鿿]", value) for value in rows.values()):
            raise ValueError(f"Unexpected source characters in {name}")
        if json.loads(path.read_text(encoding="utf8")) != rows:
            raise ValueError(f"Working text differs from the verified build for {name}")
        print(name,len(rows),"English rows checked")
        path.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n",encoding="utf8")

if __name__ == "__main__":
    export()
