import * as T from 'three'
import { roadZ } from './timeline.js'

// The intro slides into the first house shot without replacing the truck or camera.
export function opening(scene, model) {
  const skyline=new T.Group()
  skyline.name='evening skyline'
  scene.add(skyline)
  const moon=new T.Mesh(new T.SphereGeometry(1.05,32,18),new T.MeshBasicMaterial({color:0xd9f4e9}))
  moon.position.set(8.6,6.1,-13)
  skyline.add(moon)
  const peak=new T.ConeGeometry(1,1,7)
  for(let i=0;i<9;i++){
    const height=4.8+Math.sin(i*1.7)*1.6
    const mountain=new T.Mesh(peak,new T.MeshStandardMaterial({color:i%2?0x2d6171:0x21465d,flatShading:true}))
    mountain.scale.set(5,height,3)
    mountain.position.set(i*4.5-18,height/2,-10)
    skyline.add(mountain)
  }
  for(let i=0;i<12;i++){
    const x=(i-5)*1.5
    const height=2.3+(i%4)*.68
    model.box(skyline,0x356574,x,height/2,-6.8,1.15,height,1.4)
    for(let j=0;j<3;j++){
      model.box(skyline,0x75b4b1,x,.7+j*.52,-6.08,.67,.11,.08)
    }
  }
  const lines=new T.Group()
  scene.add(lines)
  for(let i=0;i<22;i++){
    const x=i*1.2-12
    const stripe=model.box(lines,0xe6efe8,x,.03,roadZ(x)+1.55,.65,.023,.09)
    stripe.rotation.y=-Math.atan((roadZ(x+.1)-roadZ(x-.1))/.2)
  }
  const lamps=new T.PointLight(0xffcc81,0,6)
  lamps.position.set(-1.3,2,1.4)
  scene.add(lamps)
  const evening=new T.Color(0x285468)
  return (time,blend,camera,aspect)=>{
    const night=1-blend
    skyline.visible=lines.visible=night>0
    skyline.position.y=-2*blend
    skyline.scale.y=Math.max(.001,night)
    lines.scale.y=Math.max(.001,night)
    model.neighbour.root.visible=night>0
    model.neighbour.root.position.x=8.7+blend*16
    model.neighbour.root.position.y=0
    model.neighbour.root.scale.setScalar(.68)
    model.porch.visible=night>0
    model.porch.scale.setScalar(Math.max(.001,night))
    lamps.intensity=night*6
    model.base.material.color.set(0xc6e6db).lerp(evening,night)
    model.base.position.x=17-10*night
    if(!night) return
    const truck=model.truck
    const drive=1-(1-time)**1.5
    const x=truck.position.x-10.4*(1-drive)*night
    truck.position.set(x,0,roadZ(x))
    truck.rotation.y=-Math.atan((roadZ(x+.1)-roadZ(x-.1))/.2)
    for(const wheel of model.wheels.children) wheel.rotation.z=(4.4-x)/.48
    const portrait=aspect<1.15
    const width=portrait?18:24
    const span=Math.max(portrait?19:12.4,width/aspect)
    moon.position.set(portrait?6.6:8.6,portrait?7.2:5.45,-13)
    camera.target.lerp(new T.Vector3((drive-.5)*1.9,portrait?8.2:4.45,0),night)
    camera.angle=T.MathUtils.lerp(camera.angle,-.12+.05*drive,night)
    camera.height=T.MathUtils.lerp(camera.height,.23+.06*drive,night)
    camera.span=T.MathUtils.lerp(camera.span,span,night)
  }
}
