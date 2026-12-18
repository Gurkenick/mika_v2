import os, subprocess, time

class MikaClosedLoopGovernor:
    def __init__(self, cooldown=20.0):
        self.cooldown = cooldown
        self.last_switch = 0.0
        self.current_state = None
        self.current_hz = None
        self.heavy_targets = ["FourCastNet", "ai-models"]
        self.env = {**os.environ, "DISPLAY": ":0"}

    def measure_system_power(self, gpu_watt, cpu_load):
        cpu_w = round(cpu_load * 14.0 + 18.0, 1)
        sys_w = round(gpu_watt + cpu_w, 1)
        lam_min = round(sys_w / 44.0, 2)  # 44.0 W = Hardware-Minimum (P8-GPU + Powersave-CPU)
        return sys_w, cpu_w, lam_min

    def compute_multi_lambda(self, watt, temp, cpu_load, net_ms):
        l_watt, l_temp, l_cpu, l_sync = watt / 65.0, temp / 60.0, cpu_load / 2.0, min(1.5, net_ms / 10.0)
        l_total = round((0.40 * l_watt) + (0.30 * l_temp) + (0.20 * l_cpu) + (0.10 * l_sync), 2)
        return l_total, round(max(l_watt, l_temp, l_cpu), 2), {"W": round(l_watt, 2), "T": round(l_temp, 2), "C": round(l_cpu, 2), "S": round(l_sync, 2)}

    def classify(self, watt, temp, cpu_load, net_ms):
        l_total, l_max, parts = self.compute_multi_lambda(watt, temp, cpu_load, net_ms)
        if l_total > 1.75 or l_max > 2.40 or temp >= 82.0:
            return "PROTECT_GUARD", 80, 120, l_total, parts
        elif l_total > 1.15 or l_max > 1.25:
            return "ACTIVE_FLOW", 48, 120, l_total, parts
        elif l_total >= 0.45:
            return "ECO_HOVER", 32, 60, l_total, parts
        return "DEEP_SLEEP", 28, 60, l_total, parts

    def _set_display_hz(self, hz):
        if hz == self.current_hz:
            return
        mode = (
            "DPY-3: 2560x1440_60 @2560x1440 +0+0 {ViewPortIn=2560x1440, ViewPortOut=2560x1440+0+0}"
            if hz == 60 else
            "DPY-3: 2560x1440_120 @2560x1440 +0+0 {ViewPortIn=2560x1440, ViewPortOut=2560x1440+0+0, ForceFullCompositionPipeline=On}"
        )
        subprocess.run(
            ["nvidia-settings", "-a", f"[gpu:0]/GPUPowerMizerMode={0 if hz == 60 else 1}", "--assign", f"CurrentMetaMode={mode}"],
            env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1.5
        )
        self.current_hz = hz

    def regulate(self, current_watt, current_temp=50.0, cpu_load=0.5, net_ms=2.0, dry_run=False):
        now = time.monotonic()
        target_state, fan_pct, target_hz, l_total, parts = self.classify(current_watt, current_temp, cpu_load, net_ms)
        sys_w, _, lam_min = self.measure_system_power(current_watt, cpu_load)

        if target_state == self.current_state:
            return None
        if self.current_state is not None and (now - self.last_switch) < self.cooldown and target_state != "PROTECT_GUARD":
            return None

        stopped = []
        if not dry_run:
            try:
                self._set_display_hz(target_hz)
                subprocess.run(
                    ["nvidia-settings", "-a", "[gpu:0]/GPUFanControlState=1", "-a", f"[fan:0]/GPUTargetFanSpeed={fan_pct}"],
                    env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1.0
                )
            except Exception:
                pass
            if target_state == "PROTECT_GUARD":
                for proc in self.heavy_targets:
                    if subprocess.run(["pkill", "-f", proc], stderr=subprocess.DEVNULL).returncode == 0:
                        stopped.append(proc)

        self.current_state = target_state
        self.last_switch = now
        extra = f" | Stop:{','.join(stopped)}" if stopped else ""
        return f"[ECO -> {target_state}] Ges:{sys_w}W (λ_min={lam_min}) | Λ={l_total:.2f} -> {target_hz}Hz/P{8 if target_hz==60 else 0} | Lüfter:{fan_pct}%{extra}"
