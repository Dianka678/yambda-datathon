"""Build the offline HTML and SVG project timeline; standard library only."""

from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DAYS = ["29.11", "30.11", "01.12", "02.12", "03.12", "04.12"]
# Group, task, first day index, exclusive last day index, critical path
TASKS = [
    ("Dianka678 · исследование и ML", "S0 Репозиторий и оба приглашения готовы", 0, 1, False),
    ("Dianka678 · исследование и ML", "R1 Вопрос, метрики и контракт", 1, 2, True),
    ("Dianka678 · исследование и ML", "R2 Эффект, охват и устойчивость", 2, 4, True),
    ("Dianka678 · исследование и ML", "M1 Постановка ML, признаки, baseline", 3, 4, False),
    ("Dianka678 · исследование и ML", "Отчёт и фактический статус ML", 4, 5, False),
    ("emergreq · данные и БД*", "D0 Аудит Parquet", 0, 2, True),
    ("emergreq · данные и БД*", "D1 Импорт и схема PostgreSQL", 0, 2, True),
    ("emergreq · данные и БД*", "D2 Аудит качества и витрина", 2, 3, True),
    ("emergreq · данные и БД*", "D3 Сборка с нуля и сверка", 3, 5, False),
    ("pakettu · продукт и показ*", "R0 Срезы Parquet и кандидаты гипотез", 0, 2, True),
    ("pakettu · продукт и показ*", "V1 Макет страницы и аудитория", 0, 2, False),
    ("pakettu · продукт и показ*", "V2 Дашборд на агрегатах R2", 2, 4, True),
    ("pakettu · продукт и показ*", "V3 Бизнес, слайды и README", 4, 5, True),
    ("Вся команда", "C1 Сверка, доступ, репетиция", 4, 5, True),
    ("Вся команда", "C2 ЧЕКПОИНТ · время уточняется", 5, 6, True),
]
COLORS = ["#315bca", "#17776d", "#8751b4", "#ac542b"]
groups = list(dict.fromkeys(row[0] for row in TASKS))
table = []
for group in groups:
    color = COLORS[groups.index(group)]
    table.append(f'<tr class="group"><th colspan="7">{escape(group)}</th></tr>')
    for _, label, start, end, critical in (r for r in TASKS if r[0] == group):
        cells = [f'<th scope="row">{escape(label)}</th>']
        for day in range(6):
            if start <= day < end:
                mark = ' class="critical"' if critical else ""
                cells.append(f'<td><span{mark} style="background:{color}" '
                             f'aria-label="Запланировано на {DAYS[day]}">●</span></td>')
            else:
                cells.append('<td class="empty">—</td>')
        table.append('<tr>' + ''.join(cells) + '</tr>')

