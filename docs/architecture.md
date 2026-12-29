# Architecture
Browser -> Django -> model pipeline; record encrypted (AES-256-GCM) in the database; its SHA-256 and a random id go to the RecordProof contract. PDFs are built on demand and never stored.

## Data
Pima Indians Diabetes data (National Institute of Diabetes and Digestive and Kidney Diseases; Smith et al., 1988). 768 unique rows, women aged 21+. Results may not apply to other groups; probabilities are not clinically calibrated.

## Limits
- Integrity checks detect changes; they do not give confidentiality or stop deletion.
- Ganache is for development only. Its deterministic keys are public.
- Login rate limiting is per server process.
- Losing DATA_KEY makes records unreadable. No key rotation.
- Deleting a record leaves its hash on chain. Audit log entries are kept.
- Production needs HTTPS, a WSGI server, static file hosting and a secrets manager.
