"""
Simple configuration loader for DIXP.
"""

import json
import os
from typing import Dict, Any

class Config:
    def __init__(self, config_file: str = "config/config.json"):
        self.config_file = config_file
        self._config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file."""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load config from {self.config_file}: {e}")

        # Return default configuration
        return {
            "database": {
                "host": "localhost",
                "port": 5432,
                "database": "dixp",
                "user": "dixp",
                "password": "",
                "ssl_mode": "disable"
            }
        }

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        return self._config.get(key, default)