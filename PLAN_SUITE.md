> Public copy of the author's working log (in French), December 2026. The rules of each test were written here, dated, before the calculation. Passages about private correspondence were removed (four places); on 22 December 2026, the author's quoted words and practical notes (computer, schedule, internal remarks) were removed or replaced by neutral wording (about fifty places). No rule, test date or result was changed up to 16 December 2026. The later entries are replaced by a summary, at the end.

# Plan de suite — WRF-Chem poussière N'Djamena (mis à jour le 04/12/2026)

## État
- Fenêtres 1–5 (ancien réglage chem_opt=401, sans dépôt sec) : référence « avant correction ». Fenêtre 6 arrêtée (configuration fautive).
- Test 1 (fenêtre 5, chem_opt=300 + gas_drydep_opt=1) : batterie → critère 1 réussi ; critères 2–6 échouent ; dépôt = −10 à −16 %, structure inchangée.
- Test 2 (+ dust_veg=1) : en cours (`tests/2022-23_propre_A300_veg`), fin ~05/12 vers 10–11 h, batterie automatique.
- Audit : `AUDIT_CONFIG_2026-12-04.md`. Batterie figée v1 : `scripts/batterie_evaluation.py`.

## Deux problèmes DISTINCTS (ne pas présupposer une origine commune)
1. Distribution spatiale des émissions calculées (Bodélé trop faible, Kanem trop fort).
2. Gradient d'épaisseur optique Bodélé → N'Djamena non reproduit (MODIS ÷3 à ÷14, WRF ≈ ÷0,6–1,4).

## À ne pas perdre : données INDÉPENDANTES de celles qui construisent les émissions
- **NOAA ISD, Faya-Largeau** (`stations=64753099999`, dataset global-hourly, gratuit, sans compte) : vent et direction ~toutes les 3 h, 9 fenêtres sur 10 (fenêtre 2 vide). → représentation du vent, maximum du matin (jet de basse couche Tibesti–Ennedi), vent pendant les épisodes d'émission. N'Djamena = 64700099999 ; 64750099999 = Sarh (PAS Abéché, identifiant d'Abéché à trouver). Les METAR Iowa Mesonet sont trop lacunaires.
- **SEVIRI** (images poussière, toutes les 15 min) : signatures temporelles et spatiales du déclenchement des événements (où et quand naissent les panaches) → test du problème 1 sans passer par l'épaisseur optique.
- À explorer : radiosondages N'Djamena (64700), Aeolus (profils de vent, jusqu'en 2023), CALIPSO (profils de poussière).

## Ordre
1. Lire la fiche du test 2.
2. Écrire la batterie v2 AVANT tout nouveau résultat : critères séparés « émissions » / « transport », METAR/ISD, SEVIRI.
3. Récupérer ISD Faya et SEVIRI ; comparer au vent et aux émissions de WRF.
4. Expérience de séparation : seule Bodélé émet (EROD = 0 ailleurs dans wrfinput).
5. Avertissement « refi » du module optique (chem_opt=300) à comprendre, puis test 3 (aer_ra_feedback=1).
6. Test 4 (carte des sources : Parajuli 2019 / Ginoux 2012) si justifié.
7. AVANT la relance des 10 fenêtres : configuration finale STABLE et batterie figée passée.
8. Relance des 10 fenêtres (chem_opt=300 ≈ 45 min/jour simulé, ≈ 13–17 Go par fenêtre ; vider les rsl.out).

## Garde-fou contre la dérive (04/12/2026)
Objectif inchangé : séparer poussière désertique et part non désertique du PM2.5 à N'Djamena (expériences A et C).
Chaque test ne se justifie que s'il rend la poussière de WRF fiable À N'DJAMENA. On s'arrête d'améliorer le modèle quand la batterie passe, ou quand une limite est comprise et écrite.
Écartés pour l'instant (hors objectif ou trop lourds) : schéma de Shao, portage du code LeGrand 2023, résolution plus fine, 1 km, émissions des feux, nouvelle carte de sources construite par nous.

## Critère 3 (gradient Bodélé → N'Djamena) : 5 explications à distinguer (04/12/2026), sans en présupposer aucune
| # | Explication | Diagnostic qui l'isole | Données |
|---|---|---|---|
| 1 | Émissions excessives entre Bodélé et N'Djamena | émission WRF le long de la coupe (TOT_EDUST) ; expérience « Bodélé seule » ; test 2 (végétation) | sorties WRF |
| 2 | Transport mal représenté | vent et direction WRF vs ISD Faya / N'Djamena ; rétrotrajectoires HYSPLIT depuis N'Djamena | ISD, ERA5 |
| 3 | Mélange vertical, dilution | coupe verticale de la poussière WRF le long du trajet, hauteur de couche limite ; CALIPSO si passages | sorties WRF, CALIPSO |
| 4 | Dépôt sec et sédimentation | bilan de masse le long du trajet (dépôt, chute) | sorties WRF (test 1+) |
| 5 | Différences AOD observée / simulée | vérifier l'OBSERVATION d'abord : AOD Mie après coup vs optique interne de WRF (chem_opt=300) ; échantillonnage MODIS (ciel clair, 9h30/12h30) ; fiabilité Deep Blue sur Bodélé (surface claire) ; décodage GIBS ; recoupement VIIRS / CAMS / SEVIRI | MODIS, VIIRS, CAMS, SEVIRI |
Ordre : 5 et 1 et 4 d'abord (sorties existantes, sans calcul), puis 2, puis 3.

## Étude du gradient Bodélé → N'Djamena (cadre validé le 04/12/2026)
a) Gradient RÉEL d'abord (observations seules) : MODIS (sur disque pour les fenêtres 1–5 ; à compléter 6–10, GIBS sans compte), SEVIRI (direction réelle du panache : passe-t-il sur N'Djamena ou à l'ouest ?), ISD Faya + N'Djamena (vent). Hypothèse à tester : la baisse vue par MODIS vient de la géométrie du panache (vers le SO, lac Tchad/Niger/Nigeria) plutôt que du dépôt.
b) Pourquoi WRF ne le reproduit pas : les 5 explications ci-dessus (5, 1, 4 d'abord).
Limites : axe Bodélé–N'Djamena et 10 fenêtres seulement ; s'arrêter quand on sait quelle explication domine.

## Ce que mesure chaque observation (correction du 04/12/2026 — aucune ne mesure les émissions)
| Source | Mesure | Échantillonnage | Ne permet PAS seule de dire |
|---|---|---|---|
| MODIS Deep Blue | propriétés optiques (AOD) de toute la colonne, tous aérosols | 2 passages de jour, ciel clair | émission, altitude, nature de l'aérosol |
| SEVIRI Dust RGB | signature infrarouge compatible avec de la poussière DENSE | toutes les 15 min, jour et nuit ; dépend du contraste thermique et de l'altitude de la couche | émission (seulement présence dans l'atmosphère) ; voile léger invisible |
| Visibilité (ISD) | transparence de l'air près du sol, tous aérosols + humidité | ponctuel ; Faya sans nuit | colonne, origine des particules |
Règle : ces trois sources disent OÙ et QUAND il y a de l'aérosol (de la poussière), pas POURQUOI. L'attribution (émissions / transport / vertical) ne vient que de leur combinaison AVEC des expériences de modèle (Bodélé seule, végétation) et, pour le vertical, de CALIPSO. Dans la batterie v2, SEVIRI teste la présence de poussière dense dans l'atmosphère, PAS les émissions. Piste plus proche des sources (indirecte) : première apparition des panaches dans la suite horaire SEVIRI (méthode de Schepanski et al. 2007).

