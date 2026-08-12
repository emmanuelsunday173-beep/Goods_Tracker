# TrackIt — Goods & Services Tracker with AI Support Agent

A Django web app where customers can track the status of their orders (goods
or services), file complaints, and get instant help from an AI chat agent
that looks up their own order/complaint data and explains it in plain
language.

## Features

- **Customer accounts** — sign up, log in, log out (Django auth)
- **Order tracking** — each customer sees only their own orders, with a
  visual status timeline (Pending → Processing → Shipped → Delivered)
- **Complaints** — file a complaint tied to a specific order or general
  service, track its status, see staff responses
- **Admin panel** — staff can update order/complaint status from Django's
  built-in admin (`/admin/`)
- **AI chat agent** — a floating chat widget on every page. Customers can
  ask things like *"where is my order TRK-AB12CD34?"* or *"what's the
  status of my complaint?"* and the agent answers using **only that
  customer's own data** — it never sees other customers' records, and it's
  instructed not to invent tracking numbers or statuses that don't exist.

## Project structure

```
goods_tracker/
├── manage.py
├── requirements.txt
├── .env.example
├── goods_tracker/          # project settings, urls
├── core/                   # orders, complaints, dashboard, auth pages
│   ├── models.py           # Order, Complaint
│   ├── views.py
│   ├── forms.py
│   ├── admin.py
│   ├── templates/
│   └── static/core/        # CSS + chat widget JS
└── chatbot/                # AI agent
    ├── services.py         # builds customer context, calls Claude API
    └── views.py            # /chatbot/ask/ endpoint
```

## Setup

1. **Create a virtual environment and install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and set:
   - `DJANGO_SECRET_KEY` — any random string
   - `ANTHROPIC_API_KEY` — your key from console.anthropic.com (needed for
     the chat agent to respond — without it, the widget will say it isn't
     configured yet)

3. **Run migrations and create an admin user**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

4. **Start the dev server**
   ```bash
   python manage.py runserver
   ```
   Visit `http://127.0.0.1:8000/`

5. **Add some orders/complaints to test with**
   Log into `http://127.0.0.1:8000/admin/` with your superuser and add an
   Order for your test customer account — it'll show up on their dashboard
   and the AI agent will be able to answer questions about it.

## How the AI agent stays grounded

Instead of letting the model guess, `chatbot/services.py` pulls the logged-in
customer's own orders and complaints from the database, serializes them to
JSON, and includes that JSON directly in the prompt sent to Claude — along
with an instruction not to fabricate tracking numbers or statuses that
aren't in that data. This keeps answers accurate and scoped to that one
customer.

## Security notes

- Never commit `.env` or a real `ANTHROPIC_API_KEY` to version control —
  `.gitignore` already excludes `.env`.
- `DJANGO_DEBUG=True` is fine for local development only; set it to `False`
  and configure `ALLOWED_HOSTS` properly before deploying.
- The chat endpoint is `@login_required`, and every query is scoped to
  `request.user`, so customers can only ever ask about their own data.

## Deploying

For production you'll want to swap SQLite for Postgres, set `DEBUG=False`,
configure `ALLOWED_HOSTS`, and serve static files via something like
WhiteNoise or a CDN. Platforms like Render, Railway, or PythonAnywhere all
support Django out of the box.
