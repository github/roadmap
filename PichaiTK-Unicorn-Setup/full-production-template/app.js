// ===== Utilities =====
const $ = (s)=>document.querySelector(s);
const app = document.getElementById('app');
const loading = document.getElementById('loading');
function showLoading(v){ loading.style.display = v ? 'block':'none'; }
function toast(msg){ alert(msg); }
function toggleSidebar(){ const s=document.getElementById('sidebar'); s.classList.toggle('open'); }

async function api(path, body){
  try{
    showLoading(true);
    const res = await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body||{})});
    if(!res.ok) throw new Error('API error');
    return await res.json();
  }catch(e){ toast('Error: '+e.message); return null; }
  finally{ showLoading(false); }
}

// ===== State =====
const state = {
  view:'dashboard',
  user:{plan:'free', tenant:'PichaiTK'},
  products:[
    {id:1,name:'AI Tool',price:100,stock:10,cat:'software'},
    {id:2,name:'Course',price:200,stock:5,cat:'digital'},
  ],
  coupons:[{code:'SALE10',type:'percent',value:10}],
  cart:[],
  orders:[],
  tasks:[],
  docs:[
    {id:1,title:'Azure Storage Basics',content:'Blob, Files, Security, RBAC, Encryption'},
    {id:2,title:'PDPA/PDPC',content:'Consent, purpose limitation, data minimization'},
  ],
  messages:[],
};

function go(v){ state.view=v; render(); }

// ===== Render Root =====
function render(){
  const q = (document.getElementById('globalSearch')?.value||'').toLowerCase();
  if(state.view==='dashboard') return app.innerHTML = dashboardUI();
  if(state.view==='ecom') return app.innerHTML = ecomUI(q);
  if(state.view==='pos') return app.innerHTML = posUI();
  if(state.view==='tasks') return app.innerHTML = tasksUI(q);
  if(state.view==='docs') return app.innerHTML = docsUI(q);
  if(state.view==='image') return app.innerHTML = imageUI();
  if(state.view==='video') return app.innerHTML = videoUI();
  if(state.view==='chat') return app.innerHTML = chatUI();
}

// ===== Dashboard =====
function dashboardUI(){
  const revenue = state.orders.reduce((s,o)=>s+o.total,0);
  const top = topProducts();
  return `
  <div class="grid">
    <div class="card"><h2>📊 Analytics</h2><p>Users: 1200</p><p>Revenue: ${revenue}฿</p><p>Top: ${top}</p></div>
    <div class="card"><h2>⚠️ Low Stock</h2>${state.products.filter(p=>p.stock<=5).map(p=>`<div>${p.name} (${p.stock})</div>`).join('')||'<div class=muted>None</div>'}</div>
  </div>`;
}

function topProducts(){
  const map={}; state.orders.forEach(o=>o.items.forEach(i=>{map[i.name]=(map[i.name]||0)+i.qty;}));
  const top = Object.entries(map).sort((a,b)=>b[1]-a[1])[0];
  return top? top[0]:'-';
}

// ===== E-commerce =====
function ecomUI(q){
  const list = state.products.filter(p=>p.name.toLowerCase().includes(q));
  return `
  <div class="grid">
    <div class="card"><h2>🛒 Products</h2>
      ${list.map(p=>`
        <div class=row>
          <div>${p.name} <span class=muted>(${p.cat})</span> — ${p.price}฿</div>
          <button class=btn onclick="addToCart(${p.id})">Add</button>
        </div>`).join('')}
    </div>
    <div class="card"><h2>Cart</h2>
      ${state.cart.map(i=>`<div>${i.name} x${i.qty}</div>`).join('')||'<div class=muted>Empty</div>'}
      <input id="coupon" placeholder="Coupon code" />
      <button class=btn onclick="checkout()">Checkout</button>
    </div>
  </div>`;
}

function addToCart(id){
  const p = state.products.find(x=>x.id===id);
  const ex = state.cart.find(x=>x.id===id);
  if(ex) ex.qty++; else state.cart.push({...p,qty:1});
  render();
}

