# OMNIS-WATCH V1 — DEV LOG
## Branche omniswatchv1 — Tracking de développement

> *"Le Champion ne code pas. Il décide aux Portes."*

---

## Objectif V1

Couper une vidéo, changer le format, ajouter du texte → générer un clip vertical 9:16 (1080×1920).

**Critère de validation :** L'opérateur donne une vidéo + un IN/OUT + du texte → obtient un clip MP4 prêt à publier.

---

## Mode Opérateur (Oracle/Champion)

```
1. L'opérateur upload une vidéo        → Porte 1 (Brief)
2. L'opérateur place IN/OUT sur la timeline
3. L'opérateur saisit le texte
4. L'opérateur clique "Générer"        → La Porte se ferme, le système exécute
5. Le système produit le clip (FFmpeg)
6. L'opérateur valide le résultat      → Porte 4 (Publication)
```

L'opérateur ne code jamais. Il pilote via l'interface Death Watch.

---

## Tâches V1

| # | Tâche | Statut | Date |
|---|-------|--------|------|
| 1 | Structure branche + dossiers | SCELLÉ | 2026-07-07 |
| 2 | clip.py — coupe + redimensionne + texte (FFmpeg) | SCELLÉ | 2026-07-07 |
| 3 | cli.py — interface CLI | SCELLÉ | 2026-07-07 |
| 4 | app.py — interface Streamlit basique | SCELLÉ | 2026-07-07 |
| 5 | clip_config.json — config par défaut | SCELLÉ | 2026-07-07 |
| 6 | README V1 | SCELLÉ | 2026-07-07 |
| 7 | V1_DEV_LOG.md — tracking | SCELLÉ | 2026-07-07 |
| 8 | Refonte app.py → interface Death Watch | SCELLÉ | 2026-07-07 |
| 9 | Waveform audio sous la timeline | SCELLÉ | 2026-07-07 |
| 10 | Log opérateur style terminal | SCELLÉ | 2026-07-07 |
| 11 | Presets format (9:16 / 16:9 / 1:1) | SCELLÉ | 2026-07-07 |
| 12 | Prévisualisation vidéo avant clipping | SCELLÉ | 2026-07-07 |
| 13 | Indicateur durée clip en temps réel | SCELLÉ | 2026-07-07 |
| 14 | Aperçu du clip + download | SCELLÉ | 2026-07-07 |
| 15 | Test bout-en-bout avec vidéo réelle | SCELLÉ | 2026-07-08 |
| 16 | Viewer HTML (GitHub Pages + timeline cliquable + JSON) | SCELLÉ | 2026-07-08 |
| 17 | Blur-pad toggle (Étirer / Blur-pad) | SCELLÉ | 2026-07-08 |
| 18 | Fix blur-pad (-vf → -filter_complex) | SCELLÉ | 2026-07-08 |

---

## Journal de Dev

| Date | Action | Statut |
|------|--------|--------|
| 2026-07-07 | Création branche omniswatchv1 | ✓ |
| 2026-07-07 | Structure V1_CLIPPING/ + output/ créée | ✓ |
| 2026-07-07 | clip.py écrit (coupe + scale + drawtext via FFmpeg) | ✓ |
| 2026-07-07 | cli.py écrit (argparse --input --in --out --text) | ✓ |
| 2026-07-07 | app.py écrit (Streamlit upload + sliders + texte) | ✓ |
| 2026-07-07 | clip_config.json + requirements_v1.txt écrits | ✓ |
| 2026-07-07 | Push sur GitHub (branche omniswatchv1) | ✓ |
| 2026-07-07 | README V1 + V1_DEV_LOG créés | ✓ |
| 2026-07-07 | Refonte app.py → Death Watch (thème noir/argent/rouge, CSS custom) | ✓ |
| 2026-07-07 | Waveform audio (librosa + matplotlib + marqueurs IN/OUT) | ✓ |
| 2026-07-07 | Log opérateur style terminal + presets format + volume | ✓ |
| 2026-07-07 | clip.py : ajout paramètre volume (filtre FFmpeg) | ✓ |
| 2026-07-07 | cli.py : ajout flag --volume | ✓ |
| 2026-07-07 | Test bout-en-bout : vidéo 10s 640×480 → clip 6s 1080×1920 + texte + volume 150% | ✓ |
| 2026-07-07 | Test 16:9 : clip 5s 1920×1080 + texte + volume 50% | ✓ |
| 2026-07-07 | Test --info : métadonnées vidéo affichées correctement | ✓ |
| 2026-07-08 | Viewer HTML sur GitHub Pages (vidéo embarquée + timeline cliquable) | ✓ |
| 2026-07-08 | Test réel viewer : vidéo 16.5s 640×360 → JSON → clip 1080×1920 + texte | ✓ |
| 2026-07-08 | Blur-pad toggle (Étirer / Blur-pad) ajouté au viewer | ✓ |
| 2026-07-08 | Fix blur-pad : -vf → -filter_complex (split multi-flux) | ✓ |
| 2026-07-08 | Test réel blur-pad : vidéo horizontale → 9:16 blur-pad + texte 70px | ✓ |
| 2026-07-08 | V1 CLIPPING SCELLÉE — pipeline complet validé | ✓ |

---

## Problèmes rencontrés et solutions (V1)

| Problème | Solution | Date |
|----------|----------|------|
| Navigateur ne lit pas la vidéo (codec non supporté) | Viewer sur GitHub Pages avec vidéo H.264 embarquée | 2026-07-08 |
| FFmpeg.wasm ne charge pas (COOP/COEP requis) | Abandon FFmpeg.wasm → FFmpeg natif sandbox | 2026-07-08 |
| Tunnel localtunnel trop lent pour upload fichiers | Upload via chat (Gate 1) au lieu de Streamlit | 2026-07-08 |
| Streamlit non exposable depuis sandbox | Viewer HTML statique sur GitHub Pages | 2026-07-08 |
| Blur-pad casse avec -vf (split multi-flux) | Passage à -filter_complex + -map | 2026-07-08 |
| Texte ne s'affiche pas (drawtext sans police) | FFmpeg natif gère les polices système | 2026-07-08 |

## Architecture finale V1

```
Viewer HTML (GitHub Pages)     →     Chat (Gate 1)     →     clip.py (sandbox)     →     Chat (Gate 4)
vidéo embarquée + timeline           JSON collé              FFmpeg natif                clip exporté
IN/OUT cliquables                                             coupe + scale               .mp4 téléchargeable
format + blur-pad + speed                                      + texte + volume
texte + volume                                                 + blur-pad + speed
→ génère JSON
```

## Prochaines étapes (après V1 validée)

| Version | Ajout | Stack |
|---------|-------|-------|
| V2 | Effets visuels (zoom, shake, transitions) | Remotion |
| V3 | Tracking automatique de la cible | YOLOv8-nano |
| V4 | Texte auto (analyse vidéo + génération) | Gemini + Claude |
| V5 | Rendu parallèle + camouflage | GitHub Actions + F05 |
| V6 | Pipeline full-spec (5 frégates) | Merge vers main |

---

*OMNIS-WATCH V1 — Branche omniswatchv1*
*Mode Opérateur/Oracle — Doctrine VERBUM*
