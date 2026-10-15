"""
Testes reproduzíveis — Indecidibilidade do Caos e Bacias de Atração
====================================================================

Todos os testes aqui são DETERMINÍSTICOS: semente fixa (SEED = 20261015),
sem acesso à rede, sem dependência de ferramentas externas.

Executar:
    python -m pytest tests -v

Cada teste corresponde a um item de `traceability/MATH_CODE_MAP.md`, de modo
que a cadeia matemática → código → verificação de máquina é auditável.
"""

from __future__ import annotations

import math
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "experiments"))

from julia_lab import (C_BASILICA, C_QUASICIRC, N_ITER_CLASSIFICA,
                       classificar_grade, fronteira_por_adjacencia,
                       amostrar_fronteira_refinada, itinerario_angular)
from julia_lab import teste_escape_condicional as _teste_escape
from lz_complexity import (lz77, taxa_complexidade, bits_por_simbolo,
                           detectar_saturacao, curva_taxas, patamar_teorico,
                           baseline_periodica, baseline_aleatoria,
                           baseline_aleatoria_alfa, baseline_estruturada,
                           classificar_patamar, JANELA_PADRAO)
from reducao_mt import (MaquinaTuring, Regra, SistemaDinamicoMT, CATALOGO,
                        e5_reducao, codificar_config)

SEED = 20261015


# ==========================================================================
# T1 — Calibração do medidor de complexidade (controles)
# ==========================================================================

class TestCalibracaoLZ:
    """Os controles devem ocupar os regimes teóricos esperados."""

    def test_periodica_e_comprimivel(self):
        s = baseline_periodica(16, 4000)
        assert bits_por_simbolo(s) < 0.20, "sequência periódica deve ser comprimível"

    def test_aleatoria_binaria_e_incomprimivel(self):
        s = baseline_aleatoria(4000, SEED + 7)
        assert bits_por_simbolo(s) > 1.20, "aleatória binária ≈ 1,44 bits/símbolo"

    def test_aleatoria_alfabeto8_e_incomprimivel(self):
        s = baseline_aleatoria_alfa(4000, 8, SEED + 7)
        assert bits_por_simbolo(s) > 2.0, "aleatória 8-ária ≈ 3 bits/símbolo"

    def test_estruturada_bloco_e_comprimivel(self):
        s = baseline_estruturada(4000, SEED + 8)
        assert bits_por_simbolo(s) < 0.30, "bloco repetido é altamente comprimível"

    def test_lz77_periodico_nao_satura(self):
        """Para periódico, c_n/n → 0: a taxa não estabiliza em patamar positivo."""
        s = baseline_periodica(16, 4000)
        cur = curva_taxas(s, W=JANELA_PADRAO)
        assert cur[-1][2] < 0.05

    def test_patamar_teorico_consistente(self):
        """Patamar teórico do LZ77 com janela W é 1/log2(W)."""
        assert abs(patamar_teorico(1024) - 1.0 / 10.0) < 1e-12
        assert 0 < patamar_teorico(1024) < 1
        # calibração empírica: taxa medida ~= patamar teórico
        s = baseline_aleatoria(20000, SEED + 3)
        assert abs(taxa_complexidade(s) - patamar_teorico(1024)) < 0.02

    def test_deteccao_saturacao_detecta_periodico(self):
        s = baseline_periodica(4, 4000)
        sat = detectar_saturacao(curva_taxas(s, W=JANELA_PADRAO))
        # taxa cai monotonicamente: variação relativa grande
        assert sat["variacao_relativa"] > 0.01


# ==========================================================================
# T2 — Mapa quadrático: fronteira e bacia
# ==========================================================================

class TestMapaJulia:
    """Propriedades do mapa z² + c (sistema principal)."""

    def test_fora_do_disco_escapa(self):
        """|z| ≥ 2 escapa sempre (critério clássico)."""
        for z0 in (complex(2.5, 0.1), complex(-3.0, -2.0), complex(0.0, 4.0)):
            it, classe = itinerario_angular(z0, C_BASILICA, n=400)
            assert classe == "ESCAPE", f"{z0} deveria escapar"

    def test_ponto_critico_nao_escapa(self):
        """z = 0 pertence ao conjunto de Julia (órbita periódica limitada)."""
        it, classe = itinerario_angular(0.0 + 0.0j, C_BASILICA, n=400)
        assert classe == "FRONTEIRA"

    def test_fracao_fronteira_estavel(self):
        """A fração de pontos não-escapados é estável entre grades próximas."""
        r1 = classificar_grade(C_BASILICA, -2, 2, -2, 2, 150, n_iter=120)
        r2 = classificar_grade(C_BASILICA, -2, 2, -2, 2, 300, n_iter=120)
        f1 = float(r1["na_fronteira"].mean())
        f2 = float(r2["na_fronteira"].mean())
        assert abs(f1 - f2) < 0.05, f"{f1} vs {f2}"

    def test_adjacencia_exclui_interior(self):
        """A fronteira por adjacência é subconjunto estrito dos não-escapados."""
        r = classificar_grade(C_BASILICA, -2, 2, -2, 2, 300, n_iter=150)
        total_nao_escape = int(r["na_fronteira"].sum())
        fronteira = fronteira_por_adjacencia(C_BASILICA, 300, 2.0, 150)
        assert 0 < len(fronteira) < total_nao_escape

    def test_escape_condicional_discrimina(self):
        """Pontos no interior falham o teste; pontos da grade na borda passam."""
        z_interior = complex(0.1, 0.05)
        assert _teste_escape(z_interior, C_BASILICA, n_iter=120) == "INTERIOR"
        z_bacia = complex(2.0, 0.5)
        assert _teste_escape(z_bacia, C_BASILICA, n_iter=120) == "BACIA"

    def test_amostras_refinadas_sao_longas(self):
        """Bisseção produz órbitas de fronteira com horizonte longo."""
        pts = amostrar_fronteira_refinada(C_BASILICA, n_amostras=8)
        assert len(pts) >= 1
        n_fronteira = 0
        for z in pts:
            it, classe = itinerario_angular(z, C_BASILICA, n=1500)
            if classe == "FRONTEIRA":
                n_fronteira += 1
                assert len(it) >= 500
        assert n_fronteira >= 1, f"nenhuma órbita longa entre {len(pts)} amostras"

    def test_reprodutibilidade_amostragem(self):
        """Mesma semente ⇒ mesmos pontos de fronteira."""
        a = amostrar_fronteira_refinada(C_BASILICA, n_amostras=4)
        b = amostrar_fronteira_refinada(C_BASILICA, n_amostras=4)
        assert len(a) == len(b)
        for za, zb in zip(a, b):
            assert abs(za - zb) < 1e-15


