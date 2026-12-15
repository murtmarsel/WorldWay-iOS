import hashlib, json, pathlib, plistlib, re, zipfile

release = json.loads(pathlib.Path("/tmp/release.json").read_text())
ipa = pathlib.Path("/tmp/WorldWay.ipa")
asset, = [a for a in release["assets"] if a["name"] == ipa.name]
if asset["size"] != ipa.stat().st_size:
    raise ValueError("Size mismatch")
digest = hashlib.sha256(ipa.read_bytes()).hexdigest()
if asset.get("digest") and asset["digest"] != "sha256:" + digest:
    raise ValueError("Digest mismatch")
with zipfile.ZipFile(ipa) as archive:
    if any(n.endswith(".mobileprovision") for n in archive.namelist()):
        raise ValueError("Refusing device-specific build")
    info = plistlib.loads(archive.read("Payload/WorldWay.app/Info.plist"))
version = info["CFBundleShortVersionString"]
bundle = info["CFBundleIdentifier"]
if bundle != "ru.acestar.worldway" or release["tag_name"] != "v" + version or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
    raise ValueError("Bundle or version mismatch")
path = pathlib.Path("source.json")
old = json.loads(path.read_text())["apps"][0]["versions"] if path.exists() else []
latest = dict(version=version, date=release["published_at"], size=asset["size"],
              localizedDescription=release["body"] or "WorldWay", downloadURL=asset["browser_download_url"],
              minOSVersion=info["MinimumOSVersion"])
icon = "https://raw.githubusercontent.com/murtmarsel/WorldWay-iOS/main/icon.png"
app = dict(name="WorldWay", bundleIdentifier=bundle, developerName="murtmarsel", iconURL=icon,
           localizedDescription="Профили WireGuard и OpenVPN для импорта, аккаунт WorldWay и прямые и управляемые прокси мессенджеров, запуск VPN через Команды. Без встроенного VPN.",
           versions=[latest] + [v for v in old if v["version"] != version], appPermissions={"entitlements":[],"privacy":{}})
path.write_text(json.dumps(dict(name="WorldWay", iconURL=icon, apps=[app], news=[]), ensure_ascii=False, indent=2)+"\n")

