# -*- coding: utf-8 -*-
"""Testes da regra de decisão. Rodar da raiz do repositório: python -m unittest discover app"""
import unittest

import pipeline as pl


class TestDecidir(unittest.TestCase):
    def ext(self, leitura="42884", numero="123", confianca=0.95, tem_medidor=True):
        return pl.Extracao(tem_medidor, numero, leitura, confianca)

    def test_sem_medidor(self):
        self.assertEqual(pl.decidir(self.ext(tem_medidor=False), None)[0], pl.SEM_MEDIDOR)

    def test_ilegivel(self):
        self.assertEqual(pl.decidir(self.ext(leitura=""), ("A123", "42884"))[0], pl.ILEGIVEL)

    def test_confianca_baixa_vai_para_revisao(self):
        self.assertEqual(pl.decidir(self.ext(confianca=0.5), ("A123", "42884"))[0], pl.REVISAO)

    def test_confere_ignora_zeros_a_esquerda(self):
        self.assertEqual(pl.decidir(self.ext(leitura="042884"), ("A123", "42884"))[0], pl.CONFERE)

    def test_diverge(self):
        self.assertEqual(pl.decidir(self.ext(leitura="42885"), ("A123", "42884"))[0], pl.DIVERGE)

    def test_sem_informado_vai_ao_analista(self):
        status = pl.decidir(self.ext(), None)[0]
        self.assertEqual(status, pl.LIDO)
        self.assertNotIn(status, pl.AUTOMATICOS)

    # regra de 24/10/2026: Confere exige leitura e número do medidor
    def test_numero_diferente_diverge(self):
        st = pl.decidir(self.ext(numero="999"), ("A123", "42884"))
        self.assertEqual(st[0], pl.DIVERGE)
        self.assertIn("número do medidor", st[1])

    def test_leitura_bate_numero_ilegivel_vai_ao_analista(self):
        st = pl.decidir(self.ext(numero=""), ("A123", "42884"))[0]
        self.assertEqual(st, pl.SO_LEITURA)
        self.assertTrue(pl.Resultado("f", "f", 200, "", "42884", 0.95, "A123", "42884", st, "").precisa_analista)

    def test_leitura_diverge_numero_ilegivel_continua_ilegivel(self):
        self.assertEqual(pl.decidir(self.ext(numero=""), ("A123", "42885"))[0], pl.ILEGIVEL)

    def test_numero_com_varios_medidores_e_zero_a_esquerda(self):
        self.assertTrue(pl.mesmo_numero("0456", "123/0456"))
        self.assertFalse(pl.mesmo_numero("456", "0456"))
        self.assertFalse(pl.mesmo_numero("", "0456"))


    def test_sem_medidor_sai_da_revisao(self):
        r = pl.Resultado("f.jpg", "f.jpg", 200, "", "", 1.0, "", "", pl.SEM_MEDIDOR, "")
        self.assertTrue(r.excluido)
        self.assertFalse(r.precisa_analista)
        self.assertFalse(r.pendente)


