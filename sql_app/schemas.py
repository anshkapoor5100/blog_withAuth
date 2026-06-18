from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class UserCreate(BaseModel):
    username: str
    email:str
    password:str


class UserLogin(BaseModel):
    email:str
    password:str


class UserOut(BaseModel):
    id:int
    username: str
    email:str

    class Config:
        orm_mode = True


class PostCreate(BaseModel):
    title:str
    content: str
    
class PostOut(BaseModel):
    id:int
    title:str
    content:str 
    author:str
    
    class Config:
        orm_mode = True