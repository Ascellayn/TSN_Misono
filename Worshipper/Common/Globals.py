from TSN_Abstracter import *;
# Force load App.TSNA manually due to odd FastAPI Bug
App.JSON(File.JSON_Read("App.tsna"));



from typing import Optional, Literal;
from . import Type;

import dotenv, os;
import jwt, uuid;
import fastapi, fastapi.responses;
import httpx;

import random
import re;





# Global Variables
API: fastapi.FastAPI = fastapi.FastAPI(
	title=App.Name, summary=App.Description, version=".".join(String.ify_Array(App.Version)),
	description="Misono Worshipper is the all-in-one Backend solution for handling Accounts, the Configurator and naturally compiling and serving the Misono Theme.",
	debug=False, root_path="/", terms_of_service="https://misono.sirio-network.com/tos",
	openapi_tags=[
		{
			"name": "Misono Theme",
			"description": "Routes related to acquiring the Misono CSS itself."
		},
		{
			"name": "Account",
			"description": "API Routes to manage your account settings."
		},
		{
			"name": "Configurator",
			"description": "API Routes to manage your Misono settings."
		},
		{
			"name": "Miscellaneous",
			"description": "Random non-critical API Routes."
		},
		{
			"name": "Front-End",
			"description": "Routes mostly used to acquire Front-End HTML."
		},
	],
	contact={
		"name": "The Sirio Network",
		"url": "https://sirio-network.com/contact",
		"email": "contact+misono@sirio-network.com"
	},
	license_info={
		"name": App.License,
		"url": "https://sirio-network.com/license/2.2"
	}
);
WORSHIPPER_START: int = Time.Get_Unix();
U_Logged: list[tuple[str, int]] = cast(list[tuple[str, int]], File.JSON_Read("Logged.json"));



# Environment
dotenv.load_dotenv();
JWT_SECRET: str = os.getenv("JWT_SECRET", "");
if (JWT_SECRET == ""): Log.Critical(f"Environnement Variable \"JWT_SECRET\" is undefined."); exit(1);

JWT_HEADER: str = os.getenv("JWT_HEADER", "");
if (JWT_HEADER == ""): Log.Critical(f"Environnement Variable \"JWT_HEADER\" is undefined."); exit(1);
# We hardcode this to make the token less stupid to look at and because this enforces a type / algo without telling the client.
# Is this a bad idea? Maybe, but no one's here to tell me if it is yet.

GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "");
if (GITHUB_TOKEN == ""): Log.Critical(f"Environnement Variable \"GITHUB_TOKEN\" is undefined."); exit(1);
# Automatically display new users who star the repository





def CSS_Common(Type: str, Title: str, Message: str) -> fastapi.responses.PlainTextResponse:
	return fastapi.responses.PlainTextResponse(
		cast(str, File.Read("../Misono_CSS/Error/Common.css")) +
		cast(str, File.Read(f"../Misono_CSS/Error/{Type}.css")).replace("${TITLE}", Title).replace("${MESSAGE}", Message)
	, media_type="text/css");



def CSS_Error(Title: str, Message: str) -> fastapi.responses.PlainTextResponse:
	""" Send an error CSS which explains to the user a specific problem """
	return CSS_Common("Error", Title, Message);



def CSS_Critical(Title: str, Message: str) -> fastapi.responses.PlainTextResponse:
	""" Send a critical CSS which explains to the user a specific problem """
	return CSS_Common("Critical", Title, Message);





def API_Error(Code: int, Message: str) -> dict[str, Any]:
	return {
		"Status": Code,
		"Message": Message
	};