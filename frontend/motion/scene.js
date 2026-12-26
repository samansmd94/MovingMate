import * as T from 'three'
import { opening } from './opening.js'
import { models } from './models.js'
import { landscape } from './landscape.js'
import { animate } from './timeline.js'

export function createScene(canvas) {
  const compact = matchMedia('(max-width: 760px)').matches
  const renderer = new T.WebGLRenderer({canvas,alpha:true,antialias:!compact,powerPreference:'low-power'})
  renderer.setPixelRatio(Math.min(devicePixelRatio,compact?1.25:1.75))
  renderer.shadowMap.enabled=true
  renderer.shadowMap.type=T.PCFSoftShadowMap
  const scene=new T.Scene()
  const camera=new T.OrthographicCamera(-1,1,1,-1,.1,95)
  const sun=new T.DirectionalLight(0xffefd8,2.6)
  sun.castShadow=true
  sun.shadow.mapSize.setScalar(compact?512:1024)
  Object.assign(sun.shadow.camera,{left:-11,right:11,bottom:-11,top:11,near:.1,far:48})
  sun.shadow.camera.updateProjectionMatrix()
  sun.shadow.normalBias=.023
  sun.shadow.bias=-.00015
  scene.add(sun,sun.target,new T.HemisphereLight(0xe4f6ff,0xffeee0,2.2))
  const model=models(scene,compact)
  const scenery=landscape(model)
  const intro=opening(scene,model)
  let aspect=1, width=0, heightPx=0
  function resize(){
    const {clientWidth:w,clientHeight:h}=canvas
    if(!w||!h||(width===w && heightPx===h)) return
    width=w
    heightPx=h
    aspect=w/h
    renderer.setSize(w,h,false)
  }
  function draw(t,dx,dy,time=1,blend=1){
    resize()
    const pose=animate(model,t)
    scenery(t,blend)
    intro(time,blend,pose,aspect)
    const {target,angle,height,span}=pose
    const minimumWidth = T.MathUtils.lerp(16.6, 8.4, T.MathUtils.smoothstep(t,.025,.15))
    const endingWidth = T.MathUtils.lerp(9, 15.6, T.MathUtils.smoothstep(t,.92,1))
    const frame=Math.max(span,minimumWidth/aspect,endingWidth/aspect)
    camera.top=frame/2
    camera.bottom=-frame/2
    camera.right=frame*aspect/2
    camera.left=-camera.right
    camera.updateProjectionMatrix()
    const yaw=angle+dx
    camera.position.set(17*Math.sin(yaw),17*(height+dy),17*Math.cos(yaw)).add(target)
    camera.lookAt(target)
    sun.target.position.copy(target)
    sun.position.copy(target).add(new T.Vector3(-6,13,7))
    sun.intensity=2.6-.7*(1-blend)
    renderer.render(scene,camera)
  }
  function dispose(){
    const resources=new Set()
    scene.traverse(n=>{
      if(n.isMesh||n.isLine){
        resources.add(n.geometry)
        resources.add(n.material)
        if(n.material.map) resources.add(n.material.map)
      }
    })
    for(const resource of resources) resource.dispose()
    sun.shadow.dispose()
    renderer.dispose()
  }
  return {draw,resize,dispose}
}
