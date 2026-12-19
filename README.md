# Inventory & Sales Management System

[![CI](https://github.com/khaledix3/inventory-management-system/actions/workflows/ci.yml/badge.svg)](https://github.com/khaledix3/inventory-management-system/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.13-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-009688) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791) ![React](https://img.shields.io/badge/React-19-61DAFB)

**🔗 Live demo: [inventory-management-system-ashy-ten.vercel.app](https://inventory-management-system-ashy-ten.vercel.app)** (sample data; anyone can add or edit products)

A full-stack inventory management application built with React, FastAPI, PostgreSQL, and SQLAlchemy.

The system allows users to manage products, track stock movements, search inventory, and view useful inventory reports through a responsive dashboard.

## Engineering highlights

- **Race-safe stock-out:** the quantity check and the decrement happen in a single `UPDATE ... WHERE quantity >= :amount`, so two simultaneous orders can never push stock below zero.
- **Audit trail by design:** quantity can only change through Stock In / Stock Out, and every change writes a `stock_movements` row in the same transaction. A failed operation changes nothing.
- **Integrity enforced twice:** in the API (validation, 400/404/409 errors) and in the database (`CHECK` constraints and foreign keys).
- **Tested and CI-checked:** pytest suite against a real PostgreSQL database, plus frontend lint and build, on every push.

## Features

- Add new products
- Edit product name and price
- Delete products
- Prevent deletion of products with stock movement history
- Search products
- Stock In
- Stock Out
- Prevent stock from going below zero
- Track stock movement history
- Recent stock movements report
- Most active products report
- Inventory summary dashboard
- Low-stock tracking
- Backend validation and error handling
- PostgreSQL database integration
- Responsive React dashboard

## Tech Stack

### Frontend
- React
- Vite
- JavaScript
- CSS

### Backend
- Python
- FastAPI
- SQLAlchemy
- Pydantic

### Database
- PostgreSQL

### Database Driver
- pg8000

## Project Architecture

React Frontend  
↓ HTTP Requests  
FastAPI Backend  
↓ SQLAlchemy  
PostgreSQL Database

## Inventory Logic

Stock quantities are changed through dedicated Stock In and Stock Out operations.

Each successful stock operation creates a record in the `stock_movements` table.

Failed stock operations do not modify the product quantity and do not create movement records.

Product quantity cannot be directly edited from the Edit Product form in order to keep stock movement history consistent.

## Error Handling

The API handles different error cases including:

- `400` - Not enough stock
- `404` - Product not found
- `409` - Product cannot be deleted because stock movements exist
- `422` - Invalid input data

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/products` | List products |
| POST | `/products` | Create a product |
| PUT | `/products/{id}` | Edit name and price |
| DELETE | `/products/{id}` | Delete (409 if it has movement history) |
| GET | `/products/search?name=` | Case-insensitive search |
| GET | `/products/low-stock?limit=` | Products at or below a stock level |
| POST | `/products/{id}/stock-in?amount=` | Add stock and record the movement |
| POST | `/products/{id}/stock-out?amount=` | Remove stock (400 if not enough) |
| GET | `/stock-movements` | Movement history (filter by product or type) |
| GET | `/stock-movements/recent` | Latest movements |
| GET | `/inventory-summary` | Dashboard totals |
| GET | `/reports/most-active-products` | Products with the most movements |

Interactive docs run at `http://127.0.0.1:8000/docs` when the backend is running locally.

## Running the project

### 1. Database

Create a PostgreSQL database and copy `.env.example` to `.env`, then set `DATABASE_URL`, for example:

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/inventory
```

The tables (`products`, `stock_movements`) are defined in `api/index.py` and are created automatically by the demo entry point.

### 2. Backend

```bash
python -m venv venv
source venv/bin/activate        # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>.

## Tests

```bash
pip install -r requirements-dev.txt
TEST_DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/inventory_test pytest -q
```

The suite covers product validation, stock in/out, the no-negative-stock rule, the audit trail, delete protection, search and low-stock reports. GitHub Actions runs it against PostgreSQL 16 on every push, together with the frontend lint and build.

## Deployment

The live demo runs on Vercel: the React build is served as static files and the FastAPI app runs as a serverless function under `/api` (see `vercel.json` and `api/index.py`), backed by a hosted PostgreSQL database.
