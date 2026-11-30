from ...Globals import *;
from ... import Account;
from ... import Misono;



@API.get("/API/v1/HTML/Configurator/{Token}", response_class=fastapi.responses.HTMLResponse, tags=["Configurator", "Front-End"])
async def Configurator_HTML(R: fastapi.Request, Token: str) -> str:
	uJSON: bool | Type.Misono_JSON = Account.Authentification.Token.Verify(Token);
	if (type(uJSON) == bool): raise fastapi.HTTPException(403);
	t: tuple[bool, Type.Misono_JSON | str] = Misono.Telemetry.Process(R, uJSON, "Configured");
	if (t): Account.Data.Save.User(uJSON["Account"]["UUID"], cast(Type.Misono_JSON, t[1]));

	cJSON: Type.Worshipper_Config = cast(Type.Worshipper_Config, File.JSON_Read("Config.json"));
	Worshippers: list[str] = Misono.Parser.Get.Worshippers("../Misono_CSS/Eleison");

	tHTML_Account_Settings: str = cast(str, File.Read("Frontend/Account/Settings.html"));
	tHTML_Account_Telemetry: str = cast(str, File.Read("Frontend/Account/TelemetryON.html" if uJSON["Account"]["Telemetry"] else "Frontend/Account/TelemetryOFF.html"));
	tHTML_Module: str = cast(str, File.Read("Frontend/Configurator/Module.html"));
	tHTML_Options: str = cast(str, File.Read("Frontend/Configurator/Options.html"));
	tHTML_Option_Disable: str = cast(str, File.Read("Frontend/Configurator/Disable.html"));

	dHTML: str = tHTML_Account_Settings\
.replace("{UUID}", uJSON["Account"]["UUID"])\
.replace("{NTH_USER}", str(uJSON["Account"]["nthUser"]))\
.replace("{COUNT_LOGIN}", str(uJSON["Account"]["Telemetry"]["Fetched"]))\
.replace("{COUNT_TOTAL}", str(cJSON["API"]["UserCount"] + 1))\
.replace("{COUNT_USER}", str(len(File.List("Data/Users")[1])))\
.replace("{COUNT_ACTIVE}", str(len(U_Logged)))\
.replace("{TELEMETRY_TOGGLE}", tHTML_Account_Telemetry)\

	for w in Worshippers:
		Worshipper: Type.Worshipper_mJSON = cast(Type.Worshipper_mJSON, File.JSON_Read(f"{w}/Worshipper.json"));

		Dependencies_Hard: str = "<ul>";
		if len(Worshipper["Module"]["Compatibility"]["Dependencies"]["Hard"]) <= 0:
			Dependencies_Hard += "<h4>None</h4>";
		else:
			for d in Worshipper["Module"]["Compatibility"]["Dependencies"]["Hard"]:
				Dependencies_Hard += f"<a href=\"#{d}\"><p><c>{d}</c></p></a>";
		Dependencies_Hard += "</ul>";


		Dependencies_Soft: str = "<ul>";
		if len(Worshipper["Module"]["Compatibility"]["Dependencies"]["Soft"]) <= 0:
			Dependencies_Soft += "<h4>None</h4>";
		else:
			for d in Worshipper["Module"]["Compatibility"]["Dependencies"]["Soft"]:
				Dependencies_Soft += f"<a href=\"#{d}\"><p><c>{d}</c></p></a>";
		Dependencies_Soft += "</ul>";


		Dependencies_Breaking: str = "<ul>";
		if len(Worshipper["Module"]["Compatibility"]["Dependencies"]["Breaking"]) <= 0:
			Dependencies_Breaking += "<h4>None</h4>";
		else:
			for d in Worshipper["Module"]["Compatibility"]["Dependencies"]["Breaking"]:
				Dependencies_Breaking += f"<a href=\"#{d}\"><p><c>{d}</c></p></a>";
		Dependencies_Breaking += "</ul>";

		Dependencies_Patches: str = "<ul>";
		if (not File.Exists(f"{w}/_PATCHES")): Dependencies_Patches += "<h4>None</h4>";
		else:
			for f in File.List(f"{w}/_PATCHES")[0]:
				for fsub in File.List(f"{w}/_PATCHES/{f}")[0]:
					Dependencies_Patches += f"<a href=\"#{f}/{fsub}\"><p><c>{f}/{fsub}</c></p></a>";
		Dependencies_Patches += "</ul>";

		Options: str = ""; Variant: str = "";
		for v in Worshipper["Module"]["Variants"]:
			# Janky, used for Option Detection per Variant
			if (f"{Worshipper["Info"]["Internal"]}+{v}" in uJSON["Misono"]["Modules"]["Enabled"]):
				Variant = v;

			Options += tHTML_Options\
