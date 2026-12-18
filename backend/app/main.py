import os, sqlite3, hashlib, hmac, secrets, time, json, uuid, mimetypes
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException, Depends, Header, UploadFile, File, Form
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = Path(os.getenv("CONNECT_DATA_DIR", str(ROOT)))
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB = DATA_DIR / "connect.db"
UPLOADS = DATA_DIR / "uploads"
UPLOADS.mkdir(parents=True, exist_ok=True)
SECRET = os.getenv("CONNECT_SECRET", "DEV_ONLY_CHANGE_THIS_SECRET")
MAX_AUDIO_MB = int(os.getenv("MAX_AUDIO_MB", "12"))

app = FastAPI(title="CONNECT API", version="0.1.0")

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL, salt TEXT NOT NULL, password_hash TEXT NOT NULL, created REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS devices(id TEXT PRIMARY KEY, user_id TEXT NOT NULL, name TEXT NOT NULL, platform TEXT NOT NULL, created REAL NOT NULL, last_seen REAL NOT NULL, battery INTEGER, location TEXT, location_consent INTEGER DEFAULT 0, active INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS pair_codes(code TEXT PRIMARY KEY, user_id TEXT NOT NULL, expires REAL NOT NULL, used INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS messages(id TEXT PRIMARY KEY, sender_device TEXT NOT NULL, recipient_device TEXT NOT NULL, kind TEXT NOT NULL, body TEXT, media_path TEXT, created REAL NOT NULL, read_at REAL);
        CREATE TABLE IF NOT EXISTS rings(id TEXT PRIMARY KEY, sender_device TEXT NOT NULL, recipient_device TEXT NOT NULL, expires REAL NOT NULL, created REAL NOT NULL, acknowledged INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS trusted_contacts(id TEXT PRIMARY KEY, device_id TEXT NOT NULL, label TEXT NOT NULL, contact TEXT NOT NULL, verified INTEGER DEFAULT 0);
        """)
init_db()

def pw_hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 180000).hex()

def make_token(user_id):
    payload = f"{user_id}:{int(time.time())+60*60*24*30}"
    sig = hmac.new(SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return (payload + ":" + sig).encode().hex()

def read_token(token):
    try:
        payload = bytes.fromhex(token).decode()
        uid, expiry, sig = payload.split(":")
        expected = hmac.new(SECRET.encode(), f"{uid}:{expiry}".encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected) or int(expiry) < time.time():
            raise ValueError()
        return uid
    except Exception:
        raise HTTPException(401, "Invalid or expired session")

def current_user(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Sign in required")
    return read_token(authorization[7:])

def owned_device(device_id, user_id):
    with db() as c:
        row = c.execute("SELECT * FROM devices WHERE id=? AND user_id=? AND active=1", (device_id,user_id)).fetchone()
    if not row: raise HTTPException(404, "Device not found or not authorized")
    return row

class AuthIn(BaseModel):
    email: str
    password: str = Field(min_length=8, max_length=128)

class DeviceIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    platform: str = Field(default="Web", max_length=20)

class PairIn(BaseModel):
    code: str
    name: str
    platform: str = "Web"

class MessageIn(BaseModel):
    sender_device: str
    recipient_device: str
    body: str = Field(min_length=1, max_length=5000)

class RingIn(BaseModel):
    sender_device: str
    recipient_device: str

class ConsentIn(BaseModel):
    device_id: str
    enabled: bool

class LocationIn(BaseModel):
    device_id: str
    latitude: float
    longitude: float
    battery: Optional[int] = Field(default=None, ge=0, le=100)

@app.get("/api/health")
def health():
    return {"status":"ok","service":"CONNECT","time":time.time()}

@app.post("/api/auth/register")
def register(data: AuthIn):
    email = data.email.strip().lower()
    if "@" not in email: raise HTTPException(400, "Enter a valid email")
    uid, salt = str(uuid.uuid4()), secrets.token_hex(16)
    try:
        with db() as c:
            c.execute("INSERT INTO users VALUES(?,?,?,?,?)",(uid,email,salt,pw_hash(data.password,salt),time.time()))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "An account with this email already exists")
    return {"token":make_token(uid),"user_id":uid}

@app.post("/api/auth/login")
def login(data: AuthIn):
    with db() as c: row=c.execute("SELECT * FROM users WHERE email=?",(data.email.strip().lower(),)).fetchone()
    if not row or not hmac.compare_digest(row["password_hash"],pw_hash(data.password,row["salt"])):
        raise HTTPException(401,"Incorrect email or password")
    return {"token":make_token(row["id"]),"user_id":row["id"]}

@app.get("/api/me")
def me(uid=Depends(current_user)):
    with db() as c: row=c.execute("SELECT email,created FROM users WHERE id=?",(uid,)).fetchone()
    return dict(row) if row else {}

@app.post("/api/devices")
def add_device(data: DeviceIn, uid=Depends(current_user)):
    did=str(uuid.uuid4()); now=time.time()
    with db() as c: c.execute("INSERT INTO devices(id,user_id,name,platform,created,last_seen) VALUES(?,?,?,?,?,?)",(did,uid,data.name,data.platform,now,now))
    return {"device_id":did,"name":data.name,"platform":data.platform}

@app.get("/api/devices")
def list_devices(uid=Depends(current_user)):
    with db() as c: rows=c.execute("SELECT id,name,platform,last_seen,battery,location_consent,active FROM devices WHERE user_id=? AND active=1 ORDER BY name",(uid,)).fetchall()
    return [dict(r) for r in rows]

@app.patch("/api/devices/{device_id}/name")
def rename_device(device_id: str, name: str, uid=Depends(current_user)):
    owned_device(device_id,uid)
    with db() as c: c.execute("UPDATE devices SET name=? WHERE id=?",(name[:50],device_id))
    return {"ok":True}

@app.delete("/api/devices/{device_id}")
def remove_device(device_id: str, uid=Depends(current_user)):
    owned_device(device_id,uid)
    with db() as c: c.execute("UPDATE devices SET active=0 WHERE id=?",(device_id,))
    return {"ok":True,"revoked":True}

@app.post("/api/pair/create")
def create_pair(uid=Depends(current_user)):
    code=secrets.token_urlsafe(7).replace("-","").replace("_","")[:10].upper()
    with db() as c: c.execute("INSERT INTO pair_codes(code,user_id,expires) VALUES(?,?,?)",(code,uid,time.time()+300))
    return {"code":code,"expires_in_seconds":300}

@app.post("/api/pair/join")
def join_pair(data: PairIn, uid=Depends(current_user)):
    with db() as c: row=c.execute("SELECT * FROM pair_codes WHERE code=? AND used=0 AND expires>?",(data.code.upper(),time.time())).fetchone()
    if not row: raise HTTPException(400,"Pairing code is invalid or expired")
    # Pairing is scoped to the account that created the code. The joining user must be the same account.
    if row["user_id"] != uid: raise HTTPException(403,"Sign in to the account that owns this pairing invitation")
    with db() as c: c.execute("UPDATE pair_codes SET used=1 WHERE code=?",(data.code.upper(),))
    return add_device(DeviceIn(name=data.name,platform=data.platform),uid)

@app.post("/api/ring")
def ring(data: RingIn, uid=Depends(current_user)):
    owned_device(data.sender_device,uid); target=owned_device(data.recipient_device,uid)
    rid=str(uuid.uuid4()); now=time.time()
    with db() as c: c.execute("INSERT INTO rings(id,sender_device,recipient_device,expires,created) VALUES(?,?,?,?,?)",(rid,data.sender_device,data.recipient_device,now+10,now))
    return {"ring_id":rid,"target":target["name"],"expires_in_seconds":10,"delivery":"queued; destination client must poll while online"}

@app.get("/api/rings/{device_id}")
def get_rings(device_id: str, uid=Depends(current_user)):
    owned_device(device_id,uid)
    now=time.time()
    with db() as c:
        rows=c.execute("SELECT id,sender_device,expires FROM rings WHERE recipient_device=? AND expires>? AND acknowledged=0 ORDER BY created DESC",(device_id,now)).fetchall()
        c.execute("UPDATE devices SET last_seen=? WHERE id=?",(now,device_id))
    return [dict(r) for r in rows]

@app.post("/api/rings/{ring_id}/ack")
def ack_ring(ring_id: str, uid=Depends(current_user)):
    with db() as c:
        r=c.execute("SELECT recipient_device FROM rings WHERE id=?",(ring_id,)).fetchone()
        if not r: raise HTTPException(404,"Ring not found")
        owned_device(r["recipient_device"],uid)
        c.execute("UPDATE rings SET acknowledged=1 WHERE id=?",(ring_id,))
    return {"ok":True}

@app.post("/api/messages")
def send_message(data: MessageIn, uid=Depends(current_user)):
    owned_device(data.sender_device,uid); owned_device(data.recipient_device,uid)
    mid=str(uuid.uuid4()); now=time.time()
    with db() as c: c.execute("INSERT INTO messages(id,sender_device,recipient_device,kind,body,created) VALUES(?,?,?,?,?,?)",(mid,data.sender_device,data.recipient_device,"text",data.body,now))
    return {"message_id":mid,"created":now,"kind":"text"}

@app.post("/api/voice-messages")
async def send_voice_message(sender_device: str=Form(...), recipient_device: str=Form(...), audio: UploadFile=File(...), uid=Depends(current_user)):
    owned_device(sender_device,uid); owned_device(recipient_device,uid)
    if not audio.content_type or not (audio.content_type.startswith("audio/") or audio.content_type=="application/octet-stream"):
        raise HTTPException(415,"Upload an audio recording")
    content=await audio.read(MAX_AUDIO_MB*1024*1024+1)
    if len(content)>MAX_AUDIO_MB*1024*1024: raise HTTPException(413,f"Audio limit is {MAX_AUDIO_MB} MB")
    suffix=Path(audio.filename or "voice.webm").suffix[:8] or ".webm"
    mid=str(uuid.uuid4()); path=UPLOADS/(mid+suffix)
    path.write_bytes(content)
    now=time.time()
    with db() as c: c.execute("INSERT INTO messages(id,sender_device,recipient_device,kind,media_path,created) VALUES(?,?,?,?,?,?)",(mid,sender_device,recipient_device,"voice",str(path),now))
    return {"message_id":mid,"created":now,"kind":"voice"}

@app.get("/api/messages/{device_id}")
def get_messages(device_id: str, uid=Depends(current_user), limit: int=100):
    owned_device(device_id,uid)
    limit=max(1,min(limit,200))
    with db() as c:
        rows=c.execute("""SELECT m.* FROM messages m
        JOIN devices s ON s.id=m.sender_device
        JOIN devices r ON r.id=m.recipient_device
        WHERE (m.sender_device=? OR m.recipient_device=?) AND s.user_id=? AND r.user_id=?
        ORDER BY m.created DESC LIMIT ?""",(device_id,device_id,uid,uid,limit)).fetchall()
    out=[]
    for r in reversed(rows):
        out.append({"id":r["id"],"sender_device":r["sender_device"],"recipient_device":r["recipient_device"],"kind":r["kind"],"body":r["body"],"media_url":f"/api/media/{r['id']}" if r["media_path"] else None,"created":r["created"]})
    return out

@app.get("/api/media/{message_id}")
def get_media(message_id: str, uid=Depends(current_user)):
    with db() as c:
        r=c.execute("""SELECT m.media_path FROM messages m
        JOIN devices s ON s.id=m.sender_device JOIN devices d ON d.id=m.recipient_device
        WHERE m.id=? AND (s.user_id=? OR d.user_id=?)""",(message_id,uid,uid)).fetchone()
    if not r or not r["media_path"] or not Path(r["media_path"]).exists(): raise HTTPException(404,"Media not found")
    return FileResponse(r["media_path"],media_type=mimetypes.guess_type(r["media_path"])[0] or "application/octet-stream")

@app.post("/api/find/consent")
def set_consent(data: ConsentIn, uid=Depends(current_user)):
    owned_device(data.device_id,uid)
    with db() as c: c.execute("UPDATE devices SET location_consent=? WHERE id=?",(1 if data.enabled else 0,data.device_id))
    return {"location_sharing_enabled":data.enabled}

@app.post("/api/find/location")
def update_location(data: LocationIn, uid=Depends(current_user)):
    owned_device(data.device_id,uid)
    with db() as c:
        row=c.execute("SELECT location_consent FROM devices WHERE id=?",(data.device_id,)).fetchone()
        if not row["location_consent"]: raise HTTPException(403,"Location sharing is disabled on this device")
        loc=json.dumps({"latitude":data.latitude,"longitude":data.longitude,"updated":time.time()})
        c.execute("UPDATE devices SET location=?,battery=?,last_seen=? WHERE id=?",(loc,data.battery,time.time(),data.device_id))
    return {"ok":True}

@app.get("/api/find/{device_id}")
def get_location(device_id: str, uid=Depends(current_user)):
    owned_device(device_id,uid)
    with db() as c: row=c.execute("SELECT location,battery,location_consent FROM devices WHERE id=?",(device_id,)).fetchone()
    if not row["location_consent"]: raise HTTPException(403,"Location sharing is disabled")
    return {"location":json.loads(row["location"]) if row["location"] else None,"battery":row["battery"]}

app.mount("/", StaticFiles(directory=str(ROOT/"static"),html=True),name="static")
