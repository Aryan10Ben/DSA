# Historical submission import

CodeSync advertises LeetCode history import on account linking and no GFG history import. It selects the newest accepted submission per problem and skips unchanged content. This can replace prior same-language variants; it is not a complete submission-event archive. A separate manual import is needed to preserve all historical versions and timestamps. No credentials or solution history are included in this starter.

## Manual procedure

1. In your signed-in coding account, select an actual accepted submission. Confirm the correct platform, problem, language, verdict and original timestamp.
2. Copy the exact original code only if allowed to publish it. Use an existing matching problem folder if present, otherwise follow the extension's folder format. For a second language use a distinct extension; for a distinct historical version of the same language choose a nonconflicting filename containing the actual submission ID.
3. Add metadata.json if difficulty or topic information is known. For bare GFG slug folders, identify the platform explicitly. The dashboard treats ambiguous folders as Unclassified until metadata identifies them.
4. Record original timestamp, platform submission ID, source URL if accessible, and file SHA-256 in original notes or metadata. Do not guess missing timestamps or IDs. Use actual import time for Git commits.
5. Compare SHA-256/content with existing solutions, skip exact repeats, verify owner and actual acceptance, then run the dashboard and inspect the diff. Commit a meaningful import batch.

Metadata fields: platform, title, difficulty (Easy, Medium, Hard, Unknown), topics (array of strings). Optional original submission records may be stored as a submissions array with id, submitted_at, language, source_url, sha256, file fields. The dashboard reads classification fields only; it does not validate acceptance or timestamps. Never publish tokens, private URLs containing credentials, or session cookies.

Dashboard counts are archived folders and code files, not platform-wide solved counts or unique acceptance events. Cross-format duplicate folders must be reconciled manually before import. No live import has been performed.