function calcTotal(){
  let t = state.cart.reduce((s,i)=>s+i.price*i.qty,0);
  const code = document.getElementById('coupon')?.value;
  const c = state.coupons.find(x=>x.code===code);
  if(c){ if(c.type==='percent') t -= t*(c.value/100); }
  return Math.max(0, Math.round(t));
}

function checkout(){
  const total = calcTotal();
  state.orders.push({id:Date.now(),items:[...state.cart],total});
  state.cart=[]; toast('Paid '+total+'฿'); render();
}

// ===== POS =====
let pos = {items:[]};
function posUI(){
  return `
  <div class=grid>
    <div class=card><h2>🧾 POS</h2>
      ${state.products.map(p=>`<button class=btn onclick="posAdd(${p.id})">${p.name}</button>`).join('')}
      <div class=muted>Tap to add</div>
    </div>
    <div class=card><h2>Order</h2>
      ${pos.items.map(i=>`<div>${i.name} x${i.qty}</div>`).join('')||'<div class=muted>Empty</div>'}
      <div>Total: ${posTotal()}฿</div>
      <div class=row>
        <button class=btn onclick="pay('cash')">Cash</button>
        <button class=btn onclick="pay('qr')">QR</button>
        <button class=btn onclick="pay('card')">Card</button>
      </div>
      <button class=btn onclick="receiptPDF()">Receipt PDF</button>
    </div>
  </div>`;
}
function posAdd(id){ const p=state.products.find(x=>x.id===id); const ex=pos.items.find(x=>x.id===id); if(ex) ex.qty++; else pos.items.push({...p,qty:1}); render(); }
function posTotal(){ return pos.items.reduce((s,i)=>s+i.price*i.qty,0); }
function pay(type){ const total=posTotal(); state.orders.push({id:Date.now(),items:[...pos.items],total}); pos.items=[]; toast('Paid '+total+' via '+type); render(); }
function receiptPDF(){ const { jsPDF } = window.jspdf; const doc = new jsPDF(); doc.text('Receipt',10,10); pos.items.forEach((i,idx)=>doc.text(`${i.name} x${i.qty}`,10,20+idx*10)); doc.text('Total: '+posTotal(),10,60); doc.save('receipt.pdf'); }

// ===== Tasks =====
function tasksUI(q){
  return `
  <div class=card>
    <h2>📋 Tasks</h2>
    <div class=row>
      <input id=ts placeholder="Search" oninput="renderTasks()">
      <select id=fs onchange="renderTasks()"><option value="">All Status</option><option>Todo</option><option>In Progress</option><option>Review</option><option>Done</option></select>
      <select id=fp onchange="renderTasks()"><option value="">All Priority</option><option>Low</option><option>Medium</option><option>High</option></select>
      <select id=sort onchange="renderTasks()"><option value="">Sort</option><option value="due">Due</option><option value="priority">Priority</option><option value="created">Created</option></select>
    </div>
    <div class=row>
      <input id=title placeholder="Title">
      <input id=desc placeholder="Description">
      <input id=due type=date>
      <select id=priority><option>Low</option><option>Medium</option><option>High</option></select>
      <select id=status><option>Todo</option><option>In Progress</option><option>Review</option><option>Done</option></select>
      <select id=assign><option>Alice</option><option>Bob</option><option>Admin</option></select>
      <button class=btn onclick="addTask()">Add</button>
      <button class=btn onclick="aiTasks()">AI</button>
    </div>
    <div id=taskList></div>
  </div>`;
}
function addTask(){ state.tasks.push({id:Date.now(),title:title.value,desc:desc.value,due:due.value,priority:priority.value,status:status.value,assigned:assign.value,created:new Date().toISOString()}); renderTasks(); }
async function aiTasks(){ if(state.user.plan==='free') return toast('Upgrade Pro'); const r= await api('/api/task-generate',{input:'project'}); (r?.tasks||[]).forEach(t=>state.tasks.push({...t,id:Date.now()+Math.random(),created:new Date().toISOString()})); renderTasks(); }
function renderTasks(){
  const q = (document.getElementById('ts')?.value||'').toLowerCase();
  const fs = document.getElementById('fs')?.value||'';
  const fp = document.getElementById('fp')?.value||'';
  const s = document.getElementById('sort')?.value||'';
  let list = state.tasks.filter(t=> (t.title+t.desc).toLowerCase().includes(q) && (!fs||t.status===fs) && (!fp||t.priority===fp));
  if(s==='due') list.sort((a,b)=>new Date(a.due)-new Date(b.due));
  if(s==='priority') list.sort((a,b)=>a.priority.localeCompare(b.priority));
  if(s==='created') list.sort((a,b)=>new Date(b.created)-new Date(a.created));
  const today = new Date().toISOString().split('T')[0];
  const el = document.getElementById('taskList'); if(!el) return;
  el.innerHTML = list.map(t=>`<div class="card ${(t.due && t.due<=today)?'danger':''}">
    <b>${t.title}</b> <span class=pill>${t.priority}</span>
    <div>${t.desc}</div>
    <div class=muted>${t.status} | Due: ${t.due||'-'} | 👤 ${t.assigned}</div>
  </div>`).join('');
}

