/* Burn Change (R44, owner's reel link, 2027-01-01: "Add these skills"): picture B eats into picture A from one point,
   behind a ragged, bright, warm edge. Measured on the reel: about 1.2 s, it starts on the subject, runs along the
   ground first and climbs last. Our own shader; scripts/burn.py has the same maths for footage.
   const b = burner(canvas, w, h); b.draw(A, B, p, { x, y, t, bgA, bgB })  p 0-1; A, B = canvases; bg 0 none, 1 toy, 2 grey, 3 ribbed glass */
window.burner = (cv, w, h) => {
  cv.width = w; cv.height = h;
  const g = cv.getContext("webgl", { preserveDrawingBuffer: true, premultipliedAlpha: true, antialias: false });
  const FS = `precision highp float; varying vec2 v; uniform sampler2D A, B; uniform float p, t, ka, kb; uniform vec2 o; uniform vec3 edge;
  float h2(vec2 q){ return fract(sin(dot(q, vec2(127.1, 311.7))) * 43758.5453); }
  float n(vec2 q){ vec2 i = floor(q), f = fract(q); f = f*f*(3.-2.*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
  float fbm(vec2 q){ return .5*n(q) + .27*n(q*2.1+7.) + .15*n(q*4.3+3.) + .08*n(q*9.1); }
  vec3 room(float k){
    if (k < 1.5) { float y = v.y; return y < .60 ? mix(vec3(.10,.42,.84), vec3(.62,.84,1.), smoothstep(.12,.6,y)) : vec3(.985,.885,.40); }
    if (k < 2.5) { float f = smoothstep(.64, .70, v.y); return mix(mix(vec3(.30,.33,.38), vec3(.66,.68,.71), v.y/.66), vec3(.60,.61,.635) - .14*(v.y-.66), f); }
    float r = v.x * 30., c = fract(r), x = v.x + .030*(c-.5) + .01*sin(floor(r)*1.7);          // ribs bend the light behind them
    float s1 = exp(-pow((x - .26 - .10*sin(t*.55) + .25*(v.y-.4))/.24, 2.)), s2 = exp(-pow((x - .80 + .09*sin(t*.47+1.) - .22*(v.y-.5))/.25, 2.));
    vec3 l = vec3(.02,.025,.05) + s1*vec3(.06,.30,.95)*(.55+.35*sin(v.y*2.6+t*.4)) + s2*vec3(.92,.13,.45)*(.55+.30*cos(v.y*2.2-t*.5));
    l *= .62 + .50*pow(sin(c*3.14159), .8); l += .10*smoothstep(.90, .97, c)*(s1+s2);
    return l * (1. - .50*smoothstep(.60, 1., v.y)); }
  vec4 over(vec4 c, float k){ return k < .5 ? c : vec4(c.rgb + room(k)*(1.-c.a), 1.); }
  void main(){
    vec4 a = over(texture2D(A, v), ka); if (p <= 0.) { gl_FragColor = a; return; }
    vec4 b = over(texture2D(B, v), kb); if (p >= 1.) { gl_FragColor = b; return; }
    vec2 d = (v - o) * vec2(.5625, 1.); d.y *= d.y > 0. ? .85 : 1.25;
    float f = length(d)*1.05 + (fbm(v*vec2(5., 8.9)) - .5)*.62, m = p*1.32 - .30 - f;          // > 0: already B
    float e = exp(-abs(m)/.016), halo = m < 0. ? exp(m/.05) : exp(-m/.022);
    vec3 c = mix(a.rgb, b.rgb, smoothstep(-.006, .006, m));
    c = c + edge*halo*.55; c = mix(c, vec3(1., .985, .93), clamp(e*1.15, 0., 1.));
    gl_FragColor = vec4(min(c, 1.), 1.); }`;
  const sh = (k, s) => { const x = g.createShader(k); g.shaderSource(x, s); g.compileShader(x);
    if (!g.getShaderParameter(x, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(x)); return x; };
  const P = g.createProgram(); g.attachShader(P, sh(g.VERTEX_SHADER, "attribute vec2 q; varying vec2 v; void main(){ v = vec2(q.x*.5+.5, .5-q.y*.5); gl_Position = vec4(q,0,1); }"));
  g.attachShader(P, sh(g.FRAGMENT_SHADER, FS)); g.linkProgram(P); g.useProgram(P);
  g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), g.STATIC_DRAW);
  g.enableVertexAttribArray(0); g.bindAttribLocation(P, 0, "q"); g.vertexAttribPointer(g.getAttribLocation(P, "q"), 2, g.FLOAT, false, 0, 0);
  const U = (k) => g.getUniformLocation(P, k);
  const T = [0, 1].map((i) => { const x = g.createTexture(); g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, x);
    for (const k of [g.TEXTURE_WRAP_S, g.TEXTURE_WRAP_T]) g.texParameteri(g.TEXTURE_2D, k, g.CLAMP_TO_EDGE);
    for (const k of [g.TEXTURE_MIN_FILTER, g.TEXTURE_MAG_FILTER]) g.texParameteri(g.TEXTURE_2D, k, g.LINEAR); return x; });
  g.uniform1i(U("A"), 0); g.uniform1i(U("B"), 1); g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); g.viewport(0, 0, w, h);
  return { draw(A, B, p, { x = .5, y = .62, t = 0, bgA = 0, bgB = 0, edge = [1, .62, .22] } = {}) {
    [A, B].forEach((c, i) => { if (!c) return; g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, T[i]); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, c); });
    g.uniform1f(U("p"), B ? p : 0); g.uniform1f(U("t"), t); g.uniform1f(U("ka"), bgA); g.uniform1f(U("kb"), bgB); g.uniform2f(U("o"), x, y); g.uniform3f(U("edge"), ...edge);
    g.drawArrays(g.TRIANGLES, 0, 3); } };
};
