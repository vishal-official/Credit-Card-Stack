from cardstack.core.database import SessionLocal, init_db
from cardstack.services.card_service import CardService
from cardstack.services.optimization_service import OptimizationService
import os

def test_initialization():
    # Use a test DB
    os.environ["DATABASE_URL"] = "sqlite:///test_cardstack.db"
    init_db()
    
    db = SessionLocal()
    card_service = CardService(db)
    opt_service = OptimizationService(db)
    
    # Add a dummy card
    card = card_service.add_card(name="Test Card", issuer="Test Issuer", base_reward_rate=2.0)
    assert card.id is not None
    
    # Check recommendation
    rec = opt_service.recommend_card(1000, "Dining")
    assert rec.card_name == "Test Card"
    assert rec.expected_rewards == 20.0
    
    db.close()
    if os.path.exists("test_cardstack.db"):
        os.remove("test_cardstack.db")
    print("Basic initialization test passed!")

if __name__ == "__main__":
    test_initialization()
