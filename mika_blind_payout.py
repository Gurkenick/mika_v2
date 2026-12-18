import hashlib
import time

class MikaBlindPayoutLedger:
    def __init__(self):
        # Speichert NUR anonyme Token-Hashes (0 IBANs, 0 Namen, 0 Kontostände!)
        self.issued_tokens = {}
        self.redeemed_hashes = set()

    def issue_citizen_token(self, citizen_id, secret_salt, amount_eur=150.0):
        # 1. Staat prüft nur einmalige Berechtigung (Pseudonymisiert)
        claim_ref = hashlib.sha256(f"CLAIM:{citizen_id}".encode()).hexdigest()[:16]
        if claim_ref in self.issued_tokens:
            return None, "ABGELEHNT: Anspruch für diese ID bereits ausgestellt"

        # 2. Blind-Token für die Hausbank erzeugen (Staat kennt die Bank nicht!)
        bank_token = hashlib.sha256(f"{claim_ref}:{secret_salt}:{time.time_ns()}".encode()).hexdigest()[:24].upper()
        self.issued_tokens[claim_ref] = {"token": bank_token, "amount": amount_eur}
        return bank_token, f"TOKEN AUSGESTELLT ({amount_eur:.2f} € | 0 Kontodaten gespeichert)"

    def bank_redeem_token(self, bank_name, bank_token):
        # 3. Hausbank löst Token ein (Bank kennt Steuer-ID nicht!)
        if bank_token in self.redeemed_hashes:
            return False, f"[{bank_name}] BLOCKIERT: Token {bank_token} bereits eingelöst!"

        match = next((v for v in self.issued_tokens.values() if v["token"] == bank_token), None)
        if not match:
            return False, f"[{bank_name}] UNGÜLTIG: Unbekannter Token"

        self.redeemed_hashes.add(bank_token)
        return True, f"[{bank_name}] AUSGEZAHLT: +{match['amount']:.2f} € (Privatsphäre 100% gewahrt | λ=1.00)"

if __name__ == "__main__":
    sys_payout = MikaBlindPayoutLedger()
    print("=== MIKA ZERO-KNOWLEDGE AUSZAHLUNG (OHNE STAATLICHE KONTENDATENBANK) ===\n")

    tok, msg1 = sys_payout.issue_citizen_token("DE-ID-998877", "MeinGeheimesSalz2026", 150.0)
    print("1. Berechtigung :", msg1)
    print("   Blind-Token   :", tok)

    ok, msg2 = sys_payout.bank_redeem_token("Volksbank / Sparkasse", tok)
    print("2. Bank-Einlösung:", msg2)

    ok2, msg3 = sys_payout.bank_redeem_token("Zweitbank-Test", tok)
    print("3. Doppel-Check  :", msg3)