.replace("{VARIANT}", v)\
.replace("{DESCRIPTION}", cast(str, File.Read(f"{w}/{v}.md")) if (File.Exists(f"{w}/{v}.md")) else f"")\
.replace("{INTERNAL}", Worshipper["Info"]["Internal"])\
.replace("{PREVIEW}", Worshipper["Info"]["Preview"][v])\
.replace("{STATUS}", "Module_Enabled" if (f"{Worshipper["Info"]["Internal"]}+{v}" in uJSON["Misono"]["Modules"]["Enabled"]) else "");


		Options += tHTML_Option_Disable\
.replace("{NAME}", Worshipper["Info"]["Name"])\
.replace("{INTERNAL}", Worshipper["Info"]["Internal"])\
.replace("{STATUS}", "Module_Enabled" if (Worshipper["Info"]["Internal"] in uJSON["Misono"]["Modules"]["Disabled"]) else "");





		dHTML += tHTML_Module\
.replace("{NAME}", Worshipper["Info"]["Name"])\
.replace("{INTERNAL}", Worshipper["Info"]["Internal"])\
.replace("{DESCRIPTION}", cast(str, File.Read(f"{w}/Description.md")) if (File.Exists(f"{w}/Description.md")) else "<q class='Source'><p>No Description.md was found!</p></q>")\
.replace("{PREVIEW_MAIN}", Worshipper["Info"]["Preview"][Worshipper["Module"]["Variants"][0]])\
.replace("{DEPENDENCIES_HARD}", Dependencies_Hard)\
.replace("{DEPENDENCIES_SOFT}", Dependencies_Soft)\
.replace("{DEPENDENCIES_BREAKING}", Dependencies_Breaking)\
.replace("{DEPENDENCIES_PATCHES}", Dependencies_Patches)\
.replace("{OPTIONS}", Options)\
.replace("{STATUS}", "Module_Enabled" if (Worshipper["Info"]["Internal"] in [m.split("+")[0] for m in uJSON["Misono"]["Modules"]["Enabled"]]) else "Module_Disabled")\

		if (Variant != ""):
			settings: dict[str, dict[str, Type.Worshipper_moduleSettings]] = Worshipper["Module"]["Settings"];
			Settings: dict[str, Type.Worshipper_moduleSettings] = {}; 
			if ("¤" in settings.keys()): Settings.update(settings["¤"]);
			if (Variant in settings.keys()): Settings.update(settings[Variant]);
			del settings;
			if (len(Settings.keys()) != 0): dHTML += "<br><div class='Flex_Grid Flex_Wrap'>";
			for s in Settings.keys():
				dHTML += f"<TSNJS_Object Component='Misono_Configure' Arguments='{Worshipper['Info']['Internal']}/{Variant}/{s}'></TSNJS_Object>" # [!] Dependency on TSNJS
			if (len(Settings.keys()) != 0): dHTML += "</div>";

		dHTML += "<br>" * 8;





	return dHTML;










