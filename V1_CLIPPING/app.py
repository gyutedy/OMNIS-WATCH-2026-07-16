"""
OMNIS-WATCH V1 — Interface Death Watch
Upload • Timeline • Volume • Texte → Clip 9:16

Lancer : streamlit run V1_CLIPPING/app.py
"""
import streamlit as st
import tempfile
import os
import json
import subprocess
from pathlib import Path
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from clip import clip_video, get_video_info

# ─── Configuration page ───
st.set_page_config(
    page_title="OMNIS-WATCH V1",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Style Death Watch ───
st.markdown("""
<style>
    /* Fond global */
    .stApp { background-color: #0a0a0a; }
    
    /* Titres */
    h1, h2, h3 { color: #e0e0e0 !important; letter-spacing: 2px; }
    h1 { border-bottom: 1px solid #333; padding-bottom: 10px; }
    
    /* Texte */
    .stMarkdown, p, span, label { color: #c0c0c0 !important; }
    
    /* Bouton primaire (la Porte) */
    .stButton > button[kind="primary"] {
        background-color: #8b0000 !important;
        color: #e0e0e0 !important;
        border: 1px solid #5a0000 !important;
        border-radius: 2px !important;
        font-weight: bold !important;
        letter-spacing: 3px !important;
        text-transform: uppercase !important;
        padding: 12px 24px !important;
        transition: all 0.2s !important;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #a00000 !important;
        border-color: #8b0000 !important;
    }
    
    /* Bouton secondaire */
    .stButton > button {
        background-color: #1a1a1a !important;
        color: #c0c0c0 !important;
        border: 1px solid #333 !important;
        border-radius: 2px !important;
    }
    .stButton > button:hover {
        border-color: #8b0000 !important;
        color: #e0e0e0 !important;
    }
    
    /* Sliders */
    .stSlider > div > div > div > div {
        background-color: #8b0000 !important;
    }
    
    /* File uploader */
    .stFileUploader > div {
        border: 1px dashed #333 !important;
        background-color: #111 !important;
        border-radius: 2px !important;
    }
    .stFileUploader > div:hover {
        border-color: #8b0000 !important;
    }
    
    /* Radio buttons */
    .stRadio > div { color: #c0c0c0 !important; }
    
    /* Metrics */
    .stMetric { background-color: #111; border: 1px solid #333; padding: 10px; border-radius: 2px; }
    .stMetric label { color: #888 !important; font-size: 0.8em !important; text-transform: uppercase; letter-spacing: 1px; }
    .stMetric value { color: #e0e0e0 !important; }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #1a1a1a !important;
        color: #c0c0c0 !important;
        border: 1px solid #333 !important;
        border-radius: 2px !important;
    }
    
    /* Code blocks (log terminal) */
    .stCodeBlock {
        background-color: #0d0d0d !important;
        border: 1px solid #333 !important;
        border-radius: 2px !important;
    }
    .stCodeBlock pre {
        font-family: 'Courier New', monospace !important;
        font-size: 0.85em !important;
    }
    
    /* Dividers */
    .stDivider { border-color: #333 !important; }
    
    /* Alerts */
    .stAlert { border-radius: 2px !important; }
    
    /* Caption */
    .stCaption { color: #666 !important; font-family: 'Courier New', monospace !important; }
    
    /* Hide footer */
    footer { display: none !important; }
    
    /* Hide hamburger menu */
    #MainMenu { display: none !important; }
</style>
""", unsafe_allow_html=True)


# ─── Header ───
col_title, col_branch = st.columns([4, 1])
col_title.markdown("# ⚔️ OMNIS-WATCH V1")
col_branch.markdown(
    f'<div style="text-align:right; color:#666; font-family:Courier New,monospace; '
    f'font-size:0.8em; margin-top:20px;">BRANCHE: omniswatchv1</div>',
    unsafe_allow_html=True
)


# ─── Helpers ───
def to_ts(seconds: float) -> str:
    """Convertit des secondes en HH:MM:SS.mmm"""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def extract_waveform(video_path: str, samples: int = 200) -> tuple:
    """Extrait l'enveloppe audio pour affichage waveform."""
    try:
        import librosa
        y, sr = librosa.load(video_path, sr=22050, mono=True)
        if len(y) == 0:
            return None, None
        # Découper en segments et prendre l'amplitude max
        chunk_size = max(1, len(y) // samples)
        envelope = []
        for i in range(0, len(y), chunk_size):
            chunk = y[i:i + chunk_size]
            envelope.append(np.max(np.abs(chunk)))
        return np.array(envelope), sr
    except Exception:
        return None, None


def plot_waveform(envelope: np.ndarray, in_sec: float, out_sec: float, duration: float) -> BytesIO:
    """Génère un plot waveform avec marqueurs IN/OUT."""
    fig, ax = plt.subplots(figsize=(10, 1.8), facecolor="#0a0a0a")
    ax.set_facecolor("#0a0a0a")
    
    x = np.linspace(0, duration, len(envelope))
    ax.fill_between(x, envelope, color="#333", height=1)
    ax.fill_between(x, -envelope, color="#333")
    
    # Zone sélectionnée (entre IN et OUT)
    mask = (x >= in_sec) & (x <= out_sec)
    ax.fill_between(x[mask], envelope[mask], color="#8b0000", alpha=0.8)
    ax.fill_between(x[mask], -envelope[mask], color="#8b0000", alpha=0.8)
    
    # Lignes IN/OUT
    ax.axvline(x=in_sec, color="#e0e0e0", linewidth=1, linestyle="--", alpha=0.7)
    ax.axvline(x=out_sec, color="#e0e0e0", linewidth=1, linestyle="--", alpha=0.7)
    
    ax.set_xlim(0, duration)
    ax.set_ylim(-1, 1)
    ax.set_xlabel("Temps (s)", color="#666", fontsize=8)
    ax.tick_params(colors="#666", labelsize=7)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color("#333")
    ax.spines["left"].set_color("#333")
    
    plt.tight_layout()
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=80, facecolor="#0a0a0a")
    plt.close(fig)
    buf.seek(0)
    return buf


# ─── Zone d'upload ───
st.markdown("### 📥 Source")
uploaded = st.file_uploader("", type=["mp4", "mkv", "avi", "mov", "webm"], label_visibility="collapsed")

if uploaded is not None:
    # Sauvegarder
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    input_path = output_dir / f"input_{uploaded.name}"
    with open(input_path, "wb") as f:
        f.write(uploaded.read())

    # Infos vidéo
    try:
        info = get_video_info(str(input_path))
        streams = info.get("streams", [])
        v_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
        a_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})
        duration = float(info.get("format", {}).get("duration", 0))
        vw = int(v_stream.get("width", 0))
        vh = int(v_stream.get("height", 0))
        fps_str = v_stream.get("r_frame_rate", "?")
        has_audio = a_stream is not None
    except Exception as e:
        st.error(f"Erreur lecture vidéo : {e}")
        duration = 60.0
        vw = vh = 0
        has_audio = False

    # ─── Infos vidéo ───
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Résolution", f"{vw}×{vh}")
    col2.metric("Durée", f"{duration:.1f}s")
    col3.metric("Audio", "OUI" if has_audio else "NON")
    col4.metric("FPS", fps_str)

    st.divider()

    # ─── Prévisualisation vidéo source ───
    st.markdown("### 🎬 Source")
    with open(input_path, "rb") as f:
        st.video(f.read())

    st.divider()

    # ─── Timeline + Waveform ───
    st.markdown("### ⏱ Timeline")

    col_in, col_dur, col_out = st.columns([2, 1, 2])

    with col_in:
        in_seconds = st.slider(
            "IN (début)",
            0.0, max(duration, 0.1), 0.0, 0.1,
            help="Position de début du clip"
        )

    with col_out:
        out_seconds = st.slider(
            "OUT (fin)",
            0.0, max(duration, 0.1), min(duration, 10.0), 0.1,
            help="Position de fin du clip"
        )

    with col_dur:
        clip_dur = max(0, out_seconds - in_seconds)
        st.metric("Durée du clip", f"{clip_dur:.1f}s")

    # Waveform
    if has_audio:
        with st.spinner("Extraction waveform..."):
            envelope, sr = extract_waveform(str(input_path))
        if envelope is not None:
            wave_buf = plot_waveform(envelope, in_seconds, out_seconds, duration)
            st.image(wave_buf, use_container_width=True)
        else:
            st.caption("Waveform indisponible")
    else:
        st.caption("Pas de piste audio — waveform indisponible")

    st.caption(f"IN: `{to_ts(in_seconds)}` | OUT: `{to_ts(out_seconds)}` | Durée: `{clip_dur:.1f}s`")

    st.divider()

    # ─── Format + Texte + Volume ───
    col_format, col_text, col_audio = st.columns(3)

    with col_format:
        st.markdown("### 📐 Format")
        format_preset = st.radio(
            "Preset",
            options=["9:16 (1080×1920)", "16:9 (1920×1080)", "1:1 (1080×1080)"],
            label_visibility="collapsed"
        )

        if "9:16" in format_preset:
            width, height = 1080, 1920
        elif "16:9" in format_preset:
            width, height = 1920, 1080
        else:
            width, height = 1080, 1080

        st.caption(f"Output: {width}×{height}")

    with col_text:
        st.markdown("### 📝 Texte")
        text = st.text_input("Contenu", placeholder="Ex: The officer locks on...", label_visibility="collapsed")
        text_pos = st.radio("Position", ["Bas", "Haut"], horizontal=True, label_visibility="collapsed")
        text_size = st.slider("Taille", 32, 96, 56, label_visibility="collapsed")

    with col_audio:
        st.markdown("### 🔊 Volume")
        volume = st.slider("Volume audio", 0, 200, 100, 5, help="100% = volume original")
        st.caption(f"{volume}% du volume original")

    st.divider()

    # ─── Bouton Générer (la Porte) ───
    col_btn, col_reset = st.columns([3, 1])

    generate = col_btn.button(
        "⚔  GÉNÉRER  ⚔",
        type="primary",
        use_container_width=True,
        disabled=(clip_dur <= 0)
    )

    if col_reset.button("🔄 Réinitialiser", use_container_width=True):
        for f in output_dir.glob("input_*"):
            try:
                f.unlink()
            except:
                pass
        st.rerun()

    # ─── Génération + Log ───
    if generate and clip_dur > 0:
        output_path = str(output_dir / "clip.mp4")

        with st.spinner("Exécution..."):
            try:
                result = clip_video(
                    input_path=str(input_path),
                    output_path=output_path,
                    in_timestamp=to_ts(in_seconds),
                    out_timestamp=to_ts(out_seconds),
                    width=width,
                    height=height,
                    text=text if text else None,
                    text_position="bottom" if text_pos == "Bas" else "top",
                    text_fontsize=text_size,
                    volume=volume,
                )

                # ─── Log opérateur ───
                st.divider()
                st.markdown("### 📋 Log Opérateur")
                log_lines = []
                log_lines.append(f"> ffmpeg -ss {to_ts(in_seconds)} -to {to_ts(out_seconds)} -i {input_path.name}")
                log_lines.append(f"> -vf scale={width}:{height},setsar=1" + (f",drawtext=..." if text else ""))
                log_lines.append(f"> -c:v libx264 -crf 18 -preset fast -c:a aac -b:a 128k")
                log_lines.append(f"> ✅ Clip généré : {output_path}")
                log_lines.append(f">    Durée: {clip_dur:.1f}s | Format: {width}×{height} | Volume: {volume}%")
                if text:
                    log_lines.append(f">    Texte: \"{text}\" ({text_pos.lower()}, {text_size}px)")

                st.code("\n".join(log_lines), language="bash")

                # ─── Aperçu + Download ───
                st.divider()
                st.markdown("### 🎯 Résultat")
                with open(output_path, "rb") as f:
                    video_bytes = f.read()
                    st.video(video_bytes)

                    st.download_button(
                        "📥 Télécharger le clip",
                        video_bytes,
                        file_name="omnis_clip.mp4",
                        mime="video/mp4",
                        use_container_width=True,
                    )

                # Taille du fichier
                file_size = os.path.getsize(output_path) / (1024 * 1024)
                st.caption(f"Taille: {file_size:.1f} MB | {width}×{height} | {clip_dur:.1f}s")

            except Exception as e:
                st.error(f"❌ Erreur : {e}")
                st.code(f"> ❌ FFmpeg error:\n> {e}", language="bash")

else:
    st.markdown(
        '<div style="text-align:center; padding:60px; color:#444; '
        'font-family:Courier New,monospace; font-size:0.9em;">'
        '↑ Déposer une vidéo pour commencer<br>'
        '<span style="font-size:0.8em; color:#333;">'
        'Formats acceptés : MP4, MKV, AVI, MOV, WEBM'
        '</span></div>',
        unsafe_allow_html=True
    )
