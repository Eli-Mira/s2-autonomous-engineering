# S2 Autonomous Engineering

Synthetic project demonstrating S2 orchestrator + S3 FreeLLMAPI worker integration for autonomous coding tasks.

## Architecture

```mermaid
graph TD
    A[S2 Orchestrator] --> B[Task A: StringProcessor]
    A --> C[Task B: Calculator]
    A --> D[Task C: StringProcessor Stats]
    B --> D
    E[S3 FreeLLMAPI Worker] --> A
    F[Inventory Service] --> A
    G[FastAPI API] --> F
    H[SQLite Database] --> F
```

## Components

| Component | Path | Description |
|-----------|------|-------------|
| Calculator | `src/calculator.py` | Basic arithmetic operations with factorial |
| StringProcessor | `src/string_processor.py` | Text manipulation and analysis utilities |
| Inventory Service | `src/inventory/` | Product and stock management with FastAPI REST API |
| Tests | `tests/` | 31 acceptance tests covering all modules |

## Quickstart

### Install dependencies
```bash
pip install -e ".[test]"
```

### Run tests
```bash
pytest tests/ -v
```

### Run API server
```bash
uvicorn src.inventory.api:app --reload
```
API available at `http://localhost:8000` with docs at `http://localhost:8000/docs`.

### Run with Python
```python
from src.calculator import Calculator
from src.string_processor import StringProcessor
from src.inventory.service import InventoryService
from src.inventory.database import InventoryDB

calc = Calculator()
print(calc.add(2, 3))  # 5

sp = StringProcessor()
print(sp.reverse("hello"))  # olleh

db = InventoryDB("inventory.db")
service = InventoryService(db)
product = service.add_product("SKU001", "Widget", 10, 2999)
service.receive_stock(product.id, 5, "purchase")
```

## Features

- **Calculator**: Add, subtract, multiply, divide, power, factorial with proper error handling
- **StringProcessor**: Reverse, word count, palindrome check, char/word frequency, entropy, vowel removal, longest word
- **Inventory Service**: CRUD products, stock receive/ship/adjust, movement history, SKU uniqueness, price in cents
- **FastAPI REST API**: Full CRUD + stock operations with OpenAPI docs
- **SQLite persistence**: Zero-config local database

## Test Results

```
31 passed in 0.45s
- 6 Calculator tests
- 19 Inventory tests
- 6 StringProcessor tests
```

## License

MIT License - Copyright (c) 2026 Eli-Mira
