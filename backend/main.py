from fastapi import FastAPI
from backend import auth
from backend import invoice
from backend import models
from backend.database import engine
from backend.models import Base

app = FastAPI()

# THIS loads models before creating tables
Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(invoice.router)

@app.get("/")
def root():
    return {"message": "Invoice Automation API Running"}
