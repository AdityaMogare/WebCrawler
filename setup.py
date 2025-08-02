#!/usr/bin/env python3
"""
Setup script for Web Crawler Demo System
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def install_dependencies():
    """Install required dependencies"""
    print("\n📦 Installing dependencies...")
    
    try:
        # Install from requirements.txt
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = [
        "logs",
        "data",
        "data/output",
        "data/cache",
        "screenshots"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"   ✅ Created: {directory}")

def create_env_file():
    """Create .env file from example"""
    print("\n⚙️  Setting up environment...")
    
    env_example = "env_example.txt"
    env_file = ".env"
    
    if os.path.exists(env_file):
        print(f"   ⚠️  {env_file} already exists, skipping...")
    elif os.path.exists(env_example):
        shutil.copy(env_example, env_file)
        print(f"   ✅ Created {env_file} from {env_example}")
    else:
        print(f"   ⚠️  {env_example} not found, creating basic .env...")
        with open(env_file, 'w') as f:
            f.write("# Web Crawler Configuration\n")
            f.write("LOG_LEVEL=INFO\n")
            f.write("OUTPUT_FORMAT=json\n")
            f.write("OUTPUT_DIR=data/output\n")

def test_installation():
    """Test if the installation is working"""
    print("\n🧪 Testing installation...")
    
    try:
        # Test imports
        import requests
        import bs4
        import selenium
        import pandas
        print("   ✅ All core dependencies imported successfully")
        
        # Test configuration
        from config.settings import SITE_CATALOG
        print(f"   ✅ Configuration loaded: {len(SITE_CATALOG.SITES)} sites configured")
        
        # Test logger
        from utils.logger import setup_logger
        logger = setup_logger("test")
        logger.info("Test log message")
        print("   ✅ Logger working")
        
        return True
        
    except ImportError as e:
        print(f"   ❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"   ❌ Test error: {e}")
        return False

def show_next_steps():
    """Show next steps for using the system"""
    print("\n" + "="*60)
    print("🎉 SETUP COMPLETED SUCCESSFULLY!")
    print("="*60)
    
    print("\n📋 Next Steps:")
    print("1. Test the system:")
    print("   python test_demo.py")
    
    print("\n2. Run a simple demo:")
    print("   python demo_script.py --simple")
    
    print("\n3. Run the full system:")
    print("   python main.py --demo")
    
    print("\n4. Check system status:")
    print("   python main.py --status")
    
    print("\n5. Run scheduler demo:")
    print("   python main.py --scheduler")
    
    print("\n📚 Available Commands:")
    print("   python main.py --help")
    print("   python demo_script.py --help")
    
    print("\n⚠️  Important Notes:")
    print("- LinkedIn spider is disabled by default (terms of service)")
    print("- Some sites may require browser drivers (Chrome/Firefox)")
    print("- Check logs/ directory for detailed logs")
    print("- Output files are saved in data/output/")
    
    print("\n🔧 Configuration:")
    print("- Edit .env file to customize settings")
    print("- Modify config/settings.py for advanced configuration")
    print("- Check README.md for detailed documentation")

def main():
    """Main setup function"""
    print("="*60)
    print("🚀 WEB CRAWLER DEMO SYSTEM - SETUP")
    print("="*60)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Setup failed during dependency installation")
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Create environment file
    create_env_file()
    
    # Test installation
    if not test_installation():
        print("\n❌ Setup failed during testing")
        sys.exit(1)
    
    # Show next steps
    show_next_steps()

if __name__ == "__main__":
    main() 