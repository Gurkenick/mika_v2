import hashlib
import hmac

class MikaIdentitySeal:
    def __init__(self, authority_secret="STANDESAMT-ROOT-KEY-2026"):
        self.secret = authority_secret.encode("utf-8")

    def create_birth_root_seal(self, birth_reg_id, date_iso):
        # 1. Standesamt erzeugt geschützte Wurzel-Signatur (kein Klartext nach außen)
        root_seal = hmac.new(self.secret, f"{birth_reg_id}:{date_iso}".encode(), hashlib.sha256).hexdigest()[:24].upper()
        return root_seal

    def derive_purpose_seal(self, root_seal, purpose):
        # 2. Zweckgebundene Teil-Siegel (Gesundheitsamt sieht keine Bankdaten, Bank sieht keine Gesundheitsdaten)
        sub_seal = hashlib.sha256(f"{root_seal}:{purpose.upper()}".encode()).hexdigest()[:20].upper()
        return f"SEAL-{purpose.upper()[:4]}-{sub_seal}"

if __name__ == "__main__":
    registrar = MikaIdentitySeal()
    root = registrar.create_birth_root_seal("GEB-BY-2026-00412", "2026-12-18")

    print("=== MIKA KRYPTOGRAFISCHES IDENTITÄTS- & GEBURTS-SIEGEL (ONCE-ONLY) ===\n")
    print(f"Standesamt Wurzel-Siegel : {root} (geschützt im Tresor)")
    print(f" -> Kindergeld / Bank    : {registrar.derive_purpose_seal(root, 'KINDERGELD')} (0 Gesundheitsdaten)")
    print(f" -> Gesundheitsamt (U1)  : {registrar.derive_purpose_seal(root, 'GESUNDHEIT')} (0 Bank-/Steuerdaten)")
    print(f" -> Finanzamt (SteuerID) : {registrar.derive_purpose_seal(root, 'STEUER')} (0 medizinische Daten)")
