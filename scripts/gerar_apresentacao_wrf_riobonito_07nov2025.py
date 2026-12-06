# -*- coding: utf-8 -*-
"""
Geração automatizada da Apresentação Final (Parte 2: WRF) — Rio Bonito do Iguaçu / PR (07/11/2025)
Disciplina: FSC7116 — Meteorologia de Mesoescala (UFSC) | Prof. Dr. Reinaldo Haas

Dados numéricos lidos de:
  - dados/metricas_wrf_riobonito_07nov2025.json (inclui tabela_maximos)
  - wps/namelist.wps e rodadas/r1_riobonito_07nov2025/namelist.input (valores de grade/física citados no texto)
Gera PPTX e, se o PowerPoint estiver disponível (COM), exporta o PDF.
"""

import csv
import json
import sys
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = Path(__file__).resolve().parent.parent

C_BG          = RGBColor(11, 19, 43)     # #0B132B
C_CARD_BG     = RGBColor(19, 30, 58)     # #131E3A
C_CARD_DARK   = RGBColor(15, 23, 42)     # #0F172A
C_CARD_BORDER = RGBColor(46, 64, 102)    # #2E4066
C_WHITE       = RGBColor(248, 250, 252)  # #F8FAFC
C_MUTED       = RGBColor(148, 163, 184)  # #94A3B8
C_CYAN        = RGBColor(56, 189, 248)   # #38BDF8
C_AMBER       = RGBColor(251, 191, 36)   # #FBBF24
C_EMERALD     = RGBColor(52, 211, 153)   # #34D399
C_ROSE        = RGBColor(248, 113, 113)  # #F87171


def fmt_br(val, dec=1):
    return f"{float(val):.{dec}f}".replace(".", ",")


def carregar_dados():
    with open(BASE / "dados" / "metricas_wrf_riobonito_07nov2025.json", encoding="utf-8") as f:
        wrf = json.load(f)
    tab = wrf.get("tabela_maximos") or []
    if not tab:
        with open(BASE / "dados" / "tabela_maximos.csv", encoding="utf-8") as f:
            tab = list(csv.DictReader(f))
    with open(BASE / "metpack" / "metricas.json", encoding="utf-8") as f:
        p1 = json.load(f)
    return wrf, tab, p1


def set_bg(slide):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = C_BG
    bg.line.fill.background()
    return bg


def add_card(slide, left, top, width, height, bg=C_CARD_BG, border=C_CARD_BORDER):
    c = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    c.adjustments[0] = 0.03
    c.fill.solid()
    c.fill.fore_color.rgb = bg
    if border:
        c.line.color.rgb = border
        c.line.width = Pt(1.1)
    else:
        c.line.fill.background()
    return c


def add_header(slide, titulo, subtitulo, tempo_txt, slide_num):
    tb_top = slide.shapes.add_textbox(Inches(0.65), Inches(0.22), Inches(8.8), Inches(0.30))
    tf = tb_top.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = "UFSC  •  FSC7116 METEOROLOGIA DE MESOESCALA  •  SEMINÁRIO FINAL (PARTE 2: WRF — RIO BONITO DO IGUAÇU)"
    p.font.size = Pt(9.5)
    p.font.bold = True
    p.font.color.rgb = C_CYAN

    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.95), Inches(0.20), Inches(2.73), Inches(0.36))
    badge.adjustments[0] = 0.2
    badge.fill.solid()
    badge.fill.fore_color.rgb = RGBColor(30, 41, 59)
    badge.line.color.rgb = C_AMBER
    badge.line.width = Pt(1.0)
    tf_b = badge.text_frame
    tf_b.margin_left = tf_b.margin_top = tf_b.margin_right = tf_b.margin_bottom = 0
    pb = tf_b.paragraphs[0]
    pb.text = f"{tempo_txt}  |  Slide {slide_num}/10"
    pb.alignment = PP_ALIGN.CENTER
    pb.font.size = Pt(9.5)
    pb.font.bold = True
    pb.font.color.rgb = C_AMBER

    tb_t = slide.shapes.add_textbox(Inches(0.65), Inches(0.52), Inches(12.0), Inches(0.48))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0
    pt = tf_t.paragraphs[0]
    pt.text = titulo
    pt.font.size = Pt(19.5)
    pt.font.bold = True
    pt.font.color.rgb = C_WHITE

    tb_s = slide.shapes.add_textbox(Inches(0.65), Inches(1.00), Inches(12.0), Inches(0.34))
    tf_s = tb_s.text_frame
    tf_s.word_wrap = True
    tf_s.margin_left = tf_s.margin_top = tf_s.margin_right = tf_s.margin_bottom = 0
    ps = tf_s.paragraphs[0]
    ps.text = subtitulo
    ps.font.size = Pt(11.5)
    ps.font.color.rgb = C_MUTED


