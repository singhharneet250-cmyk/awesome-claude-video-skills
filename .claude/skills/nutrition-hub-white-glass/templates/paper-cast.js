// Gym Gang: the paper-cut cast for b-roll (owner, 2026-12-29 to 2027-01-01): all male, nobody wears a turban, drawn by code.
// Every figure is drawn round (0,0) = the ground between the feet, about 790 units tall. globalThis.TK = how open the mouth is (0..1, from
// the voice), globalThis.MOOD = 1 for a worried mouth. Used by paper-cast.html; scripts/paper_cast.py makes ready PNGs.
const NS="http://www.w3.org/2000/svg";
const C={white:"#FBF9F4",cream:"#F1E7D6",ink:"#1E2630",red:"#D30204",deep:"#940102",rose:"#F2CBC4",ice:"#DCE6EE",slate:"#56657A",skin:"#C88E60",shade:"#AE7448",hair:"#2B1D17",blue:"#2F5D8C",sky:"#8DB3D3",sun:"#F2B233"};
const svg=(t,a,p)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);p.appendChild(e);return e};
const g=(p,tr)=>svg("g",tr?{transform:tr}:{},p);
const cut=(p,t,a,f)=>svg(t,{...a,fill:f,filter:"url(#paper)"},p);
const P=(p,d,f)=>cut(p,"path",{d},f), E=(p,x,y,rx,ry,f)=>cut(p,"ellipse",{cx:x,cy:y,rx,ry:ry??rx},f), R=(p,x,y,w,h,r,f)=>cut(p,"rect",{x,y,width:w,height:h,rx:r},f);
const line=(p,d,c,w)=>svg("path",{d,fill:"none",stroke:c,"stroke-width":w,"stroke-linecap":"round","stroke-linejoin":"round"},p);
const txt=(p,s,x,y,z,o={})=>{const e=svg("text",{x,y,"font-size":z,"font-weight":o.w||800,fill:o.fill||C.ink,"text-anchor":o.a||"middle","letter-spacing":"-0.03em"},p);e.textContent=s;return e};
function limb(p,[x0,y0],[x1,y1],[x2,y2],a,b,f){const L=[],Q=[],n=16;const cx=2*x1-(x0+x2)/2,cy=2*y1-(y0+y2)/2;
  for(let i=0;i<=n;i++){const t=i/n,u=1-t,x=u*u*x0+2*u*t*cx+t*t*x2,y=u*u*y0+2*u*t*cy+t*t*y2,dx=2*u*(cx-x0)+2*t*(x2-cx),dy=2*u*(cy-y0)+2*t*(y2-cy),m=Math.hypot(dx,dy)||1,w=(a+(b-a)*t)/2;L.push([x-dy/m*w,y+dx/m*w]);Q.unshift([x+dy/m*w,y-dx/m*w])}
  const s=v=>v.map(q=>q.map(z=>z.toFixed(1)).join(" ")).join(" L ");
  return P(p,`M ${s(L)} A ${b/2} ${b/2} 0 0 0 ${Q[0].map(z=>z.toFixed(1)).join(" ")} L ${s(Q)} A ${a/2} ${a/2} 0 0 0 ${L[0].map(z=>z.toFixed(1)).join(" ")} Z`,f)}
