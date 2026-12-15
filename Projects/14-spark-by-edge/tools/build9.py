"""v8: inject the voice timing into the film template -> v9/film/index.html"""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
T = json.load(open(R / "v9/timing.json", encoding="utf-8"))
h = (R / "v9/film.template.html").read_text(encoding="utf-8").replace("__TIMING__", json.dumps(dict(total=T["total"], words=T["words"]))).replace("__DUR__", str(T["total"]))
(R / "v9/film/index.html").write_text(h, encoding="utf-8")
j = R / "v9/film/hyperframes.json"; c = json.loads(j.read_text()); c["duration"] = T["total"]; j.write_text(json.dumps(c))
print("built", T["total"], "s")
