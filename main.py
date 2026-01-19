from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="ArmorIQ MCP Banking Server")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/account/create")
def create_account(name: str, db: Session = Depends(get_db)):
    acc = models.Account(name=name)
    db.add(acc)
    db.commit()
    db.refresh(acc)
    return acc

@app.post("/account/deposit")
def deposit(account_id: int, amount: float, db: Session = Depends(get_db)):
    acc = db.query(models.Account).get(account_id)
    if not acc:
        raise HTTPException(404, "Account not found")

    acc.balance += amount

    txn = models.Transaction(
        account_id=account_id,
        amount=amount,
        type="deposit"
    )

    db.add(txn)
    db.commit()
    return {"balance": acc.balance}

@app.post("/account/withdraw")
def withdraw(account_id: int, amount: float, db: Session = Depends(get_db)):
    acc = db.query(models.Account).get(account_id)
    if not acc:
        raise HTTPException(404, "Account not found")

    if acc.balance < amount:
        raise HTTPException(400, "Insufficient funds")

    acc.balance -= amount

    txn = models.Transaction(
        account_id=account_id,
        amount=amount,
        type="withdraw"
    )

    db.add(txn)
    db.commit()
    return {"balance": acc.balance}

@app.get("/account/balance/{account_id}")
def balance(account_id: int, db: Session = Depends(get_db)):
    acc = db.query(models.Account).get(account_id)
    if not acc:
        raise HTTPException(404, "Account not found")
    return {"balance": acc.balance}

@app.get("/account/transactions/{account_id}")
def transactions(account_id: int, db: Session = Depends(get_db)):
    txns = db.query(models.Transaction).filter(
        models.Transaction.account_id == account_id
    ).all()
    return txns
