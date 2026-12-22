const test=require('node:test')
const assert=require('node:assert/strict')
const {prints,selectWorks}=require('../collection')
test('each artwork has a unique saved ID and description',()=>{
  assert.equal(new Set(prints.map(p=>p.id)).size,prints.length)
  assert.ok(prints.every(p=>p.alt && p.title && p.art))
})
test('saved, category and artist filters combine',()=>{
  const ids=new Set(['blue','ember'])
  assert.deepEqual(selectWorks(prints,'  MIRA ','Landscape',true,ids).map(p=>p.id),['ember'])
  assert.equal(selectWorks(prints,'blue','Botanical',false,ids).length,0)
  assert.equal(selectWorks(prints,'','All',false,ids).length,prints.length)
})
test('cart totals use integer cents and ignore unknown items',()=>{
  const {subtotal}=require('../collection')
  assert.equal(subtotal(prints,{}),0)
  assert.equal(subtotal(prints,{ember:2,blue:1,unknown:1}),16300)
})
