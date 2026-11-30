from ..Globals import *;

class Get:
	@staticmethod
	def Worshippers(Path: str) -> list[str]:
		""" Returns set of Worshipper JSON Paths """
		Worshippers: list[str] = [];

		Tree: File.Folder_Contents = File.List(Path);
		for f in Tree[1]:
			if (f == "Worshipper.json"):
				if (Path not in Worshippers):
					Worshippers.append(Path); break;
		for f in Tree[0]: Worshippers += Get.Worshippers(f"{Path}/{f}");

		return Worshippers;



	@staticmethod
	def Modules(Branch: int) -> dict[str, str]:
		""" Get a dictionary of every single Misono Modules available, in the format [INTERNAL]+[VARIANT] with values being the file path """
		match Branch:
			case Type.Branch.Eleison.value: Worshippers: list[str] = Get.Worshippers("../Discord/Eleison");
			case Type.Branch.Stable.value: Worshippers: list[str] = Get.Worshippers("../Discord/Stable");


		Modules: dict[str, str] = {};
		for w in Worshippers: # pyright: ignore[reportPossiblyUnboundVariable]
			wJSON: Type.Worshipper_mJSON = cast(Type.Worshipper_mJSON, File.JSON_Read(f"{w}/Worshipper.json"));
			for v in wJSON["Module"]["Variants"]:
				Modules[f"{wJSON['Info']['Internal']}+{v}"] = f"{w}/{v}";

		return Modules;