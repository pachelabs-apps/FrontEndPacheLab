# -*- coding: utf-8 -*-
"""Pasa el sitio a una versión nueva de Ozone PDF: links de descarga, código fuente,
"Versión X.Y.Z" y el aviso de actualización (data-ultima), en los 6 idiomas.

Usalo SOLO después de tocar "Publish release" en GitHub: antes de cambiar nada revisa que los
instaladores de la versión nueva ya se puedan descargar. Si no, no toca nada.

Uso (desde la carpeta del sitio):  python _idiomas/nueva_version.py 2.1.13
"""
import json, os, re, subprocess, sys, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
SITIO = os.path.dirname(AQUI)
REPO = "https://github.com/pachelabs-apps/Ozone_PDF_2/releases/download"


def actual():
    s = open(os.path.join(SITIO, "ozone-pdf.html"), encoding="utf-8").read()
    m = re.search(r'data-ultima="(\d+\.\d+\.\d+)"', s)
    if not m:
        sys.exit("No encontré data-ultima en ozone-pdf.html.")
    return m.group(1)


def existe(url):
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "pachelabs-sitio"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status < 400
    except Exception:
        return False


def main():
    if len(sys.argv) < 2 or not re.fullmatch(r"\d+\.\d+\.\d+", sys.argv[1]):
        sys.exit("Uso: python _idiomas/nueva_version.py 2.1.13")
    nueva, vieja = sys.argv[1], actual()
    if nueva == vieja:
        sys.exit(f"El sitio ya está en {nueva}.")
    archivos = re.findall(r'releases/download/v' + re.escape(vieja) + r'/([^"]+)',
                          open(os.path.join(SITIO, "ozone-pdf.html"), encoding="utf-8").read())
    faltan = []
    for a in sorted(set(archivos)):
        url = f"{REPO}/v{nueva}/{a.replace(vieja, nueva)}"
        ok = existe(url)
        print(("  [ok]    " if ok else "  [FALTA] ") + url)
        if not ok:
            faltan.append(url)
    if faltan:
        sys.exit("\nTodavía no están todos los instaladores publicados. No cambié nada.\n"
                 "Revisá que el release esté publicado (no en borrador) y volvé a probar.")
    # textos en español y traducciones: el número de versión es el mismo en todos
    cambiar = ["index.html", "ozone-pdf.html", os.path.join("_idiomas", "claves.json")] + \
              [os.path.join("_idiomas", f) for f in os.listdir(AQUI) if re.fullmatch(r"w_[a-z]+\.py", f)]
    for rel in cambiar:
        ruta = os.path.join(SITIO, rel)
        s = open(ruta, encoding="utf-8").read()
        n = s.count(vieja)
        open(ruta, "w", encoding="utf-8", newline="").write(s.replace(vieja, nueva))  # sin pasar a CRLF en Windows
        print(f"  {rel}: {n} cambios")
    subprocess.run([sys.executable, os.path.join(AQUI, "generar.py")], check=True)
    print(f"\nListo: el sitio quedó en {nueva}. Revisalo, hacé el commit y subilo (git push).")


if __name__ == "__main__":
    main()