""" Module Status API """
@API.put("/API/v1/Module/Disable/{Module}", tags=["Configurator"])
async def Configurator_Module_Disable(R: fastapi.Request, Module: str) -> dict[str, Any]:
	try: JSON: dict[str, Any] = await R.json();
	except: return API_Error(400, "Invalid JSON.");
	if ("Token" not in JSON.keys()): return API_Error(400, "Token not specified.");


	uJSON: bool | Type.Misono_JSON = Account.Authentification.Token.Verify(JSON["Token"]);
	if (type(uJSON) == bool): return API_Error(403, "Invalid Token");
	t: tuple[bool, Type.Misono_JSON | str] = Misono.Telemetry.Process(R, uJSON, "Configured");
	if (t): Account.Data.Save.User(uJSON["Account"]["UUID"], cast(Type.Misono_JSON, t[1]));
	uJSON = cast(Type.Misono_JSON, t[1]);



	Mods: dict[str, str] = Misono.Parser.Get.Modules(uJSON["Misono"]["Branch"]); # pyright: ignore[reportArgumentType]
	iMods: set[str] = set();
	for m in Mods.keys():
		internal, variant = m.split("+");
		iMods.add(internal);
		del internal; del variant;

	if (Module not in iMods): return API_Error(404, f"Module \"{Module}\" does not exist.");
	del iMods;

	if (Module not in uJSON["Misono"]["Modules"]["Disabled"]):
		for m in uJSON["Misono"]["Modules"]["Enabled"]:
			internal, variant = m.split("+");
			if (internal == Module): uJSON["Misono"]["Modules"]["Enabled"].remove(m);
			del internal; del variant;
	
		uJSON["Misono"]["Modules"]["Disabled"].append(Module);
		Account.Data.Save.User(uJSON["Account"]["UUID"], uJSON);

	return { "Status": 200 };



@API.put("/API/v1/Module/Enable/{Module}/{Variant}", tags=["Configurator"])
async def Configurator_Module_Enable(R: fastapi.Request, Module: str, Variant: str) -> dict[str, Any]:
	Module_Pair: str = f"{Module}+{Variant}";
	try: JSON: dict[str, Any] = await R.json();
	except: return API_Error(400, "Invalid JSON.");
	if ("Token" not in JSON.keys()): return API_Error(400, "Token not specified.");


	uJSON: bool | Type.Misono_JSON = Account.Authentification.Token.Verify(JSON["Token"]);
	if (type(uJSON) == bool): return API_Error(403, "Invalid Token");
	t: tuple[bool, Type.Misono_JSON | str] = Misono.Telemetry.Process(R, uJSON, "Configured");
	if (t): Account.Data.Save.User(uJSON["Account"]["UUID"], cast(Type.Misono_JSON, t[1]));
	uJSON = cast(Type.Misono_JSON, t[1]);



	Mods: dict[str, str] = Misono.Parser.Get.Modules(uJSON["Misono"]["Branch"]); # pyright: ignore[reportArgumentType]
	iMods: set[str] = set();
	for m in Mods.keys():
		internal, variant = m.split("+");
		iMods.add(internal);
	
	if (Module not in iMods): return API_Error(404, f"Module \"\" does not exist.");
	if (Module_Pair not in Mods.keys()): return API_Error(404, f"Variant \"{Variant}\" does not exist for Module \"{Module}\".");
	del iMods;

	if (Module_Pair not in uJSON["Misono"]["Modules"]["Enabled"]):
		# Avoid Duplicates
		for m in uJSON["Misono"]["Modules"]["Enabled"]: 
			internal, variant = m.split("+");
			if (internal == Module): uJSON["Misono"]["Modules"]["Enabled"].remove(m);

		# Make sure to not have the same module being disabled too
		for m in uJSON["Misono"]["Modules"]["Disabled"]:
			if (m == Module): uJSON["Misono"]["Modules"]["Disabled"].remove(m);
	
		uJSON["Misono"]["Modules"]["Enabled"].append(f"{Module}+{Variant}");
		Account.Data.Save.User(uJSON["Account"]["UUID"], uJSON);

	return { "Status": 200 };










