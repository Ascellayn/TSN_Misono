from .Globals import *;
import enum;



type moduleSettings_Condition = Literal["Static", "Random", "Timed"];
type moduleSettings_Values = dict[int, str | int] | list[str | int] | str | int;



class Branch(enum.Enum):
	Eleison = 0;
	Stable = 1;


class Misono_Preference(TypedDict):
	Condition: moduleSettings_Condition;
	Value: moduleSettings_Values;

class Misono_PreferenceClass(TypedDict):
	Modules: dict[str, dict[str, Misono_Preference]];
	Addons: dict[str, dict[str, Misono_Preference]];

class Misono_Toggled(TypedDict):
	Enabled: list[str];
	Disabled: list[str];

class Misono_Config(TypedDict):
	Branch: Branch;
	Modules: Misono_Toggled;
	Addons: Misono_Toggled;
	Preferences: Misono_PreferenceClass;

class Misono_Telemetry(TypedDict):
	Active: bool;
	Fetched: int;
	LastFetched: int;
	LastConfigured: int;
	OS: str | None;
	usesApp: bool;
	ipFetched: dict[str, tuple[int, str, str, int]];
	ipConfigured: dict[str, tuple[int, str, int]];

class Misono_Account(TypedDict):
	UUID: str;
	Created: int;
	nthUser: int;
	Telemetry: Misono_Telemetry;

class Misono_Restriction(TypedDict):
	Active: bool;
	Reason: str | None;



class Misono_JSON(TypedDict):
	Restriction: Misono_Restriction;
	Account: Misono_Account;
	Misono: Misono_Config;





class Worshipper_Socials(TypedDict):
	Discord: Optional[str];
	GitHub: Optional[str];


class Worshipper_Info(TypedDict):
	Name: str;
	Internal: str;
	Preview: dict[str, str];

class Worshipper_fullInfo(Worshipper_Info):
	Version: list[int];
	Authors: list[str];
	License: str;
	License_URL: Optional[str];
	Socials: Optional[Worshipper_Socials];





class Worshipper_Dependencies(TypedDict):
	Hard: list[str];
	Soft: list[str];
	Breaking: list[str];



class Worshipper_Compatibility(TypedDict):
	Dependencies: Worshipper_Dependencies;

class Worshipper_fullCompatibility(Worshipper_Compatibility):
	Misono_Branch: Branch;
	Misono_Version: list[int];



class Worshipper_addonDetails(TypedDict):
	Compatibility: Worshipper_fullCompatibility;
	Variants: list[str];
	Settings: tuple[
		str, str, str | tuple[str, ...]
	];



class Worshipper_moduleSettings(TypedDict):
	Placeholder: str;
	Type: Literal["Text", "Number"];
	Condition: moduleSettings_Condition;
	Default: moduleSettings_Values;



class Worshipper_moduleDetails(TypedDict):
	Compatibility: Worshipper_Compatibility;
	Variants: list[str];
	Settings: dict[str, dict[str, Worshipper_moduleSettings]];

class Worshipper_addonJSON(TypedDict):
	Info: Worshipper_Info;
	Module: Worshipper_addonDetails;

class Worshipper_mJSON(TypedDict):
	Info: Worshipper_Info;
	Module: Worshipper_moduleDetails;





class Worshipper_API(TypedDict):
	Registration: bool;
	UserCount: int;

class Worshipper_CSS(TypedDict):
	Header: str;
	Footer: str;
	Welcome: str;
	Alert: str;

class Worshipper_Config(TypedDict):
	API: Worshipper_API;
	CSS: Worshipper_CSS;