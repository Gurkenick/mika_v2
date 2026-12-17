import subprocess
import os

class MikaRotorFanController:
    def __init__(self, hysteresis=4.0):
        self.last_temp = None
        self.current_target = None
        self.hysteresis = hysteresis
        self.env = os.environ.copy()
        self.env["DISPLAY"] = ":0"

    def _compute_curve(self, temp):
        # Aerodynamische Eco-Hover-Kurve (niedrige RPM, kein Sägen)
        if temp <= 54.0:
            return 30
        elif temp <= 68.0:
            # Sanfter linearer Anstieg von 30% (54°C) auf 50% (68°C)
            return int(30 + ((temp - 54.0) / 14.0) * 20)
        elif temp <= 78.0:
            return int(50 + ((temp - 68.0) / 10.0) * 35)
        else:
            return 90

    def update(self, temp):
        # Hysterese-Check: Nichts tun, wenn Temperatur innerhalb von ±4°C stabil bleibt!
        if self.last_temp is not None and abs(temp - self.last_temp) < self.hysteresis:
            return None

        target = self._compute_curve(temp)
        if target == self.current_target:
            self.last_temp = temp
            return None

        try:
            subprocess.run(
                ["nvidia-settings", "-a", "[gpu:0]/GPUFanControlState=1", "-a", f"[fan:0]/GPUTargetFanSpeed={target}"],
                env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1.0
            )
            self.last_temp = temp
            self.current_target = target
            return f"[ROTOR_FAN_HOVER] Temp:{temp:.0f}°C -> Lüfter:{target}% (Hysterese ±{self.hysteresis:.0f}°C)"
        except Exception:
            return None

    def restore_auto(self):
        try:
            subprocess.run(
                ["nvidia-settings", "-a", "[gpu:0]/GPUFanControlState=0"],
                env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1.0
            )
        except Exception:
            pass
