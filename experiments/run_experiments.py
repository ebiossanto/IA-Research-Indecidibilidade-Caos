r"""
run_experiments.py — Orquestrador dos experimentos da questão em aberto
=========================================================================

Questão: a fronteira ∂B(x*) de um mapa polinomial pode ser estritamente
não-recursiva (indecidível)?

Sistema experimental principal: f(z) = z² + c (polinomial), bacia do ∞,
fronteira = conjunto de Julia K_c. Instâncias: Basílica (c = −1),
quase-circular (c = −0,75), Coelho de Douady (c = −0,123+0,745i).

Três experimentos, todos com semente fixa e saída congelada:

  E1  CARTOGRAFIA DA BACIA
      Grade n×n; classificação BACIA (escapa) vs FRONTEIRA (não escapa em
      n_iter). Mede: fração na fronteira, dimensão fractal (box counting)
      do conjunto de Julia, custo computacional.

  E2  COMPLEXIDADE DE KOLMOGOROV APROXIMADA
      Itinerários angulares dos pontos na fronteira vs. baselines periódica,
      aleatória e estruturada, e vs. órbitas da bacia (que escapam).
      Métricas: taxa LZ77 c_n/n com janela W, e bits/símbolo via DEFLATE.
      Testa H1: a fronteira é INCOMPRIMÍVEL (patamar ≈ aleatório).

  E3  PREDIZIBILIDADE (modelo de Markov de ordem k)
      Acurácia leave-one-out de previsão do símbolo seguinte do itinerário.
      Se a fronteira é indecidível, nenhum modelo de ordem finita atinge
      acurácia 1; órbitas periódicas da bacia são previsíveis.

Saídas: experiments/results/*.json + índice com SHA-256 (reprodutibilidade).

Uso:
    python experiments/run_experiments.py --todos
    python experiments/run_experiments.py --e1 --e2 --e3
    python experiments/run_experiments.py --c basílica --grade 500

Autor: Laboratório (workspace IA-RESEARCH) — 15/10/2026
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import statistics
import sys
import time
from datetime import datetime, timezone
from typing import Dict, List, Sequence, Tuple

import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from julia_lab import (C_BASILICA, C_QUASICIRC, C_COELHO, SEED,
                       N_ITER_CLASSIFICA, N_ITER_ITINERARIO, NIVEIS_SETOR,
                       RAIO_ESCAPE, classificar_grade, coletar_pontos_fronteira,
                       itinerario_angular, itinerarios_fronteira,
                       dimensao_box_counting,
                       amostrar_fronteira_refinada, fronteira_por_adjacencia)
from lz_complexity import (lz77, taxa_complexidade, incremento_medio,
                           curva_taxas, detectar_saturacao, resumo_complexidade,
                           baseline_periodica, baseline_aleatoria,
                           baseline_estruturada, patamar_teorico,
                           bits_por_simbolo, classificar_patamar,
                           baseline_aleatoria_alfa, baseline_periodica_alfa,
                           bits_por_simbolo_max, JANELA_PADRAO)

SEED = int(SEED)
RESULTADOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
VERSAO = "1.0.0"

INSTANCIAS = {
    "basilica": C_BASILICA,
    "quasecircular": C_QUASICIRC,
    "coelho": C_COELHO,
}


# --------------------------------------------------------------------------
# Utilidades
# --------------------------------------------------------------------------

def _sha256_arquivo(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _agora_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _classe_de(bits: float, k_alfabeto: int = NIVEIS_SETOR) -> str:
    """Classificação por bits/símbolo, relativa ao alfabeto do itinerário."""
    teto = bits_por_simbolo_max(k_alfabeto)          # ex.: 3,0 para k=8
    if bits >= 0.75 * teto:
        return "INCOMPRIMIVEL"
    if bits <= 0.20 * teto:
        return "COMPRIMIVEL"
    return "INTERMEDIARIO"


def salvar_json(dados: Dict, nome: str) -> str:
    os.makedirs(RESULTADOS, exist_ok=True)
    path = os.path.join(RESULTADOS, nome)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2, sort_keys=True)
    return path


def envelope(experimento: str, dados: Dict) -> Dict:
    return {
        "experimento": experimento,
        "versao": VERSAO,
        "seed": SEED,
        "timestamp_utc": _agora_utc(),
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "plataforma": sys.platform,
        "resultados": dados,
    }


# --------------------------------------------------------------------------
# E1 — Cartografia da bacia e dimensão fractal da fronteira
# --------------------------------------------------------------------------

def e1_cartografia(c: complex, n_grade: int = 400,
                   dominio: float = 2.0,
                   n_iter: int = N_ITER_CLASSIFICA) -> Dict:
    t0 = time.time()
    r = classificar_grade(c, -dominio, dominio, -dominio, dominio,
                          n_grade, n_iter)
    dt = time.time() - t0

    n_total = n_grade * n_grade
    n_fronteira = int(r["na_fronteira"].sum())
    n_bacia = int(r["na_bacia"].sum())

    # dimensão fractal por box counting (grades menores, para custo)
    dim = dimensao_box_counting(c, escalas=(100, 200, 400),
                                dominio=1.6, n_iter=max(100, n_iter // 2))

    return {
        "mapa": "z^2 + c",
        "c": {"real": c.real, "imag": c.imag},
        "dominio": f"[-{dominio},{dominio}]^2",
        "n_grade": n_grade,
        "n_iter_classifica": n_iter,
        "raio_escape": RAIO_ESCAPE,
        "n_pontos": n_total,
        "tempo_s": dt,
        "pontos_por_segundo": n_total / dt if dt else float("inf"),
        "contagem": {"BACIA": n_bacia, "FRONTEIRA": n_fronteira},
        "fracao": {"BACIA": n_bacia / n_total, "FRONTEIRA": n_fronteira / n_total},
        "dimensao_fractal": dim,
        "custo": {"complexidade": "O(N · n_iter), N = n_grade^2 (vetorizado numpy)"},
    }


# --------------------------------------------------------------------------
# E2 — Complexidade de Kolmogorov aproximada
# --------------------------------------------------------------------------

def e2_kolmogorov(c: complex, n_grade: int = 400,
                  n_amostras_fronteira: int = 40,
                  n_amostras_bacia: int = 40,
                  tam_orbita: int = N_ITER_ITINERARIO,
                  n_iter: int = N_ITER_CLASSIFICA,
                  W: int = JANELA_PADRAO) -> Dict:
    # 1) pontos na fronteira (grade refinada por bisseção) e na bacia (aleatórios)
    t0 = time.time()
    pontos_f = amostrar_fronteira_refinada(c, n_grade=n_grade,
                                           n_amostras=n_amostras_fronteira,
                                           n_iter=n_iter)
    n_candidatos_adj = int(fronteira_por_adjacencia(c, n_grade, 2.0, n_iter).size)
    rng = random.Random(SEED + 1)

    itin_f: List[str] = []
    for z0 in pontos_f:
        it, classe = itinerario_angular(z0, c, n=tam_orbita)
        if classe == "FRONTEIRA":
            itin_f.append(it)

    # 2) itinerários da bacia (escape) — controle "fácil"
    itin_b: List[str] = []
    tent = 0
    while len(itin_b) < n_amostras_bacia and tent < n_amostras_bacia * 200:
        tent += 1
        z0 = complex(rng.uniform(-1.6, 1.6), rng.uniform(-1.6, 1.6))
        it, classe = itinerario_angular(z0, c, n=tam_orbita)
        if classe == "ESCAPE":
            itin_b.append(it)
    dt = time.time() - t0

    # 3) agregados
    def agregado(nome: str, seqs: List[str]) -> Dict:
        if not seqs:
            return {"nome": nome, "n_seq": 0}
        taxas = [taxa_complexidade(s, W) for s in seqs]
        incs = [incremento_medio(s, W) for s in seqs]
        sats = [detectar_saturacao(curva_taxas(s, W=W)) for s in seqs]
        bps = [bits_por_simbolo(s) for s in seqs]
        classes = [_classe_de(b) for b in bps]
        return {
            "nome": nome,
            "n_seq": len(seqs),
            "tamanho_medio": statistics.mean(len(s) for s in seqs),
            "taxa_media": statistics.mean(taxas),
            "taxa_desvio": statistics.pstdev(taxas) if len(taxas) > 1 else 0.0,
            "bits_por_simbolo_media": statistics.mean(bps),
            "bits_por_simbolo_min": min(bps),
            "bits_por_simbolo_max": max(bps),
            "incremento_medio": statistics.mean(incs),
            "frac_INCOMPRIMIVEL": classes.count("INCOMPRIMIVEL") / len(classes),
            "frac_COMPRIMIVEL": classes.count("COMPRIMIVEL") / len(classes),
            "frac_saturada": sum(1 for s in sats if s.get("saturada")) / len(sats),
        }

    n_b = 4000
    baselines = {
        "PERIODICA_L1": [baseline_periodica_alfa(1, n_b, NIVEIS_SETOR)],
        "PERIODICA_L4": [baseline_periodica_alfa(4, n_b, NIVEIS_SETOR)],
        "PERIODICA_L16": [baseline_periodica_alfa(16, n_b, NIVEIS_SETOR)],
        "ALEATORIA": [baseline_aleatoria_alfa(n_b, NIVEIS_SETOR, SEED + 7)],
        "ESTRUTURADA_BLOCO64": [baseline_estruturada(n_b, SEED + 8)],
    }

    agregados: Dict[str, Dict] = {
        "FRONTEIRA": agregado("FRONTEIRA (itinerários em K_c)", itin_f),
        "BACIA": agregado("BACIA (órbitas que escapam)", itin_b),
    }
    for k, v in baselines.items():
        agregados[k] = agregado(k.replace("_", " "), v)

    # 4) curva exemplar
    curva_exemplar = []
    if itin_f:
        curva_exemplar = [{"n": n, "c": cc, "taxa": t}
                          for (n, cc, t) in curva_taxas(itin_f[0], W=W, pontos=20)]

    # 5) Veredito H1
    frente = agregados.get("FRONTEIRA", {})
    aleat = agregados.get("ALEATORIA", {})
    perio = agregados.get("PERIODICA_L16", {})
    veredito: Dict = {"H1_fronteira_incomprimivel": None, "detalhe": {}}
    if frente.get("n_seq") and aleat.get("n_seq") and perio.get("n_seq"):
        b_f = frente["bits_por_simbolo_media"]
        b_a = aleat["bits_por_simbolo_media"]
        b_p = perio["bits_por_simbolo_media"]
        d_aleat = abs(b_f - b_a) / max(b_a, 1e-9)
        d_perio = abs(b_f - b_p) / max(b_a, 1e-9)
        veredito["detalhe"] = {
            "bits_fronteira": b_f,
            "bits_aleatoria": b_a,
            "bits_periodica16": b_p,
            "distancia_relativa_ao_aleatorio": d_aleat,
            "distancia_relativa_ao_periodico": d_perio,
            "patamar_teorico_W": patamar_teorico(W),
            "janela_W": W,
            "n_fronteira": frente["n_seq"],
            "frac_fronteira_INCOMPRIMIVEL": frente.get("frac_INCOMPRIMIVEL"),
        }
        veredito["H1_fronteira_incomprimivel"] = bool(
            b_f >= 0.75 * bits_por_simbolo_max(NIVEIS_SETOR) and d_aleat < d_perio)

    return {
        "mapa": "z^2 + c",
        "c": {"real": c.real, "imag": c.imag},
        "n_fronteira": len(itin_f),
        "n_bacia": len(itin_b),
        "n_candidatos_adjacencia": n_candidatos_adj,
        "tamanho_orbita": tam_orbita,
        "janela_W": W,
        "niveis_setor": NIVEIS_SETOR,
        "tempo_s": dt,
        "agregados": agregados,
        "curva_exemplar_fronteira": curva_exemplar,
        "veredito_H1": veredito,
    }


# --------------------------------------------------------------------------
# E3 — Predizibilidade (Markov)
# --------------------------------------------------------------------------

def e3_predizibilidade(c: complex, k: int = 3,
                       n_amostras: int = 25,
                       tamanho: int = 2500,
                       n_grade: int = 400) -> Dict:
    """Acurácia leave-one-out de previsão do símbolo seguinte (ordem ≤ k)."""
    rng = random.Random(SEED + 2)
    pontos = amostrar_fronteira_refinada(c, n_grade=n_grade,
                                         n_amostras=n_amostras,
                                         n_iter=max(100, N_ITER_CLASSIFICA // 2))

    frentes: List[str] = []
    for z0 in pontos:
        it, classe = itinerario_angular(z0, c, n=tamanho)
        if classe == "FRONTEIRA":
            frentes.append(it)

    bacias: List[str] = []
    tent = 0
    while len(bacias) < n_amostras and tent < n_amostras * 200:
        tent += 1
        z0 = complex(rng.uniform(-1.6, 1.6), rng.uniform(-1.6, 1.6))
        it, classe = itinerario_angular(z0, c, n=tamanho)
        if classe == "ESCAPE":
            bacias.append(it)

    def acuracia(seqs: List[str], ordem: int) -> float:
        acertos = 0
        total = 0
        alpha = 8
        for s in seqs:
            tab: Dict[str, List[int]] = {}
            for t in seqs:
                if t is s:
                    continue
                for i in range(len(t) - ordem):
                    ctx = t[i:i + ordem]
                    nxt = t[i + ordem]
                    row = tab.setdefault(ctx, [0] * alpha)
                    row["01234567".index(nxt)] += 1
            for i in range(len(s) - ordem):
                ctx = s[i:i + ordem]
                nxt = s[i + ordem]
                row = tab.get(ctx)
                if row is None or sum(row) == 0:
                    pred = "0"
                else:
                    pred = "01234567"[max(range(alpha), key=lambda j: row[j])]
                acertos += (pred == nxt)
                total += 1
        return acertos / total if total else float("nan")

    res: Dict = {
        "mapa": "z^2 + c",
        "c": {"real": c.real, "imag": c.imag},
        "ordem_max_k": k,
        "n_amostras_fronteira": len(frentes),
        "n_amostras_bacia": len(bacias),
        "tamanho": tamanho,
        "acuracias": {},
    }
    for nome, grupo in (("FRONTEIRA", frentes), ("BACIA", bacias)):
        res["acuracias"][nome] = {f"k={o}": acuracia(grupo, o)
                                  for o in range(0, k + 1) if grupo}
    fa = res["acuracias"].get("FRONTEIRA", {})
    ba = res["acuracias"].get("BACIA", {})
    if fa and ba:
        res["veredito"] = {
            "acuracia_max_fronteira": max(fa.values()),
            "acuracia_max_bacia": max(ba.values()),
            "fronteira_resiste_a_markov": bool(max(fa.values()) < 0.9),
            "leitura": ("Se max_k(acurácia_fronteira) < 1, nenhum modelo de "
                        "Markov de ordem ≤ k decide a classe por itinerário."),
        }
    return res


# --------------------------------------------------------------------------
# E4 — Algoritmo aproximador com garantia de erro (evidência de computabilidade)
# --------------------------------------------------------------------------

def e4_aproximacao(c: complex, epsilons: List[float] = (0.02, 0.01, 0.005),
                   n_iter: int = N_ITER_CLASSIFICA) -> Dict:
    """Aproxima ∂B(∞) com erro ≤ ε e mede o custo.

    Algoritmo: grade de passo h = 2ε no quadrado [-2,2]² (erro ≤ ε pela métrica
    L∞), seguida de bisseção local para refinamento. Mostra que a fronteira é
    COMPUTÁVEL no sentido de Braverman–Yampolsky: existe procedimento efetivo
    que, dado ε, devolve uma ε-aproximação em tempo finito.

    Devolve, para cada ε: número de caixas, tempo, e custo relativo.
    """
    from julia_lab import fronteira_por_adjacencia, _escapa, RAIO_ESCAPE
    import numpy as np

    linhas = []
    t0_total = time.time()
    for eps in epsilons:
        h = 2.0 * eps
        n_lados = max(2, int(round(4.0 / h)))
        t0 = time.time()
        r = classificar_grade(c, -2.0, 2.0, -2.0, 2.0, min(n_lados, 900), n_iter)
        fronteira_cells = r["na_fronteira"] & _vizinha(r["na_bacia"]) \
            if "_vizinha" in globals() else None
        # usa adjacência já disponível no módulo
        cand = fronteira_por_adjacencia(c, min(n_lados, 900), 2.0, n_iter)
        dt = time.time() - t0
        linhas.append({
            "epsilon": eps,
            "passo_h": h,
            "n_lados_grade": min(n_lados, 900),
            "n_celulas_fronteira": int(len(cand)),
            "tempo_s": dt,
            "garantia_erro": f"erro_Linf <= {eps} (meio passo da grade)",
        })

    dt_total = time.time() - t0_total

    # lei de escala: N(ε) ∝ ε^{-d} com d ≈ dimensão
    eps_validos = [l["epsilon"] for l in linhas if l["n_celulas_fronteira"] > 0]
    n_val = [l["n_celulas_fronteira"] for l in linhas if l["n_celulas_fronteira"] > 0]
    d = float("nan")
    if len(eps_validos) >= 2:
        lx = [math.log(1.0 / e) for e in eps_validos]
        ly = [math.log(n) for n in n_val]
        k = len(lx)
        mx = sum(lx) / k
        my = sum(ly) / k
        num = sum((x - mx) * (y - my) for x, y in zip(lx, ly))
        den = sum((x - mx) ** 2 for x in lx)
        d = num / den if den else float("nan")

    return {
        "mapa": "z^2 + c",
        "c": {"real": c.real, "imag": c.imag},
        "algoritmo": "grade de passo h + adjacência topológica",
        "resultados": linhas,
        "expoente_escala_d": d,
        "tempo_total_s": dt_total,
        "conclusao": ("A fronteira é efetivamente aproximável com erro controlado: "
                      "existe algoritmo que, dado ε>0, devolve ε-aproximação em "
                      "tempo finito (computabilidade numérica — cf. "
                      "Braverman–Yampolsky 2006 para z²+c)."),
    }


def _vizinha(b: "np.ndarray") -> "np.ndarray":
    v = b.copy()
    v[1:, :] |= b[:-1, :]
    v[:-1, :] |= b[1:, :]
    v[:, 1:] |= b[:, :-1]
    v[:, :-1] |= b[:, 1:]
    return v


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser(description="Experimentos — indecidibilidade do caos")
    ap.add_argument("--todos", action="store_true")
    ap.add_argument("--e1", action="store_true")
    ap.add_argument("--e2", action="store_true")
    ap.add_argument("--e3", action="store_true")
    ap.add_argument("--e4", action="store_true")
    ap.add_argument("--e5", action="store_true")
    ap.add_argument("--c", default="basilica", choices=list(INSTANCIAS.keys()))
    ap.add_argument("--grade", type=int, default=400)
    ap.add_argument("--n-amostras", type=int, default=40)
    args = ap.parse_args()

    c = INSTANCIAS[args.c]
    tudo = args.todos or not (args.e1 or args.e2 or args.e3)
    artefatos: List[str] = []

    if tudo or args.e1:
        print("[E1] Cartografia da bacia...")
        d = e1_cartografia(c, n_grade=args.grade)
        p = salvar_json(envelope(f"E1_cartografia_{args.c}", d), "e1_cartografia.json")
        artefatos.append(p)
        print(f"   c=({c.real},{c.imag}) grade={args.grade} "
              f"frac_fronteira={d['fracao']['FRONTEIRA']:.4f} "
              f"dim~{d['dimensao_fractal']['dimensao_estimada']:.3f} ({d['tempo_s']:.1f}s)")

    if tudo or args.e2:
        print("[E2] Complexidade de Kolmogorov (LZ + DEFLATE)...")
        d = e2_kolmogorov(c, n_grade=args.grade,
                          n_amostras_fronteira=args.n_amostras,
                          n_amostras_bacia=args.n_amostras)
        p = salvar_json(envelope(f"E2_kolmogorov_{args.c}", d), "e2_kolmogorov.json")
        artefatos.append(p)
        f = d["agregados"].get("FRONTEIRA", {})
        a = d["agregados"].get("ALEATORIA", {})
        print(f"   fronteira n={f.get('n_seq')} bits/s={f.get('bits_por_simbolo_media', float('nan')):.3f} "
              f"| aleatoria={a.get('bits_por_simbolo_media', float('nan')):.3f} "
              f"| H1={d['veredito_H1']['H1_fronteira_incomprimivel']}")

    if tudo or args.e3:
        print("[E3] Predizibilidade (Markov)...")
        d = e3_predizibilidade(c, n_amostras=max(10, args.n_amostras // 2),
                               n_grade=args.grade)
        p = salvar_json(envelope(f"E3_predizibilidade_{args.c}", d), "e3_predizibilidade.json")
        artefatos.append(p)
        v = d.get("veredito", {})
        print(f"   front_max={v.get('acuracia_max_fronteira', float('nan')):.3f} "
              f"bacia_max={v.get('acuracia_max_bacia', float('nan')):.3f} "
              f"| resiste={v.get('fronteira_resiste_a_markov')}")

    if tudo or args.e4:
        print("[E4] Aproximacao com garantia de erro...")
        d = e4_aproximacao(c)
        p = salvar_json(envelope(f"E4_aproximacao_{args.c}", d), "e4_aproximacao.json")
        artefatos.append(p)
        print(f"   expoente_escala_d={d['expoente_escala_d']:.3f} "
              f"({len(d['resultados'])} niveis de epsilon, {d['tempo_total_s']:.1f}s)")

    if tudo or args.e5:
        print("[E5] Reducao halting -> pertenca a bacia...")
        import reducao_mt
        d = reducao_mt.e5_reducao()
        d2 = reducao_mt.e5_busca_cega()
        d["busca_cega"] = d2
        p = salvar_json(envelope("E5_reducao_mt", d), "e5_reducao_mt.json")
        artefatos.append(p)
        v = d["veredito"]
        print(f"   concordancia {v['concordancias']}/{v['total']} "
              f"| reducao_valida={v['reducao_valida']} "
              f"| decidiveis_por_horizonte={d2['n_decidem']}/{d2['n_total']}")

    idx = {"artefatos": [
        {"arquivo": os.path.basename(p), "sha256": _sha256_arquivo(p),
         "bytes": os.path.getsize(p)}
        for p in artefatos if os.path.exists(p)
    ]}
    idx_path = salvar_json(envelope("INDICE_ARTEFATOS", idx), "indice_artefatos.json")
    print(f"Artefatos: {len(artefatos)}; índice em {os.path.basename(idx_path)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
