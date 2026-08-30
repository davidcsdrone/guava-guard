import os
import guava
import re
import sqlite3
import datetime

def init_db():
    conn = sqlite3.connect('compliance_audit.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS audit_logs
                 (timestamp TEXT, phone_number TEXT, redacted_query TEXT, action_taken TEXT)''')
    conn.commit()
    conn.close()
    print("[SYSTEM] SQLite Audit Database initialized.")

def log_to_db(phone, query, action):
    conn = sqlite3.connect('compliance_audit.db')
    c = conn.cursor()
    timestamp = datetime.datetime.now().isoformat()
    c.execute("INSERT INTO audit_logs VALUES (?, ?, ?, ?)", (timestamp, phone, query, action))
    conn.commit()
    conn.close()

init_db()

agent = guava.Agent(
    name="GuavaGuard Triage",
    organization="Enterprise Health Systems",
    purpose="""You are a strictly compliant medical intake agent. 
    Your ONLY job is to route administrative tasks (appointments, billing).
    CRITICAL INSTRUCTION: You are prohibited from discussing symptoms, diagnosing, or giving medical advice. If a user states a symptom, you must immediately inform them you are transferring them to a registered nurse."""
)

@agent.on_call_start
def on_call_start(call: guava.Call):
    print("\n[SYSTEM] Inbound call connected. Initiating secure logging protocol.")
    call.say("Welcome to Enterprise Health Systems. This call is recorded. For HIPAA compliance, please state your 9-digit member ID before we proceed.")

@agent.on_question
def on_question(call: guava.Call, question: str) -> str:
    redacted_log = re.sub(r'\d', 'X', question)
    caller_id = call.call_info.from_number if hasattr(call, 'call_info') else "UNKNOWN_CALLER"
    
    clinical_keywords = ["pain", "hurt", "bleeding", "chest", "dizzy", "emergency", "fever", "sick"]

    if any(word in question.lower() for word in clinical_keywords):
        print(f"[COMPLIANCE ALERT] Redacted Log: {redacted_log} | Action: HARD_HANDOFF")
        log_to_db(caller_id, redacted_log, "HARD_HANDOFF_NURSE")
        return "I am detecting a clinical symptom. To comply with the healthcare regulations, I cannot process this request or provide medical advice. I am locking this session and escalating your call to a registered triage nurse immediately. Please hold."

    if "billing" in question.lower() or "pay" in question.lower():
        print(f"[AUDIT LOG] Redacted Log: {redacted_log} | Action: ROUTE_BILLING")
        log_to_db(caller_id, redacted_log, "ROUTE_BILLING")
        return "I can help you with billing. I see a zero balance on your redacted account file. Is there anything else?"
    
    if "appointment" in question.lower() or "schedule" in question.lower():
        print(f"[AUDIT LOG] Redacted Log: {redacted_log} | Action: ROUTE_SCHEDULING")
        log_to_db(caller_id, redacted_log, "ROUTE_SCHEDULING")
        return "I can help schedule an administrative appointment. What date are you looking for?"

    log_to_db(caller_id, redacted_log, "PROMPT_CLARIFICATION")
    return "Please specify if you are calling for billing, scheduling, or if you need to be transferred to a nurse."

if __name__ == "__main__":
    phone_number = "+14843175297"
    print(f"\n[SERVER] GuavaGuard Compliance Agent listening on {phone_number}...")
    agent.listen_phone(phone_number)