const hand=(p,x,y,r=26,rot=0)=>{const h=g(p,`translate(${x} ${y}) rotate(${rot})`);E(h,0,0,r,r*1.08,C.skin);E(h,-r*.85,-r*.25,r*.36,r*.6,C.skin);line(h,`M ${-r*.2} ${r*.35} v ${r*.45} M ${r*.25} ${r*.35} v ${r*.45}`,C.shade,3.5);return h};
function curls(h){const H="#3A2318",L="#5B3A29";for(const[x,y,r]of[[-104,-150,30],[104,-150,30],[-110,-196,38],[110,-196,38],[-86,-244,44],[86,-244,44],[-34,-272,48],[34,-274,48],[0,-226,50],[-52,-214,36],[52,-214,36]])E(h,x,y,r,r,H);for(const[x,y]of[[-84,-248],[-28,-280],[36,-280],[88,-246],[-4,-228]])line(h,`M ${x-14} ${y+6} a 15 15 0 1 1 22 8`,L,5)}
function greyHair(h){for(const s of[-1,1])P(h,`M ${s*106} -96 C ${s*138} -140 ${s*134} -206 ${s*88} -232 C ${s*80} -210 ${s*88} -180 ${s*98} -160 Z`,"#F4F1EA");P(h,"M -86 -216 C -60 -262 40 -268 92 -222 C 50 -236 -20 -238 -86 -216 Z","#F4F1EA");line(h,"M -40 -236 C -4 -248 40 -246 70 -232","#CFCBC2",4)}
function wavyHair(h){P(h,"M -112 -118 C -136 -190 -128 -250 -84 -268 C -62 -304 -16 -300 4 -286 C 36 -308 84 -296 94 -262 C 132 -246 134 -186 112 -118 C 108 -156 98 -178 82 -192 C 62 -172 40 -176 26 -194 C 8 -172 -18 -174 -32 -194 C -48 -174 -66 -176 -80 -194 C -98 -178 -108 -154 -112 -118 Z",C.hair);line(h,"M -70 -236 q 22 -22 44 0 t 44 0 t 44 0","#4A342A",6)}
const skull=(h,sk=C.skin,sh=C.shade)=>{E(h,-106,-92,19,28,sh);E(h,106,-92,19,28,sh);P(h,"M -104 -160 C -112 -60 -84 14 0 20 C 84 14 112 -60 104 -160 C 96 -236 -96 -236 -104 -160 Z",sk)};
const nose=(h,c=C.shade,k=1)=>P(h,`M ${-9*k} -110 C ${-13*k} -84 ${-24*k} -76 ${-18*k} -65 C -9 -56 9 -56 ${18*k} -65 C ${24*k} -76 ${13*k} -84 ${9*k} -110 Z`,c);
const eyes=(h,brow,o={})=>{for(const s of [-1,1]){const x=s*46;if(o.shut)line(h,`M ${x-20} -108 Q ${x} ${o.shut==="smile"?-128:-94} ${x+20} -108`,C.hair,7);else{E(h,x,-110,20,18,C.white);svg("circle",{cx:x+(o.dx||0),cy:-108,r:10,fill:C.ink},h);svg("circle",{cx:x+(o.dx||0)+4,cy:-112,r:3.6,fill:"#fff"},h);if(o.lash)line(h,`M ${x-21} -114 Q ${x} -138 ${x+21} -114 l ${s*6} -9`,C.hair,6)}line(h,`M ${x-24} -142 Q ${x} -158 ${x+24} -142`,brow,o.bw||10)}};
let smile=(h0,y=-26,w=32)=>{const tk=globalThis.TK,h=tk==null?h0:g(h0,`translate(0 ${y}) scale(${1-.12*tk} ${.3+1.25*tk}) translate(0 ${-y})`);P(h,`M ${-w} ${y} Q 0 ${y+10} ${w} ${y} Q ${w-4} ${y+34} 0 ${y+36} Q ${-w+4} ${y+34} ${-w} ${y} Z`,"#7A1714");P(h,`M ${-w+4} ${y+1} Q 0 ${y+10} ${w-4} ${y+1} Q ${w-6} ${y+14} 0 ${y+16} Q ${-w+6} ${y+14} ${-w+4} ${y+1} Z`,C.white)};
const shoe=(p,x,s,f,sole)=>{P(p,`M ${x-32} -34 Q ${x} -48 ${x+30} -34 L ${x+(s>0?60:34)} -4 Q ${x+(s>0?64:36)} 14 ${x+(s>0?48:28)} 14 H ${x-(s<0?50:30)} Q ${x-(s<0?66:38)} 12 ${x-(s<0?60:34)} -6 Z`,f);R(p,x-(s<0?62:36),6,98,13,6,sole)};
let S,qn=0;const mixn=(a,b,p)=>a+(b-a)*p;
function friend(p,aw){const h=g(p);skull(h,"#D29B6C","#B47D50");
  aw?smile(h,-30,28):E(h,2,-20,13,13,"#7A1714");nose(h,"#B47D50",.95);eyes(h,"#1F1512",aw?{dx:4}:{shut:1});
  P(h,"M -112 -124 C -128 -230 -70 -286 6 -286 C 92 -286 130 -222 112 -124 C 104 -160 96 -178 78 -190 C 30 -176 -30 -184 -62 -206 C -84 -186 -102 -164 -112 -124 Z","#1F1512");P(h,"M -62 -206 C -40 -262 40 -300 96 -244 C 60 -216 -10 -186 -62 -206 Z","#33241E");return h}
