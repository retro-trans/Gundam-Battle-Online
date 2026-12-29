"""Check measured pixel budgets for the Stage 1 map and alert box."""
import json
import re
from battle_font import metrics
from disc import WORK


def check():
    for group, budget in [('map', 91), ('fleets', 196), ('alerts', 352)]:
        widths = metrics(20 if group == "fleets" else 18)
        rows = json.loads((WORK / 'translation/en' / (group + '.en.json')).read_text(encoding='utf8'))
        results = []
        for key, text in rows.items():
            if group == 'map' and not 0x20e4c <= int(key, 16) <= 0x20f60:
                continue
            if group == 'fleets' and not 0x21124 <= int(key, 16) <= 0x21168:
                continue
            # Sample wider numbered units and three-digit variable counts.
            visible = re.sub(r'%c\d', '', text.replace('%s', '#2'))
            for line in re.sub(r'%x\d|%d', '888', visible).splitlines():
                pixels = sum(widths[ord(c)-32] for c in line)
                if pixels > budget:
                    raise ValueError(f'{group} {key} needs {pixels}px, available {budget}px')
                results.append((pixels, key))
        print(group, len(results), 'lines, widest', max(results), 'budget', budget)


if __name__ == '__main__':
    check()
