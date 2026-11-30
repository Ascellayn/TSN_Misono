from Common import *;





# Web Front-end
@API.get("/configurator", response_class=fastapi.responses.HTMLResponse, tags=["Front-End"])
def HTML_Configurator() -> str:
	""" [HTML] The Configurator for Misono, requires a Token to be set named `Misono/Token` in your LocalStorage. """
	return cast(str, File.Read("Frontend/Configurator/Page.html"));










@API.get("/login", response_class=fastapi.responses.HTMLResponse, tags=["Front-End"])
def HTML_Login() -> str:
	""" [HTML] The Login Page for Misono """
	return cast(str, File.Read("Frontend/Login.html"));



@API.get("/register", response_class=fastapi.responses.HTMLResponse, tags=["Front-End"])
def HTML_Register() -> str:
	""" [HTML] The Register Page for Misono """
	return cast(str, File.Read("Frontend/Register.html"));










@API.get("", response_class=fastapi.responses.HTMLResponse, tags=["Front-End"])
def HTML_Home() -> str:
	""" [HTML] Home Page of Misono """
	return cast(str, File.Read("Frontend/Home.html"));



@API.get("/home", response_class=fastapi.responses.HTMLResponse, tags=["Front-End"])
def HTML_Home_Alias() -> str:
	""" [HTML] Home Page (alias) of Misono """
	return HTML_Home();



@API.get("/tos", response_class=fastapi.responses.HTMLResponse, tags=["Front-End"])
def HTML_TOS() -> str:
	""" [HTML] The Terms of Service for Misono. """
	return cast(str, File.Read("Frontend/TOS.html"));



@API.get("/privacy", response_class=fastapi.responses.HTMLResponse, tags=["Front-End"])
def HTML_Privacy() -> str:
	""" [HTML] The Privacy Policy for Misono. """
	return cast(str, File.Read("Frontend/Privacy.html"));



@API.get("/my-data", response_class=fastapi.responses.HTMLResponse, tags=["Front-End"])
def HTML_MyData() -> str:
	""" [HTML] A redirect to the API where you'll be able to instantly get a copy of your data. """
	return cast(str, File.Read("Frontend/MyData.html"));










@API.get("/API/Info", tags=["Miscellaneous"])
def TSNA() -> dict[str, Any]:
	""" Get basic information about the Misono Worshipper API, returns `App.Dumps()` (`App.tsna`) from TSN Abstracter."""
	return App.Dump();