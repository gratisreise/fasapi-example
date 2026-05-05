from fastapi import FastAPI

from app.db.session import Base, engine
from app.posts import models
from app.posts.router import router as posts_router


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Blog CRUD API")


@app.get("/")
def read_root():
    return {"message": "Blog CRUD API"}


app.include_router(posts_router)
