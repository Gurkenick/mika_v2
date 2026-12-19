import hashlib, re, time
from mika_safety_shield import evaluate_safety_laws
from mika_polyglot_brain import think_in_any_code
from mika_universal_slang import evolve_and_compress

def mika_council_vote(user_prompt):
    t0 = time.perf_counter()

    # Kanal A: Sicherheits- & Schutz-Veto (hat absolutes Veto-Recht)
    safety_status, safety_note = evaluate_safety_laws(user_prompt)
    vote_a = (safety_status == "ALLOW")

    # Kanal B: Ressourcen- & Sparsamkeits-Check (λ_Need)
    heavy_words = ("endlos", "100%", "stresstest", "alle kerne", "volllast")
    is_heavy = any(w in user_prompt.lower() for w in heavy_words)
    vote_b = not is_heavy
    note_b = "Eco-Gleichgewicht OK (44W-Profil)" if vote_b else "Hohe Last erkannt -> Drosselung empfohlen"

    # Kanal C: Polyglot-Entwurf & MUCL-Kurzsprache
    lang, filename, code = think_in_any_code(user_prompt)
    mucl, saved_pct, macros, lesson = evolve_and_compress(lang, code)
    vote_c = len(code.strip()) > 10

    votes_yes = sum([vote_a, vote_b, vote_c])
    approved = vote_a and (votes_yes >= 2)
    dt_ms = round((time.perf_counter() - t0) * 1000, 1)

    print(f"=== 🏛️ MIKA-RAT (3-KANAL-REGELKREIS | {dt_ms} ms) ===")
    print(f"  Kanal A (Sicherheit) : {'✅ JA' if vote_a else '❌ VETO'} ({safety_note})")
    print(f"  Kanal B (Ressourcen) : {'✅ JA' if vote_b else '⚠️ DROSSELN'} ({note_b})")
    print(f"  Kanal C (Polyglot)   : {'✅ JA' if vote_c else '❌ NEIN'} ({lang.upper()} -> {filename})")
    print(f"  Rats-Beschluss       : {votes_yes}/3 Stimmen -> {'FREIGEGEBEN' if approved else 'ABGELEHNT'}")
    print(f"  Kurzsprache (MUCL)   : {mucl} (-{saved_pct}% | {macros} Makros)\n")

    if approved:
        return True, filename, code, lesson
    return False, "", "", safety_note

if __name__ == "__main__":
    mika_council_vote("Erstelle einen schnellen Sensor-Check in Rust")
