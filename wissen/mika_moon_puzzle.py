import time, math, moderngl, pygame, numpy as np
from PIL import Image

GRID = 4       # 4x4 = 16 Puzzle-Teile
TILE = 960     # Jedes Puzzle-Teil hat 960x960 Pixel -> 3840x3840 (4K!)
synodic = 29.53058867
phase = ((time.time() / 86400.0 - 10960.0) % synodic) / synodic
sun_ang = phase * 2.0 * math.pi

pygame.init()
pygame.display.set_mode((TILE, TILE), pygame.OPENGL | pygame.DOUBLEBUF)
pygame.display.set_caption("MIKA 4K-PUZZLE RENDERER (GTX 980 Ti)")
ctx = moderngl.create_context()
prog = ctx.program(
    vertex_shader="#version 330\nin vec2 v; out vec2 uv; uniform vec4 u_tile; void main(){uv=u_tile.xy + (v*0.5+0.5)*u_tile.zw; gl_Position=vec4(v,0,1);}",
    fragment_shader="""#version 330
    in vec2 uv; out vec4 fragColor; uniform float u_ang;
    float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
    float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
    float fbm(vec2 p){float v=0.0,a=0.5;for(int i=0;i<8;i++){v+=a*noise(p);p*=2.07;a*=0.5;}return v;}
    void main(){
        float r2=dot(uv,uv); if(r2>0.72){fragColor=vec4(0.01,0.015,0.03,1.0);return;}
        vec3 n=normalize(vec3(uv,sqrt(0.72-r2)));
        float maria=smoothstep(0.35,0.65,fbm(n.xy*3.2+1.4)), craters=fbm(n.xy*24.0)*0.28;
        vec3 normal=normalize(n+vec3(craters-0.14,craters-0.14,0.0));
        float light=smoothstep(-0.04,0.85,dot(normal,normalize(vec3(sin(u_ang),0.15,-cos(u_ang)))));
        fragColor=vec4(mix(vec3(0.80,0.78,0.74),vec3(0.30,0.32,0.36),maria)*light+vec3(0.03,0.04,0.06)*(1.0-light),1.0);
    }"""
)
prog["u_ang"].value = sun_ang
vao = ctx.simple_vertex_array(prog, ctx.buffer(np.array([-1,-1,1,-1,-1,1,1,1], dtype="f4")), "v")
master = Image.new("RGB", (GRID * TILE, GRID * TILE))

t0 = time.monotonic()
step = 2.0 / GRID
for row in range(GRID):
    for col in range(GRID):
        prog["u_tile"].value = (-1.0 + col * step, 1.0 - (row + 1) * step, step, step)
        vao.render(moderngl.TRIANGLE_STRIP); pygame.display.flip()
        tile_img = Image.frombytes("RGB", (TILE, TILE), ctx.screen.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM)
        master.paste(tile_img, (col * TILE, row * TILE))
        print(f"Puzzle-Teil [{row+1}/{GRID}, {col+1}/{GRID}] eingesetzt...")

out_path = "/home/nick/mika_v2/mond_4k_puzzle.png"
master.save(out_path)
print(f"FERTIG! 4K-Mondbild (3840x3840 px) in {time.monotonic()-t0:.2f}s unter {out_path} zusammengesetzt!")
