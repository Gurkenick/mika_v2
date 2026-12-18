# MIKA Zero-Knowledge Blind-Token-Auszahlung (Privatsphäre & Ressourcen-Effizienz)

## 1. Kernidee
Direktauszahlungen (z. B. Klimageld, Entlastungspakete oder zweckgebundene Mobilitätsgutscheine) erfolgen **ohne zentrale staatliche Kontendatenbank** über kryptografische Einmal-Tokens (`mika_blind_payout.py`):
1. **Staat / Prüfknoten:** Prüft einmalig die Berechtigung und signiert einen anonymen Einmal-Hash (kennt **keine** IBAN oder Hausbank).
2. **Bürgerin / Bürger:** Löst den Token direkt in der eigenen Banking-App ein.
3. **Hausbank:** Prüft die Hash-Gültigkeit, schreibt den Betrag gut und entwertet den Token gegen Doppelzahlungen (`λ = 1.00`, kennt **keine** Steuerdaten).

## 2. Ressourcen-Einsparung (84 Mio. Bürger im Vergleich)
* **Speicherplatz (> 99,9 % Ersparnis):** Statt Terabytes an sensiblen Personen- und Bankdaten genügen ~1,34 GB kompakte Einmal-Hashes.
* **Verwaltung & IT-Sicherheit:** Keine neuen Behörden-Register, keine Rückläufer bei Kontowechseln und kein zentrales Ziel für Datendiebstahl.
* **Energie & Infrastruktur:** Nutzt vorhandene Bank-Schnittstellen mit minimalem Prüf-Traffic (`0 Ballast`).