@unittest.skipIf(pl._modelo is None, "módulo do modelo indisponível")
class TestCertezaDeIlegivel(unittest.TestCase):
    def ext(self, prob, leitura="", numero=""):
        return pl.Extracao(True, numero, leitura, 0.95 if leitura and numero else 0.0, "", prob)

    def test_limiar_escolhido(self):
        # v0: 0,20 (grupo, 18/10/2026); v1, com o motor ONNX: 0,02 (12h, 20/11/2026; era 0,40 desde 06/11)
        esperado = 0.02 if pl._modelo.usa_legibilidade_v1() else 0.20
        self.assertAlmostEqual(pl.limiar_ilegivel(), esperado)

    def test_chance_baixa_sai_da_fila(self):
        st = pl.decidir(self.ext(0.01), ("A1", "10"))[0]
        self.assertEqual(st, pl.ILEGIVEL_CERTO)
        self.assertIn(st, pl.EXCLUIDOS)

    def test_chance_alta_vai_ao_analista(self):
        self.assertEqual(pl.decidir(self.ext(0.60), ("A1", "10"))[0], pl.ILEGIVEL)

    def test_confere_vence_a_chance_baixa(self):
        self.assertEqual(pl.decidir(self.ext(0.01, "10", "1"), ("A1", "10"))[0], pl.CONFERE)

    def test_so_leitura_vence_a_chance_baixa(self):
        self.assertEqual(pl.decidir(pl.Extracao(True, "", "10", 0.95, "", 0.01), ("A1", "10"))[0], pl.SO_LEITURA)

    def test_sem_leitura_e_chance_media(self):
        # v0: a regra "sem leitura e chance abaixo de 0,50" nega; v1 (regra desligada, limiar 0,02): vai ao analista
        esperado = pl.ILEGIVEL if pl._modelo.usa_legibilidade_v1() else pl.ILEGIVEL_CERTO
        self.assertEqual(pl.decidir(self.ext(0.35), ("A1", "10"))[0], esperado)

    def test_com_leitura_e_chance_media_vai_ao_analista(self):
        # o OCR achou alguma leitura (sem número e sem bater): o analista decide
        self.assertEqual(pl.decidir(self.ext(0.45, "99"), ("A1", "10"))[0], pl.ILEGIVEL)

    def test_sem_classificador_nao_muda_nada(self):
        self.assertEqual(pl.decidir(self.ext(-1.0), ("A1", "10"))[0], pl.ILEGIVEL)


class TestProblemasEHistorico(unittest.TestCase):
    def test_problemas(self):
        e = pl.Extracao(True, "", "", 0.0, "sem visor, sem placa")
        p = pl.classificar_problemas(e, pl.ILEGIVEL, 50, ("A1", "10"))
        self.assertEqual(p, [pl.P_SEM_VISOR, pl.P_SEM_PLACA, pl.P_NUMERO, pl.P_BORRADA])
        e = pl.Extracao(True, "123", "", 0.0, "visor 0.9, placa 0.8, display não mostra o consumo (função 03)")
        self.assertIn(pl.P_FUNCAO, pl.classificar_problemas(e, pl.ILEGIVEL, 300, None))
        self.assertEqual(pl.classificar_problemas(pl.Extracao(False, "", "", 1.0), pl.SEM_MEDIDOR, 300, None),
                         [pl.P_SEM_MEDIDOR])
        e = pl.Extracao(True, "999", "10", 0.95)
        p = pl.classificar_problemas(e, pl.DIVERGE, 300, ("123", "10"))
        self.assertIn(pl.P_NUMERO_DIVERGE, p)
        self.assertNotIn(pl.P_DIVERGE, p)

    def test_historico_grava_e_le_a_decisao_mais_recente(self):
        import tempfile
        from pathlib import Path
        antigo = pl.HISTORICO
        with tempfile.TemporaryDirectory() as d:
            pl.HISTORICO = Path(d) / "h.csv"
            try:
                r = pl.Resultado("f.jpg", "f.jpg", 200, "1", "10", 0.95, "1", "10", pl.DIVERGE, "m",
                                 problemas=pl.P_DIVERGE, lote="lote1")
                r.decisao = "Ilegível"; pl.registrar_decisao(r)
                import time; time.sleep(1.1)
                r.decisao, r.leitura_final = "Corrigido", "11"; pl.registrar_decisao(r)
                h = pl.carregar_historico()
                self.assertEqual(len(h), 1)
                self.assertEqual((h[0].decisao, h[0].leitura_final), ("Corrigido", "11"))
                self.assertEqual(h[0].lista_problemas, [pl.P_DIVERGE])
            finally:
                pl.HISTORICO = antigo

    def test_historico_com_cabecalho_antigo(self):
        import tempfile
        from pathlib import Path
        antigo = pl.HISTORICO
        cab_antigo = [c for c in pl.CAMPOS_HISTORICO if c != "prob_legivel"]
        with tempfile.TemporaryDirectory() as d:
            pl.HISTORICO = Path(d) / "h.csv"
            try:
                velha = dict.fromkeys(cab_antigo, "")
                velha.update(analisado_em="2026-01-01 00:00:00", lote="l", arquivo="a.jpg", status=pl.DIVERGE,
                             decisao="Corrigido", leitura_final="11", confianca="0.5", nitidez="100", motivo="m")
                pl.HISTORICO.write_text(";".join(cab_antigo) + "\n" + ";".join(velha[c] for c in cab_antigo) + "\n",
                                        encoding="utf-8-sig")
                r = pl.Resultado("b.jpg", "b.jpg", 200, "1", "10", 0.95, "1", "10", pl.CONFERE, "ok", lote="l",
                                 prob_legivel=0.9)
                r.decisao = "Confirmado"; pl.registrar_decisao(r)
                h = {x.arquivo: x for x in pl.carregar_historico()}
                self.assertEqual((h["a.jpg"].decisao, h["a.jpg"].leitura_final, h["a.jpg"].motivo),
                                 ("Corrigido", "11", "m"))
                self.assertEqual((h["b.jpg"].decisao, h["b.jpg"].motivo), ("Confirmado", "ok"))
            finally:
                pl.HISTORICO = antigo


