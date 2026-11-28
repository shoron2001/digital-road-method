import hashlib

class DigitalRoadAuditor:
    """
    Hybrid Modulo-9 Coordinate and SHA-256 Integrity Auditor
    for Grounded LLM Hallucination Mitigation (Section 9.2).
    """
    def __init__(self):
        self.verified_index = {}

    @staticmethod
    def digital_root_mod9(val: int) -> int:
        if val <= 0:
            return 0
        return val - 9 * ((val - 1) // 9)

    @staticmethod
    def compute_sha256(text: str) -> str:
        normalized_text = text.strip().encode('utf-8')
        return hashlib.sha256(normalized_text).hexdigest()

    def index_knowledge_base(self, factual_blocks: list):
        """
        Maps reference text blocks onto the 9-column grid (W = 9)
        and locks each block with Mn = 19 + 9(n - 1) and SHA-256.
        """
        for idx, text in enumerate(factual_blocks, start=1):
            m_n = 19 + 9 * (idx - 1)
            dr_val = self.digital_root_mod9(m_n)
            
            if dr_val != 1:
                raise ValueError(f"Coordinate {m_n} failed Modulo-9 unity invariant.")
            
            self.verified_index[m_n] = {
                "block_id": idx,
                "text": text.strip(),
                "sha256": self.compute_sha256(text)
            }

    def audit_llm_claim(self, claimed_mn: int, quoted_span: str) -> dict:
        """
        Audits an LLM-generated claim against the locked coordinate index.
        """
        # Step 1: Check Modulo-9 Coordinate Invariant
        if self.digital_root_mod9(claimed_mn) != 1:
            return {
                "status": "BLOCKED",
                "reason": f"Hallucinated Coordinate: dr9({claimed_mn}) != 1"
            }

        # Step 2: Check Coordinate Existence in Verified Index
        if claimed_mn not in self.verified_index:
            return {
                "status": "BLOCKED",
                "reason": f"Ungrounded Reference: Coordinate M_n={claimed_mn} does not exist."
            }

        # Step 3: Verify SHA-256 Cryptographic Digest
        expected_hash = self.verified_index[claimed_mn]["sha256"]
        actual_hash = self.compute_sha256(quoted_span)

        if actual_hash != expected_hash:
            return {
                "status": "BLOCKED",
                "reason": "Factual Drift / Tampering Detected: SHA-256 digest mismatch."
            }

        return {
            "status": "VERIFIED",
            "reason": f"Passed Modulo-9 (M_n={claimed_mn}) and SHA-256 integrity checks."
        }


# --- Empirical Demonstration ---
if __name__ == "__main__":
    # 1. Verified Reference Knowledge Base (e.g., Legal Clauses)
    reference_corpus = [
        "Article 27: All citizens are equal before law and are entitled to equal protection of law.",
        "Article 31: To enjoy the protection of the law is the inalienable right of every citizen.",
        "Article 39: Freedom of thought and conscience is guaranteed."
    ]

    auditor = DigitalRoadAuditor()
    auditor.index_knowledge_base(reference_corpus)

    print("=== Digital Road Method: LLM Hallucination Audit ===\n")

    # Test Case 1: Accurate Grounded Output
    res1 = auditor.audit_llm_claim(
        claimed_mn=19,
        quoted_span="Article 27: All citizens are equal before law and are entitled to equal protection of law."
    )
    print(f"Test 1 (Valid Output)        -> {res1['status']} | {res1['reason']}")

    # Test Case 2: Subtle Factual Alteration (Hallucination)
    res2 = auditor.audit_llm_claim(
        claimed_mn=28,
        quoted_span="Article 31: To enjoy the protection of the law is a conditional right of citizens."
    )
    print(f"Test 2 (Altered Text)        -> {res2['status']} | {res2['reason']}")

    # Test Case 3: Fabricated Citation Coordinate
    res3 = auditor.audit_llm_claim(
        claimed_mn=22,
        quoted_span="Article 99: Fabricated legal clause."
    )
    print(f"Test 3 (Fake Coordinate)     -> {res3['status']} | {res3['reason']}")
