import os, struct, mmap, time, threading
import numpy as np
import pygame
import moderngl

SHM_FILE = "/dev/shm/mika_cmd.bin"
PACKET_SIZE = 64

if not os.path.exists(SHM_FILE):
    with open(SHM_FILE, "wb") as f:
        f.write(bytes(PACKET_SIZE))

class MikaDualStreamEngine:
    def __init__(self, width=1280, height=720):
        self.width = width
        self.height = height
        self.running = True
        self.buffers = [np.zeros(16, dtype=np.float32), np.zeros(16, dtype=np.float32)]
        self.active_read_idx = 0
        self.lock = threading.Lock()

        pygame.init()
        pygame.display.set_caption("MIKA v2 - GTX 980 Ti Dual-Stream Dekoder")
        pygame.display.set_mode((self.width, self.height), pygame.OPENGL | pygame.DOUBLEBUF)
        self.ctx = moderngl.create_context()

        self.prog = self.ctx.program(
            vertex_shader="""
                #version 330
                in vec2 in_vert;
                void main() { gl_Position = vec4(in_vert, 0.0, 1.0); }
            """,
            fragment_shader="""
                #version 330
                uniform float u_cmd[16];
                uniform vec2 u_res;
                out vec4 f_color;

                void main() {
                    vec2 uv = gl_FragCoord.xy / u_res;
                    vec2 center = vec2(u_cmd[1], u_cmd[2]);
                    float radius = u_cmd[3];
                    float freq   = u_cmd[4];
                    float alarm  = u_cmd[5];
                    float t      = u_cmd[15];

                    vec2 diff = uv - center;
                    float d = length(diff) + 0.0001;
                    float v_doppler = clamp(u_cmd[6], -0.85, 0.85); // Geschwindigkeit (-1..+1)
                    float cos_theta = diff.x / d;                     // Winkel zur Bewegungsrichtung
                    float doppler_factor = 1.0 / (1.0 - v_doppler * cos_theta);
                    float wave = sin((d * doppler_factor - t * 0.25) * freq) * 0.5 + 0.5;
                    float ring = smoothstep(0.012, 0.004, abs(d * doppler_factor - radius));
                    float grid = step(0.985, fract(uv.x * 20.0)) + step(0.985, fract(uv.y * 12.0));

                    // Blauverschiebung bei Stauchung (>1), Rotverschiebung bei Dehnung (<1)
                    float shift = clamp((doppler_factor - 1.0) * 1.5, -1.0, 1.0);
                    vec3 doppler_col = mix(vec3(0.0, 0.85, 0.95), vec3(0.2, 0.4, 1.0), max(0.0, shift));
                    doppler_col = mix(doppler_col, vec3(1.0, 0.25, 0.05), max(0.0, -shift));
                    vec3 base_col = mix(doppler_col, vec3(1.0, 0.1, 0.1), alarm);
                    vec3 col = base_col * (ring * 1.4 + wave * 0.15 * smoothstep(0.6, 0.0, d));
                    col += vec3(0.05, 0.12, 0.15) * grid;

                    f_color = vec4(col, 1.0);
                }
            """
        )

        quad = self.ctx.buffer(np.array([-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0], dtype="f4"))
        self.vao = self.ctx.simple_vertex_array(self.prog, quad, "in_vert")
        self.prog["u_res"].value = (float(self.width), float(self.height))

    def compute_stream_worker(self):
        with open(SHM_FILE, "r+b") as f:
            mm = mmap.mmap(f.fileno(), PACKET_SIZE)
            t0 = time.monotonic()
            while self.running:
                now = time.monotonic() - t0
                mm.seek(0)
                raw = mm.read(PACKET_SIZE)
                cmd = np.frombuffer(raw, dtype=np.float32).copy()

                cmd = np.nan_to_num(cmd, nan=0.0, posinf=1.0, neginf=0.0)
                cmd[1] = np.clip(cmd[1], 0.0, 1.0)
                cmd[2] = np.clip(cmd[2], 0.0, 1.0)
                cmd[3] = np.clip(cmd[3], 0.01, 0.8)
                cmd[4] = np.clip(cmd[4], 1.0, 250.0)
                cmd[5] = np.clip(cmd[5], 0.0, 1.0)
                if cmd[0] == 0.0:
                    cmd[1] = 0.5 + 0.15 * np.cos(now * 0.8)
                    cmd[2] = 0.5 + 0.15 * np.sin(now * 0.8)
                    cmd[3] = 0.18 + 0.04 * np.sin(now * 2.0)
                    cmd[4] = 45.0
                    cmd[5] = 0.0

                cmd[15] = now
                write_idx = 1 - self.active_read_idx
                self.buffers[write_idx][:] = cmd
                with self.lock:
                    self.active_read_idx = write_idx
                time.sleep(0.008)

    def run_display_stream(self):
        t_compute = threading.Thread(target=self.compute_stream_worker, daemon=True)
        t_compute.start()
        clock = pygame.time.Clock()
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    self.running = False
            with self.lock:
                current_cmd = self.buffers[self.active_read_idx]
            self.prog["u_cmd"].write(current_cmd.tobytes())
            self.ctx.clear(0.01, 0.02, 0.03)
            self.vao.render(moderngl.TRIANGLE_STRIP)
            pygame.display.flip()
            clock.tick(60)
        pygame.quit()

if __name__ == "__main__":
    engine = MikaDualStreamEngine()
    engine.run_display_stream()
