import subprocess
import time

class MikaAdaptiveEQ:
    def __init__(self, cooldown_seconds=60.0):
        self.current_profile = None
        self.module_id = None
        self.last_switch_time = 0.0
        self.cooldown_seconds = cooldown_seconds

    def _get_default_sink(self):
        try:
            out = subprocess.check_output(["pactl", "get-default-sink"], encoding="utf-8").strip()
            if out and "mika_eq" not in out:
                return out
        except Exception:
            pass
        return None

    def apply_profile(self, voice_flag, sonar_clarity, rms):
        now = time.monotonic()
        # Harte 60-Sekunden-Schutzsperre gegen häufiges Umschalten / Knacken!
        if self.current_profile is not None and (now - self.last_switch_time) < self.cooldown_seconds:
            return None

        # Sanfte, ohrenschonende Kurven (Höhen ab 8 kHz leicht gedämpft -> kein Piercing!)
        if rms < 150:
            target = "NEUTRAL_SOFT"
            coeffs = "0,0,0,0,0,0,0,0,0,0,-0.5,-1,-1.5,-2,-2"
        elif sonar_clarity < 3.5:
            target = "SONAR_WARM"
            coeffs = "-1.5,-2,-1.5,0,0.5,1,1.5,1.5,1,0,-0.5,-1,-1.5,-2,-2"
        elif voice_flag == 1.0:
            target = "DIALOG_SANFT"
            coeffs = "-1,-0.5,0,0,0.5,1.5,2,2,1.5,0.5,-0.5,-1,-1.5,-2,-2"
        else:
            target = "KINO_WARM"
            coeffs = "2,1.5,0.5,0,-0.5,0,0,0.5,1,1,0,-0.5,-1,-1.5,-2"

        if target == self.current_profile:
            return None

        master_sink = self._get_default_sink()
        if not master_sink:
            return None

        try:
            if self.module_id:
                subprocess.run(["pactl", "unload-module", str(self.module_id)], stderr=subprocess.DEVNULL)

            cmd = [
                "pactl", "load-module", "module-ladspa-sink",
                "sink_name=mika_eq_sink",
                f"master={master_sink}",
                "plugin=mbeq_1197",
                "label=mbeq",
                f"control={coeffs}"
            ]
            mod_id = subprocess.check_output(cmd, encoding="utf-8", stderr=subprocess.DEVNULL).strip()
            subprocess.run(["pactl", "set-default-sink", "mika_eq_sink"], stderr=subprocess.DEVNULL)

            self.module_id = mod_id
            self.current_profile = target
            self.last_switch_time = now
            return f"[AUDIO_EQ_SYNC] Sanft-Profil -> {target} (Cooldown: 60s)"
        except Exception:
            return None

    def cleanup(self):
        if self.module_id:
            subprocess.run(["pactl", "unload-module", str(self.module_id)], stderr=subprocess.DEVNULL)
