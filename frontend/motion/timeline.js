import { Vector3, MathUtils } from 'three'

const mix = MathUtils.lerp
const ease = (t,a,b) => MathUtils.smoothstep(t,a,b)
const path = (t,points) => {
  const end = points.findIndex(([time])=>time>=t)
  if (end<=0) return points[end===0?0:points.length-1].slice(1)
  const [a,...from]=points[end-1], [b,...to]=points[end]
  return from.map((v,i)=>mix(v,to[i],ease(t,a,b)))
}
export function roadZ(x) {
  return 2.45 + 1.65*Math.sin(Math.PI*(x-1.6)/34.8)**2
}
const roadLength = [0]
for(let i=1;i<=348;i++) {
  const x=1.6+i*.1
  roadLength.push(roadLength[i-1]+Math.hypot(.1,roadZ(x)-roadZ(x-.1)))
}

export function animate(m,t) {
  const {truck,doors,ramp,body,cargo,wheels,original,destination,boxes}=m
  const travel=ease(t,.55,.8)
  const x=4.4-2.8*ease(t,.29,.39)+34.8*travel
  const z=roadZ(x)
  const heading=-Math.atan((roadZ(x+.01)-roadZ(x-.01))/.02)
  truck.position.set(x,0,z)
  truck.rotation.y=heading
  const distance=mix(roadLength[Math.floor(348*travel)],roadLength[Math.ceil(348*travel)],(348*travel)%1)-2.8*ease(t,.29,.39)
  wheels.children.forEach(w=>w.rotation.z=-distance/.48)
  const open=ease(t,.39,.415)-ease(t,.515,.55)+ease(t,.805,.835)-ease(t,.94,.97)
  doors.children.forEach((hinge,i)=>hinge.rotation.y=(i?1:-1)*open*1.67)
  const extend=ease(t,.39,.42)-ease(t,.49,.52)+ease(t,.82,.845)-ease(t,.92,.95)
  ramp.visible=extend>0
  ramp.scale.x=Math.max(.001,extend)
  ramp.rotation.z=.35
  body.position.y=1.5*open
  body.position.z=-1.4*open
  body.scale.y=Math.max(.001,1-open)
  body.visible=open<.99
  cargo.visible=true
  for(const [house,arrival] of [[original,false],[destination,true]]) {
    const reveal=arrival?ease(t,.79,.855):ease(t,.05,.145)
    house.door.rotation.y=-1.55*(arrival?ease(t,.79,.83):ease(t,.015,.075))
    house.roof.position.set(0,4.6*reveal,-3.3*reveal)
    house.roof.rotation.x=-.14*reveal
    house.front.position.y=-3*reveal
    house.front.scale.y=Math.max(.001,1-reveal)
    house.roof.scale.setScalar(Math.max(.001,1-reveal))
    house.interior.visible=true
    const arranged=arrival?ease(t,.89,.95):1-ease(t,.18,.27)
    house.couch.position.x=mix(1.25,.75,arranged)
    house.couch.position.z=mix(-1.54,-1.25,arranged)
    house.table.position.x=mix(1.82,.7,arranged)
    house.table.position.z=mix(-.35,.44,arranged)
    house.glow.intensity=arrival?9*ease(t,.88,.95):0
    house.panes.forEach((pane,i)=>pane.position.x=.85+(i-1)*(.97+reveal*.52))
  }
  boxes.forEach(({root,walls,item,flaps},i)=>{
    const start=.15+i*.02, close=.24+i*.018, load=.415+i*.021, unload=.84+i*.016
    const homeX=-3.9+i*.95
    const bayX=-.24-i*.91
    const staged=-3.45-i*.93
    const pack=ease(t,start,start+.045)
    const unpack=ease(t,.9+i*.013,.936+i*.013)
    const closed=ease(t,close,close+.03)-ease(t,.882+i*.01,.912+i*.01)
    walls.scale.y=.12+.88*pack
    flaps.forEach((f,j)=>f.rotation.z=(j?-1:1)*(1-closed)*1.95)
    const lift=1-ease(t,start+.03,close)
    const settle=ease(t,.932+i*.01,.98+i*.008)
    const offset=[[-.96,-.6],[.26,-.97],[1.2,-.55]][i]
    item.position.set(offset[0]*settle,.15+1.12*lift+.88*unpack-.72*settle,.58*lift-.52*unpack+offset[1]*settle)
    item.visible=closed<1
    root.visible=t>=start
    root.scale.setScalar(Math.max(.001,ease(t,start,start+.02)))
    const loading=path(t,[
      [0,homeX,.24,-1.45],[close+.025,homeX,.24,-1.45],
      [.32+i*.012,-3.76,.24,-.25],[.355+i*.01,staged,0,1.22],
      [load,staged,0,2.45],[load+.025,-2.81,.06,2.45],
      [load+.044,-1.07,.73,2.45],[load+.056,1.6+bayX,.73,2.45]
    ])
    const unloading=path(t,[
      [unload,36.4+bayX,.73,2.45],[unload+.022,33.73,.73,2.45],
      [unload+.039,32,.06,2.45],[unload+.053,31.5-i*.92,0,1.3],
      [.91+i*.01,31.6+i*.87,.24,-.87]
    ])
    if(t>=load+.056 && t<=unload) {
      root.position.set(bayX,.73,0).applyQuaternion(truck.quaternion).add(truck.position)
      root.rotation.y=heading
      root.visible=open>.25
    } else {
      root.position.set(...(t<unload?loading:unloading))
      root.rotation.y=0
    }
  })
  // Target, orbit angle, elevation and vertical framing are interpolated together.
  const [cx,cy,cz,angle,height,span]=path(t,[
    [0,.62,1.25,0,-.52,.46,11.1],[.15,-2.1,1.2,-1.7,-.38,.83,8.5],
    [.26,-2.4,1.25,-1.4,-.23,.94,7.6],[.35,-1.7,1.1,.4,-.56,.68,9.3],
    [.43,-.5,1.2,1.8,-.81,.54,8.7],[.55,1.6,1.25,2.4,-.59,.48,8.9],
    [.625,8,1.2,3.2,-.48,.46,12],[.75,31,1.3,2.8,-.32,.42,12],
    [.81,35,1.3,1,-.62,.55,10.5],[.875,33.8,1.2,1,-.7,.67,9.6],
    [.95,33,1.2,-1,-.38,.79,8.6],[1,34.4,1.4,.1,-.53,.52,11.3]
  ])
  const follow=ease(t,.55,.625)-ease(t,.75,.81)
  const target=new Vector3(mix(cx,x,follow),cy,mix(cz,z,follow))
  return {target,angle,height,span}
}
