"""
OMNIS-WATCH V1 — Schéma Pydantic partagé
Contrat d'interface inter-frégates.
Toutes les frégates importent depuis ici pour valider le Codex.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Literal


# ─── Types énumérés ───

ModeType = Literal["VERSUS", "COMMENTARY"]
SequenceType = Literal["context", "action", "climax"]
TextStyleType = Literal["default", "emphasis", "climax_uppercase"]
TransitionType = Literal["HARD_CUT", "FLASH_WHITE", "GLITCH", "ZOOM_SLAM"]


# ─── Modèles de base ───

class Keyframe(BaseModel):
    """Point de tracking normalisé (0-100%)."""
    frame: int
    x: float = Field(ge=0, le=100, description="Position X en pourcentage")
    y: float = Field(ge=0, le=100, description="Position Y en pourcentage")


class TrackingData(BaseModel):
    """Données de tracking pour le segment de climax."""
    keyframes: List[Keyframe]
    radius_percent: float = Field(default=12.0, ge=1, le=50)


class VideoSettings(BaseModel):
    """Référence au fichier vidéo segmenté."""
    file: str
    preset_4k: bool = True


class TextSettings(BaseModel):
    """Texte d'écran calibré pour le segment."""
    content: str
    style: TextStyleType = "default"
    oracle_summary: Optional[str] = None
    word_count: Optional[int] = None
    calibrated_for_seconds: Optional[float] = None


class FXFlags(BaseModel):
    """Drapeaux d'effets visuels par segment."""
    dark_overlay: bool = False
    shake: bool = False
    zoom_climax: bool = False


# ─── Séquence (unité atomique de la timeline) ───

class Sequence(BaseModel):
    """Une séquence dans la master_timeline du Codex."""
    id: str
    type: SequenceType
    start_frame: int = Field(ge=0)
    end_frame: int = Field(ge=0)
    duration_seconds: float = Field(gt=0)
    video: VideoSettings
    text: TextSettings
    fx: FXFlags = Field(default_factory=FXFlags)
    tracking: Optional[TrackingData] = None
    transition_in: TransitionType = "HARD_CUT"
    transition_out: TransitionType = "HARD_CUT"


# ─── Settings globaux ───

class GlobalSettings(BaseModel):
    """Paramètres techniques globaux du projet."""
    fps: int = Field(default=30, ge=1, le=120)
    width: int = Field(default=1080, ge=1)
    height: int = Field(default=1920, ge=1)
    music_file: Optional[str] = None
    music_volume: float = Field(default=0.75, ge=0, le=1)


# ─── Codex de Spécification (le Ledger) ───

class ChampionBrief(BaseModel):
    """Brief du Champion (Porte 1)."""
    mode: Optional[ModeType] = None
    territory: Optional[str] = None
    specimen: Optional[str] = None
    demon: Optional[str] = None
    secret_weapon: str = "Text-driven narrative automation"


class GateRecord(BaseModel):
    """Historique de validation d'une Porte."""
    gate: int = Field(ge=1, le=4)
    timestamp: Optional[str] = None
    decision: Literal["PENDING", "APPROVED", "REJECTED"] = "PENDING"
    notes: Optional[str] = None


class F01Manifest(BaseModel):
    """Manifeste de sortie de F01."""
    segments_extracted: int = 0
    tracking_computed: bool = False
    yolo_model: str = "yolov8n"
    detection_class: Optional[str] = None


class F05Config(BaseModel):
    """Configuration de F05 (camouflage)."""
    source_chassis: str = "CRUSADER/F04_HELBRECHT"
    crf: int = 18
    loudnorm_target: int = -14
    sfx_volume: float = Field(default=0.75, ge=0, le=1)


class CodexSpecification(BaseModel):
    """
    Le Codex de Spécification — le Ledger de OMNIS-WATCH.
    C'est la mémoire nomade qui voyage d'une frégate à l'autre.
    """
    verbum_model: str = "BETA_RUBICON_PRIMARIS"
    project_id: str
    state: str = "AWAITING_GATE_1"
    champion_brief: ChampionBrief = Field(default_factory=ChampionBrief)
    gate_history: List[GateRecord] = Field(default_factory=list)
    global_settings: GlobalSettings = Field(default_factory=GlobalSettings)
    master_timeline: List[Sequence] = Field(default_factory=list)
    f01_manifest: F01Manifest = Field(default_factory=F01Manifest)
    f05_config: F05Config = Field(default_factory=F05Config)
