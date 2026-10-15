"""
julia_lab.py — Mapa polinomial z -> z^2 + c: bacia do infinito e conjunto de Julia
==================================================================================

Sistema PRINCIPAL do projeto. É estritamente polinomial (requisito da questão):

    f(z) = z^2 + c        c fixo, |c| na placa de Mandelbrot

    •  ∞  é ponto fixo super-atraente de f (na esfera de Riemann)
    •  B(∞) = { z0 ∈ ℂ : |f^n(z0)| → ∞ } = ℂ \ K_c   ("filled-in Julia set")
    •  ∂B(∞) = K_c = conjunto de Julia de f

Este é o caso canônico da literatura sobre computabilidade de fronteiras:
Braverman & Yampolsky (2006) mostraram que os conjuntos de Julia de z²+c são
computáveis em tempo polinomial quando c é computável; a questão em aberto aqui
é a versão forte (indecidibilidade estrita / não-recursividade da fronteira).

Instâncias usadas:
    c = -1        ("Basílica")   — conjunto de Julia é uma curva quadrática simples
    c = -0.75                 — Julia quase-circular (convergência rápida)
    c = -0.123+0.745i ("Coelho de Douady") — Julia desconexo (conjunto de Cantor)

Itinerário simbólico usado nos experimentos: SETOR ANGULAR de arg(z_n),
quantizado em `niveis` setores. Para pontos do conjunto de Julia, a órbita é
limitada e o itinerário é uma sequência infinita sobre alfabeto de tamanho
`niveis`.

Rastreabilidade: traceability/MATH_CODE_MAP.md  (M4, B1, B2)
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Tuple

import numpy as np

# --------------------------------------------------------------------------
# Constantes congeladas (reprodutibilidade)
# --------------------------------------------------------------------------

SEED = 20261015

# Instâncias de c
C_BASILICA = complex(-1.0, 0.0)
C_QUASICIRC = complex(-0.75, 0.0)
C_COELHO = complex(-0.123, 0.745)

# Controle numérico
N_ITER_CLASSIFICA = 300      # iterações para decidir escape
RAIO_ESCAPE = 2.0            # clássico para c na Mandelbrot
N_ITER_ITINERARIO = 4000     # comprimento do itinerário coletado
NIVEIS_SETOR = 8             # alfabeto do itinerário


# --------------------------------------------------------------------------
# Classificação vetorizada em grade
# --------------------------------------------------------------------------

def classificar_grade(c: complex, xmin: float, xmax: float, ymin: float, ymax: float,
                      n: int, n_iter: int = N_ITER_CLASSIFICA,
                      raio: float = RAIO_ESCAPE) -> Dict[str, np.ndarray]:
    """Grade n×n em [xmin,xmax]×[ymin,ymax]; devolve máscaras de classe.

    Devolve dicionário com:
      'escape_time' : ndarray (n,n) int32 — iteração em que |z| > raio (ou n_iter)
      'na_fronteira': ndarray (n,n) bool — não escapou em n_iter (∈ K_c)
      'na_bacia'    : ndarray (n,n) bool — escapou (∈ B(∞))

    Implementa, em código, a Definição 2.1 (bacia) + Definição 2.3 (fronteira)
    de formal/ChaosBasins/Basic.lean para o mapa z²+c.
    """
    xs = np.linspace(xmin, xmax, n, dtype=np.float64)
    ys = np.linspace(ymin, ymax, n, dtype=np.float64)
    X, Y = np.meshgrid(xs, ys)
    Z = (X + 1j * Y).astype(np.complex128)
    cc = complex(c)

    escape_time = np.full(Z.shape, n_iter, dtype=np.int32)
    ativo = np.ones(Z.shape, dtype=bool)      # pontos ainda não escapados

    for i in range(n_iter):
        Z[ativo] = Z[ativo] * Z[ativo] + cc
        escapou = ativo & (np.abs(Z) > raio)
        escape_time[escapou] = i
        ativo &= ~escapou

    return {
        "escape_time": escape_time,
        "na_fronteira": ativo,          # não escapou
        "na_bacia": ~ativo,             # escapou
        "xs": xs,
        "ys": ys,
    }


def _vizinha_bacia(mascara_bacia: np.ndarray) -> np.ndarray:
    """Dilatação 4-vizinhança da máscara da bacia (custo O(N), sem scipy)."""
    b = mascara_bacia
    v = b.copy()
    v[1:, :] |= b[:-1, :]
    v[:-1, :] |= b[1:, :]
    v[:, 1:] |= b[:, :-1]
    v[:, :-1] |= b[:, 1:]
    return v


def fronteira_por_adjacencia(c: complex, n_grade: int = 400,
                             dominio: float = 2.0,
                             n_iter: int = N_ITER_CLASSIFICA) -> np.ndarray:
    """Pontos da fronteira ∂B(∞) = K_c pela adjacência à bacia.

    Critério topológico correto (e barato): uma célula da grade está na
    fronteira se NÃO escapou e possui pelo menos um 4-vizinho que ESCAPOU.
    Isso exclui o interior preenchido de K_c (cujas órbitas convergem a ciclos
    atrativos e produziriam itinerários periódicos — falso positivo).

    Devolve array 1-D de pontos complexos.
    """
    r = classificar_grade(c, -dominio, dominio, -dominio, dominio,
                          n_grade, n_iter)
    na_fronteira = r["na_fronteira"] & _vizinha_bacia(r["na_bacia"])
    xs, ys = r["xs"], r["ys"]
    Y, X = np.meshgrid(ys, xs, indexing="ij")
    return X[na_fronteira] + 1j * Y[na_fronteira]


def teste_escape_condicional(z0: complex, c: complex,
                             n_iter: int = N_ITER_CLASSIFICA,
                             delta: float = 1e-3,
                             raio: float = RAIO_ESCAPE) -> str:
    """Classificação fina de um ponto candidato à fronteira.

    Retorna:
      'FRONTEIRA'  — z0 não escapa, mas alguma perturbação de magnitude δ escapa
                     (comportamento de fronteira: a classe muda com δ)
      'INTERIOR'   — z0 e todas as perturbações não escapam (interior de K_c;
                     órbita converge a ciclo atrativo)
      'BACIA'      — z0 escapa

    Este é o operador que exclui os falsos positivos do critério "não escapou"
    (interior preenchido) e produz a amostra usada em E2/E3.
    """
    def escapa(z: complex) -> bool:
        w = z
        for _ in range(n_iter):
            if abs(w) > raio:
                return True
            w = w * w + c
        return False

    if escapa(z0):
        return "BACIA"
    perturbas = [complex(delta, 0), complex(-delta, 0),
                 complex(0, delta), complex(0, -delta)]
    for d in perturbas:
        if escapa(z0 + d):
            return "FRONTEIRA"
    return "INTERIOR"


def _escapa(z: complex, c: complex, n_iter: int, raio: float) -> bool:
    w = z
    for _ in range(n_iter):
        if abs(w) > raio:
            return True
        w = w * w + c
    return False


def refinar_para_fronteira(z_in: complex, z_out: complex, c: complex,
                           n_iter: int = N_ITER_CLASSIFICA,
                           niveis: int = 45) -> complex:
    """Bisseção entre um ponto interior e um ponto que escapa.

    Devolve um ponto arbitrariamente próximo de ∂B(∞) (precisão ~ |z_in−z_out|/2^niveis).
    Pré-condição: z_in NÃO escapa e z_out escapa.

    Isso produz órbitas de fronteira com horizonte longo — sem truncamento
    prematuro pelo ciclo atrativo interior.
    """
    a, b = complex(z_in), complex(z_out)
    for _ in range(niveis):
        m = 0.5 * (a + b)
        if _escapa(m, c, n_iter, RAIO_ESCAPE):
            b = m
        else:
            a = m
    return 0.5 * (a + b)


def amostrar_fronteira_refinada(c: complex, n_grade: int = 400,
                                n_amostras: int = 40,
                                n_iter: int = N_ITER_CLASSIFICA,
                                delta: float = 1e-2,
                                niveis: int = 45,
                                seed: int = SEED) -> List[complex]:
    """Amostra pontos da fronteira refinados por bisseção (semente fixa).

    Para cada candidato da fronteira por adjacência, busca uma direção em que
    a perturbação escapa e refina por bisseção. Stop após `n_amostras` pontos.
    """
    rng = random.Random(seed)
    cand = list(fronteira_por_adjacencia(c, n_grade, 2.0, n_iter))
    if not cand:
        return []
    rng.shuffle(cand)

    direcoes = [complex(1, 0), complex(-1, 0), complex(0, 1), complex(0, -1),
                complex(0.7071, 0.7071), complex(-0.7071, 0.7071),
                complex(0.7071, -0.7071), complex(-0.7071, -0.7071)]

    out: List[complex] = []
    for z0 in cand:
        if len(out) >= n_amostras:
            break
        if _escapa(z0, c, n_iter, RAIO_ESCAPE):
            continue
        achou = False
        for d in direcoes:
            if _escapa(z0 + delta * d, c, n_iter, RAIO_ESCAPE):
                out.append(refinar_para_fronteira(z0, z0 + delta * d, c,
                                                  n_iter, niveis))
                achou = True
                break
        if not achou:
            out.append(z0)
    return out


def coletar_pontos_fronteira(c: complex, n_grade: int = 400,
                             dominio: float = 2.0,
                             n_iter: int = N_ITER_CLASSIFICA,
                             delta: float = 1e-3) -> np.ndarray:
    """Pontos da fronteira ∂B(∞) = K_c (adjacência + escape condicional)."""
    cand = fronteira_por_adjacencia(c, n_grade, dominio, n_iter)
    bons = filtrar_fronteira(cand, c, n_iter, delta)
    if not bons:
        # sem nenhum genuíno: devolve os candidatos (degradação controlada)
        return cand
    return np.array(bons, dtype=np.complex128)


# --------------------------------------------------------------------------
# Itinerários
# --------------------------------------------------------------------------

SETORES = "01234567"


def itinerario_angular(z0: complex, c: complex, n: int = N_ITER_ITINERARIO,
                       niveis: int = NIVEIS_SETOR,
                       raio: float = RAIO_ESCAPE) -> Tuple[str, str]:
    """Itinerário de z0 sob f(z)=z²+c codificado por setor angular.

    Devolve (itinerario, classe), onde classe ∈ {'FRONTEIRA','ESCAPE'}.
    """
    z = complex(z0)
    itin: List[str] = []
    dois_pi = 2.0 * math.pi
    for _ in range(n):
        az = abs(z)
        if az > raio:
            return "".join(itin), "ESCAPE"
        ang = math.atan2(z.imag, z.real)          # (−π, π]
        setor = int(((ang + math.pi) / dois_pi) * niveis) % niveis
        itin.append(SETORES[setor])
        z = z * z + c
    return "".join(itin), "FRONTEIRA"


def itinerarios_fronteira(c: complex, pontos: List[complex],
                          n: int = N_ITER_ITINERARIO,
                          niveis: int = NIVEIS_SETOR) -> List[str]:
    """Itinerários longos apenas dos pontos já sabidamente na fronteira."""
    out: List[str] = []
    for z0 in pontos:
        itin, classe = itinerario_angular(z0, c, n=n, niveis=niveis)
        if classe == "FRONTEIRA":
            out.append(itin)
    return out


def itinerario_bacia(c: complex, rng, n: int = N_ITER_ITINERARIO,
                     dominio: float = 1.8,
                     niveis: int = NIVEIS_SETOR,
                     n_iter: int = N_ITER_CLASSIFICA) -> Tuple[str, str]:
    """Itinerário de um ponto aleatório em B(∞) (escape, fora da fronteira)."""
    for _ in range(10000):
        z0 = complex(rng.uniform(-dominio, dominio), rng.uniform(-dominio, dominio))
        it, classe = itinerario_angular(z0, c, n=n, niveis=niveis)
        if classe == "ESCAPE":
            return it, "ESCAPE"
    raise RuntimeError("não achou ponto na bacia")


# --------------------------------------------------------------------------
# Estimativa de dimensão fractal (box counting) da fronteira
# --------------------------------------------------------------------------

def dimensao_box_counting(c: complex, escalas: List[int] = (100, 200, 400, 800),
                          dominio: float = 1.6, n_iter: int = N_ITER_CLASSIFICA) -> Dict:
    """Dimensão fractal (box counting) do conjunto de Julia.

    N(δ) = número de caixas de lado δ que intersectam K_c; a dimensão é
    d = lim log N(δ) / log(1/δ). Para a Basílica, d = 2 (é uma curva de Jordan
    de área interior não vazia); para Julia desconexo, d < 2.
    """
    pts = []
    for n in escalas:
        r = classificar_grade(c, -dominio, dominio, -dominio, dominio, n, n_iter)
        pts.append(int(r["na_fronteira"].sum()))
    log_inv = [math.log(1.0 / (2 * dominio / n)) for n in escalas]
    log_N = [math.log(p) for p in pts]
    # regressão linear simples
    k = len(escalas)
    mx = sum(log_inv) / k
    my = sum(log_N) / k
    num = sum((x - mx) * (y - my) for x, y in zip(log_inv, log_N))
    den = sum((x - mx) ** 2 for x in log_inv)
    dim = num / den if den else float("nan")
    return {
        "escalas": list(escalas),
        "caixas_ocupadas": pts,
        "dimensao_estimada": dim,
        "nota": ("d≈2 indica curva de Jordan com interior (Basílica); "
                "d<2 indica conjunto de Cantor (Julia desconexo)."),
    }


# --------------------------------------------------------------------------
# Verificação rápida de sanidade
# --------------------------------------------------------------------------

if __name__ == "__main__":
    import time
    t0 = time.time()
    r = classificar_grade(C_BASILICA, -2, 2, -2, 2, 300, n_iter=200)
    frac = r["na_fronteira"].mean()
    print(f"Basílica c=-1, grade 300x300: frac_fronteira={frac:.5f} "
          f"({int(r['na_fronteira'].sum())} pontos), {time.time()-t0:.1f}s")

    z0 = 0.0 + 0.0j
    it, classe = itinerario_angular(z0, C_BASILICA, n=2000)
    print(f"itinerário de z0=0 ({classe}): {it[:60]}...")
