# OMNIS-WATCH — TRANSFER LOG
## Registre des Transferts Inter-Frégates

---

## Procédure Standard de Transit

1. La frégate source écrit dans son `output/`
2. La frégate destination lit depuis le `output/` de la source (via `_shared/paths.py`)
3. Le Ledger (`ledger.json`) est mis à jour avec le nouveau `state` via `_shared/ledger.py`
4. Logger le transfert dans ce fichier (Registre des Transferts ci-dessous)

**Règle absolue : Aucun transfert sans mise à jour du Ledger.**

---

## Schémas JSON — Contrats de Données

### f01a_selection.json (produit par F01A — Le Pupitre)
```json
{
  "mode": "COMMENTARY",
  "sequences": [
    {
      "index": 1,
      "source_file": "motorcycle_chase.mp4",
      "in_timestamp": "00:00:05.200",
      "out_timestamp": "00:00:10.800",
      "type": "context",
      "label": "Officer closes in"
    },
    {
      "index": 2,
      "source_file": "motorcycle_chase.mp4",
      "in_timestamp": "00:00:10.800",
      "out_timestamp": "00:00:16.400",
      "type": "action",
      "label": "Suspect pops wheelie"
    },
    {
      "index": 3,
      "source_file": "motorcycle_chase.mp4",
      "in_timestamp": "00:00:16.400",
      "out_timestamp": "00:00:22.000",
      "type": "climax",
      "label": "Sirens activated"
    }
  ]
}
```

### tracking_data.json (produit par F01B — La Lame)
```json
{
  "climax_keyframes": [
    {"frame": 0,   "x": 50, "y": 60},
    {"frame": 45,  "x": 72, "y": 42},
    {"frame": 90,  "x": 35, "y": 68},
    {"frame": 135, "x": 28, "y": 55}
  ],
  "radius_percent": 12
}
```

### f01_manifest.json (produit par F01B — La Lame)
```json
{
  "segments_extracted": 3,
  "tracking_computed": true,
  "yolo_model": "yolov8n",
  "detection_class": "motorcycle"
}
```

### codex.json (produit par F02 — Le Scribe)
```json
{
  "project_id": "omnis_001",
  "mode": "COMMENTARY",
  "global_settings": {
    "fps": 30,
    "width": 1080,
    "height": 1920,
    "music_file": "trap_beat_dark.mp3",
    "music_volume": 0.75
  },
  "master_timeline": [
    {
      "id": "seq_01",
      "type": "context",
      "start_frame": 0,
      "end_frame": 90,
      "duration_seconds": 3.0,
      "video": {"file": "seq_01_context.mp4", "preset_4k": true},
      "text": {"content": "The officer locks onto the suspect.", "style": "default"},
      "fx": {"dark_overlay": false, "shake": false, "zoom_climax": false},
      "transition_in": "HARD_CUT",
      "transition_out": "FLASH_WHITE"
    }
  ]
}
```

### timing.json (généré depuis le Codex pour F05)
```json
{
  "sfx_timestamps": [3.0, 6.0, 9.0],
  "chapters": [
    {"title": "Context", "start": 0.0},
    {"title": "Action", "start": 3.0},
    {"title": "Climax", "start": 6.0}
  ]
}
```

---

## Matrice des Routes Légales

| Source | Destination | Fichiers transférés |
|--------|-------------|---------------------|
| F01A OUT | F01B IN | `f01a_selection.json` (séquences IN/OUT + mode) |
| F01B OUT | F02 IN | `segments/*.mp4`, `tracking_data.json`, `f01_manifest.json` |
| F02 OUT | F03 IN | `codex.json` (→ `public/data.json`) + `segments/*.mp4` (→ `public/segments/`) |
| F02 OUT | F05 IN | `timing.json` (généré depuis le Codex) |
| F03 OUT | F04 IN | Bundle Remotion compilé (repo F03_KEEPER/) |
| F04 OUT | F05 IN | `final.mp4` (validé par purify.py) |
| F05 OUT | CHAMPION | `youtube_short.mp4` + `rapport_f05.html` |

---

## Registre des Transferts

| # | Date | Campagne | Source | Destination | Fichiers | Ledger MAJ | Statut |
|---|------|----------|--------|-------------|----------|------------|--------|
| — | — | — | — | — | (aucun transfert encore) | — | — |

---

*Tout transfert non loggé ici est considéré comme non validé.*
