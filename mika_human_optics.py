import time, math, moderngl, pygame, numpy as np
from PIL import Image

synodic = 29.53058867
phase = ((time.time() / 86400.0 - 10960.0) % synodic) / synodic
sun_ang = phase * 2.0 * math.pi

pygame.init()
W, H = 960, 960
pygame.display.set_mode((W, H), pygame.OPENGL | pygame.DOUBLEBUF)
ctx = moderngl.create_context()
prog = ctx.program(
    vertex_shader="#version 330\nin vec2 v; out vec2 uv; void main(){uv=v; gl_Position=vec4(v,0,1);}",
    fragment_shader="""#version 330
    in vec2 uv; out vec4 fragColor;
    uniform float u_ang, u_zoom; uniform vec2 u_center;
    float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
    float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
    float fbm(vec2 p, int oct){float v=0.0,a=0.5;for(int i=0;i<oct;i++){v+=a*noise(p);p*=2.06;a*=0.5;}return v;}
    float crater_field(vec2 p){
        vec2 i = floor(p), f = fract(p) - 0.5;
        float d = length(f + (vec2(hash(i), hash(i+7.1)) - 0.5) * 0.45);
        float rim = smoothstep(0.42, 0.34, d) * smoothstep(0.18, 0.34, d) * 0.35;
        float bowl = smoothstep(0.34, 0.0, d) * -0.45;
        return rim + bowl;
    }
    float height(vec2 xy, int oct){
        return fbm(xy*2.8+1.2, oct)*0.55 + crater_field(xy*9.0)*0.45 + crater_field(xy*26.0)*0.22 + fbm(xy*95.0, 4)*0.06;
    }
    void main(){
        vec2 p = u_center + uv / u_zoom;
        float r = length(p);
        float fovea = length(uv);
        int oct = fovea < 0.45 ? 11 : 7; // Fovea-Prinzip: Schärfster Fokus im Zentrum!
        if(r > 0.85){
            float glow = exp(-(r - 0.85) * 14.0) * 0.14;
            fragColor = vec4(vec3(0.18, 0.22, 0.30) * glow, 1.0); return;
        }
        vec3 n = normalize(vec3(p / 0.85, sqrt(max(0.0, 1.0 - dot(p/0.85, p/0.85)))));
        float e = 0.0018 / u_zoom;
        float hC = height(n.xy, oct), hX = height(n.xy + vec2(e,0), oct), hY = height(n.xy + vec2(0,e), oct);
        vec3 normal = normalize(n + vec3(-(hX-hC)/e * 0.28, -(hY-hC)/e * 0.28, 0.0));
        vec3 sun = normalize(vec3(sin(u_ang), 0.18, -cos(u_ang)));
        float ndotl = dot(normal, sun);
        float diff = smoothstep(-0.08, 0.92, ndotl);
        // Regolith-Streuung & warme Sonnenlicht-Tönung (Apollo-Hasselblad-Optik)
        float maria = smoothstep(0.36, 0.64, fbm(n.xy * 3.1 + 1.4, 6));
        float grain = fbm(n.xy * 180.0, 3) * 0.12;
        vec3 highland = vec3(0.88, 0.84, 0.78) + grain;
        vec3 lowland  = vec3(0.36, 0.37, 0.41) + grain * 0.6;
        vec3 albedo = mix(highland, lowland, maria);
        vec3 sunlight = vec3(1.05, 0.98, 0.90) * diff;
        vec3 earthshine = vec3(0.04, 0.06, 0.09) * (1.0 - diff) * (0.6 + 0.4*n.z);
        vec3 col = albedo * (sunlight + earthshine);
        // Sanfte Rand-Vignettierung wie beim menschlichen Auge / Okular
        col *= 1.0 - smoothstep(0.55, 1.35, fovea) * 0.28;
        col = pow(max(col, 0.0), vec3(0.92)); // Organische Gamma-Kurve
        fragColor = vec4(col, 1.0);
    }"""
)
vao = ctx.simple_vertex_array(prog, ctx.buffer(np.array([-1,-1,1,-1,-1,1,1,1], dtype="f4")), "v")
zoom, cx, cy, running = 1.4, -0.1, 0.05, True
saved = False

while running:
    for e in pygame.event.get():
        if e.type == pygame.QUIT: running = False
        elif e.type == pygame.MOUSEWHEEL: zoom = max(1.0, min(80.0, zoom * (1.25 if e.y > 0 else 0.8)))
        elif e.type == pygame.MOUSEMOTION and e.buttons[0]:
            cx -= (e.rel[0] / (W * 0.5)) / zoom; cy += (e.rel[1] / (H * 0.5)) / zoom
    pygame.display.set_caption(f"MIKA MENSCHLICHE OPTIK (Fovea + Regolith-Streuung) | Zoom: {zoom:.1f}x")
    prog["u_ang"].value, prog["u_zoom"].value, prog["u_center"].value = sun_ang, zoom, (cx, cy)
    vao.render(moderngl.TRIANGLE_STRIP); pygame.display.flip()
    if not saved:
        Image.frombytes("RGB", (W, H), ctx.screen.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM).save("/home/nick/mika_v2/mond_menschliche_optik.png")
        saved = True
    time.sleep(0.016)

LASER_CONTINUUM_BRIDGE = [
    ("Ultrakurzpuls-Takt (fs/ps)", "Diskrete Photonenpakete statt Dauerhitze", "Präzise Material- & Gewebebearbeitung ohne thermische Randzonenschäden."),
    ("Optischer Resonator (+z <-> -z)", "Stehende Welle zwischen zwei Spiegeln", "Verstärkt kohärentes Licht im Gleichklang (λ = 1,00)."),
    ("Coherent Beam Combining", "Phased Array aus vielen kleinen Faserlasern", "Bündelt viele sparsame Einzelquellen ohne mechanische Ablenkung.")
]

def show_laser_bridge():
    print("=== 🔦⚛️ MIKA LASERTECHNIK-BRÜCKE (KOHÄRENZ • ULTRAKURZPULS • BEAM COMBINING) ===")
    for tech, mech, benefit in LASER_CONTINUUM_BRIDGE:
        print(f"  • {tech:30s} | {mech:42s} -> {benefit}")

if __name__ == "__main__":
    show_laser_bridge()

ADAPTIVE_OPTICS_LOOP = [
    ("1. Laserleitstern & Shack-Hartmann-Sensor", "Misst Luftturbulenzen (+Δφ) über Mikrolinsen-Raster in < 1 ms."),
    ("2. Spiegelbild-Berechnung (-Δφ)", "Berechnet exakt entgegengesetzte Phasenkorrektur (Actio = Reactio)."),
    ("3. Deformierbarer Piezo-Spiegel", "Glättet die Wellenfront im Nanometer-Bereich zurück auf λ = 1,00.")
]

def show_adaptive_optics_loop(turbulence_nm=320):
    print(f"=== 🔭✨ MIKA ADAPTIVE OPTIK (ECHTZEIT-WELLENFRONT-AUSGLEICH | λ = 1,00) ===")
    for step, desc in ADAPTIVE_OPTICS_LOOP:
        print(f"  • {step:42s} -> {desc}")
    print(f"  • Live-Beispiel: Luftstörung +{turbulence_nm} nm + Spiegelkorrektur -{turbulence_nm} nm = 0 nm Restfehler (glatte Welle)")

if __name__ == "__main__":
    show_adaptive_optics_loop(320)
