# -*- coding: utf-8 -*-
"""
Varredura de parâmetros do OCR (RapidOCR/ONNX) com o pipeline do app, sem editar src/ (30/11/2026).

Muda os parâmetros do detector de texto (Det.thresh, Det.box_thresh, Det.unclip_ratio, dilatação) e a ampliação
(foto inteira ou só o recorte do visor). Gabarito: decisões do analista na validação, as mesmas da análise de
erros (experiments/analise_erros). Mede Confere, Confere errado (foto ilegível para o analista ou leitura
diferente da dele) e em quantas fotos legíveis a leitura certa aparece entre os candidatos do visor.

Uso (venv_app, raiz do repositório):
    python experiments/ocr_parametros/varrer_ocr.py [<config> ...]     (sem argumento: todas)
A prova fora da escolha é prova_lote6.py. Só contagens no terminal.
"""
import sys, time, json
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "experiments" / "analise_erros"))
_argv = sys.argv[1:]; sys.argv = sys.argv[:1]
import analise_erros as a
pl, m = a.pl, a.m
import rapidocr

ORIG_RAPID = rapidocr.RapidOCR
ORIG_PASSES = m._passes
BASE = {"Det.thresh": 0.3, "Det.box_thresh": 0.6, "Det.unclip_ratio": 1.5}

CONFIGS = {
    "base": {},
    "box0,5": {"Det.box_thresh": 0.5},
    "box0,4": {"Det.box_thresh": 0.4},
    "thresh0,2": {"Det.thresh": 0.2},
    "thresh0,2_box0,4": {"Det.thresh": 0.2, "Det.box_thresh": 0.4},
    "unclip1,8": {"Det.unclip_ratio": 1.8},
    "unclip2,0": {"Det.unclip_ratio": 2.0},
    "unclip1,3": {"Det.unclip_ratio": 1.3},
    "dilatacao": {"Det.use_dilation": True},
    "amplia1,5": {"_fator": 1.5},
    "amplia2,5": {"_fator": 2.5},
    "visor3x": {"_fator_visor": 3.0},
    "visor1,5x": {"_fator_visor": 1.5},
}


def aplicar(cfg):
    det = {k: v for k, v in cfg.items() if not k.startswith("_")}
    rapidocr.RapidOCR = lambda params: ORIG_RAPID(params={**params, **det})
    m._ocrs_onnx = None
    m._carregar()
    m.FATOR_AMPLIACAO = cfg.get("_fator", 2.0)
    fv = cfg.get("_fator_visor")
    if fv is None:
        m._passes = ORIG_PASSES
        return

    def passes(img, visor, placa):  # mesma lógica de extracao._passes, com ampliação própria no recorte do visor
        saida = []
        for ocr in m._ocrs_onnx.values():
            saida.append(("foto", m._ler_textos(img, ocr=ocr)))
            for regiao, caixa in (("visor", visor), ("placa", placa)):
                if caixa is not None:
                    r, x0, y0 = m._recorte(img, caixa)
                    if r.size:
                        m.FATOR_AMPLIACAO = fv if regiao == "visor" else 2.0
                        try:
                            saida.append((regiao, m._ler_textos(r, x0, y0, ocr=ocr)))
                        finally:
                            m.FATOR_AMPLIACAO = 2.0
        return saida
    m._passes = passes


def medir(hist):
    conf = erro = cand = cand_vis = 0
    t0 = time.time()
    for h in hist:
        inf = (h.numero_informado, h.leitura_informada) if h.leitura_informada or h.numero_informado else None
        ext = pl.extrair(h.caminho, inf)
        st = pl.decidir(ext, inf)[0]
        if a.legivel(h):
            verdade = m.normalizar_leitura(h.leitura_final)
            tem, cands = a.candidatos_leitura(h.caminho)
            cand += any(c[0] == verdade for c in cands)
        if st == pl.CONFERE:
            ok = a.legivel(h) and ext.leitura == m.normalizar_leitura(h.leitura_final)
            conf += ok; erro += not ok
    return dict(confere=conf, erro=erro, leitura_certa_nos_candidatos=cand, s_por_foto=round((time.time() - t0) / len(hist), 2))


if __name__ == "__main__":
    hist = a.historico_validacao()
    print(f"{len(hist)} fotos, {sum(a.legivel(h) for h in hist)} legíveis", flush=True)
    for nome in (_argv or CONFIGS):
        aplicar(CONFIGS[nome])
        print(nome, json.dumps(medir(hist), ensure_ascii=False), flush=True)
