"""Download public CSV files; no credentials or invented data."""
from pathlib import Path
from urllib.request import Request, urlopen
import json

SOURCES = {
    'chargebacks.csv': 'https://ckandev.indiadataportal.com/dataset/150fe363-f61f-41f2-9215-15f61358f427/resource/caa457ec-9ce3-4158-914a-1b81a0723912/download/crossproduct-bankwise-chargeback-statistics-upi-imps-rupay-aeps-nfs.csv',
    'retail_payments.csv': 'https://ckandev.indiadataportal.com/dataset/150fe363-f61f-41f2-9215-15f61358f427/resource/20c451d0-c212-4dbc-8c1d-36cc9528958c/download/retail-payment-systems-monthly-statistics.csv',
}
def run():
    folder=Path('data/raw'); folder.mkdir(parents=True,exist_ok=True)
    manifest=[]
    for name,url in SOURCES.items():
        target=folder/name
        try:
            req=Request(url,headers={'User-Agent':'Mozilla/5.0 (research portfolio; public data)'})
            with urlopen(req,timeout=45) as response:
                data=response.read()
            if len(data)<50 or b'<' in data[:15]: raise ValueError('Response does not look like CSV')
            target.write_bytes(data)
            print(f'Downloaded {name}: {len(data):,} bytes')
            manifest.append({'file':name,'source':url,'bytes':len(data)})
        except Exception as exc:
            print(f'Could not download {name}: {exc}')
            print('Download manually from the source page into',target)
    Path('data/source_manifest.json').write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':run()
