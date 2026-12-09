"""Local demo API. Not a production server; no authentication or durable storage."""
import base64, json, os, secrets, threading, urllib.error, urllib.request, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from engine import create_session

sessions = {}
lock = threading.RLock()
MAX_BODY = 8192
MAX_VOICE_BODY = 10 * 1024 * 1024

def transcribe_with_elevenlabs(audio_bytes, mime_type, api_key):
    boundary = uuid.uuid4().hex
    ext = 'mp4' if 'mp4' in mime_type else 'ogg' if 'ogg' in mime_type else 'webm'
    parts = [
        f'--{boundary}\r\nContent-Disposition: form-data; name="model_id"\r\n\r\nscribe_v1\r\n'.encode(),
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="audio.{ext}"\r\nContent-Type: {mime_type}\r\n\r\n'.encode() + audio_bytes + b'\r\n',
        f'--{boundary}--\r\n'.encode(),
    ]
    body = b''.join(parts)
    req = urllib.request.Request(
        'https://api.elevenlabs.io/v1/speech-to-text',
        data=body,
        method='POST',
        headers={
            'xi-api-key': api_key,
            'Content-Type': f'multipart/form-data; boundary={boundary}',
            'Accept': 'application/json',
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode('utf-8'))

class Handler(BaseHTTPRequestHandler):
    def send_cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    def respond(self, status, data):
        raw = json.dumps(data).encode()
        self.send_response(status)
        self.send_cors_headers()
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers(); self.wfile.write(raw)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_cors_headers()
        self.end_headers()

    def do_GET(self):
        if self.path == '/api/health': return self.respond(200, {'status': 'ok', 'mode': 'demo'})
        parts = self.path.strip('/').split('/')
        if len(parts) == 4 and parts[:2] == ['api', 'sessions'] and parts[3] == 'next':
            with lock:
                session = sessions.get(parts[2])
                if session: return self.respond(200, session.next_step())
            return self.respond(404, {'error': 'Session not found'})
        self.respond(404, {'error': 'Not found'})

    def do_POST(self):
        try:
            length = int(self.headers.get('Content-Length', '0'))
            limit = MAX_VOICE_BODY if self.path == '/api/voice' else MAX_BODY
            if length < 1 or length > limit: return self.respond(413, {'error': 'Invalid body size'})
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict): raise ValueError('JSON object required')
            if self.path == '/api/voice':
                api_key = os.environ.get('ELEVENLABS_API_KEY', '').strip()
                if not api_key:
                    return self.respond(503, {'error': 'ELEVENLABS_API_KEY is not configured on the server'})
                audio_b64 = data.get('audio_base64', '')
                if not isinstance(audio_b64, str) or not audio_b64:
                    raise ValueError('audio_base64 required')
                mime_type = str(data.get('mime_type', 'audio/webm'))
                audio_bytes = base64.b64decode(audio_b64)
                try:
                    result = transcribe_with_elevenlabs(audio_bytes, mime_type, api_key)
                except urllib.error.HTTPError as exc:
                    detail = exc.read().decode('utf-8', errors='replace')
                    return self.respond(502, {'error': f'ElevenLabs API error ({exc.code})', 'detail': detail[:200]})
                except urllib.error.URLError as exc:
                    return self.respond(502, {'error': f'Voice upstream unreachable: {exc.reason}'})
                return self.respond(200, {'text': result.get('text', '')})
            if self.path == '/api/sessions':
                session = create_session(data.get('lang', 'en'))
                session_id = secrets.token_urlsafe(24)
                with lock: sessions[session_id] = session
                return self.respond(201, {'session_id': session_id, 'next': session.next_step()})
            parts = self.path.strip('/').split('/')
            if len(parts) == 4 and parts[:2] == ['api', 'sessions'] and parts[3] == 'answer':
                with lock:
                    session = sessions.get(parts[2])
                    if not session: return self.respond(404, {'error': 'Session not found'})
                    return self.respond(200, session.answer(data))
            self.respond(404, {'error': 'Not found'})
        except (ValueError, TypeError, json.JSONDecodeError):
            self.respond(400, {'error': 'Invalid request for current state'})

    def log_message(self, format, *args):
        pass  # Avoid logging session tokens and request paths.

if __name__ == '__main__':
    ThreadingHTTPServer(('0.0.0.0', int(os.environ.get('PORT', '8001'))), Handler).serve_forever()