// ===== Docs Search =====
function docsUI(q){
  const list = state.docs.filter(d=> (d.title+d.content).toLowerCase().includes(q));
  return `<div class=card><h2>📚 Docs</h2>${list.map(d=>`<div><b>${d.title}</b><div class=muted>${d.content}</div></div>`).join('')||'<div class=muted>No results</div>'}</div>`;
}

// ===== Image Gen =====
function imageUI(){
  return `<div class=card><h2>🖼️ Image (Gemini)</h2>
    <input id=ip placeholder="Prompt">
    <select id=iar><option>1:1</option><option>16:9</option><option>9:16</option></select>
    <button class=btn onclick="genImage()">Generate</button>
    <img id=imgOut />
  </div>`;
}
async function genImage(){ const r= await api('/api/image',{prompt:ip.value,ar:iar.value}); if(r?.url) document.getElementById('imgOut').src=r.url; }

// ===== Video Gen =====
function videoUI(){
  return `<div class=card><h2>🎬 Video (Veo)</h2>
    <input id=vp placeholder="Prompt">
    <select id=var><option>16:9</option><option>9:16</option></select>
    <select id=vres><option>720p</option><option>1080p</option></select>
    <button class=btn onclick="genVideo()">Generate</button>
    <video id=vidOut controls></video>
  </div>`;
}
async function genVideo(){ const r= await api('/api/video',{prompt:vp.value,ar:var.value,res:vres.value}); if(r?.url) document.getElementById('vidOut').src=r.url; }

// ===== Chat (Markdown + Search Grounding) =====
function chatUI(){
  return `<div class=card><h2>💬 AI Chat</h2>
    <label><input type=checkbox id=thinking> Thinking Mode</label>
    <textarea id=msg placeholder="Ask..."></textarea>
    <button class=btn onclick="sendMsg()">Send</button>
    <div id=chat></div>
  </div>`;
}
async function sendMsg(){
  const text = document.getElementById('msg').value;
  const thinking = document.getElementById('thinking').checked;
  appendChat('You', text);
  const r = await api('/api/chat',{text,thinking});
  appendChat('AI', r?.answer||'error', r?.sources||[]);
}
function md(s){ return s.replace(/\n/g,'<br>').replace(/\*\*(.*?)\*\*/g,'<b>$1</b>'); }
function appendChat(role, text, sources=[]){
  const box = document.getElementById('chat');
  box.innerHTML += `<div class=card><b>${role}</b><div>${md(text)}</div>${sources.map(s=>`<div class=source>• ${s}</div>`).join('')}</div>`;
}

// init
render();