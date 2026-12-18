# API quick reference

All protected endpoints require `Authorization: Bearer <token>`.

- `POST /api/auth/register` `{email,password}`
- `POST /api/auth/login` `{email,password}`
- `GET /api/me`
- `POST /api/devices` `{name,platform}`
- `GET /api/devices`
- `PATCH /api/devices/{id}/name?name=...`
- `DELETE /api/devices/{id}`
- `POST /api/pair/create`
- `POST /api/pair/join` `{code,name,platform}`
- `POST /api/ring` `{sender_device,recipient_device}`
- `GET /api/rings/{device_id}`
- `POST /api/rings/{ring_id}/ack`
- `POST /api/messages` `{sender_device,recipient_device,body}`
- `GET /api/messages/{device_id}`
- `POST /api/voice-messages` multipart: sender_device, recipient_device, audio
- `GET /api/media/{message_id}`
- `POST /api/find/consent` `{device_id,enabled}`
- `POST /api/find/location` `{device_id,latitude,longitude,battery?}`
- `GET /api/find/{device_id}`

This MVP's pairing endpoint is same-account pairing, not cross-account invitations. For cross-account pairing, implement a recipient approval workflow and account-level sharing policy before production.
