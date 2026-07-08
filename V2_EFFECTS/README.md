# ⚔️ OMNIS-WATCH V1 — CLIPPING

**Branche `omniswatchv1`** — Pipeline minimal de clipping vidéo.

> Couper une vidéo • Changer le format • Ajouter du texte → Short vertical 9:16

---

## Objectif

V1 minimale : l'opérateur donne une vidéo + un timestamp IN/OUT + du texte → obtient un clip MP4 vertical 1080×1920 prêt à publier.

**Stack :** Python + FFmpeg + Streamlit. Zéro coût, zéro dépendance lourde.

---

## Mode Opérateur / Oracle

```
OPÉRATEUR (Champion)                    SYSTÈME (Exécuteur)
    │                                        │
    ├── Upload vidéo ──────────────────────► │
    ├── Place IN/OUT sur timeline ────────► │
    ├── Saisit texte ─────────────────────► │
    ├── Clique "Générer" (Porte 1) ───────► │
    │                                        ├── FFmpeg coupe
    │                                        ├── FFmpeg redimensionne
    │                                        ├── FFmpeg ajoute texte
    │                                        ├── Output clip.mp4
    │   ◄────────────── Aperçu + download ──┤
    ├── Valide (Porte 4) ──────────────────► │
    └── Télécharge                          │
```

L'opérateur ne code jamais. Il pilote via l'interface **Death Watch**.

---

## Interface Death Watch

Style visuel minimaliste inspiré de l'esthétique Death Watch (WH40K) :

| Élément | Style |
|---------|-------|
| Fond | Noir profond `#0a0a0a` |
| Texte | Argent/blanc cassé `#e0e0e0` |
| Accents | Rouge sang `#8b0000` |
| Police | Monospace (labels), sans-serif (contenu) |
| Bordures | Fines, argentées `#333` |
| Effets | Plat, brutaliste — pas de gradients ni ombres |

### Composants

- **Zone d'upload** — drag & drop, centré
- **Timeline** — barre avec handles IN/OUT + waveform audio
- **Format** — presets rapides (9:16 / 16:9 / 1:1)
- **Texte** — champ saisie + position (haut/bas) + taille
- **Volume audio** — slider
- **Bouton Générer** — rouge, la Porte
- **Log opérateur** — style terminal, affiche commande FFmpeg + résultat
- **Aperçu** — video player + download

---

## Structure

```
V1_CLIPPING/
├── clip.py              # Script principal (FFmpeg : coupe + scale + drawtext)
├── cli.py               # Interface CLI
├── app.py               # Interface Streamlit (Death Watch)
├── clip_config.json     # Config par défaut
├── README.md            # Ce fichier
└── TRACKING/
    └── V1_DEV_LOG.md    # Journal de développement
```

---

## Installation

```bash
# Dépendances Python
pip install -r requirements_v1.txt

# FFmpeg (si pas déjà installé)
# Ubuntu/Debian : sudo apt install ffmpeg
# macOS : brew install ffmpeg
```

---

## Utilisation

### CLI

```bash
cd V1_CLIPPING

# Clipping simple
python cli.py --input ../output/video.mp4 --in 00:00:05 --out 00:00:15 --text "Pursuit engaged"

# Infos vidéo
python cli.py --input ../output/video.mp4 --info

# Format personnalisé
python cli.py -i video.mp4 --in 00:00:10 --out 00:00:20 -t "Sirens on" --width 1920 --height 1080
```

### Interface Streamlit (Death Watch)

```bash
streamlit run V1_CLIPPING/app.py
```

---

## Chemin de croissance

| Version | Ajout | Stack |
|---------|-------|-------|
| **V1 (actuelle)** | Coupe + format + texte | FFmpeg + Streamlit |
| V2 | Effets visuels (zoom, shake, transitions) | Remotion |
| V3 | Tracking automatique | YOLOv8-nano |
| V4 | Texte auto (analyse + génération) | Gemini + Claude |
| V5 | Rendu parallèle + camouflage | GitHub Actions + F05 |
| V6 | Pipeline full-spec (5 frégates) | Merge → main |

---

## Tracking

Voir [`TRACKING/V1_DEV_LOG.md`](TRACKING/V1_DEV_LOG.md) pour le journal de développement détaillé.

---

*OMNIS-WATCH V1 — Branche omniswatchv1*
*Mode Opérateur/Oracle — Doctrine VERBUM*
