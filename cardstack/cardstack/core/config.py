import os
import toml
from pathlib import Path
from typing import Dict, Any

DEFAULT_CONFIG_PATH = Path.home() / ".cardstack" / "config.toml"

DEFAULT_CONFIG = {
    "general": {
        "data_dir": str(Path.home() / ".cardstack" / "data"),
        "currency": "INR",
        "default_credit_utilization_limit": 30
    },
    "agent": {
        "model": "gemini-1.5-pro",
        "temperature": 0.2
    },
    "optimization": {
        "prioritize_milestones": True,
        "max_credit_utilization": 30,
        "consider_fee_waiver": True
    },
    "categories": {
        "dining": ["restaurant", "zomato", "swiggy", "cafe"],
        "groceries": ["supermarket", "bigbasket", "grofers"],
        "travel": ["airline", "hotel", "uber", "ola"]
    },
    "notifications": {
        "milestone_warning_days": 30,
        "billing_reminder_days": 3
    }
}

class Config:
    def __init__(self, config_path: Path = DEFAULT_CONFIG_PATH):
        self.config_path = config_path
        self.settings = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        if not self.config_path.exists():
            return DEFAULT_CONFIG
        
        try:
            user_config = toml.load(self.config_path)
            # Merge with defaults
            merged = DEFAULT_CONFIG.copy()
            for key, value in user_config.items():
                if isinstance(value, dict) and key in merged:
                    merged[key].update(value)
                else:
                    merged[key] = value
            return merged
        except Exception as e:
            print(f"Error loading config: {e}. Using defaults.")
            return DEFAULT_CONFIG

    def get(self, key: str, default: Any = None) -> Any:
        parts = key.split(".")
        val = self.settings
        for part in parts:
            if isinstance(val, dict) and part in val:
                val = val[part]
            else:
                return default
        return val

# Global config instance
config = Config()
