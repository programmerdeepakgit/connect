# Product scope decisions

- Product name: CONNECT.
- Platforms: Android, Windows, Web.
- Android minimum API: 27.
- Voice calls are removed; voice-message recording and sending are the communication feature.
- Text messages are also supported.
- Device ID is the primary stable identity. MAC address is optional metadata only.
- Device pairing supports local discovery plus QR/invitation workflows.
- Find Device is opt-in and permission-gated.
- No covert SMS reading, hidden tracking or silent location sharing.
- Windows MVP can use the responsive web app installed as a browser app; native Tauri packaging is a later milestone.
