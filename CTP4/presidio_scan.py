"""CTP 4 - Exercise 1b: find and redact PII in support_tickets.csv with Microsoft Presidio.
Student: Selim Abouleila
Run from CTP4:  python presidio_scan.py
"""
import pandas as pd
from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_analyzer.predefined_recognizers import PhoneRecognizer
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

# 1. Small English model (fits 8 GB laptops)
nlp = NlpEngineProvider(nlp_configuration={
    "nlp_engine_name": "spacy",
    "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}],
}).create_engine()
analyzer = AnalyzerEngine(nlp_engine=nlp, supported_languages=["en"])

# TODO 2: add Belgian (BE) and Spanish (ES) phone numbers
analyzer.registry.add_recognizer(PhoneRecognizer(supported_regions=["BE", "ES"]))
anonymizer = AnonymizerEngine()

# TODO 4: tune entities per column
# - message: drop DATE_TIME (it falsely matched order numbers and IBAN/phone digits)
# - agent_notes: keep DATE_TIME (catches birth dates like 1949-05-28) and PERSON
COLUMN_ENTITIES = {
    "message": ["PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "IBAN_CODE", "CREDIT_CARD", "LOCATION"],
    "agent_notes": ["DATE_TIME", "PERSON"],
}

df = pd.read_csv("../shopfast-kit/data/support_tickets.csv", dtype=str).fillna("")

hits = []
redacted_messages = []
redacted_notes = []

operators = {
    "DEFAULT": OperatorConfig("replace", {"new_value": "<PII>"}),
    "PERSON": OperatorConfig("replace", {"new_value": "<PERSON>"}),
    "EMAIL_ADDRESS": OperatorConfig("replace", {"new_value": "<EMAIL_ADDRESS>"}),
    "PHONE_NUMBER": OperatorConfig("replace", {"new_value": "<PHONE_NUMBER>"}),
    "IBAN_CODE": OperatorConfig("replace", {"new_value": "<IBAN_CODE>"}),
    "CREDIT_CARD": OperatorConfig("replace", {"new_value": "<CREDIT_CARD>"}),
    "LOCATION": OperatorConfig("replace", {"new_value": "<LOCATION>"}),
    "DATE_TIME": OperatorConfig("replace", {"new_value": "<DATE_TIME>"}),
}

for _, row in df.iterrows():
    for col, bucket in [("message", redacted_messages), ("agent_notes", redacted_notes)]:
        text = row[col]
        results = analyzer.analyze(
            text=text,
            language="en",
            entities=COLUMN_ENTITIES[col],
            score_threshold=0.4,
        )
        for r in results:
            hits.append({
                "ticket_id": row["ticket_id"],
                "column": col,
                "entity": r.entity_type,
                "text": text[r.start:r.end],
                "score": round(r.score, 2),
            })
        # TODO 5: redact findings with AnonymizerEngine
        redacted = anonymizer.anonymize(text=text, analyzer_results=results, operators=operators)
        bucket.append(redacted.text)

hits_df = pd.DataFrame(hits)
hits_df.to_csv("pii_findings.csv", index=False)
print("=== Tuned PII findings per column & entity ===")
print(hits_df.groupby(["column", "entity"]).size().to_string())

out_df = df.copy()
out_df["message"] = redacted_messages
out_df["agent_notes"] = redacted_notes
out_df.to_csv("support_tickets_redacted.csv", index=False)
print(f"\nSaved support_tickets_redacted.csv ({len(out_df)} rows).")
