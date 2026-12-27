from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from typing import Annotated, Literal, Optional
import models
from models import Transactions
from pydantic import BaseModel, Field
from datetime import date as Date
from fastapi.responses import JSONResponse
from router import auth

app = FastAPI()

class Transaction(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    amount: float = Field(gt=0)
    type: str
    category: str = Field(min_length=1, max_length=50)
    date: Date = Field(default_factory=Date.today)

class UpdateTransaction(BaseModel):
    title: Optional[str] = Field(default = None)
    amount: Optional[float] = Field(default = None)
    type: Optional[str] = Field(default = None)
    category: Optional[str] = Field(default = None)
    date: Optional[Date] = Field(default = None)


models.Base.metadata.create_all(bind = engine)
app.include_router(auth.router)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]


@app.get('/transactions')
def read_all_transactions(db: db_dependency):
    return db.query(Transactions).all()


@app.get('/transactions/{transaction_id}')
def read_all_transactions(db: db_dependency, transaction_id: int):

    specific_transaction = db.query(Transactions).filter(Transactions.id == transaction_id).first()

    if specific_transaction is not None:
        return specific_transaction
    else:
        raise HTTPException(status_code = 404, detail = "Transaction not found")



@app.post('/create/transactions')
def create_transactions(db: db_dependency, new_transaction: Transaction):
    transaction_model = Transactions(**new_transaction.model_dump())
    db.add(transaction_model)
    db.commit()
    return JSONResponse(status_code = 201, content = {'message' : 'Transaction successfully'})


@app.put('/edit/{transaction_id}')
def update_transaction(db: db_dependency, transaction_id: int, update_trans : UpdateTransaction):

    trans = db.query(Transactions).filter(Transactions.id == transaction_id).first()

    if trans is None:
        raise HTTPException(status_code = 404, detail = "Transaction not found")

    update_data = update_trans.model_dump(exclude_unset = True)

    for key, value in update_data.items():
        setattr(trans, key, value)

    db.commit()
    return JSONResponse(status_code = 200, content = {'massage' : 'Transaction updated successfully'})


@app.delete('/delete/{transaction_id}')
def delete_transaction(db: db_dependency, transaction_id: int):

    trans = db.query(Transactions).filter(Transactions.id == transaction_id).first()

    if trans is None:
         raise HTTPException(status_code = 404, detail = "Transaction not found")

    db.query(Transactions).filter(Transactions.id == transaction_id).delete()

    db.commit()
    return JSONResponse(status_code = 200, content = {'massage' : 'Transactions deleted successfully'})

@app.get('/user')
def get_user(db: db_dependency):
    pass