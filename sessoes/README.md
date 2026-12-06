# Visualização 3D e Cenas dos Hidrometeoros (`sessoes/`)

Renderização 3D dos 7 hidrometeoros (`QCLOUD`, `QRAIN`, `QICE`, `QSNOW`, `QGRAUP`, `QHAIL` e `SLW`) para o pico **`2025-11-08_00:00:00 UTC`** no `d03` (`2 km`) de **Rio Bonito do Iguaçu – PR (07/11/2025)**:

- **Altura geopotencial real:** `z = (PH + PHB) / 9,81`, exagero vertical `3×`, câmera fixa (`elev=22°, azim=-55°`), cores e limiares padronizados.
- **PNGs estáticos:** `figuras/3d_*.png` via `marching_cubes`.
- **Explorador interativo:** `3d/*.html` (`plotly.graph_objects.Isosurface`).
