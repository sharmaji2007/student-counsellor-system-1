const express = require('express');
const cors = require('cors');
const path = require('path');
require('dotenv').config();
const { createClient } = require('@supabase/supabase-js');

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Supabase client
const SUPABASE_URL = process.env.SUPABASE_URL || '';
const SUPABASE_ANON_KEY = process.env.SUPABASE_ANON_KEY || '';
const supabase = (SUPABASE_URL && SUPABASE_ANON_KEY)
  ? createClient(SUPABASE_URL, SUPABASE_ANON_KEY)
  : null;

// Serve static frontend
const publicDir = path.join(__dirname, 'public');
app.use(express.static(publicDir));

// Health endpoint
app.get('/api/health', async (_req, res) => {
  const health = { status: 'ok', supabaseConfigured: Boolean(supabase) };
  res.json(health);
});

// Login endpoint (email/password via Supabase Auth)
app.post('/api/login', async (req, res) => {
  try {
    const { email, password } = req.body;
    if (!email || !password) {
      return res.status(400).json({ error: 'Email and password are required' });
    }
    if (!supabase) {
      return res.status(500).json({ error: 'Supabase is not configured' });
    }
    const { data, error } = await supabase.auth.signInWithPassword({ email, password });
    if (error) {
      return res.status(401).json({ error: error.message });
    }
    return res.json({ user: data.user, session: data.session });
  } catch (err) {
    return res.status(500).json({ error: 'Unexpected error' });
  }
});

// Example students endpoint (reads from Supabase table `students`)
app.get('/api/students', async (_req, res) => {
  try {
    if (!supabase) {
      return res.json({
        source: 'fallback',
        students: [
          { name: 'Rahul Sharma', class: '10A', attendancePct: 45, testAvgPct: 32, feeStatus: 'Overdue', risk: 'High' },
          { name: 'Priya Patel', class: '10B', attendancePct: 68, testAvgPct: 72, feeStatus: 'Pending', risk: 'Moderate' },
          { name: 'Aman Singh', class: '11A', attendancePct: 89, testAvgPct: 85, feeStatus: 'Paid', risk: 'Low' },
        ],
      });
    }
    const { data, error } = await supabase
      .from('students')
      .select('name,class,attendancePct,testAvgPct,feeStatus,risk')
      .limit(100);
    if (error) {
      return res.status(500).json({ error: error.message });
    }
    return res.json({ source: 'supabase', students: data });
  } catch (_err) {
    return res.status(500).json({ error: 'Unexpected error' });
  }
});

// Fallback to index.html for root
app.get('/', (_req, res) => {
  res.sendFile(path.join(publicDir, 'index.html'));
});

app.listen(PORT, () => {
  console.log(`Server listening on http://localhost:${PORT}`);
});


