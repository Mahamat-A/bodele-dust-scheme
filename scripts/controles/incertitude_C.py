"""Check made during the audit of 19/12/2026. robustesse du calage de C (calage_amplitude.csv, 93 passages) : poids des plus gros passages, C sans eux,
C par fenêtre, C par médiane des rapports, bootstrap par jours ; C hors fenêtres de test F1–F3 (garde de l'étape 7)."""
import numpy as np, pandas as pd
from pathlib import Path; B = Path(__file__).resolve().parents[2]
D = pd.read_csv(B / "synthese/calage_amplitude.csv", parse_dates=["t"])
x, y = D.E.values, D["F_mee0.6"].values; m = x > 0
pente = lambda x, y: (x[x > 0] * y[x > 0]).sum() / (x[x > 0] ** 2).sum()
C = pente(x, y); print(f"C toutes {C:.3e} ({m.sum()} passages E > 0 sur {len(D)}) ; Pearson tous {np.corrcoef(x, y)[0, 1]:+.2f}, E>0 {np.corrcoef(x[m], y[m])[0, 1]:+.2f}")
o = np.argsort(-x ** 2); part = np.cumsum(x[o] ** 2) / (x ** 2).sum()
print("part de Σ E² portée par les 3 / 5 / 10 plus gros passages :", [round(part[k - 1], 2) for k in (3, 5, 10)], "; dates :", [f"{D.t[i]:%d/%m/%Y %H}h {D.fenetre[i]}" for i in o[:5]])
for k in (3, 5):
    keep = np.ones(len(x), bool); keep[o[:k]] = False; print(f"C sans les {k} plus gros : {pente(x[keep], y[keep]):.3e} (×{pente(x[keep], y[keep]) / C:.2f})")
print("C par fenêtre :", {w: f"{pente(g.E.values, g['F_mee0.6'].values):.2e} ({int((g.E > 0).sum())})" for w, g in D.groupby("fenetre") if (g.E > 0).sum() > 0})
print(f"médiane des rapports F/E (E > 0) : {np.median(y[m] / x[m]):.3e} (×{np.median(y[m] / x[m]) / C:.2f})")
sans = ~D.fenetre.isin(["F1", "F2", "F3"]); print(f"C sans F1–F3 (fenêtres jugées dans WRF) : {pente(x[sans], y[sans]):.3e} (×{pente(x[sans], y[sans]) / C:.2f})")
rng = np.random.default_rng(0); j = D.t.dt.normalize(); uj = j.unique(); bs = []
for _ in range(2000):
    tir = rng.choice(uj, len(uj)); idx = np.concatenate([np.where(j == d)[0] for d in tir]); bs.append(pente(x[idx], y[idx]))
print(f"bootstrap par jours (2000) : IC 90 % {np.percentile(bs, 5):.2e} – {np.percentile(bs, 95):.2e} (×{np.percentile(bs, 5) / C:.2f} à ×{np.percentile(bs, 95) / C:.2f})")
print(f"passages E = 0 : flux médian {np.median(y[~m]):+.0f} kg/s ; part des passages E = 0 avec flux > 0 : {(y[~m] > 0).mean():.2f}")
