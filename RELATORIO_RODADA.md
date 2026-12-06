# Rodada `r1_riobonito_07nov2025`

- **Caso:** Rio Bonito do Iguaçu – PR (`07/11/2025`) — Tornado **F4** (~17:30–18:00 BRT / 20:30–21:00 UTC, ventos estimados entre `333` e `418 km/h`, ~90% da área urbana atingida, 6 óbitos e >800 atendimentos segundo Defesa Civil/Simepar).
- **Observação Real no Horário-Alvo (`20:30 UTC`):** **GOES-19 Band 13 (10,3 µm)** com topo mínimo de `-79,2 °C` sobre o `d03` (~23 km da cidade; `-87,0 °C` regional) e **1.849 raios GLM** no `d03` (`20:25–20:35 UTC`), além de assinatura de *hook echo* em radar do Simepar (`figuras/refletividade.png` e `figuras/goes19_ir_glm_2030Z.png`).
- **Conexão com a Parte 1 (Sondagem SBFI 83827):**
  - Isoterma de `0 °C`: observada em `4,68 km` (`576,8 hPa` em 07/11 12Z) e `4,78 km` (`573,4 hPa` em 05/11 00Z) vs. WRF `5,10 km` (cidade) / `5,39 km` (núcleo W máx).
  - Perfil e cinemática: `05/11 00Z` (`MUCAPE = 3299,2 J/kg`, `T/Td = 26,6/22,9 °C`, vento 925 hPa fraco `7,0 kt`, `SRH 0–3 km LM = -65,8 m²/s²`); `07/11 12Z` (`T/Td = 24,6/18,6 °C`, `PW = 46,5 mm`, JBN `41,0–48,0 kt`, `Shear 0–6 km = 30,8 m/s`, `SRH 0–3 km LM = -574,8 m²/s²`).
  - *Water loading* (Emanuel, 1994): redução de `38,0%` no CAPE reversível (`3048,3 → 1889,4 J/kg` em 05/11 00Z) diretamente associada à carga de `QRAIN`, `QGRAUP`, `QHAIL` e `SLW` na nuvem simulada.
- **Ambiente:** Cluster **VLab (UFSC)**; `WRF-ARW V4.6.0`; **`16` núcleos MPI**.
- **Dados de entrada:** **ERA5** (`NSF NCAR ERA5 Open Data` via `era5_to_int`), a cada `3` h, janela `2025-11-07_06:00:00` a `2025-11-08_06:00:00` UTC (`24 h`).
- **Domínios:** `18 / 6 / 2 km` (`58×58`, `79×79`, `97×97`), `45` níveis até `50 hPa`, centrado em `(-25.491, -52.526)`.
- **Física:** `mp_physics = 9` (Milbrandt-Yau 2 momentos), `cu_physics = 3, 0, 0` (Grell-Freitas só no `d01`), `bl_pbl_physics = 1` (YSU), `sf_sfclay_physics = 1` (MM5), `sf_surface_physics = 2` (Noah LSM), `ra_lw/sw = 4/4` (RRTMG), `do_radar_ref = 1`, `hailcast_opt = 0, 0, 1`, passo adaptativo (`target_cfl = 1.2`).
- **Saídas e término:** `history_interval = 60, 30, 15` (`15 min` no `d03`, `97` saídas); **`SUCCESS COMPLETE WRF`**.
- **Alvo (`2025-11-07_20:30:10 UTC`) e Pico (`2025-11-08_00:00:00 UTC`):** alvo = `48,11 dBZ` (`115,4 km` SW); pico = `88,73 dBZ` (`58,9 km` N), `W` máx = `41,61 m/s` (`66,6 km` NNO), chuva máx = `89,21 mm` (cidade: `49,21 mm`), HAILCAST máx = `23,52 mm` (cidade: `0,00 mm`).

| Hidrometeoro | Máx (`g/kg`) | `z` (`km`) | `T` (`°C`) | `P` (`hPa`) | Limiar 3D |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Nuvem (QCLOUD) | `4,052` | `4,89` | `2,2` | `559,5` | `0,10` |
| Chuva (QRAIN) | `6,651` | `4,23` | `6,4` | `608,4` | `0,50` |
| Gelo (QICE) | `2,573` | `10,99` | `-34,4` | `248,4` | `0,05` |
| Neve (QSNOW) | `2,719` | `13,22` | `-58,9` | `174,9` | `0,10` |
| Graupel (QGRAUP) | `9,105` | `10,38` | `-31,3` | `270,2` | `0,50` |
| Granizo (QHAIL) | `8,067` | `5,53` | `-2,5` | `515,7` | `0,10` |
| Água super-resfriada (SLW) | `6,338` | `5,48` | `-1,2` | `520,4` | `0,20` |

- **Resultado em uma frase:** Enquanto GOES-19 + GLM e radar do Simepar registravam a supercélula severa sobre Rio Bonito do Iguaçu às `20:30 UTC`, o WRF simulou o pico convectivo máximo com atraso de ~3,5 h (`00:00 UTC`) e deslocamento de `58,9–66,6 km` ao norte-noroeste da sede municipal.
