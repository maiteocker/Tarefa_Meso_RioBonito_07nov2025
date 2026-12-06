"""
tarefa_sondagens.py - Processamento das 3 radiossondagens (Rio Bonito do Iguaçu – PR (07/11/2025))
Estação WMO 83827 — Foz do Iguaçu — Cataratas (SBFI)
"""
import os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from getsounding_wyoming import getsounding_wyoming
from skewt import skewt
from tcon_emanuel import tcon_emanuel

CASOS = [
    ('ESTÁVEL',  83827, (2025, 11, 6, 12)),
    ('NEUTRA',   83827, (2025, 11, 7, 12)),
    ('INSTÁVEL', 83827, (2025, 11, 5, 0)),
]
CORTE_EMANUEL = False

for regime, est, (a, m, d, h) in CASOS:
    rotulo = f'{regime}: {est} {d:02d}/{m:02d}/{a:04d} {h:02d}Z'
    pasta = f'emanuel_{a:04d}{m:02d}{d:02d}_{h:02d}'
    os.makedirs(pasta, exist_ok=True)
    data, header, status, fonte = getsounding_wyoming(est, a, m, d, h, pasta_saida=pasta)
    if status != 1:
        continue
    ok = np.all(np.isfinite(data[:, [0, 2, 4]]), axis=1)
    skewt(data[ok, 0], data[ok, 2], data[ok, 4] / 100.0, title=rotulo, savepath=os.path.join(pasta, 'skewt.png'))
    tcon_emanuel(pasta, rotulo, CORTE_EMANUEL)