## Protocole CALIPSO / EarthCARE (conditionnel : seulement si « Bodélé seule » désigne le transport) — 04/12/2026
- Heures RÉELLES de chaque profil depuis les métadonnées (dérive orbitale de fin de mission), en UTC et en heure locale.
- Garder tout passage utile à l'évolution verticale (ex. Bodélé + Kanem sans N'Djamena ; axe du panache vers l'O-SO).
- WRF : interpolation le long de la trace ; dans le temps entre deux sorties (d02 horaire, d01 3 h) — pas d'« heure exacte » sans relance.
- Extinction WRF calculée à la longueur d'onde du lidar : 532 nm (CALIOP), 355 nm (ATLID, indice de la poussière différent dans l'UV).
- Comparer en EXTINCTION (niveau 2), pas en rétrodiffusion : nos sphères de Mie donnent une rétrodiffusion fausse pour la poussière non sphérique (rapport lidar ~20 sr contre ~45–55 sr observé) ; noter l'hypothèse de rapport lidar de la restitution.
- Mêmes conventions : intégrer WRF seulement sur les couches détectées par le lidar ; tenir compte de l'opacité (rien sous une couche dense) et du seuil de détection (couches faibles moyennées jusqu'à 20–80 km).
- Échelles : moyenner les deux sur des segments communs (≈ 45–90 km), jamais un profil lidar contre une maille.
- Interprétation : une couche trop haute ou trop épaisse ne désigne PAS seulement le mélange vertical (transport horizontal, altitude d'injection, sédimentation/dépôt, granulométrie, restitution lidar).
- Pic de midi : à tester d'abord DANS WRF (profils horaires d02, hauteur de couche limite, flux verticaux) ; une couche en altitude ne prouve pas que la poussière redescend.

## Prédictions du test 2 (dust_veg=1), écrites le 05/12/2026 à 00:03 AVANT d'avoir lu son résultat
Hypothèse : le Kanem et le Sahel végétalisés émettent trop dans WRF, et ce surplus explique une bonne part de l'excès à N'Djamena.
- Confirmée si : critère 2 (contraste Bodélé/Kanem) ≥ ×1,3 ; poussière dense WRF (AOD > 0,8) au Kanem de 17 % à < 5 % du temps ;
  critère 4 (colonne ville) en nette baisse vers ×2 ; critère 3 (baisse Bodélé → N'Djamena) amélioré (> ÷1).
- Réfutée (pour la part N'Djamena) si : le Kanem baisse MAIS la colonne à N'Djamena reste ≥ ×5 MODIS et le gradient reste < ÷1
  → l'excès à N'Djamena vient d'ailleurs (transport, Bodélé, autres sources).
- Intermédiaire : seuls 2 et 4 bougent un peu → « contribution partielle », pas « solution ».

## Résultat du test 2 (lu le 05/12/2026 à 10h30), comparé aux prédictions
- Critère 2 : ×1,08 → ×1,72 (≥ 1,3) : conforme à la prédiction. RÉUSSI.
- Kanem, poussière dense WRF : 17,1 % → 9,5 % du temps : baisse nette mais PAS < 5 % prédit.
- Critère 4 : ×6,5 → ×3,1 : forte baisse, mais pas ≤ 2 : intermédiaire. ÉCHEC.
- Critère 3 : ÷0,61 → ÷1,50 : amélioré (> ÷1) comme prédit, mais loin de ÷5,5. ÉCHEC.
- Non prédits : critère 5 ×1,31 → ×0,77 (RÉUSSI) ; critère 6 r 0,46 → 0,68, après-midi 2,1 → 1,38 (RÉUSSI) ; N'Djamena poussière dense WRF 23,3 % → 4,3 % (SEVIRI ~1 %).
Lecture selon les règles écrites : hypothèse NON réfutée (colonne ville < ×5, gradient > ÷1) ; contribution MAJEURE mais pas suffisante (critères 3 et 4 échouent). Partage toujours non calculé.

## Prédictions de l'expérience « Bodélé seule », écrites le 05/12/2026 à 10:54 AVANT son résultat
Question : la poussière de Bodélé SEULE diminue-t-elle jusqu'à N'Djamena comme MODIS (÷10,9 en fenêtre 5) ?
- Transport correct (problème = autres sources) si : baisse Bodélé → N'Djamena de la poussière de Bodélé ≥ ÷5,5 (moitié de MODIS)
  ET part de Bodélé dans la colonne de N'Djamena du test 2 faible (< 30 %).
- Transport en cause si : même seule, la poussière de Bodélé baisse < ÷3 jusqu'à N'Djamena.
- Entre ÷3 et ÷5,5 : les deux contribuent ; ne pas trancher.
Comparaison MODIS limitée aux ~200 premiers km (au-delà, MODIS voit aussi d'autres sources et la fumée).

## Vérification « résolution » (05/12/2026, test 2, fenêtre 5) — scripts/test_resolution.py, synthese/fig_test_resolution.png
- Domaine 9 km (d02) : 9,9–17,8 N ; 11,9–20,1 E → Bodélé à ~100 km du bord nord ; Tibesti, Ennedi et Faya HORS de d02 (27 km seulement).
- Vent à Faya (WRF 27 km, 54 h communes, jour seulement) : WRF TROP FORT (+1,1 m/s ; matin 9,0 contre 7,7), direction +8°.
  → l'hypothèse « jet lissé donc trop faible à 27 km » n'est PAS soutenue à Faya (Faya ≠ cœur de la dépression).
- Vent à N'Djamena (9 km) : biais +0,4 m/s ; pic du matin une heure trop tôt ; nuit trop venteuse ; pic du soir (18 h) non observé.
- Largeur du panache à 16° E : WRF 27 km ≈ 272 km, WRF 9 km ≈ 250 km (quasi identiques) ; MODIS plus étroit et ~1° plus au nord
  (16,6 N contre 15,4–15,6 N pour WRF) ; fond WRF ≈ 0,2–0,3 contre 0,05–0,15 MODIS.
  → la résolution 27/9 km ne change presque rien ; le panache de WRF est trop large, trop au sud, sur un fond trop élevé.
- Conclusion : résolution affaiblie comme cause principale (non exclue : rien à < 9 km testé, cœur de Bodélé sans mesure).
- ALERTE DONNÉES (point 5) : MODIS décodé NÉGATIF au sud de 11,5 N le long de 16° E (jusqu'à −0,25) → vérifier le décodage
  GIBS / la palette (valeurs négatives ?) avant toute nouvelle conclusion sur le sud du domaine.
- 05/12/2026 : DÉCODAGE MODIS CORRIGÉ (modis_gibs.py) : la classe GIBS [-1, 0) était décodée −0,5 ; elle vaut maintenant 0.
  Effet mesuré sur les 10 fenêtres : 0 % de pixels concernés à Bodélé et au Kanem, ≤ 0,7 % à N'Djamena (moyenne 0,086 → 0,090 au pire),
  jusqu'à 32 % au sud de 11,5 N (fenêtre 5 : −0,10 → +0,06). Les critères de la batterie et le gradient Bodélé → N'Djamena ne changent
  pratiquement pas ; seules les analyses du sud du domaine étaient faussées.

## Résultat « Bodélé seule » (fini le 05/12 à 23h15, lu le 06/12), comparé aux prédictions
- Baisse Bodélé → N'Djamena (AOD, mêmes passages que MODIS) : WRF Bodélé seule ÷26,3 ; MODIS ÷10,9 → ≥ ÷5,5 prédit : OUI.
- Part de Bodélé dans la colonne de N'Djamena : 0,08 / 3,14 ≈ 3 % (colonne en masse 9–14/12 : 1 %) → < 30 % prédit : OUI.
- Verdict selon les règles écrites : transport de la poussière de Bodélé CORRECT ; l'excès à N'Djamena vient d'AUTRES SOURCES.
- Les échecs des critères 2 et 4 sont attendus par construction (aucune autre source) : la batterie n'est pas faite pour une expérience d'attribution.
- Remarque : dans la réalité MODIS ne baisse « que » de ÷10,9 → il existe aussi dans la réalité un fond ou d'autres sources à N'Djamena.
- Disque : 67 Go libres le 06/12 (les tests font ~17 Go chacun) → ménage nécessaire avant la relance.

## RÈGLE D'ARRÊT (validée par l'auteur le 06/12/2026)
- Plus d'expériences d'attribution source par source (« Djourab seule », « nord seul »…) : ce serait de la dérive.
- Test 4 (carte des sources Parajuli 2019), puis test 3 (effet radiatif, après l'avertissement « refi »).
- Après les tests 3 et 4, on FIGE la configuration QUOI QU'IL ARRIVE :
  · si la batterie passe → validation sur une fenêtre de tempête, puis relance des 10 fenêtres ;
  · si les critères 3 et 4 échouent encore → relance avec la MEILLEURE configuration et la limite ÉCRITE
    (« WRF surestime la poussière à N'Djamena d'un facteur X, pour telles raisons ») ; partage donné avec incertitude, ou pas donné.
- Date butoir pour décider de la configuration finale : 9–10 décembre 2026.

## Prédictions du test 4 (carte SSM de Parajuli à la place d'EROD, + dépôt + végétation), écrites le 06/12/2026 à 07:16 AVANT tout résultat
Hypothèse : WRF fait émettre des sols sans réserve de fines (ergs, Djourab, nord) et pas assez Bodélé ; la carte SSM corrige ce défaut.
- Confirmée si : part des émissions de Bodélé en hausse ET celle du Djourab en baisse par rapport au test 2 ; critère 4 (colonne N'Djamena) ≤ ×2 ;
  critère 3 (baisse Bodélé → N'Djamena) ≥ ÷5,5 ; critère 2 toujours réussi.
- Réfutée si : la colonne à N'Djamena reste ≥ ×3 MODIS (pas mieux que le test 2) malgré la nouvelle répartition des émissions.
- Intermédiaire : colonne entre ×2 et ×3 ou baisse entre ÷1,5 et ÷5,5 → amélioration partielle.
- À noter dans tous les cas : la carte change aussi la QUANTITÉ totale émise (pas de réglage d'alpha) → comparer les totaux d'émission et
  ne pas confondre un effet de quantité avec un effet de répartition.

## Vérification AVANT le test 4 (06/12/2026) — le test n'est PAS lancé
- Carte SSM (Parajuli & Zender 2017) : extrait gardé (donnees/parajuli_ssm/, 38 Mo), fichiers mondiaux supprimés. Valeurs moyennes :
  Bodélé 0,40 ; Kanem 0,30 ; Djourab 0,27 ; Ténéré 0,34 ; N'Djamena ±1° 0,11 → contraste Bodélé/Djourab ×1,5 (EROD actuel : ×1,9) :
  la SSM ne favorise PAS davantage Bodélé face au Djourab. 30 % de l'extrait sans valeur (à localiser).
- Pourquoi le Djourab émet 2,8 × plus que Bodélé dans WRF (test 2) : EROD 0,44 contre 0,84 (en faveur de Bodélé), vent et u* égaux,
  humidité du sol 0,020 contre 0,031, U10 au-dessus du seuil 69 % contre 51 % du temps, et surtout ARGILE 0,21 contre 0,08.
  Dans AFWA, l'efficacité du bombardement β = 10^(13,6·argile − 6) plafonnée à 5,25e-4 (module_gocart_dust_afwa.F l. 595) :
  β(Djourab) ≈ 5,3e-4 (plafond) contre β(Bodélé) ≈ 1,3e-5 → ×40. L'argile est le « réservoir de fines » d'AFWA.
- Conclusion : le levier dominant est la CARTE D'ARGILE (entrée clayfrac_5m), pas EROD. Un erg (Djourab) à 21 % d'argile est suspect ;
  Bodélé (diatomite, fines non argileuses) à 8 % aussi. À VÉRIFIER contre une base de sols indépendante (SoilGrids / HWSD) avant tout calcul.

## Vérification de l'argile (06/12/2026) — SoilGrids 2.0, argile 0–5 cm, WCS ISRIC (donnees/soilgrids/clay_0-5cm.tif, 0,025°)
| Zone | argile WRF (clayfrac_5m) | argile SoilGrids (p10–p90) |
|---|---|---|
| Bodélé | 8,2 % | 21,2 % (17,8–27,6) |
| Djourab | 21,1 % | 17,6 % (14,5–20,8) |
| Kanem | 7,9 % | 28,9 % (23,5–33,6) |
| Ténéré (erg) | 12,6 % | 20,4 % |
| N'Djamena ±1° | 23,8 % | 36,4 % |
- Les deux cartes mondiales divergent d'un facteur 2 à 3 dans nos zones clés. SoilGrids donne ~20 % d'argile presque partout au Sahara,
  y compris dans les ergs (Ténéré 20 %) : peu crédible (peu de profils de sol, extrapolation). Aucune des deux n'est une référence fiable ici.
- Avec SoilGrids, β serait au plafond presque partout → le Kanem émettrait ~40 × plus qu'au test 2 : pire, pas mieux.
- Fond du problème : AFWA utilise l'ARGILE comme réservoir de fines (β exponentiel), or les fines de Bodélé sont de la DIATOMITE (limons),
  pas de l'argile. Le motif spatial des émissions AFWA dépend donc d'une entrée très incertaine et mal adaptée à Bodélé.
- CORRECTION de la lecture du 04/12 (« la carte des sources, pas la formule ») : ici c'est bien la FORMULE d'AFWA (dépendance à l'argile)
  qui pilote la répartition. GOCART (dust_opt=1) n'utilise pas l'argile (S = EROD, u10) → piste à vérifier HORS LIGNE avant tout calcul.

## GOCART hors ligne (06/12/2026, météo du test 2, fenêtre 5) — scripts/gocart_hors_ligne.py
| Zone (g/m², 9–22/12) | GOCART | GOCART + masque végétation | AFWA test 2 |
|---|---|---|---|
| Bodélé | 54,5 | 54,5 | 15,2 |
| Djourab | 22,5 | 22,5 | 42,6 |
| Kanem | 23,7 | 19,7 | 4,7 |
| Niger/Nigeria | 7,5 | 5,4 | 0,9 |
| Nord > 20 N | 3,2 | 3,2 | 4,4 |
- Bodélé/Djourab : GOCART ×2,4 (dans le sens des observations) contre AFWA ×0,36. Bodélé/Kanem : ×2,8 contre ×3,2.
- MAIS GOCART fait émettre le Kanem 4 fois plus qu'AFWA, et le Kanem est la source la plus proche de N'Djamena.
- Aucun des deux schémas ne fait tout bien : AFWA se trompe sur Bodélé/Djourab (argile), GOCART sur la quantité au Kanem.
- Rappel 01/12 : GOCART r horaire 0,16 contre 0,47 pour AFWA à N'Djamena (sans dépôt, sans masque).

## CONFIGURATION FIGÉE (décision de l'auteur, 06/12/2026)
= test 2 : ERA5, 27/9 km, MYNN, Noah, AFWA (dust_opt=3), chem_opt=300 SANS émissions humaines (expérience A), gas_drydep_opt=1,
  aer_drydep_opt=1, dust_veg=1, aer_ra_feedback=0, pas de lessivage, pas de rappel. Modèle : scripts/namelist.input.modele_final.
Expérience C : même configuration + DACCIWA2 (emiss_opt=6, io_style_emissions=1, gaschem_onoff=1) : scripts/namelist.input.modele_C_final.
Fin des tests de configuration. La batterie tourne sur chaque fenêtre comme CONSTAT, elle ne déclenche plus de nouveaux tests.
Limites écrites (pas corrigées) :
- AFWA fait dépendre l'émission de l'argile (β exponentiel) ; carte d'argile peu fiable (WRF 8 % à Bodélé et 21 % au Djourab, SoilGrids 21 % et 18 %)
  → Djourab surestimé, Bodélé sous-estimée ; reste ~×3 de poussière au-dessus de N'Djamena (fenêtre 5).
- Pas d'effet radiatif de la poussière (avertissement « refi » du module optique non résolu ; littérature : Tmax −0,2 à −0,6 °C, émissions +8 %).
- Pistes futures, hors projet : GOCART (Bodélé mieux placé mais Kanem 4 × plus), carte SSM de Parajuli (ne change pas le facteur dominant),
  carte d'argile corrigée, effet radiatif, CALIPSO, conditions aux limites CAMS.
Suite : relance des 10 fenêtres (runs_v2/), puis expérience C, puis partage poussière / reste avec incertitude.

## RELANCE v2 LANCÉE le 06/12/2026 vers 08h40 (accord de l'auteur)
scripts/enchainer_v2.py, détaché sous systemd-inhibit ; journal runs_v2/journal.log ; résultats runs_v2/<fenêtre>/wrf/batterie.md.
Ordre : fenêtres 1–4, 5 (= test 2, lien), 6–10, puis C sur 2021-22 propre/poussière et 2023-24 propre/poussière. Durée ≈ 7–8 jours.
Sorties allégées (iofields_A.txt, 27 variables retirées). Essai à blanc fenêtre 1 : tous les contrôles passés.

## Fenêtre 1 v2 (2020-21 propre, 06–19/01/2021) — finie le 06/12 à 21h13, CONSTAT
- Batterie 4/7 : réussis 1 (processus), 2 (sources, WRF ×1,70 / MODIS ×2,52), 5 (sol ×0,80), 7 (vent −0,38 m/s ; T2 +3,1 °C indicatif).
  Échecs : 3 (gradient WRF ÷1,81 / MODIS ÷14), 4 (colonne ×2,65), 6 (r journalier 0,12).
- Même excès de colonne que la fenêtre 5 (×2,65 contre ×3,1) : la limite écrite n'est pas propre à la fenêtre 5.
- Nouveau : deux épisodes WRF (15/01 et 19/01, PM2.5 500–800, AOD jusqu'à 1,2) que MODIS ne voit pas (≈ 0,1) et que CAMS voit à peine ;
  la visibilité METAR baisse bien ces jours-là (4 et 3,5 km) → épisodes réels mais d'intensité très exagérée.
  WRF dépasse la mesure TOTALE 6 jours sur 14 (« reste » négatif) : un partage sur cette fenêtre serait faux. Non calculé.
- Cycle diurne : WRF maximum la nuit et le matin (3–8 h), mesure maximum à 19–20 h (pic de combustion, absent de WRF par construction).

## Carte des émissions, fenêtre 1 v2 (06/12/2026, 22h) — scripts/carte_emissions.py, runs_v2/2020-21_propre/wrf/fig_emissions_2020-21_propre.png
- Total 20,5 Mt en 14 jours. Djourab 5,3 Mt (26 %) contre Bodélé 0,9 Mt (4 %) : le Djourab émet 6 fois plus que Bodélé. Maximum 222 g/m² à 18 N 19 E (Djourab).
  Argile médiane WRF : Djourab 0,23, Bodélé 0,06.
- RIEN n'est émis à ±1° de N'Djamena, et le Kanem ne fait que 4 %. → CORRIGE l'affirmation du 06/12
  (« l'excès vient de sources plus proches de la ville ») : c'était faux.
- MODIS aux mêmes passages : Djourab WRF ×3,8 (0,51 contre 0,14) ; Bodélé ×0,95 ; N'Djamena ×2,8 ; Niger/Nigeria ×2,2 ; Mourdi ×0,85 ; Nord > 20 N ×0,65.
- Conséquence : le critère 2 réussit PAR COMPENSATION. L'épaisseur optique au-dessus de Bodélé est juste, mais elle vient surtout
  du panache du Djourab qui passe au-dessus (vent de nord-est), pas de l'émission de Bodélé.
- Hypothèse non vérifiée : le panache du Djourab, poussé par le vent de nord-est, alimente l'excès au-dessus de N'Djamena
  (à vérifier par des rétrotrajectoires ou un traceur, pas par une nouvelle simulation).
- Réserve : MODIS Deep Blue sur l'erg du Djourab (surface claire) peut sous-estimer ; mais WRF poussière seule ×3,8 au-dessus du total MODIS reste large.

## Bilan de poussière par boîte, fenêtre 1 v2 (06/12/2026) — scripts/flux_boites.py (flux intégrés sur la colonne, d01, toutes les 3 h)
- Niger/Nigeria (12–16 N, 8–13 E) : émission locale 0,19 Mt, entrées 5,4 Mt (est 3,07 = 56 %, nord 2,36 = 44 %), sorties ouest −3,1 et sud −1,3 ;
  dépôt implicite 0,88 Mt (positif : le bilan se ferme). → 96 % de sa poussière est importée.
- Borne inférieure : Bodélé + Kanem n'émettent que 1,75 Mt en tout ; même s'ils partaient TOUS vers l'ouest,
  au moins 1,3 Mt des 3,07 entrés par l'est viennent d'ailleurs (Djourab, Mourdi, nord-est).
- N'Djamena ±1° : émission 0 ; entrées 1,37 Mt (nord 69 %, est 31 %) ; sorties ouest et sud.
- Réserve : MODIS au-dessus du Niger/Nigeria en janvier inclut la fumée des feux de savane ; WRF poussière seule ×2,2 au-dessus du total = surestimation au moins ×2,2.
- Pas de traceur par source : le bilan dit par quel côté la poussière entre, pas de quelle région exacte elle part.

## Fenêtre 2 v2 (2020-21 poussière, 18–31/03/2021) — finie le 07/12 à 10h00, CONSTAT
- Batterie 7/7 : sources ×1,84 / ×1,10 ; gradient WRF ÷2,75 / MODIS ÷3,54 ; colonne ×0,99 ; sol ×0,84 ; r journalier 0,82 ; vent −0,68 m/s ; T2 +0,5 °C.
  Partage « autorisé » : part désertique 84 % (WRF 205 / mesure 244 µg/m³).
- MAIS la moyenne cache deux erreurs de sens opposé (vérifié sur les séries journalières) :
  · avant la tempête (18–23/03) : WRF 9 µg/m³ pour une mesure de 131 (7 %), épaisseur optique WRF 0,06 contre CAMS poussière 0,32 et MODIS 0,3–0,5
    → WRF n'a presque pas de poussière de fond, alors qu'il y en a ;
  · pendant la tempête (24–31/03) : WRF 425 pour une mesure de 344 (×1,23) ; WRF dépasse la mesure TOTALE 6 jours sur 8.
  → les 84 % sont un équilibre entre un excès et un manque : à ne PAS donner tel quel.
- Hypothèse (non vérifiée) pour le fond manquant : pas de poussière aux limites du domaine ni au départ (pas de conditions CAMS), 3 jours de mise en route seulement.
- La batterie, faite de moyennes, ne voit pas les compensations : il faudra un contrôle par période (fond / épisode) avant tout partage.

## Carte des émissions + bilan, fenêtre 2 v2 (07/12/2026) — mêmes scripts
- Total 60 Mt (3 × la fenêtre 1). Djourab 14,4 Mt (24 %) contre Bodélé 1,7 Mt (3 %) : ×8,5. Maximum 603 g/m² à 18 N 20,2 E (Djourab).
  Même structure que la fenêtre 1 : le défaut de répartition des sources ne dépend pas de la saison.
- MODIS aux mêmes passages : Djourab ×4,4 ; Ténéré ×2,3 ; Bodélé ×1,45 ; N'Djamena (boîte ±1°) ×1,27 ; Nord ×1,26 ; Niger/Nigeria ×1,15 ; Kanem ×0,86 ; Mourdi ×0,88.
- N'Djamena : émission 0 ; entrées 5,6 Mt (nord 63 %, est 37 %). Niger/Nigeria : 13,6 Mt entrés (est 49 %, nord 51 %), émission locale 0,27.
- Lecture : la colonne au-dessus de N'Djamena est à peu près juste en saison de poussière, alors que les sources sont mal réparties
  → juste en partie pour de mauvaises raisons (excès du Djourab + manque du fond), à écrire comme tel.

## Hypothèse de l'auteur : la durée des jours simulés (07/12/2026) — scripts/derive_temporelle.py, scripts/charge_domaine.py
- Dérive de la météo face à ERA5 (fenêtres 1, 2, 5) : à l'intérieur du domaine, pas de dérive (erreur du vent ≈ 2 m/s, plate).
  Sur les sources (16–20 N, 16,5–21 E) : l'erreur du vent grandit en saison propre (≈ 2,0 → 3,0–3,3 m/s en fin de fenêtre),
  mais WRF y devient PLUS LENT qu'ERA5 (biais −0,1 → −0,8 m/s) : la dérive ferait émettre moins, pas plus.
- Accumulation : non. Durée de séjour de la poussière dans le domaine 1,2–1,5 jour ; la charge suit l'émission (fenêtre 5 : elle baisse du jour 3 au jour 10).
  Les 3 jours de mise en route valent ≈ 2 durées de séjour : l'équilibre interne est atteint.
- L'excès du Djourab est présent dès le premier jour analysé (fenêtre 1 le 06/01 : ×3 sur Bodélé ; fenêtre 2 le 18/03 : ×6) → structurel, pas lié à la durée.
- Constat nouveau : dans les deux fenêtres, WRF/mesure est faible la 1re semaine (0,36 ; 0,22) et fort la 2e (1,53 ; 1,38).
  Explication vérifiée en partie : l'émission double en 2e semaine (vrais épisodes, visibilité en baisse) ; en 1re semaine il manque le fond
  (aucune poussière n'entre par les bords du domaine ; CAMS en voit). Durée de séjour courte → ce fond ne peut venir que des bords.
- Conclusion : la durée n'explique pas l'excès. Deux limites réelles liées au temps, à écrire : erreur de vent croissante sur les sources en 2e semaine
  (remède connu : rappel vers ERA5 ou relances plus courtes) et absence de poussière aux bords. Pas de nouveau test (configuration figée).

## 07/12/2026 — Arrêt de la relance v2 après la fenêtre 3 (décision de l'auteur)
- Fenêtre 3 (2021-22 propre), calcul partiel sur 13 des 14 jours analysés : poussière WRF 172 µg/m³ contre 102 mesurés au total à l'ambassade (168 %), au-dessus du total **13 jours sur 13**, r journalier 0,86. Le critère 5 échoue quoi qu'il arrive le dernier jour.
- Bilan : fenêtre 1 4/7, fenêtre 2 7/7 par compensation, fenêtre 3 échec, fenêtre 5 5/7. Toutes les fenêtres propres échouent ; l'excès d'émission du Djourab (argile dans AFWA) est présent dès le premier jour de chaque fenêtre.
- Principe : corriger un résultat faux, ne pas le défendre. Continuer les fenêtres 4 à 10 avec cette configuration produirait des chiffres connus comme faux. **Le gel du 06/12 est levé pour la seule cause identifiée (émission du Djourab).** Ce n'est pas une reprise des tests source par source.
- Arrêt : scripts/arret_apres_f3.sh attend « 2021-22_propre terminé » dans runs_v2/journal.log (batterie de F3 comprise), puis arrête enchainer_v2.py (PID 3524797) et ses descendants, par PID.
- Suite : 1) une correction physique motivée de l'émission du Djourab (données d'argile ou schéma d'émission) ; 2) audit des entrées (valeurs) ; 3) batterie sur les fenêtres 1, 2, 3 et 5, en vérifiant aussi les périodes fond / épisode (pas de compensation) ; 4) relance des 10 fenêtres seulement si elles passent.
- **Correction (même jour) : la cause n'est PAS encore identifiée.** Le Djourab est un suspect, pas un coupable démontré. Diagnostic d'abord, sur les sorties existantes, sans nouvelle simulation : (a) rétrotrajectoires WRF depuis N'Djamena les jours d'excès → quelle région source ; (b) excès colonne (MODIS) face à excès au sol → émission/transport, ou mélange vertical/taille ; (c) code AFWA de WRF 4.7.1 et argile du Djourab face à SoilGrids. La correction découlera du diagnostic.
- Arrêt effectif le 07/12 à 22h51 (F3 complète, batterie écrite). F3 : 5/7, échecs 3 (gradient MODIS ÷6,03, WRF ÷1,36) et 5 (sol ×1,64) ; colonne ×1,96 (limite) ; r journalier 0,85 ; T2 +1,25 °C. Excès colonne (~×2) et excès sol (×1,64) du même ordre → premier indice pour une erreur d'émission ou de transport plutôt que de mélange vertical (à confirmer par le diagnostic). runs_v2/2021-22_poussiere : F4 interrompue pendant ungrib (2 Go, incomplète), à refaire.

## 07–08/12/2026 — Diagnostic sur les sorties existantes (F1, F2, F3, F5), sans nouvelle simulation
Scripts : diag_argile.py, diag_colonne_sol.py, retro_trajectoires.py ; sorties dans synthese/ (fig_diag_argile, fig_diag_colonne_sol, fig_retro_trajectoires + .txt).
- **(c) Argile / AFWA.** Code lu (chem/module_gocart_dust_afwa.F) : β = 10^(13,6·argile − 6), plafond 5,25e-4 (argile ≥ 0,20), émission ∝ β. Argile WRF (clayfrac_5m, source non documentée dans l'index, champ en grands blocs uniformes) contre SoilGrids 2.0 (0–5 cm) : Bodélé 0,06 / 0,20 ; Djourab 0,23 / 0,18 ; Kanem 0,07 / 0,29 ; Mourdi 0,20 / 0,17. Rapport β Djourab/Bodélé : ×14 avec WRF, ×0,6 avec SoilGrids. 73–79 % de l'émission du domaine vient des mailles au plafond. → **Erreur d'entrée confirmée** : la répartition des sources est pilotée par une argile incertaine, avec une formule si raide que 0,07 d'argile = ×10 sur β. (SoilGrids est lui-même peu contraint au Sahara : ce n'est pas une vérité, c'est la preuve que l'entrée est incertaine d'un facteur 10 sur β.)
- **(b) Colonne / sol / optique.** Efficacité d'extinction massique de notre AOD : 0,61–0,74 m²/g (plausible pour la poussière) → l'optique n'est pas en cause. Aux passages MODIS : colonne WRF/MODIS ×2,64 (F1), ×1,00 (F2), ×1,96 (F3), ×3,10 (F5) ; sol ×0,84 / 0,93 / 2,31 / 1,27. → **l'excès est d'abord dans la quantité de poussière de la colonne** (saison propre) ; la répartition verticale n'est un facteur aggravant que pour F3 (88 % sous 1 km, centre à 550 m).
- **(a) Origine (rétrotrajectoires WRF 72 h, 100/500/1500 m).** Poussière arrivée chargée au-dessus des mailles au plafond d'argile : 40–50 % (jours d'excès : idem), alors qu'elles font 73–79 % de l'émission du domaine. L'autre moitié vient de mailles à argile faible sur le trajet (Bodélé, Kanem, bande 15–16 N). Djourab : 22 / 23 / 39 / 15 % ; « reste du domaine » 15–35 % ; 29–49 % des trajectoires sortent du domaine en moins de 72 h (par l'est et le nord-est).
- **Conclusion du diagnostic.** (1) Une erreur d'entrée est identifiée : le champ d'argile qui commande β. (2) Elle n'explique qu'une partie de l'excès à N'Djamena : même si les mailles au plafond émettaient 4 fois moins (excès AOD du Djourab), la colonne passerait de ×2–3 à environ ×1,3–2 — ordre de grandeur, pas un calcul. (3) Reste non expliqué : WRF ne fait pas assez baisser la poussière entre les sources et la ville (gradient ÷1,4–1,8 contre ÷6–14 pour MODIS) → à diagnostiquer ensuite : dépôt et sédimentation le long du trajet, et sources proches du trajet (Kanem, bande 15–16 N).

## 08/12/2026 — Diagnostic (d) : dépôt le long du trajet (diag_trajet.py, fig_diag_trajet.png)
- **Code** : la sédimentation GOCART est bien appelée pour chem_opt=300 + dust_opt=3 (dry_dep_driver.F, gocart_settling_driver) ; Stokes avec glissement, rayons 0,73/1,4/2,4/4,5/8 µm → 0,016 / 0,063 / 0,19 / 0,65 / 2,05 cm/s. Pour les grains fins, la chute ne retire que quelques % en 1–2 jours : c'est la physique, pas une erreur. Le dépôt n'est pas le coupable.
- **Coupe Bodélé → N'Djamena (628 km), saison propre** : au-dessus de Bodélé MODIS 0,89–1,27, WRF 0,43–0,46 (**WRF ×0,35–0,5 : Bodélé trop faible**) ; WRF quasi plat (0,25–0,45) tout le long, MODIS chute à 0,1–0,2 au-delà de 150 km ; WRF/MODIS ×2–5 entre 200 et 600 km. Saison de poussière (F2) : WRF suit MODIS à un facteur 1,5 près.
- **Correction de la lecture du 07/12** : « Bodélé ×0,95 » (carte des émissions) était une moyenne de boîte où le panache du Djourab compense ; au point de Bodélé lui-même WRF est 2 à 3 fois trop faible.
- **Bande de sources sur le trajet** (15 mailles, 14,1–16,1 N, 16,2–18,0 E ; 130–380 km de Bodélé) : émission médiane 42 g/m² sur F3, contre 8,4 g/m² pour les mailles émettrices de Bodélé (×5 par m²). Même érodabilité (EROD 0,76 contre 0,84), même végétation (1 %), même occupation du sol (désert) ; la différence est β : argile WRF 0,15 contre 0,06 → β ×17.
- **Conclusion du diagnostic complet (a–d)** : une seule cause commune aux trois défauts de saison propre — Bodélé trop faible, Djourab trop fort, bande du trajet trop forte — : **la répartition des sources par β(argile) d'AFWA**, formule très raide appliquée à un champ d'argile (clayfrac_5m) incertain d'un facteur 3 et plus. L'optique, le mélange vertical et le dépôt ne sont pas en cause au premier ordre. SoilGrids ne suffit pas comme remède (il met Bodélé et la bande toutes deux au plafond) : le remède doit retirer ou réduire la dépendance à l'argile, pas seulement changer de carte d'argile. Choix de la correction à faire ensuite, motivé, avant tout calcul.

## 08/12/2026 — Options de correction (préparées, rien de calculé)
Cible : corriger la RÉPARTITION des sources (Bodélé trop faible ×0,35–0,5 ; Djourab trop fort ; bande 14–16 N 16–18 E ×5 par m² que Bodélé), cause = β(argile) d'AFWA sur un champ d'argile incertain.
1. **AFWA, argile uniforme** (CLAYFRAC constant dans wrfinput/met_em, aucune modification du code). Garde la physique d'AFWA (saltation, seuil, humidité) ; la répartition ne dépend plus que du vent (u*), de l'humidité et d'EROD. Limite : EROD de Ginoux est presque le même à Bodélé (0,84) et sur la bande (0,76) → la bande ne sera freinée que si les vents y sont plus faibles. L'argile intervient aussi dans le seuil (drylimit) : l'effet doit être calculé, pas supposé.
2. **GOCART (dust_opt=1)**. Pas d'argile ; S = EROD, flux ∝ U10²(U10 − u_t). Hors ligne (06/12, F5) : Bodélé 54 g/m² contre 15 pour AFWA (dans le sens de MODIS), Bodélé/Djourab ×2,4 ; mais Kanem 24 contre 5 → risque d'aggraver N'Djamena. Deb et al. 2026 (WRF-Chem 4.7.1) le trouvent le meilleur sur la ceinture de poussière.
3. **SoilGrids comme argile** : écarté par le diagnostic (Bodélé et la bande toutes deux au plafond de β → même β, la bande reste aussi forte).
4. **Carte d'érodabilité observée** (fréquence d'activation des sources vue par SEVIRI) : la plus physique pour la répartition, mais SEVIRI ne serait plus une donnée indépendante pour l'évaluation → à garder en dernier recours.
5. **Écartés** : facteur global dust_alpha (ne change pas la répartition), facteurs ou masques par région (ad hoc ; Flaounas 2017), UoC/Shao (plus de données de sol incertaines, pas de raison de mieux répartir).
**Procédure proposée** : (a) calcul HORS LIGNE des options 1 et 2 sur F1, F2, F3, F5 avec la météo existante ; (b) critères fixés AVANT de regarder : par m², Bodélé ≥ Djourab ET Bodélé ≥ 2 × la bande ; (c) une seule option retenue → un seul calcul WRF sur une fenêtre propre, avec la constante globale calée UNE fois sur l'AOD MODIS au-dessus de Bodélé (la source, pas N'Djamena, pour ne pas caler sur la cible) ; (d) batterie complète + contrôle fond/épisode sur F1, F2, F3, F5 ; (e) seulement ensuite, relance des 10 fenêtres.

## 08/12/2026 — Comparaison hors ligne des options (comparer_schemas_hors_ligne.py, fig_comparer_schemas.png)
- **Validation** : AFWA recalculé hors ligne avec l'argile WRF reproduit TOT_EDUST de WRF (corrélation spatiale 1,00 ; Bodélé/Djourab 0,30 contre 0,30 en F1, 0,21/0,21 en F2…). Le calcul hors ligne est fiable pour les rapports entre régions.
- **Rapports par m² (F1 / F2 / F3 / F5)** :
  - AFWA actuel : Bodélé/Djourab 0,30 / 0,21 / 0,20 / 0,34 ; Bodélé/bande 1,13 / 1,07 / 0,93 / 1,34.
  - AFWA argile uniforme 0,20 : Bod/Djou 2,71 / 1,95 / 2,15 / 2,92 ; Bod/bande 1,46 / 1,56 / 1,33 / 1,63.
  - AFWA argile uniforme 0,10 : Bod/Djou 3,27 / 2,41 / 2,62 / 3,52 ; Bod/bande 1,55 / 1,65 / 1,40 / 1,71.
  - GOCART : Bod/Djou 2,36 / 2,25 / 1,95 / 2,43 ; Bod/bande 1,35 / 1,44 / 1,24 / 1,55.
- **Critères fixés d'avance** : critère 1 (Bodélé ≥ Djourab) réussi par les deux options sur les 4 fenêtres ; **critère 2 (Bodélé ≥ 2 × bande) échoue pour toutes les options sur toutes les fenêtres** (1,24 à 1,71). Aucune option ne passe. On ne change pas le critère après coup.
- **Ce que montrent les cartes** : sans l'argile, l'émission devient une large traînée SO–NE Bodélé–Djourab–Kanem dessinée par l'érodabilité EROD (Ginoux) et le vent ; en F1 et F5 elle s'étend vers l'ouest à 14–16 N (11–16 E), plus près de N'Djamena. Le facteur qui distingue encore mal Bodélé de la bande est donc **EROD**, commun aux deux schémas (0,84 contre 0,76).

## 08/12/2026 (nuit) — Relectures extérieures et vérifications
Relecture ChatGPT (sur le bilan seul, sans accès aux fichiers) et relecture indépendante (agent avec accès en lecture aux fichiers et au code). Ne sont retenus que les points VÉRIFIÉS ici.
- **β : l'article et le code divergent (vérifié).** LeGrand et al. 2019 (GMD 12, 131) écrit β = 10^(0,134·cs − 6), cs en fraction, et conclut que « l'impact du sol est faible » (β de 1,00e-6 à 1,08e-6 pour 0–20 % d'argile). Le code, de la 3.8.1 à la 4.7.1 (GitHub), applique 10^(13,6·argile − 6) plafonné à 5,25e-4 → facteur ~500. Argile : FAO-SMW (Reynolds et al. 2000), couche 0–30 cm, grille 5′ (d'où les grands blocs). Hors ligne, « β de l'article » : Bodélé/Djourab ×5,0–6,5, Bodélé/bande ×1,44–1,77.
- **SEVIRI contre EROD (vérifié, diag_erod.py)** : fréquence de poussière dense, saison propre (F1/F3/F5) : Bodélé 9,8/4,8/5,8 %, bande 0,7/0,7/0,1 %, Djourab 1,0/0,8/0,7 % → Bodélé/bande ×15/×7/×40 observé, contre ×1,1–1,8 pour tous les schémas (EROD seule ×1,16). En F2 (tempête), la bande est aussi chargée que Bodélé (transport). → EROD (Ginoux, topographique) ne distingue pas les vraies sources. Limite : faux signaux de surface (tache 21 N, Tibesti).
- **Critère 8 (anti-compensation, critere_periodes.py, ajouté le 08/12 sans nouveau seuil)** : ÉCHEC sur F1, F2, F3, F5. F2 : fond WRF 32 contre 135 mesurés (×0,23), épisodes ×1,10.
- **Humidité du sol initiale (vérifié)** : des couches de SMOIS ≤ 0 dans wrfinput (min −0,0058) ; sans pluie, Noah les rend humides (> 0,15) en 3 jours → 1 à 12 % du désert (F3 d02 : 481/4131 mailles, dont 442 initialement ≤ 0) n'émet plus. Erreur d'ENTRÉE, contraire à notre règle « vérifier les valeurs ». Retire de l'émission (n'explique pas l'excès) mais fausse la carte des sources.
- **PM2.5 poussière WRF (vérifié pour la définition)** : extraire_serie.py utilise DUST_1 + 0,286·DUST_2 ; WRF utilise 0,380 (module_gocart_aerosols.F l. 97) ; les deux coupent à 2,5 µm GÉOMÉTRIQUE (classes en rayon 0,1–1 / 1–1,8 µm, masse volumique 2,5–2,65). Le BAM coupe à 2,5 µm AÉRODYNAMIQUE ≈ 1,5–1,75 µm géométrique → notre PM2.5 poussière WRF est SURESTIMÉ (ampleur à calculer : selon la relecture ×0,3 à 0,8). Touche le critère 5, le critère 8 et le partage lui-même.
- **MODIS au-dessus de N'Djamena en saison propre (vérifié)** : r(MODIS, BAM) aux passages −0,10 / −0,06 / +0,07 (F1/F3/F5), +0,83 en F2 ; AOD moyenne 0,09–0,19, proche de l'incertitude de Deep Blue → chiffres des critères 3 et 4 incertains (~50 %) en saison propre ; ne pas caler sur le pixel de Bodélé (surface la plus douteuse pour Deep Blue).
- **Biais de sélection des fenêtres (vérifié)** : choisir_fenetres_coeur.py prend le minimum (propre) et le maximum (poussière) de la fréquence METAR de poussière → retour vers la moyenne : un modèle paraîtra trop haut en « propre » et trop bas en « poussière ». À écrire ; ne pas généraliser l'excès à toute la saison.
- **À vérifier** : vent à Faya (WRF +1,1 m/s en F5 ; F1 et F3 non comparés) — le vent peut contribuer à l'excès du Djourab ; les comparaisons hors ligne ne séparent pas vent et argile.
- **Bords du domaine** : les deux relectures les mettent en priorité (fond manquant, F2 avant la tempête). Chiffrage CAMS à faire.

## 08/12/2026 — PM2.5 poussière recalculé à coupure AÉRODYNAMIQUE (pm25_aerodynamique.py, fig_pm25_aerodynamique.png)
- Coupure BAM 2,5 µm aérodynamique ≈ 1,58–1,87 µm géométrique (ρ 2,5, facteur de forme 1,0–1,4) → à l'intérieur de la classe 1 ; la classe 2 ne compte plus. Part de la classe 1 gardée : 0,57 (Kok 2011, χ 1) / 0,72 (Kok, χ 1,2) / 0,97 (uniforme en ln D, χ 1,4). Nouveau PM2.5 ≈ 0,46–0,78 × l'ancien (DUST_2 faisait ~20 % de l'ancien).
- Critère 5 (bas / central / haut) : F1 ×0,37/0,46/0,62 ; F2 ×0,38/0,48/0,65 ; F3 ×0,75/0,94/1,27 ; F5 ×0,35/0,44/0,59 (ancien : 0,80 ; 0,84 ; 1,64 ; 0,77).
- → **L'« excès au sol » était en grande partie un artefact de définition** (sauf F3 en hypothèse haute). Restent vrais : excès de colonne face à MODIS en saison propre (mais MODIS peu fiable à N'Djamena dans cette saison), mauvaise répartition des sources (β, EROD, humidité du sol), fond absent (F2 avant tempête : WRF 11–18 % de la mesure), r journalier F1 0,12.
- La seule incertitude sur la répartition des tailles dans la classe 1 donne déjà une fourchette de ×1,7 sur la part désertique (ex. F5 : 35 à 59 %). Une fourchette, pas un chiffre précis, est le résultat honnête attendu.
- Prudence : un accord au sol n'est PAS une validation tant que les sources sont mal placées et le fond absent (risque de compensation : trop de bande/Djourab + pas de fond).

## 08/12/2026 — Humidité du sol corrigée (corriger_smois.py) et vérifiée
- Seules les mailles avec une couche ≤ 0 sautent (100 %), aucune autre (0 % parmi 3 000+ mailles très sèches mais positives). Correction : couche ≤ 0 → plus petite valeur positive de la même maille (0,0002–0,008) ; SH2O idem ; rien d'autre modifié.
- Intégrée dans enchainer_v2.py (expériences A et C) avant le contrôle ; contrôle des entrées rendu strict sur TOUTES les couches (la couche 1 seule masquait le défaut).
- Essai WRF 6 h (copie de F3, tests/essai_smois) : mailles noyées 129 → 0 (d01), 540 → 0 (d02) ; l'émission reprend sur ces mailles.

## 08/12/2026 — Part désertique estimée par les OBSERVATIONS seules (part_desertique_observee.py, fig_part_desertique_observee.png)
- BAM + METAR/ISD 2020–2025, nov.–mars, 649 jours valides. Règles fixées avant : jour de poussière = code ww de poussière ou visibilité ≤ 5 km ; jour clair = aucun code de poussière/brume et visibilité ≥ 10 km toute la journée ; niveau local = médiane des jours clairs à ±15 j ; poussière = excédent les jours de poussière. BORNE BASSE.
- Constats sur les données : la station code la poussière en 06 (24 % des observations), presque jamais la brume 05 ; visibilité souvent plafonnée à 8–10 km → 29 jours clairs seulement (niveau local surtout pris sur la médiane mensuelle). Sensibilité ajoutée APRÈS coup (clair = visibilité ≥ 8 km, 73 jours) : résultats quasi identiques.
- Part désertique ≥ 39–40 % sur toute la saison sèche ; par mois : nov 7 %, déc 29 %, janv 46 %, fév 53 %, mars 42 % ; par saison 27–47 %.
- Fenêtres (observé ≥ / WRF PM2.5 aérodynamique bas–central–haut) : F1 ≥ 30 % / 37–46–62 ; F2 ≥ 55 % / 38–48–65 ; F3 ≥ 25–28 % / 75–94–127 ; F5 ≥ 19–23 % / 35–44–59.
- Contrôle de l'hypothèse « niveau local inchangé les jours de poussière » : pic du soir (19–21 h − 14–16 h) 94 µg/m³ les jours clairs, 93 les jours de poussière → hypothèse soutenue.
- Référence extérieure : Bamako janv. 2009, poussière crustale 24 % du PM2.5 (Doumbia et al. 2023, filtres + PMF, site de trafic).
- Lecture : une borne basse ne peut pas montrer que WRF est trop haut ; elle montre que F2 (WRF central 48 % < 55 %) manque de poussière (fond absent). Il manque une BORNE HAUTE observée.

## 08/12/2026 — BORNE HAUTE observée (borne_haute_observee.py, fig_fourchette_observee.png)
- Principe (règles fixées avant) : la variation diurne des jours clairs au-dessus du niveau bas du jour (10e centile horaire ; variante minimum) est au moins locale → plancher local mensuel (médiane, 38–59 µg/m³ selon le mois et la variante) ; tout le reste du PM2.5 de chaque jour est compté comme poussière (hypothèse la plus défavorable au local). Borne large mais sûre.
- Saison sèche : part désertique ≤ 62–67 % (4 variantes). Avec la borne basse : **39–67 % sur la saison sèche** (observations seules).
- Fourchettes par fenêtre (observé / WRF aérodynamique bas–haut) : F1 30–55 % / 37–62 (dans) ; F2 55–80 % / 38–65 (WRF central 48 sous la borne basse : manque le fond) ; **F3 25–54 % / 75–127 → WRF AU-DESSUS, quelle que soit la variante (borne haute 46–54 %)** ; F5 19–57 % / 35–59 (dans).
- Conséquence : on dispose d'un JUGE INDÉPENDANT de WRF pour la quantité cherchée elle-même. Critère proposé pour la suite (à valider par l'auteur avant tout nouveau calcul) : la part désertique WRF (fourchette aérodynamique) doit recouper la fourchette observée de chaque fenêtre.

## 08/12/2026 — CRITÈRE 9 ADOPTÉ par l'auteur (critere_fourchette.py), avant toute simulation corrigée
- Règle : la fourchette WRF de la part désertique (PM2.5 aérodynamique, f = 0,57 / 0,72 / 0,97 × DUST_1) doit recouper la fourchette OBSERVÉE de la fenêtre (borne basse part_desertique_observee.py, borne haute borne_haute_observee.py, variante principale). Le partage n'est autorisé que si les critères 1 à 9 passent (batterie v1 inchangée + critères 8 et 9).
- Configuration actuelle : F1 RÉUSSI (30–55 % / WRF 37–62, central dedans) ; F2 RÉUSSI par un bord seulement (55–80 % / 38–65, central 48 en dessous) ; **F3 ÉCHEC (25–54 % / 75–127, au-dessus)** ; F5 RÉUSSI (19–57 % / 35–59, central dedans).
- Branché dans enchainer_v2.py après la batterie (critere8.md et critere9.md écrits pour chaque fenêtre).

## 08/12/2026 — Vent à Faya, bords CAMS, essai de la forme de β écrite dans l'article
- **Vent à Faya** (vent_faya.py, fig_vent_faya.png) : WRF d01 trop fort de +2,65 (F1), +1,28 (F3), +1,10 m/s (F5) ; r 0,79 / 0,85 / 0,41 ; WRF ne reproduit pas les journées calmes (3–5 m/s mesurés, 6–10 dans WRF). Effet indicatif sur l'émission ×1,2 à ×3,6. Limites : 21–54 heures communes (station de jour seulement), point de station contre maille de 27 km (oasis).
- **Bords (CAMS EAC4, diag_bords_cams.py, fig_bords_cams.png)** : poussière entrante manquante ≈ 1,1–1,3 Mt sur 14 jours en saison propre (≈ 5 % de l'émission WRF), 6,9 Mt en F2 (11 %). Terme secondaire. AOD poussière à N'Djamena : CAMS 0,08 / 0,15 / 0,08 (F1/F3/F5) contre WRF 0,26 / 0,43 / 0,31 → excès de colonne ×2–3 confirmé par une 2e source (CAMS), cohérente avec MODIS.
- **WRF-Chem β de l'article** : copie ~/WRF/WRF-Chem-beta (LISEZMOI_BETA.txt), une ligne changée (l. 595), compilée (4 objets refaits), original intact. Essai 6 h (tests/essai_beta, entrées F3 corrigées) : tourne, pas de NaN ; émission ÷226 (d01) : Djourab ÷426, Bodélé ÷48, bande ÷37, Kanem ÷38 ; Bodélé = Djourab par m² sur ces 6 h. → recalage de dust_alpha nécessaire (≈ ×50 à ×230 selon la cible) : DÉCISION DE L'AUTEUR (cible indépendante du critère 9).

## 08/12/2026 — Décisions déléguées par l'auteur et RÈGLES ÉCRITES AVANT LES RÉSULTATS
**A. Carte des sources depuis SEVIRI (option retenue).** Données : SEVIRI Dust RGB 09/12/15 UTC, déc.–mars 2020-21 à 2024-25, TOUS les jours des 10 fenêtres exclus (mise en route comprise).
Règle : F = part des images sans nuage où le pixel est classé « poussière dense » (classement de seviri_frequence.py) ; pixels au-dessus de 800 m (relief WRF : Tibesti, Ennedi, faux signaux de surface) → F = 0 ; lissage gaussien σ = 0,25° ; moyenne sur chaque maille WRF ; poids w = F / F95 borné à [0,05 ; 1] (F95 = 95e centile de F sur les mailles où EROD > 0 ; plancher 0,05 pour ne pas éteindre les sources faibles que SEVIRI ne voit pas) ; EROD_nouveau = EROD × w pour les 3 classes, appliqué dans wrfinput d01 et d02 après real.exe.
Contrôle hors ligne (critères déjà fixés) : par m², Bodélé ≥ Djourab ET Bodélé ≥ 2 × la bande. Remarque : la carte venant de SEVIRI, ce contrôle est en partie attendu par construction ; le vrai juge reste le critère 9 (fourchette observée), avec CAMS et MODIS. Si le contrôle échoue : rien n'est lancé.
**B. Recalage (dust_alpha).** La poussière est un traceur passif linéaire dans notre configuration (aer_ra_feedback = 0, conditions initiales et aux bords nulles) → les sorties sont proportionnelles à dust_alpha. Règle : α_essai = émission totale du domaine de l'ancienne F2 / émission hors ligne de la nouvelle configuration sur F2 ; calcul F2 d'abord ; puis c = AOD MODIS / AOD poussière WRF moyennées sur 13–20 N, 10–24 E hors N'Djamena ±1,5° (mêmes passages, pixels ≥ 3 passages) ; α_final = α_essai × c, utilisé pour F1, F3, F5 ; F2 mise à l'échelle par c dans l'analyse (exact par linéarité). CAMS (AOD poussière, même région) donné en contrôle, pas utilisé pour caler. N'Djamena et le critère 9 ne servent JAMAIS au recalage.
**C. Vent trop fort à Faya, bords** : pas de correction (limites écrites ; le recalage absorbe le biais moyen, pas la distribution ; bords ≈ 5–11 % de la masse).

## 08/12/2026 (nuit) — La carte SEVIRI selon la règle écrite ÉCHOUE (rien n'est lancé)
- 1 311 images (437 jours hors fenêtres, 09/12/15 UTC). F95 = 1,33 % → la règle w = F/F95 borné à 1 SATURE : poids médian Bodélé 1,00, bande 1,00, Kanem 1,00, Djourab 0,05. La bande pèserait autant que Bodélé : contraire au but.
- Cause : SEVIRI voit la PRÉSENCE de poussière, transportée comprise. Hors fenêtres (jours d'épisodes inclus), fréquences Bodélé 5,3 %, bande 3,1 %, Kanem 2,3 %, Djourab 0,16 %.
- Signature du transport par heure : 09 UTC Bodélé 6,6 / bande 1,5 / Kanem 0,7 % (×4,3 ; ×9,3) ; 12 UTC 7,1 / 4,7 / 2,7 ; 15 UTC 2,3 / 3,1 / 3,4 → le panache avance vers le SO dans la journée.
- Toute nouvelle règle (ex. 09 UTC seul) serait décidée APRÈS avoir vu le résultat : consultation d'une IA (accord de l'auteur) avant de décider ; ce changement sera écrit tel quel.
- Nuance sur l'affirmation antérieure « bande presque inactive » : vraie pendant les fenêtres propres (Bodélé/bande ×7–40), mais sur l'ensemble des jours la bande voit souvent de la poussière dense TRANSPORTÉE.

## 08/12/2026 (nuit) — RÈGLE B (amendement daté, écrit AVANT son calcul) après consultation d'une IA
Contexte : la règle A, fixée d'avance, a saturé (F95 = 1,33 %) et échoué à son propre contrôle → non appliquée.
La règle B est décidée APRÈS avoir vu les fréquences par heure, mais AVANT toute simulation et sans regarder N'Djamena, MODIS ni le critère 9.
Justification physique (indiquée par l'IA consultée, références à vérifier : Washington & Todd 2005 ; Todd et al. 2008 ; Schepanski et al. 2009 — activations surtout 06–09 UTC) : l'émission de Bodélé suit la rupture matinale du jet de basse couche ; à 09 UTC, la poussière dense proche des sources est surtout fraîche.
Règle B : mêmes jours (hors fenêtres), même classement, masque de relief 800 m, lissage σ = 0,25°, moyenne par maille ; images de 09 UTC SEULEMENT ;
w = F09 / médiane de F09 sur les mailles de Bodélé, borné à [0,05 ; 1] ; EROD_nouveau = EROD × w.
Tests fixés d'avance (sinon rien n'est lancé) :
  (1) stabilité : cartes refaites sur 2020-21/2021-22 et sur 2022-23/2023-24/2024-25 → le poids médian de la bande et du Kanem varie de moins d'un facteur 2 entre les deux ;
  (2) vent : jours où le vent moyen à Faya (ISD, 06–09 UTC) < 4 m/s → F09 moyen à Bodélé < 1/3 de sa moyenne de tous les jours (écarte un faux signal de surface).
Si les deux passent : contrôle hors ligne (le critère « Bodélé ≥ 2 × bande » est rempli PAR CONSTRUCTION et ne prouve plus rien), α_essai, puis chaîne v3 (F2, recalage, F1, F3, F5, F2 finale). Les juges restent le critère 9, CAMS et MODIS régional.
Limites à écrire : ~7 détections à 09 UTC sur la bande → poids à un facteur 2 près ; la poussière résiduelle de la veille tend à SURESTIMER la bande (sens prudent).

## 08/12/2026 03h — Règle B : tests passés, CHAÎNE v3 LANCÉE (décision déléguée par l'auteur)
- Carte B (09 UTC, 437 images) : poids médians Bodélé 1,00 ; bande 0,35 ; Kanem 0,13 ; Djourab 0,05 ; Mourdi 0,05 ; Ténéré 0,05.
- Test 1 stabilité : bande 0,38 / 0,24 ; Kanem 0,15 / 0,12 (< ×2) → RÉUSSI. Test 2 vent : 70 jours < 4 m/s à Faya → F09 Bodélé = 0,03 × la moyenne (jours ≥ 8 m/s : ×2,17) → RÉUSSI.
- Contrôle hors ligne v3 (β article + EROD SEVIRI) : Bodélé/bande ×2,37 / 2,37 / 2,00 / 2,57 (F1/F2/F3/F5, par construction en partie) ; Bodélé/Kanem ×6,3–7,7 ; Bodélé/Djourab ×66–85 (risque : Djourab peut-être trop éteint). α_essai = 368,7.
- Chaîne v3 lancée le 08/12 à 02h48 (scripts/enchainer_v3.py, runs_v3/journal.log) : F2 (α_essai) → recalage MODIS régional → F1, F3, F5 (α_final) → F2 refaite (α_final). F2 : contrôles des entrées et des processus passés, calcul complet en cours (≈ 12 h 30 par fenêtre ; fin de la chaîne ≈ 10/12 au soir).

## 08/12/2026 11h45 — incident : wrf.exe figé 8 h (F2 v3)
- Constat : F2 bloqué depuis 03h45, à 24 h simulées sur 408. Le journal rank 0 s'arrête à la ligne 3171, exactement là où v2 écrivait le restart d02 (5 s). wrfrst_d02 = 48 octets (en-tête seul). Les 6 wrf.exe étaient à 100 % CPU, sans aucun appel système (attente MPI à vide).
- Valeurs saines dans la dernière sortie d02 (2021-03-15 23h) : aucun NaN, T2 292–306 K, DUST_1 max 243 µg/kg. Le calcul n'était pas malade : seule l'écriture du restart a bloqué.
- Cause exacte non identifiée : impossible d'attacher gdb (ptrace_scope = 1). Les namelists v2 et v3 ne diffèrent que par dust_alpha.
- La surveillance automatique attendait seulement « recalage » ou « ARRÊT » ; elle ne détectait pas un calcul figé.
- Correction (enchainer_v3.py ; copie avant modification : .avant_gardien) :
  - restart_interval = 1000000. Les restarts ne servent jamais et sont effacés à la fin.
  - Gardien de blocage : si rsl.error.0000 ne bouge plus pendant 30 min, la chaîne tue mpirun et wrf.exe par PID, puis écrit « ARRÊT : wrf.exe figé ».
- Le run figé est gardé dans runs_v3/2020-21_poussiere/wrf/blocage_20261208/.
- Chaîne relancée à 11h50. Perte : environ 9 h. Fin prévue vers le 11/12 matin au lieu du 10/12 soir.

## 08/12/2026 midi — décisions A et B validées par l'auteur
- A : carte des sources SEVIRI, règle B (images de 9 h).
- B : recalage de dust_alpha sur l'AOD MODIS régionale de F2, N'Djamena exclue, CAMS en contrôle.
- La chaîne v3 continue telle quelle.

## 08/12/2026 14h45 — calcul F2 interrompu (22 %)
- Arrêt de l'ordinateur pendant le calcul ; WRF écrivait encore ses sorties.
- Sans fichiers de reprise, F2 repart de zéro (3 h perdues).
- Relance à 14h52.
- 15h05 : essai 6 h réussi, valeurs identiques ; calcul complet de F2 reparti.

## 09/12/2026 00h30 — tendance provisoire de F2 v3 (9 jours sur 14, α d'essai, avant recalage)
- Script : tendance_f2.py ; figure : synthese/fig_tendance_f2_v3_provisoire.png.
- Comparaison jour par jour à la fourchette observée (désertique bas–haut, en µg/m³) :
  - jours de brume 18, 20 et 22/03 : WRF 4–27 pour 25–139 observé → trop bas ;
  - 24/03 : 119 pour 332–358 → épisode en retard d'environ une demi-journée ;
  - 25/03 : 415 pour 208–280 ; 26/03 : 580 pour 166–200 → épisodes ×1,5 à ×3 trop forts, avec des pics de nuit à 1 300 µg/m³.
- Moyenne : 129 µg/m³ contre 96–152 observé. Elle tombe dans la fourchette, mais **par compensation** : le critère 8 devrait la rejeter.
- Par rapport à la v2 : épisodes amplifiés (poids de Bodélé), fond identique. Corrélation journalière 0,71 → 0,54.
- Décision : ne rien changer avant la fin de F2 et le recalage. Les hypothèses (sources secondaires trop éteintes, poussière ancienne venue des bords, brume qui ne serait pas de la poussière, mélange nocturne) seront examinées sur la fenêtre complète.

## 09/12/2026 00h45 — test de l'emplacement : le panache est-il mal placé ? (F2 v3 provisoire, voisinage de 150 km)
- Script : voisinage_f2.py, sur les moyennes journalières de la poussière PM2.5 (WRF v3, α d'essai).
- **Jours de brume (20 et 22/03, 25–92 µg/m³ observés)** : WRF reste ≤ 16 partout dans un rayon de 150 km. **L'emplacement n'explique pas ces jours** : il manque de la poussière dans toute la région (sources secondaires, poussière venue des bords, ou brume qui ne serait pas de la poussière).
- **Épisodes (24–26/03)** : les gradients sont très forts. Le 26/03, on passe de 138 à 1077 µg/m³ dans un rayon de 150 km. N'Djamena est au bord du panache, donc un décalage d'environ 100 km suffit pour passer de « trop fort » à « juste ». **L'emplacement compte pour les épisodes.** La corrélation passe de 0,58 (maille de N'Djamena) à 0,85 pour une maille à 150 km au nord-ouest.
  - Prudence : la meilleure maille tombe toujours au bord du rayon de recherche, et choisir une maille parmi des centaines favorise forcément le résultat. Il faut y lire un gradient, pas un décalage mesuré.
- Lien avec le biais de vent à Faya (+1 à +3 m/s) : c'est un argument pour tester le vent rappelé vers ERA5 (nudging) sur F2.
- 27/03 : WRF donne 990 µg/m³ à N'Djamena, mais il n'y a pas de mesure ce jour-là (BAM absent).

## 09/12/2026 01h — comparaison avec la littérature
- Yarber & Jenkins 2026, JGR Atmospheres, doi 10.1029/2025JD045007. C'est la seule évaluation WRF-Chem publiée sur le BAM de N'Djamena (AirNow, année 2021).
  - Configuration : 20 km, GOCART, YSU, GFS, conditions aux bords MOZART-4, sans nudging. Ils citent eux-mêmes l'absence de nudging comme une limite.
  - Saison sèche, statistiques journalières à N'Djamena : R = 0,63 ; biais moyen +86,2 µg/m³ ; MFB +43 % ; RMSE 147. Le pic de surestimation est en décembre (+182).
  - Leur conclusion : surestimation de la poussière en saison sèche dans les villes du nord. Ils ne donnent pas de part désertique chiffrée par ville, et la définition du PM2.5 du modèle n'est pas précisée dans le texte extrait.
- Part de la poussière dans le PM2.5 (PMF, Doumbia et al. 2023) : Bamako 24–30 %, Dakar 16–25 %. Aucune estimation publiée trouvée pour N'Djamena.
- Notre position :
  - Corrélation journalière comparable (F2 : 0,71 en v2, environ 0,55 en v3 provisoire, contre 0,63 chez eux). Le défaut est dans le même sens : trop de poussière en saison sèche, ce qui correspond à notre échec en F3.
  - Ce que nous apportons de nouveau : la part désertique tirée des seules observations (39–67 %), et des causes identifiées (coupure aérodynamique, β du code ≠ article, humidité du sol, carte des sources, bord du panache).
  - Nos limites face à eux : fenêtres de 2 semaines au lieu d'une année, poussière seule, une seule station.

## 09/12/2026 02h — évaluation de la météo de WRF, sans nouveau calcul
Scripts : scripts/eval_meteo_era5.py et scripts/eval_meteo_stations.py. Sorties dans synthese/ : eval_meteo_*.txt, eval_meteo_stations.csv, fig_eval_meteo_*.png. Stations ISD 2021–2022 téléchargées dans donnees/isd/domaine/ (16 demandées, 3 fichiers absents chez NOAA).

1. **Contre ERA5, sur la même grille (F2, F3)**
   - Le jet de basse couche de Bodélé est **trop faible** dans WRF : −2,0 (F2) et −3,9 m/s (F3) à 925 hPa, −1,2 et −1,9 m/s à 10 m, surtout la nuit et le matin. Les cartes montrent une bande négative le long de l'axe NE–SO du jet.
   - Au Djourab (Faya), WRF ≈ ERA5 à 10 m (biais 0,0 et −0,2).
   - **Dérive** : l'écart vectoriel à 925 hPa passe de ≈ 3 m/s au jour 0 à 5–7 m/s dès le jour 1–2, puis reste à ce niveau. C'est 40 à 50 % de la vitesse du jet. Sans nudging, WRF suit sa propre météo. C'est cohérent avec un panache décalé d'environ 100 km et l'épisode du 24/03 en retard.
2. **Contre les stations (F1, F2, F3, F5)**
   - Vent : médiane −0,2 à +0,9 m/s, corrélation horaire 0,34–0,57. Biais forts sur quelques petites stations : Bilma, N'Guigmi et Bol à +2/+3,5 m/s, mais ERA5 y est aussi trop fort (+0,4 à +2,8). Leur anémomètre ou leur exposition est probablement en cause.
   - WRF ne fait presque pas de calmes : 0–2 % des heures, contre 2–11 % mesurés.
   - Nuits trop froides de −2 à −4 °C (médiane), air trop sec (Td −1,4 à −3,9 °C). À N'Djamena, au contraire, WRF est trop chaud la nuit (+1 à +4 °C).
   - N'Djamena : vent moyen juste (−0,6 à +0,4 m/s), trop faible le jour (−0,3 à −1,1), direction décalée d'environ +15°.
3. **Correction d'une affirmation antérieure.** « WRF trop venteux à Faya (+1 à +3 m/s) » repose sur la seule station, et ERA5 y est aussi fort que WRF. Le biais vient peut-être de la station. On ne peut plus en faire une cause sûre de l'excès du Djourab.
4. **Couche de mélange nocturne** : aucune observation disponible (pas de radiosondage exploité ; hauteur de couche ERA5 absente des met_em). Le seul indice est le froid nocturne de WRF à 2 m, signe possible d'une couche trop stable.
5. **Bilan** : l'erreur la plus nette n'est pas un biais de vitesse moyen, mais la **dérive de la circulation dès le 2e jour**, avec un jet de Bodélé trop faible. C'est ce que corrige le nudging, et c'est aussi la recommandation de Yarber & Jenkins 2026.

## 09/12/2026 01h30 — test du nudging du vent sur F2 : règle écrite AVANT le calcul (décision de l'auteur : la lancer après F2)
- **Une seule différence avec la v3** : le vent (u, v) est rappelé vers ERA5 (nudging de grille) au-dessus de la couche limite, sur d01 et d02, avec guv = 3e-4. Température et humidité restent libres. Même α_final, même carte des sources, même β, même humidité du sol.
- Mesures et verdict : définis dans scripts/bilan_nudging.py (en-tête), écrits avant le calcul.
  - M0, contrôle : écart vectoriel à ERA5 ≤ 3 m/s.
  - M1 : nombre de jours dans la fourchette observée.
  - M2 : corrélation journalière.
  - M3 : pas de compensation (fond et épisodes chacun dans leur fourchette).
  - M4 : heure de début de l'épisode du 24/03.
  - RÉUSSI si M3 est rempli dans les deux moitiés, |M4| ≤ 6 h et M2 ≥ 0,7. PARTIEL si au moins deux améliorations nettes par rapport à la v3. ÉCHEC sinon.
- **Quel que soit le verdict : aucune autre simulation, on écrit.**
- À noter : le critère 8 de la chaîne (critere_periodes.py) utilise encore l'ancienne définition géométrique du PM2.5 (via analyse_fenetre). Le bilan du nudging applique sa propre version, aérodynamique, à la v3 comme au nudging.
- 01h20 : lanceur prêt (scripts/enchainer_nudging.py). Essai de real.exe réussi : wrffdda_d01 et d02 produits, 136 pas de 3 h, U_NDG de −15 à +17 m/s. Fichiers d'essai effacés.
- Lancement manuel. Commande, depuis scripts/ :
  setsid nohup systemd-inhibit --what=sleep:idle --who=WRF-nudging --why="test nudging F2" ~/mon_env/bin/python enchainer_nudging.py >> ../runs_v3/enchainer_nudging.out 2>&1 &
- 09/12 : accord de l'auteur ; lanceur du test nudging démarré, il attend l'arrêt de la chaîne v3 après le recalage.

## 09/12 03h40 — F2 v3 terminé, recalage, arrêt de la chaîne
- F2 v3 réussi en 12,56 h (03h38). Batterie (α_essai, définition GÉOMÉTRIQUE dans la batterie) : critères 1–4, 6, 7 RÉUSSIS ; 5 ÉCHEC (×1,61) ; 8 ÉCHEC (fond ×0,28 au sol mais colonne ×0,30 ; épisodes ×2,16) ; 9 RÉUSSI (73/92/124 % contre 55–80 %, recoupe par un bord).
- Recalage : c (MODIS régional, 38 379 pixels) = 0,651 → α_final = 239,8 ; contrôle CAMS c = 0,373 (désaccord MODIS/CAMS ×1,75 : incertitude du niveau absolu).
- Ramené à α_final (aérodynamique central) : moyenne 146 µg/m³ = 60 % du BAM (244), dans 55–80 % ; ~6 jours / 12 dans la fourchette ; jours de brume 3–18 µg/m³ (observé 0–139) ; épisodes 26/03 378 (166–200) ; pics nocturnes 25–31/03 ~850–1300 µg/m³ ; corrélation journalière 0,64 (v2 0,82).
- Lecture : bonne moyenne PAR COMPENSATION (brume trop basse, épisodes et nuits trop forts) ; le recalage (facteur unique) ne peut pas corriger la forme.
- 03h41 : chaîne arrêtée comme prévu ; test nudging démarré (α_final).
- 09/12 10h55 : essai à blanc de bilan_nudging.py sur les sorties partielles → 3 corrections AVANT le résultat : (1) __file__ manquant dans l'exec de eval_meteo_era5 (M0 aurait planté) ; (2) figure : axes de longueurs différentes ; (3) moyennes journalières WRF sur les seules heures mesurées par le BAM (comme la fourchette ; le 31/03 comptait un pic WRF de nuit sans mesure). Effet sur la v3 : M3 fond passe de 37 ✓ à ~13 ✗. Nudging vérifié actif : écart 925 hPa à ERA5 5–7 → ~2,5 m/s.

## 09/12 ~11h30 — Jours de brume de F2 : bords du domaine vérifiés avec CAMS (diag_brume_bords.py, sans simulation)
- Demande de l'auteur : vérifier les bords avec CAMS. CAMS EAC4 + rétrotrajectoires isobares avec le vent ERA5 (met_em 925/850 hPa).
- N'Djamena, brume 18–23/03 : AOD poussière CAMS 0,32 contre WRF v3 0,09 (×0,27) ; PM2.5 CAMS 70, BAM 131, poussière observée 26–89. Épisodes 24–30/03 : CAMS 0,72 contre WRF 2,13 (×3,0).
- Trajectoires 925 hPa des jours de brume : l'air vient du nord-est / de l'est (Soudan, Libye, est du Tchad), 40/48 sortent du d01 en ~3 jours (56–114 h, médiane 77 h), surtout par le bord est (28 E, 17–25 N). AOD poussière CAMS au point de sortie 0,19. À 850 hPa, 18–20/03 : l'air reste dans le d01 (recirculation).
- Cartes : WRF met toute sa poussière dans le panache Bodélé → lac Tchad (AOD > 1) et laisse propre l'est du Tchad, par où arrive l'air des jours de brume ; CAMS y a 0,2–0,3 partout.
- Lecture : il manque à WRF un fond régional venu de l'est. Ordre de grandeur : environ la moitié pourrait entrer par le bord est (CAMS 0,19 à la sortie, 0,32 à l'arrivée, sans compter dépôt ni dilution) ; le reste viendrait de sources sur le chemin (est du Tchad) qu'efface la carte SEVIRI ou que WRF n'active pas. Pas de séparation exacte possible (trajectoires 2D, AOD = colonne, CAMS est lui aussi un modèle, PM2.5 CAMS ≈ moitié du BAM).
- Conséquence pour l'écriture : limite « bords nuls + carte des sources restreinte » → fond de brume manquant ; à écrire, pas de nouvelle simulation.
- 09/12 ~11h45 — DÉCISION DE L'AUTEUR : pas de conditions aux bords CAMS ni d'autre simulation. Après le test du vent (fin ~16h) : rédaction, puis dépôt GitHub (+ Zenodo). Bords CAMS et carte des sources élargie à l'est du Tchad = perspectives écrites.

## 09/12 16h17 — Test du vent rappelé vers ERA5 (nudging) sur F2 : ÉCHEC (règle du 01h30)
- WRF fini en 12,3 h ; bilan_nudging.md / fig_bilan_nudging.png. M0 3,0 m/s (nudging actif, contre 5,5) ; M1 5/12 (6/12 sans) ; M2 0,69 (0,70) ; M3 fond 19 ✗ (13 ✗), épisodes 191 ✗ (227 ✓) ; M4 +19 h (+17 h). Aucune amélioration. Critère 9 : 42/53/72 % (central 53, juste sous 55–80).
- Les deux séries horaires sont presque superposées : mêmes pics de nuit (~1 000–1 400 µg/m³), même retard du 24/03, mêmes jours de brume vides.
- Conclusion : la dérive de la circulation au-dessus de la couche limite N'EXPLIQUE PAS nos écarts. Restent : (1) poussière absente sur le chemin de l'air venu de l'est (bords nuls + sources de l'est du Tchad effacées par la carte SEVIRI) ; (2) processus de couche limite nocturne (pics de nuit ; nudging non appliqué dans la couche limite).
- 24/03 : CAMS (bords + toutes sources + assimilation MODIS) monte à l'heure (06–09 UTC, comme le BAM 03–06 UTC) ; WRF ~19 h en retard même avec le vent ERA5. L'air arrive de l'est/nord-est (sortie du d01 à 28 E en 3–4 j) avec une AOD CAMS au bord de 0,1–0,3 seulement → la poussière du début d'épisode serait soulevée EN CHEMIN dans l'est du Tchad, où WRF n'a pas de source active (hypothèse cohérente avec les jours de brume, non démontrée).
- Fin des simulations (décision de l'auteur). Passage à la rédaction.

## 09/12/2026 soir — CORRECTION IMPORTANTE avant publication : β n'est PAS une erreur du code
- Vérifié dans LeGrand et al. 2019 (GMD 12, 131, sect. 3.2) : β = 10^(0,134 c_s − 6), c_s « mass fraction » ; l'article dit β de 1,00 à 1,08e-6 sur 0–0,2 et « may underrepresent the importance of the soil type ».
- Vérifié dans le code CTSM (DustEmisZender2003.F90, l. 434) : 100·10^(13,4 × fraction d'argile − 6), argile limitée à 0,20 → forme habituelle de Marticorena & Bergametti 1995 (argile en %).
- Donc le code WRF-Chem (13,6 × fraction, plafond) suit la forme habituelle ; c'est le texte de l'article qui s'en écarte (facteur 100 sur le coefficient). Notre « correction » = RETRAIT VOLONTAIRE de l'effet de l'argile (motivé par la carte FAO peu fiable : Djourab ×40 Bodélé), pas la correction d'un bug. Résultats inchangés ; présentation corrigée dans redaction/brouillon_v2.md (résumé, 5.1, 5.2 point 4, 6.1, 6.2, 7, 9).
- 09/12 soir : diag_argile.py relu SoilGrids depuis donnees/soilgrids/clay_0-5cm.tif ; chiffres identiques sauf « mailles au plafond avec SoilGrids » 62 → 61 %.
- 09/12 soir : pics de nuit F2 v3 à α_final = 820–1 340 µg/m³ contre BAM total 410–940 (jusqu'à ×1,9 le 26/03), et non « ×2–3 » (valeur à α_essai).

## 09/12/2026 soir — PUBLICATION
- GitHub : https://github.com/Mahamat-A/ndjamena-poussiere-pm25 (version anglaise ; rapport report/report.md, 12 figures intégrées, carte de situation ajoutée). Release v1.0.0.
- Zenodo : DOI 10.5281/zenodo.25018307 (v1.0.0) ; toutes versions 10.5281/zenodo.25018306. Auteur : Mahamat Ali Ousmane (ORCID 0009-0009-6013-2834).
- Rapport français de lecture : redaction/rapport_v1.0.0.md (figures dans redaction/figures/).

## 09/12/2026 soir — vérification de l'écart β
- PDF LeGrand 2019 (GMD 12, 131), p. 138 : β = 10^(0,134 c_s − 6), c_s fraction massique ; « impact of the soil … small », β 1,00–1,08e-6 sur 0–0,2 ; θg' utilise 100 c_s (éq. 8) → les auteurs savent convertir en %.
- PDF LeGrand 2023 (GMD 16, 1009), éq. 7 : β = 10^(0,136 m_clay − 6) si m_clay < 0,2, sinon 1,06e-6 ; « effects of soil clay content variability on FB are relatively small ».
- Code WRF : 10^(13,6 × fraction − 6), plafond 5,25e-4, identique en v4.1, v4.7.1, master et develop (GitHub, 09/12). Commentaire du code : β doit atténuer les zones très sableuses → intention = effet fort.
- Plafonds : 1,06e-6 = 10^(0,136×0,2−6) (articles) ; 5,25e-4 = 10^(13,6×0,2−6) (code) → même structure, facteur 100 sur le coefficient.
- Aucun ticket GitHub WRF sur ce point (recherche API).
- Conclusion : écart réel, constant dans deux articles, non signalé publiquement.
- 09/12 soir : recherche approfondie β/argile (reports/Argile et β du schéma AFWA.md) : code = MB95 en % (diapositive AFWA 2011), articles 2019/2023 = coefficient % appliqué à une fraction ; Joshi 2024 seule trace publique.

## 09/12/2026 nuit — Schéma d'émission maison, étape 1 (emission_era5_seviri.py, sans téléchargement)
- Potentiel d'émission tiré du seul vent ERA5 (U10, seuils 6,5 et 8 m/s) contre SEVIRI (poussière dense), 53 jours (F1, F2, F3, F5), toutes les 3 h.
- P1 (pic matinal) : potentiel max à 09 UTC partout ✓ ; SEVIRI n'a PAS de pic matinal (Bodélé max 00 h, Djourab 18 h) → le Dust RGB n'est pas un bon indicateur de l'heure d'émission (sensibilité jour/nuit, poussière transportée, faux signaux de surface).
- P2 : corrélation journalière à Bodélé 0,61 (6,5 m/s) / 0,66 (8 m/s) ✓ ; contingence Bodélé 46 jours « vent + poussière », 4 « vent sans poussière », 3 « poussière sans vent ».
- P3 : Djourab r ≈ 0,03 ; 38 jours « vent actif sans poussière » sur 53 → le vent seul ne suffit pas, il faut une carte des sources ✓ (cohérent avec les poids SEVIRI de la v3).
- Bande et Kanem r 0,84–0,95 : probablement de la poussière TRANSPORTÉE depuis Bodélé les jours de vent fort (même régime d'harmattan), pas de l'émission locale.
- Point à creuser : F1 (janv. 2021), SEVIRI 11–18 % à Bodélé les premiers jours sans vent fort → poussière résiduelle ou faux signal de la surface de diatomite.
- Suite possible : (a) détecter les DÉBUTS de soulèvement (méthode Schepanski : poussière qui apparaît près de la source d'une image à l'autre) avec SEVIRI horaire ; (b) étendre à 5 saisons complètes (ERA5 surface + SEVIRI toutes les 3 h, à télécharger).

## 09/12/2026 nuit — Étape 2a : débuts de soulèvement (debuts_soulevement.py, SEVIRI horaire F5, sans téléchargement)
- Règles fixées avant : poussière nouvelle (rien dans 15 px ≈ 55 km à t−1 h, pixel clair à t−1 h), groupe ≥ 9 px, faux signaux fixes (> 30 % du temps) et relief > 800 m exclus.
- 59 « débuts » : P2 ÉCHOUE au total (19 % avec U10 > 6,5 m/s), P3 ✓ (aucun au Djourab).
- Lecture APRÈS coup (non prévue par la règle, à écrire comme telle) : deux populations nettes.
  · JOUR (06–16 UTC) : 12 débuts, médiane 17,0 N, vent ERA5 médian 9,9 m/s, 92 % > 6,5 m/s ; 8 à Bodélé ou juste à l'ouest (16,4–17,3 N ; 16–17,6 E) entre 09 et 12 UTC → physiquement cohérent (descente du jet le matin) ; 4 au Niger/Algérie.
  · NUIT (17–05 UTC) : 47 « débuts », médiane 11,3 N (Sahel, autour de N'Djamena), vent médian 2,9 m/s, 0 % > 6,5 m/s → faux signaux nocturnes du Dust RGB (pas de vent pour soulever quoi que ce soit).
- Conséquence : la détection est utilisable DE JOUR seulement ; la nuit, il faudra un autre critère (ou l'exclure). À fixer AVANT l'étape suivante.
- Suite proposée : télécharger SEVIRI horaire (de jour) pour plusieurs saisons, puis refaire la comparaison avec ERA5 (fréquence et heure des débuts, seuil de vent).

## 09/12/2026 nuit — La détection de nuit étudiée avant de décider (à la demande de l'auteur)
- Station N'Djamena (F5, 06–22/12/2022) : SEVIRI ±1° classe jusqu'à 40 % de « poussière dense » à 04–05 UTC (17–20/12) alors que visibilité 8–10 km et vent 2–3 m/s ; moyenne nuit 6,6 % contre 0,2 % de jour ; le signal croît toute la nuit et s'effondre au lever du jour → refroidissement du sol (littérature : le fond désertique vire au magenta/violet la nuit, NASA Earthdata ; Banks et al. 2019 ACP 19, 6893).
- Couleurs : faux signaux R médian 167 (p90 178), G 81, B 203 ; vraie poussière de jour à Bodélé R 202, G 121, B 252 ; Bodélé la nuit R 182 → chevauchement, un seuil de couleur seul ne sépare pas proprement.
- Test « confirmation au lever du jour » : un début de nuit n'est gardé que si la poussière est encore vue le matin (07 UTC) dans un rayon de 50 km/h écoulée (max 400 km) → 0 des 47 débuts de nuit de F5 confirmé (tous rejetés). Seuil R ≥ 185 : 2 gardés, tous deux rejetés par la confirmation.
- Proposition (décidée APRÈS avoir vu F5, donc à valider sur d'autres saisons) : garder la nuit avec la règle de confirmation, en prenant la première image claire de 06 UTC (avant les soulèvements du matin à Bodélé, pour ne pas « confirmer » un faux signal avec une vraie émission matinale).
- 09/12 nuit — DÉCISION DE L'AUTEUR : option 2, la nuit est gardée avec confirmation après le lever du jour. Règle codée dans debuts_soulevement.py :
  début de nuit (17–05 UTC) gardé seulement si, à 07 UTC suivant, > 5 % des pixels clairs (hors exclus) sont en poussière dans un rayon de 50 km/h écoulée (≤ 400 km).
  Erreur corrigée : première version codée à 06 UTC avec 9 pixels (≠ règle testée) → 42/47 « confirmés » à tort (à 06 UTC le sol est encore froid). Version testée (07 UTC, > 5 %) : 0/47.
  Résultat F5 : 12 débuts gardés, tous entre 07 et 12 UTC, vent ERA5 médian 10,0 m/s (92 % > 6,5 m/s) ; 5 à Bodélé, 3 juste à l'ouest (16 E), 4 au Niger/Algérie (hors carte).
  À valider sur d'autres saisons (la règle a été choisie en regardant F5).

## 10/12/2026 — Étape 2b : la détection des débuts testée sur 4 saisons « poussière » (debuts_soulevement_saisons.py)
- Données : SEVIRI horaire téléchargé (EUMETView, 1 728 images, 1,2 Go, toutes lisibles) pour F4 (03/2022), F6 (02/2023), F8 (01–02/2024),
  F10 (02–03/2025) ; ERA5 3 h déjà sur le disque. Règles écrites AVANT le calcul (en-tête du script) ; seul changement : masque des faux
  signaux fixes calculé sur les 5 fenêtres réunies (contrôle prévu : Bodélé exclue 2,0 % ≤ 10 % → masque gardé ; masque 0,0 % des pixels).
  Conséquence pour F5 : 18 débuts gardés au lieu de 12 (le masque F5 seul excluait davantage).
- Résultats (4 fenêtres poussière) : 508 candidats, 429 gardés. 85–93 % entre 06 et 11 UTC (pic 09 UTC) ; U10 ERA5 médian 9,4 m/s,
  83 % > 6,5 m/s ; Djourab 3 ; Bodélé 36 mais densité maximale juste au SO de la boîte (16–17 N, 15–16,5 E) ; beaucoup de débuts au
  Niger/Mali (2–8 E), hors de nos boîtes. Débuts concentrés sur quelques jours d'épisode (15/02/2023 : 45 ; 25/01/2024 : 41 ; 16/03/2022 : 40).
- Prédictions : P1 heure OUI (lieu : Bodélé et sa bordure SO + autres sources sahariennes) ; P2 OUI (83 % > 6,5 m/s) ; P3 OUI (Djourab 3) ;
  P4 règle de nuit : 92 candidats de nuit, 13 confirmés (14 %) → majorité rejetée OUI, MAIS les 13 confirmés sont suspects : tous à 8–15 N,
  vent 1,5–6,3 m/s (médiane ≈ 3) ; F8 21–22/01/2024 18 UTC (≈ 10 N, 4–6 E, U10 ≈ 2 m/s) confirmés de justesse (5,5–8,9 %) ; F6 16/02/2023
  00–04 UTC (13–15 N, 7–10 E, U10 5–6 m/s) avec 70–84 % de poussière à 07 UTC → poussière déjà présente (épisode), pas forcément émise là.
  Défaut identifié : quand la région est déjà poussiéreuse, la confirmation à 07 UTC prouve la PRÉSENCE de poussière, pas une émission locale.
- Contrôle du vent (ajouté après le calcul, diagnostic) : aux mêmes instants, mailles tirées au hasard (12–23 N, 3–24 E) : médiane 6,9 m/s,
  55 % > 6,5 m/s (fenêtres poussière) ; F5 : 5,3 m/s, 30 % → les débuts sont bien sur des points plus venteux que la moyenne.
- Conclusion : de JOUR, la détection tient sur des saisons indépendantes (heure, vent, lieux plausibles). La NUIT, la règle laisse passer des
  faux débuts dans les saisons poussiéreuses. Toute nouvelle règle de nuit (ex. exiger U10 > seuil) serait décidée APRÈS avoir vu ces
  résultats → à tester sur d'autres fenêtres encore (F1–F3, F7, F9 non utilisées en horaire).
- 10/12 — DÉCISION DE L'AUTEUR : on garde les débuts de JOUR seulement (06–16 UTC) pour la suite ; la nuit est mise de côté
  (« peut-être qu'en route on trouvera une solution pour la nuit »). Prochaine étape proposée : carte des sources (fréquence des
  débuts de jour par maille) et seuil de vent par source (U10 ERA5 aux débuts vs aux heures sans début).

## 10/12/2026 — Étape 3 : carte des sources et seuils de vent (carte_sources_seuils.py, débuts de JOUR, 5 fenêtres)
- Règles et prédictions écrites avant le calcul (en-tête). 376 débuts de jour ; 291 cases de 1° retenues (≥ 50 heures claires).
- Carte : fréquence max 2,6 débuts / 100 heures claires à 16,5 N 16,5 E ; bande 16–17 N, 15–18 E = 2,0–2,6 ; Djourab 0,03 ;
  médiane des cases = 0 (la plupart n'ont aucun début). Sources secondaires au Niger (15,5 N 6,5 E : 1,3), Lac Tchad/Kanem (0,8).
- P1 : maximum à Bodélé/bordure SO OUI. Djourab « en dessous de la médiane » : FAUX à la lettre (0,03 > médiane 0), règle mal choisie
  (médiane nulle) ; Djourab ≈ 80 fois moins que le maximum. P2 : seuil Bodélé 9,2 m/s [8,5–14,3], prédit 6–9 → NON (juste au-dessus ;
  le vent pris est le MAXIMUM de la case, qui relève le seuil). Toutes cases sources 9,2 [8,6–10,2] ; bordure SO (définie après) 10,5 [9,8–11,2].
  P3 : Spearman avec l'ancienne carte SEVIRI 09 UTC = 0,43 (prédit > 0,4) OUI, de justesse.
- Décalage observé : le maximum est sur le bord OUEST/SO de la boîte Bodélé. Vent ERA5 moyen aux 106 débuts Bodélé + bordure : du 65°
  (ENE), 10,8 m/s → la poussière parcourt ≈ 40 km en 1 h. Avec des images horaires, la poussière « nouvelle » est vue en aval de la source
  (biais connu ; Schepanski utilise 15 min pour cela). HYPOTHÈSE, à tester avec des images toutes les 15 min.
- Pmax faible (0,12 à Bodélé) : même par vent fort, un début n'est détecté que dans ~10–40 % des cases-heures (poussière déjà présente
  qui masque, détection horaire).

## 10/12/2026 — Étape 3b : le décalage vers l'ouest vient-il des images horaires ? (debuts_15min.py)
- Données : SEVIRI 15 min de jour, région 14–19 N / 14–20 E, 5 fenêtres, 4 320 images (164 Mo), toutes lisibles. Règles et prédictions avant.
- Débuts 15 min : 208 ; horaires (même région intérieure) : 143.
- P1 : position médiane le long du vent (aval = 245°, origine 17,0 N 17,5 E) : 15 min +99 km, horaire +103 km → écart +3 km (prédit +10 à +40) : ÉCHEC.
- P2 : 49 paires ; décalage horaire − 15 min médian +8 km (quartiles −10 / +35) : sous la prédiction (10–40), au-dessus du seuil d'échec (5 km).
- P3 : part dans la boîte Bodélé 34 % (15 min) contre 31 % (horaire) : à peine plus.
- Conclusion (règle écrite avant : P1 et P2 en échec → le bord ouest est une vraie source) : la cadence horaire n'explique au plus que
  ~0–10 km du décalage. Les débuts forment une bande vers 16,8 N, de 16 à 18,5 E, la même aux deux cadences : la bordure ouest/sud-ouest
  est une zone de soulèvement réelle (au sens de SEVIRI) ; la boîte « Bodélé » (bord ouest à 16,5 E) était trop restrictive.
  Hypothèse NON testée : le Dust RGB détecte peut-être mal la poussière au-dessus de la diatomite claire du fond de Bodélé (première
  détection plus en aval, sur le sable) — à vérifier dans la littérature avant de l'écrire.
- Bonus : 15 min donne plus de débuts (208 contre 143) ; F8 104 contre 36.

## 10/12/2026 — Étape 4 : formule assemblée, testée hors ligne (schema_hors_ligne.py)
- Même vent ERA5 (3 h), même loi U³(1 + Ut/U)(1 − Ut²/U²), Ut = 9,2 m/s ; seule la carte des sources change : NOTRE carte (débuts SEVIRI),
  « AFWA » (EROD × β(argile) du code, pondération spatiale seulement), « GOCART » (EROD). Fenêtres de test jamais utilisées pour la carte :
  F1, F2, F3, F7, F9. Règles et prédictions avant le calcul.
- Répartition : nous 83 % complexe de Bodélé / 2 % Djourab ; AFWA 17 % / 67 % ; GOCART 57 % / 32 %.
- T1 (temps) : Spearman émission du complexe / AOD MODIS en aval = +0,63 pour les TROIS (64 jours de test) → prévu (même vent ; le vent
  ERA5 + seuil 9,2 m/s donne le bon rythme jour par jour).
- T2 (espace, SEVIRI F1–F3, 299 cases) : nous +0,36 ; GOCART +0,20 ; AFWA +0,13 → ordre prédit. Réserve : même capteur que notre carte.
  Contrôle AJOUTÉ APRÈS T2, autre capteur (MODIS DB, 70 jours de test) : nous +0,21 ; GOCART −0,17 ; AFWA −0,28 → même ordre.
- T3 (Faya) : AUC nous 0,86, AFWA 0,90, GOCART 0,89, vent seul 0,89 → pas de différence nette : Faya ne départage pas (le vent seul suffit ;
  règle écrite avant : poussière de Faya probablement transportée / liée au vent régional). Ne prouve PAS que le Djourab émet.
- Conclusion : notre carte place la poussière là où les satellites la voient (deux capteurs), AFWA et GOCART non ; le rythme jour par
  jour vient du vent, identique pour tous. Prochaines pièces : calage de l'amplitude C (CAMS / MODIS), puis lien avec N'Djamena.

## 10/12/2026 — Étape 5 : calage de l'amplitude C par bilan de masse (calage_amplitude.py)
- Flux net sortant de poussière du complexe de Bodélé (15,5–18 N ; 14,5–19,5 E) = AOD MODIS DB / MEE (0,6 m²/g) × vent ERA5 moyen
  925/850/700 hPa × longueur des 4 bords, aux passages Terra (09 UTC) et Aqua (12 UTC) ; 85 passages gardés (4 bords ≥ 70 % valides).
- P1 : corrélation flux observé / émission prévue r = +0,80 (+0,75 si E > 0) → OUI.
- P2 : C fenêtres carte 2,5e-11, fenêtres test 3,3e-11, rapport 0,76 → OUI (stable) ; C toutes fenêtres 2,7e-11 kg/s par unité ;
  MEE 0,4 → C × 1,5 ; MEE 0,9 → C × 0,67.
- P3 : rapport C(MODIS)/C(CAMS) = 18,7 (prédit 1,5–2) → ÉCHEC de la prédiction, mais compris : sur les bords, MODIS voit un fort gradient
  (AOD bord ouest/sud 2–3 contre bord est ~0,9 les jours d'émission, ex. 27–29/03/2021) ; CAMS duaod550 est presque uniforme (0,4–0,8
  partout, même plus bas en aval) → CAMS n'a presque pas de panache de Bodélé ; le bilan net (différence sortie − entrée) est donc ~19 fois
  plus petit. Différent du facteur 1,75 du projet N'Djamena (niveaux absolus, pas gradients).
- Remarque : les passages MODIS gardés ont surtout des E modestes ; les plus fortes journées ont souvent < 70 % de pixels valides (panache
  trop épais pour Deep Blue) → C repose sur des journées moyennes.
- P4 : émission journalière calée du complexe : max 0,76 Tg/j (15/02/2023), 90e centile 0,23, médiane 0 ; moyenne des jours des 10 fenêtres
  0,07 Tg/j. Littérature : Todd et al. (2007, BoDEx, mars 2005) 1,18 ± 0,45 Tg/j pendant un épisode important (cité aussi 1,2 ± 0,5 par
  Tegen et al. et Chappell et al. 2008) → notre maximum est du même ordre, un peu plus bas, cohérent avec une estimation BASSE
  (dépôts négligés, panaches épais manqués). Ordre de grandeur OUI.

## 10/12/2026 — Étape 6A, version préliminaire sur les 10 fenêtres (lien_ndjamena.py fenetres)
- 154 jours valides (ERA5 des fenêtres déjà sur le disque). Règles écrites avant (en-tête du script).
- I (trajectoire unique 2D depuis le barycentre 16,46 N 16,59 E, vent moyen 925/850, arrivée < 150 km) : ÉCHEC. Seulement 10 lâchers sur
  416 (2 %) passent à < 150 km de N'Djamena ; Spearman +0,10 (borne basse) ; part expliquée 3 % → sans valeur (règle mal conçue).
  Raison : N'Djamena est au 199° du barycentre ; le vent moyen d'Harmattan vient du ~65° (va vers ~245°) → l'axe du panache passe
  ~400 km à l'ouest de N'Djamena (Kanem, lac Tchad, Niger) ; une trajectoire unique ne représente pas la largeur du panache.
- Références : E1 (émission de Bodélé de la VEILLE, sans transport) Spearman +0,66 (borne basse) / +0,65 (haute) ; N (vent d'axe à
  925 hPa à N'Djamena) +0,43. Exploratoire (après coup) : corrélation partielle de Spearman E1 | N = +0,57 ; N | E1 = +0,15 →
  l'émission de Bodélé de la veille apporte une information que le vent d'axe n'a pas. Réserve : un coup d'Harmattan peut à la fois
  faire émettre Bodélé et amener d'autres poussières (cause commune), donc lien ≠ attribution.
- Proposition (à décider AVANT de voir les ~500 jours hors fenêtres, qui serviront de test indépendant) : (1) indice E1 principal,
  prédiction Spearman > 0,4 et partielle E1 | N > 0,3 ; (2) nouvel indice de transport : trajectoires depuis CHAQUE case source du
  complexe, aux niveaux 925 et 850 séparément, arrivée < 300 km, pondérées par l'émission ; prédiction Spearman > 0,3.
- 10/12 — RÈGLES FIXÉES avec l'accord de l'auteur, AVANT d'avoir l'ERA5 des jours hors fenêtres : scripts/lien_ndjamena_v2.py
  (Règle 1 : E1, Spearman > 0,4 et partielle E1 | N > 0,3 ; Règle 2 : I2 multi-trajectoires depuis chaque case source, 925 et 850 hPa
  séparés, arrivée < 300 km, Spearman > 0,3 ; part expliquée par validation croisée par saison). Test = jours non vus par la v1.

## 10/12/2026 — La nuit : décision
- Le schéma calcule l'émission à TOUTES les heures (vent ERA5) ; la nuit ne manque que pour construire la carte des sources.
- Part de l'émission prévue du complexe de Bodélé par heure (10 fenêtres, saison sèche) : 09 UTC 44 %, 12 UTC 32 %, 15 UTC 10 %,
  06 UTC 5 %, nuit (18–03 UTC) ≈ 8 % au total → la nuit pèse peu en saison sèche (jet de basse couche qui descend le matin).
- Risque restant : sources actives seulement la nuit (haboobs, surtout en ÉTÉ au Sahel).
- DÉCISION DE L'AUTEUR : la nuit est laissée de côté en saison sèche ; à traiter lors du passage à l'été (suivi des panaches toutes les
  15 min : une vraie poussière avance avec le vent, un faux signal de refroidissement reste sur place).

## 10/12/2026 — Test de stabilité de la carte des sources (pendant l'attente ERA5)
- Carte A (F4, F5, F6, F8, F10) FIGÉE : synthese/carte_sources_1deg_A5fen.npy ; c'est elle qu'utilise lien_ndjamena_v2.py (règles déjà fixées).
- Carte B avec 5 AUTRES fenêtres (F1, F2, F3, F7, F9), SEVIRI horaire de jour (05–16 UTC) téléchargé (seviri_horaire_jour.sh, ~1 080 images),
  mêmes règles (JEU=B dans debuts_soulevement_saisons.py et carte_sources_seuils.py ; en B, pas de masque fixe si le contrôle échoue).
- Règles et prédictions écrites AVANT (scripts/stabilite_carte.py) : S1 Spearman A/B > 0,4 ; S2 max de B dans le complexe ; S3 ≥ 3/5 du
  top 5 de B touchent le top 5 de A ; S4 Djourab < 10 % du complexe dans les deux ; S5 seuils à ≤ 1,5 m/s. Si S1–S4 OK → carte finale AB.
- Attention : F1, F2, F3, F7, F9 étaient les fenêtres de TEST des étapes 4 et 5 ; après la carte AB, il n'y aura plus de fenêtre de test
  indépendante pour une carte AB (les tests des étapes 4–5 restent valables pour la carte A).
- RÉSULTAT (stabilite_carte.py) : carte B = 309 débuts de jour. S1 Spearman A/B +0,61 OUI ; S2 même case max (16,5 N 16,5 E) OUI ;
  S3 5/5 du top 5 de B touchent le top 5 de A OUI ; S5 seuil toutes cases sources A 9,2 / B 9,2 m/s OUI ;
  S4 Djourab / complexe : A 3 %, B 21 % (prédit < 10 % dans les deux) → NON.
  Détail Djourab B (13 débuts) : 20/01/2021 09 UTC (3, U10 ≈ 15 m/s), 27–29/03/2021 (4, U10 12–16 m/s), 23/03/2021 07–10 UTC (6, U10
  3,5–10 m/s, douteux : vent faible le matin). Hypothèse (non prouvée) : le Djourab (erg, sable grossier) n'émet que par tempête très
  forte → seuil plus haut que Bodélé ; la carte A (peu de tels jours) le sous-estime. Contrôle B : Spearman avec l'ancienne carte SEVIRI 0,32.
  Par la règle écrite avant (S1–S4 requis), la carte finale AB n'est PAS construite automatiquement : décision à l'auteur.

### Carte finale sur les 10 fenêtres (JEU=AB, 10/12/2026, décision de l'auteur malgré l'échec de S4)
- 685 débuts de jour, 291 cases retenues ; maximum 2,45 débuts / 100 h claires à 16,5 N 16,5 E (même case que A et B).
- Seuils : Bodélé 9,4 m/s [8,5–13,7] ; toutes cases sources 9,0 [8,7–9,4] ; bordure SO 10,1 [9,7–10,8].
- Djourab / complexe : A 3 %, B 21 %, AB 12 %. Spearman A/AB 0,88, B/AB 0,86 ; avec l'ancienne carte SEVIRI 0,40.
- Fichiers : synthese/carte_sources_1deg_AB.npy, carte_sources_seuils_AB.txt/.csv, fig_carte_sources_seuils_AB.png.
- Limites : F1, F2, F3, F7, F9 ont servi à la construire, elles ne peuvent plus la tester ; il faudra de nouvelles saisons indépendantes.
  Le Djourab reste incertain (sources de tempête seulement ? seuil plus haut ?).
- L'étape 6A v2 garde la carte A gelée (carte_sources_1deg_A5fen.npy), car ses règles ont été écrites avec elle.
- Correction : le titre du texte et de la figure disait « 5 fenêtres » quel que soit le jeu ; il donne maintenant le vrai nombre.

### Seuil du Djourab contre Bodélé (10/12/2026, scripts/seuil_djourab.py, prédictions écrites avant)
- Données : 10 fenêtres (table case × heure synthese/cases_heures_vent_AB.csv), aucun jour du test 6A.
- Bodélé : 104 débuts sur 70 jours, vent médian aux débuts 11,5 m/s. Djourab : 10 débuts sur 6 jours seulement, vent médian 14,3 m/s.
- Contrôle : les deux zones sont aussi venteuses l'une que l'autre (médianes 8,9 et 9,0 m/s).
- D1 écart +2,8 m/s, OUI, mais IC 90 % [−1,6 ; +4,5]. D2 20 % sous 10 m/s, NON (juste à la limite : 2 débuts du 23/03/2021, jour douteux).
- D3 NON. Taux de début : à 9–12 m/s, Bodélé 4,1 % et Djourab 0,1 % ; au-dessus de 12 m/s, Bodélé 8,0 % et Djourab 0,8 % (rapport 0,10).
- Verdict selon la règle écrite avant : SOURCE PLUS FAIBLE À TOUT VENT. On garde un seuil commun ; le poids faible du Djourab dans la carte suffit.
- Constat sur la figure (non testé) : la courbe du Djourab ne monte qu'au-delà de ~14 m/s. Un seuil plus haut reste possible, mais 10 débuts ne suffisent pas pour l'ajuster.
- Pour S4 : les 21 % de B viennent de 3 jours de tempête (20/01, 27–29/03/2021) et du 23/03/2021 ; à vent égal, le Djourab se soulève environ 10 fois moins que Bodélé.

### Audit du 10/12/2026 (soir), avant le test N'Djamena v2
Défauts trouvés et corrigés :
1. ERA5 des fenêtres : les scripts lisaient era5_sfc_toutes_fenetres.part, un téléchargement interrompu sans le 3–11/01/2021 (9 jours de F1).
   Le fichier complet est era5_2020-21_propre_sfc.grib : valeurs identiques sur les jours communs, 9 jours de plus.
   Les jours manquants étaient ignorés, pas comptés comme zéro : pas de biais, seulement des jours perdus.
   Les scripts lisent maintenant era5/era5_sfc_fenetres.grib (lien vers le fichier complet). Le .part est gardé, car les liens WRF y pointent.
   Recalculé (scripts/refaire_apres_audit.sh, anciens résultats dans synthese/avant_audit_10-12/) ; aucune conclusion ne change :
   - seuils : A 9,2 (inchangé) ; B toutes sources 9,2, Bodélé 9,7 (au lieu de 9,8) ; AB 9,0, Bodélé 9,3 (au lieu de 9,4) ;
   - stabilité : S5 inchangé, OUI ;
   - Djourab : 105 contre 10 débuts, écart des vents médians +2,9 m/s, verdict inchangé (source plus faible à tout vent) ;
   - étape 4 : T1 +0,62/+0,62/+0,61 sur 70 jours (au lieu de 64) ; T3 AUC 0,85/0,89/0,89 ;
   - étape 5 : 93 passages, C = 2,75e-11 (au lieu de 2,74e-11), rapport carte/test 0,75 ; maximum 0,76 Tg/j ;
   - 6A v1 : 162 jours, E1 +0,64, N +0,43, part via I 3 %.
2. Test v2 : la règle « jours absents de lien_ndjamena_fenetres.csv » aurait compté 17 jours de fenêtres comme jamais vus
   (3–12/01/2021 et le premier jour de chaque fenêtre). Corrigé AVANT tout lancement : test = jours hors des 10 fenêtres entières (478 jours observés).
   C reste 2,74e-11 dans v2 (fixé par les règles ; sans effet, Spearman et régression ne dépendent pas d'un facteur d'échelle).
3. Sécurité : les étapes 4, 5 et 6A v1 lisent maintenant directement carte_sources_1deg_A5fen.npy (identique à l'ancien fichier).
Contrôles passés :
- grilles ERA5 identiques partout ; fichiers d'altitude des fenêtres complets ; bilan de masse (bords, signes, unités) correct ;
- trajectoires et interpolation de v2 correctes ; champs v2 en simple précision (mémoire) ;
- carte : 99–100 % des débuts tombent dans une case-heure comptée comme occasion ;
- seuil cohérent : U max de la case > Ut ⇔ au moins un point > Ut, donc la formule par point s'allume avec la même règle que l'estimation ;
- advection (scripts/verif_advection.py, critère écrit avant) : 19 % des débuts ont de la poussière à 55–110 km au vent à t − 1 h,
  contre 3 % sous le vent et 10 % pour les témoins → détection tenue (2 fois les témoins non atteint, 1,9). Au-dessus de 15 m/s : 0 % au vent (6 débuts).
Reste noté : 47 % des jours ont une borne basse de poussière désertique nulle à N'Djamena (beaucoup d'ex aequo pour Spearman), connu d'avance.

## Étape 6A v2 — test sur les jours jamais vus (11/12/2026, ~02 h)
Données : surface ERA5 complète (sfc_reste, 605 jours × 8 h × 3 champs, récupérée par wget après une 2e coupure internet), vents 925/850 CDS.
Règles fixées le 10/12 avant les données ; jeu de test corrigé à l'audit (jours hors des 10 fenêtres entières). 474 jours de test valides.
- Règle 1 E1 (émission Bodélé de la veille) : Spearman +0,41 (prédit > 0,4) → TENUE, de justesse ; borne haute +0,36.
- Partielle E1 | vent d'axe N : +0,38 (prédit > 0,3) → TENUE ; N seul +0,19.
- Règle 2 I2 (17 cases, 22 304 trajectoires, 39 % arrivent < 300 km) : Spearman +0,35 (prédit > 0,3) → TENUE ; borne haute +0,30.
- Part de la poussière désertique expliquée par Bodélé (via I2, validation croisée par saison) : 40 % (borne basse), 21 % (borne haute).
- Jours des fenêtres (déjà vus, 171) : E1 +0,65, I2 +0,65 → le lien est nettement plus faible hors fenêtres (fenêtres choisies sur des épisodes de poussière, carte construite dessus).
ANALYSE APRÈS COUP (non prévue) — par saison sur le test : E1 / I2 = 2020-21 +0,42/+0,32 ; 2021-22 +0,66/+0,59 ; 2022-23 +0,47/+0,49 ;
2023-24 +0,48/+0,41 ; **2024-25 +0,11/−0,04** (poussière moyenne la plus basse, 25 µg/m³). 51 % des jours de test ont une borne basse nulle.
À faire avant toute interprétation : vérifier les DONNÉES de 2024-25 (mesures de l'ambassade, séparation poussière/pollution) avant de chercher une cause physique.
Fichiers : synthese/lien_ndjamena_v2.txt, .csv, fig_lien_ndjamena_v2.png.

### Vérification de la saison 2024-25 (11/12/2026, analyse après coup)
Aucune erreur de données trouvée :
- PM2.5 ambassade : même source (OpenAQ), 3 281 h, pas de paliers ni de valeurs figées ; saison réellement moins chargée
  (moyenne 106 µg/m³ contre 130–160 ; 95e centile 268 contre 409–544 ; février–mars 2025 ≈ 110 contre 180–240 les autres années).
- METAR : couverture normale (13,9 messages de jour) ; visibilité ≤ 5 km 22 % des jours (37–66 % les autres saisons).
- ERA5 surface 2024-25 (nouveau fichier sfc_reste) : 1 208 échéances, pas de doublon, vent max sur Bodélé 8,6 m/s, part > Ut 9,5 %,
  humidité du sol 0,008 : dans la plage des autres saisons.
Le défaut de lien ne vient pas de la méthode de borne basse : en 2024-25, E1 ne suit ni le PM2.5 brut (+0,05), ni la visibilité de l'aéroport (+0,10),
alors que ces deux mesures indépendantes suivent E1 les autres saisons (+0,31 à +0,62 ; +0,23 à +0,46).
L'émission calculée de Bodélé en 2024-25 est normale (0,026 Tg/j, comme 2023-24), mais la part qui arrive vers N'Djamena est la plus faible (I2/E1 = 0,18 contre 0,20–0,26).
Hypothèses NON testées : transport moins souvent orienté vers N'Djamena ; émission réelle de Bodélé différente de l'émission calculée cette saison-là
(à vérifier avec les débuts SEVIRI de la fenêtre F10, février–mars 2025) ; autres sources dominantes.

### Débuts SEVIRI contre émission calculée, fenêtre par fenêtre (11/12/2026) — règle écrite AVANT le calcul
But : savoir si, en 2024-25, l'émission calculée de Bodélé (ERA5 + seuil 9,2 + C) est trop forte par rapport à ce que SEVIRI voit.
Mesure : par fenêtre (jeu A : F4, F5, F6, F8, F10 ; jeu B : F1, F2, F3, F7, F9, jour seulement), nombre de débuts gardés dans la boîte
du complexe (15,5–18 N, 14,5–19,5 E) divisé par l'émission calculée cumulée sur les mêmes jours (Tg).
Règle : si le rapport débuts/Tg de F10 (et de F9) est inférieur au tiers de la médiane des autres fenêtres du même jeu,
l'émission calculée de 2024-25 est trop forte (ERA5 met du vent que SEVIRI ne confirme pas) → l'hypothèse « émission réelle plus faible » est retenue.
Sinon elle est rejetée.
Limites connues d'avance : F10 a servi à la carte et à C (pas indépendante) ; peu de débuts par fenêtre (bruit de comptage) ;
la poussière déjà en l'air gêne la détection ; les jeux A et B n'ont pas le même réglage (B = jour seulement), donc on compare à l'intérieur d'un jeu.
Résultat (scripts/debuts_contre_emission.py, synthese/debuts_contre_emission.txt, fig_debuts_contre_emission.png) :
- Débuts par Tg rapportés à la médiane des autres fenêtres : F10 = 0,35 (1 seul début, 0,165 Tg) ; F9 = 0,52. Seuil < 0,33 non atteint → hypothèse
  « émission calculée trop forte en 2024-25 » REJETÉE. F10 est juste au-dessus du seuil, mais avec 1 début on en attendait ≈ 2,8 :
  probabilité d'en voir 1 ou 0 ≈ 0,23 (loi de Poisson), donc rien n'est significatif.
- Les deux mesures sont d'accord : Bodélé était calme en février–mars 2025. F10 est la plus faible du jeu A pour l'émission calculée comme pour SEVIRI (1 début contre 24–38).
Constats faits APRÈS COUP (pas de règle écrite avant) :
- La fenêtre « poussière » F10 n'est pas poussiéreuse à N'Djamena : borne basse moyenne 34 µg/m³, moins que la fenêtre « propre » F9 (39).
  Pour comparaison, F6 donne 177 et F8 160.
- Moyennes mensuelles 2024-25 : l'émission calculée est la plus faible en février (0,028 Tg/j) et en mars (0,020). Elle est la plus forte de toutes les saisons en novembre
  (0,029 ; I2 aussi le plus fort), alors que la poussière observée en novembre est ≈ 0 toutes les années.
  La moyenne « normale » de la saison vient donc de novembre–janvier, pas d'épisodes de fin de saison.
- Sans novembre, le lien de 2024-25 passe de +0,11 à +0,25. Les autres saisons restent entre +0,49 et +0,69. La saison a la plus faible variabilité observée (écart-type 46 contre 56–98).
- Lecture : en 2024-25, il y a peu d'épisodes de Bodélé vers N'Djamena, et l'émission calculée en novembre n'arrive pas (ou n'est pas vue) à N'Djamena.
  Le schéma ne se trompe pas sur l'activité de Bodélé en fin de saison. Le point faible probable : novembre (émission calculée sans poussière observée, toutes saisons).
  À tester avec une règle écrite avant, si on y revient.

### Test de novembre (11/12/2026) — règles écrites AVANT le calcul
Constat de départ (après coup) : en novembre, l'émission calculée de Bodélé est > 0, mais la poussière observée à N'Djamena (borne basse) est ≈ 0, toutes les saisons.
Trois causes possibles : (a) la méthode d'observation cache la poussière de novembre ; (b) l'émission calculée est trop forte en novembre ;
(c) la poussière émise ne va pas vers N'Djamena, ou passe en altitude.
Données : 5 saisons 2020-21 à 2024-25, tous les jours valides de lien_ndjamena_v2.csv. Novembre est comparé à décembre–mars des mêmes saisons.
E(d) = émission calculée du complexe le jour d. Jour « fort » = E(d) ≥ 75e centile des jours E > 0, toutes saisons et tous mois (un seul seuil).
« Jour de poussière » METAR/ISD = code ww de poussière {06, 07, 08, 09, 30–35}, ou visibilité ≤ 5 km sans pluie ni brouillard, de jour.
Pour N'Djamena, c'est la définition stricte de part_desertique_observee.py (pous_strict | vis_basse).
N0 (description des entrées, sans règle) : vent ERA5 sur Bodélé, part > Ut et swvl1, novembre contre décembre–mars.
N1 (méthode d'observation) : fréquence des jours de poussière METAR à N'Djamena.
  Si en novembre elle est ≥ 1/2 de celle de décembre–mars, ET que la borne basse moyenne de novembre est < 1/4 de celle de décembre–mars
  → la méthode cache la poussière de novembre (cause a).
N2 (source, Faya, indépendant d'ERA5) : part des jours forts avec poussière à Faya le jour même.
  Si en novembre elle est < 1/2 de celle de décembre–mars → l'émission calculée de novembre n'est pas confirmée à la source (cause b).
  Repère : la même part les jours E = 0.
N3 (transport, lu seulement si N2 confirme la source) : part des jours où I2 ≥ son 75e centile (I2 > 0, toutes saisons)
  avec poussière METAR à N'Djamena le lendemain.
  Si en novembre elle est < 1/2 de celle de décembre–mars → le transport calculé est trop favorable en novembre (cause c).
Garde-fou : un rapport n'est conclu que si l'effectif de novembre est ≥ 15 jours. Les intervalles de Wilson à 95 % sont donnés ;
si les intervalles de novembre et de décembre–mars se chevauchent largement, le résultat est dit « fragile ».
Limites connues d'avance : Faya est au Djourab, au nord-est de Bodélé (même vent régional, mais pas les mêmes cases) ;
Faya n'a des mesures que de jour ; le seuil de 75e centile est arbitraire mais fixé ici.
Résultat (scripts/test_novembre.py, synthese/test_novembre.txt, fig_test_novembre.png) :
- N0 : entrées ERA5 normales en novembre. swvl1 ≈ 0,008 (aucune case bloquée) ; part des cases > Ut 0,064 contre 0,117 ;
  novembre 2024 est le plus venteux (0,122).
- N1 : jours de poussière METAR 37 % en novembre contre 73 % (rapport 0,51 ≥ 0,5) ; borne basse 5,3 contre 61,6 µg/m³ (0,09 < 0,25)
  → RÈGLE : la méthode cache la poussière de novembre (cause a). La règle est remplie de justesse (0,51).
- N2 : INDÉTERMINÉ (10 jours forts < 15). Pour la description : poussière à Faya 10/10 les jours forts, 0/27 les jours E = 0
  → aucun signe que l'émission calculée de novembre soit fausse.
- N3 : INDÉTERMINÉ (10 jours). Pour la description : 5/10 contre 94/103. En novembre, la fréquence ne dépend pas de I2 (0,52 quand I2 = 0).
Contrôles APRÈS COUP :
- Le niveau local de novembre repose sur 9 jours clairs seulement (5 saisons), avec un PM2.5 élevé (98 µg/m³), plus que les jours ordinaires (61).
  C'est probablement de la pollution de combustion : le niveau local est trop haut.
- Avec les jours ordinaires comme référence, l'excédent des jours de poussière est de +27 µg/m³ en novembre, contre +80 en décembre–mars.
  La poussière de novembre à N'Djamena existe donc, mais elle est faible ; la méthode en cache une partie, pas tout.
- Les jours de poussière de novembre sont presque tous signalés par un code ww (46/47), pas par la visibilité seule.
Conclusion : le point faible de novembre vient surtout de l'observation (niveau local mal défini), et peut-être du transport (N3 à revoir avec plus de jours).
On ne change pas le schéma. Piste possible, avec une règle écrite avant : un autre niveau local pour novembre, puis refaire le test v2 en le gardant fixe.

### Autre niveau local pour novembre (11/12/2026) — règle écrite AVANT le calcul
Problème : en novembre, le niveau local (hors poussière) repose sur 9 jours clairs en 5 saisons, souvent pollués (PM2.5 98 µg/m³, contre 61 les jours ordinaires).
La borne basse de novembre est donc presque nulle.
Choix (fixé ici) : pour les jours de NOVEMBRE seulement, niveau local = médiane du PM2.5 des jours « ordinaires »
(ni poussière METAR, ni clairs) dans ±15 jours, même saison, s'il y en a au moins 5 ; sinon, médiane des jours ordinaires de novembre, toutes saisons.
Décembre–mars ne change pas. Raison du choix : en décembre–mars, les jours ordinaires (85) et les jours clairs (81) ont presque le même PM2.5,
donc les jours ordinaires sont un substitut raisonnable du niveau sans poussière. Ce choix est guidé par les chiffres vus à l'étape précédente.
On connaît donc d'avance le SENS de l'effet (la borne de novembre va monter), mais pas son lien avec Bodélé.
Variante de sensibilité (fixée aussi ici) : 25e centile du PM2.5 de tous les jours dans ±15 jours, pour novembre seulement.
Elle ne dépend pas du classement METAR.
Calcul : mêmes jours, mêmes E1, N et I2 que lien_ndjamena_v2.csv ; seule la borne basse de novembre change.
Prédictions :
  P1 borne basse moyenne de novembre : de 5,3 à 8–20 µg/m³ ;
  P2 novembre seul, jours de test : Spearman(E1, nouvelle borne) > 0,2 → la méthode était la cause, et la poussière de novembre suit Bodélé ;
     si ≤ 0,2 : relever le niveau ne fait pas apparaître de lien. Novembre reste inexpliqué (transport ou autres sources) et l'ancienne méthode est gardée ;
  P3 règles v2 sur tout le test : E1 > 0,4, partielle > 0,3, I2 > 0,3 toujours tenues ; E1 prévu entre 0,40 et 0,48 ;
  P4 saison 2024-25 : E1 reste < 0,3.
Adoption : le nouveau niveau n'est adopté que si P2 > 0,2 ET si le Spearman E1 sur tout le test ne baisse pas de plus de 0,02.
ATTENTION : c'est une nouvelle analyse sur des jours de test DÉJÀ VUS avec l'ancienne méthode. Ce n'est plus un test indépendant,
et tout gain sera présenté comme tel. La borne haute (méthode à part) n'est pas modifiée.
Résultat (scripts/niveau_local_novembre.py, synthese/niveau_local_novembre.txt, fig_niveau_local_novembre.png) :
- P1 TENUE : borne basse de novembre 5,3 → 11,7 µg/m³ (niveau local médian 79 → 58).
- P2 ÉCHOUÉE : en novembre seul (121 jours de test), le Spearman E1 passe de +0,16 (ancien) à +0,09. La variante 25e centile donne aussi +0,09.
  La poussière en plus que fait apparaître le nouveau niveau ne suit PAS Bodélé (I2 : −0,03).
- P3 TENUE : tout le test, E1 +0,41 → +0,41, partielle +0,39, I2 +0,32 (part via I2 38 %). P4 TENUE : 2024-25 +0,10.
- ADOPTION : NON. L'ancienne méthode est gardée.
CORRECTION de la lecture de N1 (test de novembre) : la méthode cache bien un excédent de PM2.5 en novembre, mais cet excédent n'est pas
de la poussière de Bodélé. En novembre, l'émission existe (Faya, description) mais n'est pas retrouvée à N'Djamena. Les jours « poussière »
de novembre à N'Djamena viennent d'autre chose : autres sources, poussière locale, ou fumées notées comme brume ou poussière. Ce n'est pas tranché.
Novembre reste une limite connue du lien. À écrire dans le rapport : « lien établi de décembre à mars ; en novembre, la poussière de Bodélé
calculée n'est pas retrouvée à N'Djamena, et la cause n'est pas tranchée ».

### Origine de la poussière de novembre à N'Djamena (11/12/2026) — règles écrites AVANT le calcul
Question : les jours « poussière » METAR de novembre à N'Djamena (code ww 06–09, 30–35, ou visibilité ≤ 5 km ; 37 % des jours)
ne suivent pas Bodélé. D'où vient cette poussière ? Trois hypothèses, chacune avec une signature mesurable :
  F — fumées (feux de savane, saison des feux) : CAMS EAC4 à N'Djamena voit peu de poussière et beaucoup d'aérosol non désertique ;
  L — poussière locale (soulevée à la station ou tout près) : codes « soulevée sur place » et vent fort à la station ;
  D — poussière désertique lointaine d'une autre source que Bodélé : CAMS voit de la poussière, et l'air vient du désert sans passer sur Bodélé.
Groupes comparés : jours poussière de novembre (Np), autres jours de novembre (No), jours poussière de décembre–mars (Dp, la référence « poussière de Bodélé »).
Indicateurs :
  - CAMS EAC4 (point de N'Djamena, moyenne du jour sur 8 échéances) : part de poussière = duaod550 / aod550 ; AOD non désertique = aod550 − duaod550 ;
  - METAR de jour (06–18 UTC) : part des jours avec un code « soulevée sur place » {07, 08, 09, 30–35} ; vent moyen de jour à la station (ISD, champ WND) ;
  - rétrotrajectoires 2D de 48 h depuis l'ambassade à 12 UTC (vent ERA5 à 925 hPa ; 850 hPa donné à titre indicatif), pas de 15 min, Heun :
    passage au nord de 16 N (désert) et passage dans la boîte du complexe de Bodélé (15,5–18 N, 14,5–19,5 E).
C0, contrôle des outils (sur Dp) : part de poussière CAMS médiane ≥ 0,6, et au moins 30 % des trajectoires à 925 hPa passent sur Bodélé.
  Un indicateur qui échoue à C0 n'est pas utilisé.
Règles :
  R-F : part de poussière CAMS médiane de Np < 0,5 ET AOD non désertique médiane de Np ≥ 1,5 × celle de No → fumées dominantes ;
  R-L : ≥ 50 % des jours Np ont un code « soulevée sur place » ET vent de jour moyen à la station en Np ≥ celui de No + 1 m/s → poussière locale dominante ;
  R-D : part de poussière CAMS médiane de Np ≥ 0,5 ET ≥ 50 % des trajectoires de Np passées au nord de 16 N ET passage sur Bodélé
        < 1/2 du taux de Dp → autre source désertique dominante.
        (Si le passage sur Bodélé est ≥ 1/2 du taux de Dp, c'est quand même de la poussière de Bodélé, et le défaut est dans le lien E/observation.)
  Une seule règle remplie → cette origine ; plusieurs → mélange ; aucune → origine indéterminée.
Prédiction : mélange ou indéterminé. Part de poussière CAMS de Np entre 0,4 et 0,6 ; R-L échoue (les codes 06, « en suspension », dominent).
Limites : CAMS n'assimile que l'AOD totale, la répartition poussière/fumées vient de son modèle (et CAMS a un biais de −40 % sur le PM2.5 à N'Djamena) ;
  maille CAMS de 0,75° ; codes METAR dépendant de l'observateur ; trajectoires 2D sans mouvement vertical ; aucune donnée de feux (FIRMS) sur le disque.
Résultat (scripts/origine_novembre.py, synthese/origine_novembre.txt, .csv, fig_origine_novembre.png) :
- C0 réussi : CAMS, part de poussière Dp 0,77 ; trajectoires de Dp passées sur Bodélé 0,46.
- R-F (fumées) : NON. Part de poussière de Np 0,71 (≥ 0,5), alors que l'AOD non désertique double (Np/No 1,98).
- R-L (locale) : NON, et nettement. 0 % de codes « soulevée sur place », 98 % de code 06 (en suspension) ; vent à la station non plus fort (−0,2 m/s).
- R-D : branche « Bodélé malgré tout » remplie. Part de poussière 0,71, air venu du nord de 16 N 93 %, passage sur Bodélé 0,45 contre 0,46 en Dp.
  → CONCLUSION FORMELLE (règle écrite avant) : poussière de Bodélé, et le défaut serait dans le lien E / observation.
  (Correction : la première version du script affichait « indéterminé », car elle oubliait cette branche écrite avant.)
CRITIQUE de la règle (faite après coup, à ne pas cacher) : R-D comparait Np à Dp mais pas aux autres jours de novembre (No).
  Or en novembre, l'air passe sur Bodélé à peu près TOUS les jours (No 0,57, plus que Np 0,45), et CAMS voit une part de poussière de 0,80 les jours sans poussière.
  La branche « Bodélé » décrit donc le fond de novembre (Harmattan venu du nord-est), pas ce qui fait la différence les jours de poussière.
  Le verdict formel est peu informatif.
Contrôles APRÈS COUP (CAMS, médianes) :
- Ce qui distingue les jours poussière de novembre : l'AOD non désertique ×1,98 (p = 2e-6) ; l'AOD de poussière seulement ×1,16 (p = 0,07).
  En décembre–mars, c'est l'inverse : poussière ×1,82 (p = 2e-14), non désertique ×1,39.
- En novembre, le PM2.5 suit autant l'AOD non désertique (Spearman 0,38) que la poussière (0,33). En décembre–mars, la poussière domine (0,56 contre 0,24).
- Lecture : en novembre, un fond de poussière désertique est présent presque tous les jours. Les jours que les METAR classent « poussière »
  (code 06, sans code fumée 04) se distinguent surtout par un aérosol NON désertique : probablement des fumées de la saison des feux,
  que les observateurs notent comme brume de poussière. Pas de poussière locale.
Suite possible (règle à écrire avant) : télécharger sur l'ADS l'AOD de matière organique et de carbone suie de CAMS EAC4 (omaod550, bcaod550)
au point de N'Djamena, novembre–mars 2020–2025, et tester les fumées directement, avec en plus un groupe témoin de décembre–mars.

### Test des fumées en novembre avec les espèces CAMS (11/12/2026) — règle écrite AVANT de recevoir les données
Données : CAMS EAC4 au point de N'Djamena (même boîte que cams_periode.py), novembre–mars 2020-21 à 2024-25. AOD à 550 nm de la matière organique (OM),
du carbone suie (BC), des sulfates, des sels marins, de la poussière et totale ; moyenne du jour (8 échéances). Fumées = OM + BC.
Groupes : ceux de origine_novembre.csv (Np, No, Dp, Do ; jour de poussière = code METAR ou visibilité ≤ 5 km).
C0 (données) : la somme des espèces doit être à ± 10 % de l'AOD totale (médiane du rapport). Sinon, on arrête et on cherche pourquoi.
Règle R-F2 (fumées) : AOD fumées médiane de Np ≥ 1,5 × celle de No, ET hausse Np − No des fumées (médianes) ≥ hausse Np − No de la poussière
  → ce qui distingue les jours « poussière » de novembre, ce sont surtout des fumées.
Témoin obligatoire (décembre–mars) : la même règle appliquée à Dp contre Do doit ÉCHOUER (là, la différence doit venir de la poussière).
  Si elle réussit aussi, la hausse des fumées accompagne n'importe quel jour trouble. C'est possible, car CAMS n'assimile que l'AOD totale
  et répartit la correction entre les espèces. Dans ce cas l'indicateur ne distingue rien → conclusion « indéterminé ».
Prédiction : R-F2 réussie en novembre (fumées Np/No ≥ 1,5, hausse des fumées plus forte que celle de la poussière) ; témoin en échec.
Décrit à part, sans règle : Spearman PM2.5 / fumées et PM2.5 / poussière, en novembre et en décembre–mars.
Limites : les fumées de CAMS viennent d'inventaires de feux (GFAS) et de son modèle ; maille 0,75° ; un point.
Résultat (scripts/test_fumees.py, synthese/test_fumees.txt, fig_test_fumees.png ; données donnees/cams_fumees/, script telecharger_cams_fumees.py) :
- C0 : somme des espèces / AOD totale = 1,000. NB : ce contrôle est trivial, CAMS définit l'AOD totale comme la somme. Il vérifie seulement la lecture des fichiers.
- R-F2 novembre REMPLIE : fumées Np/No ×1,88 (p = 7e-6) ; hausse des fumées +0,0161 contre poussière +0,0156.
  La 2e condition est remplie DE JUSTESSE (quasi-égalité).
- Témoin décembre–mars en ÉCHEC, comme prévu : fumées ×1,29, hausse +0,009 contre poussière +0,080.
- CONCLUSION FORMELLE : fumées. Lecture honnête : en novembre, la hausse d'AOD des jours « poussière » se partage à MOITIÉ entre fumées (51 %) et poussière (49 %).
  En décembre–mars, les fumées ne font que 10 % de la hausse. Les jours « poussière » de novembre sont donc un MÉLANGE fumées + poussière,
  alors qu'en décembre–mars ce sont des jours de poussière.
- Description : en novembre, le PM2.5 suit les fumées (+0,38) un peu plus que la poussière (+0,33) ; en décembre–mars, c'est la poussière (+0,56 contre +0,24).
- À noter : dans CAMS, les fumées sont au plus BAS en novembre–janvier (AOD 0,02) et montent en février–mars (0,05–0,09).
  En novembre, ce n'est donc pas un fond de fumées élevé, mais des épisodes ponctuels qui doublent un fond faible.
Conséquence pour le projet : novembre n'est pas un défaut du schéma d'émission. La « poussière » observée y est en partie de la fumée,
et la borne basse ne peut pas l'en séparer. Dans le rapport : lien Bodélé établi de décembre à mars ; novembre exclu ou signalé.
Limites : la répartition entre espèces vient du modèle CAMS (feux GFAS) ; un seul point ; pas de données de feux indépendantes (FIRMS).

## 11/12/2026 — Test sur une saison jamais vue : 2025-26. Schéma FIGÉ et règles écrites AVANT de voir les données de 2025-26
Données disponibles (vérifiées le 11/12) :
- PM2.5 de l'ambassade : ABSENT. La station de N'Djamena disparaît d'AirNow après le 25/03/2025 (arrêt du programme des ambassades
  par le Département d'État en mars 2025 ; d'autres ambassades sont revenues dans AirNow fin 2025–2026, pas N'Djamena). Rien non plus dans les archives OpenAQ.
- NOAA ISD (global-hourly) : s'arrête le 24/08/2025, base remplacée par GHCNh. GHCNh contient N'Djamena (CDI0000FTTJ) et Faya (CDI0000FTTY) pour 2020–2026
  → donnees/ghcnh/. Observation de 2025-26 = METAR seulement (visibilité, codes de temps présent).
- ERA5 2025-26 (surface et 925/850 hPa) : demandé au CDS → era5/saison_2025-26/ (dossier à part, scripts/era5_2025_26.py).
SCHÉMA FIGÉ (identique à lien_ndjamena_v2.py) : carte synthese/carte_sources_1deg_A5fen.npy, Ut = 9,2 m/s, C = 2,74e-11, émission nulle si swvl1 > 0,10 ;
  E1 = émission du complexe de Bodélé de la veille ; N = vent d'axe à 925 hPa à N'Djamena ;
  I2 = trajectoires 2D depuis chaque case source (925 et 850 hPa, 72 h, arrivée < 300 km). Aucun réglage ne sera changé.
Observation (même définition pour TOUTES les saisons, toutes tirées de GHCNh) : METAR de jour (06–18 UTC) à N'Djamena ;
  vis_min = visibilité minimale du jour, hors messages de pluie ou de brouillard ; jour de poussière = code ww {06–09, 30–35} ou visibilité ≤ 5 km hors pluie et brouillard ;
  jour valide si ≥ 6 messages de jour.
Période testée : DÉCEMBRE 2025 – MARS 2026. Novembre est exclu d'avance : en novembre, les jours « poussière » sont pour moitié des fumées
  (test des fumées du 11/12). Novembre 2025 est rapporté à part, sans règle.
Contrôles AVANT le test (sinon arrêt) :
  Q1 GHCNh contre ISD sur la période commune (novembre 2020 – mars 2025, saison sèche) : corrélation de vis_min journalière > 0,9,
     et même classement « jour de poussière » ≥ 90 % des jours ;
  Q2 ERA5 2025-26 : nombre d'échéances attendu (151 jours × 8), pas de doublon, vent et swvl1 dans la plage des 5 saisons.
Règles (2025-26, décembre–mars) :
  T1 Spearman(E1, −vis_min) > 0,25 ;
  T2 partielle de Spearman E1 | N (même observation) > 0,20 (Bodélé apporte une information que le vent d'axe n'a pas) ;
  T3 Spearman(I2, −vis_min) > 0,20.
  Le schéma « tient sur une saison nouvelle » si T1 ET T2 sont tenues ; T3 vient en appui.
  Seuils plus bas que ceux du PM2.5 (0,4 / 0,3 / 0,3), car la visibilité est un indicateur plus bruité (humidité, brume).
  Ils sont fixés ici, sans avoir calculé les valeurs de référence avec cette définition.
Références (calculées APRÈS, avec la même définition GHCNh, sur décembre–mars des 5 saisons connues) : rapportées pour situer 2025-26, mais ce ne sont pas des règles.
Description sans règle : fréquence des jours de poussière selon les tiers de E1 ; Faya (poussière le jour même contre E du jour) ; novembre 2025.
Limite : 1 saison = environ 120 jours, donc un intervalle de confiance d'environ ± 0,18 sur un Spearman. Un échec de justesse ne réfute pas le schéma
  et une réussite de justesse ne le prouve pas. Les deux seront dits tels quels.

## 11/12/2026 — Étape 7 : notre schéma DANS WRF-Chem — fait-il mieux qu'AFWA ? PLAN ET RÈGLES ÉCRITS AVANT (rien n'est lancé)
Demande de l'auteur : préparer le plan et les règles d'une simulation qui dira si le schéma fait mieux que les autres. Projet publié (v1.0.0) inchangé :
ceci est une étape nouvelle du schéma maison.

**Condition préalable.** Seulement si le test 2025-26 réussit (T1 ET T2, règles de la section précédente). Sinon : pas de simulation, on écrit pourquoi.

**Mêmes conditions que les autres schémas (seule l'émission change).**
- Fenêtres : celles où AFWA a déjà tourné, avec les mêmes dates et 3 jours de mise en route :
  F1 2020-21 propre (06–19/01/2021), F2 2020-21 poussière (18–31/03/2021), F3 2021-22 propre (19/12/2021–01/01/2022).
- F5 (2022-23 propre, test 2) est EXCLUE : elle a servi à construire notre carte (jeu A = F4, F5, F6, F8, F10) → test non indépendant.
  F1, F2, F3 appartiennent au jeu B : jamais utilisées pour la carte ni pour le seuil du jeu A.
- Réserve écrite : les passages MODIS de F1–F3 entrent dans C « toutes fenêtres » (2,74e-11). C des seules fenêtres de la carte = 2,5e-11 (×0,91) ;
  la poussière étant un traceur linéaire, ce cas est donné exactement par mise à l'échelle, en sensibilité.
- Même météo et même configuration que la v3 : ERA5, 27/9 km (2 domaines), MYNN, Noah, chem_opt=300 sans émissions humaines (expérience A),
  dépôt sec, dust_veg=1, SMOIS corrigé, aer_ra_feedback=0, bords et état initial de poussière nuls, pas de rappel du vent.
- Mêmes juges, mêmes scripts : batterie v1 (critères 1–7), critère 8 (fond / épisodes), critère 9 (fourchette observée, PM2.5 aérodynamique).
- Références déjà calculées : AFWA d'origine = v2 sur F1, F2, F3 ; AFWA β LeGrand + poids SEVIRI recalé = v3 sur F2 seulement.
  GOCART n'a jamais été simulé (seulement hors ligne) → la comparaison porte sur AFWA, pas sur GOCART.

**Ce qui change (une seule chose : la routine d'émission).**
- Copie ~/WRF/WRF-Chem-beta → ~/WRF/WRF-Chem-maison ; original et beta intacts ; changement limité à source_dust (module_gocart_dust_afwa.F).
- Flux (kg m⁻² s⁻¹) = C × S × U³(1 + Ut/U)(1 − Ut²/U²) si U > Ut ET SMOIS couche 1 ≤ 0,10 ; sinon 0. U = vent 10 m de WRF.
  Plus de β, d'argile, de u*, de γ. C passé par dust_alpha (= C / 1e-11 = 2,74) pour garder la trace dans la namelist.
- S = carte_sources_1deg_A5fen.npy (10–23 N, 3–26 E, 1°) : valeur de la case de 1° contenant le centre de la maille WRF ; S = 0 hors de la carte.
  Écrite dans EROD (classe 1 = S, classes 2–3 = 0) de wrfinput d01 et d02 après real.exe (même méthode qu'appliquer_erod_seviri.py).
- Répartition en 5 classes de taille : celle d’AFWA (Kok 2010), inchangée → on ne change que le total et l'emplacement.
- Seuil Ut pour le vent de WRF (le 9,2 m/s est calé sur ERA5) : sur la simulation F5 existante (fenêtre de la carte, pas de test),
  mailles d01 du complexe de Bodélé où S > 0, toutes les 3 h : p = part des U10 ERA5 ≤ 9,2 ; Ut_WRF = quantile p des U10 WRF.
  Si |Ut_WRF − 9,2| ≤ 0,3 m/s → 9,2 gardé. Même Ut sur d01 et d02. C n'est PAS recalé sur les fenêtres de test.

**Contrôles AVANT toute fenêtre (si l'un échoue : rien n'est lancé, on corrige le code).**
- K1 code : essai de 6 h ; TOT_EDUST de WRF = formule Python appliquée aux U10 / SMOIS de ces mêmes sorties, à 2 % près sur le d01.
- K2 végétation : dust_veg=1 retire < 5 % de notre émission (sinon écrit et justifié avant de lancer).
- K3 disque : ≥ 45 Go libres (≈ 13 Go par fenêtre ; 83 Go libres le 11/12).

**Ordre et coût.** Recompilation de chem (≈ 1 h) → K1–K3 → F2 (≈ 12,5 h) → F1 → F3. Environ 40 h au total, une fenêtre à la fois, mêmes gardiens qu'en v3.

**Verdict « fait-il mieux qu'AFWA ? » (règles figées).** Écart à MODIS mesuré par |log(WRF / MODIS)|, mêmes passages et pixels.
- M1 sources : contraste Bodélé / Djourab et Bodélé / Kanem plus proche de MODIS que la v2 sur au moins 2 des 3 fenêtres.
- M2 colonne en saison propre : |log(WRF / MODIS)| au-dessus de N'Djamena plus petit que la v2 sur F1 ET F3 (v2 : ×2,65 et ×1,96).
- M3 critère 9 : fourchette WRF recoupe la fourchette observée sur F1, F2 ET F3 (v2 : F1 oui, F2 oui par un bord, F3 non).
- M4 temps : corrélation journalière avec le BAM pas plus basse que la v2 de plus de 0,05 sur F2 et F3 (v2 : 0,82 ; 0,85).
- MIEUX qu'AFWA si M2 ET M3 sont tenus ET M4 n'est pas violé ; PIRE si le critère 9 échoue sur une fenêtre où la v2 passait, ou si M2
  est plus mauvais sur les deux fenêtres propres ; PAREIL sinon. M1 est rapporté à part, car il est en partie acquis par construction (carte SEVIRI).
- Deux lectures, toutes deux rapportées : (a) chaque schéma à sa propre amplitude (nous : C figé) ; (b) à amplitude égale, chaque simulation
  ramenée à la règle B (c = AOD MODIS / AOD WRF sur 13–20 N, 10–24 E hors N'Djamena ± 1,5°) : compare la FORME seulement. Le verdict
  est donné sur (a) ; (b) dit si une différence vient de l'amplitude ou de la répartition.

**Échecs ATTENDUS, écrits avant (ne comptent pas dans le verdict mais seront vérifiés).**
- F2, jours de brume (18–23/03) : le fond restera trop bas (bords nuls ; carte arrêtée à 26 E, sources de l'est du Tchad et du Soudan
  absentes) → critère 8 « fond » probablement en échec, comme v2 et v3.
- Pics de nuit (couche limite nocturne) : non corrigés par l'émission.
- Si ces deux défauts restent et que M2 et M3 sont tenus, la conclusion sera : l'émission est corrigée, le fond régional et la nuit restent.

## 11/12/2026 après-midi — Étape 7, préparation (aucune simulation lancée)
- **Seuil pour WRF (règle ci-dessus, seuil_wrf.py, synthese/seuil_wrf.txt)** : F5, 112 pas de 3 h, 221 mailles d01 / 210 points ERA5 du complexe.
  U10 moyen ERA5 6,07 / WRF 5,43 m/s, mais 90e centile 8,21 / 8,61 : WRF a moins de vent en moyenne et PLUS dans les fortes valeurs
  (cohérent avec le vent WRF trop fort à Faya les jours de vent). Dépassement de 9,2 m/s dans ERA5 : 3,7 % ; quantile WRF correspondant
  9,90 m/s → écart 0,70 > 0,3 → **Ut_WRF = 9,9 m/s**. Réserve : calé sur une fenêtre propre, donc sur la queue de la distribution
  (peu d'épisodes de vent fort) ; incertitude non chiffrée.
- **~/WRF/WRF-Chem-maison** : copie de WRF-Chem-beta, une seule routine changée (source_dust_maison), compilée le 11/12 à 15h45, symbole
  vérifié dans wrf.exe. Détails : LISEZMOI_MAISON.txt.
- **Amendement daté, écrit AVANT tout calcul** : le contrôle K2 couvre TOUS les masques d'AFWA gardés dans le code (végétation, rugosité > 0,2 m,
  types de sol 15/16/18, neige), pas seulement dust_veg. S'ils retirent ≥ 5 % de S × aire sur le domaine, ils seront retirés du code
  (notre schéma Python ne les a pas) AVANT de lancer, et c'est écrit.
- Reste à faire avant la première fenêtre : écrire S dans EROD (après real.exe), K1 (essai de 6 h), K2, K3.
- **K2 fait (controle_k2_masques.py, synthese/controle_k2_masques.txt)** sur les wrfinput v2 de F1, F2, F3. Part de S × aire retirée par les
  masques d'AFWA : d01 30–31 % (végétation VEGFRA ≥ 5 % : 28 % ; sol 15/16/18 : 1,3 % ; rugosité, borne haute tirée de LU_INDEX et
  VEGPARM.TBL car ZNT n'est dans aucune sortie : 0,2 %) ; d02 20 % (végétation 17 %). ≥ 5 % → **masques retirés du code** (règle).
  Le masque d'eau (XLAND), qui n'était pas dans la liste de l'amendement, reste : 1,5 % (d01) à 2,8 % (d02) de S × aire, sur le lac Tchad.
  Recompilé le 11/12 à 15h57.
- **Deux points vérifiés en route, à respecter en écrivant EROD** : (1) la carte a 8 cases vides (NaN : 13,5–14,5 N 22,5–24,5 E et
  20,5–21,5 N 17,5–18,5 E) que le schéma figé met à 0 (nan_to_num) ; (2) le schéma figé NORMALISE S (division par la moyenne des valeurs > 0
  sur la grille ERA5) : c'est sur ce S normalisé que C a été calé → EROD doit recevoir ce même S, sinon C serait faux.
  Le contrôle K1 (essai de 6 h, accord WRF / formule à 2 % près) vérifiera la formule ; un contrôle de plus est ajouté AVANT tout calcul :
  K1b, émission totale du complexe de Bodélé dans WRF ≈ celle du schéma Python appliqué au même vent WRF (même S, même C), à 2 % près.
- **11/12 16h25 — préparation F2 : K1 RÉUSSI, K1b INDÉTERMINÉ.** Essai de 6 h (181 sorties d01, une par pas de 120 s) : émission de WRF
  = formule recalculée avec EROD à −0,00 % (U10 du même pas ; +1,80 % avec le pas précédent, diagnostic) ; émission sur 71 pas, hors
  Bodélé seulement ; carte : |S indépendant − EROD| ≤ 1,9e-7 sur terre ; rien hors terre. Aucune émission à Bodélé pendant ces 6 h :
  vent ERA5 maximal du complexe 4,8–6,0 m/s jusqu'au 15/03 21 h, seuil dépassé seulement à partir du 16/03 00 h. Même situation prévisible
  pour F1 (maximum ERA5 8,5 m/s pendant 36 h) ; F3 a 10–13 m/s dès le départ.
- **Amendement daté de K1b (écrit APRÈS ce résultat indéterminé, AVANT tout autre calcul ; il ne touche à aucun critère de jugement du
  schéma, seulement au contrôle du code)** : K1b vérifie que la carte écrite dans WRF est celle du schéma figé. Comme K1 prouve que WRF
  calcule exactement C × EROD × Q(U10), l'égalité EROD = S indépendant (écart max < 1e-5 sur terre) suffit à le prouver là où Bodélé
  n'émet pas pendant l'essai. Règle : K1b « par l'émission » (2 %) quand Bodélé émet pendant l'essai ; sinon K1b « par la carte »,
  accepté seulement si K1 est réussi. K1b par l'émission doit être réussi sur AU MOINS UNE fenêtre (attendu : F3) avant tout feu vert.
  Raison de ne pas allonger l'essai de F2 : il faudrait ~30 h avec une sortie toutes les 2 min (~17 Go).
- **11/12 16h55 — préparation : F2 prête ; F1 : aucune émission nulle part pendant l'essai** (fenêtre propre, vent calme : WRF = formule = 0
  exactement sur les 180 pas) → K1 indéterminé. **Amendement n° 2 (écrit après ce résultat, avant tout autre calcul ; contrôle du code
  seulement)** : le code est le MÊME wrf.exe pour toutes les fenêtres ; K1 réussi avec émission sur F2 le prouve. Une fenêtre sans aucune
  émission pendant l'essai (WRF = formule = 0) est acceptée par K1 de F2, si sa carte est vérifiée (K1b par la carte : 1,9e-7). F1 : prête.
  La garde reste : K1b « par l'émission » doit réussir sur F3 avant tout feu vert.
- La chaîne saute désormais les fenêtres déjà prêtes (pret.txt) : pas de nouvel essai ; avec --feu-vert, elle passe directement au calcul.
- **11/12 17h09 — F3 : K1 RÉUSSI (−0,45 % ; +0,08 % avec le vent du pas précédent), K1b « par l'émission » ÉCHEC — cause trouvée : test
  mal posé, pas le code.** feedback = 1 : dans l'emprise du d02, les champs de sortie du d01 (vent compris) sont remplacés par ceux du d02,
  alors que l'émission du d01 a été calculée avec le vent du d01 avant ce remplacement. Hors de l'emprise du d02 : WRF 1,390e-4 = formule
  1,390e-4. Dans l'emprise : 7,1e-7 contre 1,3e-6. Bodélé : 210 mailles sur 231 dans le d02 ; la formule n'y « émet » qu'au dernier pas
  (vent 9,98 m/s, juste au-dessus de 9,9), WRF 0.
- **Conséquence physique à retenir** : avec feedback = 1, la poussière de Bodélé vient surtout du d02 (9 km), dont le vent n'a pas servi
  au calage de Ut (fait sur d01). La règle « même Ut sur d01 et d02 » reste (écrite avant) ; le vent du d02 à Bodélé sera RAPPORTÉ en limite.
- **Amendement n° 3 (écrit avant le calcul ; contrôle du code seulement)** : K1 et K1b refaits sur le d02, où Bodélé est calculée :
  essai de 6 h de F3, sorties d02 toutes les 2 min (pas de la chimie), même formule, même critère 2 % (domaine d02 et Bodélé dans le d02).
- **11/12 17h25 — K1 sur d02 avec sorties toutes les 2 min : ÉCHEC (−7,95 % ; Bodélé +12 %), cause trouvée dans le code de WRF-Chem** :
  emissions_driver est appelé à CHAQUE pas du modèle avec grid%dt (chem_driver.F l. 818, aucune condition do_chemstep), soit 40 s sur le
  d02 (120 s sur le d01, d'où l'accord exact). Entre deux sorties de 2 min, il y a 3 émissions avec 3 vents différents ; le contrôle n'en
  voyait qu'un (vent du même pas −8 %, du pas précédent +31 % : le vrai est entre les deux), et l'émission n'a lieu qu'à 16 sorties, près du
  seuil, où Q est très sensible au vent. Test refait tel qu'il devait l'être : sorties d02 toutes les 40 s (history_interval_s), dt = 40 s,
  même critère 2 %. (Le contrôle et son résultat à 2 min sont gardés : synthese/controle_k1_F3_d02_sorties_2min.txt.)
- **11/12 17h30 — K1 / K1b sur d02, sorties toutes les 40 s, lecture des 130 premières sorties (00:00–01:26, essai en cours)** :
  d02 WRF 3,897e-6 = formule 3,897e-6 (−0,00 %) ; Bodélé (S recalculé indépendamment) −0,00 % ; maille par maille : 89 mailles-pas
  émettent dans WRF ET dans la formule, rapport 0,9997–1,0002. → **K1 et K1b « par l'émission » RÉUSSIS sur d02.** Le −7,95 % était dû au
  contrôle (une émission sur trois vue), pas au code. Résultat complet sur 6 h à la fin de l'essai.
- **11/12 17h38 — essai complet de 6 h, d02 toutes les 40 s (541 sorties)** : d02 WRF 2,394e-5 = formule 2,394e-5 (−0,00 %) ; Bodélé 4,721e-6
  = 4,721e-6 (−0,00 %) ; 44 pas avec émission. **K1 et K1b « par l'émission » RÉUSSIS.** La garde est levée : F2, F1, F3 sont prêtes
  (pret.txt) ; seul manque le feu vert du test 2025-26. Sorties d'essai effacées (synthese/controle_k1_F3_d02_40s.txt gardé).

## 11/12/2026 soir — Nettoyage du disque
Sorties supprimées :
runs_v2/2021-22_poussiere (F4 incomplète) ; tests/essai_smois, tests/essai_beta ; runs/ (v1) ; runs_v3/2020-21_poussiere/wrf_nudging ;
ndjamena_chem_test : wrf*, gfs, met_em*, era5*, wps_era5, intermediaire, wps/FILE:* et GRIBFILE.*.
Gardés : ndjamena_chem_test/wps/geo_em*, scripts/ (extraire_serie.py), figures ; runs_v2 F1/F2/F3 ;
runs_v3 F2 (wrf, met_em) ; runs_maison ; tests F5 (A300, _veg, _veg_bodele). Conséquence : les figures des premiers tests
(figure_*_test.py, figure_rappel.py) et du nudging ne peuvent plus être refaites sans recalcul ; leurs conclusions restent écrites ici.

## 11/12/2026 soir — RÉSULTAT du test sur la saison jamais vue 2025-26 (lien_2025_26.py, synthese/lien_2025_26.txt, fig_lien_2025_26.png)
ERA5 surface reçu à 18h25 (3 624 champs, 1 208 échéances, complet). Correction AVANT le résultat : ghcnh_jour.code() plantait sur une
colonne de codes entièrement vide (Faya, partie descriptive) → lecture robuste, sans effet sur N'Djamena.
- **Q2 : ÉCHEC au sens strict de la règle écrite** (« vent et swvl1 dans la plage des 5 saisons ») : Umax Bodélé 7,76 (8,16–8,91) ;
  part > Ut 0,071 (0,082–0,133) ; swvl1 0,0039 (0,006–0,008). Échéances 1 208, 0 doublon.
- **Enquête (APRÈS COUP, descriptive, enquete_q2.py, synthese/enquete_q2.txt)** : grilles, zone et unités identiques aux 5 saisons ; swvl1 à
  8 N 18 E normal (0,187) → pas d'erreur de données. La saison est plus calme dans ERA5 CHAQUE mois (Umax 7,4–8,1 contre 7,3–9,7) ; le vent
  mesuré à N'Djamena va dans le même sens (3,94 m/s de jour, le plus faible des 7 saisons) ; Faya dit l'inverse (8,82, record) mais sa série
  monte régulièrement (6,2 → 8,8 → 10,2) : changement d'instrument ou de relevé probable, non vérifié. swvl1 du désert plus bas : sans effet
  (seuil 0,10 jamais approché). Lecture : Q2 a rempli son but (pas de données corrompues), mais la règle telle qu'écrite échoue ; c'est écrit.
- **T1 +0,31 (> 0,25) TENUE ; T2 +0,29 (> 0,20) TENUE ; T3 +0,34 (> 0,20) TENUE** sur 116 jours de décembre–mars.
  Règle écrite avant : « le schéma tient si T1 ET T2 » → **LE SCHÉMA TIENT SUR UNE SAISON NOUVELLE**, sous la réserve Q2 ci-dessus.
- Description : intervalle 95 % de T1 +0,12 à +0,48 (une saison : incertitude ±0,18 comme prévu) ; références GHCNh déc–mars T1 : 2020-21
  +0,40, 2021-22 +0,63, 2022-23 +0,55, 2023-24 +0,43, 2024-25 +0,17, 5 saisons +0,46 → 2025-26 dans le bas de la fourchette, au-dessus de
  2024-25 ; N seul +0,12 (le vent d'axe n'explique presque rien cette saison, Bodélé si). Novembre 2025 (sans règle) +0,13.
- Figure : les baisses de visibilité les plus fortes (10–15/01, 17–25/02, début mars) suivent les pics d'émission de la veille ; entre les
  épisodes, la visibilité reste à 4–6 km sans émission de Bodélé (fond régional). Le « jour de poussière METAR » binaire est saturé
  (79–97 % des jours dans chaque tiers de E1) : il ne discrimine plus en 2025-26 ; les règles utilisent la visibilité continue, pas lui.
- Conséquence pour l'étape 7 : la condition préalable (T1 ET T2) est remplie ; feu vert à demander à l'auteur, avec la réserve Q2.
- **11/12/2026 18h28 — FEU VERT de l'auteur** : chaîne maison lancée détachée (enchainer_maison.py --feu-vert, setsid +
  systemd-inhibit ; journal runs_maison/journal.log). Ordre F2 → F1 → F3, ≈ 12,5 h chacune ; batterie + critères 8 et 9 après chaque
  fenêtre ; verdict M1–M4 contre la v2 (et la v3 sur F2) selon les règles du 11/12, à calculer quand les trois sont finies.
- **12/12 ~01h — F2 en cours, jours 15–23/03 regardés avec les autres satellites (APRÈS COUP, descriptif)** : MODIS Deep Blue (Terra/Aqua)
  au-dessus de Bodélé 0,76 / 0,39 / 0,68 / 0,30 / 0,51 / 0,44 (18→23/03 ; pas de données 15–17/03, nuages), puis 2,0–2,75 du 24 au 29/03 ;
  Djourab 1,11 le 23/03 (6 débuts SEVIRI ce jour-là) ; est du Tchad 0,25–0,57 ; N'Djamena 0,30–0,48. CAMS poussière Bodélé 0,47–0,60 les
  16–18/03, 0,22–0,37 ensuite. **CORRECTION d'une lecture antérieure** (« Bodélé n'émettait pas du 15 au 23/03 ») : notre schéma émet
  les 16–18/03 (vent ERA5 13,2 / 11,7 / 11,8 m/s ; même chronologie avec ERA5 et dans WRF), SEVIRI n'y voit aucun début mais ces jours
  sont nuageux (MODIS vide) → débuts probablement cachés. Ce qui reste vrai : 19–23/03 calmes, émission quasi nulle, AOD de fond 0,3–0,5.

## 12/12/2026 — Notre carte des sources contre des cartes faites SANS SEVIRI (demande de l'auteur) — RÈGLES ÉCRITES AVANT
But : vérifier la carte SEVIRI (carte_sources_1deg_A5fen.npy) avec une source indépendante. Script : carte_modis_independante.py.
- **Carte MODIS** : AOD Deep Blue (Terra ≈ 09h30 + Aqua ≈ 12h30, images GIBS 0,05°, 3–25 N / 3–29 E), tous les jours de décembre à mars,
  2020-21 → 2024-25 (mêmes saisons que le schéma). Pour chaque case de 1° (10–23 N, 3–26 E) : fréquence = nombre de pixels-passages avec
  AOD ≥ 0,5 / nombre de pixels-passages valides (non nuageux) ; case retenue si ≥ 50 passages valides par pixel en moyenne.
  Sensibilité : seuil 0,2 (celui de Ginoux et al. 2012), rapporté sans règle.
- **Carte de Parajuli & Zender (2017)** (SSM, apport de sédiments d'origine hydrologique, sans satellite de poussière) : moyenne par case,
  comparée en DESCRIPTION (pas de règle : ce n'est pas une observation de poussière).
- Cases comparées : celles retenues dans les deux cartes.
- **R1** Spearman(notre fréquence, fréquence MODIS ≥ 0,5) > 0,4 ;
  **R2** les cases de Bodélé (16,3–17,7 N ; 16,5–19 E) sont dans les 10 % les plus hautes de la carte MODIS ;
  **R3** les cases du Djourab (17,8–20 N ; 17–21 E) sont sous la médiane MODIS.
  Verdict : carte CONFIRMÉE par un satellite indépendant si R1, R2 et R3 ; PARTIELLEMENT si R1 seule ; NON CONFIRMÉE sinon.
- Attendu (écrit avant) : MODIS voit la poussière PRÉSENTE (transportée comprise), une fois ou deux par jour → son maximum peut être
  déplacé au sud-ouest de Bodélé (bande du trajet, Kanem, lac Tchad) ; et Deep Blue manque souvent les panaches très épais au-dessus de
  Bodélé (pixels vides) → sous-estimation possible à Bodélé. Si R2 échoue avec un maximum MODIS au sud-ouest, ce sera lu comme du
  transport, pas comme une faute de notre carte — mais R2 restera ÉCHOUÉE dans le verdict.
- Remarque de l'auteur (notée) : les mesures au sol (BAM de l'ambassade, METAR de l'aéroport) n'ont pas le défaut des nuages et restent les
  juges principaux du lien avec N'Djamena (T1–T3, critère 9) ; les satellites servent là où il n'y a pas de station (zones sources).
- **12/12 — Accord entre les deux mesures au sol (description, demande de l'auteur)** : PM2.5 de l'ambassade (moyenne de jour 06–18 UTC,
  ≥ 6 h) contre visibilité minimale de l'aéroport (GHCNh, ≥ 6 METAR de jour), décembre–mars 2020-21 → 2024-25, 552 jours :
  Spearman +0,55 (par saison +0,63 / +0,75 / +0,59 / +0,44 / +0,51) ; quart le plus pollué : visibilité médiane 3,5 km contre 6,0 km
  pour le quart le moins pollué ; jours de poussière METAR : PM2.5 médian 124 contre 77 µg/m³ (mais 79 % des jours sont « poussière »).
  Lecture : deux instruments au sol, à quelques km l'un de l'autre, sur le même air, s'accordent à +0,55 ; notre émission de Bodélé
  (600 km) atteint +0,46 avec la visibilité (5 saisons) → ordre de grandeur du plafond qu'on peut espérer avec ces observations.
- **12/12 01h15 — RÉSULTAT (carte_modis_independante.py, synthese/carte_modis_independante.txt, fig_carte_modis_independante.png)** :
  1 212 images MODIS (606 jours × 2), 291 cases communes. Décodage remplacé par une version vectorisée, vérifiée identique à
  modis_gibs.lire AVANT le calcul (la première version, trop lente, a été arrêtée sans résultat).
  R1 Spearman +0,37 (règle > 0,4) → NON ; AOD ≥ 0,2 : +0,31. R2 → NON : cases de Bodélé de rang 1, 5, 57, 61, 78, 103 sur 291 (2 sur 6 dans
  les 10 % du haut). R3 → OUI : Djourab rang 198–276 (fréquence 1,7–5,9 % contre médiane 9,2 %).
  **VERDICT (règle) : carte NON CONFIRMÉE par MODIS.** Parajuli (description) : +0,40 ; Bodélé 0,39, Djourab 0,27, médiane 0,26.
- **Lecture APRÈS COUP (descriptive)** : les 3 cases les plus fortes de notre carte (16,5 N ; 15,5–17,5 E) sont les cases 1, 2 et 5 de MODIS ;
  le Djourab est faible dans les deux (le point qui corrigeait AFWA est confirmé). Le désaccord vient de cases où MODIS voit beaucoup
  d'AOD et SEVIRI aucun début : (a) sud-ouest 10–12 N (Nigeria, Niger) = fumées de feux de décembre–janvier (Deep Blue ne sépare pas
  poussière et fumée) — au nord de 14 N seulement, Spearman +0,58 ; (b) ouest de Bodélé, 16,5–18,5 N ; 11,5–13,5 E (Termit / Agadem, Niger) :
  MODIS 46–57 %, notre carte 0 — soit du transport du panache vers l'ouest, soit des sources que SEVIRI ne voit pas : NON TRANCHÉ.

## 12/12/2026 07h — Étape 7, F2 (poussière, 18–31/03/2021) avec NOTRE schéma : résultat
WRF fini en 12,66 h. Batterie : 1 ✓ ; 2 ✓ (contraste Bodélé/Kanem WRF ×0,71, MODIS ×1,10) ; 3 ✓ (gradient WRF ÷14,8, MODIS ÷3,5) ;
**4 ✗ colonne N'Djamena ×0,02** ; 5 ✓ (×0,04) ; **6 ✓ r journalier 0,83** (v2 0,82 ; v3 0,64) ; 7 ✓. Critère 8 ✗ (fond ×0,00, épisodes ×0,06).
**Critère 9 ✗ : 1,7 / 2,1 / 2,8 % contre 55–80 % observé.** v2 : 38 / 48 / 65 (recoupe) ; v3 : 73 / 92 / 124 (recoupe).
- **Diagnostic (après coup)** : (1) le code n'est pas en cause : émission WRF 18–31/03 = 2,19 Tg (complexe 1,53), même formule sur ERA5
  = 2,32 Tg (complexe 1,84) ; vent WRF au complexe : moyenne 6,2 contre 6,8 (ERA5), 90e centile 11,0 contre 11,0 ; maxima journaliers
  WRF plus forts pendant la tempête (17–18 contre 15–16 m/s). (2) **AOD au-dessus de Bodélé, mêmes passages MODIS (24)** : MODIS 1,32 ;
  maison 0,11 (×0,09) ; v2 1,98 (×1,51) ; v3 4,43 (×3,36). Bande 14–16 N : ×0,15 / ×0,77 / ×3,56. N'Djamena : ×0,03 / ×1,35 / ×1,46.
  → **l'amplitude C (bilan de masse MODIS, étape 5) est environ 10 fois trop faible POUR WRF, dès la source** ; le manque grandit jusqu'à
  N'Djamena (fond régional absent : bords nuls, pas de sources à l'est). AFWA v2 émettait ≈ 60 Tg sur F2 (dont 1,7 à Bodélé) : notre
  émission de Bodélé (1,5 Tg) est du même ordre que celle d'AFWA à Bodélé ; c'est tout le reste qui manque.
  Hypothèses NON vérifiées sur C : conversion AOD → masse (MEE 0,6) incohérente avec la distribution en taille de WRF (grosses classes,
  peu d'AOD par kg, dépôt rapide) ; bilan NET (émission − dépôt dans la boîte) ; calage sur des journées moyennes (panaches épais exclus).
- **Lecture (b), à amplitude égale (règle B : c = AOD MODIS / AOD WRF, 13–20 N, 10–24 E hors N'Djamena)** : c maison 21,3 (CAMS 12,4) ;
  v2 0,641 ; v3 0,651. Critère 9 ramené : **maison 36 / 45 / 61 % (recoupe 55–80 par un bord)** ; v2 24 / 31 / 41 % (en dessous) ;
  v3 47 / 60 / 81 % (central dedans). → à amplitude égale, la FORME de notre schéma fait mieux qu'AFWA d'origine (v2) et un peu moins bien
  que la v3 ; sa chronologie est la meilleure des trois (r 0,83).
- **Verdict selon la règle (lecture a, écrite avant)** : le critère 9 échoue sur F2 alors que la v2 passait → **PIRE qu'AFWA**, déjà acquis
  quelles que soient F1 et F3. La cause est l'amplitude C, pas la répartition ni la chronologie. Règle maintenue : C n'est PAS recalé sur
  les fenêtres de test. F1 (lancée 07h09) et F3 continuent pour la lecture (b) en saison propre (là où AFWA échouait : colonne ×2–3).

## 12/12/2026 matin — Pourquoi C est trop faible ? TEST DU JUMEAU (règles écrites AVANT le calcul) — jumeau_bilan.py
Idée : appliquer EXACTEMENT la méthode de l'étape 5 (bilan net sortant de la boîte 15,5–18 N ; 14,5–19,5 E, masse = AOD / 0,6 m²/g,
vent = moyenne 925/850/700 hPa, régression par l'origine du flux sur E(t)) aux sorties de WRF (F2 maison), où l'émission vraie est connue :
C_vrai = 2,74e-11 × E_WRF(t) (formule vérifiée par K1). Fait déjà établi (calcul de Mie, aod_poussiere.py) : la poussière ÉMISE par WRF
a une MEE de 0,453 m²/g (bacs 2,50 / 0,48 / 0,28 / 0,15 / 0,08 ; fractions de Kok 0,107 / 0,101 / 0,208 / 0,482 / 0,102) → la conversion
AOD → masse n'explique au plus qu'un facteur ≈ 1,3.
- **J1** R = C_apparent / C_vrai, aux heures des passages MODIS (09 et 12 UTC), MEE 0,6. Si R ≤ 0,5, la méthode sous-estime d'un facteur 1/R
  et le C corrigé candidat est C_MODIS / R. Sensibilité : toutes les sorties de 3 h.
- **Décomposition (description)** : même bilan avec la masse VRAIE de la colonne (5 bacs) au lieu de AOD/0,6 → R_masse ; R / R_masse =
  part due à la conversion optique ; R_masse = part due au bilan net (dépôt dans la boîte, retard émission → sortie, heure des passages).
- Prédiction : R entre 0,05 et 0,3.
- Garde : F2 est une fenêtre de test → un C corrigé ne pourra PAS être jugé sur F2. La correction ne sera proposée que si R est stable
  (à un facteur 1,5 près) sur F2 et F1 (puis F3) ; et elle serait jugée sur des fenêtres non utilisées pour la calculer.
- **RÉSULTAT J1 (F2, jumeau_bilan.py, runs_maison/2020-21_poussiere/wrf/jumeau_bilan.txt)** : 28 instants 09/12 UTC (20 avec émission) :
  C_apparent 5,69e-12 contre C_vrai 2,74e-11 → **R = 0,21 : la méthode du bilan sous-estime l'émission d'un facteur 4,8** (toutes les 3 h :
  R 0,21). Masse vraie au lieu de AOD/0,6 : R_masse 0,26 → la conversion optique ne compte que pour ×1,25 (MEE effective dans la boîte
  0,51 m²/g) ; l'essentiel (×3,9) vient du bilan NET : sur 0,111 Tg/j émis par le complexe, seuls 0,049 Tg/j en sortent (dépôt des grosses
  classes dans la boîte, poussière qui reste). Prédiction (0,05–0,3) : tenue. C corrigé candidat = 1,32e-10.
  Limites : avec feedback = 1, le vent de sortie du d01 dans le nid est celui du d02 (E calculé avec ce vent, approximation) ; R dépend du
  dépôt de WRF, peut-être trop fort pour les grosses classes ; avec C ×4,8, le maximum journalier de l'étape 5 deviendrait ≈ 3,6 Tg/j
  (BoDEx : 1,2 ± 0,5 Tg/j pour un fort épisode) → la correction n'est pas forcément entièrement « réelle ».
- **Ce que J1 n'explique pas** : la règle B demandait ×21 (régional) et l'AOD au-dessus de Bodélé était ×0,09 (×11). J1 en explique ×4,8 ;
  le reste (×2–4) est vraisemblablement de la poussière qui n'existe pas du tout dans la simulation : bords nuls (rien n'entre du nord ni
  de l'est) et sources hors de notre carte (Libye, Tibesti, est du Tchad, ouest de Bodélé vu par MODIS). Non chiffré séparément.
- Suite selon la garde : R doit être recalculé sur F1 (fin vers 19–20 h) puis F3 ; correction proposée seulement si R stable à ×1,5 près.

## 12/12/2026 soir — D'OÙ VIENT la poussière OBSERVÉE à N'Djamena ? (sans WRF, sans C) — RÈGLES ÉCRITES AVANT — origine_poussiere_observee.py
Demande de l'auteur. Quantité : poussière observée par jour (borne basse desert_large, borne haute desert_haut ; BAM + METAR,
part_desertique_observee_jours.csv / borne_haute_observee_jours.csv), 5 saisons. Période principale : décembre–mars (novembre à part : fumées).
- Rétrotrajectoires 2D isobares depuis N'Djamena (12,13 N ; 15,06 E), 72 h, vents ERA5 (era5/saisons_seches, mêmes que I2), Heun, pas 15 min ;
  lâchers 06, 09, 12, 15 UTC ; 925 hPa (principal), 850 hPa (sensibilité).
- Classe de chaque trajectoire, dans cet ordre :
  « Bodélé » = passe dans la boîte du complexe (15,5–18 N ; 14,5–19,5 E) en 72 h ;
  « stagnant » = reste à < 300 km de N'Djamena pendant 72 h ;
  sinon selon la position à −72 h (ou au dernier point dans la grille) : « Est » si lon ≥ 19 E ; « Nord » si lat ≥ 15 N et lon < 19 E ;
  « Sud-Ouest » sinon.
- Chaque jour : poids de chaque classe = part des 4 lâchers ; poussière du jour répartie selon ces poids ; somme par classe → part de la
  poussière observée par origine (borne basse et borne haute). Moyenne journalière par classe sur les jours où une classe a ≥ 3 lâchers sur 4.
  Classe « Bodélé » coupée en deux : émission de Bodélé de la veille E1 > 0 ou = 0 (lien_ndjamena_v2.csv).
- Prédictions : P1 les jours « Bodélé » ont la poussière moyenne la plus forte ; P2 « Est » porte ≥ 20 % de la poussière observée (borne basse) ;
  P3 parmi les jours « Bodélé », E1 > 0 a plus de poussière que E1 = 0.
- Limites : trajectoires 2D (pas de mélange vertical), ERA5 0,25° ; observation journalière contre lâchers ponctuels ; passer sur Bodélé ne
  prouve pas que Bodélé émettait (d'où la coupure par E1) ; l'origine est celle de l'AIR, pas forcément celle de la poussière.
- **RÉSULTAT (synthese/origine_poussiere_observee.txt, fig_origine_poussiere_observee.png)**, décembre–mars, 523 jours, 925 hPa :
  air passé sur Bodélé 59 % des lâchers → **49 % de la poussière observée** (borne haute 52 %) ; air « Est » 39 % → **49 %** (45 %) ;
  Nord 2 % ; Sud-Ouest 1 % ; aucun air stagnant. À 850 hPa : Bodélé 27 %, Est 68 %.
  **P1 NON** : les jours dominés « Est » sont plus poussiéreux (81 µg/m³) que les jours « Bodélé » (46) ; (Nord 212 sur 3 jours seulement).
  **P2 OUI** (Est 49 % ≥ 20 %). **P3 OUI** : jours « Bodélé » avec émission de Bodélé la veille (E1 > 0, 162 j) 62 µg/m³ contre 20 sans (100 j).
  Novembre (à part) : poussière observée très faible (3–7 µg/m³ en moyenne) quelle que soit l'origine.
- Lecture : (1) environ la MOITIÉ de la poussière observée arrive avec de l'air passé sur Bodélé, et elle n'est forte que si Bodélé a émis
  la veille (62 contre 20) → ≈ 83 % de cette moitié coïncide avec une émission de Bodélé, soit ≈ 40 % du total (ordre de grandeur, origine de
  l'AIR) ; (2) l'autre moitié arrive avec de l'air du nord-est qui passe à l'EST et au SUD-EST de la boîte (Ennedi, Mourdi, est du Djourab,
  frontière Libye–Soudan sur la carte des chemins) — ces jours sont les plus poussiéreux. La limite de 19,5 E est proche : une partie des
  chemins « Est » frôle le coin sud-est de la boîte. (3) Comparaison avec la simulation F2 : WRF ne met que 2 % (10 % avec C ×4,8) là où
  les observations + trajectoires suggèrent de l'ordre de 25–50 % pour Bodélé → C reste trop faible ET la moitié « Est » manque presque
  entièrement dans WRF (bords nuls, sources de l'est quasi absentes de notre carte).

## 12/12/2026 19h20 — Étape 7, F1 (propre, 06–19/01/2021) avec notre schéma
WRF fini en 12,11 h ; F3 lancée à 19h18. Batterie : 1 ✓ ; 2 ✓ (Bodélé/Kanem WRF ×1,53, MODIS ×2,52) ; **3 ✓ gradient (WRF ÷31,5, MODIS ÷14,0 ;
la v2 échouait)** ; **4 ✗ colonne ×0,01** ; 5 ✓ (×0,02) ; **6 ✗ r journalier 0,04** (v2 0,12) ; 7 ✓. Critère 8 ✗ (fond ×0,02, épisodes ×0,02).
**Critère 9 ✗ : 0,8 / 1,0 / 1,4 % contre 30–55 %** (v2 37 / 46 / 62, recoupe). Émission du complexe : 0,015 Tg/j (F2 : 0,111).
- Lecture (b), règle B : c maison = **49,8** (F2 : 21,3) ; v2 0,676. Ramené : maison 41 / 52 / 70 % (central dedans) ; v2 25 / 31 / 42 % (central
  dedans). Mais c n'est PAS constant (×49,8 contre ×21,3) : si seul C était faux, c serait le même d'une fenêtre à l'autre. L'écart dit que le
  manque est relativement plus grand en saison propre → cohérent avec un FOND régional absent de WRF (bords nuls, sources de l'est), qui pèse
  plus quand Bodélé émet peu. La lecture (b) « gonfle » donc Bodélé pour remplacer un fond qui vient d'ailleurs : à lire avec cette réserve.
- **Jumeau F1** : R = 0,144 (×6,9) aux heures MODIS ; 0,165 toutes les 3 h ; R_masse 0,18 ; MEE de la boîte 0,58. F2 : R = 0,208.
  Rapport F2/F1 = 1,44 → **stable à ×1,5 près (règle tenue, de justesse)**. À confirmer sur F3. C corrigé candidat : 1,3e-10 (F2) à 1,9e-10 (F1).

## 13/12/2026 matin — Estimation PHYSIQUE indépendante de C (demande de l'auteur) — MÉTHODE ÉCRITE AVANT LE CALCUL (calc_C_physique.py)
Notre flux : F = C × S × Q(U10), Q = U³(1 + Ut/U)(1 − Ut²/U²), S normalisé (moyenne 1 sur les cases sources ; S = 2 à 6,7 dans les cases de
Bodélé). Pour une case de Bodélé, la grandeur physique comparable est donc C × S_Bodélé, pas C seul.
Trois estimations indépendantes de MODIS et du jumeau :
 (1) PHYSIQUE (Marticorena et Bergametti 1995 ; même forme que le code AFWA de WRF-Chem, module_gocart_dust_afwa.F) :
     F = c (ρ/g) u*³ (…) × α × f_E, avec u* = κ U10 / ln(10/z0) (profil neutre) → C_phys = c (ρ/g) (κ / ln(10/z0))³ α f_E.
     Fourchettes : c = 1 (Marticorena 1997, valeur du code) à 2,61 (White 1979, en commentaire dans le code) ; ρ = 1,15 kg/m³ ;
     z0 = 1e-5 à 1e-3 m (central 1e-4) ; α (rapport flux vertical / horizontal) = 10^(0,134 × argile% − 6) cm⁻¹ de MB95, argile 0 à 10 %
     (central 7 %) → 1e-4 à 2,2e-3 m⁻¹ ; f_E (part érodable de la case) = 0,3 à 1 (central 0,5).
 (2) GOCART (Ginoux 2001), constante calée de WRF-Chem (chemics_init.F : ch_dust = 0,8e-9 kg s² m⁻⁵ ; frac_s somme 1,1) × EROD de Bodélé
     (≈ 0,84) : à vent fort U ≫ seuil, F_GOCART ≈ 0,8e-9 × 1,1 × 0,84 × U³, comparable à C × S_Bodélé × U³.
 (3) LITTÉRATURE sur l'émission : Koren et al. 2006 (> 0,7 Mt/j en moyenne les jours d'émission d'hiver) ; Todd et al. 2007 / BoDEx
     (1,2 ± 0,5 Tg/j pour un fort épisode) ; comparées à notre émission ERA5 du complexe (étape 5 : max 0,76 Tg/j, moyenne 0,07 Tg/j
     sur les jours des fenêtres, 102 jours d'émission sur 140).
Règle de lecture : le facteur du jumeau (×4,8 à ×6,9) est « confirmé par la physique » si C×S corrigé tombe dans la fourchette (1) ET
à moins d'un facteur 3 de (2) ; « contredit » s'il en sort. (3) est rapporté comme contrôle d'ordre de grandeur.
- **RÉSULTAT (synthese/calc_C_physique.txt)** : S du complexe : médiane 1,90, max 6,71. Notre C × S_Bodélé = 5,2e-11 (médiane) à 1,8e-10 (max) ;
  corrigé jumeau 2,5e-10 à 1,3e-9. (1) Physique MB95 : central 2,1e-9, fourchette 8,5e-11 à 5,5e-8 (×642) ; **le C actuel (médiane) est
  SOUS la borne basse physique** ; le C corrigé est dedans ; le central physique est encore ×7 au-dessus du corrigé. (2) GOCART calé :
  7,4e-10 = ×14 notre C actuel, ×2,4 le corrigé. (3) Koren 2006 (> 0,7 Mt/j les jours d'émission) : nous 0,10 Tg/j actuel, 0,46–0,66 corrigé ;
  BoDEx (1,2 ± 0,5 Tg/j, fort épisode) : notre max 0,76 actuel, 3,6–5,2 corrigé → **le corrigé dépasse BoDEx d'un facteur 3–4 pour le jour le
  plus fort** (contre-indication à noter : la loi en U³ appliquée au vent ERA5 pourrait exagérer les pics, ou notre jour max est plus fort
  que l'épisode BoDEx ; non tranché).
  **RÈGLE : CONFIRMÉ** (dans la fourchette physique ET à ×2,4 de GOCART). Réserve : la fourchette physique est très large (×642), donc ce
  test est FAIBLE ; il exclut surtout le C actuel (sous la borne basse) plus qu'il ne fixe la bonne valeur. Les moyennes (Koren) vont dans
  le sens d'une correction ≈ ×5–7 ; le maximum (BoDEx) suggère qu'elle est plutôt haute pour les jours extrêmes.

## 13/12/2026 — Note : comparaison au PM2.5 TOTAL et ordre des prochaines étapes (accord de l'auteur)
- Seule comparaison au PM2.5 total faite à ce jour : test de l'expérience C sur 3 jours (06–08/01/2021, AFWA + DACCIWA2 2018, configuration
  avant l'audit du 04/12) : r horaire 0,47 (poussière seule) → 0,56 (+ combustion) ; moyenne mesurée 126, WRF poussière 94 + combustion 29 ;
  pic du soir apparu avec la combustion. ERREUR À NOTER : ses sorties (ndjamena_chem_test/wrf_exp_c_test) ont été supprimées lors du
  nettoyage du 11/12 (groupe 2) ; seule la figure ndjamena_chem_test/fig_exp_c_test.png reste. Refaisable.
- Ordre convenu : (1) fin de F3 + jumeau (stabilité) + verdict des trois fenêtres ; (2) règles écrites puis test de C corrigé sur F7 et F9
  (jamais utilisées) ; (3) plus tard : expérience « PM2.5 total » = notre poussière + DACCIWA2 (configuration corrigée) + feux (GFAS ou FINN).

## 13/12/2026 08h — Étape 7 terminée : F3 et VERDICT des trois fenêtres (règles du 11/12) — fig_verdict_etape7.png
**F3 (propre, 19/12/2021–01/01/2022)**, WRF 12,61 h. Batterie : 1 ✓ ; **2 ✗** (Bodélé/Kanem WRF ×0,97 contre MODIS ×2,54 ; v2 ×1,85 ✓) ;
**3 ✓ gradient** (WRF ÷11,4, MODIS ÷6,0 ; v2 ÷1,36 ✗) ; 4 ✗ colonne ×0,01 (v2 ×1,96 ✓) ; 5 ✓ (×0,06) ; 6 ✓ r 0,82 (v2 0,85) ; 7 ✓.
Critère 8 ✗. **Critère 9 ✗ : 2,9 / 3,6 / 4,8 % contre 25–54 %** (v2 75 / 94 / 127, au-dessus).
- Règle B : c maison **52,8** (F1 49,8 ; F2 21,3) ; v2 0,633. Ramené : maison **150 / 190 / 256 %** (très AU-DESSUS de 25–54) ; v2 47 / 60 / 80.
  → la lecture (b) n'a pas de sens ici : gonfler notre poussière jusqu'à l'AOD régionale de MODIS (faite surtout de poussière absente de
  WRF) la concentre sur le trajet Bodélé → N'Djamena. Elle confirme que le manque régional n'est PAS un simple facteur sur C.
- **Jumeau F3 : R = 0,099 (×10,1)** ; toutes les 3 h : ×9,0. Série F2 ×4,8 ; F1 ×6,9 ; F3 ×10,1 → rapport max/min **2,1 > 1,5** :
  **règle de stabilité NON tenue**. Le biais de la méthode dépend de la fenêtre (plus fort en saison propre : moins d'émission, plus de dépôt
  avant de sortir de la boîte). Moyenne géométrique ×6,9 (C ≈ 1,9e-10), incertitude au moins ×1,5–2.
- Avec le facteur du jumeau de CHAQUE fenêtre : F1 6 / 7 / 10 % (obs 30–55 ✗) ; F2 8 / 10 / 13 % (obs 55–80 ✗) ; F3 29 / 36 / 49 % (obs 25–54 ✓).
  → corriger C ne suffit que pour F3 ; il manque toujours la poussière régionale (fond, bords, sources de l'est).
**VERDICT selon les règles écrites le 11/12 (lecture a)** :
- M1 (sources, rapporté à part) : Bodélé/Kanem plus proche de MODIS que la v2 sur 1 fenêtre sur 3 (F2) → non.
- M2 (colonne, saisons propres) : ×0,01 contre v2 ×2,65 (F1) et ×1,96 (F3) → plus loin de MODIS → **non tenu**.
- M3 (critère 9 sur F1, F2, F3) : échec sur les trois (v2 : F1 et F2 réussis) → **non tenu**.
- M4 (temps) : F2 0,83 contre 0,82 ; F3 0,82 contre 0,85 (écart 0,03 < 0,05) → **non violé**.
- **VERDICT : PIRE qu'AFWA** (le critère 9 échoue là où la v2 passait ; M2 plus mauvais sur les deux fenêtres propres).
- Ce que le schéma apporte quand même (constaté, pas un verdict) : gradient Bodélé → N'Djamena réussi sur F1 et F3 (la v2 échouait) ;
  chronologie au niveau d'AFWA (r 0,82–0,83) ; pas de poussière les jours propres où AFWA en mettait (F3 25–26/12) ; Djourab faible.
- Conséquence pour la suite : le test « C corrigé » sur F7 / F9 ne peut pas s'appuyer sur un facteur stable (règle non tenue) ; et même
  corrigé, C ne comble pas le manque sur F1 et F2. Il faut d'abord la poussière régionale (bords CAMS et/ou sources hors carte).

## 13/12/2026 — Expérience « BORDS SEULS » (choix de l'auteur : bords CAMS d'abord) — RÈGLES ÉCRITES AVANT TOUT CALCUL
But : mesurer la poussière qui ENTRE par les bords (absente jusqu'ici, bords nuls) et dire quelle part du manque elle comble.
Principe : la poussière est un traceur passif linéaire (aer_ra_feedback = 0) → poussière totale = (émission intérieure) + (bords + état initial),
exactement. On fait donc UNE simulation par fenêtre (F1, F2, F3) SANS émission (dust_alpha = 0, même wrf.exe maison) mais avec bords et état
initial de poussière tirés de CAMS EAC4 ; on l'additionne ensuite aux simulations maison existantes (C tel quel, ou × facteur, par linéarité).
Données : CAMS EAC4 3D (donnees/cams_poussiere_3d/), 3 classes de rayon 0,03–0,55 / 0,55–0,9 / 0,9–20 µm (kg/kg), 25 niveaux de pression,
0,75°, toutes les 3 h, 1–27 N / 1–31 E.
Conversion vers les 5 classes de WRF (rayons 0,1–1 / 1–1,8 / 1,8–3 / 3–6 / 6–10 µm), choisie AVANT de voir les données :
 classes CAMS 1 et 2 → DUST_1 ; classe CAMS 3 répartie en masse uniforme en ln r : 0,9–1 → DUST_1 (3,4 %), 1–1,8 → DUST_2 (19,0 %),
 1,8–3 → DUST_3 (16,5 %), 3–6 → DUST_4 (22,4 %), 6–20 → DUST_5 (38,8 %, la partie 10–20 µm mise dans la classe la plus grosse pour garder
 la masse). Unités : kg/kg × 1e9 → µg/kg. Interpolation bilinéaire horizontale, linéaire en ln p verticale, avec la pression de WRF lue dans
 les sorties maison existantes (même météo) ; bords d01 (largeur 5) toutes les 3 h et tendances recalculées ; état initial dans wrfinput d01
 et d02. Namelist : have_bcs_chem = .true. (d01), chem_in_opt = 1, dust_alpha = 0.
Contrôles AVANT les fenêtres (si l'un échoue : rien n'est lancé) :
 B0 données : AOD poussière reconstruite depuis le 3D CAMS (MEE de Mie de WRF par classe) ≈ duaod550 CAMS (2D, déjà sur le disque, F1–F3),
    à un facteur 1,5 près en médiane au point de N'Djamena et en moyenne sur le domaine ;
 B1 code : essai de 6 h ; poussière initiale de WRF = celle écrite dans wrfinput (à 1 % près) ; poussière aux bords de WRF = celle écrite
    dans wrfbdy (à 2 % près) ; aucune émission intérieure (TOT_EDUST = 0).
Jugement (mêmes scripts et critères que l'étape 7), pour chaque fenêtre, sur la somme maison + bords :
 J1 avec C tel quel ; J2 avec C × facteur du jumeau de la fenêtre (F1 ×6,9 ; F2 ×4,8 ; F3 ×10,1) ; J3 avec C × 6,9 (moyenne géométrique, même
 facteur partout).
 Critère principal : critère 9 (part désertique à N'Djamena dans la fourchette observée) ; secondaire : colonne au-dessus de N'Djamena / MODIS
 entre 0,5 et 2 (critère 4) ; chronologie (critère 6) rapportée.
 Lecture écrite avant : « les bords + C corrigé expliquent le manque » si J3 réussit le critère 9 sur au moins 2 fenêtres sur 3 ; « les bords
 seuls n'y suffisent pas » sinon. Part des bords dans la poussière simulée à N'Djamena rapportée pour chaque fenêtre.
Limites : CAMS sous-estime le PM2.5 à N'Djamena (≈ −40 %) et assimile seulement l'AOD totale → les bords CAMS sont plutôt une borne BASSE ;
 conversion de classes approchée ; CAMS a sa propre émission de Bodélé (déjà présente dans le domaine, mais absente des bords sauf si elle en
 ressort et y revient) ; l'état initial CAMS contient aussi de la poussière de Bodélé émise avant la fenêtre (3 jours de mise en route).
- **13/12 08h42 — B0 sur F1 : ÉCHEC** (controle_b0_cams.py) : AOD reconstruite / duaod550 CAMS ×2,14 (N'Djamena, médiane), ×2,34 (domaine).
  Cause trouvée (pas une erreur de données) : masse CAMS plausible (0,14 g/m² à N'Djamena) ; 32 % de cette masse est dans la classe CAMS
  0,55–0,9 µm, mise dans DUST_1 de WRF dont la MEE de Mie (aod_poussiere.py, masse uniforme en ln r sur 0,1–1 µm) vaut 2,5 m²/g ; les MEE
  implicites de CAMS (ajustement de duaod550 sur les colonnes par classe, R² 0,92) valent 0,82 / 1,20 / 0,09 m²/g contre 2,50 / 2,50 / 0,29
  avec notre conversion → pour une même MASSE, l'optique de nos diagnostics donne ≈ 2 fois plus d'AOD que CAMS.
- **AMENDEMENT (décision de l'auteur : les deux, écrit AVANT toute simulation « bords seuls »)** :
  (A) la conversion des classes reste EN MASSE (juste pour le critère principal, PM2.5) ; pour les critères en AOD (2, 3, 4, règle B),
      l'AOD de la part « bords » est divisée par le rapport B0 de la fenêtre (F1 : 2,34 en domaine), pour être cohérente avec CAMS ;
      B0 est refait sur F2 et F3 à l'arrivée des données ; ce rapport est rapporté, pas ajusté.
  (B) revue de l'optique de nos diagnostics (aod_poussiere.py), méthode fixée AVANT le calcul : MEE de chaque classe WRF recalculée en
      pondérant la Mie par la distribution en volume de Kok (2011) À L'INTÉRIEUR de chaque classe (dV/dlnD ∝ D [1 + erf(ln(D/Ds)/(√2 ln σs))]
      exp(−(D/λ)³), Ds = 3,4 µm, σs = 3,0, λ = 12 µm : les valeurs écrites dans le code AFWA de WRF-Chem), au lieu d'une masse uniforme en ln r.
      Prédiction : MEE de DUST_1 de 2,5 vers ≈ 1,2–1,6 m²/g ; comparée aux coefficients VIS_DUST d'AFWA (1,47 / 0,79 / 0,46 / 0,24 / 0,14)
      et aux MEE implicites de CAMS. Si la nouvelle optique est retenue, TOUTES les AOD de WRF (v2, v3, maison) seront recalculées et les
      critères en AOD refaits, avec les anciens résultats gardés à côté.
- **RÉSULTAT revue de l'optique (B)** : MEE avec la distribution de Kok à l'intérieur des classes = 1,327 / 0,459 / 0,268 / 0,145 / 0,085 m²/g
  (ancienne 2,497 / 0,481 / 0,277 / 0,146 / 0,078) → **seule DUST_1 change (÷1,88)** ; prédiction (1,2–1,6) tenue ; proche de VIS_DUST
  d'AFWA (1,47). MEE de la poussière émise : 0,45 → 0,32 m²/g. **B0 refait avec cette optique (controle_b0_cams_kok.py) : ×1,21 (N'Djamena),
  ×1,35 (domaine) → RÉUSSI.** → nouvelle optique RETENUE (elle repose sur la même distribution de Kok que WRF utilise pour répartir l'émission).
- **CONSÉQUENCE IMPORTANTE, à corriger et pas à défendre** : toutes les AOD de WRF calculées jusqu'ici (v1, v2, v3, maison, et le rapport
  publié v1.0.0) ont SURESTIMÉ la contribution de DUST_1 d'un facteur 1,88 → les AOD de WRF étaient trop fortes (d'autant plus que la
  poussière est fine, donc surtout loin des sources : à N'Djamena). Les conclusions en AOD (excès de colonne ×2–3 de la v2, facteurs de la
  règle B, critères 2/3/4) sont à recalculer. Les conclusions en MASSE (PM2.5, critère 9, émissions, jumeau en masse) ne changent pas.
  À faire : recalculer aod_poussiere pour toutes les simulations gardées, refaire les critères AOD, puis décider d'une version corrigée
  du rapport publié (v1.0.1) avec l'auteur.
- **Effet chiffré de la correction d'optique (estimation, une sortie sur trois, colonnes en un point)** : AOD de WRF nouvelle / ancienne
  = ×0,66–0,69 à N'Djamena, ×0,69–0,71 à Bodélé, quasi uniforme (v2 F2, v2 F3, maison F2, maison F3). Conséquences attendues :
  excès de colonne de la v2 à N'Djamena ×2,65 (F1) / ×1,96 (F3) → ≈ ×1,8 / ×1,3 ; facteurs de la règle B ×1,45 plus grands (maison F2 21 → ≈ 30) ;
  conclusion du rapport publié « excès de colonne ×2–3 » → ≈ ×1,4–2 : **à corriger (v1.0.1), avec l'accord de l'auteur**.
- **13/12 08h49–09h07 — AOD recalculées avec l'optique de Kok (refaire_aod_kok.sh ; anciens fichiers dans <run>/ancienne_optique/)**.
  Erreur de script corrigée en route : analyse.out est la SORTIE ÉCRAN de analyse_fenetre.py ; je l'avais redirigée ailleurs, la batterie
  relisait donc l'ancien fichier → recopié puis batterie et critère 8 refaits. AOD moyenne v2 F1 : 0,157 → 0,105 (×0,67).
  Critère 4 (colonne WRF / MODIS à N'Djamena), avant → après : v2 F1 ×2,65 → **×1,74 (passe)** ; v2 F2 ×0,99 → ×0,67 ; v2 F3 ×1,96 → ×1,28 ;
  v3 F2 ×1,05 → ×0,71 ; F5 (test 2) ×3,14 → ×2,07 (échoue de peu) ; maison ×0,01–0,02 → ×0,01. Critères 2 et 3 (rapports) presque inchangés.
  → **l'« excès de colonne ×2–3 » d'AFWA du rapport publié devient ≈ ×1,3–2,1 en saison propre, et un DÉFICIT ×0,7 en saison de poussière.**
  Le verdict de l'étape 7 ne change pas (critère 9 en masse ; M2 : la maison reste bien plus loin de MODIS que la v2).
- **B0 avec l'optique de Kok** : F2 ×1,01 (N'Djamena) / ×1,11 (domaine) ; F3 ×1,23 / ×1,28 → RÉUSSI sur les trois fenêtres.
- **13/12 09h13 — préparation « bords seuls » F3 (accord de l'auteur : une fenêtre d'abord)** : runs_bords/2021-22_propre/wrf
  (copies des wrfinput / wrfbdy de la simulation maison F3 ; dust_alpha = 0 ; have_bcs_chem = .true. pour d01 ; chem_in_opt = 1, 1).
  ecrire_bords_cams.py : état initial d01/d02 et bords d01 (136 échéances + tendances). Vérification : colonne initiale à N'Djamena WRF
  0,504 g/m² contre CAMS 0,507 g/m² entre le sol (979 hPa) et le sommet (50 hPa) de WRF ; tendances cohérentes (8e-6). Remarque : mon
  intégration de CAMS jusqu'à 1000 hPa (contrôle B0) comptait des niveaux sous le sol → les rapports B0 (×1,0–1,3) sont un peu trop hauts,
  sans changer la conclusion. Essai de 6 h (B1) lancé.
- **13/12 09h14–09h24 — Essai de 6 h (B1)** : TOT_EDUST = 0 ✓. Tel que calculé d'abord, B1 « échoue » (écart max 9 % sur l'état initial, médianes jusqu'à
  17 % aux bords). Diagnostic : état initial EXACT hors de l'emprise du d02 (0,0000 ; dans le nid 0,1 % en médiane, valeurs remplacées par le d02,
  feedback = 1) ; bords : DUST_1 exacte sur les 4 côtés (0,999–1,002) ; grosses classes exactes au nord et à l'est (bords d'ENTRÉE de l'Harmattan),
  ±5–10 % à l'ouest et au sud (bords de SORTIE, où WRF-Chem prend les valeurs de l'intérieur, déjà modifiées par la sédimentation).
  **Amendement (écrit après ce diagnostic, avant la simulation ; contrôle du code seulement)** : B1 se juge hors du nid pour l'état initial et
  aux bords d'entrée pour les bords → RÉUSSI. Simulation complète F3 « bords seuls » lancée (accord de l'auteur pour une fenêtre).

## 13/12/2026 — AUDIT complet (demande de l'auteur) — redaction/AUDIT_2026-12-13.md
Tout ce qui dépendait de l'optique a été RECALCULÉ : jumeau F1 / F2 / F3 = ×9,8 / ×6,8 / ×14,3 (instable, 2,1) ; part « bilan net » (masse)
×5,6 / ×3,9 / ×8,1 ; règle B maison ×71 / ×30 / ×75, AFWA v2 0,99 / 0,93 / 0,93, v3 0,93 ; C corrigé × S = 3,5e-10 à 2,6e-9 (physique : dans la
fourchette ; GOCART ×1,3 ; Koren 0,65–1,37 Tg/j) mais jour extrême 5,2–10,9 Tg/j contre BoDEx 1,2 ; figure du verdict refaite. Heures du 13/12
corrigées d'après les horodatages des fichiers. Liste des erreurs, des amendements et des points ouverts dans le rapport d'audit.

## 14/12/2026 — « Bords seuls » F3 : simulation terminée (13/12 22h24, SUCCESS COMPLETE, 2021-12-16 → 2022-01-02)
- **Précision des facteurs J2 / J3, écrite le 14/12 à 05h21, AVANT tout calcul sur cette simulation** : les facteurs écrits le 13/12
  (F3 ×10,1 ; moyenne géométrique ×6,9) venaient de l'ancienne optique. Après l'audit, ils valent F3 ×14,3 et ×9,8 (moyenne géométrique
  de 9,8 / 6,8 / 14,3). Les deux jeux sont rapportés ; la lecture « ≥ 2 fenêtres sur 3 » utilisera les facteurs recalculés (×14,3 / ×9,8),
  les facteurs écrits (×10,1 / ×6,9) sont donnés à côté. La part « bilan net » seule (masse, F3 ×8,1) est rapportée à titre d'information.
- **Amendement A appliqué avec l'optique de Kok** : l'AOD de la part « bords » est divisée par le rapport B0 de F3 en domaine (×1,28,
  optique de Kok ; un peu trop haut à cause de l'intégration de CAMS jusqu'à 1000 hPa) ; l'AOD non divisée est rapportée à côté.
- Combinaison par linéarité (traceur passif, aer_ra_feedback = 0) : PM2.5 et AOD = k × maison F3 + bords, k = 1 (J1), 14,3 / 10,1 (J2),
  9,8 / 6,9 (J3). Même maille, mêmes heures, mêmes passages MODIS que l'étape 7.
- **RÉSULTAT F3 « bords seuls » (14/12, combiner_bords.py → runs_bords/2021-22_propre/wrf/combinaison_bords.md ; figure synthese/fig_bords_seuls_F3.png)** :
  fourchette observée 25–54 % ; 334 h ; 23 passages MODIS.
  | Cas | C9 bas/central/haut | C9 | part des bords | C4 (non divisé) | C6 r jour ; après-midi |
  | bords seuls | 4 / 5 / 7 % | échec | 100 % | ×0,14 (×0,19) | 0,62 ; 1,94 (échec) |
  | notre schéma seul, C tel quel | 3 / 4 / 5 % | échec | 0 % | ×0,01 | 0,82 ; 0,08 |
  | J1 C tel quel + bords | 7 / 9 / 12 % | échec | 60 % | ×0,15 | 0,89 ; 1,14 |
  | J2 C ×14,3 (recalculé) | 45 / 57 / 77 % | RÉUSSI | 10 % | ×0,23 | 0,84 ; 0,24 |
  | J2 C ×10,1 (écrit) | 33 / 42 / 56 % | RÉUSSI | 13 % | ×0,21 | 0,84 ; 0,30 |
  | J3 C ×9,8 (recalculé) | 32 / 41 / 55 % | RÉUSSI | 13 % | ×0,20 | 0,84 ; 0,30 |
  | J3 C ×6,9 (écrit) | 24 / 30 / 41 % | RÉUSSI | 18 % | ×0,19 | 0,85 ; 0,38 |
  Lecture (F3 seule ; la règle « ≥ 2 fenêtres sur 3 » attend F1 et F2) : (1) les bords CAMS apportent peu à N'Djamena en F3 (5 points de part
  désertique, 4–7 %) ; avec C tel quel le manque reste entier (J1 échoue) ; (2) ce qui fait réussir le critère 9, c'est la correction de C :
  sans les bords, C ×9,8 donnerait déjà 35 % au centre (28–48 %, dans la fourchette) ; (3) le critère 4 ÉCHOUE dans tous les cas (×0,2) : à midi (passages MODIS) la
  colonne simulée reste 5 fois trop faible, alors même que l'AOD poussière de CAMS à N'Djamena vaut 0,15 → il manque de la poussière EN
  ALTITUDE et l'après-midi (notre poussière arrive la nuit, dans les basses couches) ; (4) information après coup : jour par jour (J3, f = 0,72),
  6 jours dans la fourchette observée, 6 au-dessus (20/12, 24–27/12, 01/01), 2 en dessous (22–23/12) → le total de la période compense en partie.

## 14/12/2026 — Vérifications « poussière en altitude » (demande de l'auteur : vérifications d'abord, F1/F2 « bords seuls » ensuite) — RÈGLES ÉCRITES AVANT CALCUL
Constat de départ (F3) : à 09 et 12 UTC, la colonne simulée (C ×9,8 + bords) vaut ×0,2 de MODIS à N'Djamena et ≈ ×0,25 au-dessus de Bodélé–Kanem.
Ce sont des DIAGNOSTICS (aucun critère du schéma ne change) ; fenêtres F1, F2, F3 (simulations maison existantes ; bords CAMS seulement F3).
 V1 profils : à 09 et 12 UTC, boîtes N'Djamena (±0,5°) et Bodélé (16–17,8 N, 16,5–19 E), concentration de poussière (5 classes, µg/m³) en
    fonction de la hauteur au-dessus du sol, WRF maison (C tel quel ET ×9,8) contre CAMS EAC4 (3 classes ; hauteur par le géopotentiel z).
    Mesures : colonne (g/m²), part de la colonne au-dessus de 1,5 km et de 3 km, hauteur moyenne pondérée par la masse.
    Lecture écrite avant : si la part au-dessus de 1,5 km de WRF < moitié de celle de CAMS → problème de RÉPARTITION VERTICALE (mélange / heure
    d'émission) ; si les parts sont proches mais la colonne plus faible → problème de QUANTITÉ à midi.
 V2 horaire : cycle diurne (heure locale, UTC+1) de l'émission WRF dans la boîte Bodélé (TOT_EDUST d01, pas de 3 h) et de la hauteur de couche
    limite (PBLH), comparé au cycle diurne de la poussière vue par SEVIRI au-dessus de Bodélé (données 15 min déjà sur le disque).
    Mesure : part de l'émission journalière faite quand PBLH > 1000 m. Lecture : si l'émission est surtout faite avec une couche limite basse
    (< 1000 m) alors que SEVIRI voit la poussière en journée, l'heure d'émission est en cause.
 V3 fumée : composition CAMS (poussière / matière organique / carbone suie / sulfate / sel) au point de N'Djamena aux heures des passages MODIS ;
    part de la poussière dans l'AOD ; critère 4 recalculé contre « MODIS × part de poussière de CAMS » (information, pas un nouveau critère).
 V4 CALIPSO (observation indépendante) : produit CALIOP niveau 2, profils d'aérosols 5 km (extinction 532 nm + type d'aérosol) ; passages à
    moins de 300 km de la ligne Bodélé–N'Djamena pendant F1, F2, F3 ; profil moyen de l'extinction « poussière » + « poussière polluée »,
    hauteur moyenne et part au-dessus de 1,5 / 3 km, comparés à WRF et CAMS aux mêmes passages (heure la plus proche, ±1 h 30).
    Lecture : le modèle dont la répartition verticale est la plus proche de CALIPSO est retenu comme référence pour la suite.
- **RÉSULTATS V1–V3 (14/12, 05h50 ; verif_profils.py, verif_horaire.py, verif_fumee.py ; figure synthese/fig_verif_altitude.png)**
  V1 profils à 09/12 UTC (colonne g/m² ; part > 1,5 km ; hauteur moyenne) :
   Bodélé    F1 WRF C×9,8 0,69 ; 0 % ; 0,40 km | CAMS 0,28 ; 6 % ; 0,58 km
             F2 WRF 2,53 ; 1 % ; 0,45 km       | CAMS 0,81 ; 20 % ; 0,96 km
             F3 WRF 0,56 ; 0 % ; 0,36 km       | CAMS 0,33 ; 5 % ; 0,54 km
   N'Djamena F1 WRF 0,015 ; 8 % ; 0,73 km      | CAMS 0,093 ; 7 % ; 0,61 km
             F2 WRF 0,19 ; 7 % ; 0,67 km       | CAMS 0,59 ; 37 % ; 1,45 km
             F3 WRF 0,023 ; 15 % (+ bords 0,058 ; 40 %) | CAMS 0,165 ; 5 % ; 0,59 km
   Lecture selon la règle : à Bodélé, part > 1,5 km de WRF < moitié de CAMS dans les 3 fenêtres → RÉPARTITION VERTICALE (la poussière de WRF
   reste sous ≈ 1,2 km, hauteur moyenne 0,4 km) ; à N'Djamena : F2 répartition verticale (7 % contre 37 %) ; F1 et F3 QUANTITÉ (parts proches,
   colonne ×6–7 plus faible). Fait marquant : avec C ×9,8, WRF a PLUS de poussière que CAMS au-dessus de Bodélé (×1,7–3), mais 3 à 7 fois MOINS
   à N'Djamena → la perte se fait sur le trajet.
  V2 horaire (Bodélé) : émission WRF surtout entre 07 et 16 h locales (07–13 h : 69–85 %), débuts SEVIRI à 08–11 h → l'HEURE D'ÉMISSION EST BONNE.
   Part de l'émission faite avec PBLH > 1000 m : F1 29 %, F2 26 %, F3 13 % ; la couche limite de WRF monte à 1,2–2,1 km vers 14–15 h.
   Selon la règle, l'heure d'émission n'est pas en cause (SEVIRI voit les débuts aux mêmes heures, couche limite basse le matin dans les deux cas).
  V3 fumée (CAMS au point de N'Djamena, passages MODIS) : poussière 76–80 % de l'AOD, matière organique 13–17 %, suie 2 %, sulfate 4–5 %.
   CAMS total ≈ MODIS (F1 0,092 / 0,092 ; F3 0,176 / 0,191 ; F2 0,59 / 0,79). Critère 4 contre « MODIS poussière » : F1 ×0,13, F2 ×0,16,
   F3 ×0,26 (contre ×0,10 / ×0,12 / ×0,20 avec MODIS total) → la fumée n'explique qu'un quart de l'écart.
  Contrôle complémentaire (décidé APRÈS V1–V3, verif_taille.py) : part fine de la colonne (rayon < 1 µm) à Bodélé WRF 11 % contre CAMS 28–31 % ;
   rapport des colonnes N'Djamena / Bodélé WRF 0,02–0,08 contre CAMS 0,33–0,67, et même pour la poussière FINE seule (qui ne sédimente presque
   pas) WRF 0,04–0,12 contre CAMS 0,50–1,04 → la grosseur des grains n'explique pas seule la perte ; la poussière de WRF, trop basse, ne fait
   pas le trajet (dépôt dans la couche de surface, ou trajet différent), OU la poussière de CAMS à N'Djamena vient d'autres sources que Bodélé.
  V4 CALIPSO : 33 passages (F1 12, F2 10, F3 11), téléchargement en cours (≈ 5 Go, ≈ 0,7 Mo/s).
- **RÉSULTAT V4 CALIPSO (14/12, 06h58 ; verif_calipso.py, figure synthese/fig_verif_calipso.png)** : 33 passages téléchargés, ceux des jours des
  fenêtres gardés (mise en route exclue), profils sans nuage à < 300 km de la ligne Bodélé–N'Djamena, colocalisés (± 1 h 30, maille la plus proche).
  Hauteur moyenne pondérée par l'extinction (km), CALIOP / WRF C ×9,8 (+ bords en F3) / CAMS :
   F1 Bodélé jour 0,44 / 0,51 / 0,68 ; nuit 0,68 / 0,60 / 0,63 ; Sud jour 0,87 / 0,56 / 0,59 ; nuit 0,64 / 0,53 / 0,57
   F2 Bodélé jour 0,84 / 0,56 / 0,95 ; nuit 1,20 / 0,66 / 1,15 ; Sud jour 1,17 / 0,57 / 1,26 ; nuit 0,99 / 0,70 / 1,17
   F3 Bodélé jour 0,53 / 0,48 / 0,64 ; nuit 1,69 / 1,26 / 0,59 ; Sud jour 0,97 / 0,69 / 0,64 ; nuit 1,54 / 1,49 / 0,57
  Lecture selon la règle (modèle le plus proche de CALIPSO en hauteur moyenne) : CAMS dans 7 cas sur 12 (les 4 de F2, 3 de F1), WRF dans 5
  (les 4 de F3, Bodélé jour F1) → PAS DE GAGNANT UNIQUE : en saison de poussière (F2) la poussière de WRF est TROP BASSE partout (0,56–0,70 km
  contre 0,84–1,20) et CAMS est juste ; en saison propre (F1, F3) la poussière réelle au-dessus de Bodélé à midi est basse elle aussi
  (0,44–0,53 km), comme dans WRF → le « WRF trop bas » de V1 à Bodélé (jugé contre CAMS) n'est CONFIRMÉ par l'observation qu'en F2.
  En F3, CALIPSO voit de nuit une couche de poussière en altitude (1,5–1,7 km, jusqu'à 3,5 km) : WRF la reproduit grâce aux bords CAMS ; CAMS
  à l'intérieur ne l'a pas.
  Information (épaisseur optique de poussière aux mêmes profils, non prévue par la règle) : à midi au-dessus de Bodélé, WRF C ×9,8 ≈ CALIOP
  (0,08 / 0,12 ; 1,02 / 1,05 ; 0,48 / 0,56) et CAMS plus faible (0,15 ; 0,44 ; 0,24) ; LA NUIT au-dessus de Bodélé, WRF n'a presque plus rien
  (0,03 / 0,05 ; 0,01 / 0,45 ; 0,04 / 0,08) → la poussière de WRF ne SURVIT PAS à la nuit au-dessus des sources, celle de l'atmosphère réelle si.
  Au sud : WRF ×0,5 (F1 jour), ×0,4 (F2 jour), ×0,9 (F3 jour), ×0,25 (F2 et F3 nuit), ×2,3 (F1 nuit).
  Limites : rapport lidar supposé par CALIOP (incertitude ±30–50 % sur l'extinction), bruit de jour, couches ténues non détectées (comptées 0),
  signal éteint sous les couches épaisses, cases proches du sol peu fiables ; zone « sud » large (11–15 N), pas seulement N'Djamena.
- **Bilan des vérifications « altitude » (V1–V4)** : (1) l'heure d'émission est bonne ; (2) la fumée ne pèse qu'environ 20 % ; (3) en saison de
  poussière, la poussière de WRF est trop basse (confirmé par CALIPSO) ; (4) la poussière de WRF disparaît la nuit au-dessus des sources et se
  perd entre Bodélé et N'Djamena, même la fine → piste principale : DURÉE DE VIE (dépôt sec / sédimentation dans la couche stable de nuit,
  mélange vertical de MYNN) plutôt que l'émission seule ; (5) la couche élevée de F3 vient des bords (poussière lointaine).

## 14/12/2026 — Diagnostic « la nuit » (choix de l'auteur : la nuit d'abord) — RÈGLES ÉCRITES AVANT CALCUL
Constat (V4) : au-dessus de Bodélé, WRF C ×9,8 ≈ CALIOP à midi mais quasi rien à 01h30 (CALIOP 0,05–0,45). Où part la poussière la nuit ?
Code relu avant (WRF-Chem-maison, inchangé hors émission) : dépôt sec GOCART (gocart_drydep_driver, MÊME vitesse pour les 5 classes,
u* plancher 0,1 m/s, couche du bas seulement) ; sédimentation GOCART (Stokes + Cunningham, de haut en bas, sous-pas CFL ≤ 12, cohérente) ;
mélange vertical des espèces par vertmx (vertmix_onoff = 1, coefficients de MYNN) ; pas de lessivage (wetscav = 0), pas de transport convectif.
N1 bilan de masse, domaine d02 (9 km, sorties horaires), boîte Bodélé (16–17,8 N, 16,5–19 E), par classe, simulations maison F1, F2, F3 :
   pour chaque nuit 18 → 06 UTC : M18, M06 (colonne intégrée sur la boîte), flux horizontal net sortant F par les 4 côtés (ρ·q·u·dz, intégré
   heure par heure, trapèzes), émission E (TOT_EDUST) ; reste R = M18 + E − M06 − F = enlevé sur place (dépôt sec + sédimentation + erreur
   de discrétisation). Même chose de 06 à 18 UTC (jour) pour comparer. Résultats en % de la masse présente à 18 UTC (ou 06 UTC).
N2 hauteur de la poussière la nuit : part de la masse de la boîte sous 200 m et au-dessus de la couche limite, à 18, 00 et 06 UTC.
Lecture écrite avant :
 - si F (sortie latérale) emporte la plus grande part de la masse du soir → la poussière QUITTE la boîte (transport : jet nocturne) ; on regarde
   alors par quel côté et à quelle hauteur ; ce n'est pas une perte mais un déplacement ;
 - si R emporte la plus grande part, en particulier pour DUST_1 (sédimentation négligeable, vitesse de Stokes ≈ 0,01 cm/s) → dépôt anormal ;
   on compare R au maximum que permettent les formules du code (vd et vitesse de chute × concentration du bas) ;
 - un écart de fermeture (R négatif notable) signale une erreur de méthode (pas de temps horaire), à rapporter.
- **RÉSULTAT « la nuit » (14/12, 07h23 ; bilan_nuit.py, figure synthese/fig_bilan_nuit.png)**. Précision de méthode : la boîte s'arrête à 17,56 N
  (3 mailles du bord du d02, qui finit à 17,8 N). Devenir de la poussière entrée dans la boîte (présente + émise + venue par l'est) :
   F1 nuit : sortie 93 % (ouest 49, sud 44) | déposée 3 % (attendu par les formules du code 6 %) | reste 4 %
   F2 nuit : sortie 72 % | déposée 9 % (attendu 10 %) | reste 19 %      F3 nuit : sortie 88 % (ouest 27, sud 61) | déposée 5 % (attendu 8 %) | reste 6 %
   Jours : sortie 86–89 %, déposée 7–10 % (attendu 7–9 %), reste 3–5 %. Poussière fine (DUST_1) la nuit : 93–97 % sortis, dépôt ≈ 0.
  Fermeture du bilan : écart dépôt calculé / attendu ≤ 3 points → méthode horaire valable.
  Lecture selon la règle : la sortie latérale emporte la plus grande part → la poussière de WRF QUITTE la boîte Bodélé (vers l'ouest et le sud,
  c.-à-d. vers le Kanem, le lac Tchad et N'Djamena) ; elle n'est PAS détruite. Dépôt et chute conformes au code, faibles (≈ 10 %/12 h).
  Conséquence : le vide de WRF à 01h30 au-dessus de Bodélé (V4) ne vient pas d'une perte, mais de ce que (a) la boîte est vidée en quelques heures
  par le vent de nuit, et (b) rien ne la remplit : l'air qui arrive du nord-est ne porte presque pas de poussière dans WRF (entrée par l'est
  9–26 % seulement), alors que l'atmosphère réelle (CALIOP) en a → il manque la poussière RÉGIONALE en amont (sources hors carte et/ou
  poussière qui entre par les bords). La piste « durée de vie / dépôt » est ÉCARTÉE.
- **14/12 07h57–07h58 — « bords seuls » F1 et F2 préparés et lancés (accord de l'auteur)** : preparer_bords.py (mêmes liens
  et fichiers que F3 ; namelist maison avec seulement dust_alpha = 0, chem_in_opt = 1, 1, 0, have_bcs_chem = .true. pour d01 ; écriture CAMS
  par ecrire_bords_cams.py) ; contrôle de la colonne initiale à N'Djamena WRF / CAMS : F1 0,061 / 0,060 g/m² (+1,2 %), F2 0,234 / 0,230 (+1,7 %)
  → réussi (seuil 2 %). Pas d'essai de 6 h séparé (code identique à F3, B1 déjà réussi) : contrôle sur les premières sorties à la place
  (émission nulle, poussière initiale hors du nid = wrfinput, bords d'entrée = wrfbdy). Lancement 07h58 : F1 puis F2 enchaînés
  (lancer_bords.py, journal runs_bords/journal.log), ≈ 12 h chacune (1er jour simulé en 42 min) → fin prévue vers 20h (F1) et 8h le 15/12 (F2).
- **14/12 08h40 — contrôle des premières sorties F1 « bords seuls »** : TOT_EDUST = 0 ✓ ; poussière initiale hors du nid = wrfinput (écart 0,0) ✓ ;
  bords d'entrée à 3 h (nord, est) : DUST_1 rapport 1,000 / 1,000 ✓ ; DUST_5 0,949 (nord) / 0,999 (est) — l'écart de 5 % de la plus grosse
  classe au nord vient de la chute des grains appliquée après les bords (même comportement que l'essai B1 de F3) → simulation poursuivie.

## 14/12/2026 — « Bords seuls » F1 : simulation terminée (20h35, SUCCESS COMPLETE, 12,6 h) ; F2 lancée à la suite (20h35, fin vers 09h le 15/12)
- Dépouillement (20h40–20h47) selon les règles du 13/12 précisées le 14/12 à 05h21, sans changement : extraire_serie.py (d02), aod_poussiere.py
  OPTIQUE=kok (d01, d02), analyse_fenetre.py (bilan écrit dans le dossier du run, PAS dans runs/), critere_fourchette.py, puis
  combiner_bords.py RUN_MAISON RUN_BORDS 2020-21_propre 2021-01-06 2021-01-19 B0 = 1,35 (Kok, domaine) ; J2 = jumeau F1 ×9,8 (recalculé) /
  ×6,9 (écrit) ; J3 ×9,8 / ×6,9 ; information : bilan net seul ×5,6. Contrôle : « maison seule » redonne 1 / 1 / 1 % (= critere9.md maison F1).
- **RÉSULTAT F1** (runs_bords/2020-21_propre/wrf/combinaison_bords.md ; figure synthese/fig_bords_seuls_F1.png, script figure_bords_f1.py) :
  fourchette observée 30–55 % ; 330 h ; 26 passages MODIS (AOD moyenne 0,092).
  | Cas | C9 bas/central/haut | C9 | part des bords | C4 (non divisé) | C6 r jour ; après-midi |
  | bords seuls | 6 / 7 / 9 % | échec | 100 % | ×0,27 (×0,36) | −0,22 ; 1,13 (échec) |
  | notre schéma seul, C tel quel | 1 / 1 / 1 % | échec | 0 % | ×0,01 | 0,04 ; 0,16 (échec) |
  | J1 C tel quel + bords | 6 / 8 / 11 % | échec | 87 % | ×0,28 | −0,13 ; 0,98 (échec) |
  | J2 = J3 C ×9,8 (recalculé) | 14 / 17 / 23 % | ÉCHEC | 40 % | ×0,37 (×0,46) | 0,01 ; 0,52 (échec) |
  | J2 = J3 C ×6,9 (écrit) | 11 / 14 / 19 % | ÉCHEC | 49 % | ×0,34 | −0,00 ; 0,60 (échec) |
  | info : C ×5,6 (masse) | 10 / 13 / 17 % | échec | 54 % | ×0,33 | (échec) |
  Information (combiner_bords, pas un calage) : il faudrait C ×23 pour que la valeur centrale atteigne 30 % (×15 avec f = 0,97).
- **Lecture selon la règle écrite** : J3 réussit en F3, ÉCHOUE en F1 → la règle « ≥ 2 fenêtres sur 3 » se décide sur F2 (demain matin).
  Les bords apportent plus en F1 qu'en F3 (7 % contre 5 % ; 40 % de la poussière simulée à C ×9,8), mais pas assez.
- **Information après coup (non prévue par la règle, pour comprendre l'échec)** :
  (1) jour par jour, l'excès désertique OBSERVÉ de la fenêtre vient surtout des 9–10/01 (≈ 70 % de la borne basse, ≈ 47 % de la borne haute ;
      PM2.5 mesuré 228–242 µg/m³ les 8–9/01) ; WRF (C ×9,8 + bords) n'y met que 5–11 µg/m³, CAMS lui-même seulement 38–43 µg/m³
      (PM2.5 total) et 0,08 d'AOD poussière → épisode absent de CAMS comme de notre schéma ;
  (2) Faya (ISD, données indépendantes) : visibilité 9,9–10 km du 04 au 08/01, première poussière le 09/01 (3,5 km, 3 messages), puis
      14/01 et 18–19/01 (1 km, 12 messages). À N'Djamena le PM2.5 monte dès le 07/01 (106) et culmine le 08–09/01, AVANT ou en même temps
      que la poussière de Faya → cet épisode ne semble pas arriver par l'axe Bodélé–Faya (hypothèse, NON établie : autre source à l'est ou au
      nord-est, ou part non désertique mal classée par la borne basse) ;
  (3) en revanche, poussière à Faya les 14/01 et 18/01 → hausse à N'Djamena les 15/01 et 19/01, que WRF reproduit (15/01 en partie ; 18–19/01
      trop fort : 38 et 100 µg/m³ contre 6–75 observés) ;
  (4) critère 4 : ×0,37 (meilleur qu'en F3, ×0,20), toujours en échec.
- **CORRECTION (14/12, 22h53) de deux phrases de l'information après coup ci-dessus (données relues heure par heure, images SEVIRI 6–10/01)** :
  (a) « épisode absent de CAMS » est FAUX : l'AOD poussière de CAMS à N'Djamena passe de 0,02 (06/01) à 0,10–0,11 (08–09/01), ×5 ; CAMS voit
      donc l'épisode, mais faible en surface (PM2.5 total CAMS 40–60 µg/m³ contre 100–660 mesurés). La simulation « bords seuls » (4–7 µg/m³)
      en a encore moins que CAMS : la poussière de CAMS à N'Djamena ces jours-là vient de ses sources INTÉRIEURES au domaine (Sahel, Kanem),
      que les bords n'apportent pas et que notre carte de sources n'a pas.
  (b) « Faya claire → l'épisode n'arrive pas par l'axe Bodélé–Faya » était un raisonnement faux : Faya est EN AMONT de Bodélé (nord-est),
      une Faya claire n'exclut pas une émission à Bodélé. C'est SEVIRI qui tranche : aucun panache visible du 06 au 08/01 entre 8–26 E et
      7–24 N ; le panache de Bodélé n'apparaît que le 09/01 au matin et part vers l'ouest-sud-ouest le long de 16–17 N (Kanem, Niger), pas
      droit sur N'Djamena. La hausse du 07–08/01 à N'Djamena PRÉCÈDE donc toute émission visible de Bodélé (figure
      synthese/fig_seviri_episode_8janv2021.png). Une bande de nuages hauts passe sur N'Djamena les 07–08/01 (peut masquer SEVIRI et MODIS).
  Forme horaire à N'Djamena : le jour 100–290 µg/m³ avec vent de NE 7–9 m/s, visibilité 6–8 km ; le soir des pics 340–665 µg/m³ (19h locales)
  par vent calme 1–2 m/s, visibilité 4–6 km (DU signalé le 08/01 à 19h). Hypothèses (aucune établie) : poussière régionale diffuse soulevée
  par l'Harmattan sur une large zone ; poussière locale autour de la ville ; combustion du soir piégée dans la couche de nuit, comptée en
  partie comme « désertique » par la borne basse parce que le jour est classé « poussière ».

- **Examen post-hoc de l'épisode du 7–10/01/2021 (15/12, 01h30 ; accord de l'auteur ; aucune règle n'en dépend, le résultat F1 reste tel quel)** —
  scripts/episode_8janv_post_hoc.py (sortie synthese/episode_8janv_post_hoc.out, tableau synthese/episode_8janv_stations.csv) et
  scripts/figure_episode_8janv.py → synthese/fig_episode_8janv_cams_stations.png.
  (1) Composition CAMS à N'Djamena : la poussière domine (AOD poussière 0,08–0,11 les 8–9/01 contre 0,01–0,05 les 4–6/01). La matière organique
  (fumées) fait 0,02–0,03, soit environ 20 % ; le carbone suie et le sulfate sont négligeables. L'AOD totale ne dépasse pas 0,15. L'AOD et la PM2.5 de CAMS chutent chaque jour à 12 UTC :
  c'est le cycle d'analyse de CAMS, pas un signal.
  (2) PM2.5 de surface CAMS, moyennes journalières UTC : 27 / 43 / 38 / 28 µg/m³ du 7 au 10/01, contre 106 / 228 / 242 / 173 mesurés (série de référence, qc = 0 ; corrigé à 20h08, voir plus bas). Avant
  l'épisode (4–6/01) : 19–30 contre 45–74. CAMS voit une hausse d'environ ×1,5, la mesure une hausse d'environ ×3.
  (3) Stations ISD, 06–15 UTC (dépêches de poussière ou de sable, codes 06–09 et 30–35) :
  - à l'est : Fada dès le 07/01, Biltine et Abéché les 7–8/01 ;
  - à l'ouest du lac : N'Guigmi du 06 au 10/01, puis Zinder et Agadez du 08 au 11/01 (avec le panache de Bodélé vu par SEVIRI vers l'OSO à partir du 09/01) ;
  - Faya le 09/01 seulement.
  Autour de N'Djamena, en journée, aucune dépêche de poussière à Bol, Mongo, Maiduguri ou à l'aéroport. La visibilité METAR de
  l'aéroport reste à 6–8 km comme les 4–6/01 ; les SYNOP codent 10 km.
  (4) Les pics de 18–19 UTC existent aussi avant l'épisode (395, 460, 207 µg/m³ les 4, 5 et 6/01). Ils se répètent chaque soir et sont en partie indépendants de l'épisode.
  Lecture : il y a bien une poussée d'Harmattan avec de la poussière signalée à l'est et au nord-ouest à partir du 07/01. Mais la charge
  régionale reste faible d'après CAMS, et rien ne signale de poussière en journée autour de N'Djamena. Le niveau mesuré du 8 au 10/01 (100–290 µg/m³ le jour,
  par vent de NE de 7–10 m/s) est donc concentré près de l'ambassade ou dans une couche très basse que ni CAMS ni notre carte ne représentent.
  L'hypothèse d'une poussière locale soulevée par le vent autour de la ville gagne du poids. La poussière régionale diffuse reste possible mais faible. La combustion
  explique une partie des pics du soir. Rien n'est établi.

## 15/12/2026 — « Bords seuls » F2 : simulation terminée (15/12 10h12, SUCCESS COMPLETE, 2021-03-18 → 2021-04-01) ; dépouillement 19h33–19h38
- Même chaîne que F1 : extraire_serie (409 h), OPTIQUE=kok d01/d02, analyse_fenetre (--bilan dans le dossier du run), critere_fourchette,
  combiner_bords.py RM RB 2020-21_poussiere 2021-03-18 2021-03-31 1.11 6.8 9.8 4.8 6.9 3.9 (B0 F2 Kok domaine ×1,11 ; J2 = jumeau F2
  ×6,8 recalculé / ×4,8 écrit ; J3 ×9,8 / ×6,9 ; information : bilan net seul ×3,9).
  Contrôle : la ligne « maison seule » redonne 2 / 2 / 3 %.
- **RÉSULTAT F2** (runs_bords/2020-21_poussiere/wrf/combinaison_bords.md ; figure synthese/fig_bords_seuls_F2.png, script figure_bords_f2.py) :
  fourchette observée 55–80 % (12 jours) ; 307 h ; 20 passages MODIS (AOD moyenne 0,785).
  | Cas | C9 bas/central/haut | C9 | part des bords | C4 (non divisé) | C6 r jour ; après-midi |
  | bords seuls | 8 / 10 / 14 % | échec | 100 % | ×0,23 (×0,25) | 0,38 ; 1,38 (échec) |
  | notre schéma seul, C tel quel | 2 / 2 / 3 % | échec | 0 % | ×0,01 | 0,84 ; 0,55 (réussi) |
  | J1 C tel quel + bords | 10 / 12 / 17 % | échec | 83 % | ×0,24 | 0,85 ; 1,22 (réussi) |
  | J2 C ×6,8 (recalculé) | 20 / 25 / 33 % | échec | 42 % | ×0,31 (×0,34) | 0,89 ; 0,87 (réussi) |
  | J2 C ×4,8 (écrit) | 16 / 20 / 28 % | échec | 50 % | ×0,29 | 0,91 ; 0,94 (réussi) |
  | J3 C ×9,8 (recalculé) | 25 / 31 / 42 % | ÉCHEC | 33 % | ×0,35 (×0,38) | 0,88 ; 0,80 (réussi) |
  | J3 C ×6,9 (écrit) | 20 / 25 / 34 % | ÉCHEC | 41 % | ×0,31 | 0,89 ; 0,87 (réussi) |
  | info : C ×3,9 (masse) | 15 / 19 / 25 % | échec | 56 % | ×0,28 | (réussi) |
  Information (combiner_bords, pas un calage) : il faudrait C ×21 pour que la valeur centrale atteigne 55 % (×14 avec f = 0,97).
- **LECTURE SELON LA RÈGLE ÉCRITE LE 13/12 (« ≥ 2 fenêtres sur 3 »)** : J3 réussit le critère 9 en F3 seulement ; il échoue en F1 et en F2,
  avec les facteurs recalculés comme avec les facteurs écrits → 1 fenêtre sur 3 → **« les bords seuls n'y suffisent pas »**.
  Le critère 4 (colonne / MODIS) échoue aussi en F2 (×0,35 contre 0,5–2). La chronologie (critère 6) est bonne en F2 : r journalier 0,88.
  Notre schéma place donc les jours de poussière au bon moment, mais en met trop peu, même avec les bords et C ×9,8.
- Information (figure, panneaux a et c ; non prévue par la règle) : les bords CAMS apportent 8–14 % en F2, contre 6–9 % en F1 et environ 5 % en F3.
  L'épisode du 24/03 (MODIS 2,2–2,3 ; PM2.5 425 µg/m³) est presque absent de WRF (notre schéma ≈ 0 ce jour-là, bords ≈ 50 µg/m³).
  Le 28/03 (PM2.5 685 µg/m³), notre schéma donne son maximum (≈ 290 µg/m³ à C ×9,8), mais il manque la part observée de ces deux jours (27–28/03).
- Correction de figure : la légende du panneau b de figure_bords_f1.py affichait la fourchette écrite en dur. Elle lit maintenant obs_lo / obs_hi.
  La figure F1 a été redessinée, sans changement de valeur (la fourchette était déjà juste : 30–55).

- **CORRECTION (15/12, 20h08) de l'examen post-hoc de 01h30** (trouvée pendant l'audit) : episode_8janv_post_hoc.py et figure_episode_8janv.py
  lisaient la série BRUTE de l'ambassade (donnees/analyse_mesures/ambassade_pm25_horaire.csv) au lieu de la série de référence
  (donnees/ambassade_pm25_finale.csv, qc = 0). Les « pics de 985 et 946 µg/m³ » du 07/01 sont des valeurs rejetées par le contrôle
  qualité (qc 9 et 8). La moyenne du 07/01 est de 106 µg/m³ et non de 184, et celle du 08/01 de 228 et non de 205 (heures manquantes dans la série brute). Scripts corrigés,
  sorties et figure refaites. La lecture ne change pas. Les autres calculs (critère 9, analyse_fenetre) utilisaient déjà la série qc = 0.

## 15/12/2026 20h18 — AUDIT avant rédaction (redaction/AUDIT_2026-12-15.md + audit indépendant redaction/audit_agent_2026-12-15.md)
- **BLOQUANT (B1, confirmé)** : les jours « clairs » de part_desertique_observee.py (l. 27, drop_duplicates garde la SYNOP, codée 10 km,
  au lieu du METAR, toujours ≤ 9 999 m) sont un artefact. La fourchette observée publiée (39–67 %) et toutes les fourchettes de fenêtre
  (F1 30–55, F2 55–80, F3 25–54 %) ne sont PAS établies. Avec les METAR seuls, la règle n'est pas définie (0 jour clair). La reconstruire
  avec une règle réparée, déclarée APRÈS coup, et un tableau de sensibilité. La part reste grande dans toutes les variantes (bornes basses de saison 39–51 %,
  bornes hautes 66–79 %).
- **Le verdict « bords seuls » 1/3 de 19h38 est SUSPENDU** (2/3 avec la variante METAR ≥ 7 km de l'agent, 1/3 avec la mienne). Ce qui tient :
  F2 échoue nettement ; le critère 4 échoue partout ; les bords ajoutent 5 à 14 points.
- J2 et J3 jugés sur les fenêtres de leurs facteurs, contrairement à la garde du 12/12 : la réussite de F3 est circulaire (non étiqueté jusqu'ici).
- v1.0.0 : le recalage d'α avec l'optique de Kok donne c = 0,932 (α 343,5) → F2 v3 passe de 60 % (47–81) à 86 % (68–116) ;
  « optics ruled out » est faux ; la colonne passe de ×2–4 à ×1,3–2,1 ; la phrase sur les bords est maintenant mesurée.
- Rien n'est modifié dans le dépôt publié sans l'accord de l'auteur.

## 15/12/2026 20h44 — RECONSTRUCTION de la fourchette observée (accord de l'auteur) — RÈGLE RÉPARÉE ÉCRITE AVANT LE CALCUL
**Statut : amendement APRÈS COUP**, rendu nécessaire par le défaut B1. Ce que j'avais déjà vu avant d'écrire cette règle : la sensibilité de
l'agent (METAR seuls, 7 km → saison 46–73 %, F1 20–69, F2 62–82, F3 36–58 ; 8 km → 41–79 %, décembre indéfini), mon essai de borne basse à 7 km
(saison ≥ 51 %, F1 ≥ 34, F2 ≥ 62, F3 ≥ 38) et la distribution du minimum de visibilité METAR de jour (jamais au-dessus de 8 km). La règle est
donc écrite en connaissant ces chiffres. On la choisit sur des raisons de données, **sans regarder aucun résultat de modèle**, et on publie toutes les variantes.
Tout le reste des règles du 08/12 est inchangé (jour valide, niveau local à ± 15 j, définition des jours de poussière, plancher de la borne haute,
part = Σ / Σ).
1. **Visibilité = METAR seuls** (FM-15). Les SYNOP codent 10 km par défaut (66 % des cas en saison sèche) alors que le METAR de la même heure
   donne 6–8 km : leur visibilité n'est pas utilisée. Le METAR 9 999 m vaut « ≥ 10 km ».
2. **Temps présent (ww) = toutes les dépêches** (METAR et SYNOP, MW1 et MW2), sans supprimer les heures en double.
3. **Jour valide** : ≥ 18 h de BAM (qc = 0) et ≥ 6 **METAR** de jour (06–18 UTC).
4. **Jour clair** : aucun ww de poussière ni de brume (04–09, 30–35) et **visibilité METAR minimale de jour ≥ S**.
   **Choix de S, sans PM ni modèle** : le plus grand S entier (km) qui donne au moins 3 jours clairs dans chacun des mois de novembre à mars
   (toutes saisons confondues). Variantes publiées : S = 6, 7, 8 km.
5. **Jour de poussière** : ww de poussière (strict 06–09, 30–35 ; large + 05) OU visibilité METAR ≤ 5 km sans précipitation ni brouillard.
6. **Critère 9 des fenêtres** : la part WRF reste calculée comme le dit la règle du 08/12 (toutes les heures mesurées). La variante « mêmes jours valides »
   est donnée à côté (défaut A5).
7. Sorties dans de NOUVEAUX fichiers (synthese/*_v2*). Les fichiers v1 sont gardés tels quels pour la traçabilité.
8. Ensuite : refaire tous les critères 9 qui dépendent de la fourchette (bords F1–F3 avec J0–J3 ; v3 F2 avec α publié et avec α recalé
   avec l'optique de Kok ; étape 7 « maison seule »). La règle « ≥ 2 fenêtres sur 3 » est relue avec la fourchette principale (S choisi au point 4)
   et avec chaque variante. **Si le verdict change d'une variante à l'autre, on le dit « non établi ».**

## 15/12/2026 20h47 — RÉSULTAT de la reconstruction (scripts fourchette_observee_v2.py, criteres9_v2.py, figure_fourchette_v2.py)
Sorties : synthese/fourchette_observee_v2.txt (+ _wwmetar), synthese/fourchette_v2_jours_S{6,7,8}[_wwmetar].csv, synthese/criteres9_v2.txt
(+ _wwmetar), synthese/fig_fourchette_v2.png.
- **Choix de S par la règle (sans PM)** : S = 10 et 9 km → 0 jour clair ; 8 km → 0 en décembre et janvier ; 7 km → 1 en février ;
  **6 km retenu** (jours clairs par mois : 64 / 30 / 26 / 23 / 29 ; 172 au total).
- **Fourchette observée v2 principale (S = 6 km)** : saison sèche **43–70 %** (v1 publiée : 39–67 %).
  Par mois : nov 22–58, déc 39–67, janv 50–75, fév 53–76, mars 42–67 %. Par saison : de 27–63 % (2024-25) à 51–72 % (2021-22).
  Fenêtres : F1 34–66, F2 54–78, F3 38–58, F5 24–60 %.
- **Sensibilité** : S = 7 km → saison 51–74 % ; S = 8 km → borne basse indéfinie, borne haute 81 % ; temps présent des METAR seuls
  (variante ajoutée après le calcul principal) → S = 6 : 39–70 % ; S = 7 : 46–73 % (S = 7 choisi par la règle dans cette variante).
  **Enveloppe de la saison sèche dans toutes les variantes définies : bornes basses de 39 à 51 %, bornes hautes de 70 à 74 %.**
  Le résultat publié (39–67 %) est donc proche, mais sa borne haute est un peu basse ; novembre change beaucoup (7 % → 19–32 %).
- **Critère 9 « bords seuls », lecture « ≥ 2 fenêtres sur 3 »** :
  - fourchette principale (temps présent de toutes les dépêches) : F1 échec (J3 14–23 % contre 34–66 %), F2 échec, F3 réussi → **1/3** ;
    même résultat avec S = 7, et avec les « mêmes jours valides » ;
  - variante « temps présent des METAR seuls » : la borne basse de F1 tombe à 20 % → F1 réussi de justesse (23 ≥ 20) → **2/3** (S = 6 et 7) ;
  - selon le point 8 de la règle de 20h44 : **verdict NON ÉTABLI** (il dépend de la source du temps présent).
  Ce qui tient dans toutes les variantes : **F2 échoue** (J3 au plus 42 % contre au moins 54 %) ; F3 réussit (mais de façon circulaire, voir l'audit I1) ;
  le critère 4 échoue partout ; les bords n'ajoutent que 5 à 14 points.
- **v3 F2 (AFWA, publié)** : réussit dans toutes les variantes (α publié 47/60/81 % ; α recalé avec l'optique de Kok 68/86/116 %, centre au-dessus de la borne haute
  sauf pour S = 8).
- **Incident (20h18–20h47)** : un essai de contrôle (pdo_metar7.py) a écrasé par erreur synthese/part_desertique_observee.txt
  et _jours.csv (v1) avec une variante à 7 km. Ces fichiers ont été restaurés en relançant le script d'origine (inchangé) et sont identiques à la copie publiée
  (649 jours, 29 clairs, 39,1 %). Aucun autre calcul ne les avait lus entre-temps, sauf la première version de fig_fourchette_v2.png, redessinée depuis.

## 15/12/2026 21h10 — Recalcul de ce qui dépendait de la fourchette v1 (scripts/recalcul_dependances_v2.py → synthese/recalcul_dependances_v2.txt)
Mêmes E1, N, I2 et mêmes classes de trajectoires ; seule la poussière observée par jour change (v2 principale S = 6 km, et variantes).
- **Étape 6A v2 (jours de test)** : E1 +0,41 → **+0,36** (variantes de +0,34 à +0,37) ; la **règle 1 (> 0,4) n'est plus tenue**, de justesse, dans aucune variante.
  Partielle E1|N : de +0,38 à +0,32–0,34 (> 0,3, tenue de justesse) ; I2 : de +0,35 à +0,26–0,31 (tenue en principal à +0,30, mais pas dans les variantes avec le temps présent des METAR seuls).
  Borne haute : E1 +0,39–0,40. Part via I2 : 40 % → 31–37 % (borne basse), environ 20 % (borne haute). 2024-25 reste sans lien (+0,06 à +0,12).
  → À écrire : « lien Bodélé → N'Djamena positif et significatif (≈ +0,35), mais sous le seuil de 0,4 fixé d'avance une fois la fourchette corrigée ».
- **Novembre** : la borne basse de novembre passe de 5,3 à 16,3 µg/m³ (déc.–mars : 65,6). En novembre, E1 donne +0,08 : toujours pas de lien.
  Le « problème de novembre » venait en partie des jours clairs artefacts, mais la conclusion (pas de lien Bodélé en novembre) tient.
- **Origine de la poussière observée** : inchangée (925 hPa : Bodélé 49 %, Est 47–48 % ; 850 hPa : 27 % / 65–67 %).
- Non touché : test de la saison 2025-26 (visibilité seule, GHCNh), carte des sources, tests hors ligne (T1–T3), étape 7 (critère 9 de « maison seule » 1–4 %, échec dans toute variante).

## 15/12/2026 21h14 — Brouillon du rapport « schéma maison » (accord de l'auteur) — redaction/brouillon_schema_v1.md
Plan : redaction/plan_rapport_schema.md. Brouillon en français, avec les chiffres corrigés (fourchette v2, lien E1 +0,36, verdict « bords » non établi).
Chiffres contrôlés contre les fichiers : mois v1 et v2, lien (recalcul_dependances_v2.txt), origine, critères 9 et 4 de l'étape 7 et des bords,
tests hors ligne (schema_hors_ligne.txt), jumeau et C physique (PLAN_SUITE). Correction faite en route : colonne de F2 ×0,02 → ×0,01 (optique corrigée).
À faire : figures des bords refaites avec la fourchette v2 ; version anglaise ; forme du dépôt (avec l'accord de l'auteur).
- 15/12/2026 21h23 — Figures « bords seuls » refaites avec la fourchette v2 (accord de l'auteur) : scripts/figure_bords_v2.py F1|F2|F3 →
  synthese/fig_bords_seuls_F{1,2,3}_v2.png (les figures v1 sont gardées). Verdicts par fenêtre recalculés contre la v2 principale ; la variante
  « temps présent des METAR seuls, S = 7 » est hachurée. Brouillon (figure 6) mis à jour.
- 15/12/2026 21h32 — Brouillon raccourci (demande de l'auteur : titres plus courts, moins de détails) : redaction/brouillon_schema_v2.md (le v1 détaillé est gardé). Aucun chiffre nouveau ; chiffres repris du v1 (arrondis contrôlés).
- 15/12/2026 21h48 — Brouillon v3 (demande de l'auteur : annexe complète, plus de graphes, plus d'explications) : redaction/brouillon_schema_v3.md, 14 figures. Figures refaites avec la fourchette v2 : scripts/figures_rapport_v2.py → fig_verdict_etape7_v2, fig_origine_v2, fig_lien_test_v2 (E1 +0,36, partielle +0,34, I2 +0,30, contrôlés).
- 16/12/2026 07h13 — Version anglaise du brouillon v3 (demande de l'auteur) : redaction/draft_scheme_v3_en.md (même contenu ; chiffres contrôlés
  automatiquement contre le v3 français, identiques). Les figures restées en français sont refaites en anglais sous de nouveaux noms *_en.png,
  originales gardées : scripts/figure_fourchette_v2_en.py, figure_bords_v2_en.py (F1–F3), figures_rapport_v2_en.py, figure_bilan_nuit_en.py,
  figure_verif_calipso_en.py (copies : seuls les textes et le nom du PNG changent) et figure_lien_2025_26_en.py (tracé seul, relit lien_2025_26.csv ;
  T1/T2/T3 +0,31/+0,29/+0,34 et saisons de référence identiques). Contrôle md5 : aucun csv/txt de synthese modifié. Rien de publié.
- 16/12/2026 07h19 — Références des brouillons v3 (FR et EN) vérifiées en ligne (Crossref, éditeurs, résumés) : 11 références complètes avec DOI.
  LeGrand 2023 retirée (non citée dans le texte) ; ajoutées Schepanski et al. 2009 et Washington & Todd 2005 (heure des débuts, jet de basse couche).
  Chiffres contrôlés dans les sources : BoDEx 1,18 ± 0,45 Tg/j (Todd 2007, résumé) ; biais WRF-Chem N'Djamena +86 µg/m³ en 2021 (Yarber & Jenkins 2026).
  Numéros d'article non confirmés (Todd 2007, Washington & Todd 2005) laissés de côté : DOI seul.
  Corrigé dans le texte : heure des débuts « 09–12 UTC » (essai F5) → résultat principal 06–11 UTC, pic 09 UTC ; « méthode de Schepanski »
  → « idée de Schepanski, détection automatique » ; forme de Marticorena et Bergametti écrite pour u*, appliquée ici au vent à 10 m. Annexe B : ligne ajoutée.
- 16/12/2026 07h39 — Références des données et des modèles ajoutées aux brouillons v3 (FR et EN), toutes vérifiées par résolution du DOI
  (doi.org, auteurs et titres) : ERA5 (Hersbach 2020), CAMS EAC4 (Inness 2019), MODIS C6.1 (Levy 2013, Hsu 2013, DOI MOD04/MYD04_L2.061),
  SEVIRI Dust RGB (Lensky & Rosenfeld 2008), CALIPSO (Winker 2009 + DOI produit V5-00), ISD (Smith 2011), GHCNh (Menne 2024), WRF (Skamarock 2019),
  WRF-Chem (Grell 2005). 24 DOI distincts résolus, 0 échec.
  ERREUR DE DESCRIPTION TROUVÉE : la couche GIBS lue (MODIS_{Terra,Aqua}_AOD_Deep_Blue_Combined) est, d'après les métadonnées Worldview,
  « Merged DT/DB Aerosol Optical Depth (Land and Ocean) », MOD04_L2/MYD04_L2 collection 6.1 — pas Deep Blue seul. Données et calculs inchangés ;
  description corrigée dans les brouillons (annexe B) ; à corriger aussi dans le rapport v1.0.0 publié (liste des corrections).
- 16/12/2026 08h10 — Brouillons v3 FR/EN restructurés sur le modèle des revues (demande de l'auteur : alléger les annexes) :
  annexe A réduite aux 5 décisions prises après coup qui changent un résultat (guide Willroth & Atherton 2024, tableau des écarts au plan) ;
  annexe B (journal des erreurs internes) retirée du rapport — elle reste ici, dans PLAN_SUITE ; remplacée par « § 10 Corrections du rapport v1.0.0 »
  (6 lignes, style erratum) ; section « Code et données » ajoutée (exigée par GMD : version du modèle, routine modifiée, script de chaque figure).
  Titre du § 5 : « Émission seule, sans modèle de transport ». Anciennes annexes A et B gardées dans redaction/annexes_retirees_2026-12-16.md.
- 16/12/2026 08h35 — Codes internes retirés du rapport (« critère 9 » et « § » ne sont pas clairs pour un lecteur) :
  texte FR/EN : « critère 9 » → « test de la part désertique », S4 → « test de stabilité de la carte », B0 → « contrôle de l'optique », « § N » → « section N ».
  Figures (étiquettes seulement, calculs inchangés, md5 des csv/txt contrôlés) : figure_fourchette_v2[_en], figure_bords_v2[_en] (cas J0–J3 en clair),
  figures_rapport_v2[_en] (« Étape 7 », « AFWA (v2) », « v2 » retirés), figure_lien_2025_26_en + nouvelle figure_lien_2025_26_fr.py (T1–T3 retirés),
  schema_hors_ligne_fig.py (copie : titres sans T1/T3 → fig_schema_hors_ligne_v2.png ; résultats identiques à schema_hors_ligne.txt).
- 16/12/2026 08h50 — Légendes des figures 3 et 5 (FR/EN) : F1–F10 définies (fenetres.csv : janv. 2021 – mars 2025, une propre et une de poussière par saison) ; F5 = fenêtre propre du 9 au 22/12/2022 (cercles bleus de la figure 3, contrôle CAMS de la figure 5).
- 16/12/2026 09h00 — MISE AU PROPRE (demande de l'auteur) : dossier rapport_schema/ = rapport.md (FR) + report.md (EN) + figures/ (16 PNG, noms fig01…fig14c,
  anglais) + figures/fr/ (10 PNG en français). Même forme que le rapport v1.0.0 (Markdown, ligne d'auteur, figures/). Plus de « brouillon », de chemins synthese/
  ni de « dépôt à décider ». Ajouts en relisant : cartes A / B / AB définies à la section 4 (A = F4, F5, F6, F8, F10, figée, utilisée par tous les tests ;
  B = F1, F2, F3, F7, F9 ; AB = dix fenêtres, figure 4) ; années dans l'annexe. Chiffres FR = EN (contrôle automatique), liens des figures vérifiés.
  Les brouillons de redaction/ sont gelés : la version de référence est rapport_schema/. Rien de publié ; dépôt (forme, version) à décider avec l'auteur.
- 16/12/2026 09h08 — DÉPÔT PRÉPARÉ (choix de l'auteur : dépôt séparé + v1.0.1 avec erratum à part), RIEN DE PUBLIÉ, rien de commité :
  (1) ~/WRF_RUNS/bodele-dust-scheme/ (anglais) : README, CITATION.cff (v1.0.0, sans date ni DOI), LICENSE MIT, report/ (report.md + 16 figures),
  scripts/ (59 scripts : ceux des figures, leurs entrées et imports, téléchargements ; chemins /home rendus relatifs ; seuil_wrf.py ajouté),
  synthese/ (58 tableaux lus par les scripts), runs_bords/ et runs_maison/ (petits tableaux), wrf/ (our_scheme.patch WRF-Chem 4.7.1 → maison,
  namelists F2, README), donnees/ (PM2.5 ambassade, METAR N'Djamena), fenetres.csv. 35 Mo. Aucun chemin local, aucune clé.
  (2) ~/WRF_RUNS/ndjamena-poussiere-pm25 (non commité) : ERRATA.md (fourchette 43–70 %, mois et saisons, F2 54–78 %, 86 % (68–116), colonne ×1,3–2,1,
  optique, MODIS DT/DB C6.1, bords mesurés) + note dans README. Texte du rapport v1.0.0 inchangé.
  Rapports propres complétés : seuil WRF 9,9 m/s (section 7) et sol sec ≤ 0,10 m³/m³ (section 4), vérifiés dans le code du modèle.
  EN SUSPENS : inclure ou non PLAN_SUITE.md (cité par le rapport) ; CITATION v1.0.1 à la release.
- 16/12/2026 09h08 — Décision de l'auteur : PLAN_SUITE.md est inclus dans le dépôt bodele-dust-scheme, en copie publique sans les passages sur la correspondance privée (en-tête de la copie : ce qui est retiré).

## Décembre 2026, versions 1.0.1 et 2.0.0 (résumé ajouté à la copie publique)
- 19/12/2026 — Audit indépendant de la version 1.0.0. Heures de tempête gardées (heure marquée + visibilité ≤ 5 km à l'aéroport à ±1 h) ; série horaire de l'ambassade recalée ; fourchette 43–70 → 46–71 %.
  Le contrôle GHCNh contre ISD (Q1), écrit avant le test 2025-26 et oublié, est fait : r = 0,97 et 99 % d'accord quand les deux archives sont lues de la même façon ; 0,68 et 79 % contre les METAR seuls (règle : 0,9 et 90 %).
- 20/12/2026 — Version 1.0.1 publiée.
- 22/12/2026 — Règle de la fourchette observée v3, écrite avant le calcul v3 mais après avoir vu les chiffres d'un audit (35–66 % et 39–68 %) :
  jour de poussière = code de poussière ou visibilité METAR ≤ 5 km sans pluie, entre 09 et 16 UTC ; borne basse = excédent sur la médiane des autres jours à ±15 jours ;
  borne haute = plancher local tiré des jours clairs de 06 à 18 UTC (visibilité ≥ 6 km). Résultat : 35–71 % (34,6–70,6 ; 639 jours, 272 jours de poussière). Remplace 46–71 %.
- 22/12/2026 — L'horloge de la série de l'ambassade est refaite (le recalage du 19/12 était faux) : AirNow donne le début de l'heure en GMT, OpenAQ change d'heure plusieurs fois.
- 22/12/2026 — Facteur aérodynamique haut 0,86 au lieu de 0,97 (cohérent avec la distribution de tailles de l'optique).
- 22/12/2026 — Conséquences pour ce rapport. Émission E1, vent N, indice I2 et rétrotrajectoires recalculés : identiques. Avec la nouvelle définition des jours, les trois règles du lien sont remplies
  (+0,45 ; +0,40 ; +0,43), mais pas avec les METAR seuls (+0,30 ; +0,25 ; +0,32) ni avec la poussière vue à toute heure (+0,37 ; +0,34 ; +0,32) → « non établi », selon la règle du 15/12
  (si le verdict change d'une variante à l'autre, on le dit non établi). Test des bords (J3) : F1 et F3 dans la fourchette, F2 non ; F1 (4–63 %) n'est pas informative → « non établi » aussi.
- 22/12/2026 — Le nom « Djourab », utilisé dans ce journal pour la boîte 17,8–20 N, 17–21 E, est faux : c'est la zone au nord de Faya-Largeau.
- 22/12/2026 — Saison 2025-26 relue avec les dépêches de 09 à 16 UTC (contrôle ajouté après coup ; cette saison n'a pas servi à choisir la mi-journée) : +0,45 / +0,39 / +0,39 au lieu de +0,31 / +0,29 / +0,34 ;
  poussière à midi 28 / 32 / 77 % des jours selon le tiers de l'émission de la veille. Verdict du lien inchangé (non établi).
- 22/12/2026 — Relecture indépendante de la version 2.0.0, avant publication ; chaque point revérifié. Règles M1 à M4 du 11/12 mises en tableau ; M1 complétée : le second contraste (Bodélé / nord de Faya) n'avait jamais été calculé :
  1 fenêtre sur 3 puis 0 sur 3 → non tenue. AFWA place les jours aussi bien que nous (0,88 et 0,85 contre 0,84 et 0,83). Au-dessus de la source : 10 à 15 fois trop peu contre CALIPSO de jour, 16 à 47 fois contre MODIS (le « ≈ 10 fois » du 12/12 datait d'avant l'optique du 13/12).
- 22/12/2026 — Origine de l'air à 925 hPa : le partage Bodélé / est (49 / 48 %) n'est pas solide. Limite est de la boîte à 20 / 20,5 / 21 E : 68 / 79 / 86 % pour Bodélé ; point d'arrivée déplacé de 0,5° : 34 à 69 % ; centre de la dépression seul : 11 %.
  « La moitié vient de l'est » est retiré. Le lien E1 – poussière est au moins aussi fort les jours où l'air ne passe pas par Bodélé (+0,63 et +0,51 contre +0,37) : il ne prouve pas un transport.
