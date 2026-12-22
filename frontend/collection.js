// Original sample prints. Only trusted, locally authored SVG goes into this renderer.
const repeat = (n, draw) => Array.from({length:n}, (_,i)=>draw(i)).join('')
const disc = (x,y,r,color) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#${color}"/>`
const path = (d,c) => `<path d="${d}" fill="#${c}"/>`
const coast = colors => disc(385,175,108,colors[0]) +
  ['M0 170 Q130 200 220 300 T600 250','M0 410 Q110 325 255 320 T600 160','M0 305 Q180 290 320 415 T600 330','M0 490 Q150 440 290 430 T600 285'].map((d,i)=>path(d+' V500H0Z',colors[i+1])).join('')
const arches = (a,b) => repeat(16,i=>`<path d="M${32+i*14} 510 V240 a${232-i*14} ${232-i*14} 0 0 1 ${464-i*28} 0 V510" fill="none" stroke="#${i<9?a:b}" stroke-width="8"/>`)
const bloom = (c,n) => repeat(n,i=>`<ellipse cx="300" cy="117" rx="47" ry="139" fill="#${c}" transform="rotate(${360*i/n} 300 250)"/>`)
const prints = [
 ['ember','Ember Coast','Mira Vale','Landscape','f5d9aa','Vermilion sun over rolling rust and charcoal hills',coast(['f4441d','db793d','b44829','762e24','202a28'])],
 ['blue','Blue Reverie','Leo Park','Abstract','244ac0','Ivory cutout with flowing lobes on cobalt blue',path('M-10 405C165 380 90 215 18 175S44 30 126 131S230 203 189 52S322 -55 303 81S335 188 425 54S584 63 443 156S392 245 524 196S655 279 502 288S378 368 524 387S543 511 418 454S320 395 330 530H155Q255 334 -10 485Z','f8ecd4')],
 ['portal','Quiet Passage','Ana Reed','Architecture','edb4a4','Pink archways framing a distant sun and staircase',path('M0 0H270L0 500Z','dd8066')+path('M130 500V232A170 170 0 0 1 470 232V500Z','9b493a')+path('M195 500V234A137 137 0 0 1 469 234V500Z','f6c786')+disc(357,222,55,'fff2ca')+repeat(8,i=>path(`M${195-14*i} ${320+i*24}h274v24h-274Z`,i%2?'a94c36':'ca6345'))+path('M600 150L342 500H600Z','773832')],
 ['petal','Golden Hour','Noa Ellis','Botanical','203f35','Ochre petals surrounding a dark green center',bloom('f4b62d',14)+disc(300,250,60,'192e27')],
 ['loop','In Sequence','Leo Park','Abstract','f8e9cd','Parallel orange and burgundy arches',arches('e84c20','692239')],
 ['tide','Low Tide','Mira Vale','Landscape','bed8db','A pale moon over layered blue slopes',coast(['fff2c8','85acaf','518ba1','22536a','142d45'])],
 ['atrium','The Atrium','Ana Reed','Architecture','386785','White colonnade against a deep blue sky',disc(474,100,64,'fac95f')+repeat(4,i=>path(`M${i*160-20} 500V150h160v350h-22V284a58 58 0 0 0 -116 0V500Z`,'f8e6bf'))+path('M0 440L600 325V500H0Z','bc6746')],
 ['rose','Wild Rose','Noa Ellis','Botanical','f3b3bd','Crimson flower with a golden center',bloom('c41f36',9)+disc(300,250,76,'ffb726')],
 ['orbit','Orbital Study','Ivo Lane','Abstract','212026','Offset rings in lime and cream',repeat(22,i=>disc(300+i*4,250,236-i*10,i%2?'232324':i<12?'dcec77':'ffecd6'))]
].map(([id,title,artist,category,bg,alt,art],index)=>({priceCents:[4900,6500,5500,3900,4500,5900,7500,4200,6900][index],id,title,artist,category,bg,alt,art}))

function selectWorks(items,query,category,savedOnly,ids){
  const term=query.trim().toLowerCase()
  return items.filter(p=>(!savedOnly||ids.has(p.id)) &&
    (category==='All'||category===p.category) &&
    (p.title+' '+p.artist).toLowerCase().includes(term))
}
function subtotal(items,cart){
  return items.reduce((sum,p)=>sum+p.priceCents*(cart[p.id]||0),0)
}
if(typeof module!=='undefined') module.exports={prints,selectWorks,subtotal}

