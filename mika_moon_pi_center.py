import time, math, moderngl, pygame, numpy as np
from PIL import Image

SIZE = 3840          # 4K-Gesamtbild, exakt in der Mitte zentriert
TILE = 960
SECTORS = 12         # 2 * pi / 12 Winkel-Sektoren rund um das Zentrum
synodic = 29.53058867
phase = ((time.time() / 86400.0 - 10960.0) % synodic) / synodic
sun_ang = phase * 2.0 * math.pi

pygame.init()
pygame.display.set_mode((TILE, TILE), pygame.OPENGL | pygame.DOUBLEBUF)
pygame.display.set_caption("MIKA PI-ZENTRUMS-PUZZLE (GTX 980 Ti)")
ctx = moderngl.create_context()
prog = ctx.program(
    vertex_shader="#version 330\nin vec2 v; out vec2 uv; uniform vec4 u_tile; void main(){uv=u_tile.xy + (v*0.5+0.5)*u_tile.zw; gl_Position=vec4(v,0,1);}",
    fragment_shader="""#version 330
    in vec2 uv; out vec4 fragColor; uniform float u_ang; uniform vec2 u_pi_sector;
    const float PI = 3.14159265359;
    float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
    float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
    float fbm(vec2 p){float v=0.0,a=0.5;for(int i=0;i<10;i++){v+=a*noise(p);p*=2.08;a*=0.5;}return v;}
    void main(){
        float r = length(uv);
        if(r > 0.85){ fragColor = vec4(0.008, 0.012, 0.025, 1.0); return; }
        float theta = atan(uv.y, uv.x) + PI;
        float in_sector = step(u_pi_sector.x, theta) * step(theta, u_pi_sector.y);
        vec3 n = normalize(vec3(uv / 0.85, sqrt(max(0.0, 1.0 - dot(uv/0.85, uv/0.85)))));
        float maria = smoothstep(0.35, 0.65, fbm(n.xy * 3.2 + 1.4));
        float craters = fbm(n.xy * (32.0 - r * 10.0)) * 0.30; // Höchste Schärfe im Zentrum!
        vec3 normal = normalize(n + vec3(craters - 0.15, craters - 0.15, 0.0));
        float light = smoothstep(-0.04, 0.85, dot(normal, normalize(vec3(sin(u_ang), 0.15, -cos(u_ang)))));
        vec3 col = mix(vec3(0.82, 0.80, 0.76), vec3(0.28, 0.30, 0.35), maria) * light + vec3(0.03, 0.04, 0.06) * (1.0 - light);
        fragColor = vec4(col * mix(0.25, 1.0, in_sector), 1.0);
    }"""
)
prog["u_ang"].value = sun_ang
vao = ctx.simple_vertex_array(prog, ctx.buffer(np.array([-1,-1,1,-1,-1,1,1,1], dtype="f4")), "v")

t0 = time.monotonic()
for s in range(SECTORS):
    a0, a1 = (2.0 * math.pi / SECTORS) * s, (2.0 * math.pi / SECTORS) * (s + 1)
    prog["u_pi_sector"].value = (a0, a1)
    prog["u_tile"].value = (-1.0, -1.0, 2.0, 2.0)
    vao.render(moderngl.TRIANGLE_STRIP); pygame.display.flip()
    print(f"Pi-Sektor [{s+1}/{SECTORS}] ({a0/math.pi:.2f}π – {a1/math.pi:.2f}π) zentriert berechnet...")

prog["u_pi_sector"].value = (0.0, 2.0 * math.pi)
master = Image.new("RGB", (SIZE, SIZE))
step = 2.0 / 4
for r in range(4):
    for c in range(4):
        prog["u_tile"].value = (-1.0 + c * step, 1.0 - (r + 1) * step, step, step)
        vao.render(moderngl.TRIANGLE_STRIP)
        master.paste(Image.frombytes("RGB", (TILE, TILE), ctx.screen.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM), (c * TILE, r * TILE))

out = "/home/nick/mika_v2/mond_pi_zentriert_4k.png"
master.save(out)
print(f"FERTIG! Zentriertes 4K-Pi-Mondbild in {time.monotonic()-t0:.2f}s unter {out} gespeichert!")
