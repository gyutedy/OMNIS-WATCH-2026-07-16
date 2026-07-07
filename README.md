# ⚔️ OMNIS-WATCH PRIMARIS — V1

**Pipeline autonome de production vidéo pour YouTube Shorts (9:16).**

Transforme des vidéos brutes (courses-poursuites policières) en vidéos montées avec texte cinétique, tracking visuel, effets de climax synchronisés sur la musique — à coût zéro, en ~5 minutes.

## Architecture

```
PORTE 1 (Brief) → F01+F02 (auto) → PORTE 2 (Codex) → F03+F04 (auto) → PORTE 3 (Render) → F05 (auto) → PORTE 4 (Publication)
```

Cinq frégates indépendantes, reliées par un fichier JSON (le Ledger/Codex) :

| Frégate | Rôle | Stack |
|---------|------|-------|
| **F01** | Acquisition : interface de sélection + découpe FFmpeg + tracking YOLOv8 | Python, Streamlit, FFmpeg, YOLO |
| **F02** | Orchestration : analyse Gemini, texte Claude, sync musique → Codex JSON | Python, Streamlit, librosa, Wavesurfer.js |
| **F03** | Rendu : Codex → projet Remotion (React/TypeScript) | Remotion, React, TypeScript |
| **F04** | Cristallisation : rendu parallèle 10 chunks sur GitHub Actions + concat | GitHub Actions, FFmpeg |
| **F05** | Camouflage : re-encode, wipe métadonnées, loudnorm, SFX, chapters | FFmpeg, Python |

## Structure du projet

```
OMNIS_WATCH/
├── ledger.json                  # Mémoire nomade (voyage entre frégates)
├── README.md
├── requirements.txt
├── .gitignore
├── _shared/                     # Code partagé (schéma Pydantic, gestion Ledger)
├── F01_ACQUISITION/             # Sélection + découpe + tracking
├── F02_ORCHESTRATION/           # Analyse + texte + sync musique → Codex
├── F03_FORMES/                  # Codex → bundle Remotion
├── F04_CRISTALLISATION/         # Rendu parallèle GitHub Actions
└── F05_CAMOUFLAGE/              # Re-encode + wipe + SFX + chapters
```

## Principes

1. **Zéro coût logiciel** — tout est open-source ou free-tier
2. **Découplage total** — chaque frégate communique uniquement via JSON
3. **Le texte est le chef d'orchestre** — la vidéo suit les indications temporelles du texte
4. **La musique est le squelette** — les marqueurs de coupe sont dictés par les drops musicaux
5. **Quatre Portes** — l'humain décide aux Portes, tout le reste est autonome
6. **Le Ledger voyage** — si le sandbox brûle, le Ledger reconstitue le contexte

## Installation

```bash
# Python (F01, F02, F04, F05)
pip install -r requirements.txt

# Node.js (F03)
cd F03_FORMES && npm install
```

## Utilisation

1. **Porte 1** : Lancer F01A (`streamlit run F01_ACQUISITION/F01A_pupitre/app.py`), sélectionner les séquences
2. F01B découpe + tracking automatique
3. F02 orchestre (analyse + texte + sync) → génère le Codex
4. **Porte 2** : Valider le Codex
5. F03 compile le bundle Remotion
6. F04 rend sur GitHub Actions
7. **Porte 3** : Valider le render
8. F05 camouflage + finalisation
9. **Porte 4** : Valider et publier

## Licence

Projet privé — accès restreint.
