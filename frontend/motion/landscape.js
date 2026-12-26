import * as T from 'three'
import { roadZ } from './timeline.js'

export function landscape(model) {
  const {road,buildings,trees,mountains,box,tree,compact}=model
  const roadPoints=[]
  const vertices=[]
  for(let i=0;i<=100;i++){
    const x=-6+i*.49, z=roadZ(x)
    roadPoints.push(new T.Vector3(x,.025,z-1.6))
    vertices.push(x,.01,z-1.95,x,.01,z+1.95)
  }
  const asphalt=new T.BufferGeometry()
  asphalt.setAttribute('position',new T.Float32BufferAttribute(vertices,3))
  const indices=[]
  for(let i=0;i<200;i+=2) indices.push(i,i+1,i+2,i+1,i+3,i+2)
  asphalt.setIndex(indices)
  asphalt.computeVertexNormals()
  const surface=new T.Mesh(asphalt,new T.MeshStandardMaterial({color:0x9caeb2,side:T.DoubleSide}))
  surface.receiveShadow=true
  road.add(surface)
  const route=new T.Mesh(
    new T.TubeGeometry(new T.CatmullRomCurve3(roadPoints),100,.045,6,false),
    new T.MeshBasicMaterial({color:0x16785d})
  )
  road.add(route)
  for(let i=0;i<10;i++){
    const x=4+i*3.1, height=2.5+Math.sin(i*1.6)*1.3+(i%3)*1.4
    box(buildings,i%2?0xd4e7e6:0xfdfbf5,x,height/2,-4,2,height,2,.07)
    box(buildings,0x537580,x,height*.52,-2.97,1.52,height*.86,.06)
    for(let n=1;n<height;n++) box(buildings,0xd4e7e6,x,n,-2.91,1.65,.12,.08)
    if(i%2===0) box(buildings,0x112b46,x,height+.13,-4,1.1,.26,1)
    tree(trees,x-1.3,-1.7,1.8+i%3)
    if(!compact && i%2) tree(trees,x+1,6.7,2.1)
  }
  const peak=new T.ConeGeometry(1,1,7)
  for(let i=0;i<7;i++){
    const h=5+Math.sin(i*1.5)*1.4
    for(const snow of [false,true]){
      const m=new T.Mesh(peak,new T.MeshStandardMaterial({color:snow?0xf8fffb:0x82b9b6}))
      m.scale.set(snow?1.15:4.7,snow?h*.25:h,snow?1.15:4.7)
      m.position.set(i*5.2+1,snow?h*.875:h*.5,-8.6)
      mountains.add(m)
    }
  }
  const asphaltColor=new T.Color(0x9caeb2)
  const nightRoad=new T.Color(0x172f45)
  return (t,blend=1)=>{
    const appear=T.MathUtils.smoothstep(t,.49,.62)
    const leave=1-T.MathUtils.smoothstep(t,.75,.86)
    const scale=appear*leave
    model.landscape.visible=scale>0
    buildings.scale.y=scale
    trees.scale.setScalar(Math.sqrt(scale))
    mountains.scale.y=scale
    route.geometry.setDrawRange(0,36*Math.floor(100*T.MathUtils.smoothstep(t,.55,.81)))
    surface.material.color.set(0xc6e6db).lerp(asphaltColor,appear).lerp(nightRoad,1-blend)
  }
}
