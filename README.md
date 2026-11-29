# InvoiceAI — AI-Powered Invoice Processing & Expense Classification

InvoiceAI is a full-stack application that helps users process invoices, extract important information, classify expenses using machine learning, and manage invoice records through an interactive dashboard.

The application combines OCR, machine learning, and web technologies to simplify invoice processing and expense management.

## Features

- **Invoice Upload:** Upload invoice documents in PDF and image formats.
- **OCR & Data Extraction:** Extract invoice information such as vendor, invoice number, date, total amount, and invoice items.
- **Expense Classification:** Predict expense categories using a machine learning model.
- **Dashboard:** View saved invoices and expense summaries.
- **Invoice Management:** Review, edit, confirm, and delete invoice records.
- **User Authentication:** Register, log in, and manage account settings.
- **Password Reset:** Reset forgotten passwords through an email-based workflow.

## Tech Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Node.js, Express.js |
| Database | MongoDB |
| Machine Learning | Python, scikit-learn, TF-IDF, Logistic Regression |
| OCR | Tesseract OCR, PyMuPDF, Pytesseract |
| ML API | FastAPI |
| Authentication | JWT, bcrypt |
| Deployment | Render, Docker |

## Application Architecture

InvoiceAI uses a combined backend deployment in which Node.js and Python run inside the same Docker container.

**Processing flow:**

1. The user uploads an invoice through the React frontend.
2. The frontend sends the request to the Node.js Express backend.
3. The backend communicates with the Python FastAPI service internally.
4. The Python service extracts invoice information using OCR.
5. The machine learning model predicts the expense category.
6. The extracted information is returned to the backend.
7. The user reviews and confirms the invoice.
8. Confirmed invoice records are stored in MongoDB and displayed on the dashboard.

## Project Structure

```text
InvoiceAI/
│
├── backend/
│   ├── config/
│   ├── controllers/
│   ├── ml/
│   ├── models/
│   ├── routes/
│   ├── uploads/
│   ├── package.json
│   └── server.js
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   ├── vite.config.js
│   └── .env
│
├── ml-service/
│   ├── model/
│   ├── data/
│   ├── main.py
│   ├── extractor.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── .dockerignore
├── .gitignore
├── Dockerfile
├── render.yaml
├── start.sh
└── README.md
```

## Live Deployment

- **Frontend:** https://invoiceai-frontend-5wr1.onrender.com
- **Combined Backend:** https://invoiceai-combined-backend.onrender.com

The Node.js backend and Python ML service communicate internally through:

`http://127.0.0.1:8000`

The internal Python service does not need a separate public Render service.

## Getting Started

### Prerequisites

- Node.js and npm
- Python 3
- MongoDB database connection
- Tesseract OCR
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/drishti010/InvoiceAI.git

cd InvoiceAI
```

### 2. Install Backend Dependencies

```bash
cd backend
npm install
```

### 3. Install Frontend Dependencies

Open another terminal:

```bash
cd frontend
npm install
```

### 4. Set Up the Python ML Service

Open another terminal:

```bash
cd ml-service

python -m venv venv
```

Activate the environment on Windows:

```powershell
venv\Scripts\activate
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Make sure Tesseract OCR is installed and configured for your operating system.

### 5. Configure Environment Variables

Create the required local environment files.

**Backend (`backend/.env`):**

```env
PORT=5000
MONGO_URI=your_mongodb_connection_string
JWT_SECRET=your_jwt_secret
EMAIL_USER=your_email
EMAIL_APP_PASSWORD=your_email_app_password
FRONTEND_URL=http://localhost:5173
ML_SERVICE_URL=http://127.0.0.1:8000
```

**Frontend (`frontend/.env`):**

```env
VITE_API_URL=http://localhost:5000
```

Never commit real credentials or `.env` files to GitHub.

### 6. Run the Application Locally

Start the Python ML service:

```bash
cd ml-service
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Start the Node.js backend in another terminal:

```bash
cd backend
npm start
```

Start the React frontend in another terminal:

```bash
cd frontend
npm run dev
```

Open the local frontend URL displayed by Vite, usually:

`http://localhost:5173`

## Deployment

InvoiceAI is deployed using Render.

- The frontend is deployed as a static site.
- The combined backend is deployed as a Docker web service.
- Node.js and Python FastAPI run together inside the combined backend container.
- MongoDB is used for persistent application data.

The root `Dockerfile`, `start.sh`, and `render.yaml` configure the combined deployment.

## Security

- Keep MongoDB credentials and JWT secrets private.
- Store email passwords in environment variables.
- Never commit `.env` files or sensitive credentials.
- Validate uploaded invoice files before processing.
- Keep production secrets in Render environment variables.

## Project Status

Developed as a full-stack AI/ML project for learning, practical implementation, and portfolio demonstration.

**GitHub Repository:** https://github.com/drishti010/InvoiceAI