import * as T from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'

export function models(scene, compact) {
  const materials = new Map(), shapes = new Map()
  const navy = 0x112b46, mint = 0x52d6ad, green = 0x16785d, white = 0xfffcf4
  const oak = 0xcd9361, glass = 0x8db8c8, cream = 0xf2e5d0
  function group(parent, name, x=0,y=0,z=0) {
    const node = new T.Group()
    node.name = name
    node.position.set(x,y,z)
    parent.add(node)
    return node
  }
  function mesh(parent, geometry, color, x,y,z) {
    if (!materials.has(color)) materials.set(color,new T.MeshStandardMaterial({color,roughness:.72}))
    const node = new T.Mesh(geometry,materials.get(color))
    node.position.set(x,y,z)
    node.castShadow = node.receiveShadow = true
    parent.add(node)
    return node
  }
  function box(parent,color,x,y,z,w,h,d,r=.035) {
    const key = [w,h,d,r].join()
    if (!shapes.has(key)) shapes.set(key, r && !compact ? new RoundedBoxGeometry(w,h,d,1,r) : new T.BoxGeometry(w,h,d))
    return mesh(parent,shapes.get(key),color,x,y,z)
  }
  const cylinder = new T.CylinderGeometry(1,1,1,compact?12:24)
  function round(parent,color,x,y,z,r,h) {
    const node = mesh(parent,cylinder,color,x,y,z)
    node.scale.set(r,h,r)
    return node
  }
  const treeTop = new T.ConeGeometry(1,1,compact?7:12)
  function tree(parent,x,z,h) {
    const trunk = group(parent,'cedar',x,0,z)
    round(trunk,oak,0,h*.18,0,.1,h*.36)
    for (let i=0;i<2;i++) {
      const crown = mesh(trunk,treeTop, i?green:0x266759,0,h*(.53+i*.2),0)
      crown.scale.set(h*(.27-i*.07),h*.63,h*(.27-i*.07))
    }
  }
  function home(destination,x) {
    const prefix = destination?'destination':'original'
    const root = group(scene,prefix+'Home',x,0,-2.1)
    const roof = group(root,prefix+'Roof')
    const interior = group(root,prefix+'Furniture')
    const front = group(root,'facade')
    box(root,cream,0,.12,0,6,.24,4.7)
    box(root,white,0,1.63,-2.19,5.8,2.85,.16)
    box(root,white,2.82,1.63,0,.16,2.85,4.4)
    box(root,white,-2.82,1.63,-1.7,.16,2.85,1)
    box(front,white,-2.36,1.63,2.2,.95,2.85,.16)
    box(front,white,.84,1.63,2.2,4.05,2.85,.16)
    box(front,white,-1.32,2.79,2.2,1.15,.52,.16)
    const door = group(root,prefix+'Door',-1.9,.24,2.25)
    box(door,green,.56,1.14,0,1.1,2.28,.13)
    round(door,cream,.92,1.06,.1,.06,.12)
    box(root,oak,-1.3,.09,2.65,1.7,.18,.76)
    box(front,navy,.88,2.77,2.48,3.4,.1,.45)
    box(front,oak,-1.35,2.72,2.55,1.65,.12,.65)
    const lamp=group(interior,'reading lamp',2.2,.3,-1.8)
    round(lamp,navy,0,.04,0,.24,.08)
    round(lamp,oak,0,.78,0,.04,1.5)
    mesh(lamp,new T.CylinderGeometry(.28,.44,.55,20),cream,0,1.61,0)
    box(interior,oak,-1.38,1.49,-1.96,1.24,.07,.35)
    for(let i=0;i<3;i++) box(interior,[navy,oak,green][i],-1.65+i*.28,1.8,-2.06,.2,.55,.09)
    box(interior,oak,2.69,1.25,.78,.08,1.24,1.24)
    box(interior,cream,2.62,1.25,.78,.09,1.13,1.12)
    box(interior,green,2.56,1.25,.78,.045,.85,.85)
    box(interior,mint,2.52,1.39,.68,.045,.42,.42)
    const panes = []
    for (const [px,pz,wall] of [[.85,2.31,front],[.85,-2.07,root]]) {
      box(wall,navy,px,1.69,pz,3.04,1.9,.09)
      for (let i=-1;i<=1;i++) {
        const pane=box(wall,glass,px+i*.97,1.69,pz+.06,.89,1.74,.06)
        if (wall===root) panes.push(pane)
      }
    }
    for (let i=0;i<5;i++) box(front,oak,-2.65+i*.14,1.62,2.32,.08,2.75,.09)
    box(roof,navy,0,3.14,0,6.32,.24,4.98,.08)
    box(roof,white,0,3.29,0,6.12,.1,4.78)
    box(roof,green,0,3.36,0,5.86,.06,4.52)
    box(roof,navy,1.83,3.66,-1.6,.62,.7,.62)
    box(roof,white,1.83,4.02,-1.6,.74,.1,.74)
    box(interior,0xe6d7bd,.35,.27,.25,3.85,.06,2.7)
    const couch = group(interior,'sofa',.75,.3,-1.25)
    box(couch,green,0,.31,0,2.8,.52,.99,.14)
    box(couch,green,0,.78,-.34,2.76,.66,.29,.12)
    for (const side of [-1,1]) {
      box(couch,mint,side*.6,.59,.08,1.17,.23,.7,.1)
      box(couch,green,side*1.32,.61,.05,.22,.52,.92,.1)
      box(couch,cream,side*.86,.92,-.13,.48,.46,.2,.08).rotation.z=side*.16
    }
    const table=group(interior,'coffee table',.7,.3,.44)
    round(table,oak,0,.47,0,.72,.11)
    round(table,navy,0,.24,0,.12,.48)
    round(table,navy,0,.04,0,.36,.07)
    round(interior,oak,-2.18,.53,-1.35,.28,.59)
    for(let i=0;i<5;i++) {
      const leaf=box(interior,green,-2.18,.99,-1.35,.18,.72,.13,.06)
      leaf.rotation.set(Math.sin(i*2.5)*.54,0,Math.cos(i*2.5)*.6)
    }
    const light=group(root,prefix+'Lighting')
    const glow = new T.PointLight(0xffbf6a,0,5)
    glow.position.set(.4,2.1,.4)
    light.add(glow)
    return {root,roof,door,front,interior,couch,table,panes,glow}
  }
  const original=home(false,-2.4), destination=home(true,33)
  const neighbour=home(true,8.7)
  neighbour.root.scale.setScalar(.68)
  neighbour.root.position.z=-4.5
  const porch=group(scene,'porchBoxes',-1.6,0,.68)
  box(porch,oak,0,.37,0,.75,.74,.72)
  box(porch,cream,0,.75,0,.16,.025,.72)
  box(porch,oak,-.09,.98,0,.53,.46,.54)
  box(porch,cream,-.09,1.22,0,.14,.02,.54)
  const truck=group(scene,'truck')
  const wheels=group(truck,'truckWheels')
  const doors=group(truck,'truckCargoDoors')
  const ramp=group(truck,'loadingRamp',-2.67,.67,0)
  const body=group(truck,'cargo')
  box(truck,navy,0,.52,0,5.6,.28,2.05)
  box(body,white,-.85,1.83,0,3.65,2.3,2.16,.11)
  box(body,green,-.85,.88,0,3.56,.28,2.19)
  box(body,mint,-.85,1.08,0,3.56,.12,2.19)
  box(truck,mint,1.85,1.26,0,1.84,1.24,2.04,.18)
  box(truck,mint,1.54,2.02,0,1.22,1.04,2,.14)
  box(truck,navy,1.61,2.02,0,1.16,.76,2.04,.09)
  box(truck,glass,2.19,2.02,0,.07,.66,1.83)
  box(truck,mint,1.4,2.02,0,.09,.83,2.08)
  box(truck,navy,2.79,.72,0,.14,.21,2.1)
  for(const side of [-1,1]){
    box(truck,white,2.78,1.13,side*.72,.07,.21,.45)
    box(truck,navy,1.3,1.48,side*1.04,.24,.055,.05)
    box(truck,navy,2.07,1.91,side*1.13,.24,.33,.15)
    const hinge=group(doors,'door',-2.68,.7,side*1.05)
    box(hinge,cream,0,1.12,-side*.52,.08,2.24,1.03)
    box(hinge,navy,-.065,1.1,-side*.86,.05,1.97,.055)
    for(const x of [-1.77,1.92]){
      const wheel=group(wheels,'wheel',x,.48,side*.97)
      for(const [color,r,z,h] of [[navy,.48,0,.32],[white,.28,.17,.06],[glass,.18,.21,.04],[navy,.08,.24,.04]]){
        round(wheel,color,0,0,side*z,r,h).rotation.x=Math.PI/2
      }
      for(let spoke=0;spoke<5;spoke++){
        const angle=spoke*Math.PI*2/5
        const hub=box(wheel,white,.16*Math.sin(angle),.16*Math.cos(angle),side*.24,.045,.12,.02)
        hub.rotation.z=-angle
      }
    }
  }
  box(ramp,0x8397a1,-.93,0,0,1.86,.09,1.85)
  for(let i=0;i<6;i++) box(ramp,cream,-.17-i*.3,.05,0,.035,.02,1.76)
  for(const side of [-1,1]){
    box(truck,navy,2.77,.89,side*.5,.08,.2,.77)
    box(truck,cream,2.83,1.13,side*.77,.04,.16,.36)
    box(truck,0x263e52,1.82,.71,side*1.04,1.3,.09,.11)
    box(truck,0xc0e2e4,1.46,2.01,side*1.035,.13,.65,.015).rotation.z=-.42
    box(body,0xe6e1d6,-.87,2.87,side*1.08,3.54,.07,.07)
    for(const x of [-2.46,.74]) box(body,cream,x,1.84,side*1.08,.055,2.06,.04)
  }
  const sign = document.createElement('canvas')
  sign.width=512
  sign.height=160
  const ctx=sign.getContext('2d')
  ctx.fillStyle='#52d6ad'
  ctx.translate(12,1)
  ctx.scale(3.8,3.8)
  ctx.fill(new Path2D('M1 34 9 6h8l5 13L32 6h9l-8 28h-8l4-15-10 12-5-12-5 15z'))
  ctx.resetTransform()
  ctx.font='bold 69px Arial'
  ctx.fillStyle='#112b46'
  ctx.fillText('Move',179,105)
  ctx.fillStyle='#16785d'
  ctx.fillText('Mate',346,105)
  const texture=new T.CanvasTexture(sign)
  texture.colorSpace=T.SRGBColorSpace
  const brand = new T.Mesh(new T.PlaneGeometry(3,.94),new T.MeshBasicMaterial({map:texture,transparent:true}))
  brand.position.set(-.86,1.97,1.09)
  body.add(brand)
  const cargo = group(truck,'cargoFloor')
  box(cargo,oak,-.86,.68,0,3.6,.1,2)
  box(cargo,cream,-.86,1.78,-1.02,3.6,2.26,.1)
  box(cargo,white,.88,1.79,0,.1,2.26,2.1)
  const packingBoxes=group(scene,'packingBoxes')
  const boxes = [0,1,2].map(i=>{
    const root=group(packingBoxes,'carton')
    const walls=group(root,'walls')
    box(walls,oak,0,.04,0,.84,.08,.84)
    const flaps=[]
    for(const side of [-1,1]){
      box(walls,0xdba36d,side*.4,.39,0,.04,.74,.84)
      box(walls,0xdba36d,0,.39,side*.4,.84,.74,.04)
      const flap=group(walls,'flap',side*.4,.76,0)
      box(flap,0xefbf8b,-side*.2,0,0,.4,.035,.83)
      flaps.push(flap)
    }
    box(walls,cream,0,.45,.43,.3,.18,.02)
    box(walls,navy,0,.45,.45,.18,.025,.02)
    const item=group(root,'belonging')
    if(i===0) {
      for(let j=0;j<3;j++) box(item,[green,cream,navy][j],0,.09*j,0,.46,.085,.31)
    } else if(i===1){
      round(item,green,0,.15,0,.18,.31)
      round(item,cream,0,.35,0,.11,.14)
    } else {
      box(item,mint,0,.12,0,.52,.24,.48,.08)
      box(item,white,0,.26,0,.48,.06,.44)
    }
    return {root,walls,flaps,item}
  })
  const landscape=group(scene,'landscape')
  const buildings=group(landscape,'buildings'),trees=group(landscape,'trees'),mountains=group(landscape,'mountains')
  const road=group(scene,'road')
  for (const x of [-3.65,31.75]) {
    for(let i=0;i<4;i++) box(scene,0xf6ede1,x,.015,.95+i*.48,1.32,.06,.37)
    for (const side of [-1,1]) {
      const planter=group(scene,'planter',x+side*1.35,0,.7)
      round(planter,oak,0,.25,0,.31,.5)
      const shrub=mesh(planter,new T.DodecahedronGeometry(.47,0),green,0,.68,0)
      shrub.scale.y=1.3
    }
  }
  const base=box(scene,0xc6e6db,17,-.22,0,52,.4,13,.18)
  base.castShadow=false
  for(const x of [-5.8,1,30,36.5]) tree(scene,x,-3.6,3.4)
  return {original,destination,neighbour,porch,base,truck,wheels,doors,ramp,body,cargo,boxes,landscape,buildings,trees,mountains,road,box,tree,compact}
}
