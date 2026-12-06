"""Generate the Kazakh and Russian voice clips for every card, sub-step, request and phrase.

Run from the repository root:
    pip install piper-tts
    # put these Piper voices (model + .json) into voices/:
    #   kk_KZ-issai-high   (ISSAI KazakhTTS, CC-BY 4.0) — speaker 3
    #   ru_RU-dmitri-medium (CC0)
    python3 src/tts_gen.py
Needs ffmpeg on PATH.
"""
import json
import os
import subprocess
import tempfile
import wave
import warnings

warnings.filterwarnings("ignore")
from piper import PiperVoice, SynthesisConfig  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, "src", "content.json"), encoding="utf8"))
VOICES = os.path.join(ROOT, "voices")

items = []  # (file key, Kazakh text, Russian text)
for k, c in C["cards"].items():
    items.append((k, c["skk"], c["sru"]))
for subs in C["subs"].values():
    for s in subs:
        items.append((s["id"], s["skk"], s["sru"]))
for n in C["needs"]:
    items.append(("need_" + n["id"], n["skk"], n["sru"]))
for k, p in C["phrases"].items():
    items.append(("p_" + k, p["kk"], p["ru"]))

voices = {
    "kk": (PiperVoice.load(os.path.join(VOICES, "kk_KZ-issai-high.onnx")), SynthesisConfig(speaker_id=3, length_scale=1.12, volume=0.9)),
    "ru": (PiperVoice.load(os.path.join(VOICES, "ru_RU-dmitri-medium.onnx")), SynthesisConfig(length_scale=1.08, volume=0.9)),
}

made = 0
for lang, (voice, cfg) in voices.items():
    out_dir = os.path.join(ROOT, "audio", lang)
    os.makedirs(out_dir, exist_ok=True)
    for key, kk, ru in items:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = tmp.name
        with wave.open(tmp_path, "wb") as wf:
            voice.synthesize_wav(kk if lang == "kk" else ru, wf, syn_config=cfg)
        subprocess.run([
            "ffmpeg", "-loglevel", "error", "-y", "-i", tmp_path,
            "-af", "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,apad=pad_dur=0.12,loudnorm=I=-18:TP=-2:LRA=7",
            "-ac", "1", "-ar", "22050", "-b:a", "48k", os.path.join(out_dir, key + ".mp3"),
        ], check=True)
        os.unlink(tmp_path)
        made += 1

print("clips:", made, "items:", len(items))
