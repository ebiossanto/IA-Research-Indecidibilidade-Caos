"""
lz_complexity.py — Complexidade de Kolmogorov aproximada via Lempel–Ziv
========================================================================

K(x) (complexidade de Kolmogorov) é não-computável. Usamos dois proxies
operacionais, ambos canônicos e auditáveis:

  (1) LZ77 com JANELA DESLIZANTE FINITA W  — parsing "copy/literal" sobre uma
      janela de W símbolos. Com janela finita, o comportamento assintótico
      SEPARA corretamente os regimes:
        • fonte i.i.d. uniforme binária : nº de frases ~ n / log2(W)
                                         ⇒ c_n/n satura em patamar POSITIVO
        • sequência periódica (L ≤ W)    : cada frase cobre a repetição inteira
                                         ⇒ c_n ~ log n  ⇒ c_n/n → 0
        • sequência estruturada (bloco)  : idem, c_n/n → 0
      A fronteira ∂B(x*) é dita INCOMPRIMÍVEL (evidência de indecidibilidade)
      quando seu patamar de saturação é indistinguível do aleatório.

  (2) DEFLATE (zlib) — compressor de propósito geral com janela de 32 KiB,
      usado como VALIDAÇÃO CRUZADA independente: mede bits/símbolo.

Hipótese H1 do projeto: o patamar de compressão das trajetórias em ∂B(x*) é
positivo e próximo do controle aleatório (incompressível), e não próximo de
zero como os controles estruturados.

Autor: Laboratório (workspace IA-RESEARCH) — 15/10/2026
Rastreabilidade: traceability/MATH_CODE_MAP.md  (K1, K2, K3, K4)
"""

from __future__ import annotations

import math
import random
import zlib
from typing import Dict, List, Sequence, Tuple

# Patamar teórico do LZ77 com janela W para binário uniforme:
#   comprimento médio de match → log2(W)  ⇒  c_n/n → 1/log2(W)
# (resultado clássico de análise de LZ77; usado apenas como referência de
#  ordem de grandeza — o experimento calibra pelos próprios controles.)

JANELA_PADRAO = 1024


# --------------------------------------------------------------------------
# (1) Núcleo LZ77 com janela deslizante finita
# --------------------------------------------------------------------------

def lz77(seq: Sequence[str], W: int = JANELA_PADRAO) -> Tuple[int, List[int]]:
    """Parsing LZ77 (copy/literal) com janela deslizante de tamanho W.

    Devolve (c, comprimentos_das_frases), onde cada frase é um match de
    comprimento ≥ 2 (cópia) ou um literal (comprimento 1).
    """
    s = "".join(seq)
    n = len(s)
    if n == 0:
        return 0, []

    i = 0
    c = 0
    comps: List[int] = []
    while i < n:
        inicio = max(0, i - W)
        hist = s[inicio:i]
        # maior L tal que s[i:i+L] ocorre em hist
        L = min(W, n - i)
        l = 0
        while l < L:
            if hist and s[i:i + l + 1] in hist:
                l += 1
            else:
                break
        if l >= 2:
            comps.append(l)
            c += 1
            i += l
        else:
            comps.append(1)
            c += 1
            i += 1
    return c, comps


def taxa_complexidade(seq: Sequence[str], W: int = JANELA_PADRAO) -> float:
    """c(s)/n — taxa de frases LZ77 (patamar de compressibilidade)."""
    if not seq:
        return 0.0
    c, _ = lz77(seq, W)
    return c / len(seq)


def bits_por_simbolo(seq: Sequence[str]) -> float:
    """Validação cruzada: bits/símbolo via DEFLATE (zlib, janela 32 KiB)."""
    if not seq:
        return 0.0
    s = "".join(seq).encode("utf-8")
    comp = zlib.compress(s, 9)
    return len(comp) * 8 / len(seq)


def incremento_medio(seq: Sequence[str], W: int = JANELA_PADRAO) -> float:
    """Comprimento médio das frases LZ77 (diagnóstico)."""
    if not seq:
        return 0.0
    _, comps = lz77(seq, W)
    return sum(comps) / len(comps)


