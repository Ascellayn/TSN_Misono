""" Account API """
from ...Globals import *;
from ... import Account;





@API.post("/API/v1/Account/Register", tags=["Account"])
async def Account_Register() -> dict[str, Any]:
	""" Create a brand new Misono Account, and acquire the Token for it. """
	cJSON: Type.Worshipper_Config = cast(Type.Worshipper_Config, File.JSON_Read("Config.json"));
	if (not cJSON["API"]["Registration"]): return API_Error(401, "Registering a new Misono Account is currently disabled. Check out the TSN Discord Server for more information.\nhttps://sirio-network.com/discord");
	cJSON["API"]["UserCount"] += 1;
	File.JSON_Write("Config.json", cJSON);
	return {
		"Status": 200,
		"Token": Account.Authentification.Register()
	};



@API.get("/API/v1/Account/Login/{Token}", tags=["Account"])
async def Account_Login(Token: str) -> Type.Misono_JSON | dict[str, Any]:
	uJSON: bool | Type.Misono_JSON = Account.Authentification.Token.Verify(Token);
	if (type(uJSON) == bool): return API_Error(403, "Invalid Token");
	uJSON["Status"] = 200; # pyright: ignore[reportGeneralTypeIssues]
	return uJSON;



@API.delete("/API/v1/Account/Delete/{Token}", tags=["Account"])
async def Account_Delete(Token: str) -> Type.Misono_JSON | dict[str, Any]:
	uJSON: bool | Type.Misono_JSON = Account.Authentification.Token.Verify(Token);
	if (type(uJSON) == bool): return API_Error(403, "Invalid Token");
	os.remove(f"Data/Users/{uJSON['Account']['UUID']}.json");
	return { "Status": 200 };



@API.put("/API/v1/Account/Telemetry/{Token}", tags=["Account"])
async def Account_Telemetry(Token: str, R: fastapi.Request) -> Type.Misono_JSON | dict[str, Any]:
	#return API_Error(403, "Telemetry is enforced to be enabled during the Closed Alpha to detect Token sharing.");

	JSON: dict[str, Any] = await R.json();
	if ("Toggled" not in JSON.keys()): return API_Error(400, "Toggle Status not specified.");
	if (type(JSON["Toggled"]) != bool): return API_Error(400, "Toggle Status is invalid.");

	uJSON: bool | Type.Misono_JSON = Account.Authentification.Token.Verify(Token);
	if (type(uJSON) == bool): return API_Error(403, "Invalid Token");

	uJSON["Account"]["Telemetry"]["Active"] = JSON["Toggled"];
	if (not JSON["Toggled"]): uJSON["Account"]["Telemetry"] = {
      "Active": False,
      "Fetched": 0,
      "LastFetched": 0,
      "LastConfigured": 0,
      "OS": None,
      "usesApp": True,
      "ipFetched": {},
      "ipConfigured": {}
    };

	Account.Data.Save.User(uJSON["Account"]["UUID"], uJSON);
	return { "Status": 200 };