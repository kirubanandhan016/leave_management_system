# React frontend

The React + Vite app uses the FastAPI endpoints for employees, leave types, balances, and requests.

## Local development

Start the FastAPI backend on port 8000, then in a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal (usually `http://localhost:5173`). Vite proxies API requests to the backend.

## Production

Run `npm run build` in this directory. Vite writes the production files to `app/static`, which FastAPI serves at `/ui/`. Run the backend and open `http://127.0.0.1:8000/`.
