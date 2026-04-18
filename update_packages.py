import subprocess
import sys

def update_packages():
    print("🚀 Starting Pip Package Updater...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("\n✅ All packages updated successfully!")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error updating packages: {e}")
    except FileNotFoundError:
        print("\n❌ requirements.txt not found!")

if __name__ == "__main__":
    update_packages()
