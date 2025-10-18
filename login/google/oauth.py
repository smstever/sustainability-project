import google.oauth2.credentials
import google_auth_oauthlib.flow
from dotenv import load_dotenv
import os

load_dotenv()
client_id = os.getenv("GOOGLE_CLIENT_ID")
client_secret = os.getenv("GOOGLE_CLIENT_SECRET")
project_id = os.getenv("GOOGLE_PROJECT_ID")
js_origin = os.getenv("JS_ORIGIN")

def get_auth_url(redirect_uri='http://127.0.0.1:8000'):
  # Required, call the from_client_secrets_file method to retrieve the client ID from a
  # client_secret.json file. The client ID (from that file) and access scopes are required. (You can
  # also use the from_client_config method, which passes the client configuration as it originally
  # appeared in a client secrets file but doesn't access the file itself.)
  scopes = [
    'https://www.googleapis.com/auth/userinfo.email',
    'https://www.googleapis.com/auth/userinfo.profile'
  ]
  flow = google_auth_oauthlib.flow.Flow.from_client_config({
    "web": {
      "client_id": client_id,
      "project_id": project_id,
      "auth_uri": "https://accounts.google.com/o/oauth2/auth",
      "token_uri": "https://oauth2.googleapis.com/token",
      "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
      "client_secret": client_secret,
      "redirect_uris": [redirect_uri],
      "javascript_origins": [js_origin]
    }}, scopes=scopes)

  # Required, indicate where the API server will redirect the user after the user completes
  # the authorization flow. The redirect URI is required. The value must exactly
  # match one of the authorized redirect URIs for the OAuth 2.0 client, which you
  # configured in the API Console. If this value doesn't match an authorized URI,
  # you will get a 'redirect_uri_mismatch' error.
  flow.redirect_uri = redirect_uri

  # Generate URL for request to Google's OAuth 2.0 server.
  # Use    to set optional request parameters.
  authorization_url, state = flow.authorization_url(
      # Recommended, enable offline access so that you can refresh an access token without
      # re-prompting the user for permission. Recommended for web server apps.
      access_type='offline',
      # Optional, enable incremental authorization. Recommended as a best practice.
      include_granted_scopes='true',
      # Optional, set prompt to 'consent' will prompt the user for consent
      prompt='consent')
  
  return authorization_url