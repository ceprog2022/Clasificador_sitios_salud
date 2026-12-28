# Clasificador de sitios de salud

Prototipo en Python que lee un Excel con páginas web y propone una categoría:

- `1`: médico
- `2`: clínica o grupo médico
- `0`: institución pública

Los casos que no puede decidir quedan marcados para revisión manual.

## Cómo usarlo

```
pip install pandas openpyxl requests beautifulsoup4
python clasificar_urls.py
```

El archivo de entrada es `urls.xlsx`, con las columnas `nombre` y `web`. El resultado se guarda en `urls_clasificadas.xlsx`.

## Cómo decide

Aplica reglas sobre el nombre y, si no alcanzan, sobre el título de la página. Los dominios `.gob.ar` se consideran públicos.

## Limitaciones

- Se probó con muy pocos casos, así que no hay una medida de precisión.
- Solo lee el título de la página, no el contenido.
- No lee perfiles de Google.
- Las reglas pueden equivocarse: conviene revisar los resultados.
