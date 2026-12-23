from pydantic_ai import Agent
from dotenv import load_dotenv
import time
from datetime import datetime

load_dotenv()

agent = Agent("groq:openai/gpt-oss-120b")


# Run it (press the Stop button in Colab to stop an infinite loop):
if __name__ == "__main__":
    print("Agent started. Press Ctrl+C to stop.")
    try:
        while True:
            result = agent.run_sync("Hi")
            print(f"[{datetime.now().strftime('%H:%M:%S')}] {result.output}")
            time.sleep(10)  # 5 minutes = 300 seconds
    except KeyboardInterrupt:
        print("\nStopped.")