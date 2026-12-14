# QalamAI ✍️

**Your AI-powered pen.**

QalamAI helps you turn a simple idea into a blog post. Give it a topic, and let AI help you research, draft and shape your writing, so you spend less time facing a blank page.

> 🚧 QalamAI is in active development. More features are on the way.

## Built With

Expo · FastAPI · LangGraph · Groq · Tavily · Neon

## Project Structure

```
QalamAI/
├── backend/     # FastAPI
└── frontend/    # Expo
```

## Backend Setup

```bash
git clone https://github.com/ahsangulzar009/QalamAI.git
cd QalamAI/backend

python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file inside the `backend` folder (`backend/.env`):

```env
GROQ_API_KEY=
TAVILY_API_KEY=
DATABASE_URL=
JWT_SECRET=
```

## Run

From the `backend` folder:

```bash
python main.py
```

API docs: http://127.0.0.1:3001/docs