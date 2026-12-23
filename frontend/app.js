const $ = selector => document.querySelector(selector)
const viewer=$('dialog'), grid=$('#grid'), search=$('input')
const basket=$('#basket'), cart={}, cartKey='forma.cart.v1'
const money=cents=>'$'+(cents/100).toFixed(2)
const quantity=()=>Object.values(cart).reduce((a,b)=>a+b,0)
let reviewing=false
try{
  const stored=JSON.parse(localStorage.getItem(cartKey)||'{}')
  for(const {id} of prints){
    if(Number.isInteger(stored[id]) && stored[id]>0 && stored[id]<=99) cart[id]=stored[id]
  }
}catch{}
$('#qty').textContent=quantity()
$('select').onchange=render
const key='forma.saved.v1'
let ids=new Set(), persistent=true
try {
  const stored=JSON.parse(localStorage.getItem(key)||'[]')
  ids=new Set(prints.filter(p=>stored.includes(p.id)).map(p=>p.id))
} catch { persistent=false }
let savedOnly=false, category='All', visible=[], current, opener
const pressed=(element,state)=>element.setAttribute('aria-pressed',String(state))
function picture(p,slot){
  const id=slot+p.id
  return `<svg role="img" aria-label="${p.alt}" viewBox="0 0 600 500" xmlns="http://www.w3.org/2000/svg">
  <filter id="${id}"><feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves="3" stitchTiles="stitch"/></filter>
  <rect width="600" height="500" fill="#${p.bg}"/>${p.art}
  <rect width="600" height="500" filter="url(#${id})" opacity=".32" style="mix-blend-mode:soft-light"/></svg>`
}
function toggle(p){
  if(ids.has(p.id)) ids.delete(p.id)
  else ids.add(p.id)
  try {localStorage.setItem(key,JSON.stringify([...ids]))} catch {persistent=false}
}
for(const name of ['All',...new Set(prints.map(p=>p.category))]){
  const b=document.createElement('button')
  b.textContent=name
  b.onclick=()=>{category=name;render()}
  $('#filters').append(b)
}
function changeTab(saved){
  savedOnly=saved
  search.value=''
  category='All'
  render()
}
$('#browse').onclick=()=>changeTab(false)
$('#saved').onclick=()=>changeTab(true)
$('#reset').onclick=()=>{changeTab(false);search.focus()}
search.oninput=render
function render(){
  visible=selectWorks(prints,search.value,category,savedOnly,ids)
  const direction=Number($('select').value)
  if(direction) visible.sort((a,b)=>direction*(a.priceCents-b.priceCents))
  $('h1').textContent=savedOnly?'Saved art':'Shop art prints'
  pressed($('#browse'),!savedOnly)
  pressed($('#saved'),savedOnly)
  $('#count').textContent=ids.size
  for(const b of $('#filters').children) pressed(b,b.textContent===category)
  $('#total').textContent=visible.length+' artwork'+(visible.length===1?'':'s')+(persistent?'':' (session only)')
  $('#empty').hidden=visible.length>0
  $('#empty h2').textContent=savedOnly&&!ids.size?'Tap a heart to save your first artwork.':'No matches. Try another title or artist.'
  grid.replaceChildren()
  for(const p of visible){
    const card=$('template').content.firstElementChild.cloneNode(true)
    const open=card.querySelector('.open'),heart=card.querySelector('.heart')
    open.id='open-'+p.id
    open.querySelector('.picture').innerHTML=picture(p,'tile')
    open.querySelector('strong').textContent=p.title
    open.querySelector('span').textContent=p.artist
    open.querySelector('b').textContent=money(p.priceCents)
    const add=card.querySelector('.add')
    add.setAttribute('aria-label','Add '+p.title+' to cart')
    add.onclick=()=>addToCart(p)
    open.onclick=()=>{opener=open.id;current=p;show();viewer.showModal()}
    heart.id='heart-'+p.id
    heart.setAttribute('aria-label','Save '+p.title)
    heart.innerHTML='<svg width="21" height="21" viewBox="0 0 24 24"><path stroke="currentColor" stroke-width="1.8" fill="'+(ids.has(p.id)?'currentColor':'none')+'" d="M12 21L3 12C-2 5 7 0 12 6C17 0 26 5 21 12Z"/></svg>'
    pressed(heart,ids.has(p.id))
    heart.onclick=()=>{toggle(p);render();($('#'+heart.id)||$('.heart')||$('#reset')).focus({preventScroll:true})}
    grid.append(card)
  }
}
function show(){
  $('#large').innerHTML=picture(current,'detail')
  $('#name').textContent=current.title
  $('#by').textContent=current.artist+' / '+current.category
  $('#details').textContent=money(current.priceCents)+' USD · 36 × 30 cm · Unframed matte paper print'
  $('#save').textContent=ids.has(current.id)?'Saved':'Save'
  pressed($('#save'),ids.has(current.id))
  $('#previous').disabled=$('#next').disabled=visible.length<2
}
function move(step){
  current=visible[(visible.indexOf(current)+step+visible.length)%visible.length]
  show()
}
$('#save').onclick=()=>{toggle(current);show();if(savedOnly)viewer.close()}
$('#close').onclick=()=>viewer.close()
$('#previous').onclick=()=>move(-1)
$('#next').onclick=()=>move(1)
viewer.onkeydown=e=>{
  if(basket.open)return
  if(e.key==='ArrowLeft')move(-1)
  if(e.key==='ArrowRight')move(1)
}
viewer.onclose=()=>{render();if(basket.open)return;($('#'+opener)||$('.open')||$('#reset')).focus({preventScroll:true})}
render()
function changeQuantity(p,n){
  if(n>0) cart[p.id]=Math.min(99,n)
  else delete cart[p.id]
  try{localStorage.setItem(cartKey,JSON.stringify(cart))}catch{persistent=false}
  $('#qty').textContent=quantity()
  drawCart()
}
function addToCart(p){
  reviewing=false
  changeQuantity(p,(cart[p.id]||0)+1)
  basket.showModal()
}
function drawCart(){
  $('#heading').textContent=reviewing?'Review order':'Your cart ('+quantity()+')'
  const lines=$('#lines')
  lines.replaceChildren()
  for(const p of prints.filter(p=>cart[p.id])){
    const n=cart[p.id]
    const row=document.createElement('div')
    row.className='line'
    row.innerHTML='<div class="picture">'+picture(p,'cart')+'</div><div><b></b><small></small><div class="actions"></div></div><b></b>'
    row.querySelector('b').textContent=p.title
    row.lastElementChild.textContent=money(p.priceCents*n)
    row.querySelector('small').textContent=n+' × '+money(p.priceCents)
    if(!reviewing){
      for(const [label,action,value] of [['−','Decrease',n-1],['+','Increase',n+1],['Remove','Remove',0]]){
        const button=document.createElement('button')
        button.textContent=label
        button.disabled=value>99||label==='−'&&n===1
        button.setAttribute('aria-label',action+' '+p.title)
        button.onclick=()=>{
          changeQuantity(p,value)
          const buttons=[...lines.querySelectorAll('button')]
          ;(buttons.find(b=>b.ariaLabel===button.ariaLabel&&!b.disabled)||buttons.find(b=>!b.disabled)||$('#continue')).focus()
        }
        row.querySelector('.actions').append(button)
      }
    }
    lines.append(row)
  }
  $('#sum').textContent=money(subtotal(prints,cart))+' USD'
  $('#note').textContent=(!persistent?'Storage unavailable. Changes may be temporary. ':'')+
    (!quantity()?'Your cart is empty.':reviewing?'Demo checkout. Shipping and tax are excluded. No order will be placed or payment collected.':'Unframed matte prints, 36 × 30 cm. Limit 99 per design.')
  $('#review').hidden=!quantity()
  $('#review').textContent=reviewing?'Edit cart':'Review order'
}
$('#cart').onclick=()=>{reviewing=false;drawCart();basket.showModal()}
$('#buy').onclick=()=>addToCart(current)
$('#dismiss').onclick=()=>basket.close()
$('#continue').onclick=()=>{basket.close();viewer.close()}
$('#review').onclick=()=>{reviewing=!reviewing;drawCart();basket.scrollTop=0}
