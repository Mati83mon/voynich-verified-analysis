# Błędy i zdarzenia — seria 22

## I1 — fałszywe „running” przy starcie pilotu

- **Co:** skrypt `ensure_pilot22.sh` (poza repozytorium) sprawdza `pgrep -f "docs.s22_proposal.pilot"`. Za pierwszym
  razem uruchomiłem go w tym samym poleceniu powłoki, którego tekst zawierał ten napis, więc `pgrep` znalazł samo
  polecenie i pilot nie wystartował. Zauważone po 90 s (brak logu, brak procesu); pilot uruchomiony ponownie osobnym
  poleceniem. Bez wpływu na wyniki.

## I2 — projekt P1 zmieniany przed pilotem (ujawnienie)

- **Co:** pierwsza wersja P1 (bez stopnia specjalizacji R) w szybkim sprawdzeniu dawała F19 0,12–0,39. Dodałem parametr
  R (do rozłącznych zestawów glifów), żeby siatka obejmowała też pismo o silniejszej specjalizacji brzegów. Te szybkie
  sprawdzenia nie dotykały VMS, ale cel (F19 VMS 0,516) znałem z serii 20. Jest to dopasowanie projektu do znanej
  wartości VMS; dlatego zwycięstwo P1 w zarejestrowanym turnieju dostałoby (jak w R22) dopisek o rodzinie
  projektowanej po wynikach VMS. Rodzina i tak odpadła w pilocie.
- **Przegląd własny:** nie dotyczy (ujawnienie).
