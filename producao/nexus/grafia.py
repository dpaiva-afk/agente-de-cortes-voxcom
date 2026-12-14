from pathlib import Path
p=Path(__file__).parent;f=p/'produzir.py';s=f.read_text(encoding='utf8');a=s.index('def caption(');b=s.index('def subtitles',a)
s=s[:a]+'''def caption(w):
 return re.sub(r'(?<!\\d)[.,]|[.,](?!\\d)|[!;:"…]','',w)
'''+s[b:]
a=s.index(' if refined.exists():',s.index('def subtitles'));b=s.index(' for part in c',a)
s=s[:a]+s[b:]
s=s.replace('if w[\'fim\']>part[\'inicio\']+.015 and w[\'inicio\']<part[\'fim\']-.015:',"if part['inicio'] <= (w['inicio']+w['fim'])/2 < part['fim']:")
s=s.replace(' replacements={}'," replacements={'Anomus':'Nomos','Anomis':'Nomos','NOMUS':'Nomos','Nomus':'Nomos','Anomos':'Nomos','modelos de A':'modelos de IA','uma 40':'umas 40'}")
f.write_text(s,encoding='utf8')
