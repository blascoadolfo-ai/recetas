"""Genera el sitio estático de recetas para HomeView: una página por receta, con sus datos
schema.org/Recipe escritos en el HTML (sin depender de JavaScript) y carga completa al abrir.
Uso: python3 build.py URL_BASE   (lee recetas.json, escribe el HTML junto a este archivo)"""
import json, sys, html, pathlib
base = sys.argv[1].rstrip('/')
here = pathlib.Path(__file__).parent
R = json.loads((here/'recetas.json').read_text())
out = here
e = html.escape
CSS = (here/'estilo.css').read_text()

def page(title, body, extra=''):
    return f'''<!DOCTYPE html>
<html lang="es-MX">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{e(title)}</title>
{extra}<style>
{CSS}</style>
</head>
<body>
{body}
</body>
</html>
'''

def dur(m):
    return f'{m//60} h' + (f' {m%60} min' if m % 60 else '') if m >= 60 else f'{m} min'

def hora(c, m):
    v = (int(c[:2])*60 + int(c[3:]) - m) % 1440
    return f"{(v//60 - 1) % 12 + 1}:{v%60:02d} {'am' if v < 720 else 'pm'}"

for r in R:
    ld = {"@context": "https://schema.org", "@type": "Recipe", "name": r['nombre'], "description": r['desc'],
          "image": [f"{base}/{r['foto']}"], "inLanguage": "es-MX",
          "author": {"@type": "Person", "name": "Adolfo Blasco"},
          "recipeCategory": "Plato fuerte", "recipeYield": f"{r['porciones']} porciones",
          "prepTime": r['prep'], "cookTime": r['coccion'], "totalTime": r['total'],
          "recipeIngredient": r['ing'],
          "recipeInstructions": [{"@type": "HowToStep", "name": p['n'], "text": p['x']} for p in r['pasos']]}
    data = json.dumps(ld, ensure_ascii=False, indent=1).replace('<', '\\u003c')
    ing = ''.join(f'<li>{e(x)}</li>' for x in r['ing'])
    pasos = ''.join(f"<li><h3>{e(p['n'])}</h3><p>{e(p['x'])}</p>" +
                    (f"<p class=\"ant\">{hora(r['cena'], p['antes']) + ', ' if r.get('cena') else 'Empieza '}{dur(p['antes'])} antes de servir</p>" if p['antes'] else '') + '</li>' for p in r['pasos'])
    body = f'''<header><a href="{base}/">‹ Todas las recetas</a>
<div class="hero"><div><h1>{e(r['nombre'])}</h1><p>{e(r['desc'])} {e(r['resumen'])}.</p></div><img src="{base}/{r['foto']}" alt=""></div></header>
<main><h2>Ingredientes</h2><ul>{ing}</ul><h2>Pasos</h2><ol>{pasos}</ol><p class="ant">{e(r['nota'])}</p><p class="ant"><a href="{r['fuente']}">{e(r['credito'])}</a></p></main>'''
    (out/f"{r['id']}.html").write_text(page(r['nombre'], body, f'<script type="application/ld+json">\n{data}\n</script>\n'))

cards = ''.join(f'''<a class="card" href="{base}/{r['id']}.html"><img src="{base}/{r['foto']}" alt=""><div><h2>{e(r['nombre'])}</h2><p>{e(r['resumen'])}</p></div></a>''' for r in R)
(out/'index.html').write_text(page('Recetario Montecarlo', f'<header><h1>Recetario Montecarlo</h1></header><main>{cards}</main>'))
(out/'.nojekyll').write_text('')
print('ok', len(R))
