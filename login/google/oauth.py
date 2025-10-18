import google.oauth2.credentials
import google_auth_oauthlib.flow
from google.oauth2 import id_token
from google.auth.transport import requests
from django.contrib.auth import login, get_user_model
from django.shortcuts import redirect, HttpResponse
from dotenv import load_dotenv
import os

os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1" # REMOVE FOR PROD, ONLY FOR LOCAL DEV

load_dotenv()
CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
PROJECT_ID = os.getenv("GOOGLE_PROJECT_ID")
JS_ORIGIN = os.getenv("JS_ORIGIN")

# Required, call the from_client_secrets_file method to retrieve the client ID from a
# client_secret.json file. The client ID (from that file) and access scopes are required. (You can
# also use the from_client_config method, which passes the client configuration as it originally
# appeared in a client secrets file but doesn't access the file itself.)
def create_flow(redirect_uri):
# Required, indicate where the API server will redirect the user after the user completes
# the authorization flow. The redirect URI is required. The value must exactly
# match one of the authorized redirect URIs for the OAuth 2.0 client, which you
# configured in the API Console. If this value doesn't match an authorized URI,
# you will get a 'redirect_uri_mismatch' error.
  SCOPES = [
    'openid',
    'https://www.googleapis.com/auth/userinfo.email',
    'https://www.googleapis.com/auth/userinfo.profile'
  ]
  flow = google_auth_oauthlib.flow.Flow.from_client_config({
    "web": {
      "client_id": CLIENT_ID,
      "project_id": PROJECT_ID,
      "auth_uri": "https://accounts.google.com/o/oauth2/auth",
      "token_uri": "https://oauth2.googleapis.com/token",
      "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
      "client_secret": CLIENT_SECRET,
      "redirect_uris": [redirect_uri],
      "javascript_origins": [JS_ORIGIN]
    }}, scopes=SCOPES)
  flow.redirect_uri = redirect_uri
  return flow

def get_auth_url(request):
  redirect_uri = request.build_absolute_uri('/login/google_callback')
  flow = create_flow(redirect_uri)
  # Generate URL for request to Google's OAuth 2.0 server.
  # Use to set optional request parameters.
  authorization_url, state = flow.authorization_url(
      # Recommended, enable offline access so that you can refresh an access token without
      # re-prompting the user for permission. Recommended for web server apps.
      access_type='offline',
      # Optional, enable incremental authorization. Recommended as a best practice.
      include_granted_scopes='true',
      # Optional, set prompt to 'consent' will prompt the user for consent
      prompt='consent')
  
  return authorization_url

def handle_google_response(request):
  redirect_uri = request.build_absolute_uri('/login/google_callback')
  flow = create_flow(redirect_uri)
  flow.fetch_token(authorization_response=request.build_absolute_uri())
  request.session['credentials'] = {
    'token': flow.credentials.token,
    'refresh_token': flow.credentials.refresh_token,
  }

  id_info = id_token.verify_oauth2_token(
    flow.credentials._id_token,
    requests.Request(),
    flow.client_config["client_id"]
  )

  email = id_info.get('email')
  name = id_info.get('name')
  user, _ = get_user_model().objects.get_or_create(username=email, defaults={'first_name': name})
  user.set_unusable_password()
  user.save()
  login(request, user, backend='django.contrib.auth.backends.ModelBackend')

  return HttpResponse(f'<h1>Login successful<h1><div>Account: {user.username} {"(moderator)" if user.groups.filter(name="Moderators").exists() else "(user)"}<div>')