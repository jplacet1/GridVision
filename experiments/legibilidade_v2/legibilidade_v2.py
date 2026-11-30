# -*- coding: utf-8 -*-
"""
Legibilidade v2 (item 1 do plano de 28/11/2026 para chegar à cobertura de 50%): a CNN do recorte do visor
(experiments/legibilidade_cnn) treinada com mais rótulos, combinada com o v1.

Rótulos novos em relação a 20/11:
  - transcrição do visor (12a): "legível, é o consumo" = legível, "ilegível" = não; "outra tela" e "não é o visor"
    ficam de fora. Recortes do lote_demo6 ficam de fora.
  - revisão cega do lote_demo6 (11/11), em validação cruzada de 5 partes: cada parte é prevista por uma CNN que
    não a viu.

Regra avaliada: nega se v1 < 0,40 E nota < t, com nota = CNN ou média de v1 e CNN. Toda foto com v1 < 0,40 do
lote_demo6 está na revisão cega, então as contagens de negadas e salváveis valem para o lote inteiro.
Cobertura = Confere (67, com código de barras) + sem medidor (47) + negadas, sobre 500.

Atenção: o limiar t é escolhido nas mesmas previsões fora da parte (otimista). A prova é uma revisão cega nova.

Uso (venv_app, raiz do repositório):
    python experiments/legibilidade_v2/legibilidade_v2.py <export_revisao_cega.json> <export_transcricao.json>
Só contagens no terminal; nada de foto sai da pasta local.
"""
import json, sys
from pathlib import Path

import numpy as np
import torch
import cv2

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "experiments" / "legibilidade_cnn"))
import legibilidade_cnn as lc

PARTES, SEMENTES = 5, 3
CONFERE, SEM_MEDIDOR, LOTE = 67, 47, 500
TRANSCRICAO = lc.DADOS / "transcricao"


def tensor(img):
    """Mesmo tamanho e normalização de lc.recorte, para um recorte já pronto."""
    img = cv2.cvtColor(cv2.resize(img, (lc.LARGURA, lc.ALTURA), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
    x = torch.from_numpy(img).permute(2, 0, 1).float() / 255
    return (x - torch.tensor([0.485, 0.456, 0.406])[:, None, None]) / torch.tensor([0.229, 0.224, 0.225])[:, None, None]


def transcricao(export_json, fora):
    """[(tensor, legível)] dos recortes transcritos. shortcut: usa o recorte ampliado do kit da transcrição, com folga
    um pouco diferente da do app; refazer do detector se o v2 for para o app."""
    fotos = {f.stem: f for f in TRANSCRICAO.glob("fotos/parte*/*.png")}
    saida = []
    for t in json.load(open(export_json, encoding="utf-8")):
        sit = next((r["value"]["choices"][0] for r in t["result"] if r["from_name"] == "situacao"), None)
        foto = t["nome"] + ".jpg"
        if sit not in ("legível, é o consumo", "ilegível") or t["nome"] not in fotos or foto in fora:
            continue
        saida.append((tensor(cv2.imread(str(fotos[t["nome"]]))), sit.startswith("legível")))
    return saida


def prever(redes, X):
    with torch.inference_mode():
        return np.mean([torch.sigmoid(r(X)).squeeze(1).numpy() for r in redes], axis=0)


def curva(nota, v1, y):
    print("  t      negadas  salváveis  %salv  cobertura")
    for t in (0.02, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50):
        n = (v1 < 0.40) & (nota < t)
        k, s = int(n.sum()), int((n & y).sum())
        cob = (CONFERE + SEM_MEDIDOR + k) / LOTE
        print(f"  {t:.2f}  {k:7d}  {s:9d}  {100 * s / max(k, 1):5.1f}  {100 * cob:8.1f}%")


def main():
    if not lc.pl.MODELO_REAL:
        sys.exit("precisa do modelo real (detector)")
    torch.set_num_threads(8)
    pv = lc.prova(sys.argv[1])
    lote6 = {p.name for p in (lc.LOTE6 / "fotos").iterdir()}
    base = [(lc.recorte(c), l) for c, l in lc.treino()]
    tr = transcricao(sys.argv[2], lote6)
    print(f"treino base {len(base)}, transcrição {len(tr)} ({sum(l for _, l in tr)} legíveis), prova {len(pv)}")
    Xb = torch.stack([x for x, _ in base + tr]); yb = torch.tensor([float(l) for _, l in base + tr])
    Xp = torch.stack([lc.recorte(c) for c, _, _ in pv]); yp = np.array([l for _, l, _ in pv]); v1 = np.array([p for _, _, p in pv])

    # A: só os rótulos de fora da revisão cega (compara com os 0,859 de 20/11, que não tinham a transcrição)
    a = prever([lc.treinar(Xb, yb, s) for s in range(SEMENTES)], Xp)
    # B: mais 4 das 5 partes da revisão cega, prevendo a parte que ficou de fora
    rng = np.random.default_rng(1128)
    parte = np.empty(len(pv), int)
    for cls in (True, False):  # partes estratificadas por legível
        idx = rng.permutation(np.where(yp == cls)[0]); parte[idx] = np.arange(len(idx)) % PARTES
    b = np.zeros(len(pv))
    for k in range(PARTES):
        dentro = torch.from_numpy(parte != k)
        X = torch.cat([Xb, Xp[dentro]]); y = torch.cat([yb, torch.from_numpy(yp[parte != k].astype(np.float32))])
        b[parte == k] = prever([lc.treinar(X, y, s) for s in range(SEMENTES)], Xp[parte == k])
        print(f"  parte {k + 1}/{PARTES} pronta", flush=True)

    for nome, nota in (("v1 sozinho", v1), ("CNN A", a), ("CNN B", b), ("média v1 + A", (v1 + a) / 2),
                       ("média v1 + B", (v1 + b) / 2)):
        print(f"\n{nome}: AUC {lc.auc(nota, yp):.3f}")
        curva(nota, v1, yp)
    json.dump({"v1": v1.tolist(), "a": a.tolist(), "b": b.tolist(), "legivel": yp.tolist()},
              open(lc.DADOS / "passes_extras" / "legibilidade_v2_prova.json", "w"))


if __name__ == "__main__":
    main()
