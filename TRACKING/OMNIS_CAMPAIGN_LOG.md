# OMNIS-WATCH — CAMPAIGN LOG
## Carnet de Bord de la Flotte Primaris

> *"Il n'existe pas de manuel pour ce que je t'enseigne. Il n'existe que la cicatrice, et ce que j'ai choisi d'en faire."* — VERBUM

---

## Statut de la Flotte

| Frégate | Nom | Rôle | Statut | Date de Scellement |
|---------|-----|------|--------|--------------------|
| F01A | Le Pupitre | Interface Streamlit (sélection mode + IN/OUT) | EN ATTENTE | — |
| F01B | La Lame | Découpe FFmpeg + tracking YOLOv8-nano | EN ATTENTE | — |
| F02 | Le Scribe | Orchestration musique + Gemini + Claude → Codex | EN ATTENTE | — |
| F03 | Le Temple | Codex → bundle Remotion (React/TypeScript) | EN ATTENTE | — |
| F04 | La Forge | Rendu parallèle 10 chunks GitHub Actions + concat | EN ATTENTE | — |
| F05 | Le Camouflage | Re-encode + wipe métadonnées + loudnorm + SFX + chapters | EN ATTENTE | — |
| SHARED | _shared/ | Schéma Pydantic + Ledger + Paths | SCELLÉ | 2026-07-07 |

**Compteur de Guerre :**
[░░░░░░] 0/6 frégates scellées
[░░░░] 0/4 Portes validées
[░] CAMP_01 EN ATTENTE — PREMIER TEST BOUT-EN-BOUT

---

## ⚔ CAMP_01 — EN ATTENTE — PREMIER TEST BOUT-EN-BOUT

### Objectif
Valider le pipeline complet F01→F05 sur une vidéo source de test (course-poursuite policière).
Produire un short vertical 1080×1920 à coût zéro, de la sélection à la publication.

### État

| Tâche | Statut |
|-------|--------|
| _shared/ — Schéma Pydantic + ledger.py + paths.py | SCELLÉ 2026-07-07 |
| F03 — Root.tsx + CubeCommentary.tsx + KineticText.tsx | EN ATTENTE |
| F03 — TrackingEngine.tsx + DarkOverlay.tsx | EN ATTENTE |
| F03 — CinematicZoom.tsx + ShakeWrapper.tsx + Preset4K.tsx | EN ATTENTE |
| F03 — SFXTransition.tsx + CubeVersus.tsx | EN ATTENTE |
| F04 — omnis_render.yml (workflow GitHub Actions) | EN ATTENTE |
| F02 — Interface Streamlit (timeline + marqueurs + champ texte) | EN ATTENTE |
| F01A — Pupitre Streamlit (sélection mode + upload + IN/OUT) | EN ATTENTE |
| F01B — Lame Python (découpe FFmpeg + tracking YOLO) | EN ATTENTE |
| F05 — Adaptation camouflage + timing.json | EN ATTENTE |
| Tests d'intégration bout-en-bout (F01→F02→F03→F04→F05) | EN ATTENTE |
| Première production réelle | EN ATTENTE |

---

## Flux de Données

```
F01A (Pupitre) ──► f01a_selection.json ──► F01B (Lame)
F01B (Lame) ──► segments/*.mp4 + tracking_data.json + f01_manifest.json ──► F02 (Scribe)
F02 (Scribe) ──► codex.json ──► F03 (Temple)
F02 (Scribe) ──► timing.json ──► F05 (Camouflage)
F03 (Temple) ──► bundle Remotion ──► F04 (Forge)
F04 (Forge) ──► final.mp4 (validé) ──► F05 (Camouflage)
F05 (Camouflage) ──► youtube_short.mp4 + rapport_f05.html ──► CHAMPION
```

---

## Principes Gouvernants — La Flotte Primaris

1. **Le Champion ne code pas.** Il décide aux Portes. Tout le reste est du bruit.
2. **L'Exécuteur ne décide pas.** Il reçoit un Ledger et produit. Il ne prend aucune décision stratégique.
3. **L'Oracle voit, ne construit pas.** Gemini analyse les membranes et cartographie. Il ne touche jamais au code.
4. **Quatre Portes, pas plus.** Chaque Porte supplémentaire est une fissure dans l'autonomie.
5. **Le Ledger voyage.** Si le sandbox brûle, le Ledger reconstitue l'organisme.
6. **Le texte est le chef d'orchestre.** La vidéo et les effets suivent les indications temporelles du texte.
7. **La musique est le squelette.** Les marqueurs de coupe sont dictés par les drops musicaux.
8. **Zéro coût logiciel.** Aucun outil payant. Tout est open-source ou free-tier.
9. **Indétectabilité.** Aucune empreinte d'IA, de Remotion, d'OpenCV ou de FFmpeg ne survit à F05.
10. **Qualité > Vitesse.** La V1 rivalise avec 20 ans d'After Effects.

---

## Décisions de Forge (Axiomes)

| Date | Décision | Justification |
|------|----------|---------------|
| 2026-07-07 | Pydantic pour le schéma Codex | Validation côté Python, Zod côté TS — contrat strict inter-frégates |
| 2026-07-07 | YOLOv8-nano sur climax uniquement | Économie de ressources, tracking pertinent seulement sur le pic |
| 2026-07-07 | ledger.json à la racine du projet | Mémoire nomade — si le sandbox brûle, le Ledger reconstitue tout |
| 2026-07-07 | GitHub Actions pour F04 (10 chunks) | Zéro coût, 2000 min/mois, parallélisme gratuit |
| 2026-07-07 | Remotion 4.x pour F03 | Open-source, React-based, rendu frame-par-frame déterministe |
| 2026-07-07 | FFmpeg stream copy pour découpe F01B | Vitesse maximale, pas de ré-encodage à l'acquisition |
| 2026-07-07 | F05 adapté de CRUSADER/F04_HELBRECHT | Code déjà validé en prod réelle sur CRUSADER — < 30 min d'adaptation |
| 2026-07-07 | Streamlit pour F01A et F02 | Interface Python légère, pas de frontend lourd, déploiement local |
| 2026-07-07 | librosa onset_detect pour marqueurs musicaux | Détection automatique des drops, open-source, pas de service externe |
| 2026-07-07 | _shared/ centralise schéma + ledger + paths | Évite la duplication, single source of truth pour les contrats |

---

## Fil d'Ariane — Log Chronologique

| Date | Frégate | Phase | Action | Validé |
|------|---------|-------|--------|--------|
| 2026-07-07 | — | INIT | Création du repo OMNIS-WATCH sur GitHub | ✓ |
| 2026-07-07 | — | INIT | Structure des frégates initialisée (F01→F05 + _shared/) | ✓ |
| 2026-07-07 | _shared | FORGE | Schéma Pydantic (CodexSpecification, Sequence, Keyframe, etc.) | ✓ |
| 2026-07-07 | _shared | FORGE | ledger.py (load/save/update_gate/advance_state) | ✓ |
| 2026-07-07 | _shared | FORGE | paths.py (constantes de chemins inter-frégates) | ✓ |
| 2026-07-07 | — | FORGE | ledger.json initial (state: AWAITING_GATE_1, 4 portes PENDING) | ✓ |
| 2026-07-07 | — | FORGE | TRACKING/ créé (CAMPAIGN_LOG + TRANSFER_LOG) | ✓ |

---

*OMNIS-WATCH PRIMARIS — Version 1.0*
*Doctrine VERBUM appliquée*
