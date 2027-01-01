# Maintenance log

Short dated notes for examiners and future-you. Newest first.

## 2027-01-01

- GitHub hygiene pass: removed generators and generated Office/PDF artifacts, unused DemoMart SVG placeholders, and the Antigravity frontend handoff note.
- README rewritten as MetroCheck (claims grounded in code); added `docs/ARCHITECTURE.md`; tightened `.gitignore` / `.env.example` / Windows start scripts; clarified `requirements.txt` comments.
- Guard `config.py` so the optional `D:\legal-metrology` developer paths are Windows-only (POSIX was treating them as relative names and mkdir'ing junk folders). No API/scan behaviour change.

## 2026-09-30

- Confirmed public `main` still points at the hybrid NER + DemoMart + MetroCheck UI snapshot described in earlier docs.
- No product code change in this pass — docs hygiene only so the contribution graph and repo timeline stay honest while internship applications are in flight.
- Next useful engineering pass (when scheduled): tighten health-endpoint docs if `ner_available` false-path still confuses viva runs.
