#!/usr/bin/env python3
"""Crea los ZIP de Agentzzz Lite en dist/. Uso: python armar_zip.py

Las guías se escriben en agentzzz/guias. Si ese repositorio está al lado, primero las copia de ahí a references/.
"""
import re
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
CARPETA = "skills/agentzzz-lite"
GUIAS = RAIZ / CARPETA / "references"

origen = RAIZ.parent / "agentzzz" / "guias"
if origen.is_dir():
    GUIAS.mkdir(exist_ok=True)
    nuevas = {g.name: g.read_text(encoding="utf-8") for g in origen.glob("*.md")}
    for vieja in GUIAS.glob("*.md"):
        if vieja.name not in nuevas:
            vieja.unlink()
            print(f"references/{vieja.name}: quitada")
    for nombre, texto in sorted(nuevas.items()):
        destino = GUIAS / nombre
        if not destino.is_file() or destino.read_text(encoding="utf-8") != texto:
            destino.write_bytes(texto.encode("utf-8"))
            print(f"references/{nombre}: actualizada")

# Todas las guías que nombra la skill tienen que estar, y al revés.
nombradas = set(re.findall(r"`(?:references/)?([a-z]+\.md)`", (RAIZ / CARPETA / "SKILL.md").read_text(encoding="utf-8")))
presentes = {g.name for g in GUIAS.glob("*.md")}
if nombradas != presentes:
    sys.exit(f"SKILL.md y references/ no coinciden: {sorted(nombradas ^ presentes)}")

ARCHIVOS = [f"{CARPETA}/SKILL.md", *(f"{CARPETA}/references/{n}" for n in sorted(presentes))]
ZIPS = {
    "agentzzz-lite-skill.zip": {a.removeprefix("skills/"): a for a in ARCHIVOS},
    "agentzzz-lite-plugin.zip": {a: a for a in [".claude-plugin/plugin.json", *ARCHIVOS]},
}

(RAIZ / "dist").mkdir(exist_ok=True)
for nombre, contenido in ZIPS.items():
    with zipfile.ZipFile(RAIZ / "dist" / nombre, "w") as z:
        for dentro, origen in contenido.items():
            info = zipfile.ZipInfo(dentro)  # fecha fija (1980): mismo ZIP en cada ejecución
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o644 << 16
            # read_text unifica los saltos de línea de Windows.
            z.writestr(info, (RAIZ / origen).read_text(encoding="utf-8").encode("utf-8"))
    print(f"dist/{nombre}")