html = '''<!doctype html>
<html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Yambda · Гант до 4 декабря 2026</title>
<style>
:root{font-family:system-ui,Segoe UI,sans-serif;color:#17243a;background:#f2f5fa}
body{max-width:1200px;margin:32px auto;padding:0 20px 32px}h1{font-size:32px;margin-bottom:8px}
.sub{color:#506079;line-height:1.55}.badge{display:inline-block;background:#fff0d9;padding:8px 12px;border-radius:8px}
.scroll{overflow-x:auto;background:white;border-radius:14px;padding:16px;margin:24px 0;box-shadow:0 4px 24px #17243a09}
table{width:100%;border-collapse:collapse;min-width:860px}th,td{border-bottom:1px solid #e5eaf1;padding:10px 8px}
thead th{font-size:14px;color:#506079}th:first-child{text-align:left;width:48%}td{text-align:center;width:8.6%}
td span{display:block;border-radius:6px;color:transparent;height:22px;min-width:52px}.critical{outline:2px solid #17243a;outline-offset:2px}
.empty{color:#cbd3df}.group th{background:#f4f7fb;padding-top:16px;color:#273f68}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px}
.card{background:white;border-radius:12px;padding:18px;line-height:1.6}.card h2{font-size:18px;margin-top:0}
.path{background:#17243a;color:white;border-radius:12px;padding:18px;font-size:18px;line-height:1.7}
a{color:#315bca}footer{margin-top:24px;font-size:14px;color:#506079;line-height:1.6}
@media print{body{margin:0;background:white}.scroll{box-shadow:none;padding:0}th,td{padding:7px}*{print-color-adjust:exact}}
</style>
<h1>Кто, что и когда делает</h1>
<p class="sub">Yambda Datathon · 29 ноября — 4 декабря 2026 · Москва<br>
План подготовки промежуточного результата. Полосы не означают выполнение задач.</p>
<p class="badge">Внутренний срок готовности: 3 декабря · Чекпоинт: 4 декабря</p>
<div class="scroll"><table><thead><tr><th>Ответственный / задача</th>'''
html += ''.join(f'<th scope="col">{day}</th>' for day in DAYS)
html += '</tr></thead><tbody>' + ''.join(table) + '''</tbody></table></div>
<p class="sub">Тёмный контур — задачи критического пути. * Роли сокомандников предварительные.
Репозиторий публичный. Статусы доступа проверяйте в задачах.</p>
<div class="path">D0 и R0 → R1. Затем D1 и R1 → D2 → R2 → V2 → V3 → C1 → C2</div>
<div class="cards">
<section class="card"><h2>30 ноября · определить вопрос</h2>
emergreq передаёт аудит Parquet, pakettu — срезы и кандидатов. Dianka678 фиксирует вопрос, выборку и метрики.
Команда утверждает поля витрины и экспорта.</section>
<section class="card"><h2>1–2 декабря · связать результат</h2>
D2 передаёт витрину → R2 считает первый эффект → V2 подключает агрегаты.
M1 начинается после фиксации задачи и не задерживает главный расчёт.</section>
<section class="card"><h2>3 декабря · проверить показ</h2>
Готовые отчёт, дашборд и слайды → общая сверка цифр, доступов и репетиция.
Назначить выступающего каждого блока и сохранить резервный показ.</section>
<section class="card"><h2>4 декабря и далее</h2>
Показать фактический прогресс по разделам ТЗ. Записать обратную связь.
Dianka678 завершает ML после чекпоинта. Сдача по презентации открытия — 6 декабря в 12:00.</section>
</div>
<footer>Дневная точность: зависимости внутри дня не означают полностью последовательные сутки.
Для V2 сначала допустим макет, реальные цифры зависят от R2. Время слота уточняется у организаторов.
При задержке — фиксированная подвыборка uid с полной доступной историей и явной подписью.<br>
<a href="team-plan.md">Подробные задачи и критерии</a> · <a href="gantt.md">Mermaid-версия</a> ·
<a href="../research/yandex-for-analytics.md">Ресерч идей</a></footer></html>'''
(ROOT / "docs/gantt.html").write_text(html, encoding="utf-8")

# Static vector preview without external assets or fonts.
width, left, col, row_h = 1440, 700, 112, 38
height = 150 + 57 * len(groups) + row_h * len(TASKS) + 105
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
       '<rect width="100%" height="100%" fill="#f2f5fa"/>',
       '<g font-family="Segoe UI,Arial,sans-serif" fill="#17243a">',
       '<text x="32" y="48" font-size="28" font-weight="700">Yambda · план до чекпоинта 4 декабря</text>',
       '<text x="32" y="80" font-size="16">2026 · Москва · плановые сроки, выполнение пока не отмечено</text>']
for i, day in enumerate(DAYS):
    svg.append(f'<text x="{left+i*col+22}" y="125" font-size="17">{day}</text>')
y = 150
for group in groups:
    color = COLORS[groups.index(group)]
    svg.append(f'<rect x="24" y="{y-20}" width="1380" height="34" rx="5" fill="#e2e9f3"/>')
    svg.append(f'<text x="34" y="{y+3}" font-size="19" font-weight="700">{escape(group)}</text>')
    y += 42
    for _, label, start, end, critical in (r for r in TASKS if r[0] == group):
        svg.append(f'<text x="34" y="{y+1}" font-size="17">{escape(label)}</text>')
        for day in range(6):
            svg.append(f'<rect x="{left+day*col}" y="{y-20}" width="{col-6}" height="27" rx="4" fill="#e5eaf1"/>')
        stroke = ' stroke="#17243a" stroke-width="2"' if critical else ''
        svg.append(f'<rect x="{left+start*col}" y="{y-20}" width="{(end-start)*col-6}" height="27" rx="4" fill="{color}"{stroke}/>')
        y += row_h
    y += 15
svg += [f'<text x="32" y="{y+15}" font-size="18" font-weight="700">D0 и R0 → R1. Затем D1 и R1 → D2 → R2 → V2 → V3 → C1 → C2</text>',
        f'<text x="32" y="{y+45}" font-size="16">* Роли предварительные. Контур — критический путь. Репозиторий публичный.</text>',
        f'<text x="32" y="{y+73}" font-size="16">3 декабря: материалы → сверка → репетиция. M1 не задерживает R2; полный ML — после чекпоинта.</text>',
        '</g></svg>']
(ROOT / "docs/gantt.svg").write_text(''.join(svg), encoding="utf-8")
print("Generated docs/gantt.html and docs/gantt.svg")
