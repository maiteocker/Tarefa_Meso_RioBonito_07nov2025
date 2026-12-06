# Seminário Final (Partes 1 e 2): Rio Bonito do Iguaçu – PR (07/11/2025)

**Disciplina:** FSC7116 — Meteorologia de Mesoescala (UFSC) | **Docente:** Prof. Dr. Reinaldo Haas

## Links Principais (GitHub Pages e Arquivos)

- **Página Principal Web (Parte 1 + Parte 2):** [index.html](index.html)
- **Parte 1 — Diagnóstico Web (Sondagens & Emanuel, 1994):** [index_parte1.html](index_parte1.html)
- **Parte 1 — Apresentação Web Interativa:** [apresentacao_parte1.html](apresentacao_parte1.html)
- **Parte 1 — Defesa Oral (PDF / PPTX):** [apresentacao/apresentacao_meso_riobonito_07nov2025.pdf](apresentacao/apresentacao_meso_riobonito_07nov2025.pdf) | [.pptx](apresentacao/apresentacao_meso_riobonito_07nov2025.pptx)
- **Parte 1 — Laboratório & QC (PDF / PPTX):** [apresentacao/apresentacao_parte1_lab_riobonito_07nov2025.pdf](apresentacao/apresentacao_parte1_lab_riobonito_07nov2025.pdf) | [.pptx](apresentacao/apresentacao_parte1_lab_riobonito_07nov2025.pptx)
- **Parte 1 — Notebook Jupyter/Colab:** [Seminario_plot_sounding_riobonito_07nov2025.ipynb](Seminario_plot_sounding_riobonito_07nov2025.ipynb)
- **Parte 2 — Apresentação WRF (PDF / PPTX):** [apresentacao/apresentacao_wrf_riobonito_07nov2025.pdf](apresentacao/apresentacao_wrf_riobonito_07nov2025.pdf) | [.pptx](apresentacao/apresentacao_wrf_riobonito_07nov2025.pptx)
- **Parte 2 — Apresentação Web Interativa:** [apresentacao_parte2.html](apresentacao_parte2.html)
- **Relatório e Namelists:** [RELATORIO_RODADA.md](RELATORIO_RODADA.md) | [wps/namelist.wps](wps/namelist.wps) | [rodadas/r1_riobonito_07nov2025/namelist.input](rodadas/r1_riobonito_07nov2025/namelist.input)

## Síntese Auditada (Observação + Parte 1 + WRF `d03`, 2 km)

- **Observação Real (Defesa Civil / Simepar / GOES-19):** Tornado **F4** (~17:30–18:00 BRT / 20:30–21:00 UTC, ventos estimados entre `333` e `418 km/h`, ~90% da área urbana atingida, 6 óbitos e >800 atendimentos). Às `20:30 UTC`, o **GOES-19 (Canal 13, 10,3 µm)** registrou topo convectivo a `-79,2 °C` sobre o `d03` e **1.849 raios GLM** (`20:25–20:35 UTC`), acompanhados de *hook echo* em radar do Simepar.
- **Parte 1 (SBFI 83827):** `05/11 00Z` (`MUCAPE = 3299,2 J/kg`, Emanuel Rev/Pseudo = `1889,4 / 3048,3 J/kg` [−38,0% por *water loading*], vento 925 hPa fraco `7,0 kt`, `SRH 0–3 km LM = -65,8 m²/s²`); `07/11 12Z` (`PW = 46,5 mm`, JBN `41,0–48,0 kt`, `Shear 0–6 km = 30,8 m/s`, `SRH 0–3 km LM = -574,8 m²/s²`, isoterma `0 °C = 4,68 km`).
- **Pico WRF (`2025-11-08_00:00:00 UTC`, saídas `d03` a cada `15 min`):** `REFL_10CM = 88,73 dBZ`, `W = 41,61 m/s`, chuva máx = `89,21 mm`, HAILCAST máx = `23,52 mm`, isoterma `0 °C = 5,10 km` (cidade) / `5,39 km` (núcleo).

| Hidrometeoro | Máx (`g/kg`) | `z` (`km`) | `T` (`°C`) | `P` (`hPa`) | Limiar 3D |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Nuvem (QCLOUD) | `4,052` | `4,89` | `2,2` | `559,5` | `0,10` |
| Chuva (QRAIN) | `6,651` | `4,23` | `6,4` | `608,4` | `0,50` |
| Gelo (QICE) | `2,573` | `10,99` | `-34,4` | `248,4` | `0,05` |
| Neve (QSNOW) | `2,719` | `13,22` | `-58,9` | `174,9` | `0,10` |
| Graupel (QGRAUP) | `9,105` | `10,38` | `-31,3` | `270,2` | `0,50` |
| Granizo (QHAIL) | `8,067` | `5,53` | `-2,5` | `515,7` | `0,10` |
| Água super-resfriada (SLW) | `6,338` | `5,48` | `-1,2` | `520,4` | `0,20` |
