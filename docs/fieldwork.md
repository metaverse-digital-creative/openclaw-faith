# Fieldwork workflow

1. Choose a temple and planned visit ID from data/visits.json. Confirm opening hours, permission and whether recording is appropriate.
2. Take actual photos or video: exterior context, signboards, roof details, sculpture, inscriptions. Do not capture restricted or identifiable sensitive content. Save originals in private Drive storage, organized by temple/date.
3. Run `python3 faith.py inspect /local/path/photo.jpg` locally to see SHA-256, byte size, MIME hint and optional image/video dimensions. Do not commit original metadata or raw assets.
4. Prepare an approved public derivative, remove GPS and personal metadata, confirm rights and privacy, upload the derivative to your authorized public host, and check the public link while signed out. Never make the raw Drive folder public just for this project.
5. Run:
   ```sh
   python3 faith.py link-media ./approved.jpg --id media-example-001 --visit-id visit-2026-12-08-taiwan-pingdong_pingdong-cifeng-gong --captured-date 2026-12-08 --url https://example.org/approved.jpg --license CC-BY-4.0 --rights-confirmed --privacy-reviewed
   ```
   Example IDs and URLs are illustrative only. The command calculates the derivative hash and adds a public media record. First update the visit record to completed with an actual date based on real attendance.
6. Give the actual approved image to an authorized vision-capable AI or human reviewer. Record one statement per entry in data/observations.json (contract below). Preserve exact transcription, uncertainty, source and evidence IDs. Never infer the deity, age or historical facts solely from a photo. An AI proposal remains proposed until reviewed.
7. Run validation, tests and report; submit reviewed data via pull request. Correct or remove public references if rights are withdrawn; removing links cannot erase historical Git copies.
