from msal import PublicClientApplication, ConfidentialClientApplication
from os import getenv
from dotenv import load_dotenv
from litestar import get, Litestar, Request
from litestar.stores.memory import MemoryStore
from helpers import generate_token
from litestar.exceptions import HTTPException
from litestar.response import Redirect


store = MemoryStore()


load_dotenv()

authority = getenv("AUTHORITY_URL", "")
client_secret = getenv("CLIENT_SECRET", "")
client_id = getenv("CLIENT_ID", "")
scopes = ["User.Read"]
callback = getenv("CALLBACK_URL", "")
auth_app = ConfidentialClientApplication(
    client_id, authority=authority, client_credential=client_secret
)


@get(path="/auth/authorize")
async def msal_auth() -> None:

    print("THIS IS CLIENT ID", client_id)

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
        flow = auth_app.initiate_auth_code_flow(
            scopes=scopes, redirect_uri=callback, state=generate_token()
        )
        if "error" in flow:
            raise HTTPException("Some thing went wrong while requesting access token")
        await store.set(key="auth_flow", value=flow)
        auth_flow = await store.get("auth_flow")
        return Redirect(auth_flow["auth_uri"])
    # if "access_token" in result:
    #     print(result["access_token"])  # Yay!
    # else:
    #     print(result.get("error"))
    #     print(result.get("error_description"))
    #     print(result.get("correlation_id"))  # You may need this when reporting a bug


@get("/auth/callback")
async def token_validation(request: Request) -> dict | None:
    try:
        auth_flow = await store.get("auth_flow")
        result = auth_app.acquire_token_by_auth_code_flow(
            auth_flow, dict(request.query_params)
        )
        print("THIS IS RESULT FROM AUTH SERVER", result)
        if "access_token" in result:
            access_token = result["access_token"]
            claims = result["id_token_claims"]
            return {
                "name": claims["name"],
                "email": claims["preferred_username"],
                "ms_user_id": claims["oid"],
            }
        else:
            print(result.get("error"))
    except ValueError:
        pass


app = Litestar(route_handlers=[msal_auth, token_validation])
