import fitz  # PyMuPDF
import json
import re
from langchain_ollama import OllamaLLM
from scrubber import scrub_data

# Temperature 0 ensures the model is predictable and sticks to the format
llm = OllamaLLM(model="llama3.2", temperature=0)

def process_resume(pdf_path, jd_text):
    # 1. Extraction & Scrubbing
    try:
        doc = fitz.open(pdf_path)
        # We limit the text to 8000 characters to prevent local LLM context overflow
        text = "".join([page.get_text() for page in doc])[:8000]
        safe_text = scrub_data(text)
    except Exception as e:
        return {"score": 0, "pros": f"Error reading PDF: {str(e)}", "analysis": {}}

    # 2. The Instruction (Prompt)
    prompt = f"""
    Act as a Technical Recruiter. Compare the Resume to the JD.
    JD: {jd_text}
    RESUME: {safe_text}
    
    RETURN ONLY A VALID JSON OBJECT. NO CONVERSATION.
    Use this exact structure:
    {{
    "score": 85,
    "pros": "Bullet points of strengths",
    "gaps": "Bullet points of missing skills",
    "email": "A professional feedback email for the candidate",
    "questions": ["Question 1", "Question 2", "Question 3"],
    "analysis": {{
        "Tech": {{"required": 10, "candidate": 7}},
        "Tools": {{"required": 10, "candidate": 5}},
        "Exp": {{"required": 10, "candidate": 6}},
        "Soft": {{"required": 10, "candidate": 8}},
        "Domain": {{"required": 10, "candidate": 4}}
    }}
    }}
    """

    try:
        # 3. Get the raw string from Ollama
        response = llm.invoke(prompt).strip()
        
        # DEBUG: You can check your Linux terminal to see the raw AI output
        print("\n--- RAW AI RESPONSE ---")
        print(response)
        print("--- END RAW RESPONSE ---\n")

        # 4. GREEDY JSON EXTRACTION
        # This fixes the 'Extra Data' error by finding the first { and the LAST }
        start_idx = response.find('{')
        end_idx = response.rfind('}') + 1
        
        if start_idx == -1 or end_idx == 0:
            raise ValueError("AI failed to produce a JSON block. Response was: " + response[:100])
            
        json_str = response[start_idx:end_idx]

        # 5. Sanitization (Removing line breaks inside the string that break JSON)
        json_str = json_str.replace('\n', ' ').replace('\r', ' ')
        
        # 6. Parse and Return
        data = json.loads(json_str, strict=False)
        
        # Safety check: Ensure 'analysis' exists for the Radar Chart
        if "analysis" not in data:
            data["analysis"] = {"Tech": {"required": 10, "candidate": 5}, "Tools": {"required": 10, "candidate": 5}, "Exp": {"required": 10, "candidate": 5}, "Soft": {"required": 10, "candidate": 5}, "Domain": {"required": 10, "candidate": 5}}
            
        return data

    except Exception as e:
        # Print the specific error to the terminal to help you debug on CachyOS
        print(f"PROCESSOR ERROR: {str(e)}")
        
        # Fallback dictionary to keep the Streamlit UI from crashing
        return {
            "score": 0,
            "pros": "Formatting Error Detected",
            "gaps": f"System couldn't parse the AI output. Technical detail: {str(e)}",
            "email": "Error generating email. Please retry.",
            "questions": ["Review profile manually."],
            "analysis": {"Tech": {"required": 10, "candidate": 0}, "Tools": {"required": 10, "candidate": 0}, "Exp": {"required": 10, "candidate": 0}, "Soft": {"required": 10, "candidate": 0}, "Domain": {"required": 10, "candidate": 0}}
        }