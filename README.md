# Explicando a Bolsa — pipeline de produção

Pipeline para produzir vídeos "Todo tipo de X explicado em N minutos" (pt-BR, 1920x1080).

## Estado
- [x] Cliente DarkPlanner (`pipeline/darkplanner.py`): vozes, geração, status, download de áudio + SRTs
- [ ] Análise do vídeo de referência e dos agentes (aguardando anexos)
- [ ] Roteiro estruturado, prompts de imagem, geração de imagens (Flow)
- [ ] Montagem (ffmpeg), thumbnail, texto de publicação

## Uso
```bash
pip install -r requirements.txt
export DARKPLANNER_API_KEY=dpk_...
python scripts/listar_vozes.py
```
