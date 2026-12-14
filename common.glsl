uniform vec3 eye;
uniform sampler2D grain;
uniform float t;
uniform vec3 light;
out vec4 outColor;
vec3 sky(vec3 d){
 float z=max(0.,d.z);
 float l=length(d-light);
 vec2 uv=d.xy/(z+.057)*.043+vec2(t*.00085,0.);
 vec4 a=texture(grain,uv);
 vec4 b=texture(grain,uv*2.56+a.g*.014);
 float c=smoothstep(.31,.79,.8*a.r+.32*b.r+.087*b.g);
 vec3 blue=mix(vec3(.97,.806,.602),vec3(.26,.465,.588),smoothstep(-.018,.54,z));
 vec3 cloud=mix(vec3(1.,.854,.688),vec3(.635,.661,.68),z*1.2+c*.38);
 vec3 col=mix(blue,cloud,c*.83);
 col+=vec3(.32,.179,.063)*exp(-3.3*l)+vec3(.48,.35,.29)*exp(-16.*l);
 col=mix(col,vec3(1.35,1.32,1.21),1.-smoothstep(.023,.024,l));
 return col;
}
vec3 mist(vec3 col,vec3 p,vec3 d,float dist){
 float u=max(0.,dot(light,d));float g=pow(u,9.);
 float valley=exp(-max(p.z,0.)*.012);
 float v=texture(grain,vec2(p.x*.0014+p.y*.00043-t*.0013,p.z*.0055)).r;
 float fog=1.-exp(-dist*(.00142+.00087*valley+.00067*g)*(.72+v*.54));
 vec3 farColor=mix(vec3(.48,.63,.69),vec3(.98,.788,.586),g);
 farColor=mix(farColor,vec3(1.,.93,.795),.39*valley*smoothstep(.35,.8,v));
 col=mix(col,farColor,fog);
 return col+vec3(.163,.093,.022)*pow(u,38.)*(.45+fog*.5);
}
