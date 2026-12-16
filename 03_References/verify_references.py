"""Offline check of the exported library and selected calculations in its review.

Run python verify_references.py to check the portable files.
Add --project to replay the stored DOI targets, source hashes and review arithmetic.
Requires Python 3.10 or newer. The script only reads files and never calls a network API.
"""
from __future__ import annotations
from pathlib import Path
from argparse import ArgumentParser
import csv
import hashlib
import json
import math
import re
import unicodedata

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent
CACHE = PAPER / "_work" / "lit"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as lines:
        return list(csv.DictReader(lines))

def read_json(path):
    return json.loads(path.read_text("utf8"))

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def canonical(s):
    return "".join(c for c in unicodedata.normalize("NFKD",s).casefold() if c.isalnum())

def read_bib(path):
    """Parse the braced-value BibTeX subset used here, including nested braces."""
    s = path.read_text("utf8")
    pos = 0
    result = {}
    def take(pattern):
        nonlocal pos
        m = re.compile(r"\s*" + pattern).match(s,pos)
        require(m, f"Unexpected BibTeX token at offset {pos}")
        pos = m.end()
        return m.groups()
    while pos < len(s.rstrip()):
        typ, key = take(r"@(article|inproceedings|misc)\s*\{\s*([A-Za-z0-9]+)\s*,")
        require(key not in result, f"Duplicate key {key}")
        entry = {"entry_type":typ}
        while True:
            (field,) = take(r"([A-Za-z]+)\s*=\s*\{")
            require(field not in entry, f"Repeated field {key} {field}")
            start = pos
            level = 1
            while pos < len(s) and level:
                char = s[pos]
                pos += 1
                if char == "\\":
                    pos += 1
                elif char == "{":
                    level += 1
                elif char == "}":
                    level -= 1
            require(level == 0, f"Unbalanced field {key} {field}")
            entry[field] = re.sub(r"\\([&%_])",r"\1",s[start:pos-1])
            if take(r"([,}])")[0] == "}":
                break
        result[key] = entry
    return result

def check_portable():
    rows = read_json(HERE/"verified_references.json")
    audit = read_csv(HERE/"文献核验记录.csv")
    bib = read_bib(HERE/"references.bib")
    report = (HERE/"文献调研与创新性分析.md").read_text("utf8")
    require(len(rows)==len(audit)==len(bib), "Record totals differ")
    require(len({canonical(x["title"]) for x in rows})==len(rows),"Duplicate title")
    require(len({x["doi"].casefold() for x in rows})==len(rows),"Duplicate DOI")
    require([x["id"] for x in rows]==list(bib)==[x["引用键"] for x in audit],"Record order")
    for x,a in zip(rows,audit):
        key = x["id"]
        b = bib[key]
        doi = x["doi"]
        require(re.fullmatch(r"10\.\d{4,9}/[-a-zA-Z0-9._()/:]+",doi),key+" DOI format")
        require(b["doi"]==doi==a["DOI"],key+" DOI")
        require(b["url"]==x["url"]==a["DOI链接"]=="https://doi.org/"+doi,key+" URL")
        require(b["url"] in report and key in report,key+" report")
        require(b["title"].strip("{}")==x["title"]==a["题名"],key+" title")
        require(b["year"]==str(x["year"])==a["刊年"],key+" year")
        require(a["署名次序"].split(" | ")==x["authors"],key+" authors")
        names = []
        for part in b["author"].split(" and "):
            if part.startswith("{"):
                names.append(part[1:-1])
            else:
                fields = part.split(", ")
                names.append(fields[-1]+" "+fields[0]+(", "+fields[1] if len(fields)>2 else ""))
        require(names == x["authors"],key+" author order")
        for col,field in [("volume","volume"),("number","issue"),("pages","pages")]:
            require(b.get(col,"").replace("--","-")==x[field],key+" "+field)
        if x["kind"]=="article" and x["id"] not in {"Yoo2016","Yu2026","Fernandez2025"}:
            require(bool(re.fullmatch(r"\d+-\d+", x["pages"])),key+" single page vs eLocator")
        if x["kind"]=="preprint":
            require(b["entry_type"]=="misc" and b["archivePrefix"]=="arXiv",key+" preprint")
            require(b["eprint"]==x["eprint"]==doi.split("arXiv.")[-1],key+" arXiv number")
        else:
            require(b["entry_type"]==x["kind"] and (b.get("journal") or b.get("booktitle"))==x["venue"],key+" venue")
        require(all(x.get(f) for f in ["access","scope","claim","metadata_urls","evidence_locator","evidence_url"]),key+" missing evidence")
        require(x["openalex_is_retracted"] is not True,key+" retraction flag")
        require(x["handle_target"]==a["DOI注册指向"],key+" target")
    print(f"PASS  {len(rows)} records agree across BibTeX, JSON, CSV and the review.")
    return rows,report

