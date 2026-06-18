from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sql_app import models
import db
models.Base.metadata.create_all(bind=db.engine)
from auth import router as auth_router
from routers.posts import router as post_router
from routers.users import router as user_router

app = FastAPI(title="Ansh Blog App")
app.add_middleware(
    CORSMiddleware,
    allow_origins = ["*"],
    allow_credentials = True, 
    allow_methods = ["*"], 
    allow_headers = ["*"]
)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(post_router)

@app.get("/")
def root():
    return {"message": "Welcome to Ansh Blog"}