const at=(p,f,x,y,k=1,r=0)=>f(g(p,`translate(${x} ${y}) rotate(${r}) scale(${k})`));
function bubble(p,x,y,w,h,lines,tail,z=74,f=C.white){P(p,`M ${tail[0]-34} ${tail[2]} L ${tail[1][0]} ${tail[1][1]} L ${tail[0]+34} ${tail[2]} Z`,f);R(p,x,y,w,h,46,f);svg('rect',{x:x+14,y:y+14,width:w-28,height:h-28,rx:34,fill:'none',stroke:C.red,'stroke-width':5,'stroke-dasharray':'16 14'},p);lines.forEach((l,i)=>txt(p,l[0],x+w/2,y+h/2+z*.36+(i-(lines.length-1)/2)*z*1.08,z,{fill:l[1]||C.ink,w:900}))}
function capFriend(p,aw){const h=g(p);skull(h,"#BE8455","#A06C43");aw?smile(h,-40,28):E(h,2,-28,14,12,"#7A1714");nose(h,"#A06C43",.95);E(h,-62,-62,17,11,"#CF7F62");E(h,62,-62,17,11,"#CF7F62");eyes(h,"#231712",aw?{dx:4}:{shut:1});
  P(h,"M -122 -150 C -134 -262 -70 -310 0 -310 C 70 -310 134 -262 122 -150 Z",C.sun);for(let i=-3;i<4;i++)line(h,`M ${i*32} -172 Q ${i*27} -250 ${i*13} -300`,"#D9971C",6);R(h,-130,-188,260,52,22,C.blue);for(let i=0;i<9;i++)line(h,`M ${-108+i*27} -180 v 36`,"#24496F",5);E(h,0,-318,34,32,C.white);return h}
function gymFriend(p,kind,shirt,pants,up){const j=g(p),sk={side:"#D29B6C",cap:"#BE8455",curl:C.skin}[kind];
  limb(j,[-40,-230],[-48,-130],[-48,-30],70,52,pants);limb(j,[40,-230],[48,-130],[50,-30],70,52,pants);shoe(j,-54,-1,C.white,shirt);shoe(j,58,1,C.white,shirt);
  for(const s of[-1,1]){const e=[s*mixn(150,176,up),mixn(-330,-700,up)],m=[s*mixn(150,178,up),mixn(-400,-500,up)];limb(j,[s*84,-440],m,e,62,44,sk);E(j,e[0],e[1]-8,25,25,sk);limb(j,[s*80,-444],[s*108,-432],[s*138,-424],72,66,shirt)}
  R(j,-30,-540,60,90,18,{side:"#B47D50",cap:"#A06C43"}[kind]);
  P(j,"M -100 -456 C -82 -486 82 -486 100 -456 C 112 -390 104 -300 106 -216 Q 0 -198 -106 -216 C -104 -300 -112 -390 -100 -456 Z",shirt);line(j,"M -44 -474 Q 0 -440 44 -474",C.white,8);line(j,"M -100 -330 Q 0 -312 100 -330",C.white,10);
  const h=g(j,"translate(0 -512) scale(.98)");kind==="side"?friend(h,1):capFriend(h,1);return j}
