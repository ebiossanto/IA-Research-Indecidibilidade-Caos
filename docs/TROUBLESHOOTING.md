# TROUBLESHOOTING

## 1. `lake build` falha com `error code: 4058` / "no such file or directory"

**Causa:** o caminho do projeto contém acentos (ex.: `C:\Users\Euzébio\...`).
O `lake`/`lean` (binários MinGW) não resolvem esses caminhos.

**Solução:** usar um diretório ASCII puro.

```powershell
New-Item -ItemType Junction -Path C:\IC -Target "C:\Users\Euzebio Soares\...\projeto"
cd C:\IC\formal
lake build
```

## 2. Lean: `unknown identifier 'ℕ'` / `OfNat ℕ 0`

**Causa:** o arquivo está em modo *bare* (sem prelude); as notações unicode
(`ℕ`, `ℝ`, `∀`, `∃`, `∧`) não estão carregadas.

**Solução:** começar o arquivo com `import Init` (ou `import Init.Prelude`) e
usar `Nat`/`Rat` em vez de `ℕ`/`ℝ`.

## 3. Lean: `unexpected token '*'` em um identificador

**Causa:** nomes como `x*` contêm `*`, inválido em identificador Lean.

**Solução:** usar `xstar` (ou `x'`).

## 4. Lean: `axiom` provoca warning

`axiom` é aceito; o warning (se houver) é sobre axiomas inseguros. É
intencional e documentado em `formal/ChaosBasins/Axiomas.lean`.

## 5. pytest coleta funções importadas como testes

**Causa:** `from julia_lab import teste_escape_condicional` — o nome começa com
`test` e o pytest o coleta.

**Solução:** importar com alias (`... as _teste_escape`).

## 6. Console Windows: `UnicodeEncodeError` ao imprimir `≈`, `ε`, `∂`

**Solução:** no início do script:

```python
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
```

## 7. `lake build` compila apenas a raiz e reclama de imports

**Causa:** `lean_lib` sem `roots` explícitos para os submódulos.

**Solução:**

```lean
@[default_target]
lean_lib Raiz where
  roots := #[`Raiz, `ChaosBasins.Basic, `ChaosBasins.Axiomas,
             `ChaosBasins.Lemas, `ChaosBasins.Computabilidade]
```

## 8. Certificado falha em `nivel2_output`

**Causa:** o caminho no `spec` é relativo à **raiz do projeto**, não a
`formal-certification/`.

**Solução:** usar `formal-certification/results/...` no `spec`.

## 9. Amostras de fronteira "escapam" no itinerário longo

**Causa:** pontos refinados por bisseção com δ grande ainda estão a ~10⁻³ da
fronteira; com horizontes muito longos, a órbita eventualmente cai na bacia.

**Solução:** aumentar `niveis` de bisseção (padrão 45) ou reduzir `delta`.
Os testes aceitam ≥ 1 órbita longa entre as amostras.
