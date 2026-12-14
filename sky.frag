in vec2 st;
uniform mat3 ray;
uniform sampler2D refl;
uniform bool reflected;
void main(){
 vec3 d=normalize(ray*vec3(st,1.));
 if(reflected||d.z>-.0004){outColor=vec4(sky(d),1.);gl_FragDepth=1.;return;}
 float D=-eye.z/d.z;
 vec3 p=eye+D*d;
 vec2 uv=p.xy-vec2(.124,1.32)*t;
 vec4 a=texture(grain,uv*vec2(.012,.037));
 vec4 b=texture(grain,uv*vec2(.042,.113)+vec2(-t*.013,.052*a.r));
 vec4 c=texture(grain,uv*vec2(.198,.35)+vec2(.026*t,.11*b.r));
 vec2 w=a.rg*.59+b.rg*.32+c.rg*.21-.56;
 vec3 n=normalize(vec3(w*vec2(.34,.54),1.));
 vec3 r=reflect(d,n);
 float g=pow(max(0.,dot(r,light)),420.);
 float f=.38+.60*pow(1.+d.z,3.);
 vec3 col=texture(refl,clamp(vec2(st.x,-st.y)*.5+.5+w*vec2(.066,.17),.001,.999)).rgb;
 col=mix(vec3(.069,.262,.29)+vec3(.125,.14,.13)*a.r,col,f);
 col+=vec3(1.,.753,.384)*(g*1.5+.18*pow(max(0.,dot(r,light)),25.));
 col+=smoothstep(.66,.835,b.r*.6+c.r*.4)*vec3(.36,.37,.29);
 outColor=vec4(mist(col,p,d,D*.52),1.);
 gl_FragDepth=1.;
}