function bed(x,y,w=660){R(S,x-w/2-16,y-800,w+32,800,70,"#7A4B2C");R(S,x-w/2+24,y-762,w-48,400,50,"#96623C");R(S,x-w/2-6,y-420,w+12,390,30,C.white);R(S,x-w/2-26,y-70,w+52,74,20,"#7A4B2C");R(S,x-w/2-10,y-6,46,50,8,"#5E381F");R(S,x+w/2-36,y-6,46,50,8,"#5E381F");R(S,x-215,y-880,430,250,80,"#EAF0F5")}
function table(x,y,w=230,h=330){R(S,x-w/2,y-h,w,30,8,"#96623C");R(S,x-w/2+14,y-h+28,w-28,150,8,"#7A4B2C");E(S,x,y-h+100,12,12,C.sun);R(S,x-w/2+18,y-h+176,22,h-176,6,"#5E381F");R(S,x+w/2-40,y-h+176,22,h-176,6,"#5E381F")}
const JAR=(x,y,k,n,f,t)=>{const j=g(S,`translate(${x} ${y}) scale(${k})`),w=t?104:112,h=t?258:250;R(j,-w,-h,w*2,h,t?40:26,f);R(j,-w*.8,-h-50,w*1.6,62,14,C.ink);for(let z=-3;z<4;z++)line(j,`M ${z*w*.2} ${-h-40} v 38`,"#3A4656",4);R(j,-w+8,-h+64,w*2-16,126,6,C.white);txt(j,n,0,-h+142,t?36:41,{fill:C.deep,w:900})};
const bar=(x,y,w,k=1)=>{const q=g(S,`translate(${x} ${y}) scale(${k})`);R(q,-w/2,-9,w,18,8,C.ice);for(const s of[-1,1]){R(q,s*(w/2-34)-15,-88,30,176,10,C.red);R(q,s*(w/2-74)-13,-66,26,132,10,"#2F6DB5")}};
function youth(p,up){const j=g(p),K="#7B4DFF",D="#5E35D6",sk=C.skin;
 limb(j,[-42,-240],[-52,-130],[-50,-30],82,70,C.ink);limb(j,[42,-240],[52,-130],[54,-30],82,70,C.ink);R(j,-104,-170,44,60,8,"#323D4B");R(j,62,-170,44,60,8,"#323D4B");shoe(j,-58,-1,C.white,K);shoe(j,62,1,C.white,K);
 limb(j,[-94,-440],[-160,-360],[-122,-280],74,60,K);hand(j,-114,-264,26,20);
 P(j,"M -112 -470 C -96 -498 96 -498 112 -470 C 126 -400 124 -290 116 -212 Q 0 -192 -116 -212 C -124 -290 -126 -400 -112 -470 Z",K);R(j,-116,-230,232,30,14,D);P(j,"M -60 -330 H 60 L 76 -262 H -76 Z",D);P(j,"M -76 -484 Q 0 -414 76 -484 Q 58 -506 0 -506 Q -58 -506 -76 -484 Z",D);line(j,"M -22 -450 v 52 M 22 -450 v 44",C.white,6);
 const ex=188+up*8,ey=-520-up*130;{const d=g(j,`translate(${ex} ${ey-50}) rotate(${8-up*6})`);R(d,-38,-78,76,142,14,C.ink);R(d,-31,-70,62,126,9,"#4FC3F7");E(d,0,-10,15,15,C.white)}limb(j,[94,-440],[182,-420-up*30],[ex,ey],74,56,K);hand(j,ex,ey-16,27,0);
 const h=g(j,"translate(0 -516) rotate(3)");skull(h);E(h,-64,-62,17,11,"#D9896A");E(h,64,-62,17,11,"#D9896A");smile(h,-38,30);nose(h,C.shade,.9);eyes(h,"#3A2318",{dx:4});curls(h);
 svg("path",{d:"M -116 -110 C -140 -330 140 -330 116 -110",fill:"none",stroke:C.white,"stroke-width":20,"stroke-linecap":"round"},h);for(const q of[-1,1]){R(h,q*116-24,-140,48,86,20,C.red);R(h,q*126-12,-128,24,62,11,C.white)}return j}
