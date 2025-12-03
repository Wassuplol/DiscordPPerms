"""
Configuration Management for Discord Channel Permission Manager
Handles all configuration settings for the application
"""
import json
import os
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration class"""
    
    def __init__(self):
        self.discord_token = self._get_discord_token()
        self.flask_secret_key = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
        self.host = os.getenv('HOST', '127.0.0.1')
        self.port = int(os.getenv('PORT', '5000'))
        self.debug = os.getenv('DEBUG', 'False').lower() == 'true'
        self.database_path = os.getenv('DATABASE_PATH', 'permissions.db')
        self.log_level = os.getenv('LOG_LEVEL', 'INFO')
        # Evaluate the expression if it's a string with math, otherwise use the value directly
        max_content_length_str = os.getenv('MAX_CONTENT_LENGTH', '16777216')  # 16MB in bytes
        try:
            # If it's an expression like '16 * 1024 * 1024', evaluate it
            if '*' in max_content_length_str:
                self.max_content_length = eval(max_content_length_str)
            else:
                self.max_content_length = int(max_content_length_str)
        except:
            self.max_content_length = 16777216  # 16MB default
        
    def _get_discord_token(self) -> Optional[str]:
        """Get Discord bot token from environment or config file"""
        # First try environment variable
        token = os.getenv('DISCORD_TOKEN')
        if token:
            return token
            
        # Then try config file
        config_path = 'config.json'
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    config_data = json.load(f)
                    return config_data.get('discord_token')
            except (json.JSONDecodeError, KeyError):
                pass
                
        # Finally try .env file specifically for token
        token = os.getenv('DISCORD_BOT_TOKEN')
        return token
    
    def is_configured(self) -> bool:
        """Check if the basic configuration is complete"""
        return bool(self.discord_token)
    
    def save_config(self, config_data: Dict[str, Any], filepath: str = 'config.json'):
        """Save configuration to a JSON file"""
        with open(filepath, 'w') as f:
            json.dump(config_data, f, indent=2)
    
    def load_config(self, filepath: str = 'config.json') -> Dict[str, Any]:
        """Load configuration from a JSON file"""
        if not os.path.exists(filepath):
            return {}
        
        with open(filepath, 'r') as f:
            return json.load(f)
    
    def get_flask_config(self) -> Dict[str, Any]:
        """Get Flask-specific configuration"""
        return {
            'SECRET_KEY': self.flask_secret_key,
            'MAX_CONTENT_LENGTH': self.max_content_length,
        }


# Global config instance
config = Config()