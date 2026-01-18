from fastapi import FastAPI, Depends, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from cardstack.core.database import SessionLocal, init_db
from cardstack.services.card_service import CardService
from cardstack.services.transaction_service import TransactionService
from cardstack.services.optimization_service import OptimizationService
from cardstack.services.family_service import FamilyService
from cardstack.services.milestone_service import MilestoneService
from cardstack.services.statement_parser import StatementParser
from cardstack.agent.agent_core import CardStackAgent
from sqlalchemy.orm import Session
from pydantic import BaseModel
import os
import shutil
from tempfile import NamedTemporaryFile
from pathlib import Path

app = FastAPI(title="CardStack API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB on start
@app.on_event("startup")
def startup():
    init_db()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/api/cards")
def get_cards(db: Session = Depends(get_db)):
    service = CardService(db)
    cards = service.list_cards()
    return [{"id": c.id, "name": c.name, "issuer": c.issuer, "limit": c.credit_limit, "rate": c.base_reward_rate} for c in cards]

class CardCreate(BaseModel):
    name: str
    issuer: str
    limit: float
    rate: float

@app.post("/api/cards")
def create_card(card: CardCreate, db: Session = Depends(get_db)):
    service = CardService(db)
    new_card = service.add_card(card.name, card.issuer, credit_limit=card.limit, base_reward_rate=card.rate)
    return {"id": new_card.id, "name": new_card.name}

@app.delete("/api/cards/{card_id}")
def delete_card(card_id: int, db: Session = Depends(get_db)):
    service = CardService(db)
    service.remove_card(card_id)
    return {"status": "success"}

@app.get("/api/spending")
def get_spending(db: Session = Depends(get_db)):
    service = TransactionService(db)
    return service.get_spending_by_category()

@app.get("/api/optimize")
def optimize(amount: float, category: str, db: Session = Depends(get_db)):
    service = OptimizationService(db)
    rec = service.recommend_card(amount, category)
    if not rec:
        return {"error": "No cards found"}
    return {
        "card_name": rec.card_name,
        "rewards": rec.expected_rewards,
        "reasoning": rec.reasoning,
        "rate": rec.effective_rate
    }

class ChatRequest(BaseModel):
    query: str

@app.post("/api/chat")
def chat(request: ChatRequest):
    # Note: Agent manages its own session/tool connections
    agent = CardStackAgent()
    response = agent.chat_query(request.query)
    return {"response": response}

@app.get("/api/milestones")
def get_milestones(db: Session = Depends(get_db)):
    m_service = MilestoneService(db)
    card_service = CardService(db)
    cards = card_service.list_cards()
    all_milestones = []
    for c in cards:
        progress = m_service.get_milestone_progress(c.id)
        for p in progress:
            m = p["milestone"]
            all_milestones.append({
                "card_name": c.name,
                "desc": m.reward_description,
                "progress": p["progress_pct"],
                "remaining": p["remaining"]
            })
    return all_milestones

@app.post("/api/upload")
async def upload_statement(card_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    parser = StatementParser()
    trans_service = TransactionService(db)
    
    suffix = Path(file.filename).suffix
    with NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    try:
        if suffix.lower() == ".csv":
            # Default col_map for common statements, should ideally be configurable
            col_map = {"date": "Date", "merchant": "Description", "amount": "Amount"}
            transactions = parser.parse_csv(tmp_path, card_id, col_map)
        elif suffix.lower() == ".pdf":
            transactions = parser.parse_pdf(tmp_path, card_id)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")

        # Save to DB
        for t in transactions:
            trans_service.add_transaction(
                t["card_id"], t["date"], t["merchant"], t["amount"], t["category"]
            )
        
        return {"status": "success", "count": len(transactions)}
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
