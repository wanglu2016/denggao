in vec3 P,N,C;
in float type;
uniform sampler2D shade;
uniform mat4 lamp;
uniform bool reflected;
void main(){
 if(P.z<0. || (reflected && P.z<.001)) discard;
 vec3 d=P-eye;float D=length(d);d/=D;
 vec3 n=normalize(N+vec3(.0001));float nd=dot(n,light);
 vec3 c=C;
 float vis=1.;
 if(distance(P,vec3(0.,0.,48.))<12.){
  vec3 p=(lamp*vec4(P+.006*n,1.)).xyz*.5+.5;
  float r=.00054;
  vis=dot(step(vec4(p.z-.00049),vec4(texture(shade,p.xy+vec2(r,r)).r,texture(shade,p.xy+vec2(-r,r)).r,texture(shade,p.xy+vec2(r,-r)).r,texture(shade,p.xy-vec2(r,r)).r)),vec4(.25));
 }
 if(type==1.||type==2.||type==3.)nd=abs(nd)*.78+.29;
 float sun=clamp(nd*1.27+.04,0.,1.)*vis;
 vec3 col=c*(vec3(.342,.432,.505)*(.76+.33*n.z)+vec3(1.17,.782,.42)*sun);
 if(type==1.||type==2.)col+=c*vec3(.42,.34,.21);
 float edge=pow(max(.0,1.-abs(dot(d,n))),4.)*(.22+.78*sun);
 col+=vec3(.99,.666,.35)*edge*.28;
 if(type==0.||type==4.){
  vec2 q=vec2(P.x*.68+P.y,P.z+.22*P.x-.084*P.y);
  if(n.z>.81)q=P.xy;
  float f=max(.0012,D*.001);
  vec4 s=texture(grain,q*.024);vec4 m=texture(grain,q*.246+s.r*.021);vec4 b=texture(grain,q*2.5);
  float rough=(s.r-.5)*.31+(m.r-.5)*.29+(b.r-.5)*.24;
  if(P.z>48.04&&P.z<50.&&length(P.xy)<2.)rough*=.34;
  col*=1.+rough;
  if(D>25.)col+=vec3(.35,.245,.15)*smoothstep(.53,.78,m.g)*max(0.,nd)*.25;
 }
 if(type==0. && (P.z<46. || D>32.)){
 vec2 uv=vec2(P.x*.7+P.y*.41+.17*P.z,P.z);
 vec4 a=texture(grain,uv*vec2(.018,.003));
 vec4 b=texture(grain,uv*vec2(.034,.008)+a.r*.023);
 float stria=smoothstep(.3,.78,a.r*.61+b.r*.43);
 float fleck=texture(grain,uv*vec2(.13,.058)).r;col*=.34+.79*stria+.36*b.g+.33*(fleck-.5);
 col+=vec3(.18,.109,.044)*smoothstep(.56,.8,a.r*.6+b.g*.4);
 }
 if(type==8.)col=C*.95+vec3(.15,.035,.004);
 col+=vec3(.025,.045,.071);
 outColor=vec4(mist(col,P,d,D),1.);
}