def add_footer(slide, texto="Caso Rio Bonito do Iguaçu – PR (07/11/2025)  •  WRF-ARW V4.6.0 (18 / 6 / 2 km)  •  Milbrandt-Yau 2 momentos"):
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(7.12), Inches(12.0), Inches(0.28))
    tf = tb.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = texto
    p.font.size = Pt(9.0)
    p.font.color.rgb = C_MUTED


def add_bullets(slide, left, top, width, height, items, font_size=12.5, space_after=7):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        r1 = p.add_run()
        r1.text = f"▸ {lead} "
        r1.font.size = Pt(font_size)
        r1.font.bold = True
        r1.font.color.rgb = C_CYAN
        r2 = p.add_run()
        r2.text = body
        r2.font.size = Pt(font_size)
        r2.font.color.rgb = C_WHITE
    return tb


def add_picture_fit(slide, img_path, left, top, max_w, max_h):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    w, h = max_w, max_w / ratio
    if h > max_h:
        h = max_h
        w = max_h * ratio
    x = left + (max_w - w) / 2.0
    y = top + (max_h - h) / 2.0
    return slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def set_notes(slide, texto):
    notes = slide.notes_slide
    notes.notes_text_frame.text = texto


def main():
    wrf, tab, p1 = carregar_dados()
    p1_ins = p1["instavel"]
    p1_neu = p1["neutra"]
    fz_p1_neu_km = p1_neu["freezing_z_m"] / 1000.0
    fz_p1_ins_km = p1_ins["freezing_z_m"] / 1000.0
    em_rev = p1_ins["emanuel"]["max_cape_rev_Jkg"]
    em_pse = p1_ins["emanuel"]["max_cape_pseudo_Jkg"]
    em_red_pct = 100.0 * (1.0 - em_rev / em_pse)
    tab_by_var = {row["variavel"]: row for row in tab}
    T = tab_by_var
    lat_c, lon_c = wrf["city_lat"], wrf["city_lon"]
    coord_city = f"{fmt_br(abs(lat_c), 3)}°S, {fmt_br(abs(lon_c), 3)}°W"
    pico_hm = wrf["it_pico"][11:16]          # 00:00
    alvo_hm = wrf["it_alvo"][11:16]          # 20:30
    pico_d = f"{wrf['it_pico'][8:10]}/{wrf['it_pico'][5:7]}"
    alvo_d = f"{wrf['it_alvo'][8:10]}/{wrf['it_alvo'][5:7]}"
    ini = wrf["inicio_utc"]; fim = wrf["fim_utc"]
    ini_txt = f"{ini[8:10]}/{ini[5:7]}/{ini[0:4]} {ini[11:16]} UTC"
    fim_txt = f"{fim[8:10]}/{fim[5:7]}/{fim[0:4]} {fim[11:16]} UTC"
    CITY = "Rio Bonito do Iguaçu"

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # SLIDE 1 — Capa e Síntese
    s1 = prs.slides.add_slide(blank)
    set_bg(s1)
    add_header(
        s1,
        f"Simulação WRF-ARW 3D — Tempestade Severa em {CITY} / PR (07/11/2025)",
        "Convecção explícita (2 km), microfísica de 2 momentos (Milbrandt-Yau) e hidrometeoros 3D no centro-sul/sudoeste do Paraná",
        "00–02 min", 1
    )
    add_card(s1, 0.65, 1.50, 7.35, 3.65)
    add_bullets(s1, 0.88, 1.70, 6.9, 3.25, [
        ("Observado (Defesa Civil / Simepar):", f"Tornado F4 em {CITY} – PR ({coord_city}) às ~17:30–18:00 BRT (20:30–21:00 UTC), ventos 333–418 km/h, ~90% da área urbana atingida, 6 óbitos e >800 atendimentos."),
        ("Janela WRF V4.6.0:", f"{ini_txt} → {fim_txt} (24 h; saídas d03 a cada 15 min, 97 instantes; horário-alvo {alvo_d} {alvo_hm} UTC)."),
        ("Entrada e execução:", f"ERA5 a cada 3 h; {wrf['np_mpi']} núcleos MPI no VLab/UFSC; conclusão com SUCCESS COMPLETE WRF."),
        ("Microfísica dupla:", "Milbrandt-Yau 2 momentos (mp_physics = 9) separando graupel (QGRAUP) e granizo (QHAIL) + HAILCAST."),
        ("Pico convectivo (d03):", f"{wrf['it_pico']} UTC — REFL_10CM = {fmt_br(wrf['refl_max_pico_dbz'])} dBZ e W = {fmt_br(wrf['w_max_stag_ms'])} m/s."),
    ], font_size=12.2, space_after=8)

    kpis = [
        (f"REFL_10CM Pico ({pico_hm}Z)", f"{fmt_br(wrf['refl_max_pico_dbz'])} dBZ", f"a {fmt_br(wrf['refl_max_pico_dist_city_km'])} km da cidade", C_ROSE),
        ("Ascendente Máxima (W)", f"{fmt_br(wrf['w_max_stag_ms'])} m/s", f"centro massa: {fmt_br(wrf['w_max_pico_ms'])} m/s", C_CYAN),
        ("HAILCAST Máx Solo (d03)", f"{fmt_br(wrf['hail_max_d03_mm'], 2)} mm", f"na cidade: {fmt_br(wrf['hail_max_city_mm'], 2)} mm", C_AMBER),
        ("SLW Máxima (d03)", f"{fmt_br(T['SLW']['max_g_kg'], 2)} g/kg", f"z = {fmt_br(T['SLW']['altura_km'], 2)} km ({fmt_br(T['SLW']['temperatura_C'])} °C)", C_EMERALD),
    ]
    for idx, (lbl, val, sub, col) in enumerate(kpis):
        x = 8.20 + (idx % 2) * 2.28
        y = 1.50 + (idx // 2) * 1.90
        add_card(s1, x, y, 2.16, 1.75, bg=C_CARD_DARK)
        tb = s1.shapes.add_textbox(Inches(x + 0.12), Inches(y + 0.16), Inches(1.92), Inches(1.45))
        tf = tb.text_frame; tf.word_wrap = True
        p1 = tf.paragraphs[0]; p1.text = lbl; p1.font.size = Pt(10); p1.font.color.rgb = C_MUTED
        p2 = tf.add_paragraph(); p2.text = val; p2.font.size = Pt(21); p2.font.bold = True; p2.font.color.rgb = col
        p3 = tf.add_paragraph(); p3.text = sub; p3.font.size = Pt(9.5); p3.font.color.rgb = C_WHITE

    add_card(s1, 0.65, 5.35, 12.03, 1.55, bg=C_CARD_DARK)
    add_bullets(s1, 0.88, 5.52, 11.6, 1.25, [
        ("Pergunta científica central:", "Como a água super-resfriada (SLW), o graupel e o granizo modulam a tempestade severa simulada e sua comparação com o solo (chuva vs HAILCAST)?"),
        ("Estrutura da entrega:", "Namelists versionadas, figuras 2D/3D (z = (PH+PHB)/9,81), métricas auditadas em JSON, exploradores Plotly e página GitHub Pages."),
    ], font_size=12.0, space_after=8)
    add_footer(s1)
    set_notes(s1, f"Slide 1: Apresentar o caso {CITY} – PR (07/11/2025, tornado F4 documentado pela Defesa Civil/Simepar) e a simulação WRF-ARW V4.6.0 a 2 km (z = (PH+PHB)/9,81; SLW = QCLOUD+QRAIN para T < 0 °C).")

    # SLIDE 2 — Caso, Parte 1 e Área de Estudo
    s2 = prs.slides.add_slide(blank)
    set_bg(s2)
    add_header(s2, "Conexão Direta com a Parte 1: Sondagem SBFI (83827) vs. WRF d03",
               "Comparação da isoterma de 0 °C, perfil térmico/úmido observado e cinemática pré-tornádica com a simulação WRF", "02–04 min", 2)
    add_card(s2, 0.65, 1.48, 5.45, 5.45)
    add_bullets(s2, 0.88, 1.66, 5.0, 5.10, [
        ("Perfil térmico/úmido (Parte 1):", f"05/11 00Z: T/Td sup = {fmt_br(p1_ins['t_sfc_C'])}/{fmt_br(p1_ins['td_sfc_C'])} °C, MUCAPE = {fmt_br(p1_ins['mucape_Jkg'])} J/kg, PW = {fmt_br(p1_ins['pw_mm'])} mm. 07/11 12Z (dia do evento): T/Td = {fmt_br(p1_neu['t_sfc_C'])}/{fmt_br(p1_neu['td_sfc_C'])} °C, PW = {fmt_br(p1_neu['pw_mm'])} mm."),
        ("Cinemática SBFI (07/11 12Z):", f"JBN em 925 hPa de {fmt_br(p1_neu['wind_low_spd_kt'])} kt ({fmt_br(p1_neu['wind_low_spd_ms'])} m/s), shear 0–6 km = {fmt_br(p1_neu['bulk_shear_0_6km_ms'])} m/s e SRH 0–3 km (LM) = {fmt_br(p1_neu['srh_0_3km_lm_m2s2'])} m²/s²."),
        ("Isoterma 0 °C (Obs vs. WRF):", f"Sondagem SBFI: {fmt_br(fz_p1_neu_km,2)} km (07/11 12Z) e {fmt_br(fz_p1_ins_km,2)} km (05/11 00Z) vs. WRF ({pico_hm}Z): {fmt_br(wrf['isoterma_0C_city_pico_km'],2)} km (cidade) e {fmt_br(wrf['isoterma_0C_pico_nucleo_km'],2)} km (núcleo W máx) — +0,4 a +0,7 km mais alta no WRF."),
        ("Emanuel (1994) Reversível:", f"CAPE cai {fmt_br(em_red_pct)}% ({fmt_br(em_pse)} → {fmt_br(em_rev)} J/kg) por water loading — conectado diretamente a QRAIN/QGRAUP/QHAIL/SLW no WRF."),
        ("Spin-up e atividade no d03:", f"Início {ini_txt} (~14 h antes do alvo {alvo_hm}Z); {wrf['horarios_d03_total']} saídas (15 min); alvo = {fmt_br(wrf['refl_max_alvo_dbz'])} dBZ."),
    ], font_size=10.8, space_after=6)
    add_card(s2, 6.28, 1.48, 6.40, 5.45, bg=C_CARD_DARK)
    add_picture_fit(s2, BASE / "figuras/dominios.png", 6.40, 1.58, 6.16, 5.25)
    add_footer(s2)
    set_notes(s2, f"Slide 2: Retomar os números da Parte 1 (SBFI 83827): comparar diretamente a isoterma de 0 °C observada ({fmt_br(fz_p1_neu_km,2)} km em 07/11 12Z; {fmt_br(fz_p1_ins_km,2)} km em 05/11 00Z) com o WRF ({fmt_br(wrf['isoterma_0C_city_pico_km'],2)}–{fmt_br(wrf['isoterma_0C_pico_nucleo_km'],2)} km) — diferença ligada à advecção quente e aquecimento latente na coluna convectiva.")

    # SLIDE 3 — Grade e Domínios Aninhados (WPS)
    s3 = prs.slides.add_slide(blank)
    set_bg(s3)
    add_header(s3, "Configuração de Grade e Domínios Aninhados (WPS)",
               "Projeção Lambert Conformal centrada na cidade, razão 1:3 (18 / 6 / 2 km) e 45 níveis verticais até 50 hPa", "04–06 min", 3)
    add_card(s3, 0.65, 1.48, 6.25, 5.45)
    add_bullets(s3, 0.88, 1.68, 5.8, 5.05, [
        ("Domínio d01 (18 km):", "58 × 58 pontos (~1.026 × 1.026 km), cobrindo o Sul do Brasil, Paraguai oriental e Misiones (AR); saídas a cada 60 min."),
        ("Domínio d02 (6 km):", "79 × 79 pontos (~468 × 468 km), cobrindo o oeste/centro-sul do PR e oeste de SC; i_parent_start = j_parent_start = 16; saídas a cada 30 min."),
        ("Domínio d03 (2 km):", f"97 × 97 pontos (~192 × 192 km), convecção explícita com ~96 km de folga em torno de {CITY}; i/j_parent_start = 24; saídas a cada 15 min."),
        ("Estrutura vertical:", "45 níveis η (e_vert = 45) até 50 hPa (p_top_requested = 5000 Pa), 38 níveis metgrid e 4 camadas de solo do ERA5."),
        ("Condições de contorno:", f"ERA5 a cada 3 h (interval_seconds = 10800), ref_lat/ref_lon = truelat = stand_lon na cidade ({fmt_br(lat_c,3)}°, {fmt_br(lon_c,3)}°)."),
    ], font_size=12.0, space_after=9)
    add_card(s3, 7.08, 1.48, 5.60, 5.45, bg=C_CARD_DARK)
    add_picture_fit(s3, BASE / "figuras/dominios.png", 7.18, 1.58, 5.40, 5.25)
    add_footer(s3)
    set_notes(s3, "Slide 3: Detalhar os três domínios aninhados no namelist.wps (58², 79², 97² pontos) e a folga de borda do d03.")

    # SLIDE 4 — Física Escolhida (namelist.input) + Série Temporal
    s4 = prs.slides.add_slide(blank)
    set_bg(s4)
    add_header(s4, "Configuração Física Justificada (namelist.input)",
               "Escala convectiva explícita no d02/d03, microfísica dupla com granizo separado e evolução no d03", "06–08 min", 4)
    add_card(s4, 0.65, 1.48, 5.55, 5.45)
    add_bullets(s4, 0.86, 1.66, 5.15, 5.10, [
        ("Microfísica (mp_physics = 9):", "Milbrandt-Yau 2 momentos nos 3 domínios; separa graupel (QGRAUP) e granizo (QHAIL) com concentração numérica prevista."),
        ("Cumulus (cu_physics = 3, 0, 0):", "Grell-Freitas só no d01 (18 km); desligado em d02 (6 km) e d03 (2 km) para convecção explícita sem consumo prematuro de CAPE."),
        ("Camada Limite e Superfície:", "YSU (bl_pbl_physics = 1) + MM5 (1) + Noah LSM (2), resolvendo mistura turbulenta e fluxos de superfície."),
        ("Radiação e Diagnósticos:", "RRTMG LW/SW (4/4, icloud = 1), do_radar_ref = 1 (REFL_10CM) e hailcast_opt = 0, 0, 1 (HAILCAST_DIAM_MAX no d03)."),
        ("Dinâmica / CFL:", "Passo adaptativo (time_step = 90 s, target_cfl = 1.2), epssm = 0.2, 0.2, 0.5, amortecimento w_damping e damp_opt = 3."),
    ], font_size=11.6, space_after=8)
    add_card(s4, 6.36, 1.48, 6.32, 5.45, bg=C_CARD_DARK)
    add_picture_fit(s4, BASE / "figuras/serie_temporal.png", 6.46, 1.65, 6.12, 5.10)
    add_footer(s4)
    set_notes(s4, "Slide 4: Justificar cada parametrização da namelist.input e comentar a evolução temporal de REFL_10CM, W, QGRAUP e QHAIL no d03.")

    # SLIDE 5 — Visualização 3D por Hidrometeoro
    s5 = prs.slides.add_slide(blank)
    set_bg(s5)
    add_header(s5, f"Visualização 3D dos 7 Hidrometeoros ({pico_d} {pico_hm} UTC)",
               "Altura geométrica real z = (PH + PHB)/9,81, exagero vertical 3×, camadas externas translúcidas revelando graupel, granizo e SLW", "08–11 min", 5)
    add_card(s5, 0.65, 1.48, 5.95, 5.45, bg=C_CARD_DARK)
    add_picture_fit(s5, BASE / "figuras/3d_todos.png", 0.75, 1.56, 5.75, 5.28)

    mini_specs = [
        ("figuras/3d_QCLOUD.png", "QCLOUD ≥ 0,10"),
        ("figuras/3d_QRAIN.png",  "QRAIN ≥ 0,50"),
        ("figuras/3d_QICE.png",   "QICE ≥ 0,05"),
        ("figuras/3d_QSNOW.png",  "QSNOW ≥ 0,10"),
        ("figuras/3d_QGRAUP.png", "QGRAUP ≥ 0,50"),
        ("figuras/3d_QHAIL.png",  "QHAIL ≥ 0,10"),
        ("figuras/3d_SLW.png",    "SLW ≥ 0,20"),
    ]
    for idx, (relp, cap) in enumerate(mini_specs):
        col = idx % 2
        row = idx // 2
        cx = 6.78 + col * 2.98
        cy = 1.48 + row * 1.38
        add_card(s5, cx, cy, 2.88, 1.30, bg=C_CARD_DARK)
        add_picture_fit(s5, BASE / relp, cx + 0.06, cy + 0.05, 1.65, 1.20)
        tb = s5.shapes.add_textbox(Inches(cx + 1.74), Inches(cy + 0.30), Inches(1.08), Inches(0.80))
        tf = tb.text_frame; tf.word_wrap = True
        p = tf.paragraphs[0]; p.text = cap; p.font.size = Pt(9.5); p.font.bold = True; p.font.color.rgb = C_CYAN
    add_footer(s5)
    set_notes(s5, "Slide 5: Explicar cálculo de Z = (PH + PHB)/9,81 e SLW = (QCLOUD + QRAIN) onde T < 0 °C. Opacidade/limiar das camadas externas (QICE, QCLOUD, QSNOW, QRAIN) ajustados na cena combinada para enxergar bem os núcleos internos de QGRAUP, QHAIL e SLW.")

    # SLIDE 6 — Corte Vertical e Tabela de Máximos
    s6 = prs.slides.add_slide(blank)
    set_bg(s6)
    add_header(s6, "Corte Vertical pela Célula Vigorosa e Máximos no Pico",
               f"Pico {wrf['it_pico']} UTC | Núcleo W máx = {fmt_br(wrf['w_max_pico_ms'])} m/s em ({fmt_br(wrf['w_max_pico_lat'],2)}°, {fmt_br(wrf['w_max_pico_lon'],2)}°)", "11–13 min", 6)
    add_card(s6, 0.65, 1.48, 6.75, 5.45, bg=C_CARD_DARK)
    add_picture_fit(s6, BASE / "figuras/corte_vertical.png", 0.74, 1.58, 6.57, 5.25)

    add_card(s6, 7.55, 1.48, 5.13, 5.45)
    tbl_shape = s6.shapes.add_table(len(tab) + 1, 5, Inches(7.68), Inches(1.65), Inches(4.87), Inches(3.85))
    tbl = tbl_shape.table
    headers = ["Espécie", "Máx (g/kg)", "z (km)", "T (°C)", "Limiar"]
    col_w = [1.45, 0.95, 0.82, 0.85, 0.80]
    for ci, w_in in enumerate(col_w):
        tbl.columns[ci].width = Inches(w_in)
    for ci, h in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid(); cell.fill.fore_color.rgb = RGBColor(30, 41, 59)
        p = cell.text_frame.paragraphs[0]; p.text = h
        p.font.size = Pt(9.5); p.font.bold = True; p.font.color.rgb = C_CYAN
    for ri, row in enumerate(tab, start=1):
        vals = [row["variavel"], fmt_br(row["max_g_kg"], 3), fmt_br(row["altura_km"], 2), fmt_br(row["temperatura_C"], 1), fmt_br(row["limiar_g_kg"], 2)]
        for ci, v in enumerate(vals):
            cell = tbl.cell(ri, ci)
            cell.fill.solid(); cell.fill.fore_color.rgb = C_CARD_DARK if ri % 2 else C_CARD_BG
            p = cell.text_frame.paragraphs[0]; p.text = v
            p.font.size = Pt(9.5); p.font.bold = (ci in (0, 1))
            p.font.color.rgb = C_AMBER if ci == 1 else C_WHITE
    add_bullets(s6, 7.68, 5.62, 4.88, 1.20, [
        ("Isotermas no núcleo:", f"0 °C: {fmt_br(wrf['isoterma_0C_pico_nucleo_km'],2)} km | -20 °C: {fmt_br(wrf['isoterma_m20C_pico_nucleo_km'],2)} km | -40 °C: {fmt_br(wrf['isoterma_m40C_pico_nucleo_km'],2)} km."),
    ], font_size=10.5, space_after=4)
    add_footer(s6)
    set_notes(s6, f"Slide 6: Destacar QGRAUP ({fmt_br(T['QGRAUP']['max_g_kg'],2)} g/kg a {fmt_br(T['QGRAUP']['altura_km'],2)} km), SLW ({fmt_br(T['SLW']['max_g_kg'],2)} g/kg a {fmt_br(T['SLW']['altura_km'],2)} km) alimentando acreção e QHAIL ({fmt_br(T['QHAIL']['max_g_kg'],2)} g/kg a {fmt_br(T['QHAIL']['altura_km'],2)} km, {fmt_br(T['QHAIL']['temperatura_C'])} °C), logo acima da isoterma de 0 °C do núcleo.")

    # SLIDE 7 — Comparação com Observação Real (GOES-19 IR + GLM) vs Refletividade WRF
    s7 = prs.slides.add_slide(blank)
    set_bg(s7)
    add_header(s7, "Observação Real (GOES-19 IR + GLM) vs. Refletividade WRF (d03)",
               f"Observado às 20:30 UTC (-79,2 °C e 1.849 raios GLM no d03) vs. WRF alvo ({alvo_hm}Z: {fmt_br(wrf['refl_max_alvo_dbz'])} dBZ) e pico ({pico_hm}Z: {fmt_br(wrf['refl_max_pico_dbz'])} dBZ)", "13–15 min", 7)
    add_card(s7, 0.65, 1.48, 12.03, 3.85, bg=C_CARD_DARK)
    add_picture_fit(s7, BASE / "figuras/refletividade.png", 0.74, 1.54, 11.85, 3.73)
    add_card(s7, 0.65, 5.45, 12.03, 1.54)
    add_bullets(s7, 0.88, 5.56, 11.6, 1.34, [
        ("Observação real às 20:30 UTC (17:30 BRT):", f"GOES-19 Band 13 registra topo a -79,2 °C (~23 km da cidade) e 1.849 raios GLM sobre o d03 (20:25–20:35Z); radar do Simepar detectou hook echo clássico e a Defesa Civil confirmou tornado F4 (~90% da zona urbana destruída, ventos 333–418 km/h)."),
        ("Comparação WRF vs. Observado:", f"Às {alvo_hm} UTC o WRF ainda estava fraco ({fmt_br(wrf['refl_max_alvo_dbz'],1)} dBZ a {fmt_br(wrf['refl_max_alvo_dist_city_km'],1)} km SW); o pico simulado ({fmt_br(wrf['refl_max_pico_dbz'],2)} dBZ; W = {fmt_br(wrf['w_max_stag_ms'],2)} m/s) atrasou ~3,5 h (00:00 UTC) e deslocou-se {fmt_br(wrf['refl_max_pico_dist_city_km'],1)}–{fmt_br(wrf['w_max_pico_dist_city_km'],1)} km N/NNO."),
    ], font_size=10.8, space_after=4)
    add_footer(s7)
    set_notes(s7, f"Slide 7: Comparar diretamente o painel observado GOES-19 IR 10,3 µm + GLM (20:30 UTC: -79,2 °C e 1.849 raios no d03, além de hook echo Simepar e danos F4 na Defesa Civil) com o WRF às 20:30 UTC (48,1 dBZ) e às 00:00 UTC (88,7 dBZ), explicando o atraso de ~3,5 h e deslocamento de 58,9–66,6 km N/NNO.")

    # SLIDE 8 — Precipitação Acumulada e HAILCAST
    s8 = prs.slides.add_slide(blank)
    set_bg(s8)
    add_header(s8, "Precipitação Acumulada Total e Granizo em Superfície (HAILCAST)",
               "Diagnóstico de chuva acumulada em 24 h e diâmetro máximo de granizo no solo no domínio d03 (2 km)", "15–17 min", 8)
    add_card(s8, 0.65, 1.48, 12.03, 4.15, bg=C_CARD_DARK)
    add_picture_fit(s8, BASE / "figuras/chuva_granizo_d03.png", 0.78, 1.56, 11.77, 3.98)
    add_card(s8, 0.65, 5.75, 12.03, 1.22)
    add_bullets(s8, 0.88, 5.88, 11.6, 1.00, [
        ("Chuva acumulada (RAINC+RAINNC):", f"Máximo de {fmt_br(wrf['chuva_acumulada_max_mm'],2)} mm em ({fmt_br(wrf['chuva_acumulada_max_lat'],2)}°, {fmt_br(wrf['chuva_acumulada_max_lon'],2)}°) e {fmt_br(wrf['chuva_acumulada_city_mm'],2)} mm exatamente em {CITY}."),
        ("HAILCAST_DIAM_MAX no solo:", f"Máximo de {fmt_br(wrf['hail_max_d03_mm'],2)} mm no norte do d03 ({fmt_br(wrf['hail_max_lat'],2)}°, {fmt_br(wrf['hail_max_lon'],2)}°), junto ao núcleo de refletividade, porém {fmt_br(wrf['hail_max_city_mm'],2)} mm sobre a cidade."),
    ], font_size=11.5, space_after=5)
    add_footer(s8)
    set_notes(s8, f"Slide 8: Contrastar a chuva significativa na cidade ({fmt_br(wrf['chuva_acumulada_city_mm'],2)} mm) com a ausência de granizo HAILCAST no ponto da cidade e o máximo de {fmt_br(wrf['hail_max_d03_mm'],2)} mm ~60 km ao norte.")

    # SLIDE 9 — Análise Crítica e Mecanismos Físicos
    s9 = prs.slides.add_slide(blank)
    set_bg(s9)
    add_header(s9, "Análise Crítica, Limitações e Mecanismos Físicos",
               "Interpretação da microfísica (SLW, graupel, granizo), erros espaciais e comparação conceitual com Emanuel (1994)", "17–19 min", 9)
    cards9 = [
        ("1. Erros de Fase e Posição vs. GOES-19",
         f"Às 20:30 UTC (tornado F4 real, GOES-19 -79,2 °C e 1.849 raios GLM), o WRF ainda estava fraco (48,1 dBZ); o pico (88,7 dBZ) atrasou ~3,5 h ({pico_hm}Z) e deslocou-se ~59–67 km N/NNO devido à resolução 3-horária do ERA5 no disparo convectivo.", C_CYAN),
        ("2. Crescimento por Acreção e SLW",
         f"Ascendentes de até {fmt_br(wrf['w_max_stag_ms'],1)} m/s levaram água líquida acima de 0 °C (SLW = {fmt_br(T['SLW']['max_g_kg'],2)} g/kg a {fmt_br(T['SLW']['altura_km'],2)} km / {fmt_br(T['SLW']['temperatura_C'])} °C), alimentando QGRAUP ({fmt_br(T['QGRAUP']['max_g_kg'],2)} g/kg a {fmt_br(T['QGRAUP']['altura_km'],2)} km) e QHAIL ({fmt_br(T['QHAIL']['max_g_kg'],2)} g/kg).", C_EMERALD),
        ("3. Isoterma 0 °C (Obs vs. WRF) e Fusão",
         f"Isoterma 0 °C no WRF ({fmt_br(wrf['isoterma_0C_city_pico_km'],2)}–{fmt_br(wrf['isoterma_0C_pico_nucleo_km'],2)} km) supera a sondagem SBFI ({fmt_br(fz_p1_neu_km,2)} km em 07/11 12Z); a espessa camada quente > 5 km funde o granizo na descida, gerando {fmt_br(wrf['hail_max_d03_mm'],2)} mm só no núcleo extremo.", C_AMBER),
        ("4. Emanuel (1994) Reversível & Water Loading",
         f"Na Parte 1 (05/11 00Z), reter condensado reduziu o CAPE em {fmt_br(em_red_pct)}% ({fmt_br(em_pse)} → {fmt_br(em_rev)} J/kg; Tρ ≈ Tv(1−rl)). No WRF, QRAIN ({fmt_br(T['QRAIN']['max_g_kg'],2)}), QGRAUP ({fmt_br(T['QGRAUP']['max_g_kg'],2)}), QHAIL ({fmt_br(T['QHAIL']['max_g_kg'],2)}) e SLW ({fmt_br(T['SLW']['max_g_kg'],2)} g/kg) impõem esse freio hidrostático e amplificam D⁶ ({fmt_br(wrf['refl_max_pico_dbz'],1)} dBZ).", C_ROSE),
    ]
    for idx, (tit, txt, col) in enumerate(cards9):
        cx = 0.65 + (idx % 2) * 6.10
        cy = 1.50 + (idx // 2) * 2.75
        add_card(s9, cx, cy, 5.93, 2.55)
        tb = s9.shapes.add_textbox(Inches(cx + 0.22), Inches(cy + 0.18), Inches(5.50), Inches(2.20))
        tf = tb.text_frame; tf.word_wrap = True
        p1_p = tf.paragraphs[0]; p1_p.text = tit; p1_p.font.size = Pt(14); p1_p.font.bold = True; p1_p.font.color.rgb = col; p1_p.space_after = Pt(8)
        p2_p = tf.add_paragraph(); p2_p.text = txt; p2_p.font.size = Pt(11.0); p2_p.font.color.rgb = C_WHITE
    add_footer(s9)
    set_notes(s9, f"Slide 9: Conectar quantitativamente o water loading reversível de Emanuel (Parte 1: queda de {fmt_br(em_red_pct)}% no CAPE de 05/11 00Z) ao carregamento simulado (QRAIN={fmt_br(T['QRAIN']['max_g_kg'],2)}, QGRAUP={fmt_br(T['QGRAUP']['max_g_kg'],2)}, QHAIL={fmt_br(T['QHAIL']['max_g_kg'],2)}, SLW={fmt_br(T['SLW']['max_g_kg'],2)} g/kg) e discutir os mecanismos físicos dos erros espaciais/temporais.")

    # SLIDE 10 — Conclusões e Reprodutibilidade
    s10 = prs.slides.add_slide(blank)
    set_bg(s10)
    add_header(s10, "Conclusões e Reprodutibilidade no GitHub",
               "Síntese dos achados no d03 (2 km) e acervo completo de namelists, métricas, figuras e cenas 3D", "19–20 min", 10)
    add_card(s10, 0.65, 1.50, 6.20, 5.40)
    add_bullets(s10, 0.88, 1.72, 5.75, 4.95, [
        ("Rodada validada:", f"WRF-ARW V4.6.0 em 18/6/2 km com 45 níveis concluiu 24 h sem erros (SUCCESS COMPLETE WRF) em {wrf['np_mpi']} núcleos MPI."),
        ("Estrutura microfísica realista:", f"Chuva baixa, SLW ({fmt_br(T['SLW']['max_g_kg'],2)} g/kg), QHAIL ({fmt_br(T['QHAIL']['max_g_kg'],2)} g/kg), QGRAUP ({fmt_br(T['QGRAUP']['max_g_kg'],2)} g/kg) e bigorna de QICE/QSNOW em altura real z = (PH+PHB)/9,81."),
        ("Impacto em superfície:", f"Chuva máxima de {fmt_br(wrf['chuva_acumulada_max_mm'],2)} mm ({fmt_br(wrf['chuva_acumulada_city_mm'],2)} mm na cidade) e HAILCAST de até {fmt_br(wrf['hail_max_d03_mm'],2)} mm no núcleo mais vigoroso."),
        ("Material versionado:", "wps/namelist.wps, rodadas/r1_riobonito_07nov2025/namelist.input, dados/*.json, figuras 3D estáticas e 8 HTMLs Plotly em 3d/."),
        ("Página e apresentação:", "index.html pronta para GitHub Pages, slides PDF/PPTX e apresentação web interativa de 10 slides."),
    ], font_size=12.0, space_after=10)
    add_card(s10, 7.05, 1.50, 5.63, 5.40, bg=C_CARD_DARK)
    add_picture_fit(s10, BASE / "figuras/3d_QHAIL.png", 7.15, 1.60, 5.43, 5.20)
    add_footer(s10)
    set_notes(s10, "Slide 10: Encerrar resumindo os ganhos da convecção explícita e indicando os links no repositório e GitHub Pages.")

    out_pptx = BASE / "apresentacao" / "apresentacao_wrf_riobonito_07nov2025.pptx"
    out_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_pptx))
    print(f"PPTX_SALVO: {out_pptx} ({len(prs.slides)} slides)")
    exportar_pdf(out_pptx)


def exportar_pdf(pptx_path):
    """Exporta PDF via PowerPoint COM (Windows). Ignora silenciosamente se indisponível."""
    try:
        import win32com.client
    except ImportError:
        print("PDF_IGNORADO: win32com indisponível")
        return
    pdf_path = pptx_path.with_suffix(".pdf")
    app = win32com.client.Dispatch("PowerPoint.Application")
    pres = app.Presentations.Open(str(pptx_path), WithWindow=False)
    try:
        pres.SaveAs(str(pdf_path), 32)  # ppSaveAsPDF
    finally:
        pres.Close()
    print(f"PDF_SALVO: {pdf_path}")


if __name__ == "__main__":
    main()