""" Module Configuration API"""
@API.put("/API/v1/Module/Configure/{Module}/{Variant}/{Option}", tags=["Configurator"])
async def Configurator_Config_Edit(R: fastapi.Request, Module: str, Variant: str, Option: str) -> dict[str, Any]:
	# Token verification and telemetry
	Module_Pair: str = f"{Module}+{Variant}";
	try: JSON: dict[str, Any] = await R.json();
	except: return API_Error(400, "Invalid JSON.");
	if ("Token" not in JSON.keys()): return API_Error(400, "Token not specified.");


	uJSON: bool | Type.Misono_JSON = Account.Authentification.Token.Verify(JSON["Token"]);
	if (type(uJSON) == bool): return API_Error(403, "Invalid Token");
	t: tuple[bool, Type.Misono_JSON | str] = Misono.Telemetry.Process(R, uJSON, "Configured");
	if (t): Account.Data.Save.User(uJSON["Account"]["UUID"], cast(Type.Misono_JSON, t[1]));
	uJSON = cast(Type.Misono_JSON, t[1]);



	# Verify module existance
	Mods: dict[str, str] = Misono.Parser.Get.Modules(uJSON["Misono"]["Branch"]); # pyright: ignore[reportArgumentType]
	iMods: set[str] = set();
	for m in Mods.keys():
		internal, variant = m.split("+");
		iMods.add(internal);
		del variant;

	if (Module not in iMods): return API_Error(404, f"Module \"\" does not exist.");
	if (Module_Pair not in Mods.keys()): return API_Error(404, f"Variant \"{Variant}\" does not exist for Module \"{Module}\".");
	del iMods;





	# Find default settings (type checking)
	Path: str = '/'.join(Mods[Module_Pair].split("/")[:-1]);
	settings: dict[str, dict[str, Type.Worshipper_moduleSettings]] = cast(
		Type.Worshipper_mJSON, File.JSON_Read(f"{Path}/Worshipper.json")
	)["Module"]["Settings"];
	Settings: dict[str, Type.Worshipper_moduleSettings] = {};
	if ("¤" in settings): Settings.update(settings["¤"]);
	if (Variant in settings): Settings.update(settings[Variant]);
	del settings;
	if (Option not in Settings): return API_Error(404, f"Option \"{Option}\" for {Module_Pair} does not exist.");
	Default: Type.Worshipper_moduleSettings = Settings[Option];
	del Settings;


	if ("Condition" not in JSON.keys()): return API_Error(400, "Condition not specified.");
								# Type.moduleSettings_Condition
	if (JSON["Condition"] not in ["Static", "Random", "Timed"]): return API_Error(400, f"Invalid \"{JSON['Condition']}\" condition specified.");
	if ("Value" not in JSON.keys()): return API_Error(400, f"Value not specified.");



	# Sanitazation
	match JSON["Condition"]: # Type.moduleSettings_Condition
		case "Static":
			if (type(JSON["Value"]) != str): return API_Error(400, "Invalid Value.");

			if (Default["Type"] == "Number"):
				try: int(JSON["Value"]);
				except: return API_Error(400, "Invalid static datatype.");


		case "Random":
			if (type(JSON["Value"]) != list): return API_Error(400, "Invalid Value.");

			if (Default["Type"] == "Number"):
				for i, v in enumerate(JSON["Value"]):
					try: int(v);
					except: return API_Error(400, f"Invalid random datatype at position {i}.");

		case "Timed":
			if (type(JSON["Value"]) != dict): return API_Error(400, "Invalid Value.");
			for i, key in enumerate(JSON["Value"].keys()):
				error: bool = False;
				try: int(key);
				except: error = True;
				if (error): return API_Error(400, f"Invalid Unix Value at position {i}.");

			if (Default["Type"] == "Number"):
				for i, v in enumerate(JSON["Value"]):
					try: int(v);
					except: return API_Error(400, f"Invalid timed datatype at position {i}.");



	if (Module_Pair not in uJSON["Misono"]["Preferences"]["Modules"]): uJSON["Misono"]["Preferences"]["Modules"][Module_Pair] = {};
	uJSON["Misono"]["Preferences"]["Modules"][Module_Pair][Option] = {
		"Condition": JSON["Condition"],
		"Value": JSON["Value"]
	};
	Account.Data.Save.User(uJSON["Account"]["UUID"], uJSON);



	return { "Status": 200 };





