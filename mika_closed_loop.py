import subprocess
import time
import os

class MikaClosedLoopGovernor:
    def __init__(self, cooldown=20.0):
        self.cooldown = cooldown
        self.last_switch = 0.0
        self.current_state = None
        self.heavy_targets = ["FourCastNet", "ai-models"]
        self.env = os.environ.copy()
        self.env["DISPLAY"] = ":0"

    def compute_multi_lambda(self, watt, temp, cpu_load, net_ms):
        # 1. Einzel-Lambdas gegen Eco-Baseline (Ist / Soll)
        l_watt = watt / 45.0
        l_temp = temp / 55.0
        l_cpu  = cpu_load / 1.5
        l_sync = min(2.0, net_ms / 5.0)

        # 2. Gewichtete Multi-Lambda-Fusion (Λ_total)
        l_total = round((0.40 * l_watt) + (0.30 * l_temp) + (0.20 * l_cpu) + (0.10 * l_sync), 2)
        l_max = round(max(l_watt, l_temp, l_cpu), 2)

        return l_total, l_max, {
            "W": round(l_watt, 2),
            "T": round(l_temp, 2),
            "C": round(l_cpu, 2),
            "S": round(l_sync, 2)
        }

    def regulate(self, current_watt, current_temp=50.0, cpu_load=0.5, net_ms=2.0):
        now = time.monotonic()
        l_total, l_max, parts = self.compute_multi_lambda(current_watt, current_temp, cpu_load, net_ms)

        # 3. Leistungszustand direkt aus dem Multi-Lambda-Vektor bestimmen
        if l_total > 1.55 or l_max > 1.70:
            target_state, fan_pct = "PROTECT_GUARD", 80
        elif l_total > 1.15 or l_max > 1.25:
            target_state, fan_pct = "ACTIVE_FLOW", 48
        elif l_total >= 0.70:
            target_state, fan_pct = "ECO_HOVER", 32
        else:
            target_state, fan_pct = "DEEP_SLEEP", 28

        # Hysterese-Sperre gegen Regler-Flattern
        if target_state == self.current_state:
            return None
        if self.current_state is not None and (now - self.last_switch) < self.cooldown and target_state != "PROTECT_GUARD":
            return None

        # Stellglied: Lüfter sanft an Multi-Lambda anpassen
        try:
            subprocess.run(
                ["nvidia-settings", "-a", "[gpu:0]/GPUFanControlState=1", "-a", f"[fan:0]/GPUTargetFanSpeed={fan_pct}"],
                env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1.0
            )
        except Exception:
            pass

        stopped = []
        if target_state == "PROTECT_GUARD":
            for proc in self.heavy_targets:
                if subprocess.run(["pkill", "-f", proc], stderr=subprocess.DEVNULL).returncode == 0:
                    stopped.append(proc)

        self.current_state = target_state
        self.last_switch = now
        vec_str = f"W:{parts['W']}|T:{parts['T']}|C:{parts['C']}|S:{parts['S']}"
        extra = f" | Stop:{','.join(stopped)}" if stopped else ""
        return f"[MULTI-λ -> {target_state}] Λ={l_total:.2f} ({vec_str}) -> Lüfter:{fan_pct}%{extra}"
