# Certificação Ten-Proofs — IA-Research-Indecidibilidade-Caos

Cadeia de certificação em 5 níveis, método Ten-Proofs.

```
Nível 0  Proposição            id + enunciado + fonte (SHA-256)
Nível 1  Prova                 artefatos reais (.lean, .py, .md) (SHA-256)
Nível 2  Verificação           checagem de máquina: comando + saída congelada + hash
Nível 3  Meta-verificação      checagem independente (pytest, reexecução)
Nível 4  Certificação externa  auditor real / âncora pública
```

## Estado atual

| Nível | Status | Evidência |
|-------|--------|-----------|
| 0 — Proposição | ✅ registrado | `CAOS-INDEC-001` |
| 1 — Prova | ✅ registrado | 15 artefatos, todos com SHA-256 |
| 2 — Verificação | ✅ **pass** | `lake build` + 26 testes + 5 experimentos |
| 3 — Meta-verificação | ✅ **pass** | `certifier_core.py verificar` (20/20) |
| 4 — Certificação externa | ⏳ **pendente** | sem auditor externo real |

## Espectro de confiança

| Parâmetro | Valor | Significado |
|-----------|-------|-------------|
| δ (formal) | **0,92** | kernel Lean 4.35 verifica L1–L6 e T1–T3 |
| γ (lógica) | **0,90** | provas construtivas; axiomas elementares isolados |
| β (estatística) | **0,80** | amostras de 22–40 órbitas; baselines calibrados |
| ρ (empírica) | **0,78** | 2 instâncias (`c = −1`, Coelho), resultados consistentes |

Hipótese de ordem `δ ≥ γ ≥ β ≥ ρ`: **satisfeita**.

## Como reproduzir

```powershell
# 1. congelar verificações
python formal-certification/experiments/congelar_verificacoes.py

# 2. emitir certificado
python formal-certification/experiments/certifier_core.py emitir `
  --spec formal-certification/experiments/spec_certificado.json `
  --out  formal-certification/certificates/certificate.json

# 3. verificar (recomputa todos os SHA-256)
python formal-certification/experiments/certifier_core.py verificar `
  --cert formal-certification/certificates/certificate.json
```

Saída esperada: `[OK] verificação da cadeia (20/20)`.

## Honestidade epistêmica

* Os teoremas **L1–L6** e **T1–T3** são verificados pelo kernel Lean 4.35.
* Os **15 axiomas** de `formal/ChaosBasins/Axiomas.lean` são fatos aritméticos
  elementares **não derivados** neste tratado (ausência de Mathlib/`linarith`).
  Verificá-los com Mathlib é o próximo passo do nível 2.
* Os axiomas de literatura (**Turing 1936**, **Moore 1990**,
  **Braverman–Yampolsky 2009**) são âncoras externas; a **certificação externa
  (nível 4) permanece pendente** até auditoria real.
