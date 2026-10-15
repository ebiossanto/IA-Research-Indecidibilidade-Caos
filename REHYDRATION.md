# REHYDRATION.md — Reconstrução completa do laboratório

> Este repositório é **autossuficiente**: tudo necessário para reproduzir os
> resultados está aqui ou é instalável com os comandos abaixo.

## Requisitos

| Componente | Versão testada | Instalação |
|------------|----------------|------------|
| Python | 3.12 | `winget install Python.Python.3.12` |
| numpy | 2.5 | `pip install numpy` |
| pytest | 9.x | `pip install pytest` |
| Lean 4 | 4.35.0 | `elan toolchain install leanprover/lean4:4.35.0` |
| lake | 5.0.0 | vem com elan |
| Git | 2.56 | `winget install Git.Git` |

**Não** são necessárias dependências externas de SAT/SMT: o tratado Lean usa o
núcleo puro (sem Mathlib) e os experimentos usam apenas numpy + stdlib.

## Passos

```powershell
# 1. Clonar
git clone https://github.com/ebiossanto/IA-Research-Indecidibilidade-Caos.git
cd IA-Research-Indecidibilidade-Caos

# 2. Dependências Python
pip install -r requirements.txt

# 3. Toolchain Lean
elan toolchain install leanprover/lean4:4.35.0

# 4. Compilar o tratado formal
cd formal
lake build
cd ..

# 5. Testes reproduzíveis
python -m pytest tests -v

# 6. Experimentos
python experiments/run_experiments.py --todos --c basilica --grade 500 --n-amostras 40
python experiments/run_experiments.py --todos --c coelho  --grade 400 --n-amostras 30

# 7. Certificação
python formal-certification/experiments/congelar_verificacoes.py
python formal-certification/experiments/certifier_core.py emitir --spec formal-certification/experiments/spec_certificado.json --out formal-certification/certificates/certificate.json
python formal-certification/experiments/certifier_core.py verificar --cert formal-certification/certificates/certificate.json
```

## Verificação de integridade

```powershell
# Confere que os artefatos correspondem aos hashes do certificado
python formal-certification/experiments/certifier_core.py verificar --cert formal-certification/certificates/certificate.json
# Esperado: [OK] verificação da cadeia (20/20)
```

## Problema conhecido: caminhos com acento

O `lake` falha em caminhos contendo acentos (ex.: `C:\Users\Euzébio\...`),
com `error code 4058`. **Solução:** trabalhar num diretório ASCII puro
(ex.: `C:\IC-Caos`) ou criar uma junction ASCII:

```powershell
New-Item -ItemType Junction -Path C:\IC -Target "<caminho real do projeto>"
```

Vide `docs/TROUBLESHOOTING.md`.

## Estrutura

```
IA-Research-Indecidibilidade-Caos/
├── README.md                        visão geral + status
├── REHYDRATION.md                   este guia
├── requirements.txt
├── formal/                          tratado Lean 4 (lake build)
│   ├── Raiz.lean
│   ├── lakefile.lean, lean-toolchain
│   └── ChaosBasins/{Basic,Axiomas,Lemas,Computabilidade}.lean
├── experiments/                     simulações + métricas
│   └── results/                     saídas congeladas (JSON + SHA-256)
├── tests/                           testes reproduzíveis (26)
├── traceability/                    matemática ↔ código ↔ teste
├── docs/                            PIPELINE, RESULTADOS, TROUBLESHOOTING
└── formal-certification/             cadeia Ten-Proofs (níveis 0–4)
```
