# Inventory & Sales Management System

**🔗 Live demo: [inventory-management-system-ashy-ten.vercel.app](https://inventory-management-system-ashy-ten.vercel.app)** (sample data; anyone can add or edit products)

A full-stack inventory management application built with React, FastAPI, PostgreSQL, and SQLAlchemy.

The system allows users to manage products, track stock movements, search inventory, and view useful inventory reports through a responsive dashboard.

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

## Running the Project

### 1. Backend

Create and activate a Python virtual environment.

Install dependencies:

```bash
pip install -r requirements.txt