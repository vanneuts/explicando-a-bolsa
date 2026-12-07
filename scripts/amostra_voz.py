"""Gera uma amostra curta de narração com cada voz pt-BR candidata (gasta 1 crédito por voz)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline.darkplanner import DarkPlanner

TEXTO = ("Todo tipo de investimento na bolsa de valores explicado em dez minutos. "
         "<break time=\"0.5s\"/> Primeiro, as ações: pedaços de empresas que você pode comprar.")
dp = DarkPlanner()
ids = sys.argv[1:]
if not ids:
    sys.exit("uso: amostra_voz.py <voice_id> [<voice_id> ...]")
for vid in ids:
    r = dp.narrate(TEXTO, vid, Path("output/amostras") / vid, subtitle_words=6)
    print(vid, r.audio, r.srt, r.srt_palavra, r.srt_tempo)
