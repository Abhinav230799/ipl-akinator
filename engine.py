import pandas as pd
from google import genai
import sys
import time

# --- CONFIG ---
API_KEY = "AIzaSyALKWE-kU4yMhTx0pQ8nlvJBbx3bK9MtH8"
client = genai.Client(api_key=API_KEY)

class AIOracle:
    def __init__(self, csv_path):
        self.df = pd.read_csv(csv_path)
        self.all_names = self.df['player_name'].tolist()
        self.history = []
        # Fallback list: Stable models first
        self.models = ['gemini-2.5-flash', 'gemini-3-flash', 'gemini-3-flash-preview']
        self.current_model_idx = 0

    def call_ai_with_backoff(self, prompt):
        """Exponential backoff: 5s, 10s, 20s... and switches models if stuck."""
        wait_time = 5
        max_retries = 4

        for i in range(max_retries):
            model = self.models[self.current_model_idx]
            try:
                response = client.models.generate_content(model=model, contents=prompt)
                return response.text.strip()
            except Exception as e:
                if "503" in str(e) or "429" in str(e):
                    print(f"⏳ {model} busy. Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                    wait_time *= 2  # Double the wait time
                    
                    # If it's the 3rd fail, switch to a different model in the list
                    if i == 2 and self.current_model_idx < len(self.models) - 1:
                        self.current_model_idx += 1
                        print(f"🔄 Switching to fallback model: {self.models[self.current_model_idx]}")
                else:
                    raise e
        return None

    def play(self):
        print("\n🏏 THE UNBREAKABLE ORACLE")
        for q_num in range(1, 21):
            prompt = f"IPL Akinator. Candidates: {self.all_names[:50]}... History: {self.history}. Ask 1 question or GUESS."
            
            output = self.call_ai_with_backoff(prompt)
            if not output:
                print("❌ Servers are heavily overloaded. Please try again in 10 minutes.")
                break

            if "GUESS:" in output:
                # ... (guessing logic)
                pass

            print(f"\nQ{q_num}: {output}")
            ans = input("(y/n/maybe): ").lower()
            self.history.append((output, ans))

if __name__ == "__main__":
    game = AIOracle('ipl_players_dataset.csv')
    game.play()