def curva_taxas(seq: Sequence[str], pontos: int = 12,
                W: int = JANELA_PADRAO) -> List[Tuple[int, float, float]]:
    """Curva (n, c_n, c_n/n) para n crescente — usada para detectar saturação."""
    out: List[Tuple[int, float, float]] = []
    n = len(seq)
    if n == 0:
        return out
    for k in range(1, pontos + 1):
        m = max(1, (n * k) // pontos)
        sub = seq[:m]
        c, _ = lz77(sub, W)
        out.append((m, c, c / m))
    return out


# --------------------------------------------------------------------------
# Detecção de saturação
# --------------------------------------------------------------------------

def detectar_saturacao(curva: List[Tuple[int, float, float]],
                       janela: float = 0.05) -> Dict:
    """Decide se a curva c_n/n satura num patamar estável.

    Critério: nos últimos 25% dos pontos, a variação relativa da taxa é menor
    que `janela` (5%) ⇒ saturada.
    """
    if len(curva) < 4:
        return {"saturada": None, "motivo": "curva curta", "n_pontos": len(curva)}

    cauda = curva[max(0, len(curva) - max(2, len(curva) // 4)):]
    taxas = [t for (_, _, t) in cauda]
    t_max, t_min = max(taxas), min(taxas)
    variacao = (t_max - t_min) / (abs(t_max) + 1e-12)

    if len(cauda) >= 2:
        xs = [n for (n, _, _) in cauda]
        ys = [t for (_, _, t) in cauda]
        incl = _pendente(xs, ys)
    else:
        incl = float("nan")

    return {
        "saturada": bool(variacao < janela),
        "variacao_relativa": variacao,
        "inclinacao_final": incl,
        "taxa_final": taxas[-1],
        "taxa_min_cauda": t_min,
        "taxa_max_cauda": t_max,
        "n_pontos": len(curva),
        "limiar": janela,
    }


def _pendente(xs: List[float], ys: List[float]) -> float:
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den else float("nan")


# --------------------------------------------------------------------------
# Classificação do patamar
# --------------------------------------------------------------------------

def classificar_patamar(taxa: float,
                        patamar_ref: float = 0.10,
                        banda: float = 0.08) -> str:
    """Classifica c_n/n por comparação com o patamar de referência.

    `patamar_ref` é o patamar do controle aleatório (≈ 1/log2(W)). A banda é
    relativa (25%) para absorver a variação amostral:

      • 'COMPRIMIVEL'  se taxa < (1−banda)·patamar_ref
      • 'INCOMPRIMIVEL' se taxa > (1+banda)·patamar_ref
      • 'INTERMEDIARIO' caso contrário
    """
    if patamar_ref <= 0:
        return "INDETERMINADO"
    if taxa < (1.0 - banda) * patamar_ref:
        return "COMPRIMIVEL"
    if taxa > (1.0 + banda) * patamar_ref:
        return "INCOMPRIMIVEL"
    return "INTERMEDIARIO"


# --------------------------------------------------------------------------
# Baselines (controles)
# --------------------------------------------------------------------------

def baseline_periodica(periodo: int, n: int) -> str:
    if periodo <= 0:
        raise ValueError("periodo deve ser >= 1")
    padrao = "".join("01"[i % 2] for i in range(periodo))
    return (padrao * ((n // periodo) + 1))[:n]


def baseline_aleatoria(n: int, seed: int = 20261015) -> str:
    rng = random.Random(seed)
    return "".join(rng.choice("01") for _ in range(n))


def baseline_aleatoria_alfa(n: int, k: int = 8, seed: int = 20261015) -> str:
    """Aleatória uniforme sobre alfabeto de k símbolos (controle calibrado)."""
    if k < 2 or k > 16:
        raise ValueError("k deve estar em [2,16]")
    rng = random.Random(seed)
    alfabeto = "0123456789abcdef"[:k]
    return "".join(rng.choice(alfabeto) for _ in range(n))


def baseline_periodica_alfa(periodo: int, n: int, k: int = 8,
                            seed: int = 20261015) -> str:
    """Periódica sobre alfabeto de k símbolos (controle estruturado calibrado)."""
    rng = random.Random(seed)
    alfabeto = "0123456789abcdef"[:k]
    padrao = "".join(rng.choice(alfabeto) for _ in range(periodo))
    return (padrao * ((n // periodo) + 1))[:n]


def bits_por_simbolo_max(k: int) -> float:
    """Bits/símbolo da fonte uniforme de alfabeto k."""
    return math.log2(k)


def baseline_estruturada(n: int, seed: int = 20261015, bloco: int = 64) -> str:
    rng = random.Random(seed)
    b = "".join(rng.choice("01") for _ in range(bloco))
    return (b * ((n // bloco) + 1))[:n]


def patamar_teorico(W: int) -> float:
    return 1.0 / math.log2(max(2, W))


def resumo_complexidade(seq: Sequence[str], nome: str,
                        W: int = JANELA_PADRAO) -> Dict:
    """Pacote completo de métricas para uma sequência (auditoria)."""
    c, comps = lz77(seq, W)
    curva = curva_taxas(seq, W=W)
    sat = detectar_saturacao(curva)
    taxa = c / len(seq) if seq else 0.0
    bps = bits_por_simbolo(seq)
    # Classificação primária: bits/símbolo via DEFLATE (validação cruzada).
    # Alfabeto binário: aleatório puro ≈ 1,44 bits/símbolo; estruturado ≈ 0,1.
    if bps >= 0.90:
        classe = "INCOMPRIMIVEL"
    elif bps <= 0.50:
        classe = "COMPRIMIVEL"
    else:
        classe = "INTERMEDIARIO"
    return {
        "nome": nome,
        "tamanho": len(seq),
        "janela_W": W,
        "lz77_frases": c,
        "taxa_c_n": taxa,
        "patamar_teorico": patamar_teorico(W),
        "classificacao_lz77": classificar_patamar(taxa, patamar_teorico(W)),
        "bits_por_simbolo_zlib": bps,
        "classificacao": classe,
        "incremento_medio": sum(comps) / len(comps) if comps else 0.0,
        "frase_maxima": max(comps) if comps else 0,
        "saturacao": sat,
        "curva": [{"n": n, "c": c, "taxa": t} for (n, c, t) in curva],
    }


if __name__ == "__main__":
    import time
    print(f"Patamar teórico LZ77 (W=1024, binário uniforme): {patamar_teorico(1024):.4f}")
    t0 = time.time()
    for nome, s in [
        ("periodica_L1", baseline_periodica(1, 4000)),
        ("periodica_L4", baseline_periodica(4, 4000)),
        ("periodica_L16", baseline_periodica(16, 4000)),
        ("aleatoria", baseline_aleatoria(4000)),
        ("estruturada_b64", baseline_estruturada(4000)),
    ]:
        r = resumo_complexidade(s, nome)
        print(f"{nome:16s} c/n={r['taxa_c_n']:.4f} {r['classificacao']:13s} "
              f"inc={r['incremento_medio']:7.3f} zlib={r['bits_por_simbolo_zlib']:.3f}b/s "
              f"sat={r['saturacao']['saturada']}")
    print(f"(tempo: {time.time()-t0:.1f}s)")
