# -*- coding: utf-8 -*-
"""
Legibilidade: boosting, regularização do v1 e v1 regularizado junto com a CNN (30/11/2026).

Treino: as 153 fotos do v1 (validação anotada + lote_demo2 + lote_demo3), sinais em cache.
Prova: revisão cega do lote_demo6 (225 fotos), que nenhum modelo daqui viu. Os sinais do v1 nessas fotos são
calculados uma vez (OCR ONNX) e ficam em <gridvision_dados>/passes_extras/boosting_sinais_lote6.json.
A CNN não é retreinada: usa as previsões fora da amostra de legibilidade_v2.py (legibilidade_v2_prova.json).

Atenção: a escolha de C e dos cortes olha a própria prova (otimista). Para entrar no app falta revisão cega nova.

Uso (venv_app, raiz do repositório):
    python experiments/legibilidade_v2/boosting_regularizacao.py <export_revisao_cega.json>
Só contagens no terminal.
"""
import json, sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "experiments" / "legibilidade"))
sys.path.insert(0, str(RAIZ / "experiments" / "legibilidade_cnn"))
import legibilidade_v1 as v1m
import legibilidade_cnn as lc
from gridvision import extracao as ex
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict

DADOS = lc.DADOS
CONFERE, SEM_MEDIDOR, LOTE = 67, 47, 500   # lote_demo6, como em legibilidade_v2.py


def sinais_prova(pv):
    import cv2
    arq = DADOS / "passes_extras" / "boosting_sinais_lote6.json"
    cache = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}
    if any(c.name not in cache for c, _, _ in pv):
        ex._carregar()
        for c, _, _ in pv:
            if c.name not in cache:
                img = cv2.imread(str(c)); melhor = ex.detectar(img)
                s = ex.sinais_legibilidade(img, melhor)
                visor = melhor.get("visor", (None, 0))[0]; placa = melhor.get("placa", (None, 0))[0]
                s.update(ex.sinais_ocr(ex._passes(img, visor, placa), visor, placa))
                cache[c.name] = s
        arq.write_text(json.dumps(cache), encoding="utf-8")
    return cache


def negadas(p, y, alvo=0.05, v1=None):
    """Maior número de negadas com no máximo `alvo` de legíveis; com v1, só nega se v1 < 0,40 (regra da v2)."""
    melhor = (0, 0)
    for t in np.unique(p):
        neg = p <= t if v1 is None else (v1 < 0.40) & (p <= t)
        if y[neg].sum() <= alvo * max(neg.sum(), 1):
            melhor = max(melhor, (int(neg.sum()), int(y[neg].sum())))
    return melhor


def main():
    gab = v1m.gabarito(DADOS)
    sinais = v1m.extrair_sinais(DADOS, gab)
    pv = lc.prova(sys.argv[1])
    s6 = sinais_prova(pv)
    v0 = json.load(open(RAIZ / "src" / "gridvision" / "legibilidade_v0.json", encoding="utf-8"))
    nomes = list(v0["sinais"]) + v1m.SINAIS_OCR
    log = set(v0["log"]) | {"ocr_max_digitos", "ocr_placa_digitos"}
    fs = list(gab)
    Xt = v1m.matriz([sinais[f] for f in fs], nomes, log); yt = np.array([gab[f][1] for f in fs])
    Xp = v1m.matriz([s6[c.name] for c, _, _ in pv], nomes, log); yp = np.array([l for _, l, _ in pv])
    p_app = np.array([p for _, _, p in pv])
    media, desvio = Xt.mean(0), Xt.std(0) + 1e-9
    Zt, Zp = (Xt - media) / desvio, (Xp - media) / desvio
    print(f"treino {len(fs)} ({int(yt.sum())} legíveis) | prova {len(pv)} ({int(yp.sum())} legíveis)")
    print(f"v1 do app: AUC prova {roc_auc_score(yp, p_app):.3f}")

    print("\n1. logística contra boosting (AUC validação cruzada no treino | AUC prova)")
    cv = StratifiedKFold(5, shuffle=True, random_state=42)
    modelos = {"logística C=0,5": LogisticRegression(C=0.5, max_iter=2000)}
    for prof in (2, 3):
        for it in (50, 150):
            modelos[f"boosting prof={prof} it={it}"] = HistGradientBoostingClassifier(
                max_depth=prof, max_iter=it, learning_rate=0.05, min_samples_leaf=10, l2_regularization=1.0, random_state=0)
    for nome, mod in modelos.items():
        pcv = cross_val_predict(mod, Zt, yt, cv=cv, method="predict_proba")[:, 1]
        p = mod.fit(Zt, yt).predict_proba(Zp)[:, 1]
        print(f"  {nome:26} {roc_auc_score(yt, pcv):.3f} | {roc_auc_score(yp, p):.3f}")

    print("\n2. regularização da logística (C) — validação cruzada média de 5 sementes | AUC prova")
    for C in (0.01, 0.03, 0.1, 0.3, 0.5, 1, 3, 10):
        mod = LogisticRegression(C=C, max_iter=5000)
        pcv = np.mean([cross_val_predict(mod, Zt, yt, cv=StratifiedKFold(5, shuffle=True, random_state=s),
                                         method="predict_proba")[:, 1] for s in range(5)], 0)
        print(f"  C={C:<5} {roc_auc_score(yt, pcv):.3f} | {roc_auc_score(yp, mod.fit(Zt, yt).predict_proba(Zp)[:, 1]):.3f}")

    print("\n3. v1 junto com a CNN (média), regra da v2 — AUC | negadas (salváveis) e cobertura com <=5% e <=10%")
    v2 = json.load(open(DADOS / "passes_extras" / "legibilidade_v2_prova.json"))
    assert np.array_equal(np.array(v2["legivel"], bool), yp) and np.allclose(v2["v1"], p_app), "ordem da prova diferente"
    c01 = LogisticRegression(C=0.1, max_iter=5000).fit(Zt, yt).predict_proba(Zp)[:, 1]
    for nv, v in (("v1 app", p_app), ("v1 C=0,1", c01)):
        for nc in ("a", "b"):
            nota = (v + np.array(v2[nc])) / 2
            linha = f"  {nv} + CNN {nc.upper()}: AUC {roc_auc_score(yp, nota):.3f}"
            for alvo in (0.05, 0.10):
                n, s = negadas(nota, yp, alvo, v)
                linha += f" | <={alvo:.0%}: {n} ({s}) {(CONFERE + SEM_MEDIDOR + n) / LOTE:.1%}"
            print(linha)


if __name__ == "__main__":
    main()
