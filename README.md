AI Drop-out Prediction & Counseling System

Node.js backend (Express) + Supabase, serving a static frontend from `public/index.html`.

Setup

1. Install Node.js LTS.
2. Install dependencies:
   ```bash
   npm install
   ```
3. Create `.env` in the project root with:
   ```bash
   PORT=3000
   SUPABASE_URL=your_supabase_project_url
   SUPABASE_ANON_KEY=your_supabase_anon_key
   ```

Run

- Development:
  ```bash
  npm run dev
  ```
- Production:
  ```bash
  npm start
  ```

Visit `http://localhost:3000`.

API

- `GET /api/health` → `{ status: 'ok', supabaseConfigured: boolean }`
- `POST /api/login` → Body `{ email, password }`, returns Supabase user/session when configured.
- `GET /api/students` → Reads from Supabase `students` table or returns a demo fallback.

Supabase

Create table `students`:
```sql
create table if not exists students (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  class text not null,
  attendancePct int not null,
  testAvgPct int not null,
  feeStatus text not null,
  risk text not null
);
```
Grant RLS or enable anon read appropriately for your use-case.

Notes
- If Supabase is not configured, app runs in demo mode for UI exploration.
- Update `public/index.html` to extend UI as needed.

