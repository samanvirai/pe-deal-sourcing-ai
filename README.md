## PE Deal Sourcing AI – MVP

Internal tool for a private equity firm to help automate banker outreach for deal sourcing. It surfaces recommended bankers to contact, shows recent context (deals, news, past interactions), and generates draft outreach emails that users can edit and send.

### Monorepo structure

- `backend/` – FastAPI + GraphQL + SQLAlchemy + Postgres
- `frontend/` – React + TypeScript + Vite + Apollo Client

### Backend quickstart

1. Create and export a Postgres database URL:

   ```bash
   export DATABASE_URL="postgresql+psycopg2://user:password@localhost:5432/pe_deal_sourcing"
   ```

2. Create a virtualenv and install dependencies:

   ```bash
   cd backend
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Run the API (development):

   ```bash
   uvicorn app.main:app --reload
   ```

4. Visit the GraphQL IDE at:

   - `http://localhost:8000/graphql`

### Frontend quickstart

1. Install dependencies:

   ```bash
   cd frontend
   npm install
   ```

2. Start the dev server:

   ```bash
   npm run dev
   ```

3. Open the app (by default):

   - `http://localhost:5173`

### Notes

- The backend exposes a GraphQL API that returns recommended bankers, their recent context, and a generated outreach draft.
- The frontend uses Apollo Client, but **only generated GraphQL hooks should be used**. Until a codegen pipeline is wired up and run, data loading is intentionally stubbed in the UI.
