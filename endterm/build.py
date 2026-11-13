#!/usr/bin/env python3
"""Build one self-contained endterm.html from src/*.md (pandoc -> fragments)."""
import re, subprocess, pathlib, html
root = pathlib.Path(__file__).parent
ORDER = [
 ("index","Главная","Главная",None),
 ("l1","Лекция 1","Л1","Когнитивные технологии и системы"),
 ("l2","Лекция 2","Л2","Восприятие, внимание, память, обучение"),
 ("l3","Лекция 3","Л3","Представление знаний"),
 ("l4","Лекция 4","Л4","Рассуждение, эвристики, искажения"),
 ("l5","Лекция 5","Л5","Современные когнитивные системы ИИ"),
 ("l6","Лекция 6","Л6","Решения и СППР"),
 ("l7","Лекция 7","Л7","WSM, TOPSIS, WPM, AHP"),
 ("l8","Лекция 8","Л8","Риск и неопределённость"),
 ("wsm","WSM","WSM: формулы","Метод WSM: формулы и алгоритм"),
 ("wsm-tasks","Задачи","Разбор задач","Разобранные задачи WSM"),
 ("practice","Тренировка","Тренировка","Задачи для тренировки"),
 ("test","Тест","Тест 1–8","Тест по теории 1–8"),
 ("cheatsheet","Шпаргалка","Шпаргалка","Шпаргалка"),
]
def frag(path):
    s = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n", s, re.S)
    meta, body = {}, s
    if m:
        for line in m.group(1).splitlines():
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip().strip('"')
        body = s[m.end():]
    out = subprocess.run(
        ["pandoc","-f","markdown+fenced_divs+raw_html+pipe_tables+bracketed_spans+tex_math_dollars","-t","html5","--math-method=mathml"],
        input=body, capture_output=True, text=True, check=True).stdout
    return meta, out
secs, navs = [], []
for id_, tab, short, nav in ORDER:
    p = root/"src"/f"{id_}.md"
    if not p.exists(): continue
    meta, body = frag(p)
    lead = f'<p class="lead">{html.escape(meta["lead"])}</p>' if meta.get("lead") else ""
    secs.append(f'<section class="page" id="{id_}" data-short="{html.escape(short)}"><h1>{html.escape(meta.get("title",tab))}</h1>{lead}{body}</section>')
    navs.append((id_, nav or "Главная"))
nav_html = ""
groups = {"l1":"Лекции","wsm":"Расчёты (только WSM)","test":"Повторение"}
for i,(id_,t) in enumerate(navs):
    if id_ in groups: nav_html += f'<div class="grp">{groups[id_]}</div>'
    num = f'<span class="num">{id_[1]}</span>' if re.fullmatch(r"l\d", id_) else ""
    nav_html += f'<a href="#{id_}">{num}{html.escape(t)}</a>'
page = f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Эндтерм: когнитивные технологии и СППР</title>
<style>{(root/'style.css').read_text()}</style><noscript><style>section.page{{display:block!important;margin-bottom:50px}}#tabs,#all-btn,#menu-btn{{display:none}}</style></noscript></head>
<body>
<div id="top"><div id="bar"><button id="menu-btn" aria-label="Меню">☰</button><div id="cur"></div><button id="all-btn">Всё подряд</button></div><div id="tabs"></div></div>
<div id="drawer"><div class="shade"></div><nav>{nav_html}<div id="prog"></div></nav></div>
<main>{''.join(secs)}</main>
<script>{(root/'app.js').read_text()}</script>
</body></html>"""
(root/"endterm.html").write_text(page)
print("built", len(secs), "sections,", len(page)//1024, "KB")