def check_project(rows, report):
    for link in re.findall(r"\]\(([^)\n]+)\)",report):
        if not link.startswith("https://"):
            require((HERE/link).is_file(),link)
    for x in rows:
        key, doi = x["id"], x["doi"]
        data = read_json(CACHE/"handles"/(doi.replace("/","_")+".json"))
        require(data["responseCode"]==1 and data["handle"].casefold()==doi.casefold(),key+" handle")
        targets = [r["data"]["value"] for r in data["values"] if r["type"]=="URL"]
        require(x["handle_target"] in targets,key+" handle target")
        if x["local_source"]:
            require(sha256(PAPER.parent/x["local_source"])==x["pdf_sha256"],key+" local source")
    print("PASS  Registered destinations, project-source hashes and local links.")
    base=PAPER/"04_Supplementary"
    def near(x,y):
        require(math.isclose(x,y,abs_tol=5.01e-7),f"Calculation mismatch {x} vs {y}")
    pairs = [x for x in read_csv(base/"Geometry"/"ablation_pairs.csv") if x["group"]=="primary"]
    require(len(pairs)==3,"Primary pairs")
    near((1-sum(int(x["on"]) for x in pairs)/sum(int(x["off"]) for x in pairs))*100,47.678806)
    legacy={x["board"]:x for x in read_csv(base/"Data"/"legacy_summary.csv")}
    v,la = legacy["V"],legacy["LA"]
    for x in [v,la]:
        near(2*int(x["events"])*float(x["per_incidence_db"])/1024,float(x["crossing_db"]))
    near(100*(1-int(v["events"])/int(la["events"])),2.314815)
    near(100*(1-float(la["per_incidence_db"])/float(v["per_incidence_db"])),17.370100)
    near(100*(1-float(la["crossing_db"])/float(v["crossing_db"])),15.412046)
    delta=lambda a,b,k:float(b[k])-float(a[k])
    near(delta(v,la,"mean_db")-delta(v,la,"crossing_db"),0.002523)
    table={x["board"]:x for x in read_csv(base/"Data"/"v3_summary.csv") if x["scope"]=="fund"}
    check={"variable_radius":(1266,1950,155.054,1.039970,2.340355),
           "Z8204":(0,8204,157.457,1.320832,3.041338),
           "O0":(0,1778,126.057,0.804113,1.427206),
           "O1":(0,1778,126.162,0.795461,1.422803),
           "O2":(0,1778,126.162,0.795522,1.394421)}
    for k,(events,lifts,length,mean,peak) in check.items():
        row=table[k]
        require((int(row["crossings"]),int(row["lifts"]))==(events,lifts),k+" geometry")
        near(round(float(row["total_m"]),3),length)
        near(float(row["mean_db"]),mean)
        near(float(row["max_db"]),peak)
    v,z=table["variable_radius"],table["Z8204"]
    near(delta(v,z,"mean_db"),0.280862)
    near(delta(v,z,"vertical_transition_db"),0.346560)
    near(delta(v,z,"propagation_db"),0.011734)
    near(delta(v,z,"planar_bend_db"),0.000535)
    near((delta(v,z,"mean_db")+float(v["crossing_db"]))*1024/(2*1266),0.145119)
    near(delta(v,table["O0"],"mean_db")+float(v["crossing_db"]),-0.157890)
    near(delta(table["O1"],table["O2"],"mean_db"),0.000060)
    near(delta(table["O1"],table["O2"],"max_db"),-0.028382)
    nominal_effects={"Z8204":(0.347095,0.234674,0.280862),
                     "O0":(-0.016300,-2.831796,-0.235857),
                     "O2":(-0.025404,-2.821543,-0.244448)}
    for name,(target_b,target_l,target_delta) in nominal_effects.items():
        row=table[name]
        b=sum(delta(v,row,k) for k in ("planar_bend_db","vertical_transition_db","spatial_db"))
        length=delta(v,row,"total_m")*100/1024
        x=float(v["crossing_db"])
        require(x>=0 and float(row["crossing_db"])==0,name+" crossing costs")
        near(b,target_b)
        near(length,target_l)
        near(b+0.05*length-x,target_delta)
        near(b+0.05*length-x,delta(v,row,"mean_db"))
        require((b<0 and length<0)==(name!="Z8204"),name+" sign test")
        print(f"{name} minus V, in dB: D = {b:+.9f} {length:+.9f} alpha - X")
    print("PASS  Paired arc comparison, legacy crossing terms and v3 budget differences.")

if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--project",action="store_true",help="Use project audit and archived metadata")
    args=cli.parse_args()
    rows,report=check_portable()
    if args.project:
        check_project(rows,report)

