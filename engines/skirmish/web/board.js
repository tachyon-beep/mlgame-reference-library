const REF = "#7edbd5", OPP = "#ff9b75";
const same = (a, b) => String(a) === String(b);
export const arenaLabel = id => id === "demo" ? "Fixed demo arena" : "Arena "+id;

// Draw joints relative to the rails. Reversing travel reverses the alternating
// hand and foot contacts while the climber keeps facing up the ladder.
function ladderPose(lower,higher,phase){
  const dx=higher.x-lower.x,dy=higher.y-lower.y,length=Math.hypot(dx,dy);
  if(!length)return null;
  const ux=dx/length,uy=dy/length,side=dx<0?1:-1;
  const rung=(along,across)=>({x:ux*along-uy*side*across,y:uy*along+ux*side*across});
  const stride=Math.sin(phase*2*Math.PI);
  const hip=rung(6,6),shoulder=rung(16,7);
  const limbs=[[hip,shoulder]];
  for(const hand of [-1,1]){
    const reach=hand*stride,rail=hand*3;
    const elbow=rung(19+4*reach,8+hand),knee=rung(6-2*reach,rail-2);
    limbs.push([shoulder,elbow],[elbow,rung(25+7*reach,rail)],
      [hip,knee],[knee,rung(1-4*reach,rail)]);
  }
  return {limbs,head:rung(21,8)};
}

