// Simple Express backend (Node 18+)
import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';

dotenv.config();
const app = express();
app.use(cors());
app.use(express.json());

// ===== Mock or integrate with real APIs (Gemini / Veo) =====

app.post('/api/chat', async (req,res)=>{
  const { text, thinking } = req.body;
  // TODO: integrate Gemini with search grounding
  res.json({ answer: (thinking?'[Deep] ':'') + 'Answer: '+text, sources:['https://example.com'] });
});

app.post('/api/image', async (req,res)=>{
  const { prompt } = req.body;
  // TODO: call Gemini Image API
  res.json({ url: 'https://via.placeholder.com/640x360?text='+encodeURIComponent(prompt||'image') });
});

app.post('/api/video', async (req,res)=>{
  const { prompt } = req.body;
  // TODO: call Veo API
  res.json({ url: 'https://www.w3schools.com/html/mov_bbb.mp4' });
});

app.post('/api/task-generate', async (req,res)=>{
  res.json({ tasks:[
    {title:'Design UI',desc:'Create layout',priority:'High',status:'Todo',due:new Date().toISOString().slice(0,10),assigned:'Admin'},
    {title:'Build API',desc:'Endpoints',priority:'High',status:'Todo',due:new Date().toISOString().slice(0,10),assigned:'Bob'}
  ]});
});

// AI moderation & forecasting (mock)
app.post('/api/reviews/moderate', async (req,res)=>{
  const { text } = req.body;
  const flagged = /spam|scam/i.test(text||'');
  res.json({ flagged });
});

app.post('/api/sales/forecast', async (req,res)=>{
  res.json({ next30days: 120000 });
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, ()=>console.log('API running on', PORT));
