from test.test_main import client
from fastapi import status
from database import SessionLocal
from models import Transactions
from datetime import date as Date
from router.auth import get_current_user
from main import app


def override_get_current_user():
    return {
        'id' : 1,
        'username' : 'testuser'
    }


def test_transaction():
    db = SessionLocal()

    db.query(Transactions).filter(Transactions.id == 99).delete()
    transaction = Transactions(
        id=99,
        title='Testing',
        amount=1000,
        type='expense',
        category='Testing',
        date=Date.today(),
        owner_id=1
    )
    db.add(transaction)
    db.commit()

app.dependency_overrides[get_current_user] = override_get_current_user

def test_read_transaction():
    response = client.get('/transactions')
    assert response.status_code == status.HTTP_200_OK

def test_read_specific_transaction():
    response = client.get('/transactions/99')
    assert response.status_code == status.HTTP_200_OK

def test_create_transactions():
    db = SessionLocal()
    db.query(Transactions).filter(Transactions.id == 0).delete()
    db.commit()

    request_data = {
        'id' : 0,
        'title' : 'Testing',
        'amount' : 1000,
        'type' : 'expense',
        'category' : 'Testing',
        'date' : str(Date.today()),
        'owner_id' : 1
    }
    response = client.post('/create/transactions', json = request_data)
    assert response.status_code == status.HTTP_201_CREATED
    assert response.json() == {'message' : 'Transaction successfully'}

def test_updated_transactions():
    request_data = {
        'title' : 'string'
    }
    response = client.put('/edit/99', json = request_data)
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {'massage' : 'Transaction updated successfully'}

def test_delete_transactions():
    response = client.delete('/delete/99')
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {'massage' : 'Transactions deleted successfully'}