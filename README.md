<div align="center">

# 👕 WeWear

### AI-Powered Virtual Wardrobe & Outfit Assistant

*Digitize your closet. Let AI style you — weather-aware outfits, smart packing lists, and a full SaaS underneath.*

<br/>

[![Live Demo](https://img.shields.io/badge/▶_Live_Demo-virtual--wardrobe-6C5CE7?style=for-the-badge)](https://virtual-wardrobe-zeta.vercel.app)

<br/>

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=flat-square&logo=flask&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=flat-square&logo=react&logoColor=61DAFB)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google_Gemini-8E75B2?style=flat-square&logo=googlegemini&logoColor=white)
![Stripe](https://img.shields.io/badge/Stripe-635BFF?style=flat-square&logo=stripe&logoColor=white)
![Socket.io](https://img.shields.io/badge/Socket.io-010101?style=flat-square&logo=socketdotio&logoColor=white)
![Cloudinary](https://img.shields.io/badge/Cloudinary-3448C5?style=flat-square&logo=cloudinary&logoColor=white)

</div>

---

## ✨ What it does

WeWear is a full-stack SaaS I built solo — from database schema and AI prompt engineering to Stripe billing and an admin panel.

| | Feature |
|---|---|
| 🤖 | **AI outfit generation** — Google Gemini builds outfits from *your* wardrobe, factoring in weather, mood, season, style history, and "never suggest this" negative prompts. Every response is validated against your real items before it's shown. |
| 🧳 | **AI packing lists** — generates trip-specific packing lists from your wardrobe + destination weather forecast, with reasoning. |
| 🌦️ | **Weather-aware** — live weather drives both outfit and packing logic. |
| 💳 | **Subscriptions** — Stripe billing, webhooks, and a customer portal. |
| 🔐 | **Google OAuth** sign-in + email/password with reset flow. |
| 📸 | **Image handling** — Cloudinary uploads + in-app camera capture. |
| 🧺 | **Wardrobe intelligence** — laundry tracking, wear history, trips, and a brand / fabric / fit / pattern taxonomy. |
| 🛠️ | **Admin panel** — user management, content moderation, analytics, system health, data export. |
| ⚡ | **Real-time** WebSocket updates, onboarding tour, rate limiting, GDPR cookie handling. |

## 🏗️ Architecture

A Flask REST + WebSocket backend serves a React frontend. **15 SQLAlchemy models** (users, clothing, outfits, trips, packing lists, taxonomy, admin actions) are versioned with **20+ Alembic migrations**.

The AI layer wraps Google Gemini with a custom prompt system: it builds a per-user **"style DNA,"** injects weather + history, enforces negative prompts, and **validates every AI response** against the user's actual wardrobe — with a rule-based fallback if the model output is invalid.

## 🚀 Run locally

```bash
# Backend
cd backend
pip install -r requirements.txt
cp .env.example .env          # add your keys
python init_db.py             # or: flask db upgrade
flask run

# Frontend
cd frontend
npm install && npm start
```

> Requires keys for Google Gemini, Google OAuth, Stripe, Cloudinary, a weather provider, and an email provider. See `.env.example` — never commit real keys.

## 🎯 What this demonstrates

- End-to-end solo full-stack build: schema, REST + WebSocket API, React UI
- Practical LLM integration: prompt engineering, grounding output in real data, validation, graceful fallbacks
- Production concerns: payments, auth, migrations, rate limiting, admin tooling, GDPR

<div align="center">
<br/>
<sub>Built by <a href="https://github.com/Lalocaballero">Eduardo Caballero</a></sub>
</div>
