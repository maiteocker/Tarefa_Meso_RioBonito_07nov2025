# -*- coding: utf-8 -*-
"""
Engine parametrizada e reutilizável da Parte 1 (ROTEIRO_ESTUDANTES.md - FSC7116 UFSC)
Executa cálculos MetPy, conferência com Wyoming INDICES, modelo wyoming.f/wyoming.py
de Kerry Emanuel (1994), teste de sensibilidade, QC de taxas de lapso e geração de
todas as figuras científicas da Parte 1, sem nenhum número digitado à mão.
"""

import os
import sys
import re
import io
import json
import math
import shutil
import contextlib
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metpy.calc as mpcalc
from metpy.units import units
from metpy.plots import SkewT, Hodograph


plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.facecolor"] = "white"
plt.rcParams["axes.edgecolor"] = "#64748b"
plt.rcParams["axes.linewidth"] = 1.0

COLOR_EST = "#1f77b4"
COLOR_NEU = "#d97706"
COLOR_INS = "#dc2626"
COLOR_SENS = "#7c3aed"


def parse_wyoming_txt(filepath):
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        texto = f.read()
    linhas = re.sub(r"<[^>]+>", "", texto).splitlines()
    i0 = next(i for i, l in enumerate(linhas) if "PRES" in l and "HGHT" in l)
    nomes = linhas[i0].split()
    fins = [m.end() for m in re.finditer(r"\S+", linhas[i0])]
    k = i0 + 1
    while k < len(linhas) and (not linhas[k].strip() or linhas[k].strip().startswith("-") or "hPa" in linhas[k]):
        k += 1
    regs = []
    for l in linhas[k:]:
        if not l.strip() or not re.match(r"^\s*-?\d", l):
            break
        ini = 0
        vals = []
        for fim in fins:
            campo = l[ini:fim].strip()
            ini = fim
            vals.append(float(campo) if campo else np.nan)
        regs.append(vals)
    t = pd.DataFrame(regs, columns=nomes)
    if "SPED" in t.columns and "SKNT" not in t.columns:
        t["SKNT"] = t["SPED"] * 1.94384449
    elif "SKNT" in t.columns and "SPED" not in t.columns:
        t["SPED"] = t["SKNT"] / 1.94384449
    t = t.dropna(subset=["PRES", "HGHT", "TEMP", "DWPT"]).drop_duplicates(subset=["PRES"])
    return t.sort_values("PRES", ascending=False).reset_index(drop=True)


def parse_wyoming_indices_html(filepath):
    if not os.path.exists(filepath):
        return {}
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        texto = f.read()
    ind = {}
    matches = re.findall(
        r"<TD[^>]*>\s*([A-Za-z0-9_]+)\s*</TD>\s*<TD[^>]*>\s*([^<]+?)\s*</TD>\s*<TD[^>]*>\s*(-?\d+(?:\.\d+)?)\s*</TD>",
        texto or "",
    )
    for code, desc, val in matches:
        c = code.strip()
        ind[c] = {"description": desc.strip(), "value": float(val)}
    return ind


def analyze_lapse_rates_and_qc(df):
    flags = []
    for i in range(len(df) - 1):
        p_bot = float(df.loc[i, "PRES"])
        p_top = float(df.loc[i + 1, "PRES"])
        dz = float(df.loc[i + 1, "HGHT"] - df.loc[i, "HGHT"])
        if dz <= 0:
            continue
        dT = float(df.loc[i + 1, "TEMP"] - df.loc[i, "TEMP"])
        gamma = -(dT / dz) * 1000.0
        dtheta_dz = float((df.loc[i + 1, "THTA"] - df.loc[i, "THTA"]) / dz) * 1000.0 if "THTA" in df.columns else 0.0
        dtheta_e = float(df.loc[i + 1, "THTE"] - df.loc[i, "THTE"]) if "THTE" in df.columns else 0.0
        is_super = gamma > 9.8
        is_large_dthe = abs(dtheta_e) > 12.0
        if is_super or is_large_dthe:
            flags.append({
                "layer_p_bottom": round(p_bot, 1),
                "layer_p_top": round(p_top, 1),
                "dz_m": round(dz, 1),
                "dT_C": round(dT, 2),
                "gamma_K_km": round(gamma, 2),
                "dtheta_dz_K_km": round(dtheta_dz, 2),
                "dtheta_e_K": round(dtheta_e, 2),
                "is_superadiabatic": bool(is_super),
                "is_large_dthe": bool(is_large_dthe),
            })
    return flags


