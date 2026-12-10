import json, subprocess, tempfile, gzip, shutil, sys
from pathlib import Path
from rotation import digest, validate

def restore(manifest,target):
    for entry in json.loads(manifest.read_text()):
        try:
            with tempfile.TemporaryDirectory() as d:
                subprocess.run(["gh","release","download",entry["tag"],"--pattern","tourism.sqlite.gz","--dir",d],check=True)
                p=Path(d)/"tourism.sqlite.gz"
                if digest(p)!=entry["sha256"]: raise ValueError("checksum")
                validate(p)
                with gzip.open(p,"rb") as src,target.open("wb") as dst: shutil.copyfileobj(src,dst)
                print("Restored",entry["tag"])
                return
        except (OSError,ValueError,subprocess.CalledProcessError,EOFError) as e:
            print("Unavailable generation:",entry["tag"],str(e))
    raise RuntimeError("No valid remote generation")

if __name__=="__main__":
    restore(Path(sys.argv[1]),Path(sys.argv[2]))
