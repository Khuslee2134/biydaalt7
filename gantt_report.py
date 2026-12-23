"""Render actual schedule results as a standalone HTML report (no packages)."""
from html import escape
from pathlib import Path

COLORS = ("#24678e", "#5779b5", "#a16422", "#227657", "#8b5b98", "#aa4d5e", "#477a7b")

def save_report(path, processes, quantum, results):
    names = {p.name: COLORS[i % len(COLORS)] for i, p in enumerate(processes)}
    names["IDLE"] = "#718096"
    def table(headers, rows):
        labels = "".join(f"<th>{escape(str(x))}</th>" for x in headers)
        cells = "".join("<tr>" + "".join(f"<td>{escape(str(x))}</td>" for x in row) + "</tr>" for row in rows)
        return "<table><thead><tr>" + labels + "</tr></thead><tbody>" + cells + "</tbody></table>"
    legend = "".join(f'<span style="--swatch:{c}"><i></i>{escape(n)}</span>' for n,c in names.items())
    comparison = table(["Алгоритм","Дундаж эргэлт","Дундаж хүлээлт","CPU switches"],
                [(a,f"{d[2]:.2f}",f"{d[3]:.2f}",d[4]) for a,d in results])
    outputs = []
    for algorithm, (gantt, rows, turn, wait, switches) in results:
        end = gantt[-1][2]
        segments = []
        for name, begin, finish in gantt:
            pct = (finish - begin) / end * 100
            label = escape(name)
            segments.append(f'<div class="segment" style="flex-basis:{pct:.9f}%;background:{names[name]}" title="{label}: {begin}–{finish}"><b>{label}</b><small>{begin}–{finish}</small></div>')
        outputs.append(f'''<section><h2>{escape(algorithm)}</h2><div class="scroll"><div class="timeline">{"".join(segments)}</div></div><p class="interval">Нийт хугацаа: 0–{end}</p>
        {table(["Процесс","Ирэх","Ажиллах","Эхлэх","Дуусах","Эргэлт","Хүлээлт"], rows)}
        <p>Дундаж эргэлт: <strong>{turn:.2f}</strong> · Дундаж хүлээлт: <strong>{wait:.2f}</strong> · CPU switches: <strong>{switches}</strong></p></section>''')
    process_table = table(["Процесс","Ирэх хугацаа","Ажиллах хугацаа"], [(p.name,p.arrival,p.burst) for p in processes])
    report = f'''<!doctype html><html lang="mn"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>CPU Scheduler Simulator — DOST313</title><style>
*{{box-sizing:border-box}}body{{background:#f1f5f7;color:#172f3e;font:16px system-ui,sans-serif;margin:0}}main{{max-width:1050px;margin:auto;padding:36px 24px}}header{{margin-bottom:26px}}h1{{font-size:clamp(26px,4vw,42px);line-height:1.15;margin:0 0 8px}}p{{line-height:1.5}}section{{background:white;padding:24px;margin:20px 0;border:1px solid #d4dee4;border-radius:10px}}h2{{margin:0 0 15px;font-size:23px}}table{{border-collapse:collapse;width:100%;margin:14px 0;font-variant-numeric:tabular-nums;font-size:15px}}th,td{{padding:10px 9px;text-align:right;border-bottom:1px solid #dce5e9}}th:first-child,td:first-child{{text-align:left}}th{{background:#e3edf2;color:#183c4b}}.scroll{{overflow-x:auto}}.timeline{{display:flex;gap:0;min-width:750px;border-radius:5px;overflow:hidden;min-height:56px}}.segment{{display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:inset -1px 0 rgba(255,255,255,.65);color:#fff;flex-grow:0;flex-shrink:0;overflow:hidden;padding:2px;white-space:nowrap;text-shadow:0 1px 1px #0005}}.segment small{{font-size:10px}}.interval{{color:#536674;font-size:13px}}.legend{{display:flex;flex-wrap:wrap;gap:16px;color:#354c59}}.legend span{{display:flex;gap:6px;align-items:center}}.legend i{{background:var(--swatch);width:12px;height:12px;border-radius:2px}}footer{{font-size:13px;color:#506470}}@media(max-width:650px){{main{{padding:20px 14px}}section{{padding:14px;overflow:auto}}th,td{{padding:7px 5px;font-size:12px}}}}@media print{{body{{background:white}}main{{max-width:none;padding:0}}section{{break-inside:avoid;box-shadow:none}}.timeline{{min-width:0}}*{{print-color-adjust:exact;-webkit-print-color-adjust:exact}}}}
</style></head><body><main><header><p>DOST313 Үйлдлийн системийн онол | Бие даалт №7</p><h1>CPU төлөвлөлтийн симулятор</h1><p>Enkhtugs Khuselbaatar · Анги 4 · Журнал 24 · Вариант 4</p></header>
<section><h2>Оролтын өгөгдөл</h2>{process_table}<p>Round Robin quantum: <b>{quantum}</b></p></section>
<section><h2>Алгоритмын харьцуулалт</h2>{comparison}<div class="legend">{legend}</div></section>
{"".join(outputs)}
<footer>Python симулятороос бодитоор тооцсон үр дүн. Эргэлт = дуусах − ирэх. Хүлээлт = эргэлт − ажиллах. Шалгах багшийн gantt.ps1 скриптийн үр дүнг орлоогүй.</footer></main></body></html>'''
    Path(path).write_text(report, encoding="utf-8")
