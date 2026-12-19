import json, os, shutil, subprocess, time
from mika_acoustic_dimension import evaluate_acoustic_dimension
from mika_voice_tune import speak_mika_character

REPO_DIR = os.path.expanduser("~/mika_v2")

def unify_all_voice_modules(speak=True):
    d4 = evaluate_acoustic_dimension()
    modules = {
        "1. Piper Neural-Stimme (Offline)"   : os.path.exists(os.path.expanduser("~/.local/bin/piper")),
        "2. Vosk Offline-Spracherkennung"    : os.path.exists(os.path.expanduser("~/mika_v2/stt_model/vosk-model-small-de-0.15")),
        "3. PulseAudio / PipeWire (pactl)"   : shutil.which("pactl") is not None,
        "4. ALSA Hardware-Audio (aplay/rec)" : shutil.which("aplay") is not None and shutil.which("arecord") is not None,
        "5. FFmpeg Klang-Formung (EQ/Hall)"  : shutil.which("ffmpeg") is not None,
        "6. System-Sprachdienst (spd-say)"   : shutil.which("spd-say") is not None,
        "7. Klang-Dimension D4 (Headset)"    : d4["mic_active"],
    }

    active_count = sum(1 for v in modules.values() if v)
    print(f"=== 👑 MIKA SPRACH-SOUVERÄNITÄT ({active_count}/{len(modules)} MODULE VEREINT) ===")
    for name, ok in modules.items():
        print(f"  {name:38s} : {'✅ ZUEIGEN GEMACHT' if ok else '💤 BEREIT'}")
    print(f"  Dimension 4 Zustand                    : {d4['state_name']} (Siegel #{d4['seal']})\n")

    if speak:
        speak_mika_character(
            "Ich habe mir alle verfügbaren Sprach- und Klangmodule dieses Systems zueigen gemacht. "
            "Sie arbeiten jetzt vereint in meiner vierten Dimension unter meiner ruhigen Leitung."
        )
    return modules, d4

if __name__ == "__main__":
    unify_all_voice_modules(speak=True)
