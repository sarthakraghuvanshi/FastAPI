from fastapi import Depends, FastAPI
from typing import Annotated
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import sessionLocal, engine
import models
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI()

origins = [
    'http://localhost',
    'http://localhost:3000',
]

app.add_middleware(
    CORSMiddleware, 
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TransactionBase(BaseModel):
    amount: float
    description: str
    category: str
    is_income: bool
    date: str


class TransactionModel(TransactionBase):
    id: int

    class Config:
        orm_mode = True



def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]
models.Base.metadata.create_all(bind=engine)

@app.post("/transactions/", response_model=TransactionModel)
async def create_transaction(transaction: TransactionBase, db: db_dependency):
    db_transaction = models.Transaction(**transaction.model_dump())
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction

@app.get("/transactions/", response_model=list[TransactionModel])
async def read_transactions(db: db_dependency , skip: int = 0, limit: int = 10):
    transactions = db.query(models.Transaction).offset(skip).limit(limit).all()
    return transactions


@app.put("/transactions/{transaction_id}", response_model=TransactionModel)
async def update_transaction(
    transaction_id: int,
    transaction: TransactionBase,
    db: db_dependency
):
    db_tx = (
        db.query(models.Transaction)
        .filter(models.Transaction.id == transaction_id)
        .first()
    )
    if not db_tx:
        raise HTTPException(status_code=404, detail="Transaction not found")

    for key, value in transaction.model_dump().items():
        setattr(db_tx, key, value)

    db.commit()
    db.refresh(db_tx)
    return db_tx

@app.delete("/transactions/{transaction_id}")
async def delete_transaction(transaction_id: int, db: db_dependency):
    db_transaction = db.query(models.Transaction).filter(models.Transaction.id == transaction_id).first()
    if db_transaction:
        db.delete(db_transaction)
        db.commit()
    return {"detail": "Transaction deleted"}