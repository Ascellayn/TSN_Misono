from ..Globals import *;
from . import Data;



def Register():
	UUID: str = str(uuid.uuid4());
	P: str = f"Data/Users/{UUID}.json";

	Defaults: list[str] = cast(list[str], File.JSON_Read(f"../Misono_CSS/Eleison/Defaults.json"));
	cJSON: Type.Worshipper_Config = cast(Type.Worshipper_Config, File.JSON_Read("Config.json"));

	File.Path_Require(P);
	File.JSON_Write(P, {
		"Restriction": {
			"Active": False,
			"Reason": None
		},
		"Account": {
			"UUID": UUID,
			"Created": Time.Get_Unix(),
			"nthUser": cJSON["API"]["UserCount"],
			"Telemetry": {
				"Active": True,
				"Fetched": 0,
				"LastFetched": None,
				"LastConfigured": None,
				"OS": None,
				"usesApp": False,
				"ipFetched": {},
				"ipConfigured": {}
			}
		},
		"Misono": {
			"Branch": Type.Branch.Eleison.value,
			"Modules": {
				"Enabled": Defaults,
				"Disabled": []
			},
			"Addons": [],
			"Preferences": {
				"Modules": {},
				"Addons": {}
			}
		}
	});

	return Token.Sign(UUID);





class Token():
	@staticmethod
	def Sign(UUID: str) -> str:
		return ".".join(
			jwt.encode(
				{"UUID": UUID,}, JWT_SECRET, algorithm="HS256"
			).split(".")[1:]
		);



	@staticmethod
	def Verify(T: str) -> bool | Type.Misono_JSON:
		try: 
			JWT: dict[str, Any] = jwt.decode(f"{JWT_HEADER}.{T}", JWT_SECRET, algorithms=["HS256"]);
			if (not JWT): return False;
			if (f"{JWT["UUID"]}.json" not in File.List("Data/Users/")[1]): return False;

			return Data.Load.User(JWT["UUID"]);



		except jwt.ExpiredSignatureError: return False;
		except jwt.InvalidTokenError: return False;