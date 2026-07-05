from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import Base, SessionLocal, engine, get_db
from models import Transaction, User
from schemas import ChatRequest, ChatResponse, DashboardOut, TransactionOut, UserOut
from seed import seed_database
from services import answer_chat, build_dashboard, latest_agent_run, parse_csv_upload, run_and_store_agents


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(title="FinPilot API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok", "service": "FinPilot API"}


@app.get("/api/users", response_model=list[UserOut])
def users(db: Session = Depends(get_db)):
    return db.query(User).order_by(User.id).all()


@app.get("/api/transactions/{user_id}", response_model=list[TransactionOut])
def transactions(user_id: int, db: Session = Depends(get_db)):
    _get_user(db, user_id)
    return db.query(Transaction).filter(Transaction.user_id == user_id).order_by(Transaction.date.desc()).all()


@app.post("/api/transactions/upload", response_model=dict)
async def upload_transactions(user_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    _get_user(db, user_id)
    try:
        parsed = parse_csv_upload(await file.read(), user_id)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    db.add_all(parsed)
    db.commit()
    run = run_and_store_agents(db, _get_user(db, user_id))
    return {"inserted": len(parsed), "agent_run": run}


@app.get("/api/dashboard/{user_id}", response_model=DashboardOut)
def dashboard(user_id: int, db: Session = Depends(get_db)):
    user = _get_user(db, user_id)
    if latest_agent_run(db, user_id) is None:
        run_and_store_agents(db, user)
    return build_dashboard(db, user)


@app.post("/api/agents/run/{user_id}")
def run_agents(user_id: int, db: Session = Depends(get_db)):
    user = _get_user(db, user_id)
    return run_and_store_agents(db, user)


@app.get("/api/agents/latest/{user_id}")
def latest_agents(user_id: int, db: Session = Depends(get_db)):
    _get_user(db, user_id)
    run = latest_agent_run(db, user_id)
    if not run:
        raise HTTPException(status_code=404, detail="No agent run found")
    return run


@app.get("/api/products")
def products():
    from agents.product_rag import ProductRetriever

    return ProductRetriever().products


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    user = _get_user(db, request.user_id)
    return answer_chat(db, user, request.message)


def _get_user(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
