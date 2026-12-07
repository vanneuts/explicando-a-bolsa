"""Lista vozes pt-BR do DarkPlanner:  python scripts/listar_vozes.py [--todas]"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
from pipeline.darkplanner import DarkPlanner

dp = DarkPlanner()
vs = dp.voices() if "--todas" in sys.argv else dp.voices_ptbr()
for v in vs:
    print(f"{v['id']}  {v['name']}  ({v['gender']})  {v.get('preview_url','')}")
print(f"\n{len(vs)} vozes | uso: {dp.usage()}")
