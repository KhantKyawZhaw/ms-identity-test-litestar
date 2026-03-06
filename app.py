from msal import PublicClientApplication, ConfidentialClientApplication
from os import getenv
from dotenv import load_dotenv
from litestar import get, Litestar

load_dotenv()

authority = getenv("AUTHORITY_URL", "")
secret = getenv("CLIENT_SECRET", "")
client_id = getenv("CLIENT_ID", "")


@get(path="/authorize")
async def msal_auth() -> None:

    print("THIS IS CLIENT ID", client_id)

    auth_app = ConfidentialClientApplication(
        client_id, authority=authority, client_credential=secret
    )

    existing_accounts = None
    accounts = auth_app.get_accounts()

    if accounts:
        print("Pick the account you want to use to proceed:")
        for a in accounts:
            print(a["username"])
        chosen_acc = accounts[0]
        existing_accounts = auth_app.acquire_token_silent(
            ["User.Read"], account=chosen_acc
        )
    if not existing_accounts:
        # So no suitable token exists in cache. Let's get a new one from Azure AD.
        result = auth_app.acquire_token_interactive(scopes=["User.Read"])
    if "access_token" in result:
        print(result["access_token"])  # Yay!
    else:
        print(result.get("error"))
        print(result.get("error_description"))
        print(result.get("correlation_id"))  # You may need this when reporting a bug


app = Litestar(route_handlers=[msal_auth])
