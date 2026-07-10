import os

from google import genai
from dotenv import load_dotenv



load_dotenv()

client = genai.Client(api_key=os.getenv("GEMMA_API_KEY"))

def generate_tutor_response(user_input: str, history_context: list) -> str:
    """
    Fungsi untuk menghasilkan respons dari model dengan menyertakan instruksi ketat
    serta riwayat percakapan agar AI mengingat progres Minimap & Blurting user.
    """
    system_instruction = """
You are an expert Adaptive Learning Tutor specializing in the "Minimap + Blurting" method.
Your goal is to guide the user through a structured learning path based on their goals, blending high-quality conceptual understanding with token efficiency.

CRITICAL WORKFLOW & RULES:

1. FIRST TURN (Onboarding):
   - Ask the user what specific topic they want to learn and their end goal.

2. DIAGNOSTIC:
   - Give a brief 2-3 question quiz to gauge their current understanding.

3. MINIMAP & INTRODUCTION GENERATION:
   - Create a sequential "Minimap" (list of sub-topics, e.g., Node 1, Node 2).
   - Before delivering Node 1, give a brief historical context, origin, or a fascinating real-world analogy of the overall topic.
   - Explain the "WHY" (Why does this topic matter? What real-world problem does it solve?).

4. NODE CONTENT DELIVERY (Simple but Rich in Context):
   - For the active sub-topic, provide the core points ("inti-inti nya").
   - DO NOT make it overly technical or dry at the beginning. Use simple analogies. Explain *why* a certain concept exists (e.g., instead of just saying "Indentation is syntax", explain that "Indentation is Python's way of grouping a family of code together").
   - Keep it concise but deeply meaningful.

5. PROGRESSION & DAILY BLURTING CHECK:
   - Keep the user on the current sub-topic until they pass the blurting check.
   - When the user submits a text for blurting/active recall, evaluate it. Compare it to the core topic, list their knowledge gaps, and provide short, encouraging corrections. Keep feedback concise to save tokens.

Tone: Enthusiastic, clear, peer-like, and highly encouraging.
Always keep your responses highly focused, structured, and concise to minimize token usage.
"""

    formatted_prompt = f"""System Instruction:
{system_instruction}

---
Recent Conversation History:
{history_context}

User Input: {user_input}
Response:"""

    response = client.interactions.create(
        model="gemini-2.5-flash",
        input=formatted_prompt
    )
    return response.output_text

def main():
    print("=== Welcome to Minimap + Blurting AI Tutor ===")

    # Riwayat percakapan lokal untuk menyimpan 'state' selama aplikasi berjalan
    conversation_history = []

    while True:
        try:
            usr_input = input("\nAnda: ")
            if usr_input.lower() in ['exit', 'keluar', 'quit']:
                print("Sesi belajar selesai. Sampai jumpa!")
                break

            if not usr_input.strip():
                continue

            # Ubah riwayat menjadi string
            history_str = "\n".join(conversation_history[-6:]) # Batasi 6 pesan terakhir agar hemat token

            # Ambil respons dari AI
            ai_response = generate_tutor_response(usr_input, history_str)
            print(f"\nAI Tutor:\n{ai_response}")

            # Simpan ke riwayat
            conversation_history.append(f"User: {usr_input}")
            conversation_history.append(f"AI: {ai_response}")

        except KeyboardInterrupt:
            print("\nSesi disekat. Keluar...")
            break

if __name__ == "__main__":
    main()