def escreve_sounding_emanuel(df, station, dt_obj, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    arq = os.path.join(out_dir, "sounding.txt")
    with open(arq, "w", encoding="latin1") as f:
        f.write("\n" * 10)
        for _, r in df.iterrows():
            f.write(f"{r['PRES']:7.1f}{r['HGHT']:7.0f}{r['TEMP']:7.1f}{r['DWPT']:7.1f}\n")
        f.write("</PRE>\n")
        f.write(f"Station identifier: {station}\n")
        f.write(f"Station number: {station}\n")
        f.write(f"Observation time: {dt_obj:%y%m%d} {dt_obj:%H%M}\n")
    with open(os.path.join(out_dir, "header.txt"), "w", encoding="utf-8") as fh:
        fh.write(f"{station} {dt_obj.hour} {dt_obj.month} {dt_obj.day} {dt_obj.year}")
    with open(os.path.join(out_dir, "modsound.txt"), "w", encoding="utf-8") as fh:
        for _, r in df.iterrows():
            rh_val = r["RELH"] / 100.0 if "RELH" in df.columns and np.isfinite(r["RELH"]) else 0.5
            fh.write(f"{r['PRES']:f} {r['TEMP']:f} {np.clip(rh_val, 0, 1):f}\n")
    return arq


def parse_emanuel_cape_out(filepath):
    with open(filepath, "r", encoding="latin1") as f:
        lines = [l.split() for l in f if re.match(r"^\s*-?\d+\.\d", l)]
    arr = np.array([[float(x) for x in l[:8]] for l in lines])
    i_max_pse = int(np.argmax(arr[:, 6]))
    i_max_rev = int(np.argmax(arr[:, 5]))
    i_max_dc = int(np.argmax(arr[:, 7]))
    return {
        "surface_p_hPa": round(float(arr[0, 0]), 1),
        "surface_pa_rev_Jkg": round(float(arr[0, 1]), 1),
        "surface_pa_pseudo_Jkg": round(float(arr[0, 2]), 1),
        "surface_cin_rev_Jkg": round(float(arr[0, 3]), 1),
        "surface_cin_pseudo_Jkg": round(float(arr[0, 4]), 1),
        "surface_cape_rev_Jkg": round(float(arr[0, 5]), 1),
        "surface_cape_pseudo_Jkg": round(float(arr[0, 6]), 1),
        "surface_dcape_emanuel_Jkg": round(float(arr[0, 7]), 1),
        "max_cape_rev_Jkg": round(float(arr[i_max_rev, 5]), 1),
        "max_cape_rev_p_hPa": round(float(arr[i_max_rev, 0]), 1),
        "max_cape_pseudo_Jkg": round(float(arr[i_max_pse, 6]), 1),
        "max_cape_p_hPa": round(float(arr[i_max_pse, 0]), 1),
        "max_dcape_emanuel_Jkg": round(float(arr[i_max_dc, 7]), 1),
        "max_dcape_p_hPa": round(float(arr[i_max_dc, 0]), 1),
    }


def calc_full_metpy(df):
    p = df["PRES"].values * units.hPa
    T = df["TEMP"].values * units.degC
    Td = df["DWPT"].values * units.degC
    z = df["HGHT"].values * units.meter
    h = z - z[0]

    sknt = df["SKNT"].values
    drct = df["DRCT"].values
    has_w = np.isfinite(sknt) & np.isfinite(drct)
    u = np.full(len(df), np.nan)
    v = np.full(len(df), np.nan)
    if has_w.any():
        u_val, v_val = mpcalc.wind_components(sknt[has_w] * units.knots, drct[has_w] * units.deg)
        u[has_w] = u_val.to("m/s").m
        v[has_w] = v_val.to("m/s").m
    u_q = u * units("m/s")
    v_q = v * units("m/s")

    def tenta(fn, default=None):
        try:
            val = fn()
            if hasattr(val, "m"):
                val = val.m
            if val is None or (isinstance(val, (float, np.floating)) and np.isnan(val)):
                return default
            return round(float(val), 2)
        except Exception:
            return default

    prof_sb = mpcalc.parcel_profile(p, T[0], Td[0]).to("degC")
    cape_sb, cin_sb = mpcalc.surface_based_cape_cin(p, T, Td)
    p_ml, T_ml, Td_ml = mpcalc.mixed_parcel(p, T, Td, depth=100 * units.hPa)
    prof_ml = mpcalc.parcel_profile(p, T_ml, Td_ml).to("degC")
    cape_ml, cin_ml = mpcalc.mixed_layer_cape_cin(p, T, Td, depth=100 * units.hPa)
    cape_mu, cin_mu = mpcalc.most_unstable_cape_cin(p, T, Td)
    p_mu, T_mu, Td_mu, i_mu = mpcalc.most_unstable_parcel(p, T, Td)
    prof_mu = mpcalc.parcel_profile(p[i_mu:], T_mu, Td_mu).to("degC")

    lcl_p, lcl_t = mpcalc.lcl(p[0], T[0], Td[0])
    lfc_p, _ = mpcalc.lfc(p, T, Td, prof_sb)
    el_p, _ = mpcalc.el(p, T, Td, prof_sb)

    lcl_ml = mpcalc.lcl(p_ml, T_ml, Td_ml)
    lfc_ml = mpcalc.lfc(p, T, Td, prof_ml)
    el_ml = mpcalc.el(p, T, Td, prof_ml)
    lfc_mu, _ = mpcalc.lfc(p[i_mu:], T[i_mu:], Td[i_mu:], prof_mu)
    el_mu, _ = mpcalc.el(p[i_mu:], T[i_mu:], Td[i_mu:], prof_mu)

    pw = mpcalc.precipitable_water(p, Td).to("mm")
    li = tenta(lambda: mpcalc.lifted_index(p, T, prof_sb)[0])
    li_ml = tenta(lambda: mpcalc.lifted_index(p, T, prof_ml)[0])
    k_idx = tenta(lambda: mpcalc.k_index(p, T, Td))
    tt = tenta(lambda: mpcalc.total_totals_index(p, T, Td))
    ct = tenta(lambda: mpcalc.cross_totals(p, T, Td))
    vt = tenta(lambda: mpcalc.vertical_totals(p, T))
    show = tenta(lambda: mpcalc.showalter_index(p, T, Td)[0])
    dcape = tenta(lambda: mpcalc.downdraft_cape(p, T, Td)[0])

    ccl_res = None
    try:
        ccl_res = mpcalc.ccl(p, T, Td)
    except Exception:
        pass
    p_ccl = round(float(ccl_res[0].m), 1) if isinstance(ccl_res, tuple) and not np.isnan(ccl_res[0].m) else None
    Tc = round(float(ccl_res[2].to("degC").m), 1) if isinstance(ccl_res, tuple) and not np.isnan(ccl_res[2].m) else None

    fz_p = None
    fz_z_m = None
    for idx_t in range(len(T) - 1):
        if (T.m[idx_t] >= 0 and T.m[idx_t + 1] <= 0) or (T.m[idx_t] <= 0 and T.m[idx_t + 1] >= 0):
            fz_p = round(float(np.interp(0, [T.m[idx_t + 1], T.m[idx_t]], [p.m[idx_t + 1], p.m[idx_t]])), 1)
            fz_z_m = round(float(np.interp(0, [T.m[idx_t + 1], T.m[idx_t]], [z.m[idx_t + 1], z.m[idx_t]])), 1)
            break

    tw_0_p = None
    try:
        tw_arr = mpcalc.wet_bulb_temperature(p, T, Td).to("degC").m
        for idx_t in range(len(tw_arr) - 1):
            if (tw_arr[idx_t] >= 0 and tw_arr[idx_t + 1] <= 0) or (tw_arr[idx_t] <= 0 and tw_arr[idx_t + 1] >= 0):
                tw_0_p = round(float(np.interp(0, [tw_arr[idx_t + 1], tw_arr[idx_t]], [p.m[idx_t + 1], p.m[idx_t]])), 1)
                break
    except Exception:
        pass

    if has_w.sum() >= 4:
        p_w = p[has_w]
        u_w = u_q[has_w]
        v_w = v_q[has_w]
        h_w = h[has_w]
        sp_w = mpcalc.wind_speed(u_w, v_w)
        dir_w = mpcalc.wind_direction(u_w, v_w)
        sweat = tenta(lambda: mpcalc.sweat_index(p_w, T[has_w], Td[has_w], sp_w, dir_w)[0])
        sweat_kt = tenta(lambda: mpcalc.sweat_index(p_w, T[has_w], Td[has_w], sp_w.to("knot"), dir_w)[0])

        s01 = mpcalc.bulk_shear(p_w, u_w, v_w, height=h_w, depth=1 * units.km)
        s03 = mpcalc.bulk_shear(p_w, u_w, v_w, height=h_w, depth=3 * units.km)
        s06 = mpcalc.bulk_shear(p_w, u_w, v_w, height=h_w, depth=6 * units.km)
        bs01_ms = float(mpcalc.wind_speed(s01[0], s01[1]).to("m/s").m)
        bs01_kt = float(mpcalc.wind_speed(s01[0], s01[1]).to("kt").m)
        bs03_ms = float(mpcalc.wind_speed(s03[0], s03[1]).to("m/s").m)
        bs03_kt = float(mpcalc.wind_speed(s03[0], s03[1]).to("kt").m)
        bs06_ms = float(mpcalc.wind_speed(s06[0], s06[1]).to("m/s").m)
        bs06_kt = float(mpcalc.wind_speed(s06[0], s06[1]).to("kt").m)

        rm, lm, mw = mpcalc.bunkers_storm_motion(p_w, u_w, v_w, h_w)
        lm_u = float(lm[0].to("m/s").m)
        lm_v = float(lm[1].to("m/s").m)
        rm_u = float(rm[0].to("m/s").m)
        rm_v = float(rm[1].to("m/s").m)
        mw_u = float(mw[0].to("m/s").m)
        mw_v = float(mw[1].to("m/s").m)
        lm_spd_ms = float(mpcalc.wind_speed(lm[0], lm[1]).to("m/s").m)
        lm_spd_kt = float(mpcalc.wind_speed(lm[0], lm[1]).to("kt").m)
        lm_dir = float(mpcalc.wind_direction(lm[0], lm[1]).to("deg").m)

        srh01_lm = float(mpcalc.storm_relative_helicity(h_w, u_w, v_w, depth=1 * units.km, storm_u=lm[0], storm_v=lm[1])[2].m)
        srh03_lm = float(mpcalc.storm_relative_helicity(h_w, u_w, v_w, depth=3 * units.km, storm_u=lm[0], storm_v=lm[1])[2].m)
        srh03_rm = float(mpcalc.storm_relative_helicity(h_w, u_w, v_w, depth=3 * units.km, storm_u=rm[0], storm_v=rm[1])[2].m)

        m6 = h_w <= 6 * units.km
        m05 = h_w <= 500 * units.m
        brn_shear_ms = None
        brn = None
        if m6.any() and m05.any():
            u6, v6 = np.mean(u_w[m6]), np.mean(v_w[m6])
            u05, v05 = np.mean(u_w[m05]), np.mean(v_w[m05])
            brn_sh = 0.5 * ((u6 - u05) ** 2 + (v6 - v05) ** 2)
            if brn_sh.m > 0:
                brn_shear_ms = round(float(np.sqrt(2 * brn_sh).to("m/s").m), 2)
                brn = round(float((cape_mu / brn_sh).to("dimensionless").m), 2)
    else:
        sweat = sweat_kt = brn = brn_shear_ms = None
        bs01_ms = bs01_kt = bs03_ms = bs03_kt = bs06_ms = bs06_kt = 0.0
        lm_u = lm_v = rm_u = rm_v = mw_u = mw_v = lm_spd_ms = lm_spd_kt = lm_dir = 0.0
        srh01_lm = srh03_lm = srh03_rm = 0.0
        rm = (np.nan * units("m/s"), np.nan * units("m/s"))
        lm = (np.nan * units("m/s"), np.nan * units("m/s"))

    theta = mpcalc.potential_temperature(p, T).to("K")
    thetae = mpcalc.equivalent_potential_temperature(p, T, Td).to("K")
    thetas = mpcalc.saturation_equivalent_potential_temperature(p, T).to("K")
    rh = mpcalc.relative_humidity_from_dewpoint(T, Td)
    mixrat = mpcalc.mixing_ratio_from_relative_humidity(p, T, rh).to("g/kg")
    vp = mpcalc.vapor_pressure(p[0], mixrat[0].to("g/g")).to("hPa")
    spechum = mpcalc.specific_humidity_from_mixing_ratio(mixrat[0].to("g/g")).to("g/kg")
    S = -(T.to("K").m / theta.m) * np.gradient(theta.m, p.m)
    N2 = mpcalc.brunt_vaisala_frequency_squared(z, theta).to("1/s^2").m

    # Nível de referência de baixos níveis (850 hPa se superfície < 925 hPa, senão 925 hPa)
    p_ref_target = 850.0 if float(p[0].m) < 925.0 else 925.0
    idx_ll = int((df["PRES"] - p_ref_target).abs().idxmin())
    p_ll = float(df.loc[idx_ll, "PRES"])
    w_ll_kt = float(sknt[idx_ll]) if np.isfinite(sknt[idx_ll]) else 0.0
    w_ll_ms = round(w_ll_kt / 1.94384449, 2)
    w_ll_dir = float(drct[idx_ll]) if np.isfinite(drct[idx_ll]) else 0.0
    t_ll = float(df.loc[idx_ll, "TEMP"])
    td_ll = float(df.loc[idx_ll, "DWPT"])
    the_ll = float(thetae[idx_ll].m)

    # Pico de theta_e nos primeiros 400 hPa acima da superfície
    mask_low = (p.m >= p[0].m - 350.0)
    idx_the_max = int(np.nanargmax(np.where(mask_low, thetae.m, -9999)))
    mask_mid = (p.m <= p[idx_the_max].m - 50.0) & (p.m >= 450.0)
    idx_the_min = int(np.nanargmin(np.where(mask_mid, thetae.m, 9999))) if mask_mid.any() else len(p) - 1

    lfc_val = round(float(lfc_p.to("hPa").m), 1) if not np.isnan(lfc_p.m) else None
    el_val = round(float(el_p.to("hPa").m), 1) if not np.isnan(el_p.m) else None
    lfc_mu_val = round(float(lfc_mu.to("hPa").m), 1) if not np.isnan(lfc_mu.m) else None
    el_mu_val = round(float(el_mu.to("hPa").m), 1) if not np.isnan(el_mu.m) else None

    diag = {
        "p_sfc_hPa": round(float(p[0].m), 1),
        "z_sfc_m": round(float(z[0].m), 1),
        "t_sfc_C": round(float(T[0].m), 1),
        "td_sfc_C": round(float(Td[0].m), 1),
        "rh_sfc_pct": round(float(rh[0].to("percent").m), 1),
        "mixr_sfc_gkg": round(float(mixrat[0].m), 2),
        "vp_sfc_hPa": round(float(vp.m), 2),
        "spechum_sfc_gkg": round(float(spechum.m), 2),
        "theta_sfc_K": round(float(theta[0].m), 1),
        "thetae_sfc_K": round(float(thetae[0].m), 1),
        "pw_mm": round(float(pw.m), 1),
        "lcl_p_hPa": round(float(lcl_p.to("hPa").m), 1),
        "lcl_t_C": round(float(lcl_t.to("degC").m), 1),
        "lcl_ml_p_hPa": round(float(lcl_ml[0].to("hPa").m), 1),
        "lfc_ml_p_hPa": round(float(lfc_ml[0].to("hPa").m), 1) if not np.isnan(lfc_ml[0].m) else None,
        "el_ml_p_hPa": round(float(el_ml[0].to("hPa").m), 1) if not np.isnan(el_ml[0].m) else None,
        "sbcape_Jkg": round(float(cape_sb.m), 1),
        "sbcin_Jkg": round(float(cin_sb.m), 1),
        "mucape_Jkg": round(float(cape_mu.m), 1),
        "mucin_Jkg": round(float(cin_mu.m), 1),
        "mu_origin_p_hPa": round(float(p_mu.to("hPa").m), 1),
        "mu_lfc_p_hPa": lfc_mu_val,
        "mu_el_p_hPa": el_mu_val,
        "mlcape_Jkg": round(float(cape_ml.m), 1),
        "mlcin_Jkg": round(float(cin_ml.m), 1),
        "lfc_p_hPa": lfc_val,
        "el_p_hPa": el_val,
        "ccl_p_hPa": p_ccl,
        "tc_C": Tc,
        "freezing_p_hPa": fz_p,
        "freezing_z_m": fz_z_m,
        "wetbulb0_p_hPa": tw_0_p,
        "lifted_index_K": round(li, 1) if li is not None else None,
        "lifted_index_ml_K": round(li_ml, 1) if li_ml is not None else None,
        "k_index_C": round(k_idx, 1) if k_idx is not None else None,
        "total_totals_C": round(tt, 1) if tt is not None else None,
        "cross_totals_C": round(ct, 1) if ct is not None else None,
        "vertical_totals_C": round(vt, 1) if vt is not None else None,
        "showalter_K": round(show, 1) if show is not None else None,
        "sweat_index": round(sweat, 1) if sweat is not None else None,
        "sweat_index_kt": round(sweat_kt, 1) if sweat_kt is not None else None,
        "brn": brn,
        "brn_shear_ms": brn_shear_ms,
        "dcape_metpy_Jkg": round(dcape, 1) if dcape is not None else None,
        "bulk_shear_0_1km_ms": round(bs01_ms, 2),
        "bulk_shear_0_1km_kt": round(bs01_kt, 1),
        "bulk_shear_0_3km_ms": round(bs03_ms, 2),
        "bulk_shear_0_3km_kt": round(bs03_kt, 1),
        "bulk_shear_0_6km_ms": round(bs06_ms, 2),
        "bulk_shear_0_6km_kt": round(bs06_kt, 1),
        "bunkers_lm_u_ms": round(lm_u, 2),
        "bunkers_lm_v_ms": round(lm_v, 2),
        "bunkers_rm_u_ms": round(rm_u, 2),
        "bunkers_rm_v_ms": round(rm_v, 2),
        "mean_wind_u_ms": round(mw_u, 2),
        "mean_wind_v_ms": round(mw_v, 2),
        "bunkers_lm_spd_kt": round(lm_spd_kt, 1),
        "bunkers_lm_spd_ms": round(lm_spd_ms, 2),
        "bunkers_lm_dir_deg": round(lm_dir, 1),
        "srh_0_1km_lm_m2s2": round(srh01_lm, 1),
        "srh_0_3km_lm_m2s2": round(srh03_lm, 1),
        "srh_0_3km_rm_m2s2": round(srh03_rm, 1),
        "p_level_low": round(p_ll, 1),
        "wind_low_spd_kt": round(w_ll_kt, 1),
        "wind_low_spd_ms": round(w_ll_ms, 1),
        "wind_low_dir_deg": round(w_ll_dir, 1),
        "t_low_C": round(t_ll, 1),
        "td_low_C": round(td_ll, 1),
        "theta_e_low_K": round(the_ll, 1),
        "theta_e_max_K": round(float(thetae[idx_the_max].m), 1),
        "theta_e_max_p_hPa": round(float(p[idx_the_max].m), 1),
        "theta_e_max_mixr_gkg": round(float(mixrat[idx_the_max].m), 2),
        "theta_e_min_mid_K": round(float(thetae[idx_the_min].m), 1),
        "theta_e_min_mid_p_hPa": round(float(p[idx_the_min].m), 1),
    }

    perfil = dict(
        p=p, T=T, Td=Td, z=z, h=h, u=u_q, v=v_q, has_w=has_w,
        prof_sb=prof_sb, prof_ml=prof_ml, prof_mu=prof_mu, i_mu=i_mu, p_mu=p_mu,
        lcl_sb=(lcl_p, lcl_t), lfc_sb=(lfc_p, None), el_sb=(el_p, None),
        bunkers_lm=lm, bunkers_rm=rm,
        theta=theta, thetae=thetae, thetas=thetas, rh=rh, mixrat=mixrat, S=S, N2=N2,
    )
    return diag, perfil


def plot_individual_soundings(casos_proc, met_dir, station_title):
    out_names = ["fig_sounding_1_estavel.png", "fig_sounding_2_neutra.png", "fig_sounding_3_instavel.png"]
    for idx, (c, fname) in enumerate(zip(casos_proc, out_names)):
        P = c["perfil"]
        D = c["diag"]
        has_w = P["has_w"]

        fig = plt.figure(figsize=(19.5, 10.8), dpi=150)
        gs = fig.add_gridspec(2, 2, width_ratios=[1.52, 1.0], height_ratios=[1.0, 1.38], wspace=0.22, hspace=0.30)

        skew = SkewT(fig, rotation=45, subplot=gs[:, 0])
        skew.plot(P["p"], P["T"], "#dc2626", lw=2.3, label="Temperatura T (°C)")
        skew.plot(P["p"], P["Td"], "#16a34a", lw=2.3, label="Ponto de Orvalho Td (°C)")
        skew.plot(P["p"], P["prof_sb"], "k--", lw=1.5, label="Parcela Superfície (SB)")
        skew.plot(P["p"], P["prof_ml"], color="#7c3aed", ls=":", lw=1.5, label="Parcela Misturada (ML 100 hPa)")
        skew.plot(P["p"][P["i_mu"]:], P["prof_mu"], color="#d97706", ls="-.", lw=1.9,
                  label=f"Parcela Mais Instável (MU, {D['mu_origin_p_hPa']:.0f} hPa)")

        skew.shade_cape(P["p"][P["i_mu"]:], P["T"][P["i_mu"]:], P["prof_mu"], color="#fca5a5", alpha=0.42)
        skew.shade_cin(P["p"], P["T"], P["prof_sb"], color="#93c5fd", alpha=0.38)

        for lbl, pval, col in [
            ("LCL", D["lcl_p_hPa"], "#0284c7"),
            ("LFC (MU)", D["mu_lfc_p_hPa"], "#d97706"),
            ("EL (MU)", D["mu_el_p_hPa"], "#7c3aed"),
        ]:
            if pval is not None:
                skew.ax.axhline(pval * units.hPa, color=col, ls=":", lw=1.3, label=f"{lbl}: {pval:.0f} hPa")

        if has_w.any():
            passo = max(1, int(has_w.sum()) // 24)
            skew.plot_barbs(P["p"][has_w][::passo], P["u"][has_w][::passo].to("knots"), P["v"][has_w][::passo].to("knots"))

        skew.plot_dry_adiabats(lw=0.45, color="#94a3b8", ls="--")
        skew.plot_moist_adiabats(lw=0.45, color="#60a5fa", ls="--")
        skew.plot_mixing_lines(lw=0.45, color="#10b981", ls=":")
        skew.ax.set_ylim(max(1020, D["p_sfc_hPa"] + 25), 100)
        skew.ax.set_xlim(-45, 42)
        skew.ax.set_title("Diagrama Skew-T / Log-P", fontsize=12.5, fontweight="bold")
        skew.ax.set_xlabel("Temperatura (°C)")
        skew.ax.set_ylabel("Pressão (hPa)")
        skew.ax.legend(loc="upper left", fontsize=8.5, framealpha=0.92)

        ax_hodo = fig.add_subplot(gs[0, 1])
        hodo = Hodograph(ax_hodo, component_range=65.0)
        hodo.add_grid(increment=20, color="#cbd5e1", linestyle="--")
        sel_hodo = has_w & (P["p"].m >= 100)
        if sel_hodo.any():
            u_kt = P["u"][sel_hodo].to("knots").m
            v_kt = P["v"][sel_hodo].to("knots").m
            h_km = P["h"][sel_hodo].to("km").m
            lc = hodo.plot_colormapped(u_kt, v_kt, h_km, cmap="viridis")
            plt.colorbar(lc, ax=ax_hodo, label="Altura AGL (km)", shrink=0.82, pad=0.03)
            lm, rm = P["bunkers_lm"], P["bunkers_rm"]
            if np.isfinite(lm[0].m):
                u_lm, v_lm = lm[0].to("knots").m, lm[1].to("knots").m
                u_rm, v_rm = rm[0].to("knots").m, rm[1].to("knots").m
                ax_hodo.plot(u_lm, v_lm, "s", color="#0284c7", ms=8.5, mec="k", label=f"Bunkers LM ({np.hypot(u_lm, v_lm):.0f} kt)")
                ax_hodo.plot(u_rm, v_rm, "D", color="#dc2626", ms=8.0, mec="k", label=f"Bunkers RM ({np.hypot(u_rm, v_rm):.0f} kt)")
                ax_hodo.legend(loc="lower left", fontsize=8.2, framealpha=0.92)
        ax_hodo.set_title("Hodógrafo Vertical do Vento (kt)", fontsize=11.5, fontweight="bold")
        ax_hodo.set_xlabel("U (kt)")
        ax_hodo.set_ylabel("V (kt)")

        ax_tb = fig.add_subplot(gs[1, 1])
        ax_tb.axis("off")
        f0 = lambda v, u="": f"{v:.0f} {u}".strip() if v is not None else "n/d"
        f1 = lambda v, u="": f"{v:.1f} {u}".strip() if v is not None else "n/d"
        col1 = [
            ("P Superfície", f1(D["p_sfc_hPa"], "hPa")),
            ("LCL (SB)", f0(D["lcl_p_hPa"], "hPa")),
            ("LFC (MU)", f0(D["mu_lfc_p_hPa"], "hPa")),
            ("EL (MU)", f0(D["mu_el_p_hPa"], "hPa")),
            ("SBCAPE", f1(D["sbcape_Jkg"], "J/kg")),
            ("SBCIN", f1(D["sbcin_Jkg"], "J/kg")),
            ("MLCAPE", f1(D["mlcape_Jkg"], "J/kg")),
            ("MLCIN", f1(D["mlcin_Jkg"], "J/kg")),
            ("MUCAPE", f1(D["mucape_Jkg"], "J/kg")),
            ("MUCIN", f1(D["mucin_Jkg"], "J/kg")),
            ("Emanuel CAPE Rev (Máx)", f1(D["emanuel"]["max_cape_rev_Jkg"], "J/kg")),
            ("Emanuel CAPE Pse (Máx)", f1(D["emanuel"]["max_cape_pseudo_Jkg"], "J/kg")),
            ("Shear 0–6 km", f"{D['bulk_shear_0_6km_ms']:.1f} m/s ({D['bulk_shear_0_6km_kt']:.0f} kt)"),
            ("SRH 0–3 km (LM)", f1(D["srh_0_3km_lm_m2s2"], "m²/s²")),
        ]
        col2 = [
            ("Elevação Estação", f0(D["z_sfc_m"], "m")),
            ("Água Precipitável (PW)", f1(D["pw_mm"], "mm")),
            ("K-Index", f1(D["k_index_C"], "°C")),
            ("Total Totals", f1(D["total_totals_C"], "°C")),
            ("Showalter Index", f1(D["showalter_K"], "K")),
            ("Lifted Index (SB)", f1(D["lifted_index_K"], "K")),
            ("SWEAT Index", f1(D["sweat_index"], "")),
            ("DCAPE (MetPy)", f0(D["dcape_metpy_Jkg"], "J/kg")),
            ("DCAPE (Emanuel Máx)", f1(D["emanuel"]["max_dcape_emanuel_Jkg"], "J/kg")),
            ("Isoterma 0 °C", f0(D["freezing_p_hPa"], "hPa")),
            ("UR Superfície", f1(D["rh_sfc_pct"], "%")),
            ("Razão Mistura Sup.", f1(D["mixr_sfc_gkg"], "g/kg")),
            ("θ Superfície", f1(D["theta_sfc_K"], "K")),
            ("θe Máx Baixos Níveis", f"{D['theta_e_max_K']:.1f} K ({D['theta_e_max_p_hPa']:.0f} hPa)"),
        ]
        rows = [[a, b, c2, d2] for (a, b), (c2, d2) in zip(col1, col2)]
        tbl = ax_tb.table(cellText=rows, colLabels=["Parâmetro", "Valor", "Parâmetro", "Valor"],
                          colWidths=[0.33, 0.17, 0.33, 0.17], loc="center", cellLoc="center")
        tbl.auto_set_font_size(False)
        tbl.set_fontsize(8.3)
        tbl.scale(1.0, 1.34)
        for (r_i, _), cell in tbl.get_celld().items():
            if r_i == 0:
                cell.set_facecolor("#1e3a8a")
                cell.set_text_props(color="white", weight="bold")
            elif r_i % 2 == 0:
                cell.set_facecolor("#f1f5f9")
        ax_tb.set_title("Diagnósticos Termodinâmicos, Cinemáticos e Emanuel (1994)", fontsize=11, fontweight="bold", pad=8)

        fig.suptitle(f"{c['regime']} — {station_title} ({c['station']}) — {c['dt']:%d/%m/%Y %H:00} UTC",
                     fontsize=14.5, fontweight="bold", y=0.98)
        plt.savefig(os.path.join(met_dir, fname), dpi=150, bbox_inches="tight")
        plt.close(fig)


def plot_tripartite_skewt(casos_proc, met_dir, station_title):
    fig = plt.figure(figsize=(19.5, 7.6), dpi=150)
    colors = [COLOR_EST, COLOR_NEU, COLOR_INS]
    for i, (c, col) in enumerate(zip(casos_proc, colors)):
        P = c["perfil"]
        D = c["diag"]
        skew = SkewT(fig, rotation=45, subplot=(1, 3, i + 1))
        skew.plot(P["p"], P["T"], "#dc2626", lw=2.1, label="T (°C)")
        skew.plot(P["p"], P["Td"], "#16a34a", lw=2.1, label="Td (°C)")
        skew.plot(P["p"][P["i_mu"]:], P["prof_mu"], "k--", lw=1.6, label=f"Parcela MU ({D['mu_origin_p_hPa']:.0f} hPa)")
        skew.shade_cape(P["p"][P["i_mu"]:], P["T"][P["i_mu"]:], P["prof_mu"], color="#fca5a5", alpha=0.40)
        skew.shade_cin(P["p"][P["i_mu"]:], P["T"][P["i_mu"]:], P["prof_mu"], color="#93c5fd", alpha=0.35)
        if P["has_w"].any():
            passo = max(1, int(P["has_w"].sum()) // 18)
            skew.plot_barbs(P["p"][P["has_w"]][::passo], P["u"][P["has_w"]][::passo].to("knots"),
                            P["v"][P["has_w"]][::passo].to("knots"), length=5.8)
        skew.plot_dry_adiabats(lw=0.4, color="#94a3b8", ls="--")
        skew.plot_moist_adiabats(lw=0.4, color="#60a5fa", ls="--")
        skew.plot_mixing_lines(lw=0.4, color="#10b981", ls=":")
        skew.ax.set_ylim(max(1020, D["p_sfc_hPa"] + 25), 150)
        skew.ax.set_xlim(-42, 40)
        skew.ax.set_title(
            f"{c['regime']} ({c['dt']:%d/%m/%Y %HZ})\nMUCAPE = {D['mucape_Jkg']:.1f} J/kg | PW = {D['pw_mm']:.1f} mm",
            fontsize=10.8, fontweight="bold", color=col,
        )
        skew.ax.set_xlabel("Temperatura (°C)")
        skew.ax.set_ylabel("Pressão (hPa)" if i == 0 else "")
        skew.ax.legend(loc="upper left", fontsize=8)

    fig.suptitle(f"Comparação Tríplice Skew-T / Log-P — {station_title} ({casos_proc[0]['station']})",
                 fontsize=13.5, fontweight="bold", y=1.01)
    plt.tight_layout()
    plt.savefig(os.path.join(met_dir, "fig_3_soundings_complete_analysis.png"), dpi=155, bbox_inches="tight")
    plt.close(fig)


def plot_profiles_all(casos_proc, met_dir, station_title):
    P_TOPO = 200.0
    yticks = [1000, 925, 850, 700, 600, 500, 400, 300, 250, 200]
    p_max_plot = max(1020.0, max(c["diag"]["p_sfc_hPa"] for c in casos_proc) + 20.0)

    # 1. fig_perfis_theta_triplice.png
    fig, axs = plt.subplots(1, 3, figsize=(18, 7.2), sharey=True, dpi=150)
    all_th = []
    for c in casos_proc:
        P = c["perfil"]
        sel = P["p"].m >= P_TOPO
        all_th.extend([P["theta"].m[sel], P["thetae"].m[sel], P["thetas"].m[sel]])
    flat_th = np.concatenate(all_th)
    xmin_th = math.floor(np.nanmin(flat_th) / 5.0) * 5 - 3
    xmax_th = math.ceil(np.nanmax(flat_th) / 5.0) * 5 + 3

    for ax, c in zip(axs, casos_proc):
        P = c["perfil"]
        sel = P["p"].m >= P_TOPO
        pp = P["p"].m[sel]
        ax.plot(P["theta"].m[sel], pp, color="#1d4ed8", lw=2.1, label="θ (Potencial Seca)")
        ax.plot(P["thetae"].m[sel], pp, color="#dc2626", lw=2.2, label="θe (Potencial Equivalente)")
        ax.plot(P["thetas"].m[sel], pp, color="#16a34a", lw=2.0, ls="--", label="θes (Equiv. Saturação)")
        ax.set_yscale("log")
        ax.set_ylim(p_max_plot, P_TOPO)
        ax.set_xlim(xmin_th, xmax_th)
        ax.set_yticks([y for y in yticks if y <= p_max_plot])
        ax.set_yticklabels([str(y) for y in yticks if y <= p_max_plot])
        ax.minorticks_off()
        ax.grid(alpha=0.35, ls=":")
        ax.set_xlabel("Temperatura Potencial (K)", fontweight="bold")
        ax.set_title(f"{c['regime']}: {c['dt']:%d/%m/%Y %HZ}", fontsize=11, fontweight="bold")
        ax.legend(loc="upper right", fontsize=8.5)
    axs[0].set_ylabel("Pressão (hPa)", fontweight="bold")
    fig.suptitle(f"Perfis Verticais de θ, θe e θes (até 200 hPa) — {station_title}", fontsize=13, fontweight="bold", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(os.path.join(met_dir, "fig_perfis_theta_triplice.png"), dpi=155, bbox_inches="tight")
    plt.close(fig)

    # 2. fig_3_soundings_profiles_comparison.png (4 colunas: theta_e, N^2, S, r)
    fig, axes = plt.subplots(1, 4, figsize=(18.5, 7.6), dpi=150)
    colors = [COLOR_EST, COLOR_NEU, COLOR_INS]
    for c, col in zip(casos_proc, colors):
        P = c["perfil"]
        sel = P["p"].m >= P_TOPO
        pp = P["p"].m[sel]
        lbl = f"{c['regime']} ({c['dt']:%d/%m %HZ})"
        axes[0].plot(P["thetae"].m[sel], pp, color=col, lw=2.2, label=lbl)
        axes[1].plot(P["N2"][sel] * 1e4, pp, color=col, lw=2.0, label=lbl)
        axes[2].plot(P["S"][sel], pp, color=col, lw=2.0, label=lbl)
        axes[3].plot(P["mixrat"].m[sel], pp, color=col, lw=2.2, label=f"{lbl} (PW={c['diag']['pw_mm']:.1f} mm)")

    titles = ["Potencial Equivalente θe (K)", "Brunt-Väisälä N² (×10⁻⁴ s⁻²)", "Estabilidade Estática S (K/hPa)", "Razão de Mistura r (g/kg)"]
    xlabels = ["θe (K)", "N² (×10⁻⁴ s⁻²)", "S = −(T/θ)∂θ/∂p (K/hPa)", "r (g/kg)"]
    axes[1].axvline(0.0, color="#475569", ls="--", lw=1.1)
    axes[2].axvline(0.0, color="#475569", ls="--", lw=1.1)
    axes[1].set_xlim(-2.5, 8.0)
    axes[2].set_xlim(-0.06, 0.30)

    for i, ax in enumerate(axes):
        ax.set_yscale("log")
        ax.set_ylim(p_max_plot, P_TOPO)
        ax.set_yticks([y for y in yticks if y <= p_max_plot])
        ax.set_yticklabels([str(y) for y in yticks if y <= p_max_plot])
        ax.minorticks_off()
        ax.set_title(titles[i], fontsize=10.8, fontweight="bold")
        ax.set_xlabel(xlabels[i], fontsize=10, fontweight="bold")
        if i == 0:
            ax.set_ylabel("Pressão (hPa)", fontsize=10.5, fontweight="bold")
        ax.grid(True, ls=":", alpha=0.55)
        ax.legend(loc="upper right", fontsize=8.0, framealpha=0.92)

    fig.suptitle(f"Comparação Vertical dos Três Regimes Atmosféricos (até 200 hPa) — {station_title}",
                 fontsize=13, fontweight="bold", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(os.path.join(met_dir, "fig_3_soundings_profiles_comparison.png"), dpi=155, bbox_inches="tight")
    plt.close(fig)

    # 3. fig_cap2_profiles.png (Caso Instável - Cap. 2 de Emanuel)
    c_ins = casos_proc[2]
    P = c_ins["perfil"]
    D = c_ins["diag"]
    sel = P["p"].m >= P_TOPO
    pp = P["p"].m[sel]

    fig, axes = plt.subplots(1, 4, figsize=(18, 7.5), dpi=150)
    axes[0].plot(P["theta"].m[sel], pp, color="#1e3a8a", lw=2.0, label="θ (Potencial)")
    axes[0].plot(P["thetae"].m[sel], pp, color="#16a34a", lw=2.2, label="θe (Equivalente)")
    axes[0].plot(P["thetas"].m[sel], pp, color="#dc2626", ls="--", lw=2.0, label="θes (Saturação)")
    axes[0].set_title("Perfis de θ, θe e θes", fontsize=11, fontweight="bold")
    axes[0].set_xlabel("Temperatura (K)", fontweight="bold")
    axes[0].set_ylabel("Pressão (hPa)", fontweight="bold")
    axes[0].legend(loc="upper right", fontsize=8.5)

    axes[1].plot(P["N2"][sel] * 1e4, pp, color="#7c3aed", lw=2.0, label="N²")
    axes[1].axvline(0.0, color="#64748b", ls="--", lw=1.1)
    axes[1].set_xlim(-2.5, 7.5)
    axes[1].set_title("Freq. Brunt-Väisälä (N²)", fontsize=11, fontweight="bold")
    axes[1].set_xlabel("N² (×10⁻⁴ s⁻²)", fontweight="bold")
    axes[1].legend(loc="upper right", fontsize=8.5)

    axes[2].plot(P["S"][sel], pp, color="#ea580c", lw=2.0, label="S")
    axes[2].axvline(0.0, color="#64748b", ls="--", lw=1.1)
    axes[2].set_xlim(-0.06, 0.30)
    axes[2].set_title("Estabilidade S = −(T/θ)∂θ/∂p", fontsize=11, fontweight="bold")
    axes[2].set_xlabel("S (K/hPa)", fontweight="bold")
    axes[2].legend(loc="upper right", fontsize=8.5)

    axes[3].plot(P["mixrat"].m[sel], pp, color="#0d9488", lw=2.2, label=f"r (g/kg)\nPW = {D['pw_mm']:.1f} mm")
    axes[3].fill_betweenx(pp, 0, P["mixrat"].m[sel], color="#99f6e4", alpha=0.35)
    axes[3].set_title("Razão de Mistura r(p)", fontsize=11, fontweight="bold")
    axes[3].set_xlabel("r (g/kg)", fontweight="bold")
    axes[3].legend(loc="upper right", fontsize=8.5)

    for ax in axes:
        ax.set_yscale("log")
        ax.set_ylim(p_max_plot, P_TOPO)
        ax.set_yticks([y for y in yticks if y <= p_max_plot])
        ax.set_yticklabels([str(y) for y in yticks if y <= p_max_plot])
        ax.minorticks_off()
        ax.grid(True, ls=":", alpha=0.55)

    fig.suptitle(
        f"Perfis Termodinâmicos do Cap. 2 (Emanuel, 1994) — {station_title} ({c_ins['station']}) — {c_ins['dt']:%d/%m/%Y %HZ} (Instável)",
        fontsize=13, fontweight="bold", y=0.98,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(os.path.join(met_dir, "fig_cap2_profiles.png"), dpi=155, bbox_inches="tight")
    plt.close(fig)


def plot_hodograph_sh(casos_list, met_dir, station_title):
    """Plota hodógrafos lado a lado (Instável 05/11 00Z vs Dia do Evento 07/11 12Z)."""
    if isinstance(casos_list, dict):
        casos_list = [casos_list]
    n_p = len(casos_list)
    fig, axes = plt.subplots(1, n_p, figsize=(8.6 * n_p, 8.6), dpi=160)
    if n_p == 1:
        axes = [axes]

    for ax, c_case in zip(axes, casos_list):
        P = c_case["perfil"]
        D = c_case["diag"]
        mask = P["has_w"] & (P["p"].m >= 100.0)
        p_f = P["p"].m[mask]
        u_f = P["u"].m[mask]
        v_f = P["v"].m[mask]
        z_km = P["h"].to("km").m[mask]

        max_spd = max(60.0, math.ceil(np.nanmax(np.hypot(u_f, v_f)) / 10.0) * 10.0)
        for c_rad in range(10, int(max_spd) + 5, 10):
            circle = plt.Circle((0, 0), c_rad, color="#cbd5e1", fill=False, ls="--", lw=0.8)
            ax.add_patch(circle)
            if c_rad in (10, 20, 30, 40, 50):
                ax.text(c_rad * 0.707, c_rad * 0.707, f"{c_rad} m/s", color="#94a3b8", fontsize=8, ha="center")

        ax.axhline(0, color="#94a3b8", lw=0.8)
        ax.axvline(0, color="#94a3b8", lw=0.8)

        for cond, col, lw, lbl in [
            (z_km <= 1.05, "#ef4444", 3.8, "0 – 1 km (Baixos Níveis)"),
            ((z_km >= 0.95) & (z_km <= 3.1), "#10b981", 3.2, "1 – 3 km (Camada de SRH)"),
            ((z_km >= 2.9) & (z_km <= 6.2), "#0284c7", 2.8, "3 – 6 km (Cisalhamento Profundo)"),
            (z_km >= 5.9, "#8b5cf6", 2.2, "> 6 km (Alta Troposfera)"),
        ]:
            if cond.any():
                ax.plot(u_f[cond], v_f[cond], color=col, lw=lw, label=lbl)

        placed = []
        for target_p in [int(round(p_f[0])), 925, 850, 700, 500, 300, 200]:
            idx_p = int(np.argmin(np.abs(p_f - target_p)))
            if abs(p_f[idx_p] - target_p) <= 20:
                px, py = u_f[idx_p], v_f[idx_p]
                if any(math.hypot(px - qx, py - qy) < 4.0 for qx, qy in placed):
                    ax.plot(px, py, "o", color="#0f172a", ms=4.5)
                    continue
                placed.append((px, py))
                ax.plot(px, py, "o", color="#0f172a", ms=5.5)
                if int(round(p_f[idx_p])) in (983, 979):
                    dx_off, dy_off = -7.5, 2.0
                elif int(round(p_f[idx_p])) == 850:
                    dx_off, dy_off = -8.0, 1.5
                else:
                    dx_off = 1.0 if px >= 0 else -7.5
                    dy_off = 1.0 if py >= 0 else -2.5
                ax.text(px + dx_off, py + dy_off, f"{p_f[idx_p]:.0f} hPa", fontsize=8, color="#0f172a", fontweight="semibold")

        lm_u, lm_v = D["bunkers_lm_u_ms"], D["bunkers_lm_v_ms"]
        rm_u, rm_v = D["bunkers_rm_u_ms"], D["bunkers_rm_v_ms"]
        ax.plot(lm_u, lm_v, "D", color="#f59e0b", ms=9.5, mec="#0f172a", zorder=6,
                label=f"Bunkers LM ({lm_u:.1f}, {lm_v:.1f}) m/s [{D['bunkers_lm_spd_kt']:.1f} kt de {D['bunkers_lm_dir_deg']:.0f}°]")
        ax.plot(rm_u, rm_v, "s", color="#dc2626", ms=8.5, mec="#0f172a", zorder=6,
                label=f"Bunkers RM ({rm_u:.1f}, {rm_v:.1f}) m/s [{np.hypot(rm_u, rm_v)*1.943844:.1f} kt]")

        idx_6k = int(np.argmin(np.abs(z_km - 6.0)))
        ax.annotate("", xy=(u_f[idx_6k], v_f[idx_6k]), xytext=(u_f[0], v_f[0]),
                    arrowprops=dict(arrowstyle="->", color="#1e293b", lw=2.0))

        nota_fis = (
            "Forte curvatura anti-horária (advecção quente)\nAmbiente cinemático extremo para supercélulas"
            if D["srh_0_3km_lm_m2s2"] < -150
            else "Vento fraco em baixos níveis (sem JBN)\nHelicidade ciclônica modesta"
        )
        diag_txt = (
            f"Vento {D['p_level_low']:.0f} hPa: {D['wind_low_spd_kt']:.1f} kt ({D['wind_low_spd_ms']:.1f} m/s) de {D['wind_low_dir_deg']:.0f}°\n"
            f"Bulk Shear 0–1 km: {D['bulk_shear_0_1km_ms']:.1f} m/s ({D['bulk_shear_0_1km_kt']:.1f} kt)\n"
            f"Bulk Shear 0–6 km: {D['bulk_shear_0_6km_ms']:.1f} m/s ({D['bulk_shear_0_6km_kt']:.1f} kt)\n"
            f"SRH 0–1 / 0–3 km (LM): {D['srh_0_1km_lm_m2s2']:.1f} / {D['srh_0_3km_lm_m2s2']:.1f} m²/s²\n"
            f"→ {nota_fis}"
        )
        ax.text(0.03, 0.03, diag_txt, transform=ax.transAxes, fontsize=8.6, family="monospace",
                bbox=dict(boxstyle="round,pad=0.45", facecolor="#f8fafc", edgecolor="#94a3b8", alpha=0.95))

        ax.set_xlim(-max_spd, max_spd)
        ax.set_ylim(-max_spd, max_spd)
        ax.set_aspect("equal")
        ax.set_xlabel("Componente Zonal U (m/s)", fontsize=10.5, fontweight="bold")
        ax.set_ylabel("Componente Meridional V (m/s)", fontsize=10.5, fontweight="bold")
        ax.set_title(f"{c_case['dt']:%d/%m/%Y %HZ} — {c_case['regime']} (MUCAPE = {D['mucape_Jkg']:.1f} J/kg)",
                     fontsize=11.2, fontweight="bold", pad=8)
        ax.legend(loc="upper right", fontsize=8.0, framealpha=0.94)

    fig.suptitle(
        f"Hodógrafos do Vento Horizontal & Bunkers LM/RM (Hemisfério Sul) — {station_title} ({casos_list[0]['station']})",
        fontsize=13.2, fontweight="bold", y=0.98,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(os.path.join(met_dir, "fig_kinematics_hodograph.png"), dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_emanuel_matrices_all(casos_proc, met_dir, station_title):
    amp = 8.0
    for c in casos_proc:
        E = c["emanuel_grids"]
        vis = (E["Y"] < E["X"]) & (E["Y"] >= 100)
        if vis.any():
            mval = max(float(np.nanmax(np.abs(E["rev"][vis]))), float(np.nanmax(np.abs(E["pse"][vis]))))
            amp = max(amp, min(18.0, 2.0 * math.ceil(mval / 2.0)))

    def _draw_panel(ax, X, Y, Z_raw):
        Z = np.where(Y <= X, Z_raw, np.nan)
        cf = ax.contourf(X, Y, Z, levels=np.arange(-amp, amp + 0.5, 0.5), cmap="RdBu_r", vmin=-amp, vmax=amp, extend="both")
        cs = ax.contour(X, Y, Z, levels=[v for v in np.arange(-amp, amp + 0.1, 2.0) if v != 0], colors="#334155", linewidths=0.65, alpha=0.75)
        ax.clabel(cs, fmt="%d", fontsize=7.5)
        if np.nanmin(Z) <= 0.0 <= np.nanmax(Z):
            cz = ax.contour(X, Y, Z, levels=[0.0], colors="black", linewidths=2.1)
            ax.clabel(cz, fmt="0 K", fontsize=8.5)
        ax.set_xlim(float(np.max(X)), float(np.min(X)))
        ax.set_ylim(float(np.max(Y)), 100.0)
        ax.grid(alpha=0.35, ls=":")
        return cf

    fig, axs = plt.subplots(2, 3, figsize=(20, 12.5), sharey=True, dpi=150, gridspec_kw=dict(hspace=0.30))
    cf_last = None
    for col_i, c in enumerate(casos_proc):
        E = c["emanuel_grids"]
        em_d = c["diag"]["emanuel"]
        cf_last = _draw_panel(axs[0, col_i], E["X"], E["Y"], E["rev"])
        axs[0, col_i].set_title(
            f"{c['regime']} ({c['dt']:%d/%m %HZ})\nReversível Tρ (CAPE máx: {em_d['max_cape_rev_Jkg']:.1f} J/kg em {em_d['max_cape_rev_p_hPa']:.0f} hPa)",
            fontsize=10.3, fontweight="bold",
        )
        axs[0, col_i].set_xlabel("Pressão de Origem (hPa)")
        if col_i == 0:
            axs[0, col_i].set_ylabel("Pressão Elevada (hPa)", fontweight="bold")

        cf_last = _draw_panel(axs[1, col_i], E["X"], E["Y"], E["pse"])
        axs[1, col_i].set_title(
            f"{c['regime']} ({c['dt']:%d/%m %HZ})\nPseudoadiabático Tv (CAPE máx: {em_d['max_cape_pseudo_Jkg']:.1f} J/kg em {em_d['max_cape_p_hPa']:.0f} hPa)",
            fontsize=10.3, fontweight="bold",
        )
        axs[1, col_i].set_xlabel("Pressão de Origem (hPa)", fontweight="bold")
        if col_i == 0:
            axs[1, col_i].set_ylabel("Pressão Elevada (hPa)", fontweight="bold")

    if cf_last is not None:
        fig.colorbar(
            cf_last, ax=axs, orientation="horizontal", fraction=0.032, pad=0.07,
            label="Anomalia de Temperatura de Densidade / Virtual Parcela − Ambiente ΔT (K) [sem corte artificial de −4 K]",
        )
    fig.suptitle(
        f"Matrizes 2D de Convecção de Kerry Emanuel (1994) — {station_title} ({casos_proc[0]['station']})",
        fontsize=13.5, fontweight="bold", y=0.98,
    )
    plt.savefig(os.path.join(met_dir, "fig_3_soundings_emanuel_matrices.png"), dpi=155, bbox_inches="tight")
    plt.close(fig)

    for c in casos_proc:
        E = c["emanuel_grids"]
        em_d = c["diag"]["emanuel"]
        fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 6.8), sharey=True, dpi=150)
        cf1 = _draw_panel(ax1, E["X"], E["Y"], E["rev"])
        ax1.set_title(f"Ascensão Reversível Tρ (CAPE máx: {em_d['max_cape_rev_Jkg']:.1f} J/kg)", fontweight="bold")
        ax1.set_xlabel("Pressão de Origem (hPa)")
        ax1.set_ylabel("Pressão Elevada (hPa)")
        cf2 = _draw_panel(ax2, E["X"], E["Y"], E["pse"])
        ax2.set_title(f"Ascensão Pseudoadiabática Tv (CAPE máx: {em_d['max_cape_pseudo_Jkg']:.1f} J/kg)", fontweight="bold")
        ax2.set_xlabel("Pressão de Origem (hPa)")
        fig2.colorbar(cf2, ax=[ax1, ax2], orientation="horizontal", fraction=0.048, pad=0.12,
                      label="ΔT Parcela − Ambiente (K)")
        fig2.suptitle(f"Matrizes de Kerry Emanuel (1994) — {c['regime']} ({c['station']} {c['dt']:%d/%m/%Y %HZ})",
                      fontsize=12.5, fontweight="bold")
        plt.savefig(os.path.join(met_dir, f"emanuel_{c['key']}.png"), dpi=150, bbox_inches="tight")
        plt.close(fig2)


def run_parte1_for_case(cfg):
    """
    cfg keys:
      base_dir: Path to project root (e.g. Tarefa_Meso_RioBonito_07nov2025)
      station_id: '83827'
      station_title: 'Foz do Iguaçu — Cataratas (SBFI)'
      evento_titulo: 'Rio Bonito do Iguaçu – PR (07/11/2025)'
      casos: list of 3 dicts:
         [{'regime': 'ESTÁVEL', 'key': '20251106_12Z', 'dt': datetime(2025,11,6,12)}, ...]
    """
    base_dir = Path(cfg["base_dir"])
    met_dir = base_dir / "metpack"
    met_dir.mkdir(parents=True, exist_ok=True)

    sys.path.insert(0, str(met_dir))
    import importlib
    import wyoming as wyo_mod
    import skewt as skewt_mod
    import tcon_emanuel as tcon_mod
    importlib.reload(wyo_mod)

    casos_proc = []
    for c_spec in cfg["casos"]:
        tag = c_spec["key"]
        dt_obj = c_spec["dt"]
        snd_path = met_dir / f"sounding_{tag}.txt"
        ind_path = met_dir / f"indices_{tag}.txt"
        df = parse_wyoming_txt(str(snd_path))
        ind_wyo = parse_wyoming_indices_html(str(ind_path))
        diag, perfil = calc_full_metpy(df)

        em_folder = base_dir / f"emanuel_{dt_obj:%Y%m%d_%H}"
        em_snd = escreve_sounding_emanuel(df, cfg["station_id"], dt_obj, str(em_folder))
        with contextlib.redirect_stdout(io.StringIO()):
            wyo_mod.run_wyoming(em_snd, out_dir=str(em_folder), corte=None)

        # Skew-T e matriz de Emanuel dentro de emanuel_YYYYMMDD_HH
        ok_rh = df["PRES"].notnull() & df["TEMP"].notnull() & df["RELH"].notnull()
        skewt_mod.skewt(
            df.loc[ok_rh, "PRES"].values,
            df.loc[ok_rh, "TEMP"].values,
            np.clip(df.loc[ok_rh, "RELH"].values / 100.0, 0.0, 1.0),
            title=f"{c_spec['regime']}: {cfg['station_id']} {dt_obj:%d/%m/%Y %HZ}",
            savepath=str(em_folder / "skewt.png"),
        )
        tcon_mod.tcon_emanuel(str(em_folder), f"{c_spec['regime']}: {cfg['station_id']} {dt_obj:%d/%m/%Y %HZ}", False)

        # Remove modsound.txt e header.txt extras de emanuel_* se quiser economizar número de arquivos? Mantemos 6 arquivos essenciais:
        for extra_f in ["header.txt", "modsound.txt"]:
            ef = em_folder / extra_f
            if ef.exists():
                ef.unlink()

        em_summary = parse_emanuel_cape_out(str(em_folder / "cape.out"))
        diag["emanuel"] = em_summary
        diag["indices_wyoming"] = ind_wyo

        p_arr = np.loadtxt(str(em_folder / "p.out"))
        po_arr = np.loadtxt(str(em_folder / "porig.out"))
        rev_arr = np.loadtxt(str(em_folder / "tdifrev.out"))
        pse_arr = np.loadtxt(str(em_folder / "tdifpseudo.out"))
        if rev_arr.ndim == 1:
            rev_arr = rev_arr[:, None]
            pse_arr = pse_arr[:, None]
        nr, nc = rev_arr.shape
        X, Y = np.meshgrid(po_arr[:nc], p_arr[:nr])

        casos_proc.append({
            "regime": c_spec["regime"],
            "key": tag,
            "station": cfg["station_id"],
            "dt": dt_obj,
            "df": df,
            "diag": diag,
            "perfil": perfil,
            "emanuel_grids": {"p": p_arr[:nr], "porig": po_arr[:nc], "rev": rev_arr, "pse": pse_arr, "X": X, "Y": Y},
        })
        print(f"Processed {c_spec['regime']} ({tag}): MUCAPE={diag['mucape_Jkg']} J/kg | Emanuel Pse Max={em_summary['max_cape_pseudo_Jkg']} J/kg | Rev Max={em_summary['max_cape_rev_Jkg']} J/kg")

    # Teste de sensibilidade no caso INSTÁVEL: removendo camada de +-15 hPa em torno do nível da parcela mais instável (mu_origin_p_hPa)
    c_ins = casos_proc[2]
    df_ins = c_ins["df"]
    p_mu_orig = c_ins["diag"]["mu_origin_p_hPa"]
    if abs(p_mu_orig - c_ins["diag"]["p_sfc_hPa"]) < 8.0:
        # Se a parcela mais instável é a própria superfície/CLP rasa, remove os primeiros 25 hPa superficiais
        p_cut_bot = c_ins["diag"]["p_sfc_hPa"]
        p_cut_top = c_ins["diag"]["p_sfc_hPa"] - 25.0
    else:
        p_cut_bot = p_mu_orig + 15.0
        p_cut_top = p_mu_orig - 15.0
    df_sens = df_ins[~((df_ins["PRES"] <= p_cut_bot) & (df_ins["PRES"] >= p_cut_top))].reset_index(drop=True)
    diag_sens, _ = calc_full_metpy(df_sens)
    diag_sens["sens_layer_removed_hPa"] = f"{p_cut_bot:.0f}–{p_cut_top:.0f} hPa"

    qc_flags = analyze_lapse_rates_and_qc(df_ins)

    # Grava tarefa_sondagens.py configurada para os 3 casos
    c0, c1, c2 = casos_proc
    tarefa_py = f'''"""
tarefa_sondagens.py - Processamento das 3 radiossondagens ({cfg['evento_titulo']})
Estação WMO {cfg['station_id']} — {cfg['station_title']}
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
    ('ESTÁVEL',  {cfg['station_id']}, ({c0['dt'].year}, {c0['dt'].month}, {c0['dt'].day}, {c0['dt'].hour})),
    ('NEUTRA',   {cfg['station_id']}, ({c1['dt'].year}, {c1['dt'].month}, {c1['dt'].day}, {c1['dt'].hour})),
    ('INSTÁVEL', {cfg['station_id']}, ({c2['dt'].year}, {c2['dt'].month}, {c2['dt'].day}, {c2['dt'].hour})),
]
CORTE_EMANUEL = False

for regime, est, (a, m, d, h) in CASOS:
    rotulo = f'{{regime}}: {{est}} {{d:02d}}/{{m:02d}}/{{a:04d}} {{h:02d}}Z'
    pasta = f'emanuel_{{a:04d}}{{m:02d}}{{d:02d}}_{{h:02d}}'
    os.makedirs(pasta, exist_ok=True)
    data, header, status, fonte = getsounding_wyoming(est, a, m, d, h, pasta_saida=pasta)
    if status != 1:
        continue
    ok = np.all(np.isfinite(data[:, [0, 2, 4]]), axis=1)
    skewt(data[ok, 0], data[ok, 2], data[ok, 4] / 100.0, title=rotulo, savepath=os.path.join(pasta, 'skewt.png'))
    tcon_emanuel(pasta, rotulo, CORTE_EMANUEL)
'''
    (met_dir / "tarefa_sondagens.py").write_text(tarefa_py, encoding="utf-8")

    # Comparativo Wyoming vs MetPy e DCAPE
    comp_dict = {}
    dcape_comp = {}
    nb_json = {}
    for role_key, c in zip(["estavel", "neutra", "instavel"], casos_proc):
        D = c["diag"]
        w = D["indices_wyoming"]
        items = [
            ("PW (Água Precipitável)", "mm", w.get("PWAT", {}).get("value"), D["pw_mm"]),
            ("MUCAPE (Most Unstable CAPE)", "J/kg", w.get("MUCAPE", {}).get("value"), D["mucape_Jkg"]),
            ("MUCIN (Most Unstable CIN)", "J/kg", w.get("MUCIN", {}).get("value"), D["mucin_Jkg"]),
            ("SBCAPE (Surface-Based CAPE)", "J/kg", w.get("CAPE", {}).get("value"), D["sbcape_Jkg"]),
            ("SBCIN (Surface-Based CIN)", "J/kg", w.get("CINS", {}).get("value"), D["sbcin_Jkg"]),
            ("LCL Pressão (LCLP)", "hPa", w.get("LCLP", {}).get("value"), D["lcl_p_hPa"]),
            ("K-Index (KINX)", "°C", w.get("KINX", {}).get("value"), D["k_index_C"]),
            ("Total Totals (TOTL)", "°C", w.get("TOTL", {}).get("value"), D["total_totals_C"]),
            ("Showalter Index (SHOW)", "K", w.get("SHOW", {}).get("value"), D["showalter_K"]),
            ("SWEAT Index (SWET)", "", w.get("SWET", {}).get("value"), D["sweat_index"]),
            ("Lifted Index (LIFT/LFVT)", "K", w.get("LFVT", w.get("LIFT", {})).get("value"), D["lifted_index_K"]),
            ("DCAPE (Downdraft CAPE)", "J/kg", w.get("DCAPE", {}).get("value"), D["dcape_metpy_Jkg"]),
        ]
        rows = []
        for nm, un, vw, vc in items:
            diff = round(vc - vw, 2) if (vw is not None and vc is not None) else None
            rows.append({"indice": nm, "unidade": un, "wyoming": vw, "metpy": vc, "diferenca": diff})
        comp_dict[role_key] = {"key": c["key"], "data": f"{c['dt']:%d/%m/%Y %HZ}", "regime": c["regime"], "linhas": rows}
        dcape_comp[role_key] = {
            "data": f"{c['dt']:%d/%m/%Y %HZ}",
            "regime": c["regime"],
            "wyoming_Jkg": w.get("DCAPE", {}).get("value"),
            "metpy_Jkg": D["dcape_metpy_Jkg"],
            "emanuel_max_Jkg": D["emanuel"]["max_dcape_emanuel_Jkg"],
            "emanuel_max_p_hPa": D["emanuel"]["max_dcape_p_hPa"],
        }
        nb_json[c["key"]] = {
            "regime": c["regime"],
            "station": c["station"],
            "data": f"{c['dt']:%d/%m/%Y %HZ}",
            "diag": D,
        }

    master_json = {
        "meta": {
            "evento_titulo": cfg["evento_titulo"],
            "station_id": cfg["station_id"],
            "station_title": cfg["station_title"],
            "lat": casos_proc[2]["diag"]["indices_wyoming"].get("SLAT", {}).get("value"),
            "lon": casos_proc[2]["diag"]["indices_wyoming"].get("SLON", {}).get("value"),
            "elev_m": casos_proc[2]["diag"]["z_sfc_m"],
        },
        "estavel": {"key": c0["key"], "data": f"{c0['dt']:%d/%m/%Y %HZ}", **c0["diag"]},
        "neutra": {"key": c1["key"], "data": f"{c1['dt']:%d/%m/%Y %HZ}", **c1["diag"]},
        "instavel": {"key": c2["key"], "data": f"{c2['dt']:%d/%m/%Y %HZ}", **c2["diag"]},
        "instavel_sensibilidade": {"key": c2["key"] + "_sens", "data": f"{c2['dt']:%d/%m/%Y %HZ}", **diag_sens},
        "qc_camadas": qc_flags,
        "dcape_comparativo": dcape_comp,
        "comparativo_wyoming_metpy": comp_dict,
    }

    (met_dir / "metricas_notebook.json").write_text(json.dumps(nb_json, indent=2, ensure_ascii=False), encoding="utf-8")
    (met_dir / "metricas.json").write_text(json.dumps(master_json, indent=2, ensure_ascii=False), encoding="utf-8")

    # Figuras científicas
    plot_individual_soundings(casos_proc, str(met_dir), cfg["station_title"])
    plot_tripartite_skewt(casos_proc, str(met_dir), cfg["station_title"])
    plot_profiles_all(casos_proc, str(met_dir), cfg["station_title"])
    plot_hodograph_sh([casos_proc[2], casos_proc[1]], str(met_dir), cfg["station_title"])
    plot_emanuel_matrices_all(casos_proc, str(met_dir), cfg["station_title"])
    print("All Parte 1 figures & JSONs generated successfully!")
    return master_json


if __name__ == "__main__":
    riobonito_cfg = {
        "base_dir": str(Path(__file__).resolve().parent.parent),
        "station_id": "83827",
        "station_title": "Foz do Iguaçu — Cataratas (SBFI)",
        "evento_titulo": "Rio Bonito do Iguaçu – PR (07/11/2025)",
        "casos": [
            {"regime": "ESTÁVEL", "key": "20251106_12Z", "dt": datetime(2025, 11, 6, 12)},
            {"regime": "NEUTRA", "key": "20251107_12Z", "dt": datetime(2025, 11, 7, 12)},
            {"regime": "INSTÁVEL", "key": "20251105_00Z", "dt": datetime(2025, 11, 5, 0)},
        ],
    }
    run_parte1_for_case(riobonito_cfg)