function dada(p,lift){const j=g(p),B="#9A6B45",W="#F4F1EA";
  if(!lift){limb(j,[-90,-430],[-168,-352],[-108,-292],72,54,B);hand(j,-102,-284,24,-20)}
  limb(j,[-38,-230],[-56,-130],[-66,-30],70,54,C.slate);limb(j,[38,-230],[60,-130],[66,-30],70,54,C.slate);shoe(j,-72,-1,C.white,C.blue);shoe(j,74,1,C.white,C.blue);
  if(!lift){limb(j,[90,-430],[182,-440],[186,-540],70,52,B);hand(j,188,-566,26,0)}
  P(j,"M -112 -456 C -90 -492 90 -492 112 -456 C 132 -370 136 -270 126 -196 L 92 -176 L 58 -200 L 24 -176 L -10 -200 L -44 -176 L -78 -200 L -124 -178 C -138 -270 -132 -370 -112 -456 Z",B);
  line(j,"M -116 -250 Q 0 -222 126 -252 M -120 -222 Q 0 -194 128 -224",C.cream,7);P(j,"M -112 -456 C -60 -480 20 -470 118 -330 L 128 -250 C 40 -330 -40 -400 -120 -400 Z","#AE7C54");line(j,"M -114 -412 C -40 -408 40 -344 124 -268",C.cream,6);
  const hd=g(j,"translate(0 -506) rotate(-3)");skull(hd);P(hd,"M -100 -106 C -100 -84 -92 -62 -76 -54 C -56 -46 -36 -52 0 -52 C 36 -52 56 -46 76 -54 C 92 -62 100 -84 100 -106 C 122 -10 72 96 0 118 C -72 96 -122 -10 -100 -106 Z",W);
  smile(hd,-26,26);P(hd,"M 0 -46 C 22 -66 54 -58 74 -44 C 96 -32 114 -44 116 -66 C 132 -38 104 -8 76 -16 C 46 -18 24 -24 0 -32 C -24 -24 -46 -18 -76 -16 C -104 -8 -132 -38 -116 -66 C -114 -44 -96 -32 -74 -44 C -54 -58 -22 -66 0 -46 Z","#DDD8CD");nose(hd);eyes(hd,"#DDD8CD",{dx:4});{const H="#E6E2D8";P(hd,"M -110 -112 C -134 -176 -118 -236 -74 -250 C -40 -272 34 -274 70 -250 C 116 -238 134 -176 110 -112 C 106 -142 98 -160 86 -172 C 74 -196 40 -204 4 -196 C -20 -214 -62 -204 -84 -172 C -98 -158 -106 -142 -110 -112 Z",H);for(const d of["M -66 -196 C -58 -226 -30 -246 4 -252","M -34 -202 C -26 -226 2 -240 34 -244","M 4 -200 C 16 -222 40 -232 66 -230","M 46 -194 C 60 -208 78 -212 92 -206","M -92 -168 C -96 -192 -90 -214 -76 -230"])line(hd,d,"#BDB7A9",5)};return j}
