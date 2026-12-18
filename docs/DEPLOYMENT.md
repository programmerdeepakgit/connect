# Deployment steps

## Quick local run
Follow the README. The app and API are served from the same FastAPI process at port 8000.

## Render / Railway style deployment
1. Push this repository to a private GitHub repository.
2. Create a new Python/Docker web service.
3. Set root directory to `backend`.
4. Use the included Dockerfile.
5. Set environment variable `CONNECT_SECRET` to a cryptographically random 32+ character value.
6. Set `MAX_AUDIO_MB=12`.
7. Attach a persistent disk mounted at `/app` (MVP only) so `connect.db` and `uploads/` persist.
8. Enable HTTPS.
9. Test `/api/health`.
10. Register two accounts/devices and test messages.

## Production migration
Before public launch, migrate SQLite to PostgreSQL, media files to private object storage, add rate limiting, email verification, account recovery, moderation/abuse controls, backups, retention policy, monitoring and automated tests. Configure FCM and push delivery. Configure LiveKit only if/when adding live calling; the chosen product direction here is voice messages, not live calls.

## Domain
Point `api` or `app` DNS to your hosting provider. If using one combined service, the same HTTPS URL serves both API and browser UI. Do not use HTTP in production.
