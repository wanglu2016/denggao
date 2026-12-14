in vec3 pos,norm,tint,root;
in float kind,bend;
uniform mat4 matrix;
uniform float t;
out vec3 P,N,C;
out float type;
void main(){
 vec3 p=pos;N=norm;C=tint;type=kind;
 if(kind==1.){p+=vec3(.059,.01,.039)*sin(t*4.7+root.x+root.z*.7)*(.55+sin(root.y*4.+3.*t)*.39);}
 if(kind==2.){
  float a=root.x*13.4+root.z*3.,b=root.y*2.;
  float age=mod(t*(.79+.13*cos(b))+root.z,9.);
  float an=5.*age+a,an2=2.*age+b;
  vec3 l=pos-root;
  l.xz=mat2(cos(an),sin(an),-sin(an),cos(an))*l.xz;
  l.xy=mat2(cos(an2),sin(an2),-sin(an2),cos(an2))*l.xy;
  p=l+vec3(root.x+1.57*(age-4.5)+sin(an2)*.56,root.y+cos(an2)*.44,54.-age*1.17+.38*sin(an2));
 }
 if(kind==3.){p.x+=bend*(.114+.09*sin(4.*t-pos.x*1.6+pos.y)+.062*sin(t*6.23-pos.y));}
 if(kind==4.){p.x+=bend*(.043+.06*sin(4.*t-6.*p.z+p.y*8.));p.y+=bend*.042*sin(t*5.+p.x*7.);}
 if(kind==5.){p.z+=bend*(.25+.22*sin(t*6.6-14.*bend));p.y+=bend*(.13*sin(7.*t-11.*bend));}
 if(kind==6.){p.y+=t*1.32-28.;p.x+=3.*sin(t*.083+root.y);p.z+=.062*sin(2.*t)+.02*(pos.x-root.x)*sin(1.6*t);}
 if(kind==7.){
  float a=bend+t*(.427+.114*cos(bend*13.)),r=17.+6.*sin(bend*15.);
  float w=(.63*sin(t*14.+bend*16.)+.16)*smoothstep(-.1,.53,sin(t*1.72+bend));
  p.z+=abs(pos.x)*w-pos.x*(.26+.22*cos(t*2.+bend));p.x*=cos(w);
  p.xy=mat2(cos(a),sin(a),-sin(a),cos(a))*p.xy;
  p+=root+vec3(r*cos(a),r*sin(a),2.4*cos(2.*a)+.5*sin(3.*t+bend));
 }
 if(kind==8.){float u=clamp((t-49.)/4.6,0.,1.),h=1.-u;float a=16.*h;float b=h*10.;p.xz=mat2(cos(a),sin(a),-sin(a),cos(a))*p.xz;p.xy=mat2(cos(b),sin(b),-sin(b),cos(b))*p.xy;h=h*h*(1.87-.87*h);p+=root+vec3(-h*(3.42+.78*sin(10.*h)),h*(1.72+.53*sin(14.*h))-.91*max(0.,1.-((h-.425)/.205)*((h-.425)/.205))*max(0.,1.-((h-.425)/.205)*((h-.425)/.205)),h*(2.91+.19*sin(13.*h))+(1.-smoothstep(48.9,49.,t))*4.);}
 P=p;gl_Position=matrix*vec4(p,1.);
}
