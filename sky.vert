out vec2 st;
void main(){
 st=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);
 gl_Position=vec4(st,1.,1.);
}
