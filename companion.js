(() => {
  const root = document.querySelector('.sidekick')
  const actor = root.querySelector('.jumper')
  const dock = document.querySelector('.dock')
  const portrait = document.querySelector('.hero figure img')
  const chute = actor.querySelector('.chute')
  const bubble = root.querySelector('.remark')
  const reduce = matchMedia('(prefers-reduced-motion: reduce)')
  const limbs = ['.leg.left','.leg.right','.arm.back','.arm.front','.hand']
    .map(s => actor.querySelector(s))
  const route = [...document.querySelectorAll(
    '.content > section, .career > .position:not(:first-child), #work > article:not(:first-of-type)'
  )].map((el, i) => ({
    el, fraction: i % 2 ? .9 : .1, line: el.dataset.say || ''
  }))
  const clamp = t => Math.max(0, Math.min(1, t))
  const mix = (a,b,t) => a+(b-a)*t
  const ease = t => t*t*(3-2*t)
  let home, size, stops, active = 0, flight, frame, pos
  let direction = 1
  function measure(){
    const rect = dock.getBoundingClientRect()
    size = actor.offsetHeight
    home = {x:rect.left+rect.width/2, y:rect.bottom+1}
    stops = route.map(({el, fraction, line})=>{
      const r = el.getBoundingClientRect()
      return {x:r.left+r.width*fraction, y:r.top+scrollY, line}
    })
    queue()
  }
  function landing(i){
    if(!i)return home
    const {x,y}=stops[i-1]
    return {x,y:y-scrollY}
  }
  // Map landmarks in the original 3:4 portrait through its responsive cover crop.
  function landmark(x,y){
    const r=portrait.getBoundingClientRect()
    const height=Math.max(r.height,r.width*4/3)
    const width=height*.75
    const offset=parseFloat(getComputedStyle(portrait).objectPosition.split(' ')[1])/100
    return {x:r.left+(r.width-width)/2+x*width,y:r.top+(r.height-height)*offset+y*height}
  }
  function climb(now){
    const shoulder=landmark(.78,.638)
    const head=landmark(.51,.197)
    const {stage,start,from}=flight
    const to=[shoulder,head,home][stage]
    const duration=[530,430,510][stage]
    const t=clamp((now-start)/duration)
    direction=Math.sign(to.x-from.x)||1
    if(t<1){
      const arc=Math.min(stage===2?37:89,Math.max(10,to.y-size-6))
      const x=mix(from.x,to.x,ease(t))
      const y=mix(from.y,to.y,t)-4*t*(1-t)*arc
      draw({x,y},t)
    }else if(stage===2){
      flight=null
      draw(home)
      return
    }else{
      draw(to)
      // Let the player see the landing before the next takeoff.
      if(stage===0 && scrollY>1 && head.y<size+document.querySelector('.bar').getBoundingClientRect().bottom){
        flight.start=now-duration
        return
      }
      if(now-start>=duration+(stage===0?185:280)){
        flight={stage:stage+1,from:to,start:now}
      }
    }
    queue()
  }
  function destination(){
    if(reduce.matches || scrollY<36)return 0
    const end = scrollY+innerHeight >= document.documentElement.scrollHeight-3
    if(end)return stops.length
    let i=0
    for(const stop of stops){
      const limit=innerHeight*(i===0?.84:.64)
      if(stop.y-scrollY>limit) break
      i++
    }
    // Stay on the real divider until it is about to scroll under the header.
    const safe = document.querySelector('.bar').getBoundingClientRect().bottom+size+18
    if(i && i<stops.length && landing(i).y<safe){
      if(landing(i+1).y<=innerHeight-8)i++
      else return 0
    }
    return i
  }
  function speak(){
    bubble.classList.remove('show')
    if(!active || !stops[active-1]?.line)return
    bubble.textContent=stops[active-1].line
    bubble.classList.toggle('flip',pos.x>innerWidth/2)
    bubble.style.marginLeft=(pos.x>innerWidth/2?-bubble.offsetWidth-size*.53:size*.53)+'px'
    bubble.style.marginTop=(-size*.56-bubble.offsetHeight/2)+'px'
    bubble.classList.add('show')
  }
  function draw(point, t=1, canopy=0){
    pos=point
    const moving=!!flight
    const bend=moving?.17*Math.sin(Math.PI*clamp((t-.85)/.15)):0
    const lift=moving?Math.sin(t*Math.PI):0
    const face=moving?direction:(!active || point.x<innerWidth/2?1:-1)
    actor.style.transform='translate3d('+point.x+'px,'+point.y+'px,0) scale('+
      face*(1+bend)+','+(1-bend)+')'
    root.classList.toggle('home',!moving&&!active)
    root.classList.toggle('rest',!moving&&!!active)
    root.classList.add('ready')
    bubble.style.transform='translate3d('+point.x+'px,'+point.y+'px,0)'
    chute.style.opacity=canopy
    chute.style.transform='scale('+canopy+') rotate('+Math.sin(t*9)*5+'deg)'
    const pose=[-44*lift,53*lift,95*lift+58*canopy,94-132*lift,45-44*lift]
    limbs.forEach((limb,i)=>limb.style.transform=moving?'rotate('+pose[i]+'deg)':'')
  }
  function tick(now){
    frame=0
    const next=destination()
    const to=landing(next)
    if(!pos || reduce.matches){
      active=next
      flight=null
      draw(to)
      speak()
      return
    }
    if(next!==active){
      const drop=to.y-pos.y
      direction=Math.sign(to.x-pos.x)||1
      const returning=next===0 && scrollY<stops[0].y && landmark(.78,.638).y>size
      flight=returning ? {stage:0,from:pos,start:now} :
        {from:pos,start:now,parachute:drop>155,duration:next===0?460:drop>155?850:570}
      active=next
      bubble.classList.remove('show')
    }
    if(!flight){draw(to);return}
    if(flight.stage!==undefined){climb(now);return}
    const {from,start,duration,parachute}=flight
    const t=clamp((now-start)/duration)
    if(t>=1){
      flight=null
      draw(to)
      speak()
      return
    }
    // Recompute the destination each frame so the feet meet the moving page.
    const canopy=parachute?ease(clamp(t*5))*ease(clamp((1-t)*5)):0
    const arc=Math.min(92,Math.max(12,Math.min(from.y,to.y)-size-15))
    const x=mix(from.x,to.x,ease(t))+canopy*Math.sin(t*3*Math.PI)*10
    const y=mix(from.y,to.y,parachute?t*t*(2-t):t)-arc*4*t*(1-t)
    draw({x,y},t,canopy)
    queue()
  }
  function queue(){
    if(!frame)frame=requestAnimationFrame(tick)
  }
  addEventListener('scroll',queue,{passive:true})
  addEventListener('resize',measure)
  reduce.addEventListener('change',measure)
  const observer=new ResizeObserver(measure)
  document.querySelectorAll('.profile,.content section,article,.bar').forEach(el=>observer.observe(el))
  measure()
})()
