import json
from pathlib import Path
D=Path(__file__).resolve().parents[1]/"dataset"
r=json.loads((D/"restaurants.json").read_text());d=json.loads((D/"dishes.json").read_text());i=json.loads((D/"intents.json").read_text())
assert len(r)==120 and len(d)==3000 and len(i)==40
assert len({x["id"] for x in r})==120 and len({x["id"] for x in d})==3000
assert all(x["restaurant_id"] in {a["id"] for a in r} for x in d)
print(f"Dataset checks passed: {len(r)} restaurants, {len(d)} dishes, {len(i)} intents")
for x in i:print(f'{x["id"]:02d}: {x["text"]} | expected={json.dumps(x["expect"])}')
print("Note: this validates the dataset and lists expected behaviors; it is not automated LLM response scoring yet.")
