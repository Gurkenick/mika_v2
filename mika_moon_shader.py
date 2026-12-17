import time, math, moderngl, pygame, numpy as np
from PIL import Image

synodic = 29.53058867
phase = ((time.time() / 86400.0 - 10960.0) % synodic) / synodic
sun_ang = phase * 2.0 * math.pi

pygame.init()
pygame.display.set_mode((900, 900), pygame.OPENGL | pygame.DOUBLEBUF)
pygame.display.set_caption(f"MIKA GPU-Mond (Phase: {phase*100:.1f}%)")
ctx = moderngl.create_context()
prog = ctx.program(
    vertex_shader="#version 330\nin vec2 v; out vec2 uv; void main(){uv=v; gl_Position=vec4(v,0,1);}",
    fragment_shader="""#version 330
    in vec2 uv; out vec4 fragColor; uniform float u_ang;
    float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
    float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
    float fbm(vec2 p){float v=0.0,a=0.5;for(int i=0;i<5;i++){v+=a*noise(p);p*=2.05;a*=0.5;}return v;}
    void main(){
        float r2=dot(uv,uv); if(r2>0.72){fragColor=vec4(0.01,0.015,0.03,1.0);return;}
        vec3 n=normalize(vec3(uv,sqrt(0.72-r2)));
        float maria=smoothstep(0.35,0.65,fbm(n.xy*3.2+1.4)), craters=fbm(n.xy*18.0)*0.25;
        vec3 normal=normalize(n+vec3(craters-0.12,craters-0.12,0.0));
        float light=smoothstep(-0.05,0.85,dot(normal,normalize(vec3(sin(u_ang),0.15,-cos(u_ang)))));
        fragColor=vec4(mix(vec3(0.78,0.76,0.72),vec3(0.32,0.34,0.38),maria)*light+vec3(0.04,0.05,0.07)*(1.0-light),1.0);
    }"""
)
prog["u_ang"].value = sun_ang
vao = ctx.simple_vertex_array(prog, ctx.buffer(np.array([-1,-1,1,-1,-1,1,1,1], dtype="f4")), "v")
vao.render(moderngl.TRIANGLE_STRIP); pygame.display.flip()
Image.frombytes("RGB", (900, 900), ctx.screen.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM).save("/home/nick/mika_v2/mond_render.png")
print(f"Mondbild gespeichert unter ~/mika_v2/mond_render.png (Phase: {phase*100:.1f}%)")
time.sleep(5)
