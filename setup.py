#!/usr/bin/env python3
"""
Setup script for Discord Channel Permission Manager
This script helps set up the application and install dependencies
"""
import os
import sys
import subprocess
import json
from pathlib import Path


def print_header():
    """Print the setup header"""
    print("=" * 60)
    print("Discord Channel Permission Manager - Setup")
    print("=" * 60)
    print()


def check_python_version():
    """Check if Python 3.11+ is installed"""
    if sys.version_info < (3, 11):
        print(f"❌ Error: Python 3.11 or higher is required. You have {sys.version}")
        print("Please upgrade your Python version.")
        sys.exit(1)
    else:
        print(f"✅ Python version {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} is compatible")


def install_dependencies():
    """Install required Python dependencies"""
    print("\n📦 Installing dependencies...")
    
    try:
        # Install dependencies from requirements.txt
        result = subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Dependencies installed successfully")
        else:
            print(f"❌ Error installing dependencies: {result.stderr}")
            sys.exit(1)
    except Exception as e:
        print(f"❌ Error installing dependencies: {e}")
        sys.exit(1)


def create_config_file():
    """Create a sample config file if it doesn't exist"""
    config_path = Path("config.json")
    
    if not config_path.exists():
        print("\n📝 Creating config file...")
        
        sample_config = {
            "discord_token": "",
            "host": "127.0.0.1",
            "port": 5000,
            "debug": False,
            "log_level": "INFO"
        }
        
        with open(config_path, 'w') as f:
            json.dump(sample_config, f, indent=2)
        
        print("✅ Config file created: config.json")
    else:
        print("✅ Config file already exists")


def create_templates_directory():
    """Create the templates storage directory"""
    templates_dir = Path("templates_storage")
    
    if not templates_dir.exists():
        templates_dir.mkdir(exist_ok=True)
        print("✅ Templates directory created: templates_storage")
    else:
        print("✅ Templates directory already exists")


def create_env_file():
    """Create a .env file example"""
    env_path = Path(".env")
    
    if not env_path.exists():
        print("\n📝 Creating .env file...")
        
        env_content = """# Discord Channel Permission Manager Environment Variables
DISCORD_TOKEN=your_discord_bot_token_here
FLASK_SECRET_KEY=change_this_to_a_secure_random_string
HOST=127.0.0.1
PORT=5000
DEBUG=False
LOG_LEVEL=INFO
"""
        
        with open(env_path, 'w') as f:
            f.write(env_content)
        
        print("✅ .env file created")
    else:
        print("✅ .env file already exists")


def print_setup_complete():
    """Print setup completion message"""
    print("\n" + "=" * 60)
    print("✅ Setup completed successfully!")
    print("=" * 60)
    print("\n🚀 To start the application, run:")
    print("   python -m src.app")
    print("\n📋 Setup includes:")
    print("   • Dependencies installation")
    print("   • Configuration file creation")
    print("   • Templates directory setup")
    print("   • Environment file creation")
    print("\n🔐 Before starting:")
    print("   1. Get a Discord bot token from https://discord.com/developers/applications")
    print("   2. Add your token to config.json or .env file")
    print("   3. Invite the bot to your server with proper permissions")
    print("\n💡 The application will be available at http://localhost:5000")
    print("=" * 60)


def main():
    """Main setup function"""
    print_header()
    check_python_version()
    install_dependencies()
    create_config_file()
    create_templates_directory()
    create_env_file()
    print_setup_complete()


if __name__ == "__main__":
    main()