from ..Globals import *;

class Load():
	@staticmethod
	def User(UUID: str) -> Type.Misono_JSON: # pyright: ignore[reportRedeclaration]
		return cast(Type.Misono_JSON, File.JSON_Read(f"Data/Users/{UUID}.json"));

class Save():
	@staticmethod
	def User(UUID: str, Dict: Type.Misono_JSON) -> bool: # pyright: ignore[reportRedeclaration]
		Log.Stateless(f"Updating User {UUID}..");
		return File.JSON_Write(f"Data/Users/{UUID}.json", Dict);
