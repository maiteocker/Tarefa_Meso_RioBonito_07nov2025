# -*- coding: utf-8 -*-
"""Gera index.html (GitHub Pages, Parte 1 + Parte 2) e apresentacao_parte2.html
para o caso Rio Bonito do Iguaçu – PR (07/11/2025), lendo dados/metricas_wrf_riobonito_07nov2025.json
e metpack/metricas.json."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
W = json.loads((BASE / "dados/metricas_wrf_riobonito_07nov2025.json").read_text(encoding="utf-8"))
P1 = json.loads((BASE / "metpack/metricas.json").read_text(encoding="utf-8"))
T = {r["variavel"]: r for r in W["tabela_maximos"]}
SLUG = "riobonito_07nov2025"
CITY = "Rio Bonito do Iguaçu"


def f(v, d=1):
    return f"{float(v):.{d}f}".replace(".", ",")


PICO = W["it_pico"][11:16]
ALVO = W["it_alvo"][11:16]
COORD = f"{f(W['city_lat'],3)}°, {f(W['city_lon'],3)}°"

p1_ins = P1["instavel"]
p1_neu = P1["neutra"]
p1_est = P1["estavel"]
fz_neu_km = p1_neu["freezing_z_m"] / 1000.0
fz_ins_km = p1_ins["freezing_z_m"] / 1000.0
em_rev = p1_ins["emanuel"]["max_cape_rev_Jkg"]
em_pse = p1_ins["emanuel"]["max_cape_pseudo_Jkg"]
em_red = 100.0 * (1.0 - em_rev / em_pse)

CSS_INDEX = """
:root { --bg:#0b132b; --card:#131e3a; --border:#2e4066; --txt:#f8fafc; --muted:#94a3b8; --cyan:#38bdf8; --amber:#fbbf24; --rose:#f87171; --emerald:#34d399; }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--txt); font:16px/1.6 system-ui,sans-serif; }
main { max-width:1240px; margin:0 auto; padding:24px 18px 60px; }
.hero { background:var(--card); border:1px solid var(--border); border-radius:14px; padding:26px 28px; }
.badge { color:var(--cyan); font-weight:700; font-size:13px; letter-spacing:.04em; }
h1 { margin:6px 0 10px; font-size:30px; }
h2 { color:var(--cyan); border-bottom:2px solid var(--border); padding-bottom:6px; }
h3 { color:var(--amber); }
section { background:var(--card); border:1px solid var(--border); border-radius:14px; padding:20px 26px; margin-top:22px; }
.kpis { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin:16px 0; }
.kpi { background:#0f172a; border:1px solid var(--border); border-radius:10px; padding:12px; display:flex; flex-direction:column; }
.kpi span { color:var(--muted); font-size:13px; } .kpi b { font-size:22px; color:var(--amber); } .kpi small { color:var(--txt); }
.links { display:flex; flex-wrap:wrap; gap:8px; }
.links a { background:#1e293b; border:1px solid var(--border); border-radius:8px; padding:6px 12px; color:var(--txt); text-decoration:none; font-size:14px; }
.links a.destaque { border-color:var(--amber); color:var(--amber); }
.grid2 { display:grid; grid-template-columns:1fr 1fr; gap:16px; }
.grid4 { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; }
figure { margin:0; background:#0f172a; border:1px solid var(--border); border-radius:10px; padding:8px; }
figure img { width:100%; border-radius:6px; display:block; }
figcaption { margin-top:6px; font-size:13px; color:var(--muted); }
code { background:#0f172a; color:var(--amber); padding:1px 5px; border-radius:4px; }
table { width:100%; border-collapse:collapse; font-size:14px; margin-top:10px; }
th, td { border:1px solid var(--border); padding:6px 8px; text-align:left; vertical-align:top; }
th { background:#1e293b; color:var(--cyan); }
.destaque-box { background:#0f172a; border-left:4px solid var(--amber); padding:12px 16px; border-radius:6px; margin-bottom:12px; }
.abas { display:flex; flex-wrap:wrap; gap:6px; margin:8px 0; }
.btn3d { background:#1e293b; color:var(--txt); border:1px solid var(--border); border-radius:6px; padding:5px 10px; cursor:pointer; }
.btn3d.ativo { border-color:var(--amber); color:var(--amber); }
iframe { width:100%; height:640px; border:1px solid var(--border); border-radius:10px; background:#fff; }
a { color:var(--cyan); }
li { margin-bottom:6px; }
@media (max-width:900px) { .kpis, .grid2, .grid4 { grid-template-columns:1fr; } }
"""

pdf1 = f"apresentacao/apresentacao_meso_{SLUG}.pdf"
pptx1 = f"apresentacao/apresentacao_meso_{SLUG}.pptx"
pdf1_lab = f"apresentacao/apresentacao_parte1_lab_{SLUG}.pdf"
pptx1_lab = f"apresentacao/apresentacao_parte1_lab_{SLUG}.pptx"
pdf2 = f"apresentacao/apresentacao_wrf_{SLUG}.pdf"
pptx2 = f"apresentacao/apresentacao_wrf_{SLUG}.pptx"
nml_in = f"rodadas/r1_{SLUG}/namelist.input"

rows_tab = "\n".join(
    f'            <tr><td><code>{r["variavel"]}</code> — {r["nome"].split(" (")[0]}</td>'
    f'<td style="text-align:right"><b>{f(r["max_g_kg"],3)}</b></td><td style="text-align:right">{f(r["altura_km"],2)}</td>'
    f'<td style="text-align:right">{f(r["temperatura_C"],1)}</td><td style="text-align:right">{f(r["pressao_hPa"],1)}</td>'
    f'<td style="text-align:right">{f(r["limiar_g_kg"],2)}</td></tr>'
    for r in W["tabela_maximos"])

figs3d = "\n".join(
    f'      <figure><img src="figuras/3d_{v}.png" alt="3D {v}"><figcaption>{T[v]["nome"]} ≥ {f(T[v]["limiar_g_kg"],2)} g/kg — máx {f(T[v]["max_g_kg"],3)} g/kg a {f(T[v]["altura_km"],2)} km</figcaption></figure>'
    for v in ["QCLOUD", "QRAIN", "QICE", "QSNOW", "QGRAUP", "QHAIL", "SLW"])
btns = "\n".join(f'      <button type="button" onclick="troca3d(\'{v}\', this)" class="btn3d">{v}</button>'
                 for v in ["QCLOUD", "QRAIN", "QICE", "QSNOW", "QGRAUP", "QHAIL", "SLW"])

index = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>WRF-ARW 07/11/2025 — {CITY} – PR (FSC7116)</title>
<style>{CSS_INDEX}</style>
</head>
<body>
<main>
  <div class="hero">
    <span class="badge">UFSC • FSC7116 Meteorologia de Mesoescala • Seminário Final (Parte 1: Sondagens + Parte 2: WRF-ARW 3D)</span>
    <h1>Simulação WRF-ARW — {CITY} – PR (07/11/2025)</h1>
    <p><b>Observação oficial (Defesa Civil / Simepar):</b> Tornado <b>F4</b> (~17:30–18:00 BRT / 20:30–21:00 UTC), ventos estimados entre <code>333 e 418 km/h</code>, ~90% da área urbana atingida, 6 óbitos e &gt;800 atendimentos. Simulação explícita (<code>18 / 6 / 2 km</code>) com <b>Milbrandt-Yau 2 momentos</b> (<code>mp_physics = 9</code>) e ERA5 (<code>3 h</code>).</p>
    <div class="kpis">
      <div class="kpi"><span>Pico REFL_10CM ({PICO}Z 08/11)</span><b>{f(W['refl_max_pico_dbz'],1)} dBZ</b><small>Alvo ({ALVO}Z): {f(W['refl_max_alvo_dbz'],1)} dBZ ({f(W['refl_max_alvo_dist_city_km'],1)} km)</small></div>
      <div class="kpi"><span>Ascendente Máxima (W)</span><b>{f(W['w_max_stag_ms'],1)} m/s</b><small>centro de massa: {f(W['w_max_pico_ms'],2)} m/s ({f(W['w_max_pico_dist_city_km'],1)} km)</small></div>
      <div class="kpi"><span>QGRAUP / QHAIL / SLW</span><b>{f(T['QGRAUP']['max_g_kg'],2)} / {f(T['QHAIL']['max_g_kg'],2)} / {f(T['SLW']['max_g_kg'],2)}</b><small>máximos em g/kg no d03 (2 km)</small></div>
      <div class="kpi"><span>Chuva / HAILCAST Solo</span><b>{f(W['chuva_acumulada_max_mm'],1)} / {f(W['hail_max_d03_mm'],1)} mm</b><small>na cidade: {f(W['chuva_acumulada_city_mm'],1)} / {f(W['hail_max_city_mm'],1)} mm</small></div>
    </div>
    <div class="links">
      <a class="destaque" href="index_parte1.html">Parte 1: Diagnóstico Completo (Web)</a>
      <a href="apresentacao_parte1.html">Parte 1: Slides Web Interativos</a>
      <a href="{pdf1}">Parte 1: Defesa Oral (PDF)</a>
      <a href="{pdf1_lab}">Parte 1: Laboratório &amp; QC (PDF)</a>
      <a class="destaque" href="{pdf2}">Parte 2: Slides WRF (PDF)</a>
      <a href="{pptx2}">Parte 2: Slides WRF (.pptx)</a>
      <a href="apresentacao_parte2.html">Parte 2: Slides Web Interativos</a>
      <a href="Seminario_plot_sounding_{SLUG}.ipynb">Notebook Parte 1 (.ipynb)</a>
      <a href="RELATORIO_RODADA.md">RELATORIO_RODADA.md</a>
      <a href="wps/namelist.wps">namelist.wps</a>
      <a href="{nml_in}">namelist.input</a>
    </div>
  </div>

  <section>
    <h2>0. Conexão Direta com a Parte 1: Sondagens SBFI (83827) &amp; Emanuel (1994)</h2>
    <p>O diagnóstico observacional dos três regimes em <b>Foz do Iguaçu — Cataratas (SBFI 83827)</b> (<code>-25,51°, -54,58°</code>, <code>180 m</code>) está detalhado em <a href="index_parte1.html">index_parte1.html</a> e <a href="apresentacao_parte1.html">apresentacao_parte1.html</a>:</p>
    <ul>
      <li><b>Regimes Termodinâmicos (Parte 1):</b> <b>Estável</b> (<code>06/11 12Z</code>: <code>MUCAPE = {f(p1_est['mucape_Jkg'])} J/kg</code>, <code>PW = {f(p1_est['pw_mm'])} mm</code>), <b>Neutro — dia do evento</b> (<code>07/11 12Z</code>: <code>T/Td = {f(p1_neu['t_sfc_C'])}/{f(p1_neu['td_sfc_C'])} °C</code>, <code>PW = {f(p1_neu['pw_mm'])} mm</code>, JBN em 925 hPa de <code>{f(p1_neu['wind_low_spd_kt'])} kt</code>, shear 0–6 km = <code>{f(p1_neu['bulk_shear_0_6km_ms'])} m/s</code>, <b>SRH 0–3 km LM = {f(p1_neu['srh_0_3km_lm_m2s2'])} m²/s²</b>) e <b>Instável</b> (<code>05/11 00Z</code>: <code>T/Td = {f(p1_ins['t_sfc_C'])}/{f(p1_ins['td_sfc_C'])} °C</code>, <code>MUCAPE = {f(p1_ins['mucape_Jkg'])} J/kg</code>, vento 925 hPa fraco de <code>{f(p1_ins['wind_low_spd_kt'])} kt</code> e <code>SRH 0–3 km LM = {f(p1_ins['srh_0_3km_lm_m2s2'])} m²/s²</code>).</li>
      <li><b>Isoterma de 0 °C (Sondagem Observada vs. WRF):</b> na sondagem observada em SBFI, a isoterma de 0 °C situava-se em <code>{f(fz_neu_km,2)} km</code> (<code>576,8 hPa</code> em 07/11 12Z) e <code>{f(fz_ins_km,2)} km</code> (<code>573,4 hPa</code> em 05/11 00Z); no WRF (<code>{PICO} UTC</code>), elevou-se para <code>{f(W['isoterma_0C_city_pico_km'],2)} km</code> sobre {CITY} e <code>{f(W['isoterma_0C_pico_nucleo_km'],2)} km</code> no núcleo convectivo (+0,4 a +0,7 km pela advecção quente e liberação de calor latente).</li>
      <li><b>Emanuel (1994) Reversível ↔ Water Loading no WRF:</b> no modo reversível (<code>Tρ ≈ Tv(1−rl)</code>) da Parte 1 (<code>05/11 00Z</code>), a retenção de condensado reduziu o CAPE em <b>{f(em_red)}%</b> (<code>{f(em_pse)} → {f(em_rev)} J/kg</code>). Na nuvem WRF, a carga combinada de <code>QRAIN</code> (<code>{f(T['QRAIN']['max_g_kg'],3)} g/kg</code>), <code>QGRAUP</code> (<code>{f(T['QGRAUP']['max_g_kg'],3)} g/kg</code>), <code>QHAIL</code> (<code>{f(T['QHAIL']['max_g_kg'],3)} g/kg</code>) e <code>SLW</code> (<code>{f(T['SLW']['max_g_kg'],3)} g/kg</code>) impõe exatamente esse freio hidrostático sobre a flutuabilidade.</li>
    </ul>
    <div class="grid2" style="margin-top:12px;">
      <figure><img src="metpack/fig_3_soundings_complete_analysis.png" alt="Skew-T SBFI 83827"><figcaption>Comparação Skew-T dos três regimes em Foz do Iguaçu (SBFI 83827).</figcaption></figure>
      <figure><img src="metpack/fig_3_soundings_emanuel_matrices.png" alt="Matrizes de Emanuel SBFI 83827"><figcaption>Matrizes 2D de Kerry Emanuel (1994): Reversível vs Pseudoadiabático.</figcaption></figure>
    </div>
  </section>

  <section>
    <h2>1. Domínios Aninhados (WPS) e Evolução Temporal (d03, 2 km)</h2>
    <div class="grid2">
      <figure><img src="figuras/dominios.png" alt="Domínios WRF 18/6/2 km"><figcaption>Aninhamento triplo Lambert (<code>18 / 6 / 2 km</code>; <code>58×58</code>, <code>79×79</code> e <code>97×97</code> pontos) centrado em {CITY} (<code>{COORD}</code>).</figcaption></figure>
      <figure><img src="figuras/serie_temporal.png" alt="Série temporal d03"><figcaption>Evolução no <code>d03</code> entre <code>07/11 06Z</code> e <code>08/11 06Z</code> (<code>97</code> saídas a cada <code>15 min</code>): pico às <code>{PICO} UTC</code> de 08/11.</figcaption></figure>
    </div>
    <h3>Configuração e Justificativas (<code>r1_{SLUG}</code>)</h3>
    <table>
      <thead><tr><th>Componente</th><th>Opção na <code>namelist</code></th><th>Justificativa Física e Numérica</th></tr></thead>
      <tbody>
        <tr><td><b>Modelo / Ambiente</b></td><td><code>{W['wrf_version']}</code> • <code>{W['np_mpi']}</code> núcleos MPI</td><td>Cluster VLab/UFSC; conclusão com <code>SUCCESS COMPLETE WRF</code>.</td></tr>
        <tr><td><b>Entrada / Saídas d03</b></td><td><b>ERA5</b> 3-horário (<code>interval_seconds = 10800</code>)<br><code>history_interval = 60, 30, 15</code> (<code>{W['horarios_d03_total']}</code> saídas no <code>d03</code>)</td><td>{W['era5_source']}; intervalo de <code>15 min</code> no domínio interno (<code>d03</code>) atendendo ao requisito temporal de alta frequência.</td></tr>
        <tr><td><b>Domínios</b></td><td><code>max_dom = 3</code> (<code>18 / 6 / 2 km</code>) • <code>45</code> níveis até <code>50 hPa</code></td><td><code>d01</code> 58×58, <code>d02</code> 79×79, <code>d03</code> 97×97 (~192 km) resolvendo explicitamente a convecção profunda.</td></tr>
        <tr><td><b>Microfísica</b></td><td><code>mp_physics = 9, 9, 9</code> (Milbrandt-Yau 2 momentos)</td><td>Separa explicitamente graupel (<code>QGRAUP</code>) e granizo (<code>QHAIL</code>) prevendo massa e concentração numérica.</td></tr>
        <tr><td><b>Cumulus / CLP / Radiação</b></td><td><code>cu = 3, 0, 0</code> (GF) • YSU (1) • MM5 (1) • Noah (2) • RRTMG (4/4)</td><td>Cumulus apenas no <code>d01</code>; <code>do_radar_ref = 1</code>, <code>hailcast_opt = 0,0,1</code>, passo adaptativo (<code>target_cfl = 1.2</code>).</td></tr>
      </tbody>
    </table>
  </section>

  <section>
    <h2>2. Visualização 3D por Hidrometeoro (<code>z = (PH + PHB)/9,81</code>)</h2>
    <p>Figuras 3D no pico convectivo (<b>{W['it_pico'].replace('_',' ')} UTC</b>), exagero vertical 3× e cálculo de <code>SLW = QCLOUD + QRAIN</code> para <code>T &lt; 0 °C</code>. Na cena combinada (<code>3d_todos.png</code> e <code>3d/todos.html</code>), opacidade e limiares das camadas externas (<code>QICE</code>, <code>QCLOUD</code>, <code>QSNOW</code>, <code>QRAIN</code>) foram ajustados para destacar claramente os núcleos internos de graupel, granizo e SLW.</p>
    <div class="grid4">
{figs3d}
      <figure><img src="figuras/3d_todos.png" alt="3D Todos"><figcaption>Todos combinados + SLW (camadas externas translúcidas)</figcaption></figure>
    </div>
    <h3>Explorador 3D Interativo (Plotly Isosurface)</h3>
    <div class="abas">
      <button type="button" onclick="troca3d('todos', this)" class="btn3d ativo">Todos + SLW (Núcleos Destacados)</button>
{btns}
    </div>
    <iframe id="frame3d" src="3d/todos.html" title="Hidrometeoros 3D Interativos"></iframe>
  </section>

  <section>
    <h2>3. Corte Vertical e Tabela Auditada dos Hidrometeoros ({PICO} UTC)</h2>
    <div class="grid2">
      <figure><img src="figuras/corte_vertical.png" alt="Corte vertical"><figcaption>Corte O–L no núcleo de <code>W</code> máx (<b>{f(W['w_max_pico_ms'],2)} m/s</b> no centro de massa) com isotermas de <b>0 °C</b> (<code>{f(W['isoterma_0C_pico_nucleo_km'],2)} km</code>), <b>−20 °C</b> (<code>{f(W['isoterma_m20C_pico_nucleo_km'],2)} km</code>) e <b>−40 °C</b> (<code>{f(W['isoterma_m40C_pico_nucleo_km'],2)} km</code>).</figcaption></figure>
      <div><table>
          <thead><tr><th>Hidrometeoro</th><th style="text-align:right">Máx (g/kg)</th><th style="text-align:right">z (km)</th><th style="text-align:right">T (°C)</th><th style="text-align:right">P (hPa)</th><th style="text-align:right">Limiar 3D</th></tr></thead>
          <tbody>
{rows_tab}
          </tbody>
      </table></div>
    </div>
  </section>

  <section>
    <h2>4. Comparação com Observação Real (GOES-19 IR + GLM), Chuva e HAILCAST</h2>
    <div class="destaque-box"><b>O que foi observado em 07/11/2025 (~20:30 UTC / 17:30 BRT):</b> A Defesa Civil do PR e o Simepar confirmaram um tornado <b>F4</b> em Rio Bonito do Iguaçu (ventos estimados de <b>333–418 km/h</b>, ~90% da área urbana destruída, 6 óbitos e &gt;800 atendimentos), com assinatura de <i>hook echo</i> no radar do Simepar e surto tornádico regional no centro-sul/sudoeste do PR. No mesmo instante (<code>20:30 UTC</code>), o satélite <b>GOES-19 (Canal 13, 10,3 µm)</b> registrou topos convectivos de até <b>−79,2 °C</b> sobre o <code>d03</code> (a ~23 km da cidade; <code>−87,0 °C</code> regional) acompanhados por <b>1.849 raios GLM</b> dentro do <code>d03</code> (<code>20:25–20:35 UTC</code>).</div>
    <figure style="margin-bottom:14px;">
      <img src="figuras/refletividade.png" alt="GOES-19 IR + GLM vs WRF REFL_10CM">
      <figcaption><b>Painel lado a lado:</b> Observação real <b>GOES-19 IR (10,3 µm) + Raios GLM (20:30 UTC)</b> vs. <b>WRF Alvo (20:30 UTC: 48,1 dBZ)</b> vs. <b>WRF Pico (00:00 UTC: 88,7 dBZ)</b>.</figcaption>
    </figure>
    <div class="grid2">
      <figure><img src="figuras/goes19_ir_glm_2030Z.png" alt="GOES-19 IR + GLM Regional e d03"><figcaption>Observação real GOES-19 Band 13 + GLM (20:30 UTC): visão regional (<code>7.294</code> raios) e zoom no domínio <code>d03</code> (<code>1.849</code> raios).</figcaption></figure>
      <figure><img src="figuras/chuva_granizo_d03.png" alt="Chuva e HAILCAST"><figcaption>Chuva acumulada em 24 h (máx <b>{f(W['chuva_acumulada_max_mm'],2)} mm</b>; cidade <b>{f(W['chuva_acumulada_city_mm'],2)} mm</b>) e <code>HAILCAST_DIAM_MAX</code> (máx <b>{f(W['hail_max_d03_mm'],2)} mm</b>; cidade <b>{f(W['hail_max_city_mm'],2)} mm</b>).</figcaption></figure>
    </div>
    <ul>
      <li><b>Erro espaço-temporal do modelo:</b> enquanto GOES-19 + GLM e o radar do Simepar já indicavam convecção severa madura exatamente sobre {CITY} às <code>20:30 UTC</code>, o WRF iniciou a célula principal com atraso de <code>~3,5 h</code> (pico às <code>{PICO} UTC</code> de 08/11) e deslocamento de <code>{f(W['refl_max_pico_dist_city_km'],1)}–{f(W['w_max_pico_dist_city_km'],1)} km</code> ao N/NNO — refletindo sensibilidade do disparo convectivo às condições de contorno ERA5 de 3 h.</li>
      <li><b>Fusão e dependência D⁶:</b> com isoterma de 0 °C em <code>{f(W['isoterma_0C_city_pico_km'],2)}–{f(W['isoterma_0C_pico_nucleo_km'],2)} km</code> (mais alta que os <code>{f(fz_neu_km,2)} km</code> observados em SBFI), a espessa camada quente funde parte do granizo na descida; o esquema de 2 momentos amplifica a refletividade (<code>{f(W['refl_max_pico_dbz'],1)} dBZ</code>) pela dependência em <code>D⁶</code>.</li>
    </ul>
  </section>
</main>
<script>
function troca3d(nome, btn) {{
  document.getElementById('frame3d').src = '3d/' + nome + '.html';
  document.querySelectorAll('.btn3d').forEach(b => b.classList.remove('ativo'));
  btn.classList.add('ativo');
}}
</script>
</body>
</html>
"""
(BASE / "index.html").write_text(index, encoding="utf-8")

# ---------------- apresentacao_parte2.html ----------------
CSS_P2 = """
:root { --bg:#0b132b; --card:#131e3a; --border:#2e4066; --txt:#f8fafc; --muted:#94a3b8; --cyan:#38bdf8; --amber:#fbbf24; }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--txt); font:17px/1.5 system-ui,sans-serif; }
.barra { position:sticky; top:0; display:flex; align-items:center; gap:10px; padding:10px 18px; background:var(--card); border-bottom:1px solid var(--border); flex-wrap:wrap; }
.barra .titulo { font-weight:700; margin-right:auto; color:var(--cyan); }
.barra button, .barra a { font:inherit; font-size:14px; color:var(--txt); background:#1e293b; border:1px solid var(--border); border-radius:6px; padding:5px 11px; cursor:pointer; text-decoration:none; }
main { max-width:1240px; margin:16px auto; padding:0 16px; }
.slide { background:var(--card); border:1px solid var(--border); border-radius:12px; padding:22px 26px; min-height:78vh; display:flex; flex-direction:column; gap:14px; }
.slide[hidden] { display:none; }
header { display:flex; justify-content:space-between; border-bottom:2px solid var(--cyan); padding-bottom:10px; }
.num { margin:0; color:var(--amber); font-weight:700; font-size:14px; }
h2 { margin:2px 0 0; font-size:26px; }
.tempo { color:var(--amber); font-weight:700; }
.duas { display:grid; grid-template-columns:1fr 1.15fr; gap:20px; align-items:center; }
figure { margin:0; background:#0f172a; border:1px solid var(--border); border-radius:8px; padding:10px; }
figure img { width:100%; border-radius:6px; display:block; }
figcaption { font-size:13.5px; color:var(--muted); margin-top:6px; }
code { background:#0f172a; padding:2px 5px; border-radius:4px; color:var(--amber); }
a { color:var(--cyan); }
"""
slides = [
    (f"O Caso Estudado: {CITY} – PR (07/11/2025)", "00 a 02", [
        f"<b>Observado (Defesa Civil / Simepar):</b> Tornado <b>F4</b> (~17:30–18:00 BRT / 20:30–21:00 UTC), ventos <code>333–418 km/h</code>, ~90% da área urbana atingida, 6 óbitos e &gt;800 atendimentos.",
        f"<b>Janela WRF V4.6.0:</b> <code>07/11 06Z → 08/11 06Z</code> (<code>24 h</code>; saídas <code>d03</code> a cada <code>15 min</code>) em <code>{W['np_mpi']}</code> núcleos MPI.",
        f"<b>Pico (d03, 2 km):</b> <code>08/11 {PICO} UTC</code> com <b>{f(W['refl_max_pico_dbz'],2)} dBZ</b> e <b>W = {f(W['w_max_stag_ms'],2)} m/s</b>."],
     "figuras/dominios.png", "Domínios aninhados 18 / 6 / 2 km centrados na cidade."),
    ("Conexão Direta com a Parte 1 (SBFI 83827 vs. WRF)", "02 a 04", [
        f"<b>Perfil térmico/úmido (Parte 1):</b> <code>05/11 00Z</code>: <code>T/Td = {f(p1_ins['t_sfc_C'])}/{f(p1_ins['td_sfc_C'])} °C</code>, <code>MUCAPE = {f(p1_ins['mucape_Jkg'])} J/kg</code>; <code>07/11 12Z</code>: <code>PW = {f(p1_neu['pw_mm'])} mm</code>, JBN <code>{f(p1_neu['wind_low_spd_kt'])} kt</code>, shear 0–6 km <code>{f(p1_neu['bulk_shear_0_6km_ms'])} m/s</code> e <b>SRH 0–3 km LM = {f(p1_neu['srh_0_3km_lm_m2s2'])} m²/s²</b>.",
        f"<b>Isoterma 0 °C (Obs vs. WRF):</b> Sondagem SBFI em <code>{f(fz_neu_km,2)} km</code> (07/11 12Z) e <code>{f(fz_ins_km,2)} km</code> (05/11 00Z) vs. WRF em <code>{f(W['isoterma_0C_city_pico_km'],2)} km</code> (cidade) e <code>{f(W['isoterma_0C_pico_nucleo_km'],2)} km</code> (núcleo W máx).",
        f"<b>Emanuel (1994) Reversível:</b> queda de <b>{f(em_red)}%</b> no CAPE por <i>water loading</i> conectada a <code>QRAIN</code>/<code>QGRAUP</code>/<code>QHAIL</code>/<code>SLW</code> no WRF."],
     "figuras/dominios.png", "Altimetria e posicionamento das grades aninhadas."),
    ("Grade e Domínios Aninhados (WPS)", "04 a 06", [
        "<b>d01 (18 km, 58×58):</b> escala sinótica, contorno ERA5 3-horário.",
        "<b>d02 (6 km, 79×79):</b> oeste/centro-sul do PR e oeste de SC.",
        "<b>d03 (2 km, 97×97):</b> convecção explícita, <code>45</code> níveis η até <code>50 hPa</code>, saídas de <code>15 min</code> (97 instantes)."],
     "figuras/dominios.png", "Aninhamento Lambert 1:3 (~96 km de folga no d03)."),
    ("Física Escolhida (namelist.input)", "06 a 08", [
        "<b>Microfísica (mp_physics = 9):</b> Milbrandt-Yau 2 momentos separando <code>QGRAUP</code> e <code>QHAIL</code>.",
        "<b>Cumulus (cu_physics = 3, 0, 0):</b> Grell-Freitas só no d01.",
        "<b>CLP / Radiação / Diagnósticos:</b> YSU, MM5, Noah, RRTMG, <code>do_radar_ref = 1</code>, <code>hailcast_opt = 0,0,1</code>, passo adaptativo."],
     "figuras/serie_temporal.png", "Evolução de REFL_10CM, W, QGRAUP e QHAIL no d03."),
    ("Hidrometeoros 3D (z = (PH + PHB)/9,81)", "08 a 11", [
        f"Isosuperfícies 3D às <code>{PICO} UTC</code> de 08/11 (exagero vertical 3×), com camadas externas (<code>QICE</code>, <code>QCLOUD</code>, <code>QSNOW</code>, <code>QRAIN</code>) translúcidas.",
        f"Núcleos internos destacados: <code>SLW</code> ({f(T['SLW']['max_g_kg'],2)} g/kg), <code>QHAIL</code> ({f(T['QHAIL']['max_g_kg'],2)} g/kg) e <code>QGRAUP</code> ({f(T['QGRAUP']['max_g_kg'],2)} g/kg); cenas interativas em <code>3d/*.html</code>."],
     "figuras/3d_todos.png", "Todos os hidrometeoros + SLW com núcleos internos visíveis."),
    (f"Corte Vertical e Máximos ({PICO}Z)", "11 a 13", [
        f"<b>QGRAUP máx:</b> <code>{f(T['QGRAUP']['max_g_kg'],3)} g/kg</code> a <code>{f(T['QGRAUP']['altura_km'],2)} km</code> (<code>{f(T['QGRAUP']['temperatura_C'],1)} °C</code>).",
        f"<b>SLW máx:</b> <code>{f(T['SLW']['max_g_kg'],3)} g/kg</code> a <code>{f(T['SLW']['altura_km'],2)} km</code> (<code>{f(T['SLW']['temperatura_C'],1)} °C</code>).",
        f"<b>QHAIL máx:</b> <code>{f(T['QHAIL']['max_g_kg'],3)} g/kg</code> a <code>{f(T['QHAIL']['altura_km'],2)} km</code> (<code>{f(T['QHAIL']['temperatura_C'],1)} °C</code>); <b>QRAIN máx:</b> <code>{f(T['QRAIN']['max_g_kg'],3)} g/kg</code>."],
     "figuras/corte_vertical.png", "Corte no núcleo de W máx com isotermas de 0, −20 e −40 °C."),
    ("Observado (GOES-19 IR + GLM) vs. WRF (d03)", "13 a 15", [
        "<b>Observação real (20:30 UTC):</b> GOES-19 Band 13 com topo a <b>−79,2 °C</b> (~23 km da cidade) e <b>1.849 raios GLM</b> no d03; <i>hook echo</i> no radar do Simepar e tornado F4 na cidade.",
        f"<b>WRF Alvo ({ALVO}Z) vs. Pico ({PICO}Z):</b> <code>{f(W['refl_max_alvo_dbz'],1)} dBZ</code> às {ALVO}Z (115,4 km SW); pico de <b>{f(W['refl_max_pico_dbz'],2)} dBZ</b> atrasado ~3,5 h e deslocado {f(W['refl_max_pico_dist_city_km'],1)}–{f(W['w_max_pico_dist_city_km'],1)} km N/NNO."],
     "figuras/refletividade.png", "Painel lado a lado: GOES-19 IR + GLM (20:30Z) vs. WRF Alvo vs. WRF Pico."),
    ("Precipitação Acumulada e HAILCAST", "15 a 17", [
        f"<b>Chuva (24 h):</b> máx <b>{f(W['chuva_acumulada_max_mm'],2)} mm</b> no d03; <b>{f(W['chuva_acumulada_city_mm'],2)} mm</b> na cidade.",
        f"<b>HAILCAST_DIAM_MAX:</b> até <b>{f(W['hail_max_d03_mm'],2)} mm</b> no norte do d03 (<code>{f(W['hail_max_city_mm'],2)} mm</code> na cidade)."],
     "figuras/chuva_granizo_d03.png", "Acumulado de chuva e diâmetro máximo de granizo no solo."),
    ("Análise Física, Water Loading e Limitações", "17 a 19", [
        "<b>Posição/fase vs. GOES-19:</b> atraso de ~3,5 h e deslocamento ~59–67 km N/NNO associados às condições de contorno ERA5 3-h.",
        f"<b>Isoterma 0 °C e fusão:</b> WRF (<code>{f(W['isoterma_0C_city_pico_km'],2)}–{f(W['isoterma_0C_pico_nucleo_km'],2)} km</code>) acima da sondagem SBFI (<code>{f(fz_neu_km,2)} km</code>); camada quente espessa funde o granizo.",
        f"<b>Emanuel (1994) Reversível &amp; 2 momentos:</b> queda de {f(em_red)}% no CAPE na Parte 1 corresponde ao freio hidrostático de <code>QRAIN+QGRAUP+QHAIL+SLW</code> no WRF; <code>D⁶</code> amplifica a refletividade."],
     "figuras/3d_SLW.png", "Água super-resfriada 3D (SLW ≥ 0,20 g/kg)."),
    ("Conclusões e Reprodutibilidade", "19 a 20", [
        f"Configuração 18/6/2 km documentada em <a href=\"wps/namelist.wps\"><code>namelist.wps</code></a>, <a href=\"{nml_in}\"><code>namelist.input</code></a> e <a href=\"RELATORIO_RODADA.md\"><code>RELATORIO_RODADA.md</code></a>.",
        f"Página em <a href=\"index.html\">index.html</a>, Parte 1 em <a href=\"index_parte1.html\">index_parte1.html</a>, slides em <a href=\"{pdf2}\">PDF</a> e cenas 3D em <code>3d/*.html</code>."],
     "figuras/3d_QHAIL.png", f"Núcleo 3D de granizo (QHAIL ≥ 0,10 g/kg) às {PICO} UTC."),
]
secs = []
for k, (tit, tempo, items, img, cap) in enumerate(slides, 1):
    hid = "" if k == 1 else " hidden"
    lis = "".join(f"<li>{x}</li>" for x in items)
    secs.append(f'  <section class="slide"{hid} id="s{k}"><header><div><p class="num">Slide {k}/10</p><h2>{k}/10 — {tit}</h2></div><p class="tempo">{tempo} min</p></header><div class="corpo"><div class="duas"><div><ul>{lis}</ul></div><figure><img src="{img}" alt="{tit}"><figcaption>{cap}</figcaption></figure></div></div></section>')
p2 = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Parte 2: WRF {CITY} – PR (07/11/2025)</title>
<style>{CSS_P2}</style>
</head>
<body>
<nav class="barra">
  <span class="titulo">FSC7116 — Parte 2: WRF {CITY} – PR (07/11/2025)</span>
  <button id="ant">◀ Anterior</button>
  <span id="ind">1 / 10</span>
  <button id="prox">Próximo ▶</button>
  <a href="index_parte1.html">Parte 1 (Diagnóstico)</a>
  <a href="apresentacao_parte1.html">Parte 1 (Slides)</a>
  <a href="{pdf2}">Slides PDF</a>
  <a href="index.html">Página Principal</a>
</nav>
<main>
{chr(10).join(secs)}
</main>
<script>
const slides = [...document.querySelectorAll('.slide')];
let i = 0;
function go(n) {{
  slides[i].hidden = true;
  i = (n + slides.length) % slides.length;
  slides[i].hidden = false;
  document.getElementById('ind').textContent = (i + 1) + ' / ' + slides.length;
}}
document.getElementById('ant').onclick = () => go(i - 1);
document.getElementById('prox').onclick = () => go(i + 1);
document.addEventListener('keydown', e => {{
  if (e.key === 'ArrowRight') go(i + 1);
  if (e.key === 'ArrowLeft') go(i - 1);
}});
</script>
</body>
</html>
"""
(BASE / "apresentacao_parte2.html").write_text(p2, encoding="utf-8")
print("HTML ok")
