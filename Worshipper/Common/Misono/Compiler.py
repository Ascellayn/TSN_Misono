from ..Globals import *;

GitHub_CachedUT: int = -1;
GitHub_Cached: list[str] = [];





def Apply_Settings(Path: str, Variant: str, cCSS: str, uJSON: Type.Misono_JSON) -> str:
	worshipper: Type.Worshipper_mJSON = cast(Type.Worshipper_mJSON, File.JSON_Read(f"{'/'.join(Path.split('/')[:-1])}/Worshipper.json"));
	if (len(worshipper["Module"]["Settings"].keys()) == 0): return cCSS;
	Log.Info(f"Applying {uJSON['Account']['UUID']} settings for {worshipper['Info']['Internal']}+{Variant}...");
	Module_Pair: str = worshipper["Info"]["Internal"] + "+" + Variant;

	modulesettings: dict[str, dict[str, Type.Worshipper_moduleSettings]] = worshipper["Module"]["Settings"];
	Settings: dict[str, Type.Worshipper_moduleSettings] = {};
	if ("¤" in modulesettings.keys()): Settings.update(modulesettings["¤"]);
	if (Variant in modulesettings.keys()): Settings.update(modulesettings[Variant]);

	# Cleanup
	del Variant;
	del worshipper;
	del modulesettings;


	# Global Settings
	for opt in Settings.keys():
		placeholder: str = Settings[opt]["Placeholder"];
		condition: Type.moduleSettings_Condition = Settings[opt]["Condition"];
		value: Type.moduleSettings_Values = Settings[opt]["Default"];


		if (
			Module_Pair in uJSON["Misono"]["Preferences"]["Modules"].keys()
			and
			opt in uJSON["Misono"]["Preferences"]["Modules"][Module_Pair].keys()
		):
			condition = uJSON["Misono"]["Preferences"]["Modules"][Module_Pair][opt]["Condition"];
			value = uJSON["Misono"]["Preferences"]["Modules"][Module_Pair][opt]["Value"];


		match condition:
			case "Timed":
				tvalue: dict[str, str] = cast(dict[str, str], value);

				hour: int = Time.Get_Unix() - Time.Get_Dawn(Time.Get_Unix()); # pyright: ignore[reportAssignmentType]
				inserted: str = "TIMED PLACEHOLDER ERROR";
				for key in tvalue.keys():
					key = int(key);
					if (hour > key): inserted = tvalue[str(key)]; # type: ignore
					else: break;
				cCSS = cCSS.replace(f"$({placeholder})", inserted);
				del tvalue;

			case "Random":
				rvalue: list[str] = cast(list[str], value);
				cCSS = cCSS.replace(
					f"$({placeholder})",
					rvalue[
						random.randint(0, len(rvalue) - 1)
					]
				);
				del rvalue;

			case "Static":
				svalue: str = cast(str, value);
				cCSS = cCSS.replace(f"$({placeholder})", svalue);
				del svalue;


	Log.Awaited().OK();
	return cCSS;





def Combine(Path: str) -> str:
	Log.Info(f"Combining {Path}...");
	Compiled: str = "";

	Tree: File.Folder_Contents = File.List(Path);
	for f in Tree[1]:
		if (f.endswith(".css")):
			Compiled += cast(str, File.Read(f"{Path}/{f}"));
	for f in Tree[0]: Compiled += Combine(f"{Path}/{f}");

	Log.Awaited().OK(f"{len(Compiled)} Bytes");
	return Compiled;



def Minify(cCSS: str) -> str:
	Log.Debug(f"Minifying {len(cCSS)} lines...");
	cCSS = cCSS.replace("\t", "");
	cCSS = re.sub(r"/\*.*\*/", "", cCSS);
	cCSS = cCSS.replace("\n", "");
	cCSS = cCSS.replace(f"\\br\\", f"\\\n");
	Log.Awaited().OK();
	return cCSS;



def Compile(Path: str) -> str:
	cCSS: str = Combine(Path);
	return Minify(cCSS);





def GitHub_Stars() -> str:
	global GitHub_Cached, GitHub_CachedUT;
	if (Time.Get_Unix() - GitHub_CachedUT < Time.Unit_Unix.Day):
		return " - ".join(GitHub_Cached);

	Log.Warning(f"Acquiring new GitHub Stars...");
	R: httpx.Response = httpx.get("https://api.github.com/repos/Ascellayn/TSN_Misono/stargazers", headers={
		"Accept": "application/vnd.github+json",
		"Authorization": f"Bearer {GITHUB_TOKEN}",
		"X-GitHub-Api-Version": "2026-03-10"
	});
	if (R.status_code != 200): return f"Failed to automatically fetch people who starred the GitHub Repository! (Status Code: {R.status_code})";
	STARS: list[dict[str, Any]] = R.json();
	GitHub_Cached = [];
	for u in STARS:
		if (u["login"] != "Ascellayn"):
			GitHub_Cached.append(u["login"]);

	GitHub_CachedUT = Time.Get_Unix();
	return " - ".join(GitHub_Cached);