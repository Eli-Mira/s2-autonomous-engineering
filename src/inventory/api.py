from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from decimal import Decimal
from typing import List, Optional
import sqlite3
from contextlib import contextmanager

from .database import InventoryDB
from .service import InventoryService
from .models import Product, StockMovement

app = FastAPI(title="Inventory Service")

# Database connection manager
@contextmanager
def get_db():
    conn = sqlite3.connect("inventory.db")
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

# Initialize database on startup
@app.on_event("startup")
def startup():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sku TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                quantity INTEGER DEFAULT 0,
                price_cents INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS stock_movements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                delta INTEGER NOT NULL,
                reason TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)
        conn.commit()

# Service instance created per-request with DB
def get_service() -> InventoryService:
    return InventoryService(InventoryDB("inventory.db"))


# Pydantic Models for Request/Response
class ProductCreate(BaseModel):
    name: str
    sku: str
    price: Decimal

class ProductResponse(BaseModel):
    id: int
    name: str
    sku: str
    price: Decimal
    stock_quantity: int
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True

class MovementCreate(BaseModel):
    quantity: int
    reason: Optional[str] = None

class MovementResponse(BaseModel):
    id: int
    product_id: int
    movement_type: str
    quantity: int
    reason: Optional[str]
    timestamp: str

    class Config:
        from_attributes = True


def _product_to_response(product: Product) -> dict:
    return {
        "id": product.id,
        "name": product.name,
        "sku": product.sku,
        "price": Decimal(product.price_cents) / 100,
        "stock_quantity": product.quantity,
        "created_at": product.created_at,
        "updated_at": product.updated_at
    }

def _movement_to_response(movement: StockMovement) -> dict:
    movement_type = "receive" if movement.delta > 0 else "ship" if movement.delta < 0 else "adjust"
    return {
        "id": movement.id,
        "product_id": movement.product_id,
        "movement_type": movement_type,
        "quantity": abs(movement.delta),
        "reason": movement.reason,
        "timestamp": movement.created_at
    }


@app.post("/products", response_model=ProductResponse, status_code=201)
def create_product(product_in: ProductCreate):
    service = get_service()
    try:
        price_cents = int(product_in.price * 100)
        product = service.add_product(
            sku=product_in.sku,
            name=product_in.name,
            quantity=0,
            price_cents=price_cents
        )
        return _product_to_response(product)
    except ValueError as e:
        if "already exists" in str(e):
            raise HTTPException(status_code=400, detail="SKU already exists")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: int):
    service = get_service()
    product = service.get_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return _product_to_response(product)

@app.get("/products/sku/{sku}", response_model=ProductResponse)
def get_product_by_sku(sku: str):
    service = get_service()
    product = service.get_product_by_sku(sku)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return _product_to_response(product)

@app.get("/products", response_model=List[ProductResponse])
def list_products():
    service = get_service()
    products = service.list_products()
    return [_product_to_response(p) for p in products]

@app.post("/products/{product_id}/stock/receive", response_model=MovementResponse)
def receive_stock(product_id: int, movement_in: MovementCreate):
    service = get_service()
    try:
        product = service.receive_stock(
            product_id=product_id,
            quantity=movement_in.quantity,
            reason=movement_in.reason
        )
        # Return the movement that was recorded
        history = service.get_history(product_id)
        return _movement_to_response(history[-1])
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/products/{product_id}/stock/ship", response_model=MovementResponse)
def ship_stock(product_id: int, movement_in: MovementCreate):
    service = get_service()
    try:
        product = service.ship_stock(
            product_id=product_id,
            quantity=movement_in.quantity,
            reason=movement_in.reason
        )
        history = service.get_history(product_id)
        return _movement_to_response(history[-1])
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/products/{product_id}/stock/adjust", response_model=MovementResponse)
def adjust_stock(product_id: int, movement_in: MovementCreate):
    service = get_service()
    try:
        product = service.adjust_stock(
            product_id=product_id,
            new_quantity=movement_in.quantity,
            reason=movement_in.reason
        )
        history = service.get_history(product_id)
        return _movement_to_response(history[-1])
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/products/{product_id}/stock/history", response_model=List[MovementResponse])
def get_stock_history(product_id: int):
    service = get_service()
    movements = service.get_history(product_id)
    return [_movement_to_response(m) for m in movements]
