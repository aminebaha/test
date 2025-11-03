from google.auth.transport import requests
from google.oauth2 import id_token
import requests as http
import functions_framework

CHAT_BOT_CLIENT_ID = "YOUR_CHAT_BOT_CLIENT_ID"
N8N_WEBHOOK_URL = "http://n8n-service.default.svc.cluster.local/webhook/chat"

@functions_framework.http
def chat_webhook(request):
    """HTTP Cloud Function to receive messages from Google Chat."""

    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return ("Missing or invalid Authorization header", 401)

    token = auth_header.split(" ")[1]

    try:
        # Verify JWT signature and validity
        id_info = id_token.verify_oauth2_token(
            token,
            requests.Request(),
            CHAT_BOT_CLIENT_ID,
        )

        # Check that the token was issued by Google Chat
        if id_info["iss"] != "chat@system.gserviceaccount.com":
            return ("Invalid issuer", 403)

    except Exception as e:
        return (f"Invalid token: {e}", 401)

    # At this point, the request is verified to come from Google Chat
    # Forward the message to your n8n webhook inside the private cluster
    try:
        r = http.post(N8N_WEBHOOK_URL, json=request.get_json())
        return (r.text, r.status_code)
    except Exception as e:
        return (f"Error forwarding to n8n: {e}", 500)
