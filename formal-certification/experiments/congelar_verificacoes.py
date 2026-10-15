"""
Congela as saídas de verificação (nível 2 da cadeia Ten-Proofs).

Gera arquivos de saída determinísticos + hashes, usados como evidência
pelo certifier em `formal-certification/certificates/certificate.json`.

Uso: python formal-certification/experiments/congelar_verificacoes.py
"""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
RES = RAIZ / "formal-certification" / "results"
RES.mkdir(parents=True, exist_ok=True)


def _sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _registrar(nome: str, conteudo: str) -> Path:
    p = RES / nome
    p.write_text(conteudo, encoding="utf-8")
    return p


def rodar(cmd, cwd, nome_saida: str) -> dict:
    try:
        r = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True,
                           timeout=1800, shell=isinstance(cmd, str))
        out = (r.stdout or "") + (r.stderr or "")
        rc = r.returncode
    except Exception as e:                       # noqa: BLE001
        out = f"EXCECAO: {e}"
        rc = -1

    cabecalho = (
        f"# comando: {cmd}\n"
        f"# diretorio: {cwd}\n"
        f"# exit_code: {rc}\n"
        f"# congelado_em: {datetime.now(timezone.utc).isoformat(timespec='seconds')}\n"
        f"# --- saída ---\n"
    )
    path = _registrar(nome_saida, cabecalho + out)
    return {"comando": cmd, "exit_code": rc, "arquivo": str(path),
            "sha256": _sha256(path), "resultado": "pass" if rc == 0 else "fail"}


def main() -> int:
    res = {}

    # 1. Lean (kernel) — o mais importante
    res["lean_build"] = rodar(["lake", "build"], RAIZ / "formal",
                              "lean_build.txt")

    # 2. pytest (meta-verificação do verificador experimental)
    res["pytest"] = rodar([sys.executable, "-m", "pytest", "tests", "-v", "--tb=short"],
                          RAIZ, "pytest.txt")

    # 3. experimentos completos (Basílica)
    res["experimentos"] = rodar(
        [sys.executable, "experiments/run_experiments.py", "--todos",
         "--c", "basilica", "--grade", "500", "--n-amostras", "40"],
        RAIZ, "experimentos.txt")

    indice = {
        "schema": "verificacoes-congeladas/v1",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "verificacoes": res,
        "todos_passaram": all(v["resultado"] == "pass" for v in res.values()),
    }
    idx_path = RES / "indice_verificacoes.json"
    idx_path.write_text(
        __import__("json").dumps(indice, ensure_ascii=False, indent=2),
        encoding="utf-8")

    for k, v in res.items():
        print(f"{k:15s} {v['resultado']:5s} exit={v['exit_code']} -> {v['arquivo']}")
    print(f"todos_passaram = {indice['todos_passaram']}")
    return 0 if indice["todos_passaram"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
