# -*- coding: utf-8 -*-
"""
Prova das configurações de varrer_ocr.py no lote_demo6 (500 fotos, fora da escolha), em um processo só.
Conta Confere e resolvidas sem analista por configuração e cruza os Confere com a revisão cega de 11/11.
A lista de Confere novos e perdidos (nomes de fotos) vai para <gridvision_dados>/passes_extras/ocr_parametros_lote6.json,
fora do Git, para a conferência à mão.

Uso (venv_app, raiz do repositório):
    python experiments/ocr_parametros/prova_lote6.py <export_revisao_cega.json> <config> ...
"""
import sys, csv, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
export, cfgs = sys.argv[1], sys.argv[2:]; sys.argv = sys.argv[:1]
import varrer_ocr as v
pl = v.pl
L6 = Path.home() / "gridvision_dados" / "lote_demo6"
fotos = pl.listar_fotos(L6 / "fotos"); inf = pl.carregar_informado(L6 / "informado.csv")
chave = {l["id"]: l["arquivo"] for l in csv.DictReader(open(L6 / "revisao_cega_chave.csv", encoding="utf-8"), delimiter=";")}
cega = {}
for t in json.load(open(export, encoding="utf-8")):
    an = [x for x in t.get("annotations", []) if not x.get("was_cancelled")]
    if an and an[-1]["result"]:
        cega[chave[Path(t["data"]["image"]).name[-7:-4]]] = an[-1]["result"][0]["value"]["choices"][0]
res = {}
for nome in ["base"] + cfgs:
    v.aplicar(v.CONFIGS[nome])
    rs = [pl._processar_ou_erro(f, inf.get(f.name)) for f in fotos]
    res[nome] = {r.arquivo for r in rs if r.status == pl.CONFERE}
    sa = sum(r.status in pl.AUTOMATICOS or r.status in pl.EXCLUIDOS for r in rs)
    ileg = [f for f in res[nome] if f in cega and not cega[f].startswith("Legível")]
    print(f"{nome}: {len(res[nome])} Confere, sem analista {sa} ({sa / 5:.1f}%), Confere em foto não legível na revisão cega: {len(ileg)}", flush=True)
saida = Path.home() / "gridvision_dados" / "passes_extras" / "ocr_parametros_lote6.json"
novos = {n: sorted(res[n] - res["base"]) for n in cfgs}
perdidos = {n: sorted(res["base"] - res[n]) for n in cfgs}
json.dump({"novos": novos, "perdidos": perdidos, "cega": {f: cega.get(f) for n in cfgs for f in novos[n]}}, open(saida, "w"), indent=1)
for n in cfgs:
    print(n, "novos", len(novos[n]), "perdidos", len(perdidos[n]), "novos na revisão cega:", {f[-12:]: cega[f] for f in novos[n] if f in cega})
print("lista em", saida)
