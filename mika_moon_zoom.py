import time, math, moderngl, pygame, numpy as np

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
    float fbm(vec2 p){float v=0.0,a=0.5;for(int i=0;i<14;i++){v+=a*noise(p);p*=2.07;a*=0.5;}return v;}
    float terrain(vec2 xy){ return fbm(xy * 3.2 + 1.4) * 0.6 + fbm(xy * 32.0) * 0.35; }
    void main(){
        vec2 p = u_center + uv / u_zoom;
        float r = length(p);
        if(r > 0.85){ fragColor = vec4(0.01, 0.015, 0.03, 1.0); return; }
        vec3 n = normalize(vec3(p / 0.85, sqrt(max(0.0, 1.0 - dot(p/0.85, p/0.85)))));
        float e = 0.002 / u_zoom;
        float hC = terrain(n.xy), hX = terrain(n.xy + vec2(e, 0.0)), hY = terrain(n.xy + vec2(0.0, e));
        vec2 grad = vec2(hX - hC, hY - hC) / e;
        float slope = length(grad) * 0.35;
        vec3 normal = normalize(n + vec3(-grad.x * 0.25, -grad.y * 0.25, 0.0));
        float light = smoothstep(-0.04, 0.85, dot(normal, normalize(vec3(sin(u_ang), 0.15, -cos(u_ang)))));
        float maria = smoothstep(0.35, 0.65, fbm(n.xy * 3.2 + 1.4));
        vec3 col = mix(vec3(0.82, 0.80, 0.76), vec3(0.28, 0.30, 0.35), maria) * light + vec3(0.03, 0.04, 0.06) * (1.0 - light);
        // Apollo Landeplatz-Bewertung im Zielkreis (Grün = flach, Gelb = uneben, Rot = steil)
        float d_mid = length(uv);
        vec3 radar_col = slope < 0.22 ? vec3(0.1, 0.95, 0.3) : (slope < 0.50 ? vec3(1.0, 0.8, 0.1) : vec3(1.0, 0.15, 0.15));
        if(d_mid < 0.15) col = mix(col, radar_col, 0.22);
        float cross = max(step(abs(uv.x), 0.003)*step(d_mid, 0.18), step(abs(uv.y), 0.003)*step(d_mid, 0.18));
        float ring = smoothstep(0.004, 0.0, abs(d_mid - 0.15));
        col = mix(col, radar_col, max(cross, ring) * 0.9);
        fragColor = vec4(col, 1.0);
    }"""
)
vao = ctx.simple_vertex_array(prog, ctx.buffer(np.array([-1,-1,1,-1,-1,1,1,1], dtype="f4")), "v")
zoom, cx, cy, running = 1.0, 0.0, 0.0, True

while running:
    for e in pygame.event.get():
        if e.type == pygame.QUIT: running = False
        elif e.type == pygame.MOUSEWHEEL: zoom = max(1.0, min(80.0, zoom * (1.25 if e.y > 0 else 0.8)))
        elif e.type == pygame.MOUSEMOTION and e.buttons[0]:
            cx -= (e.rel[0] / (W * 0.5)) / zoom; cy += (e.rel[1] / (H * 0.5)) / zoom
    ring_km = (0.30 / (0.85 * zoom)) * 1737.4
    pygame.display.set_caption(f"MIKA APOLLO-LANDEPLATZ-SCANNER | Zoom: {zoom:.1f}x | Kreis: {ring_km:.1f} km (Grün=Sicher, Rot=Steil)")
    prog["u_ang"].value, prog["u_zoom"].value, prog["u_center"].value = sun_ang, zoom, (cx, cy)
    vao.render(moderngl.TRIANGLE_STRIP); pygame.display.flip()
    time.sleep(0.016)
