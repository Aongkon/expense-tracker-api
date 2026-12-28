from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from typing import Annotated, Literal, Optional
import models
from models import Transactions, Users
from pydantic import BaseModel, Field
from datetime import date as Date
from fastapi.responses import JSONResponse
from router import auth
from router.auth import get_current_user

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
user_dependency = Annotated[dict, Depends(get_current_user)]


# read
@app.get('/transactions')
def read_all_transactions(db: db_dependency, user: user_dependency):
    if user is None:
        raise HTTPException(status_code = 401, detail = "Failed Authentication")
    
    # return db.query(Transactions).all()
    return db.query(Transactions).filter(Transactions.owner_id == user.get('id')).all()


@app.get('/transactions/{transaction_id}')
def read_all_transactions(db: db_dependency, user: user_dependency, transaction_id: int):

    if user is None:
            raise HTTPException(status_code = 404, detail = "Failed Authentication")

    specific_transaction = db.query(Transactions).filter(Transactions.owner_id == user.get('id')).filter(Transactions.id == transaction_id).first()

    if specific_transaction is not None:
        return specific_transaction
    else:
        raise HTTPException(status_code = 404, detail = "Transaction not found")




# sorting

# sorting
@app.get("/sort")
def view_sorted_transaction( db: db_dependency, user: user_dependency, sorted_by: str = Query('order by type, category, amount', description="Sort on the basis of type, category, minimum_amount, maximum_amount"), order: str = Query('choose one asc or desc',description="Choose order: asc or desc")
):

    if user is None:
        raise HTTPException(status_code=401, detail="Failed Authentication")

    valid_fields = ['type', 'category', 'amount']

    if sorted_by not in valid_fields:
        raise HTTPException( status_code=400, detail=f"Invalid field, Select from {valid_fields}")

    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail="Choose between asc or desc")

    data = db.query(Transactions).filter(Transactions.owner_id == user.get('id'))

    if order == 'asc':
        sorted_data = data.order_by(getattr(Transactions, sorted_by).asc()).all()
    else:
        sorted_data = data.order_by(getattr(Transactions, sorted_by).desc()).all()
    return sorted_data


# create
@app.post('/create/transactions')
def create_transactions(db: db_dependency, user: user_dependency, new_transaction: Transaction):

    if user is None:
        raise HTTPException(status_code = 404, detail = "Failed Authentication")
    
    transaction_model = Transactions(**new_transaction.model_dump(), owner_id = user.get('id'))
    db.add(transaction_model)
    db.commit()
    return JSONResponse(status_code = 201, content = {'message' : 'Transaction successfully'})


# update
@app.put('/edit/{transaction_id}')
def update_transaction(db: db_dependency, user: user_dependency, transaction_id: int, update_trans : UpdateTransaction):

    if user is None:
        raise HTTPException(status_code = 404, detail = "Failed Authentication")

    trans = db.query(Transactions).filter(Transactions.owner_id == user.get('id')).filter(Transactions.id == transaction_id).first()

    if trans is None:
        raise HTTPException(status_code = 404, detail = "Transaction not found")

    update_data = update_trans.model_dump(exclude_unset = True)

    for key, value in update_data.items():
        setattr(trans, key, value)

    db.commit()
    return JSONResponse(status_code = 200, content = {'massage' : 'Transaction updated successfully'})


# delete 
@app.delete('/delete/{transaction_id}')
def delete_transaction(db: db_dependency, transaction_id: int, user: user_dependency):

    if user is None:
            raise HTTPException(status_code = 404, detail = "Failed Authentication")

    trans = db.query(Transactions).filter(Transactions.owner_id == user.get('id')).filter(Transactions.id == transaction_id).first()

    if trans is None:
         raise HTTPException(status_code = 404, detail = "Transaction not found")

    db.query(Transactions).filter(Transactions.id == transaction_id).delete()

    db.commit()
    return JSONResponse(status_code = 200, content = {'massage' : 'Transactions deleted successfully'})



# view profile
@app.get('/user')
def get_user(db: db_dependency, user: user_dependency):
    if user is None:
        raise HTTPException(status_code = 404, detail = "Failed Authentication")

    user_info = db.query(Users).filter(Users.id == user.get('id')).first()
    return user_info