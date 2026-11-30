from ..Globals import *;



def Process(R: fastapi.Request, uJSON: Type.Misono_JSON, Key: Literal["Fetched", "Configured"]) -> tuple[bool, Type.Misono_JSON | str]:
	global U_Logged;
	IP: str | None = R.headers.get("CF-Connecting-IP");
	UA: str | None = R.headers.get("User-Agent");

	if (not IP): return (False, "Invalid IP Address");
	if (not UA or "Discordbot" in UA): return (False, "Invalid User-Agent");



	try:
		for u in U_Logged:
			if (u[0] == uJSON["Account"]["UUID"]):
				U_Logged.remove(u);

		# Cleanup logins since over 24 hours ago
		U_tClean: list[tuple[str, int]] = [];
		for u in U_Logged:
			if ((u[1] + Time.Unit_Unix.Day) < Time.Get_Unix()):
				U_tClean.append(u);
		for u in U_tClean: U_Logged.remove(u);
		del U_tClean;

		# Finally add the user to the Logged ones, Dawn if telemetry disabled.
		if (uJSON["Account"]["Telemetry"]["Active"]):
			U_Logged.append((uJSON["Account"]["UUID"], Time.Get_Unix()));
		else:
			U_Logged.append((uJSON["Account"]["UUID"], Time.Get_Dawn(Time.Get_Unix()))); # type: ignore
		File.JSON_Write("Logged.json", U_Logged);
	except: pass;



	# General Telemetry
	if (not uJSON["Account"]["Telemetry"]["Active"]):
		uJSON["Account"]["Telemetry"][f"Last{Key}"] = Time.Get_Dawn(Time.Get_Unix()); # pyright: ignore[reportGeneralTypeIssues]
		return (True, uJSON);

	uJSON["Account"]["Telemetry"]["Fetched"] += 1;
	uJSON["Account"]["Telemetry"][f"Last{Key}"] = Time.Get_Unix(); # pyright: ignore[reportGeneralTypeIssues]
	if (IP not in uJSON["Account"]["Telemetry"][f"ip{Key}"].keys()): # pyright: ignore[reportGeneralTypeIssues]
		uJSON["Account"]["Telemetry"][f"ip{Key}"][IP] = [ # pyright: ignore[reportGeneralTypeIssues]
			Time.Get_Unix(),
			UA,
			1
		 ];
	else:
		uJSON["Account"]["Telemetry"][f"ip{Key}"][IP] = ( # pyright: ignore[reportGeneralTypeIssues]
			Time.Get_Unix(),
			UA,
			uJSON["Account"]["Telemetry"][f"ip{Key}"][IP][2] + 1 # pyright: ignore[reportGeneralTypeIssues]
		);

	os: str | None = None;
	for m in re.compile(r"Mozilla/\S+ (\(.*?\))").finditer(UA):
		g = m.group(0)[1:-1].split(";");
		os = g[1].strip();
	if (not os): return (False, "Invalid User-Agent");

	if (Key == "Fetched"):
		uJSON["Account"]["Telemetry"]["OS"] = os;
		uJSON["Account"]["Telemetry"]["usesApp"] = True if ("discord" in UA and "Electron" in UA) else False;

	return (True, uJSON);