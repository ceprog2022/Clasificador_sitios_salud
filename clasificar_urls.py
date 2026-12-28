"""Clasifica registros: 1 = médico, 2 = clínica o grupo, 0 = institución pública.
Lee urls.xlsx (columnas: nombre, web) y genera urls_clasificadas.xlsx.
Instalar: pip install pandas openpyxl requests beautifulsoup4
"""
import re
import unicodedata
import pandas as pd
import requests
from urllib.parse import urlparse
from bs4 import BeautifulSoup

REGLAS = {
    0: [r"hospital (publico|municipal|provincial|nacional|general)", r"ministerio de salud", r"centro de salud municipal"],
    2: [r"\bclinica\b", r"centro medico", r"sanatorio", r"consultorios", r"policonsultorio", r"instituto (privado|medico)"],
    1: [r"\bdr\b", r"\bdra\b", r"\bdoctora?\b"],
}

def limpiar(texto):
    texto = unicodedata.normalize("NFKD", str(texto).lower())
    return "".join(c for c in texto if not unicodedata.combining(c))

def titulo_web(url):
    try:
        r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        sopa = BeautifulSoup(r.text, "html.parser")
        return sopa.title.get_text() if sopa.title else ""
    except requests.RequestException:
        return ""

def clasificar(texto):
    texto = limpiar(texto)
    for tipo, patrones in REGLAS.items():  # primero pública, después grupo, al final médico
        if any(re.search(p, texto) for p in patrones):
            return tipo
    return None

def clasificar_fila(nombre, web):
    tipo = clasificar(nombre) if isinstance(nombre, str) else None
    if tipo is not None or not isinstance(web, str) or not web.startswith("http"):
        return tipo
    if (urlparse(web).hostname or "").endswith(".gob.ar"):
        return 0
    titulo = titulo_web(web)
    if re.search(r"^\s*los \d+ ", limpiar(titulo)):  # listado de varios profesionales
        return None
    return clasificar(titulo)

df = pd.read_excel("urls.xlsx")
tipos = [clasificar_fila(f.get("nombre"), f.get("web")) for _, f in df.iterrows()]
df["tipo"] = pd.array(tipos, dtype="Int64")
df["revisar_a_mano"] = ["SI" if t is None else "" for t in tipos]
df.to_excel("urls_clasificadas.xlsx", index=False)
print(f"{len(df)} registros, {tipos.count(None)} para revisar a mano")
