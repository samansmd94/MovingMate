import test from 'node:test'
import assert from 'node:assert/strict'
import { Scene } from 'three'
import { opening } from '../frontend/motion/opening.js'
import { models } from '../frontend/motion/models.js'
import { landscape } from '../frontend/motion/landscape.js'
import { animate } from '../frontend/motion/timeline.js'
import { chapterAt } from '../frontend/motion/chapters.js'

// Only the painted truck sign needs browser APIs when constructing the scene.
globalThis.document = {createElement:()=>({getContext:()=>({
  translate(){},scale(){},fill(){},resetTransform(){},fillText(){}
})})}
globalThis.Path2D = class {}

for (const compact of [false,true]) {
  test('Reversible moving journey, compact=' + compact,()=>{
    const scene = new Scene()
    const model = models(scene, compact)
    const update = landscape(model)
    const truck = model.truck
    const boxes = model.boxes.map(box=>box.root)
    const draw = t=>{
      const camera = animate(model,t)
      update(t)
      scene.updateMatrixWorld()
      const transforms=[]
      scene.traverse(node=>transforms.push(node.visible,...node.matrixWorld.elements))
      assert.ok(transforms.every(value=>typeof value==='boolean'||Number.isFinite(value)))
      return {camera,transforms}
    }
    const progress=[0,.05,.11,.15,.23,.31,.35,.42,.46,.51,.55,.63,.7,.8,.85,.91,.95,1]
    const frames=progress.map(draw)
    for(let i=progress.length-1;i>=0;i--) assert.deepEqual(draw(progress[i]),frames[i])
    assert.equal(model.truck,truck)
    assert.deepEqual(model.boxes.map(box=>box.root),boxes)
    draw(.15)
    assert.ok(model.original.roof.position.y>4)
    draw(.29)
    assert.ok(boxes.every(box=>box.visible))
    draw(.46)
    assert.ok(model.ramp.visible && !model.body.visible)
    draw(.7)
    assert.ok(model.landscape.visible && truck.position.x>10)
    draw(1)
    assert.ok(model.destination.glow.intensity>0 && boxes.every(box=>box.position.x>30))
    assert.ok(!model.ramp.visible && model.body.visible)
    assert.deepEqual([-.1,0,.15,.35,.55,.8,.95,1].map(chapterAt),[0,1,2,3,4,5,6,6])
  })
}

test('The automatic intro drives the same truck into the scroll-controlled starting pose',()=>{
  const scene = new Scene()
  const model = models(scene, false)
  const intro = opening(scene, model)
  const pose = animate(model,0)
  const start = model.truck.position.clone()
  intro(0,0,pose,2)
  const first = model.truck.position.x
  const wheel = model.wheels.children[0].rotation.z
  const middle = animate(model,0)
  intro(.5,0,middle,2)
  assert.ok(model.truck.position.x > first)
  assert.notEqual(model.wheels.children[0].rotation.z,wheel)
  const handoff = animate(model,0)
  intro(.5,1,handoff,2)
  assert.deepEqual(model.truck.position,start)
  assert.deepEqual(handoff,animate(model,0))
  assert.equal(model.neighbour.root.visible,false)
})
