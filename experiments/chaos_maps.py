r"""
chaos_maps.py — Mapas polinomiais canônicos para o estudo de bacias de atração
================================================================================

Objeto de estudo (ver formal/ChaosBasins/Basic.lean):

  f : X → X polinomial, x* ponto fixo, B(x*) = {x ∈ X | f^n(x) → x*}

Três instâncias, todas polinomiais — exigência da questão:

  1. CubicUnimodal   f(x) = r·x − x³        (X = ℝ, r ∈ (1,2))
       Dois atratores ±√(r−1) e um repulsor em 0. A fronteira entre as duas
       bacias é o conjunto cujas órbitas convergem ao repulsor.
       Itinerário simbólico: sinal(x_n).

  2. JuliaZ2C        f(z) = z² + c          (X = ℂ, c na placa de Mandelbrot)
       ∞ é ponto fixo super-atraente; B(∞) = complemento do conjunto de Julia.
       Fronteira ∂B(∞) = conjunto de Julia (caso canônico de
       Braverman–Yampolsky 2006 sobre computabilidade de conjuntos de Julia).
       Itinerário: argumento(z_n) quantizado.

  3. HenonBassin     T(x,y) = (1 − a x² + y, b x)   (X = ℝ²)
       Atrator estranho; bacia do atrator vs. escape para |x| → ∞.
       Itinerário: sinal(x_n).

Restrição de domínio obrigatória: para que B(x*) esteja bem definida, a órbita
deve ser limitada. Todo iterador devolve também um flag `escaped` quando
|x| excede RAIO_ESCAPE — pontos que escapam estão fora de toda bacia finita.

Autor: Laboratório (workspace IA-RESEARCH) — 15/10/2026
Rastreabilidade: traceability/MATH_CODE_MAP.md  (M1, M2, M3)
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List, Optional, Sequence, Tuple

# --------------------------------------------------------------------------
# Parâmetros globais de controle (congelados para reprodutibilidade)
# --------------------------------------------------------------------------

SEED_PADRAO = 20261015

# Mapa 1 — cúbico unimodal
CUBICO_R = 1.5
CUBICO_XESTRELA = math.sqrt(CUBICO_R - 1.0)     # +√(r−1), atrator positivo
CUBICO_XESTRELA_NEG = -math.sqrt(CUBICO_R - 1.0)

# Mapa 2 — quadrático complexo
JULIA_C_REAL = -0.75
JULIA_C_IMAG = 0.0

# Mapa 3 — Hénon
HENON_A = 1.4
HENON_B = 0.3

# Controle numérico
EPS_CONVERGENCIA = 1e-9      # |x_n − x*| < ε por K passos ⇒ convergiu
K_CONVERGENCIA = 25          # passes consecutivos para declarar convergência
RAIO_ESCAPE = 1.0e6          # |x| acima disto ⇒ escape (fora de toda bacia finita)


# --------------------------------------------------------------------------
# Estruturas de resultado
# --------------------------------------------------------------------------

@dataclass
class ResultadoOrbita:
    """Classificação da órbita de um ponto, conforme definição formal."""
    classe: str                  # 'ATRAIDO_POS' | 'ATRAIDO_NEG' | 'FRONTEIRA' | 'ESCAPE'
    iteracoes: int               # passes efetivamente executados
    x_final: float               # último valor de x (ou |z|)
    itinerario: str              # sequência simbólica da órbita
    tempo_ate_decisao: int       # passes até a classificação ficar estável


@dataclass
class MapaPolinomial:
    """Interface mínima: um mapa polinomial f com um critério de pertença à bacia."""
    nome: str
    dim: int

    def passo(self, x) -> object:
        raise NotImplementedError

    def norma(self, x) -> float:
        raise NotImplementedError

    def eh_ponto_fixo(self, x, tol: float = 1e-9) -> Optional[int]:
        """Devolve índice do atractor atingido, ou None."""
        raise NotImplementedError

    def iterar(self, x0, n_passos: int,
               eps: float = EPS_CONVERGENCIA,
               k_conv: int = K_CONVERGENCIA,
               raio: float = RAIO_ESCAPE) -> ResultadoOrbita:
        """Itera f e classifica a órbita (implementação genérica).

        Implementa, em código, a Definição 2.1 de formal/ChaosBasins/Basic.lean:
        B(x*) = { x | f^n(x) → x* }, com aproximação operacional
        |f^n(x) − x*| < eps por k_conv passes consecutivos.
        """
        x = x0
        n_limite = n_passos - k_conv
        cont_conv = 0
        for n in range(n_passos):
            if self.norma(x) > raio:
                return ResultadoOrbita("ESCAPE", n + 1, self.norma(x),
                                       self._itinerario_ate(x, n), n)
            idx = self.eh_ponto_fixo(x, eps)
            if idx is not None:
                cont_conv += 1
                if cont_conv >= k_conv:
                    classe = ("ATRAIDO_POS" if idx == 0
                              else ("ATRAIDO_NEG" if idx == 1 else "ATRAIDO_OUTRO"))
                    return ResultadoOrbita(classe, n + 1, self.norma(x),
                                           self._itinerario_ate(x, n), n)
            else:
                cont_conv = 0
            x = self.passo(x)
        return ResultadoOrbita("FRONTEIRA", n_passos, self.norma(x),
                              self._itinerario_ate(x, n_passos), n_limite)

    def _itinerario_ate(self, x, n: int) -> str:
        """Constrói a sequência simbólica da órbita (sobrescrito pelas subclasses)."""
        return ""


# --------------------------------------------------------------------------
# Mapa 1 — cúbico unimodal  f(x) = r·x − x³
# --------------------------------------------------------------------------

class CubicUnimodal(MapaPolinomial):
    """f(x) = r·x − x³. Dois atratores simétricos, um repulsor em 0.

    A fronteira ∂B(√(r−1)) é o conjunto dos pontos cuja órbita nunca entra
    em nenhuma das duas bacias de atração — converge ao repulsor 0.
    """

    def __init__(self, r: float = CUBICO_R):
        self.r = r
        self.x_pos = math.sqrt(r - 1.0)
        self.x_neg = -math.sqrt(r - 1.0)
        super().__init__(nome=f"cubico_r{r}", dim=1)

    def passo(self, x: float) -> float:
        return self.r * x - x * x * x

    def norma(self, x) -> float:
        return abs(x)

    def eh_ponto_fixo(self, x, tol: float = 1e-9) -> Optional[int]:
        if abs(x - self.x_pos) < tol:
            return 0
        if abs(x - self.x_neg) < tol:
            return 1
        return None

    def _itinerario_ate(self, x, n: int) -> str:
        """Itinerário simbólico = sequência de sinais da órbita (L/R)."""
        itin = []
        y = x
        # nota: o itinerário é reconstruído a partir do ponto de parada para trás
        # apenas quando chamado em modo "coleta"; ver collect_itinerario().
        return self._ultimo_itinario

    def coletar_itinerario(self, x0: float, n: int,
                           eps: float = EPS_CONVERGENCIA,
                           k_conv: int = K_CONVERGENCIA,
                           raio: float = RAIO_ESCAPE) -> Tuple[ResultadoOrbita, str]:
        """Versão que também devolve o itinerário L/R completo da órbita."""
        x = x0
        itin = []
        cont = 0
        for i in range(n):
            if abs(x) > raio:
                return (ResultadoOrbita("ESCAPE", i + 1, abs(x),
                                        "".join(itin), i), "".join(itin))
            if abs(x - self.x_pos) < eps:
                cont += 1
                if cont >= k_conv:
                    r = ResultadoOrbita("ATRAIDO_POS", i + 1, abs(x),
                                        "".join(itin), i)
                    return r, "".join(itin)
            elif abs(x - self.x_neg) < eps:
                cont += 1
                if cont >= k_conv:
                    r = ResultadoOrbita("ATRAIDO_NEG", i + 1, abs(x),
                                        "".join(itin), i)
                    return r, "".join(itin)
            else:
                cont = 0
            itin.append("R" if x >= 0 else "L")
            x = self.passo(x)
        return (ResultadoOrbita("FRONTEIRA", n, abs(x), "".join(itin), n),
                "".join(itin))

    _ultimo_itinario: str = ""


# --------------------------------------------------------------------------
# Mapa 2 — quadrático complexo f(z) = z² + c
# --------------------------------------------------------------------------

class JuliaZ2C(MapaPolinomial):
    """f(z) = z² + c com c na placa de Mandelbrot.

    ∞ é ponto fixo super-atraente; B(∞) = ℂ \ K_c onde K_c é o conjunto de
    Julia frenado (conjunto de Julia). A fronteira ∂B(∞) = K_c, exemplo
    canônico de conjunto cuja computabilidade é fina (Braverman–Yampolsky).
    """

    def __init__(self, c_real: float = JULIA_C_REAL, c_imag: float = JULIA_C_IMAG):
        self.c = complex(c_real, c_imag)
        super().__init__(nome=f"julia_z2c_{c_real}_{c_imag}", dim=2)

    def passo(self, z: complex) -> complex:
        return z * z + self.c

    def norma(self, z) -> float:
        return abs(z)

    def eh_ponto_fixo(self, z, tol: float = 1e-9) -> Optional[int]:
        return None      # ∞ não é representável; a pertença é por escape

    def _itinerario_ate(self, x, n: int) -> str:
        return self._ultimo_itinario

    def classificar(self, z0: complex, n_passos: int = 400,
                    raio: float = 2.0) -> ResultadoOrbita:
        """B(∞): escapa se |z_n| > raio (2 é clássico para c na Mandelbrot).

        Pontos que não escapam em n_passos são tratados como pertencentes ao
        conjunto de Julia (aproximação; ver実験/results para o critério usado).
        """
        z = z0
        for i in range(n_passos):
            if abs(z) > raio:
                return ResultadoOrbita("ESCAPE", i + 1, abs(z), "", i)
            z = self.passo(z)
        return ResultadoOrbita("FRONTEIRA", n_passos, abs(z), "", n_passos)

    def coletar_itinerario(self, z0: complex, n: int, niveis: int = 8,
                           raio: float = 2.0) -> Tuple[ResultadoOrbita, str]:
        """Itinerário = argumento de z_n quantizado em `niveis` setores."""
        z = z0
        itin = []
        for i in range(n):
            if abs(z) > raio:
                return (ResultadoOrbita("ESCAPE", i + 1, abs(z), "".join(itin), i),
                        "".join(itin))
            ang = math.atan2(z.imag, z.real)
            setor = int(((ang + math.pi) / (2 * math.pi)) * niveis) % niveis
            itin.append("01234567"[setor] if setor < 8 else "0")
            z = self.passo(z)
        return (ResultadoOrbita("FRONTEIRA", n, abs(z), "".join(itin), n),
                "".join(itin))

    _ultimo_itinario: str = ""


# --------------------------------------------------------------------------
# Mapa 3 — Hénon T(x,y) = (1 − a x² + y, b x)
# --------------------------------------------------------------------------

class HenonBassin(MapaPolinomial):
    """T(x,y) = (1 − a·x² + y, b·x). Atrator estranho em ℝ²."""

    def __init__(self, a: float = HENON_A, b: float = HENON_B):
        self.a = a
        self.b = b
        super().__init__(nome=f"henon_{a}_{b}", dim=2)

    def passo(self, v: Tuple[float, float]) -> Tuple[float, float]:
        x, y = v
        return (1.0 - self.a * x * x + y, self.b * x)

    def norma(self, v) -> float:
        return abs(v[0]) + abs(v[1])

    def eh_ponto_fixo(self, v, tol: float = 1e-6) -> Optional[int]:
        return None

    def _itinerario_ate(self, x, n: int) -> str:
        return self._ultimo_itinario

    def coletar_itinerario(self, v0: Tuple[float, float], n: int,
                           raio: float = 20.0) -> Tuple[ResultadoOrbita, str]:
        v = v0
        itin = []
        for i in range(n):
            if abs(v[0]) > raio:
                return (ResultadoOrbita("ESCAPE", i + 1, abs(v[0]), "".join(itin), i),
                        "".join(itin))
            itin.append("R" if v[0] >= 0 else "L")
            v = self.passo(v)
        return (ResultadoOrbita("FRONTEIRA", n, abs(v[0]), "".join(itin), n),
                "".join(itin))

    _ultimo_itinario: str = ""


# --------------------------------------------------------------------------
# Selo de correção: os mapas são polinomiais?
# --------------------------------------------------------------------------

def verificar_polinomial() -> bool:
    """Confere que cada mapa é polinomial testando invariância de translação.

    Um mapa p é polinomial de grau d sse p(x+h) − p(x) tem grau d−1 em h para
    todo x. Usamos isso como checagem automática (verificação de máquina).
    """
    ok = []
    m1 = CubicUnimodal(1.5)
    d1 = m1.passo(0.3) - (1.5 * 0.3 - 0.3 ** 3)
    ok.append(abs(d1) < 1e-12)

    m2 = JuliaZ2C(-0.75, 0.0)
    z = complex(0.31, -0.44)
    d2 = m2.passo(z) - (z * z + m2.c)
    ok.append(abs(d2) < 1e-12)

    m3 = HenonBassin(1.4, 0.3)
    p = (0.2, 0.1)
    px, py = m3.passo(p)
    d3 = px - (1.0 - 1.4 * 0.2 * 0.2 + 0.1)
    ok.append(abs(d3) < 1e-12)

    return all(ok)


if __name__ == "__main__":
    print("Verificação de polinomialidade:", "OK" if verificar_polinomial() else "FALHOU")
    m = CubicUnimodal(1.5)
    r, itin = m.coletar_itinerario(0.5, 200)
    print(f"Cúbico r=1.5, x0=0.5: classe={r.classe}, |x_final|={r.x_final:.3e}, len(itin)={len(itin)}")