# ==========================================================================
# T3 — Complexidade das órbitas da fronteira (H1)
# ==========================================================================

class TestComplexidadeFronteira:
    """O veredito de H1 deve ser reprodutível e negativo."""

    def test_fronteira_e_comprimivel(self):
        """Resultado central: itinerários da fronteira são comprimíveis (< 1 bit/s)."""
        pts = amostrar_fronteira_refinada(C_BASILICA, n_amostras=8)
        its = [it for it, c in (itinerario_angular(z, C_BASILICA, n=2500)
                                for z in pts) if c == "FRONTEIRA"]
        assert len(its) >= 1
        media = sum(bits_por_simbolo(s) for s in its) / len(its)
        assert media < 1.0, f"média {media:.3f} bits/símbolo"

    def test_fronteira_muito_abaixo_do_aleatorio(self):
        """Separação forte em relação ao controle aleatório."""
        pts = amostrar_fronteira_refinada(C_BASILICA, n_amostras=6)
        its = [it for it, c in (itinerario_angular(z, C_BASILICA, n=2500)
                                for z in pts) if c == "FRONTEIRA"]
        if not its:
            pytest.skip("sem amostras suficientes")
        media = sum(bits_por_simbolo(s) for s in its) / len(its)
        aleat = bits_por_simbolo(baseline_aleatoria_alfa(2500, 8, SEED + 7))
        assert media < aleat / 3

    def test_veredito_H1_reproduzivel(self):
        """Rodar duas vezes dá o mesmo veredito booleano."""
        def veredito():
            pts = amostrar_fronteira_refinada(C_BASILICA, n_amostras=6)
            its = [it for it, c in (itinerario_angular(z, C_BASILICA, n=2000)
                                    for z in pts) if c == "FRONTEIRA"]
            if not its:
                return None
            return sum(bits_por_simbolo(s) for s in its) / len(its) >= 2.25
        v1, v2 = veredito(), veredito()
        assert v1 == v2


# ==========================================================================
# T4 — Redução halting → bacia (indecidibilidade positiva)
# ==========================================================================

class TestReducaoMT:
    """A pertença à bacia recupera o problema da parada."""

    def test_concordancia_total(self):
        d = e5_reducao(horizonte=800)
        v = d["veredito"]
        assert v["reducao_valida"] is True
        assert v["concordancias"] == v["total"]

    def test_halt_imediato_esta_na_bacia(self):
        mt = CATALOGO["halt_imediato"]()
        s = SistemaDinamicoMT(mt, horizonte=800)
        parou, n = s.na_bacia(0, {}, 0)
        assert parou and n == 1

    def test_direita_sempre_nunca_para(self):
        mt = CATALOGO["direita_sempre"]()
        s = SistemaDinamicoMT(mt, horizonte=500)
        parou, n = s.na_bacia(0, {}, 0)
        assert not parou

    def test_conta_tres_para(self):
        mt = CATALOGO["conta_tres"]()
        s = SistemaDinamicoMT(mt, horizonte=500)
        parou, n = s.na_bacia(0, {}, 0)
        assert parou and n == 4

    def test_codificacao_injetora(self):
        c1 = codificar_config(0, {0: 1}, 0)
        c2 = codificar_config(1, {0: 1}, 0)
        assert c1 != c2

    def test_horizonte_nao_decide_nao_parados(self):
        """Nenhum horizonte finito decide as máquinas que não param."""
        for nome in CATALOGO:
            mt = CATALOGO[nome]()
            s = SistemaDinamicoMT(mt, horizonte=300)
            parou, _ = s.na_bacia(0, {}, 0)
            if not parou:
                # horizonte maior também não decide
                s2 = SistemaDinamicoMT(mt, horizonte=2000)
                parou2, _ = s2.na_bacia(0, {}, 0)
                assert not parou2, f"{nome} indevidamente 'parou'"


# ==========================================================================
# T5 — Determinismo e reparo do ambiente
# ==========================================================================

class TestReprodutibilidade:
    def test_seed_fixa(self):
        assert SEED == 20261015

    def test_amostras_identicas_entre_chamadas(self):
        from lz_complexity import baseline_aleatoria
        assert baseline_aleatoria(500, 42) == baseline_aleatoria(500, 42)

    def test_grade_deterministica(self):
        r1 = classificar_grade(C_QUASICIRC, -1.5, 1.5, -1.5, 1.5, 100, n_iter=100)
        r2 = classificar_grade(C_QUASICIRC, -1.5, 1.5, -1.5, 1.5, 100, n_iter=100)
        assert (r1["escape_time"] == r2["escape_time"]).all()


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