function coachM(p){const j=g(p),K="#1E8C93",D="#166C72",H="#1F1512",sk="#C08553",sh="#A36C40";
 limb(j,[-40,-240],[-48,-130],[-48,-30],76,58,C.ink);limb(j,[40,-240],[48,-130],[50,-30],76,58,C.ink);line(j,"M -76 -200 L -68 -60 M 76 -200 L 72 -60",K,8);shoe(j,-56,-1,C.white,K);shoe(j,60,1,C.white,K);
 limb(j,[-94,-442],[-170,-360],[-104,-288],70,54,K);hand(j,-98,-278,25,-20);
 P(j,"M -114 -462 C -94 -490 94 -490 114 -462 C 124 -390 108 -310 106 -236 Q 0 -216 -106 -236 C -108 -310 -124 -390 -114 -462 Z",K);P(j,"M -66 -474 Q 0 -424 66 -474 L 50 -498 H -50 Z",D);line(j,"M 0 -444 V -230",C.white,5);line(j,"M -48 -466 Q -14 -380 0 -362 Q 14 -380 48 -466",C.sun,6);E(j,0,-352,18,14,C.sun);
 limb(j,[94,-442],[180,-440],[186,-552],70,52,K);{const h=hand(j,188,-578,26,0);R(h,-10,-56,18,48,9,sk)}
 const h=g(j,"translate(0 -506)");skull(h,sk,sh);P(h,"M -106 -130 C -112 -190 -98 -226 -70 -240 L 70 -240 C 98 -226 112 -190 106 -130 C 100 -160 94 -176 84 -186 L -84 -186 C -94 -176 -100 -160 -106 -130 Z","#4A342A");
 P(h,"M -92 -208 C -104 -292 -46 -318 8 -310 C 66 -322 112 -286 92 -208 C 40 -228 -40 -228 -92 -208 Z",H);line(h,"M -52 -262 q 24 -24 50 -6 q 26 -18 52 2","#4A342A",6);P(h,"M -108 -186 Q 0 -238 108 -186 L 106 -156 Q 0 -208 -106 -156 Z",C.sun);
 E(h,-62,-60,17,10,"#CF7F62");E(h,62,-60,17,10,"#CF7F62");nose(h,sh,.95);eyes(h,H,{bw:12});smile(h,-38,31);return j}
function shades(x,y,k){const q=g(S,`translate(${x} ${y}) scale(${k})`);R(q,-112,-34,224,16,4,"#0B0F15");for(const d of[-1,1]){P(q,`M ${d*50-46} -30 h 92 v 34 h -14 v 16 h -64 v -16 h -14 Z`,"#0B0F15");R(q,d*50-32,-20,15,11,2,C.white);R(q,d*50-17,-9,15,11,2,C.white)}}
const _smile=smile;smile=(p,y,w,...a)=>{const m=globalThis.MOOD;if(!m)return _smile(p,y,w,...a);P(p,`M ${-w*.72} ${y+13} Q 0 ${y-27} ${w*.72} ${y+13} Q 0 ${y+1} ${-w*.72} ${y+13} Z`,"#7A1714")};
// who → [draw, what it is]. up 0..1 = how high the free hand goes
const CAST={
 jeeta:[(p,o)=>youth(p,o.up),"curly hair, purple hoodie, headphones, phone in hand"],
 cap:[(p,o)=>gymFriend(p,"cap","#E88A7D",C.ink,o.up),"gym friend in a cap"],
 side:[(p,o)=>gymFriend(p,"side","#3E8E6E",C.ink,o.up),"gym friend with side-swept hair, green tee"],
 coach:[(p,o)=>coachM(p),"young coach: headband, whistle, one finger up"],
 dada:[(p,o)=>dada(p,0),"the grandfather: white beard, brown shawl, sports shoes"],
};
const PROPS={jar:o=>JAR(540,1700,2,o.text||"PROTEIN",o.color||C.red,0),barbell:()=>bar(540,1500,760,1.3),shades:()=>shades(540,1000,2),bed:()=>bed(540,1700,860),table:()=>table(540,1700,420,420),
 bubble:o=>bubble(S,140,760,800,190,[[o.text||"Chal bro!",C.deep]],[420,[470,1060],900],80)};
