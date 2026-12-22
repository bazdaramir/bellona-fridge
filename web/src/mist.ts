/** Light WebGL layer over the open cabinet: colder means denser mist and a slightly bluer inside. */
const FS = `precision mediump float;varying vec2 v;uniform float t,o,c,r;uniform vec4 b;
float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float f(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}
void main(){vec2 p=vec2((v.x-b.x)/(b.z-b.x),(v.y-b.y)/(b.w-b.y));float e=(p.x-.5)*r;vec2 q=vec2(e*3.2,p.y*2.6-t*.34);float w=f(q+vec2(f(q*1.3+t*.07)*1.4,0.));
float fall=smoothstep(.62,1.05,p.y)*(1.-smoothstep(1.55,1.82,p.y));float wide=1.-smoothstep(.30+.30*smoothstep(1.,1.7,p.y),.62+.55*smoothstep(1.,1.7,p.y),abs(p.x-.5));
float floorm=smoothstep(1.45,1.72,p.y)*(1.-smoothstep(1.74,1.98,p.y))*(1.-smoothstep(.45,1.15,abs(p.x-.5)));
float m=(smoothstep(.34,.86,w)*fall*wide*.85+smoothstep(.25,.8,f(vec2(e*2.4+t*.05,p.y*5.-t*.05)))*floorm*.6)*o*(.12+c*1.05);
float inb=smoothstep(.02,.07,p.x)*(1.-smoothstep(.93,.98,p.x))*smoothstep(.0,.05,p.y)*(1.-smoothstep(.93,.99,p.y));float blue=inb*o*c*.20;
float a=clamp(m*.62,0.,.8);gl_FragColor=vec4(vec3(.80,.89,.96)*a+vec3(.18,.42,.72)*blue*(1.-a),a+blue*.55*(1.-a));}`;
export class Mist {
  private gl: WebGLRenderingContext | null; private u: Record<string, WebGLUniformLocation | null> = {}; ok = false;
  constructor(private cv: HTMLCanvasElement) {
    const gl = this.gl = cv.getContext('webgl', { premultipliedAlpha: true, alpha: true, antialias: false, powerPreference: 'low-power' }); if (!gl) return;
    const mk = (t: number, s: string) => { const x = gl.createShader(t)!; gl.shaderSource(x, s); gl.compileShader(x); return x; }, p = gl.createProgram()!;
    gl.attachShader(p, mk(gl.VERTEX_SHADER, 'attribute vec2 a;varying vec2 v;void main(){v=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0,1);}')); gl.attachShader(p, mk(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) return;
    gl.useProgram(p); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(p, 0, 'a'); const l = gl.getAttribLocation(p, 'a'); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0);
    for (const k of ['t', 'o', 'c', 'r', 'b']) this.u[k] = gl.getUniformLocation(p, k); this.ok = true;
  }
  /** box: cabinet opening in 0..1 of the canvas; open 0..1; cold 0..1 */
  draw(t: number, open: number, cold: number, box: number[]) {
    const gl = this.gl; if (!gl || !this.ok) return; const W = Math.round(this.cv.clientWidth * .5), H = Math.round(this.cv.clientHeight * .5); if (this.cv.width !== W || this.cv.height !== H) { this.cv.width = W; this.cv.height = H; } gl.viewport(0, 0, W, H);
    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); if (open < .01) return; const u = this.u; gl.uniform1f(u.t, t % 600); gl.uniform1f(u.o, open); gl.uniform1f(u.c, cold); gl.uniform1f(u.r, (box[2] - box[0]) * W / ((box[3] - box[1]) * H)); gl.uniform4f(u.b, box[0], box[1], box[2], box[3]); gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
}
