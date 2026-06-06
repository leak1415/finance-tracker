import base64
from pathlib import Path
src = Path(r"c:\Users\Sreyleak.Sem\AppData\Roaming\Code\User\workspaceStorage\c853f2f2-0b9e-4c39-9bfe-d1733a73eaed\GitHub.copilot-chat\chat-session-resources\c853f2f2-0b9e-4c39-9bfe-d1733a73eaed\call_QLhOfstJzbdbk7LnQSp1cmJv__vscode-1780647756335\content.txt")
raw = src.read_text()
if raw.startswith('"') and raw.endswith('"'):
    raw = raw[1:-1]
raw = raw.encode('utf-8').decode('unicode_escape')
out = Path('full_screenshot.png')
out.write_bytes(base64.b64decode(raw))
print(out.resolve())
