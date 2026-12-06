# DaanSetu

DaanSetu is a personal Python desktop application using Tkinter and SQLite.

## Requirements

- Python 3.10 or newer
- Pillow

## Run

```powershell
py -m pip install -r requirements.txt
py app.py
```

The SQLite database is stored in `daansetu.db`. Listing images are stored in `images/`.

## Features

- Add donations
- Edit existing donations
- Delete donations
- Search and filter by category
- Select rows and preview item images
> **"दानं परमो धर्मः" — Giving is the highest duty.**  
> *An open, 100% free community sharing network connecting generous neighbors across India.*

[![Platform Status](https://img.shields.io/badge/Status-Production%20Ready-059669?style=flat-square)](#)
[![Stack](https://img.shields.io/badge/Backend-Node.js%20%7C%20Express-0d3b31?style=flat-square)](#)
[![Database](https://img.shields.io/badge/Database-MongoDB%20Atlas-13aa52?style=flat-square&logo=mongodb)](#)
[![Policy](https://img.shields.io/badge/Policy-100%25%20Free%20%C2%B7%20Zero%20Fees-c2410c?style=flat-square)](#)

---

## 📖 The Story Behind DaanSetu

Every home has things that are no longer used but still full of life:
- Textbooks and reference guides after a board exam or semester.
- Winter coats, warm blankets, or clothes outgrown by kids.
- Extra study chairs, desk lamps, or working appliances.

Meanwhile, a student, family, or neighbor just a few streets away might need those exact items. Traditional marketplaces complicate this with price negotiations, packing fees, and rampant courier scams.

**DaanSetu (Bridge of Giving)** strips away the commerce:
- **Zero Money Involved**: No prices, no payments, no delivery charges.
- **Direct Local Handover**: Neighbors coordinate directly on WhatsApp and meet locally.
- **Human Moderation**: Every listing is verified by community moderators before going live to filter out spam and keep everyone safe.

---

## ✨ Features

### 🌟 For the Community
- **Visual Category Explorer**: Instant filtering by *Books & Study Material, Clothes & Wearables, Electronics & Tech, Furniture & Home, Kids & Toys, Medical & Care, and Other Essentials*.
- **Dynamic City & Area Search**: Quickly locate items in Pune, Mumbai, Delhi NCR, Bengaluru, Dehradun, and cities across India.
- **In-Browser Image Compression**: Uses client-side HTML5 Canvas to optimize high-resolution phone photos (up to 15MB) into lightweight images before uploading, ensuring instant submissions.
- **1-Click WhatsApp Coordination**: Generates a polite, respectful pre-filled message with item name and city for seamless pickup scheduling.
- **Built-in Scam Prevention**: Prominent safety notices reminding community members never to scan QR codes or pay advance courier fees.
- **Theme-Aware UI**: Full light and dark mode with system preference detection and `localStorage` persistence.
- **Image Lightbox**: Click any item photo to inspect condition details full size.

### 🛡️ For Community Moderators (`admin.html`)
- **Live Database Health Pill**: Real-time indicator showing connection to **MongoDB Atlas (`daansetu`)** or high-availability local cache mode.
- **Moderation Workflow**: Tabbed queues for *Pending Review*, *Live / Approved*, and *Rejected*.
- **1-Click Review**: Approve, reject, or delete listings with instant visual feedback.
- **Donor WhatsApp Verification**: Direct link to chat with the donor to clarify item details before approving.
- **Password Manager**: Update admin credentials directly from the dashboard.

---

## 🏗️ Architecture & Tech Stack

```
DaanSetu/
├── 🌐 Public Client (Vanilla HTML5 / Modern CSS / ES6 JavaScript)
│   ├── index.html       → Semantic, accessible landing page & listing explorer
│   ├── style.css        → Bespoke design system (Forest Teal, Sand Paper, Terracotta)
│   └── script.js        → Filter engine, canvas image compressor, modal & toasts
│
├── 🛡️ Moderator Portal
│   ├── admin.html       → Review console with metrics & moderation stream
│   ├── admin.css        → Clean SaaS-style interface
│   └── admin.js         → Moderation actions, health check & password management
│
└── ⚙️ Backend & Storage (Node.js & Express)
    ├── server.js        → Resilient dual-layer backend (MongoDB Atlas + Fallback)
    ├── .env.local       → Environment credentials & URI configuration
    └── vercel.json      → Serverless deployment routes for cloud hosting
```

### Resilient Database Architecture
`server.js` implements a resilient dual-layer data tier:
1. **Primary**: Connects to **MongoDB Atlas** using connection pooling and optimized serverless timeouts.
2. **High-Availability Fallback**: If network access is temporarily blocked or offline during local development, an in-memory collection cache serves the site seamlessly, preventing `503` service interruptions.

---

## 🚀 Getting Started

### Prerequisites
- [Node.js](https://nodejs.org/) (version 18 or newer)
- npm or pnpm

### 1. Installation
Clone or navigate to the project directory:
```bash
cd c:\vainox\DaanSetu-website
npm install
```

### 2. Environment Configuration
Verify your `.env.local` file contains your credentials:
```env
PORT=3000
ADMIN_PASSWORD=DaanSetu@2026
MONGODB_DATABASE=daansetu
MONGODB_URI=mongodb+srv://<username>:<password>@cluster0.m6iffph.mongodb.net/daansetu?retryWrites=true&w=majority&appName=Cluster0
```

### 3. Start the Platform
```bash
npm start
```
The server will boot up at:
- **Public Portal**: [http://localhost:3000](http://localhost:3000)
- **Moderator Portal**: [http://localhost:3000/admin.html](http://localhost:3000/admin.html)
- **Health Check**: [http://localhost:3000/api/health](http://localhost:3000/api/health)

---

## 🌐 Deploying to Vercel / Cloud

When deploying on **Vercel**, serverless execution runs on dynamic cloud IPs. Ensure that MongoDB Atlas allows connections from anywhere:

1. Open [MongoDB Atlas](https://cloud.mongodb.com/).
2. Under **Security**, go to **Network Access**.
3. Click **Add IP Address** &rarr; select **Allow Access From Anywhere (`0.0.0.0/0`)** &rarr; **Confirm**.
4. In your Vercel Project Settings &rarr; **Environment Variables**, add:
   - `MONGODB_URI`
   - `MONGODB_DATABASE=daansetu`
   - `ADMIN_PASSWORD=YourSecurePassword`

---

## 📡 API Reference

### Public Endpoints
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Diagnostic check returning DB connectivity and advice |
| `GET` | `/api/donations` | Fetches all approved public listings |
| `POST` | `/api/donations` | Submits a new donation for moderator review |

### Moderator Endpoints (Session Cookie Required)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/admin/login` | Authenticates moderator and sets HTTP-only cookie |
| `GET` | `/api/admin/session` | Validates active moderator session |
| `GET` | `/api/admin/donations` | Returns all submissions (pending, approved, rejected) |
| `POST` | `/api/admin/donations/:id/:action` | Executes `approve`, `reject`, or `delete` on an item |
| `POST` | `/api/admin/change-password` | Updates moderator password |
| `POST` | `/api/admin/logout` | Clears moderator session cookie |

---

## 🛡️ Community Safety Principles

1. **Strictly 100% Free**: No platform fees, no hidden convenience charges, no asking for courier prepayments.
2. **Public Daytime Handover**: We advise donors and recipients to meet in daylight at public locations (near metro stations, local markets, apartment lobbies).
3. **No Financial Information**: Never share bank details, UPI PINs, or scan any QR code sent claiming to be a "courier deposit".

---

## 🤝 Contributing

Contributions to DaanSetu are warmly welcomed! If you'd like to improve accessibility, add new category filters, or enhance moderation tools:
1. Fork the project.
2. Create a descriptive feature branch (`git checkout -b feature/accessible-palette`).
3. Commit your changes.
4. Open a Pull Request.

---

<p align="center">
  <sub>Designed with ❤️ for communities across India.</sub><br />
  <sub>DaanSetu · 100% Free Community Sharing.</sub>
</p>
