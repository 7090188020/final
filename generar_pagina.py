"""Ejecuta index.ipynb y genera index.html. Uso: python generar_pagina.py"""
import re
import nbformat
from nbconvert import HTMLExporter
from nbconvert.preprocessors import ExecutePreprocessor
from pygments.formatters import HtmlFormatter

TITULO = "¿Qué modelo YOLO mide mejor la tusa de maíz?"
AUTOR = "Joel Villacorta Idrogo"

nb = nbformat.read("index.ipynb", as_version=4)
ExecutePreprocessor(timeout=300, kernel_name="python3").preprocess(nb, {"metadata": {"path": "."}})
nbformat.write(nb, "index.ipynb")

# La primera celda (título y autor) se reemplaza por el encabezado de la página
intro = nb.cells[0].source.strip().split("\n\n")[-1]
nb.cells = nb.cells[1:]
cuerpo, _ = HTMLExporter(template_name="basic", exclude_input_prompt=True,
                         exclude_output_prompt=True).from_notebook_node(nb)

# Numera los títulos y arma el índice
indice, cuenta = [], [0, 0]
def numerar(m):
    nivel, texto = int(m[1]), re.sub(r'<a class="anchor-link".*?</a>', "", m[2])
    if nivel == 2:
        cuenta[0] += 1; cuenta[1] = 0
        ident = f"s{cuenta[0]}"
        indice.append(f'<li><a href="#{ident}">{texto}</a></li>')
        return f'<h1 id="{ident}">{texto}</h1>'
    cuenta[1] += 1
    ident, num = f"s{cuenta[0]}-{cuenta[1]}", f"{cuenta[0]}.{cuenta[1]}"
    indice.append(f'<li class="sub"><a href="#{ident}"><span>{num}</span> {texto}</a></li>')
    return f'<h2 id="{ident}"><span>{num}</span> {texto}</h2>'
cuerpo = re.sub(r"<h([23])[^>]*>(.*?)</h\1>", numerar, cuerpo, flags=re.S)
cuerpo = re.sub(r"<img ", '<img alt="Gráfico del análisis" ', re.sub(r' alt="[^"]*"', "", cuerpo))

css = """
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:80px}
body{margin:0;font:17px/1.55 "Source Sans 3","Source Sans Pro","Segoe UI",Arial,sans-serif;color:#343a40;background:#fff}
nav.sup{position:sticky;top:0;z-index:5;background:#f8f9fa;padding:15px 30px;display:flex;gap:26px;align-items:baseline}
nav.sup b{font-weight:400;font-size:1.2rem;color:#545b62}nav.sup a{color:#545b62;text-decoration:none}nav.sup a:hover{color:#2254c5}
.marco{display:grid;grid-template-columns:240px minmax(0,960px);gap:40px;max-width:1300px;margin:0 auto;padding:0 30px}
aside{position:sticky;top:80px;align-self:start;max-height:calc(100vh - 90px);overflow:auto;font-size:.88rem;line-height:1.3;padding-top:18px}
aside ul{list-style:none;margin:8px 0;padding:0;border-left:1px solid #dee2e6}aside li{padding:4px 0 4px 11px}aside li.sub{padding-left:19px}
aside a{color:#343a40;text-decoration:none}aside a:hover,aside a.activo{color:#2254c5}aside span{color:#6c757d}
aside li:has(a.activo){box-shadow:inset 2px 0 #2254c5}
main{padding:24px 0 70px}header h1{font-size:2.1rem;line-height:1.2;margin:8px 0 16px}
header small{display:block;color:#6c757d;text-transform:uppercase;font-size:.8rem}
h1{font-size:2rem;line-height:1.25;margin:2.6rem 0 1rem}h2{font-size:1.5rem;margin:2rem 0 1rem;padding-bottom:.4rem;border-bottom:1px solid #dee2e6}
h2 span{color:#6c757d}a{color:#2254c5}
p code,li code{color:#7d12ba;background:#f3f4f5;padding:.1em .25em;border-radius:3px;font-size:.88em}
pre{font:13px/1.5 Consolas,"Liberation Mono",Menlo,monospace;margin:0;overflow-x:auto}
.highlight{background:#f1f3f5!important;padding:10px 12px;border:1px solid #e9ecef;margin:14px 0}
.jp-OutputArea-output,.output_area{overflow-x:auto;margin:10px 0}.jp-OutputArea-output>pre{padding:0 5px}
table{border-collapse:collapse;font-size:.82rem;border:0;width:100%}th,td{padding:6px 6px;text-align:right;white-space:nowrap;border:0;border-bottom:1px solid #dee2e6}
thead th{border-bottom:2px solid #adb5bd}img{max-width:100%;height:auto;display:block}
@media(max-width:900px){.marco{display:block;padding:0 18px}aside{position:static;max-height:none}nav.sup{padding:12px 18px;gap:16px}}
"""
js = """const e=[...document.querySelectorAll('aside a')],t=e.map(a=>document.querySelector(a.getAttribute('href')));
function m(){let k=0;t.forEach((x,i)=>{if(x.getBoundingClientRect().top<120)k=i});e.forEach((a,i)=>a.classList.toggle('activo',i===k))}
addEventListener('scroll',m);m();"""

html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITULO}</title><meta name="author" content="{AUTOR}">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;600;700&display=swap">
<style>{HtmlFormatter(style="default").get_style_defs(".highlight")}{css}</style></head><body>
<nav class="sup"><b>Examen</b><a href="#">Inicio</a><a href="index.ipynb" download>Código fuente</a><a href="resultados/metricas_120_modelos.csv" download>Tabla completa</a></nav>
<div class="marco"><aside>En esta página<ul>{''.join(indice)}</ul></aside>
<main><header><h1>{TITULO}</h1><small>Autor</small>{AUTOR}<p>{intro}</p></header>{cuerpo}</main></div>
<script>{js}</script></body></html>"""
open("index.html", "w", encoding="utf-8").write(html)
print("Página generada: index.html")
