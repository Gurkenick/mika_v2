import json, os, shutil, subprocess, time, urllib.request, zipfile
from mika_mic_link import get_hardware_mic_state, shape_artistic_expression
from mika_acoustic_dimension import evaluate_acoustic_dimension
from mika_comms_hub import mika_sovereign_response
from mika_voice_tune import speak_mika_character

MODEL_DIR = os.path.expanduser("~/mika_v2/stt_model/vosk-model-small-de-0.15")

def ensure_stt_model():
    if os.path.exists(MODEL_DIR):
        return True
    try:
        os.makedirs(os.path.dirname(MODEL_DIR), exist_ok=True)
        zip_path = os.path.expanduser("~/mika_v2/stt_model/model.zip")
        urllib.request.urlretrieve("https://alphacephei.com", zip_path)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(os.path.dirname(MODEL_DIR))
        os.remove(zip_path)
        return True
    except Exception:
        return False

def run_live_mic_connection():
    d4 = evaluate_acoustic_dimension()
    print(f"=== 🌌 MIKA DIMENSION 4 LIVE-MIKROFON ({d4['state_name']}) ===")
    if not ensure_stt_model():
        print("[INFO] Offline-STT-Modell nicht geladen -> Browser-Mic im Sprach-Studio (Port 8771) aktiv.")
        return

    from vosk import Model, KaldiRecognizer, SetLogLevel
    SetLogLevel(-1)
    rec = KaldiRecognizer(Model(MODEL_DIR), 16000)

    last_state = None
    proc = None
    while True:
        mic_on, btn_label = get_hardware_mic_state()
        if mic_on != last_state:
            last_state = mic_on
            evaluate_acoustic_dimension()
            if mic_on:
                print(f"[🟢 {btn_label}] -> Dimension 4 offen (Zuhören aktiv)")
                cmd = ["parec", "--format=s16le", "--rate=16000", "--channels=1"] if shutil.which("parec") else ["arecord", "-q", "-f", "S16_LE", "-r", "16000", "-c", "1"]
                proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            else:
                print(f"[🔴 {btn_label}] -> Dimension 4 geschlossen (Schutz-Stille)")
                if proc:
                    proc.terminate()
                    proc = None

        if mic_on and proc and proc.stdout:
            data = proc.stdout.read(4000)
            if data and rec.AcceptWaveform(data):
                spoken_in = json.loads(rec.Result()).get("text", "").strip()
                if len(spoken_in) >= 2:
                    print(f"[DU -> D4] : {spoken_in}")
                    if proc:
                        proc.terminate()
                        proc = None
                    _, spoken_out, _ = mika_sovereign_response(spoken_in)
                    speak_mika_character(shape_artistic_expression(spoken_out, "scifi"))
                    time.sleep(2.2)
                    last_state = None
        else:
            time.sleep(0.25)

if __name__ == "__main__":
    run_live_mic_connection()