@unittest.skipIf(pl._modelo is None, "módulo do modelo indisponível")
class TestFuncaoDoDisplay(unittest.TestCase):
    """O display mostra o código da função (03 = consumo) à esquerda da leitura."""
    def textos(self, *pares):
        return [{"texto": t, "conf": 0.99, "x": x} for x, t in pares]

    def test_funcao_separada_pelo_ocr(self):
        c = pl._modelo._leituras_do_visor(self.textos((10, "03"), (40, "007237")))
        self.assertIn(("007237", 0.99, "03"), c)
        self.assertNotIn("03007237", [d for d, _, _ in c])

    def test_funcao_grudada_no_numero(self):
        c = pl._modelo._leituras_do_visor(self.textos((10, "03007237")))
        self.assertIn(("007237", 0.99, "03"), c)

    def test_funcao_103(self):
        c = pl._modelo._leituras_do_visor(self.textos((10, "103"), (40, "007237")))
        self.assertIn(("007237", 0.99, "103"), c)
        c = pl._modelo._leituras_do_visor(self.textos((10, "103007237")))
        self.assertIn(("007237", 0.99, "103"), c)

    def test_leitura_sem_zeros_a_esquerda(self):
        n = pl._modelo.normalizar_leitura
        self.assertEqual(n("007237"), "7237")
        self.assertEqual(n("000000"), "0")
        self.assertEqual(n("42884"), "42884")
        self.assertEqual(n(""), "")

    def test_leitura_curta_nao_e_cortada(self):
        c = pl._modelo._leituras_do_visor(self.textos((10, "042884")))
        self.assertEqual(c, [("042884", 0.99, None)])


class TestCodigoBarras(unittest.TestCase):
    """Camada do código de barras (20/11/2026): lê o número de um Code 128 numa foto do tamanho da base."""

    def setUp(self):
        try:
            import cv2, numpy, zxingcpp
        except ImportError as e:
            self.skipTest(f"sem {e.name}")
        self.cv2, self.np, self.zx = cv2, numpy, zxingcpp
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
        from gridvision import codigo_barras
        self.cb = codigo_barras

    def foto(self, codigo):
        img = self.np.full((480, 360, 3), 130, self.np.uint8)
        if codigo:
            barras = self.np.array(self.zx.create_barcode(codigo, self.zx.BarcodeFormat.Code128).to_image(scale=1))
            h, w = barras.shape
            img[300:300 + h, 40:40 + w] = barras[:, :, None]
        return img

    def test_le_o_numero(self):
        self.assertEqual(self.cb.ler(self.foto("12345678")), ["12345678"])

    def test_foto_sem_codigo(self):
        self.assertEqual(self.cb.ler(self.foto("")), [])


if __name__ == "__main__":
    unittest.main()
