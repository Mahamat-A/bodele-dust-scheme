"""Lance les simulations « bords seuls » F1 puis F2 (accord de l'auteur le 14/12/2026), avec le lanceur éprouvé de enchainer_maison.py
(gardien de mémoire, gardien de blocage). Écrit <run>/fin.txt à la fin de chaque simulation. Journal : runs_bords/journal.log"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import enchainer_maison as em
B = Path(__file__).resolve().parents[1]
em.JOURNAL = B / "runs_bords/journal.log"
for nom in ("2020-21_propre", "2020-21_poussiere"):
    run = B / f"runs_bords/{nom}/wrf"
    em.log(nom, "lancement bords seuls")
    ok = em.lancer(run, nom)
    last = [l for l in (run / "rsl.error.0000").read_text(errors="ignore").splitlines() if l.strip()][-1]
    (run / "fin.txt").write_text(last + "\n")
    em.log(nom, "fin :", last)
    if not ok:
        em.log(nom, "ÉCHEC : la suivante n'est pas lancée"); break