// Only the supplied graph defines traversable routes. Projection is for spectators.
export class Board {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext("2d");
    this.reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
    this.observer = new ResizeObserver(() => this.draw(performance.now()));
    this.observer.observe(canvas);
  }
  set(state, event = null, animate = true, referenceSide = 0, trail = null, teamNames = ["West team","East team"]) {
    this.state = state;
    this.possibleAction = null;
    this.event = event;
    this.referenceSide = referenceSide;
    this.trail = trail;
    this.start = performance.now();
    this.duration = animate && !this.reducedMotion.matches ? 460 : 0;
    const positions=[[],[]];
    for(const f of state.fighters.filter(f=>f.alive)){
      const node = state.nodes.find(n => same(n.id, f.node));
      const posture=f.seriously_injured?", seriously injured":f.pinned?", pinned":"";
      positions[f.team].push((f.name??f.id)+posture+(f.out_of_ammo?", empty rifle":"")+" at "+(node?.label??f.node));
    }
    const rosters=positions.map((members,i)=>teamNames[i]+" has "+(members.join(" and ")||"no fighters on the board"));
    const deployment=referenceSide===1?"Reference deploys east. ":"Reference deploys west. ";
    this.boardLabel=arenaLabel(state.arena)+". "+deployment+rosters.join(". ")+(event?". "+event.text:"");
    this.canvas.setAttribute("aria-label",this.boardLabel);
    if(trail)this.canvas.setAttribute("aria-describedby","trail-summary");
    else this.canvas.removeAttribute("aria-describedby");
    cancelAnimationFrame(this.frame);
    this.draw(this.start);
  }
  locateAction(action=null,odds=""){
    this.possibleAction=null;
    let description=this.boardLabel;
    if(action){
      const fighter=this.state.fighters.find(f=>same(f.id,action.fighter));
      const shot=action.kind==="shoot"||action.kind==="blind_fire";
      const target=shot?this.state.fighters.find(f=>same(f.id,action.target)):
        this.state.nodes.find(n=>same(n.id,action.target));
      const source=this.state.nodes.find(n=>same(n.id,fighter?.node));
      if(source&&target){
        const kind=action.kind==="blind_fire"?"blind fire":shot?"shot":action.kind;
        const detail=shot?fighter.name+" → "+target.name:target.label;
        let level="";
        if((kind==="move"||kind==="crawl")&&Number.isFinite(source.z)&&Number.isFinite(target.z)){
          if(target.z>source.z)level="ascends";
          else if(target.z<source.z)level="descends";
          else level=source.z===0?"stays on the ground":source.z>0?"stays elevated":"stays level";
        }
        const label="Possible "+kind+" · "+detail+(level?" · "+level:"")+(odds?" · "+odds:"");
        this.possibleAction={from:fighter.node,to:shot?target.node:target.id,label,shot,
          actorProne:fighter.pinned||fighter.seriously_injured,targetProne:target.pinned||target.seriously_injured};
        description+=shot?" Possible "+kind+" by "+fighter.name+" at "+target.name+"."+(odds?" "+odds+".":""):
          " Possible "+kind+" for "+fighter.name+" to "+target.label+(level?" ("+level+")":"")+".";
      }
    }
    this.canvas.setAttribute("aria-label",description);
    this.draw(performance.now());
  }
  draw(now) {
    if (!this.state) return;
    const {canvas, ctx: c, state: s, event: ev} = this;
    const TEAM=this.referenceSide===1?[OPP,REF]:[REF,OPP];
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h || !s.nodes.length) return;
    const presenting=document.body.classList.contains("presenting");
    const labelSize=presenting&&w>=800?16:w>=450?12:11;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas.width !== Math.round(w*dpr) || canvas.height !== Math.round(h*dpr)) {
      canvas.width = Math.round(w*dpr); canvas.height = Math.round(h*dpr);
    }
    c.setTransform(dpr,0,0,dpr,0,0);
    c.clearRect(0,0,w,h);
    const glow = c.createRadialGradient(w*.48,h*.45,0,w*.48,h*.45,w*.71);
    glow.addColorStop(0,"#343f35"); glow.addColorStop(.65,"#222b25"); glow.addColorStop(1,"#181f1d");
    c.fillStyle = glow; c.fillRect(0,0,w,h);
    c.fillStyle="#ffffff0a";
    for (let x=7;x<w;x+=17) for (let y=7;y<h;y+=17) c.fillRect(x,y,1,1);

    const nodes = new Map(s.nodes.map(n => [String(n.id), n]));
    const xs=s.nodes.map(n=>n.x), ys=s.nodes.map(n=>n.y);
    const x0=Math.min(...xs)-.55,x1=Math.max(...xs)+.55,y0=Math.min(...ys)-.55,y1=Math.max(...ys)+.55;
    const raw=(x,y,z=0)=>({x:x-y*.89,y:x*.29+y*.44-z*1.26});
    const floorPoints=[[x0,y0],[x1,y0],[x1,y1],[x0,y1]];
    const points=[...floorPoints.map(([x,y])=>raw(x,y)),...s.nodes.map(n=>raw(n.x,n.y,n.z))];
    const minX=Math.min(...points.map(p=>p.x)),maxX=Math.max(...points.map(p=>p.x));
    const minY=Math.min(...points.map(p=>p.y)),maxY=Math.max(...points.map(p=>p.y));
    const padX=Math.max(15,w*.039),padY=Math.max(32,h*.10);
    const scale=Math.min((w-padX*2)/(maxX-minX),(h-padY*2-18)/(maxY-minY));
    const ox=(w-(maxX-minX)*scale)/2-minX*scale, oy=(h-(maxY-minY)*scale)/2-minY*scale+4;
    const project=(x,y,z=0)=>{ const p=raw(x,y,z); return {x:ox+p.x*scale,y:oy+p.y*scale}; };
    const at=n=>project(n.x,n.y,n.z);
    const path=(pts,fill,stroke=null,lw=1)=>{
      c.beginPath();pts.forEach((p,i)=>i?c.lineTo(p.x,p.y):c.moveTo(p.x,p.y));c.closePath();
      if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=lw;c.stroke()}
    };
    const line=(a,b,color,width=1,dash=[])=>{
      c.beginPath();c.moveTo(a.x,a.y);c.lineTo(b.x,b.y);c.lineWidth=width;c.strokeStyle=color;c.setLineDash(dash);c.stroke();c.setLineDash([]);
    };
    const oval=(p,rx,ry,color)=>{
      c.beginPath();c.ellipse(p.x,p.y,Math.max(.1,rx),Math.max(.1,ry),0,0,Math.PI*2);c.fillStyle=color;c.fill();
    };
    const floor=floorPoints.map(([x,y])=>project(x,y));
    const drop=scale*.20; const lowered=p=>({x:p.x,y:p.y+drop});
    path(floor.map(p=>({x:p.x+3,y:p.y+drop+6})),"#111714aa");
    path([floor[1],floor[2],lowered(floor[2]),lowered(floor[1])],"#354039","#576053");
    path([floor[2],floor[3],lowered(floor[3]),lowered(floor[2])],"#263029","#4a554a");
    path(floor,"#354039","#677162",1.2);
    for(let x=Math.ceil(x0);x<=x1;x++) line(project(x,y0),project(x,y1),"#232d27",.8);
    for(let y=Math.ceil(y0);y<=y1;y++) line(project(x0,y),project(x1,y),"#263029",.8);
    // Paint the loading-bay edge. These marks follow the floor, away from movement routes.
    for(let x=x0+.2;x<x1-.4;x+=.45){
      path([project(x,y1-.04),project(x+.17,y1-.04),project(x+.29,y1-.16),project(x+.12,y1-.16)],"#9f9c67");
    }
    const slab=(x,y,z,rx,ry,depth,top,side)=>{
      const p=[project(x-rx,y-ry,z),project(x+rx,y-ry,z),project(x+rx,y+ry,z),project(x-rx,y+ry,z)];
      const q=i=>({x:p[i].x,y:p[i].y+depth});
      path([p[1],p[2],q(2),q(1)],side,"#263027",.8);
      path([p[2],p[3],q(3),q(2)],side,"#263027",.8);
      path(p,top,"#939c86",.85);
    };
    const pos=(p,t,q)=>({x:p.x+(q.x-p.x)*t,y:p.y+(q.y-p.y)*t});
    // Draw each layer back to front. Raised surfaces get supports drawn at ground level.
    const ordered=[...s.nodes].sort((a,b)=>raw(a.x,a.y).y-raw(b.x,b.y).y);
    for(const n of ordered.filter(n=>n.z>0)){
      const a=at(n),b=project(n.x,n.y);
      line(a,b,"#18221d",Math.max(3,scale*.14));line({x:a.x-1,y:a.y},{x:b.x-1,y:b.y},"#697463",1);
    }
    let activeEdge;
    const joins=(edge,move)=>(same(move.from,edge.a)&&same(move.to,edge.b))||
      (same(move.from,edge.b)&&same(move.to,edge.a));
    const drawEdge=(e)=>{
      const a=nodes.get(String(e.a)),b=nodes.get(String(e.b)); if(!a||!b)return;
      const p=at(a),q=at(b),d=Math.hypot(q.x-p.x,q.y-p.y);
      if(!d)return;
      const perp={x:-(q.y-p.y)/d,y:(q.x-p.x)/d};
      const beside=(k,offset)=>{const t=pos(p,k,q);return{x:t.x+perp.x*offset,y:t.y+perp.y*offset}};
      const active=(ev?.kind==="move"||ev?.kind==="crawl")&&joins(e,ev);
      if(active)activeEdge=e;
      const walk=e.kind!=="stairs"&&e.kind!=="ladder", half=Math.min(8,Math.max(2.5,(walk?.105:.16)*scale));
      const color=active?TEAM[ev.team]||REF:e.kind==="ladder"?"#dbcd79":e.kind==="stairs"?"#a3b19d":"#6e7c69";
      if(walk){
        line(p,q,"#242e27",half*2+3);line(p,q,active?color:(a.z>0&&b.z>0?"#81907d":"#657260"),half*2);
        line(p,q,"#a7b39d",.8,[2,6]);
      } else {
        path([beside(0,-half),beside(1,-half),beside(1,half),beside(0,half)],e.kind==="stairs"?"#66715e":"#313a2d");
        for(const side of [-1,1])line(beside(0,half*side),beside(1,half*side),color,e.kind==="ladder"?2.3:1.3);
        const ticks=Math.max(3,Math.round(d/(e.kind==="stairs"?5:8)));
        for(let i=1;i<ticks;i++)line(beside(i/ticks,-half),beside(i/ticks,half),color,1.3);
      }
    };
    const surface=n=>{
      const p=at(n);
      slab(n.x,n.y,n.z,.34,.31,n.z>0?scale*.10:scale*.045,n.z>0?"#8c9682":"#6b7867",n.z>0?"#4e5a4a":"#475244");
      if(n.cover){ // A small steel barricade sits beside its node, leaving the figure visible.
        slab(n.x-.18,n.y+.19,n.z+.16,.19,.062,scale*.18,"#b3baa1","#646f5b");
      }
      if(n.z>0){c.fillStyle="#daec96";c.fillRect(p.x-1,p.y-1,2,2)}
    };
    for(const raised of [false,true]){
      if(raised){
        // Low round obstructions match the engine's horizontal radius and sight threshold.
        for(const tank of s.pillars||[]){
          const ring=z=>Array.from({length:24},(_,i)=>{
            const a=i*Math.PI/12;
            return project(tank.x+tank.radius*Math.cos(a),tank.y+tank.radius*Math.sin(a),z);
          });
          const base=ring(0),top=ring(.48);
          for(let i=0;i<base.length;i++){
            const j=(i+1)%base.length;
            if((base[i].y+base[j].y)/2<project(tank.x,tank.y).y)continue;
            const light=Math.round(75+19*Math.sin(i*Math.PI/12));
            path([top[i],top[j],base[j],base[i]],"rgb("+light+","+(light+8)+","+(light-3)+")");
            if(i%3===0)line(top[i],base[i],"#4c5749",1);
          }
          path(top,"#8c9884","#b1b9a5",1);
          const vent=project(tank.x,tank.y,.49);
          oval(vent,scale*.22,scale*.079,"#5c695c");
          for(let i=-1;i<=1;i++)line({x:vent.x-scale*.12,y:vent.y+i*2},{x:vent.x+scale*.12,y:vent.y+i*2},"#333f34",1);
        }
      }
      for(const e of s.edges){
        const a=nodes.get(String(e.a)),b=nodes.get(String(e.b));
        if(a&&b&&Boolean(a.z||b.z)===raised)drawEdge(e);
      }
      for(const n of ordered) if(Boolean(n.z)===raised)surface(n);
    }

    if(this.trail?.latest){
      const {fighter,segments,latest}=this.trail;
      const ink=TEAM[fighter.team];
      const drawTrailEdge=(move,last)=>{
        const p=at(nodes.get(String(move.from))),q=at(nodes.get(String(move.to)));
        line(p,q,"#101a17",last?6:4.5);
        line(p,q,ink,last?3.5:2,last?[]:[3,3]);
        if(last){
          const dx=q.x-p.x,dy=q.y-p.y,length=Math.hypot(dx,dy);
          if(!length)return;
          const tip=pos(p,.68,q),size=Math.min(7,length*.28);
          const base={x:tip.x-size*dx/length,y:tip.y-size*dy/length};
          const px=-dy/length*size*.62,py=dx/length*size*.62;
          path([tip,{x:base.x+px,y:base.y+py},{x:base.x-px,y:base.y-py}],ink,"#101a17",1);
        }
      };
      for(const move of segments.values())if(move!==latest)drawTrailEdge(move,false);
      drawTrailEdge(latest,true);
    }

    // Give each distinct vertical route one label, even if its flight spans multiple edges.
    const unit=Math.min(1.2,Math.max(.82,scale/43));
    const tagSize=Math.max(12,labelSize);
    const liveFighters=s.fighters.filter(f=>f.alive);
    const occupied=liveFighters.map(f=>{
      const p=at(nodes.get(String(f.node)));
      return {left:p.x-18,right:p.x+18,top:p.y-33*unit-tagSize-2,bottom:p.y+5};
    });
    for(const kind of ["stairs","ladder"]){
      const routes=s.edges.filter(edge=>edge.kind===kind);
      const edgeFor=move=>move&&routes.find(edge=>joins(edge,move));
      let e=edgeFor(this.trail?.latest);
      if(!e&&this.trail){
        for(const move of this.trail.segments.values()){
          e=edgeFor(move);if(e)break;
        }
      }
      e??=activeEdge?.kind===kind?activeEdge:routes[0];
      if(!e)continue;
      const a=nodes.get(String(e.a)),b=nodes.get(String(e.b)); if(!a||!b)continue;
      const mid=pos(at(a),.5,at(b)),dir=mid.x>w*.5?1:-1;
      c.font=labelSize+"px monospace";
      const str=kind.toUpperCase(),tw=c.measureText(str).width+10;
      const labelHeight=labelSize+5;
      const baseY=Math.max(46,Math.min(at(a).y,at(b).y)-42-labelHeight);
      // Keep route signs off fighter IDs and previously placed signs.
      const candidates=[0,-1,1,-2,2].flatMap(row=>[dir,-dir].map(side=>({
        side,x:Math.max(6,Math.min(w-tw-6,mid.x+(side>0?9:-tw-9))),
        y:Math.max(46,Math.min(h-labelHeight-6,baseY+row*(labelHeight+4)))
      })));
      const {x,y,side}=candidates.find(p=>!occupied.some(b=>
        p.x<b.right&&b.left<p.x+tw&&p.y<b.bottom&&b.top<p.y+labelHeight))||candidates[0];
      occupied.push({left:x-3,right:x+tw+3,top:y-2,bottom:y+labelHeight+2});
      const ink=kind==="ladder"?"#e4d78e":"#d1dac3";
      line(mid,{x:side>0?x:x+tw,y:y+labelHeight/2},ink,.8);
      c.fillStyle="#273025";c.fillRect(x,y,tw,labelHeight);c.strokeStyle="#75806b";c.lineWidth=.7;c.strokeRect(x,y,tw,labelHeight);
      c.fillStyle=ink;c.textAlign="left";c.fillText(str,x+5,y+labelSize+1);
    }
    const progress=this.duration?Math.min(1,(now-this.start)/this.duration):1;
    const eased=1-(1-progress)**2;
    let climbing;
    if(progress<1&&activeEdge?.kind==="ladder"&&ev.kind==="move"){
      const from=nodes.get(String(ev.from)),to=nodes.get(String(ev.to));
      if(from.z!==to.z){
        const up=to.z>from.z;
        climbing=ladderPose(at(up?from:to),at(up?to:from),up?eased:1-eased);
      }
    }
    const actors=[];
    for(const [i,f] of s.fighters.entries()){
      const actor=ev&&same(ev.fighter,f.id),removed=ev?.removed!=null&&same(f.id,ev.removed);
      if(!f.alive&&!(removed&&progress<.9))continue;
      const n=nodes.get(String(f.node));if(!n)continue;
      let p=at(n);
      if(actor&&(ev.kind==="move"||ev.kind==="crawl")&&progress<1){
        const src=nodes.get(String(ev.from));if(src)p=pos(at(src),eased,p);
      }
      actors.push({f,i,p,actor,removed});
    }
    // Resolve label offsets in roster order at destination stations so animations
    // do not reorder the layout. Uncrowded IDs stay directly above their figure.
    const obstacles=occupied.slice(liveFighters.length);
    if(w<600){
      for(const f of liveFighters){
        const p=at(nodes.get(String(f.node))), prone=f.pinned||f.seriously_injured;
        obstacles.push({fighter:f.id,left:p.x-(prone?18:10)*unit,right:p.x+(prone?18:10)*unit,
          top:p.y-(prone?11:30)*unit,bottom:p.y+3*unit});
      }
    }
    for(const item of actors){
      const {f,i}=item, aimed=s.active===f.id&&s.aimed;
      const name=f.name??((f.team===0?"A":"B")+(s.fighters.slice(0,i+1).filter(g=>g.team===f.team).length));
      item.tag=name+(f.seriously_injured?" ✚":f.pinned?" ↓":aimed?" ◎":"");
      item.ty=f.pinned||f.seriously_injured?-11:-33;
      item.tagX=0;
      if(w>=600||!f.alive)continue;
      const dest=at(nodes.get(String(f.node)));
      c.font="bold "+tagSize+"px monospace";
      const half=c.measureText(item.tag).width/2+2, side=half+12*unit;
      const baseline=dest.y+item.ty*unit,top=baseline-tagSize,bottom=baseline+2;
      for(const offset of [0,side,-side]){
        const left=dest.x+offset-half,right=dest.x+offset+half;
        if(left<2||right>w-2||obstacles.some(b=>b.fighter!==f.id&&left<b.right&&right>b.left&&top<b.bottom&&bottom>b.top))continue;
        item.tagX=offset/unit;
        break;
      }
      const x=dest.x+item.tagX*unit;
      obstacles.push({left:x-half,right:x+half,top,bottom});
    }
    actors.sort((l,r)=>l.p.y-r.p.y);
    for(const {f,p,actor,removed,tag,ty,tagX} of actors){
      c.save();c.translate(p.x,p.y);c.scale(unit,unit);
      if(removed)c.globalAlpha=1-progress;
      const ink=TEAM[f.team]||REF,sign=f.team===0?1:-1;
      oval({x:0,y:0},10,3.6,"#17221cb8");
      if(this.trail&&same(this.trail.fighter.id,f.id)){
        c.beginPath();c.ellipse(0,0,16,6.2,0,0,Math.PI*2);
        c.strokeStyle="#17221c";c.lineWidth=4;c.stroke();
        c.strokeStyle=ink;c.lineWidth=1.8;c.stroke();
      }
      if(actor){c.beginPath();c.ellipse(0,0,13,4.8,0,0,Math.PI*2);c.strokeStyle=ink;c.lineWidth=1.9;c.stroke()}
      c.save();
      // Turn the articulated figure onto its side. Keep its ID and status upright.
      const prone=f.pinned||f.seriously_injured;
      if(prone){c.scale(sign,1);c.translate(-12,-3);c.rotate(1.43)}
      const joint=(x,y)=>({x:x*sign,y});
      c.lineCap="round";
      const climb=actor&&!prone?climbing:null;
      const limbs=climb?.limbs??[[joint(-1,-12),joint(-5,-1)],[joint(-1,-12),joint(5,-1)],
        [joint(0,-21),joint(-1,-12)],[joint(-1,-19),joint(5,-14)],[joint(5,-14),joint(9,-17)]];
      for(const [a,b] of limbs){
        line(a,b,"#15211d",5.4);line(a,b,ink,3.1);
      }
      const head=climb?.head??joint(1,-25);
      oval(head,3.9,4.2,"#1a2420");oval(head,3.05,3.4,ink);
      c.restore();
      c.lineCap="butt";
      c.font="bold "+(tagSize/unit)+"px monospace";c.textAlign="center";
      if(tagX){
        const half=c.measureText(tag).width/2+2/unit;
        const end={x:tagX-Math.sign(tagX)*half,y:ty-2};
        const start={x:Math.sign(tagX)*4,y:prone?-5:-25};
        line(start,end,"#19231e",3);line(start,end,ink,1);
      }
      c.lineWidth=3;c.strokeStyle="#1b251f";c.strokeText(tag,tagX,ty);
      c.fillStyle=f.seriously_injured?"#ffaaa0":f.pinned?"#f7d37d":ink;c.fillText(tag,tagX,ty);
      c.restore();
    }
    if(ev?.kind==="shoot"||ev?.kind==="blind_fire"){
      const a=s.fighters.find(f=>same(f.id,ev.fighter)),b=s.fighters.find(f=>same(f.id,ev.target));
      const src=nodes.get(String(ev.from??a?.node)),dest=nodes.get(String(ev.to??b?.node));
      if(src&&dest){
        const p=at(src),q=at(dest),ink=TEAM[ev.team]||REF;p.y-=(ev.kind==="blind_fire"?5:17)*unit;q.y-=(b?.pinned||b?.seriously_injured?5:15)*unit;
        c.save();c.globalAlpha=progress<1?.95:.53;line(p,q,ink,1.6,[6,4]);c.restore();
      }
    }
    if(this.possibleAction){
      const {from,to,label,shot,actorProne,targetProne}=this.possibleAction;
      const p=at(nodes.get(String(from))),q=at(nodes.get(String(to))),ink="#fff2a9",radius=8*unit;
      if(shot){p.y-=(actorProne?5:17)*unit;q.y-=(targetProne?5:15)*unit}
      line(p,q,"#202019",4);line(p,q,ink,2.5,[5,4]);
      if(shot){
        c.beginPath();c.arc(q.x,q.y,radius,0,Math.PI*2);c.strokeStyle=ink;c.lineWidth=2;c.stroke();
      }else{
        path([{x:q.x,y:q.y-radius},{x:q.x+radius,y:q.y},{x:q.x,y:q.y+radius},{x:q.x-radius,y:q.y}],"#3d402c",ink,2);
      }
      c.font="bold "+labelSize+"px monospace";c.textAlign="left";
      const width=Math.min(w-8,c.measureText(label).width+12),height=labelSize+10;
      const x=Math.max(4,Math.min(w-width-4,q.x-width/2));
      const clampY=y=>Math.min(Math.max(y,48),h-height-36);
      const slots=[q.y+radius+7,q.y-radius-height-7,q.y+radius+height+11,q.y-radius-2*height-11].map(clampY);
      const y=slots.find(y=>!occupied.some(b=>x<b.right&&x+width>b.left&&y<b.bottom&&y+height>b.top))??slots[0];
      line(q,{x:Math.max(x,Math.min(x+width,q.x)),y:y>q.y?y:y+height},ink,1);
      c.fillStyle="#303426";c.fillRect(x,y,width,height);c.strokeStyle=ink;c.lineWidth=1;c.strokeRect(x,y,width,height);
      c.fillStyle=ink;c.fillText(label,x+6,y+labelSize+4,width-12);
    }
    if(progress<1){cancelAnimationFrame(this.frame);this.frame=requestAnimationFrame(t=>this.draw(t))}
  }
}

