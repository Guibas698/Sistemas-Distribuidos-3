import uvicorn 
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

# --- Modelos de Dados ---
class Product(BaseModel):
    name: str
    price: float
    description: str

# Banco de dados simulado
products_db = [
    Product(name="Whey Protein", price=250.00, description="Suplemento proteico para ganho muscular."),
    Product(name="Creatina", price=99.90, description="Aumenta a performance e força."),
    Product(name="BCAA", price=85.00, description="Recuperação muscular pós-treino."),
    Product(name="Termogênico", price=120.00, description="Acelerador de metabolismo."),
    Product(name="Pré-Treino", price=150.00, description="Energia explosiva para o treino.")
]

app = FastAPI()

# Middleware CORS (Permite que o navegador acesse o backend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- ROTAS ---

# 1. GET: Ler produtos
@app.get("/products")
def get_products():
    return products_db

# 2. POST: Adicionar produto novo
@app.post("/products")
def add_product_to_store(product: Product):
    products_db.append(product)
    return {"status": "success", "message": f"Produto {product.name} adicionado à loja!"}

# 3. DELETE: Remover produto pelo nome
@app.delete("/products/{product_name}")
def delete_product(product_name: str):
    for product in products_db:
        if product.name == product_name:
            products_db.remove(product)
            return {"status": "success", "message": f"{product_name} foi removido!"}
    
    raise HTTPException(status_code=404, detail="Produto não encontrado")

# 4. PUT: Atualizar produto pelo nome
@app.put("/products/{product_name}")
def update_product(product_name: str, new_data: Product):
    for index, product in enumerate(products_db):
        if product.name == product_name:
            products_db[index] = new_data
            return {"status": "success", "message": f"{product_name} foi atualizado!"}
            
    raise HTTPException(status_code=404, detail="Produto não encontrado")

# 5. POST: Simulação de Checkout
@app.post("/checkout")
def checkout(cart: List[Product]):
    total = sum(p.price for p in cart)
    return {"status": "success", "total_paid": total, "items_count": len(cart)}

# --- INICIALIZAÇÃO DO SERVIDOR ---
# É este bloco que faz o servidor rodar ao clicar no "Play"
if __name__ == "__main__":
    try:
        # Se você já tiver o uvicorn instalado, isso vai funcionar
        uvicorn.run(app, host="localhost", port=8000)
    except ImportError:
        print("ERRO: Você precisa instalar o uvicorn.")
        print("Rode no terminal: pip install uvicorn")