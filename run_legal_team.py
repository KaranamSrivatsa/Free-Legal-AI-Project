import os
import subprocess
import sys

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def main():
    while True:
        clear_screen()
        print("="*50)
        print("⚖️  WELCOME TO THE AI LEGAL AGENT TEAM MASTER LAUNCHER")
        print("="*50)
        print("\nWhich version would you like to run?\n")
        print("1) [FREE] Groq + Qdrant Cloud + FastEmbed (Recommended)")
        print("   - Uses: Llama 3.1 / 3.3")
        print("   - Cost: $0.00")
        
        print("\n2) [PRO] OpenAI GPT-4o-mini + Qdrant")
        print("   - Uses: GPT-4o-mini")
        print("   - Cost: ~$0.01 per document")
        
        print("\n3) [LEGACY] Gemini Version")
        print("   - Requires: Google Gemini API Key")
        
        print("\n4) Check Dependencies")
        print("q) Exit")
        
        choice = input("\nSelect an option (1-4 or q): ").strip().lower()

        if choice == '1':
            print("\n🚀 Launching FREE Legal Agent...")
            subprocess.run(["streamlit", "run", "simple_free_legal_agent.py"])
        elif choice == '2':
            print("\n🚀 Launching PRO (OpenAI) Legal Agent...")
            subprocess.run(["streamlit", "run", "working_legal_agent.py"])
        elif choice == '3':
            print("\n🚀 Launching ORIGINAL Legal Agent...")
            subprocess.run(["streamlit", "run", "legal_agent_team.py"])
        elif choice == '4':
            print("\n📦 Updating dependencies...")
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            input("\nPress Enter to return to menu...")
        elif choice == 'q':
            print("Goodbye! ⚖️")
            break
        else:
            print("Invalid choice, please try again.")
            input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()
