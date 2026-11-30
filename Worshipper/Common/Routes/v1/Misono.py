from ...Globals import *;
from ... import Account;
from ... import Misono;





""" Misono """
@API.get("/CSS/{Token}", tags=["Misono Theme"])
def Misono_CSS(R: fastapi.Request, Token: str) -> fastapi.responses.PlainTextResponse:
	# AUTHENTIFICATION
	ujson = Account.Authentification.Token.Verify(Token);
	if (type(ujson) == bool): Log.Stateless("Invalid Token"); return CSS_Error("Authentification Failed", "Invalid Token, could not log into Misono!\\aGo to https://misono.sirio-network.com and create a new account.\\a\\a The Misono Server Slam has ended and Misono is now under Closed Alpha! Thank you to all the 37 people who've tried Misono.\\a If you wish to continue using Misono, consider joining the TSN Discord and ask to be part of the Closed Alpha! (Or you can stay up to date about its public release there too.)\\a");
	uJSON: Type.Misono_JSON = cast(Type.Misono_JSON, ujson); del ujson;
	Log.Stateless(f"\"{uJSON['Account']['UUID']}\" logged on.");

	# BANS
	if (uJSON["Restriction"]["Active"]):
		Log.Stateless(f"\"{uJSON['Account']['UUID']}\" is restricted: \"{uJSON["Restriction"]["Reason"]}\"");
		return CSS_Error("Account has been restricted.", str(uJSON["Restriction"]["Reason"]));



	# GENERIC VARIABLES
	cJSON: Type.Worshipper_Config = cast(Type.Worshipper_Config, File.JSON_Read("Config.json"));
	str_Alert: str = "";
	str_Debug: str = "";
	cCSS: str = cJSON["CSS"]["Header"] + "\n\n";



	# Telemetry
	result: tuple[bool, Type.Misono_JSON | str] = Misono.Telemetry.Process(R, uJSON, "Fetched");
	if (not result[0]): return CSS_Error("Telemetry Error", cast(str, result[1]));
	uJSON = cast(Type.Misono_JSON, result[1]);



	# SANITAZATION / HANDLE UPDATES / GET USER MODULES
	match uJSON["Misono"]["Branch"]:
		case Type.Branch.Eleison.value: Branch: str = "Eleison";
		case Type.Branch.Stable.value: Branch: str = "Stable";
		case _: return CSS_Error("Invalid Branch", f"The branch of ID \"{uJSON['Misono']['Branch']}\" does not exist!\\aGo to https://misono.sirio-network.com and reset your selected Misono Branch.");

	try:
		Mod_Path: dict[str, str] = Misono.Parser.Get.Modules(uJSON["Misono"]["Branch"]);
		AMods: set[str] = set();
		for m in Mod_Path.keys():
			internal, variant = m.split("+");
			AMods.add(internal);
			del internal; del variant;

		mod_default: list[str] = cast(list[str], File.JSON_Read(f"../Misono_CSS/{Branch}/Defaults.json"));
		mods_default: set[str] = set();
		for m in mod_default:
			internal, variant = m.split("+");
			mods_default.add(internal);
			del internal; del variant;


		mods_user: list[str] = []; Mods_EnabledPair: list[str] = [];
		mods_ienabled: list[str] = []; mods_idisabled: list[str] = []; # Invalids


		for m in uJSON["Misono"]["Modules"]["Enabled"]:
			if (m in Mod_Path.keys()): mods_user.append(m.split("+")[0]); Mods_EnabledPair.append(m);
			else: mods_ienabled.append(m);

		for m in uJSON["Misono"]["Modules"]["Disabled"]:
			if (m in AMods): mods_user.append(m);
			else: mods_idisabled.append(m);


		# Add missing defaults
		if (not any(m in [*mods_default, *Mod_Path.keys()] for m in mods_user)): str_Alert += "\\aNEW ENABLED BY DEFAULT MODULES:\\a";
		for m in mod_default:
			if (m not in mods_user and m.split("+")[0] not in mods_user):
				str_Alert += f"- {m}\\a";
				uJSON["Misono"]["Modules"]["Enabled"].append(m);
				Mods_EnabledPair.append(m);


		# Remove bad entries
		if (len(mods_ienabled) > 0):
			str_Alert += "\\aINVALID ENABLED MODULES:\\a";
			for m in mods_ienabled:
				str_Alert += f"- {m}\\a";
				uJSON["Misono"]["Modules"]["Enabled"].remove(m);

		if (len(mods_idisabled) > 0):
			str_Alert += "INVALID DISABLED MODULES:\\a";
			for m in mods_idisabled:
				str_Alert += f"- {m}\\a";
				uJSON["Misono"]["Modules"]["Disabled"].remove(m);


		# Correct Orders...
		indicies: dict[str, int] = {m: i for i, m in enumerate(Mod_Path.keys())};
		uJSON["Misono"]["Modules"]["Enabled"] = sorted(uJSON["Misono"]["Modules"]["Enabled"], key=lambda M: indicies.get(M, float("inf")));
		uJSON["Misono"]["Modules"]["Disabled"] = sorted(uJSON["Misono"]["Modules"]["Disabled"], key=lambda M: indicies.get(M, float("inf")));
		Mods_EnabledPair = sorted(uJSON["Misono"]["Modules"]["Enabled"], key=lambda M: indicies.get(M, float("inf")));

		if (uJSON != Account.Authentification.Token.Verify(Token)):
			Log.Info(f"Update \"{uJSON['Account']['UUID']}\"...");
			Account.Data.Save.User(uJSON["Account"]["UUID"], uJSON);

		# Cleanup
		del AMods;
		del mod_default; del mods_default;
		del mods_user;
		del mods_ienabled; del mods_idisabled;
		del indicies;

	except Exception as Except:
		return CSS_Critical("SERVER - User Module Selection Sanitazation encountered an Exception", str(Except));







	try:
		Log.Info(f"Compilling {len(Mods_EnabledPair)} modules...");
		C_Init: float = Time.Get_Unix(True);

		if (len(Mods_EnabledPair) <= 0):
			return CSS_Error("Uhm. Are we dead ass?", "You selected no Misono Modules... Go to the Misono Configurator and enable something from the theme.");

		str_Debug += "LOADED MODULES:\\a";
		for m in Mods_EnabledPair:
			css_mod: str = "";
			ut_compile: float = Time.Get_Unix(True);
			# Check for Common Files accross variants 
			cfolder: str = "/".join(Mod_Path[m].split("/")[:-1]) + "/_COMMON/";
			if (File.Exists(cfolder)):
				Log.Stateless(f"\tAdding Variant Commons @ {cfolder}...");
				css_modfile: str = Misono.Compiler.Compile(cfolder);
				str_Debug += f"- {m.split("+")[0]}/_Common ({len(css_modfile)} Bytes) // {round((Time.Get_Unix(True) - ut_compile) * 1000)}ms\\a";
				css_mod += css_modfile;
				Log.Awaited().OK(f"{round((Time.Get_Unix(True) - ut_compile) * 1000)}ms - {(len(css_modfile))} Bytes");
				del css_modfile;



			# Add Module Variant CSS
			ut_compile: float = Time.Get_Unix(True);
			Log.Stateless(f"\tCompiling {m} @ {Mod_Path[m]}...");
			css_modfile: str = Misono.Compiler.Compile(Mod_Path[m]);
			str_Debug += f"- {m} @ {Mod_Path[m]} ({len(css_modfile)} Bytes) // {round((Time.Get_Unix(True) - ut_compile) * 1000)}ms\\a";
			css_mod += css_modfile;
			Log.Awaited().OK(f"{round((Time.Get_Unix(True) - ut_compile) * 1000)}ms - {(len(css_modfile))} Bytes");
			del css_modfile;



			# Check for ¤ Patches
			ut_compile: float = Time.Get_Unix(True);
			path_patch: str = "/".join(Mod_Path[m].split("/")[:-1]) + "/_PATCHES/¤";
			if (File.Exists(path_patch)):
				for pf in File.List(path_patch)[0]:
					if (pf in Mods_EnabledPair or pf in [x.split("+")[0] for x in Mods_EnabledPair]):
						Log.Stateless(f"\tPatching {pf} @ {path_patch}/{pf}...");
						css_modfile: str = Misono.Compiler.Compile(f"{path_patch}/{pf}");
						str_Debug += f"- ¤/{pf} @ {path_patch}/{pf} ({len(css_modfile)} Bytes) // {round((Time.Get_Unix(True) - ut_compile) * 1000)}ms\\a";
						css_mod += css_modfile;
						Log.Awaited().OK(f"{round((Time.Get_Unix(True) - ut_compile) * 1000)}ms - {(len(css_modfile))} Bytes");
						del css_modfile;


			# Check for per module branch Patches
			ut_compile: float = Time.Get_Unix(True);
			path_patch: str = "/".join(Mod_Path[m].split("/")[:-1]) + "/_PATCHES/" + m.split("+")[1];
			if (File.Exists(path_patch)):
				for pf in File.List(path_patch)[0]:
					if (pf in Mods_EnabledPair or pf in [x.split("+")[0] for x in Mods_EnabledPair]):
						Log.Stateless(f"\tPatching {pf} @ {path_patch}/{pf}...");
						css_modfile: str = Misono.Compiler.Compile(f"{path_patch}/{pf}");
						str_Debug += f"- {m}/{pf} @ {path_patch}/{pf} ({len(css_modfile)} Bytes) // {round((Time.Get_Unix(True) - ut_compile) * 1000)}ms\\a";
						css_mod += css_modfile;
						Log.Awaited().OK(f"{round((Time.Get_Unix(True) - ut_compile) * 1000)}ms - {(len(css_modfile))} Bytes");
						del css_modfile;
			del path_patch;



			# Apply user settings
			cCSS += Misono.Compiler.Apply_Settings(Mod_Path[m], m.split("+")[1], css_mod, uJSON);
			del css_mod;



		# Minor Cleanup
		del ut_compile; # pyright: ignore[reportPossiblyUnboundVariable]


		# Misono Addons
		str_Debug += "\\aLOADED ADDONS:\\a- The Misono Store isn't available at the moment and thus no addons are available!\\a";



		# Alert String
		if (len(str_Alert) > 0):
			str_Alert += f"\\a\\a Misono tried to automatically correct these errors, this message shouldn't appear again next time you fetch Misono.\\a ";
			if (cJSON["CSS"]["Alert"] != ""): str_Alert += cJSON["CSS"]["Alert"];
			cCSS += cast(str, File.Read("../Misono_CSS/Error/Common.css"));
			cCSS += cast(str, File.Read("../Misono_CSS/Error/Alert.css"));
		elif (cJSON["CSS"]["Alert"] != ""):
			str_Alert += cJSON["CSS"]["Alert"];
			cCSS += cast(str, File.Read("../Misono_CSS/Error/Common.css"));
			cCSS += cast(str, File.Read("../Misono_CSS/Error/Alert.css"));


		# Generic Debug Information
		str_Debug += f"\\a\\a Worshipper Uptime: {Time.Elapsed_String(Time.Get_Unix() - WORSHIPPER_START)}";
		str_Debug += f"\\a {len(cCSS)} bytes - Compilation Time: {round((Time.Get_Unix(True) - C_Init) * 1000)}ms";



		# Placeholders
		cCSS = cCSS.replace("${STRING_WELCOME}", cJSON["CSS"]["Welcome"]);
		cCSS = cCSS.replace("${STRING_USERS}", str(len(U_Logged)));
		cCSS = cCSS.replace("${STRING_DEBUG}", str_Debug.replace(f"../Misono_CSS/{Branch}/", ""));
		cCSS = cCSS.replace("${STRING_ALERT}", str_Alert);
		cCSS = cCSS.replace("${USER_UUID}", uJSON["Account"]["UUID"]);
		cCSS = cCSS.replace("${USER_DATA}", File.json.dumps((uJSON), indent=8).replace("\n", "\\a "));
		cCSS = cCSS.replace("${GITHUB_STARS}", Misono.Compiler.GitHub_Stars());
		cCSS = cCSS.replace("${MISONO_WORSHIPPER_VERSION}", TSN_Abstracter.App_Version());
		cCSS = cCSS.replace("${MISONO_WORSHIPPER_TSNA}", TSN_Abstracter.Version());

		# Footer!
		cCSS += f"\n\n{cJSON['CSS']['Footer']}";
		Log.Awaited().OK(f"{round((Time.Get_Unix(True) - C_Init) * 1000)}ms");
		return fastapi.responses.PlainTextResponse(cCSS, media_type="text/css");
	except Exception as Except:
		Log.Awaited().EXCEPTION(Except);
		return CSS_Critical("SERVER - Compilation Encountered an Exception", str(Except));