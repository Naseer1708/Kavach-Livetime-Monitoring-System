import argparse
from pathlib import Path
import requests
BASE="https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r01/access/csv"
FILES={"all":"ibtracs.ALL.list.v04r01.csv","since1980":"ibtracs.since1980.list.v04r01.csv","last3years":"ibtracs.last3years.list.v04r01.csv","active":"ibtracs.ACTIVE.list.v04r01.csv","ni":"ibtracs.NI.list.v04r01.csv","na":"ibtracs.NA.list.v04r01.csv","wp":"ibtracs.WP.list.v04r01.csv"}
def main():
    p=argparse.ArgumentParser(); p.add_argument("--subset",choices=FILES,default="since1980"); p.add_argument("--output",default="data/raw/ibtracs.csv"); a=p.parse_args()
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True); url=f"{BASE}/{FILES[a.subset]}"
    print("Downloading",url); r=requests.get(url,timeout=120); r.raise_for_status(); out.write_bytes(r.content); print("Saved",len(r.content),"bytes to",out)
if __name__=="__main__": main()
