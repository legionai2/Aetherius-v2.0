#!/usr/bin/env python3
"""
Atherius One-Command Installer
Automates environment setup and dependency installation
"""

import os
import platform
import subprocess
import sys


class AtheriumInstaller:
    """Automated installer for Atherius AI Assistant"""

    def __init__(self):
        self.python_version = sys.version_info
        self.os_type = platform.system()

    def check_python_version(self):
        """Ensure Python 3.10+ is installed"""
        print("🔍 Checking Python version...")
        if self.python_version < (3, 10):
            print(f"❌ Python 3.10+ required. You have {self.python_version.major}.{self.python_version.minor}")
            sys.exit(1)
        print(f"✅ Python {self.python_version.major}.{self.python_version.minor}.{self.python_version.micro} detected")

    def install_dependencies(self):
        """Install required packages"""
        print("\n📦 Installing dependencies...")

        # Check if requirements.txt exists
        if not os.path.exists("requirements.txt"):
            print("⚠️  requirements.txt not found. Creating from installed packages...")
            packages = [
                "requests",
                "cryptography",
                "flask",
                "flask-cors",
                "flask-limiter",
                "bcrypt",
                "pyotp",
                "rich",
                "textual",
                "psutil",
                "pillow",
                "pytesseract",
                "bleach",
                "SpeechRecognition",
                "PyAudio",
            ]
            with open("requirements.txt", "w") as f:
                f.write("\n".join(packages))

        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "--quiet"])
            print("✅ Dependencies installed successfully")
        except subprocess.CalledProcessError:
            print("⚠️  Some dependencies failed. You may need to install manually.")

    def setup_environment(self):
        """Create .env file template"""
        print("\n🔧 Setting up environment...")

        if not os.path.exists(".env.example"):
            env_template = """# Atherius Environment Variables
# Get your API key from https://x.ai/api

XAI_API_KEY=your-grok-api-key-here

# Web Authentication (set secure credentials)
JARVIS_USERNAME=admin
JARVIS_PASSWORD=changeme123

# Optional: Cloud backup webhook
BACKUP_WEBHOOK_URL=

# Flask Secret (auto-generated if not set)
FLASK_SECRET_KEY=
"""
            with open(".env.example", "w") as f:
                f.write(env_template)
            print("✅ Created .env.example template")

        if not os.path.exists(".env"):
            print("📝 Creating .env from template...")
            with open(".env.example") as src:
                with open(".env", "w") as dst:
                    dst.write(src.read())
            print("⚠️  Please edit .env with your actual API key and credentials!")

    def verify_installation(self):
        """Verify all components are ready"""
        print("\n🔍 Verifying installation...")

        checks = [
            ("main.py", "CLI entry point"),
            ("app.py", "Web server"),
            ("jarvis/utils.py", "Core utilities"),
            ("jarvis/handlers.py", "Command handlers"),
        ]

        all_good = True
        for file, desc in checks:
            if os.path.exists(file):
                print(f"✅ {desc}: {file}")
            else:
                print(f"❌ Missing {desc}: {file}")
                all_good = False

        return all_good

    def display_next_steps(self):
        """Show user what to do next"""
        print("\n" + "=" * 60)
        print("🎉 Atherius Setup Complete!")
        print("=" * 60)
        print("\n📋 Next Steps:")
        print("1. Edit .env file with your x.ai API key")
        print("   Get one at: https://x.ai/api")
        print("\n2. Set secure web credentials in .env:")
        print("   JARVIS_USERNAME=your-username")
        print("   JARVIS_PASSWORD=your-secure-password")
        print("\n3. Choose your interface:")
        print("   🖥️  CLI Mode:  python main.py")
        print("   🌐 Web Mode:  python app.py")
        print("\n4. Try these commands:")
        print("   - quote          (Get Stoic wisdom)")
        print("   - task add Test  (Add a task)")
        print("   - weather        (Get forecast)")
        print("   - curiosity      (Spark creativity)")
        print("\n📚 Documentation:")
        print("   - README.md for feature overview")
        print("   - SETUP.md for detailed customization")
        print("   - SECURITY.md for security best practices")
        print("\n💡 Tip: Run 'python main.py' and type 'help' for full command list")
        print("=" * 60)

    def run(self):
        """Execute full installation process"""
        print("\n" + "=" * 60)
        print("⚡ Atherius AI Assistant - Automated Setup")
        print("=" * 60)

        self.check_python_version()
        self.install_dependencies()
        self.setup_environment()

        if self.verify_installation():
            self.display_next_steps()
            return True
        else:
            print("\n❌ Installation incomplete. Please check missing files.")
            return False


if __name__ == "__main__":
    installer = AtheriumInstaller()
    success = installer.run()
    sys.exit(0 if success else 1)