export const injuryFace=roll=>roll<=2?"Flesh wound":roll<=5?"Serious injury":"Out of action";

export function actionLabel(action,targetName,route,roll){
  switch(action.kind){
    case "move":
    case "crawl":{
      const path=route==="walk"?"flat route":route;
      return (action.kind==="crawl"?"Crawl":"Move")+" to "+targetName+(path?" ("+path+")":"");
    }
    case "shoot":return "Shoot "+targetName;
    case "blind_fire":return "Blind fire at "+targetName;
    case "stand_up":return "Stand up";
    case "hold":return "Hold position";
    case "aim":return "Aim";
    case "reload":return "Reload rifle";
    case "recover":return action.target==null?"Recover alone":"Get assistance from "+targetName;
    case "choose_injury":return "Keep die "+(action.target+1)+" · "+roll+" ("+injuryFace(roll)+")";
    default:return action.kind;
  }
}

export function showReferenceCheckpoint(element, checkpoint){
  element.hidden=!checkpoint;
  if(!checkpoint)return;
  element.textContent="Reference model · "+checkpoint.file+" · "+checkpoint.key+
    " · model "+checkpoint.model_sha256.slice(0,12);
  element.title="File SHA-256: "+checkpoint.file_sha256+" · Model SHA-256: "+checkpoint.model_sha256;
}

export function opponentMenuOrder(catalog){
  if(catalog.study?.kind !== "training_stages") return catalog.opponents;
  // Keep custom opponents without a measured training age in their supplied order.
  return [...catalog.opponents].sort((a,b) =>
    (a.training_games ?? Number.MAX_SAFE_INTEGER) - (b.training_games ?? Number.MAX_SAFE_INTEGER));
}