@API.delete("/API/v1/Module/Configure/{Module}/{Variant}/{Option}", tags=["Configurator"])
async def Configurator_Config_Delete(R: fastapi.Request, Module: str, Variant: str, Option: str) -> dict[str, Any]:
	# Token verification and telemetry
	Module_Pair: str = f"{Module}+{Variant}";
	try: JSON: dict[str, Any] = await R.json();
	except: return API_Error(400, "Invalid JSON.");
	if ("Token" not in JSON.keys()): return API_Error(400, "Token not specified.");


	uJSON: bool | Type.Misono_JSON = Account.Authentification.Token.Verify(JSON["Token"]);
	if (type(uJSON) == bool): return API_Error(403, "Invalid Token");
	t: tuple[bool, Type.Misono_JSON | str] = Misono.Telemetry.Process(R, uJSON, "Configured");
	if (t): Account.Data.Save.User(uJSON["Account"]["UUID"], cast(Type.Misono_JSON, t[1]));
	uJSON = cast(Type.Misono_JSON, t[1]);



	if (Module_Pair not in uJSON["Misono"]["Preferences"]["Modules"].keys()):
		return API_Error(404, "Module was already not configured.");

	if (Option not in uJSON["Misono"]["Preferences"]["Modules"][Module_Pair].keys()):
		return API_Error(404, "Module Option was already not modified.");



	del uJSON["Misono"]["Preferences"]["Modules"][Module_Pair][Option];
	Account.Data.Save.User(uJSON["Account"]["UUID"], uJSON);
	return { "Status": 200 };





@API.post("/API/v1/Module/Configure/{Module}/{Variant}/{Option}", tags=["Configurator"])
async def Configurator_Config_Get(R: fastapi.Request, Module: str, Variant: str, Option: str) -> dict[str, Any]:
	# Token verification and telemetry
	Module_Pair: str = f"{Module}+{Variant}";
	try: JSON: dict[str, Any] = await R.json();
	except: return API_Error(400, "Invalid JSON.");
	if ("Token" not in JSON.keys()): return API_Error(400, "Token not specified.");


	uJSON: bool | Type.Misono_JSON = Account.Authentification.Token.Verify(JSON["Token"]);
	if (type(uJSON) == bool): return API_Error(403, "Invalid Token");
	t: tuple[bool, Type.Misono_JSON | str] = Misono.Telemetry.Process(R, uJSON, "Configured");
	if (t): Account.Data.Save.User(uJSON["Account"]["UUID"], cast(Type.Misono_JSON, t[1]));
	uJSON = cast(Type.Misono_JSON, t[1]);


	# Verify module existance
	Mods: dict[str, str] = Misono.Parser.Get.Modules(uJSON["Misono"]["Branch"]); # pyright: ignore[reportArgumentType]
	iMods: set[str] = set();
	for m in Mods.keys():
		internal, variant = m.split("+");
		iMods.add(internal);
		del variant;

	if (Module not in iMods): return API_Error(404, f"Module \"\" does not exist.");
	if (Module_Pair not in Mods.keys()): return API_Error(404, f"Variant \"{Variant}\" does not exist for Module \"{Module}\".");
	del iMods;





	# Find default settings
	Path: str = '/'.join(Mods[Module_Pair].split("/")[:-1]);
	settings: dict[str, dict[str, Type.Worshipper_moduleSettings]] = cast(
		Type.Worshipper_mJSON, File.JSON_Read(f"{Path}/Worshipper.json")
	)["Module"]["Settings"];

	Settings: dict[str, Type.Worshipper_moduleSettings] = {};
	if ("¤" in settings): Settings.update(settings["¤"]);
	if (Variant in settings): Settings.update(settings[Variant]);
	del settings;
	if (Option not in Settings): return API_Error(404, f"Option \"{Option}\" for {Module_Pair} does not exist.");
	Default: Type.Worshipper_moduleSettings = Settings[Option];
	del Settings;

	Condition: Type.moduleSettings_Condition = Default["Condition"];
	Value: Type.moduleSettings_Values = Default["Default"];


	# Apply User Configuration
	if (Module_Pair in uJSON["Misono"]["Preferences"]["Modules"].keys()):
		if (Option in uJSON["Misono"]["Preferences"]["Modules"][Module_Pair].keys()):
			Condition = uJSON["Misono"]["Preferences"]["Modules"][Module_Pair][Option]["Condition"];
			Value = uJSON["Misono"]["Preferences"]["Modules"][Module_Pair][Option]["Value"];


	return {
		"Status": 200,
		"Condition": Condition,
		"Value": Value,
		"Default": Default["Default"],
		"Description": File.Read(f"{Path}/{Variant}_{Option}.md") if (File.Exists(f"{Path}/{Variant}_{Option}.md")) else "*Option does not have any description.*"
	};