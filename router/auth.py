from fastapi import APIRouter, Depends, HTTPException
from database import SessionLocal
from sqlalchemy.orm import Session
from typing import Annotated, Optional
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from models import Users
from pydantic import BaseModel, Field
from fastapi.responses import JSONResponse
from jose import jwt
from datetime import timezone, datetime, timedelta


router = APIRouter()


bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated = 'auto')

OAuth2_bearer = OAuth2PasswordBearer(tokenUrl = 'login')

SECRET_KEY = 'a9fe00917e189e1bc4f3a0fdd33e0a39c6a7cf22baca20d0de0cf267a159a16e'
ALGORITHM = 'HS256'

def get_db():
    db = SessionLocal()
    try:
        yield db 
    finally:
        db.close()
db_dependency = Annotated[Session, Depends(get_db)]



class CreateUsers(BaseModel):
    # id = int
    username : str
    email : str
    hash_password : str


class UserUpdate(BaseModel):
    username : Optional[str] = Field(default = None, max_length = 100)
    email : Optional[str] = Field(default = None)


class UpdatePassword(BaseModel):
    current_password : str
    new_password : str




def authenticate_user(username, password, db):
    user = db.query(Users).filter(Users.username == username).first()

    if user is None:
        return False
    elif bcrypt_context.verify(password, user.hash_password):
        return user
    return False

###
@router.post('/createuser')
def create_user(db: db_dependency, new_user: CreateUsers):
    user_model = Users(
        username = new_user.username,
        email = new_user.email,
        hash_password = bcrypt_context.hash(new_user.hash_password)
    )
    db.add(user_model)
    db.commit()
    return JSONResponse(status_code = 201, content = {'massage' : 'User created successfully'})


## create user token function
def create_access_token(username: str, user_id: int, expires_delta: timedelta):
    encode = {'sub': username, 'id': user_id}
    expires = datetime.now(timezone.utc) + expires_delta

    encode.update({'exp': expires})

    return jwt.encode(encode, SECRET_KEY, algorithm = ALGORITHM)


### decode function
def get_current_user(token: Annotated[str, Depends(OAuth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms = ALGORITHM)

        username: str = payload.get('sub')
        user_id: int = payload.get('id')

        if username is None or user_id is None:
            raise HTTPException(status_code = 404, detail = "Transaction history not found") 
        return {'username' : username, 'id': user_id}

    except:
        raise HTTPException(status_code = 404, detail = "Transaction history not found")

user_dependency = Annotated[dict, Depends(get_current_user)] 

    

## user login function
@router.post('/login')
def login_user(db: db_dependency, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):

    user = authenticate_user(form_data.username, form_data.password, db)

    if not user:
        raise HTTPException(status_code = 401, detail = "Authentication Failed")

    token = create_access_token(user.username, user.id, timedelta(minutes=30))

    return {'access_token' : token, 'token_type': 'bearer'}



# edit user
@router.put('/edituser')
def update_user(db:db_dependency, user : user_dependency, user_update: UserUpdate):
    if user is None:
        raise HTTPException(status_code = 401, detail = "Authentication Failed")
    user = db.query(Users).filter(Users.id == user.get('id')).first()
    update_data = user_update.model_dump(exclude_unset = True)

    for key, val in update_data.items():
        setattr(user, key, val)
    db.commit()
    return JSONResponse(status_code = 200, content = {'massage' : 'User updated successfully'})



# update password 
@router.put('/passwordchange')
def update_password(db: db_dependency, user: user_dependency, pass_update: UpdatePassword):
    if user is None:
        raise HTTPException(status_code = 401, detail = "Authentication Failed")

    user = db.query(Users).filter(Users.id == user.get('id')).first()

    if not bcrypt_context.verify(pass_update.current_password, user.hash_password):
        raise HTTPException(status_code = 401, detail = "Wrong Password")

    user.hash_password = bcrypt_context.hash(pass_update.new_password)

    db.add(user)
    db.commit()
    return JSONResponse(status_code = 200, content = {'massage' : 'Password updated successfully'})







