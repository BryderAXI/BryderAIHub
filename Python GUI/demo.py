"""
Simple command-line demo of the document classifier.
Shows the workflow without requiring GUI libraries.
"""
import os
import logging
from src.config_manager import ConfigManager
from src.file_manager import FileManager

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def print_header():
    """Print application header."""
    print("\n" + "=" * 60)
    print("DOCUMENT CLASSIFIER - CLI Demo".center(60))
    print("=" * 60 + "\n")


def print_menu():
    """Print main menu."""
    print("\n📁 MAIN MENU")
    print("-" * 60)
    print("1. Production Environment")
    print("2. HR Environment")
    print("3. Exit")
    print("-" * 60)


def demo_environment(env_name: str, env_key: str):
    """
    Demo workflow for an environment.
    
    Args:
        env_name: Display name of environment
        env_key: Configuration key
    """
    print(f"\n{'=' * 60}")
    print(f"{env_name.upper()} ENVIRONMENT".center(60))
    print(f"{'=' * 60}\n")
    
    config_manager = ConfigManager()
    file_manager = FileManager()
    
    # Get Azure config
    azure_config = config_manager.get_azure_config(env_key)
    if not azure_config or not azure_config.get("function_url"):
        print(f"⚠️  Azure backend not configured for {env_name}")
        print(f"   Please update config/config.yaml with your Azure Function URL and API key")
        return
    
    print(f"✓ Azure Function configured: {azure_config['function_url'][:50]}...")
    
    # Get supported formats
    supported_formats = config_manager.get_app_config("supported_formats") or [".pdf"]
    print(f"✓ Supported formats: {', '.join(supported_formats)}")
    
    print("\n📂 FILE SELECTION")
    print("-" * 60)
    folder = input("Enter folder path containing documents (or press Enter to skip): ").strip()
    
    if not folder:
        print("Skipped file selection")
        return
    
    if not os.path.isdir(folder):
        print(f"❌ Folder not found: {folder}")
        return
    
    files = file_manager.get_supported_files(folder, supported_formats)
    
    if not files:
        print(f"❌ No supported files found in {folder}")
        return
    
    print(f"\n✓ Found {len(files)} file(s):")
    for i, f in enumerate(files, 1):
        print(f"  {i}. {os.path.basename(f)}")
    
    print("\n📋 WORKFLOW DEMONSTRATION")
    print("-" * 60)
    print("In the full application, you would:")
    print("  1. Select files from the list above")
    print("  2. Click 'Classify Selected'")
    print("  3. Each file would be sent to your Azure Function")
    print("  4. Files would be automatically renamed with their classification")
    print("\nExample:")
    print("  document.pdf → document_[INVOICE].pdf")
    print("  receipt.pdf  → receipt_[EXPENSE].pdf")
    
    print("\n✓ Environment demo complete!")


def main():
    """Run the CLI demo."""
    print_header()
    print("Welcome to Document Classifier!")
    print("\nThis is a demonstration of the application workflow.")
    print("The full GUI version requires tkinter to be installed.")
    print("\nLet's explore what you can do:\n")
    
    while True:
        print_menu()
        choice = input("Select an option (1-3): ").strip()
        
        if choice == "1":
            demo_environment("Production", "production")
        elif choice == "2":
            demo_environment("HR", "hr")
        elif choice == "3":
            print("\n👋 Goodbye!\n")
            break
        else:
            print("❌ Invalid option. Please try again.")


if __name__ == "__main__":
    main()
