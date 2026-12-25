"""Pencarian gap: PubMed (E-utilities) dan Europe PMC, jumlah hasil + judul teratas."""
import urllib.request,urllib.parse,json,datetime,time,sys
Q={
'1 usia EKG + denyut + mortalitas':'("ECG age" OR "electrocardiographic age" OR "electrocardiogram age" OR "ECG-age" OR "AI-ECG age" OR "delta age") AND "heart rate" AND mortality',
'2 usia EKG AI + mortalitas':'("ECG age" OR "electrocardiographic age" OR "ECG-age" OR "AI-ECG age") AND (mortality OR death) AND ("deep learning" OR "neural network" OR "artificial intelligence")',
'3 AI-EKG mortalitas vs parameter sederhana':'("artificial intelligence" OR "deep learning") AND (electrocardiogram OR ECG) AND mortality AND ("resting heart rate" OR "ventricular rate" OR "simple model" OR "ECG measurements")',
'4 denyut + mortalitas CODE/SaMi-Trop':'("CODE-15" OR "SaMi-Trop" OR "Telehealth Network of Minas Gerais") AND ("heart rate" OR mortality)',
'5 denyut istirahat + mortalitas + C-index':'"resting heart rate" AND "all-cause mortality" AND ("C-index" OR "C-statistic" OR discrimination)',
'6 denyut + Chagas + mortalitas':'Chagas AND ("heart rate" OR bradycardia) AND mortality AND (electrocardiogram OR ECG)'}
def J(u): 
    time.sleep(.4);return json.load(urllib.request.urlopen(u,timeout=40))
print('# tanggal',datetime.date.today())
for k,q in Q.items():
    pq='('+q.replace('"heart rate"','"heart rate"[tiab]')+')'
    s=J('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&sort=relevance&retmax=12&term='+urllib.parse.quote(pq))['esearchresult']
    eq='('+q.replace(' OR ',' OR ')+') AND SRC:(MED OR PPR)'
    e=J('https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&pageSize=8&query='+urllib.parse.quote('TITLE_ABS:('+q+')'))
    print(f'\n## {k}\nkueri: {q}\nPubMed: {s["count"]} | Europe PMC (judul/abstrak): {e["hitCount"]}')
    if s['idlist']:
        r=J('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id='+','.join(s['idlist']))['result']
        for i in s['idlist']: print('-',i,r[i]['title'][:170],'|',r[i]['source'],r[i]['pubdate'][:4])
    for x in e['resultList']['result']: print('  epmc',x.get('doi'),x.get('title','')[:140],x.get('pubYear'))
