#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations
import csv,json,re
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
COQ=ROOT/'CorBo_vNext/texts/coqueiro/coqueiro_parallel.tsv'; ETN=ROOT/'CorBo_vNext/texts/etnobotanica/etnobotanica.tsv'; HM=ROOT/'CorBo_vNext/texts/historia-mitica/historia_mitica_collation.tsv'; ADU=ROOT/'CorBo_vNext/texts/adugo-biri/adugo_biri_parallel.tsv'; BOE=ROOT/'CorBo_vNext/texts/boe-ero/boe_ero_parallel.tsv'; BM=ROOT/'CorBo_vNext/texts/bakaru-maiwu'; PKB=ROOT/'CorBo_vNext/texts/pao-kurirewu-bataru'; TE=ROOT/'CorBo_vNext/texts/textos-escritos'; BAK=ROOT/'CorBo_vNext/texts/bakarudoge/bakarudoge_documentary.tsv'; PC=ROOT/'CorBo_vNext/texts/pemo-coqueiro/pemo_coqueiro_editorial.tsv'; PC_COL=ROOT/'CorBo_vNext/texts/pemo-coqueiro/pemo_coqueiro_collation.tsv'; ARC=ROOT/'CorBo_vNext/texts/archive-additions/archive_additions_editorial.tsv'; ARC_COL=ROOT/'CorBo_vNext/texts/archive-additions/archive_additions_collation.tsv'; PAR=ROOT/'CorBo_vNext/texts/historia-mitica/archive_parallel_witnesses.tsv'; MORPH=ROOT/'CorBo_vNext/annotations/morphology.tsv'; DICT_ANN=ROOT/'CorBo_vNext/annotations/dictionary_validated_layers.tsv'; CORBO_CONLLU=ROOT/'CorBo/Corpus_Files/CorBo.conllu'; CONLLU=ROOT/'CorBo/Corpus_Files/Bororo_UD_enriched_v5_plus_scripture.conllu'; OUT=ROOT/'docs/data'
BIBLES={'jonas':('Jonas','CorBo/Corpus_Files/bíblia/jonas_2-orthophon.txt','CorBo_vNext/texts/biblia/jonas_review.tsv','JON'),'ageu':('Ageu','CorBo/Corpus_Files/bíblia/ageu_2-orthophon.txt','CorBo_vNext/texts/biblia/ageu_review.tsv','AGE'),'cantico':('Cântico dos Cânticos','CorBo/Corpus_Files/bíblia/cantico_dos_canticos_2-orthophon.txt','CorBo_vNext/texts/biblia/cantico_review.tsv','CAN')}
BIBOR=ROOT/'CorBo_vNext/texts/biblia-oral/biblia_oral_interlinear.tsv'
PMP=ROOT/'CorBo_vNext/texts/paje-maria-pedrosa/paje_maria_pedrosa_parallel.tsv'
ENC2=ROOT/'CorBo_vNext/texts/enciclopedia-bororo-ii'
AET=ROOT/'CorBo_vNext/texts/aroe-etawujedu'
BEK=ROOT/'CorBo_vNext/texts/boe-ekeroia'
ENC3=ROOT/'CorBo_vNext/texts/enciclopedia-bororo-iii'
NON08=ROOT/'CorBo_vNext/texts/nonato-2008'
SIE=ROOT/'CorBo_vNext/texts/saberes-indigenas-2019'
CAT1919=ROOT/'CorBo_vNext/texts/catecismo-1919'
TOKEN_RE=re.compile(r"[A-Za-zÀ-ÿ]+(?:['’][A-Za-zÀ-ÿ]+)?",re.UNICODE)
def normalize_bororo_y(s):
 return str(s or '').replace('Y','U').replace('y','u')

def tokens(t):return [m.group(0).lower() for m in TOKEN_RE.finditer(t or '')]
def tsv(path):
 with path.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def require(rows,fields,path):
 if not rows:return
 missing=[x for x in fields if x not in rows[0]]
 if missing:raise SystemExit(f'Colunas ausentes em {path}: '+', '.join(missing))
def validate(units):
 ids=[u['id'] for u in units]
 if any(not x for x in ids):raise SystemExit('ID de corpus vazio')
 if any(not u['b'] and not u.get('allow_empty_b') for u in units):raise SystemExit('Texto Bororo vazio')
 if len(ids)!=len(set(ids)):
  dup=[x for x,n in Counter(ids).items() if n>1]
  raise SystemExit('IDs duplicados no corpus: '+', '.join(dup[:50]))
def forms(units):
 c=Counter();uc=Counter()
 for u in units:
  ts=tokens(normalize_bororo_y(u['b']));c.update(ts);uc.update(set(ts))
 return [{'form':f,'frequency':n,'units':uc[f]} for f,n in sorted(c.items(),key=lambda x:(-x[1],x[0]))]
def misc_dict(s):
 d={}
 if not s or s=='_':return d
 for item in s.split('|'):
  if '=' in item:k,v=item.split('=',1);d[k]=v
 return d
def conllu_relations(path):
 if not path.exists():return []
 acc={}
 with path.open(encoding='utf-8') as f:
  for line in f:
   if not line or line[0]=='#' or line.isspace():continue
   cols=line.rstrip('\n').split('\t')
   if len(cols)!=10 or '-' in cols[0] or '.' in cols[0] or not cols[0].isdigit():continue
   form,lemma,upos,xpos=cols[1],cols[2],cols[3],cols[4];md=misc_dict(cols[9]);ortho=md.get('ORTHO') or form
   if not ortho or ortho=='_' or not re.search(r'[A-Za-zÀ-ÿ]',ortho) or '<' in ortho or '"' in ortho:continue
   key=ortho.casefold();a=acc.setdefault(key,{'form':ortho,'frequency':0,'lemmas':Counter(),'upos':Counter(),'pos_detalhada':Counter(),'glossas':Counter(),'classes_posse':Counter(),'procliticos':Counter()});a['frequency']+=1
   for field,val in [('lemmas',lemma),('upos',upos),('pos_detalhada',md.get('POS_FINE') or xpos),('glossas',md.get('GLOSS')),('classes_posse',md.get('CLS')),('procliticos',md.get('PRCLITIC'))]:
    if val and val!='_':a[field][val]+=1
 out=[]
 for a in acc.values():
  row={'form':a['form'],'frequency':a['frequency']}
  for field in ['lemmas','upos','pos_detalhada','glossas','classes_posse','procliticos']:row[field]=[{'value':v,'frequency':n} for v,n in a[field].most_common()]
  out.append(row)
 return sorted(out,key=lambda x:(-x['frequency'],x['form'].casefold()))
def merge_relations(*sources):
 acc={}
 for rows in sources:
  for r in rows:
   key=r['form'].casefold();a=acc.setdefault(key,{'form':r['form'],'frequency':0,'lemmas':Counter(),'upos':Counter(),'pos_detalhada':Counter(),'glossas':Counter(),'classes_posse':Counter(),'procliticos':Counter()});a['frequency']+=r.get('frequency',0)
   for field in ['lemmas','upos','pos_detalhada','glossas','classes_posse','procliticos']:
    for x in r.get(field,[]):a[field][x['value']]+=x['frequency']
 out=[]
 for a in acc.values():
  row={'form':a['form'],'frequency':a['frequency']}
  for field in ['lemmas','upos','pos_detalhada','glossas','classes_posse','procliticos']:row[field]=[{'value':v,'frequency':n} for v,n in a[field].most_common()]
  out.append(row)
 return sorted(out,key=lambda x:(-x['frequency'],x['form'].casefold()))
def conllu_morphemes(path):
 acc={}
 if not path.exists():return []
 with path.open(encoding='utf-8') as f:
  for line in f:
   if not line or line[0]=='#' or line.isspace():continue
   cols=line.rstrip('\n').split('\t')
   if len(cols)!=10 or '-' in cols[0] or '.' in cols[0] or not cols[0].isdigit():continue
   md=misc_dict(cols[9]);form=md.get('ORTHO') or cols[1];seg=md.get('MORPH') or md.get('Morph') or md.get('GLOSS')  # Morph= é a grafia usada no CorBo.conllu
   if not seg or seg=='_' or not re.search(r'[-=]',seg):continue
   parts=[p for p in re.split(r'[-=]',seg) if p]
   if len(parts)<2:continue
   for i,m in enumerate(parts):
    key=m.casefold();a=acc.setdefault(key,{'morpheme':m,'frequency':0,'examples':Counter(),'lemmas':Counter(),'upos':Counter(),'xpos':Counter(),'positions':Counter()});a['frequency']+=1;a['examples'][form]+=1
    if cols[2] and cols[2]!='_':a['lemmas'][cols[2]]+=1
    if cols[3] and cols[3]!='_':a['upos'][cols[3]]+=1
    fine=md.get('POS_FINE') or cols[4]
    if fine and fine!='_':a['xpos'][fine]+=1
    if '=' in seg:
     raw=re.split(r'([- =])',seg.replace(' ',''));seen=0
     for j,x in enumerate(raw):
      if x==m:
       left=raw[j-1] if j else '';right=raw[j+1] if j+1<len(raw) else ''
       if left=='=':a['positions']['enclitic']+=1
       elif right=='=':a['positions']['proclitic']+=1
       else:a['positions']['stem_or_affix']+=1
       seen=1;break
     if not seen:a['positions']['stem_or_affix']+=1
    else:a['positions']['stem_or_affix']+=1
 out=[]
 for a in acc.values():
  xpos=a['xpos'].most_common();upos=a['upos'].most_common()
  out.append({'morpheme':a['morpheme'],'frequency':a['frequency'],'examples':[{'value':v,'frequency':n} for v,n in a['examples'].most_common(8)],'lemmas':[{'value':v,'frequency':n} for v,n in a['lemmas'].most_common(8)],'upos':[{'value':v,'frequency':n} for v,n in upos],'xpos':[{'value':v,'frequency':n} for v,n in xpos],'positions':[{'value':v,'frequency':n} for v,n in a['positions'].most_common()],'classe_principal':xpos[0][0] if xpos else (upos[0][0] if upos else ''),'classe_ambigua':len(xpos)>1 or (not xpos and len(upos)>1)})
 return sorted(out,key=lambda x:(-x['frequency'],x['morpheme'].casefold()))
MORPHEME_KNOWLEDGE={
 're':{'gloss':'IND','class':'mood','label':'indicativo','status':'confirmed'},
 'wu':{'gloss':'NOMZR/REL','class':'derivation','label':'nominalizador/relativizador','status':'confirmed'},
 'ge':{'gloss':'PL','class':'number','label':'plural','status':'confirmed'},
 'modu':{'gloss':'IRR','class':'mood','label':'irrealis','status':'confirmed'},
 'godu':{'gloss':'INC','class':'aspect','label':'incoativo','status':'confirmed'},
 'i':{'gloss':'1.SG','class':'person_index','label':'índice pessoal de 1ª pessoa singular','status':'confirmed'},
 'u':{'gloss':'3.SG','class':'person_index','label':'índice pessoal de 3ª pessoa singular','status':'confirmed'},
 'pa':{'gloss':'1.PL.IN','class':'person_index','label':'índice pessoal de 1ª pessoa plural inclusiva','status':'confirmed'},
 'ce':{'gloss':'1.PL.EX','class':'person_index','label':'índice pessoal de 1ª pessoa plural exclusiva','status':'confirmed'},
 'e':{'gloss':'3.PL','class':'person_index','label':'índice pessoal de 3ª pessoa plural','status':'confirmed'},
 'ji':{'gloss':'POSP','class':'posp','label':'posposição','status':'confirmed','note':'Função/semântica específica varia conforme a construção.'},
 'doge':{'gloss':'PL','class':'number','label':'plural','status':'confirmed'},
 'nu':{'gloss':'PROG','class':'aspect','label':'progressivo','status':'confirmed'},
 'ka':{'gloss':'NEG','class':'polarity','label':'negação','status':'provisional','note':'Registrado em segmentações como pega-ka-re, kuri-ka-re, mori-ka-re e nudu-ka-re; manter para revisão editorial.'},
 'do':{'gloss':'?','class':'suffix','label':'sufixo -do','status':'provisional','note':'Segmentado em formas como aiwo-do, pemega-do e barare-do; função não consolidada automaticamente.'},
 'wa':{'gloss':'?','class':'suffix','label':'sufixo -wa','status':'provisional','note':'Segmentado em jorudu-wa e jorudui-wa; função requer revisão.'},
 'wo':{'gloss':'?','class':'suffix','label':'sufixo -wo','status':'provisional','note':'Segmentado em botu-wo, mugu-wo e outras formas; função requer revisão.'},
 'du':{'gloss':'?','class':'suffix','label':'morfema -du','status':'provisional','note':'Recorrente em segmentações; há também usos independentes/proclíticos, portanto não unificados automaticamente.'},
 'ie':{'gloss':'?','class':'suffix','label':'sufixo -ie','status':'provisional','note':'Segmentado em formas verbais como meru-ie e motu-ie; análise funcional deve ser revista.'},
 'tu':{'gloss':'?','class':'person_index','label':'proclítico tu=','status':'provisional','note':'PRCLITIC=tu= ocorre no léxico enriquecido; valor gramatical deve ser confirmado editorialmente.'},
 'ta':{'gloss':'?','class':'person_index','label':'proclítico ta=','status':'provisional','note':'PRCLITIC=ta= ocorre no léxico enriquecido; valor gramatical deve ser confirmado editorialmente.'}
}
def enrich_morphemes(rows):
 for r in rows:
  k=r['morpheme'].casefold()
  if k in MORPHEME_KNOWLEDGE:r['analysis']=MORPHEME_KNOWLEDGE[k]
 return rows
def conllu_sentences(path, namespace=''):
 out=[];meta={};rows=[];sid_counts={}
 def flush():
  nonlocal meta,rows
  sid=meta.get('sent_id')
  if not sid:
   meta={};rows=[];return
  text=meta.get('text') or ' '.join(x['form'] for x in rows)
  original_sid=sid
  if namespace:
   sid_counts[original_sid]=sid_counts.get(original_sid,0)+1
   n=sid_counts[original_sid]
   sid=f"{namespace}:{original_sid}" + (f"#{n}" if n>1 else "")
  out.append({'sent_id':sid,'sent_id_original':original_sid,'text':text,'text_por':meta.get('text_por',''),'text_eng':meta.get('text_eng',''),'source_conllu':path.name,'tokens':rows})
  meta={};rows=[]
 if not path.exists():return out
 with path.open(encoding='utf-8') as f:
  for line in f:
   line=line.rstrip('\n')
   if not line.strip():flush();continue
   if line.startswith('#'):
    if re.match(r'#\s*sent_id\s*=',line) and (rows or meta.get('sent_id')):flush()
    m=re.match(r'#\s*([^=]+?)\s*=\s*(.*)$',line)
    if m:meta[m.group(1).strip()]=m.group(2).strip()
    continue
   cols=line.split('\t')
   if len(cols)!=10 or '-' in cols[0] or '.' in cols[0] or not cols[0].isdigit():continue
   md=misc_dict(cols[9]);rows.append({'id':int(cols[0]),'form':cols[1],'lemma':cols[2],'upos':cols[3],'xpos':cols[4],'feats':cols[5],'head':int(cols[6]) if cols[6].isdigit() else None,'deprel':cols[7],'deps':cols[8],'misc':md})
  flush()
 return out
def pending_annotations(path):
 out=[]; annotated=set(); pending=[]
 blocks=re.split(r"(?=^# *sent_id *=)",path.read_text(encoding="utf-8"),flags=re.M)
 for b in blocks:
  m=re.search(r"^# *text *= *(.*)$",b,re.M)
  if not m:continue
  text=m.group(1).strip()
  sid=re.search(r"^# *sent_id *= *(.*)$",b,re.M)
  if re.search(r"^[0-9]+\t",b,re.M):annotated.add(text)
  else:pending.append((sid.group(1).strip() if sid else "",text))
 seen=set()
 for sid,text in pending:
  if text in annotated or text in seen:continue
  seen.add(text)
  out.append({"sent_id":sid,"text":text,"source_conllu":path.name,"status":"editorial_review" if sid=="542-3" else "pending_annotation"})
 return out

def generator_attested_forms(path):
 """Inventory explicit CoNLL-U token analyses for the experimental generator.

 This is evidence, not a productive grammar: no segmentation, feature or
 paradigm cell is inferred here.
 """
 sentences=conllu_sentences(path);acc={}
 for s in sentences:
  sid=s.get('sent_id','')
  for t in s.get('tokens',[]):
   form=t.get('form','');lemma=t.get('lemma','');feats=t.get('feats','')
   if not form or form=='_' or not lemma or lemma=='_':continue
   if not re.search(r'[A-Za-zÀ-ÿ]',form):continue
   key=(form.casefold(),lemma.casefold(),t.get('upos',''),t.get('xpos',''),feats or '_')
   a=acc.setdefault(key,{'form':form,'lemma':lemma,'upos':t.get('upos',''),'xpos':t.get('xpos',''),'feats':feats or '_','frequency':0,'evidence':[]})
   a['frequency']+=1
   if sid and sid not in a['evidence']:a['evidence'].append(sid)
 out=list(acc.values())
 for a in out:
  a['status']='attested'
  a['evidence']=a['evidence'][:20]
 return sorted(out,key=lambda x:(x['lemma'].casefold(),x['form'].casefold(),x['feats']))

def annotation_completeness(row):
 lexical=bool(row.get('lemma') and row.get('upos'))
 morphology=bool(row.get('feats'))
 syntax=bool(str(row.get('head','')) != '' and row.get('deprel'))
 return {'lexical':lexical,'morphology':morphology,'syntax':syntax}
def dictionary_annotation_data():
 # Combine token-level annotation from dictionary and Bororo2.
 out=[];seen=set()
 def read_conllu(path,namespace=''):
  if not path.exists():return
  sent_id='';sid_counts={}
  def emit(cols,sid):
   if len(cols)!=10 or '-' in cols[0] or '.' in cols[0] or not cols[0].isdigit():return
   form,lemma,upos,xpos,feats,head,deprel=cols[1],cols[2],cols[3],cols[4],cols[5],cols[6],cols[7]
   vals={'sent_id':sid,'token_id':cols[0],'form':form,'lemma':'' if lemma=='_' else lemma,'upos':'' if upos=='_' else upos,'xpos':'' if xpos=='_' else xpos,'feats':'' if feats=='_' else feats,'head':'' if head=='_' else head,'deprel':'' if deprel=='_' else deprel,'source':path.name}
   # Keep a token when at least one explicit linguistic layer is present.
   if not any(vals[k] for k in ['lemma','upos','xpos','feats','head','deprel']):return
   vals['layers']=[k for k in ['lemma','upos','xpos','feats'] if vals[k]]
   if vals['head'] and vals['deprel']:vals['layers'].append('syntax')
   vals['complete']=annotation_completeness(vals);out.append(vals);seen.add((sid,cols[0]))
  with path.open(encoding='utf-8') as f:
   for line in f:
    line=line.rstrip('\n')
    if line.startswith('#'):
     m=re.match(r'#\s*sent_id\s*=\s*(.*)$',line)
     if m:
      original=m.group(1).strip()
      sid_counts[original]=sid_counts.get(original,0)+1
      n=sid_counts[original];sent_id=(f'{namespace}:{original}'+(f'#{n}' if n>1 else '')) if namespace else original
    elif line.strip():
     emit(line.split('\t'),sent_id)
 read_conllu(CORBO_CONLLU)
 []
 if DICT_ANN.exists():
  for r in tsv(DICT_ANN):
   key=((r.get('sent_id') or '').strip(),(r.get('token_id') or '').strip())
   if key in seen:continue
   row={k:(r.get(k) or '').strip() for k in ['sent_id','token_id','form','lemma','upos','xpos','feats','head','deprel','source']}
   row['layers']=[k for k in ['lemma','upos','xpos','feats'] if row[k]]
   if row['head'] and row['deprel']:row['layers'].append('syntax')
   row['complete']=annotation_completeness(row);out.append(row)
 return out
def morpheme_token_data(path, namespace=""):
 """Token-level evidence for morphemes explicitly represented in the current CoNLL-U.

 General segmentation is read only from MISC/GLOSS when it contains explicit
 - or = boundaries. The special -iagu relation is licensed only by Speech=Quo.
 No segmentation is inferred from the surface form.
 """
 out=[]
 for sent in conllu_sentences(path, namespace=namespace):
  sid=sent.get('sent_id','')
  for t in sent.get('tokens',[]):
   md=t.get('misc') or {};seg=md.get('MORPH') or md.get('Morph') or md.get('GLOSS') or '';seg_source='MISC/MORPH' if (md.get('MORPH') or md.get('Morph')) else 'MISC/GLOSS';form=t.get('form') or ''
   if seg and seg!='_' and re.search(r'[-=]',seg):
    parts=[p for p in re.split(r'[-=]',seg) if p]
    for i,m in enumerate(parts):
     pos='stem_or_affix'
     if '=' in seg:
      raw=re.split(r'([-=])',seg.replace(' ',''))
      for j,x in enumerate(raw):
       if x==m:
        left=raw[j-1] if j else '';right=raw[j+1] if j+1<len(raw) else ''
        if left=='=':pos='enclitic'
        elif right=='=':pos='proclitic'
        break
     out.append({'morpheme':m,'position':pos,'segmentation':seg,'form':form,'sent_id':sid,'token_id':t.get('id'),'lemma':t.get('lemma',''),'upos':t.get('upos',''),'xpos':t.get('xpos',''),'feats':t.get('feats',''),'deprel':t.get('deprel',''),'text':sent.get('text',''),'text_por':sent.get('text_por',''),'evidence':seg_source})
   feats=str(t.get('feats') or '')
   if form.casefold().endswith('iagu') and 'Speech=Quo' in feats:
    out.append({'morpheme':'iagu','position':'suffix','segmentation':'','form':form,'sent_id':sid,'token_id':t.get('id'),'lemma':t.get('lemma',''),'upos':t.get('upos',''),'xpos':t.get('xpos',''),'feats':feats,'deprel':t.get('deprel',''),'text':sent.get('text',''),'text_por':sent.get('text_por',''),'evidence':'FEATS:Speech=Quo'})
 return out

def morphology_data():
 editorial=[]
 if MORPH.exists():
  editorial=[{k:(r.get(k) or '').strip() for k in ['form','segmentation','morphemes','gloss','status','note']} for r in tsv(MORPH)]
 morphs=enrich_morphemes(conllu_morphemes(CORBO_CONLLU))
 qi=Counter()
 if CORBO_CONLLU.exists():
  with CORBO_CONLLU.open(encoding='utf-8') as f:
   for line in f:
    if not line.strip() or line.startswith('#'):continue
    c=line.rstrip('\n').split('\t')
    if len(c)!=10 or '-' in c[0] or '.' in c[0]:continue
    feats=c[5] if c[5]!='_' else ''
    if 'Speech=Quo' in feats and c[2] not in ('','_') and c[1].casefold().endswith('iagu'):
     qi[c[1]]+=1
 if qi:
  morphs.append({'morpheme':'iagu','frequency':sum(qi.values()),'examples':[{'value':v,'frequency':n} for v,n in qi.most_common(20)],'lemmas':[],'upos':[{'value':'PRON','frequency':sum(qi.values())}],'xpos':[],'positions':[{'value':'suffix','frequency':sum(qi.values())}],'classe_principal':'Speech=Quo','classe_ambigua':False,'analysis':{'gloss':'QUO','class':'speech','label':'marcador de fala/citação -iagu','status':'attested','note':'Relação derivada apenas de tokens do pass17 explicitamente anotados com Speech=Quo e forma terminada em iagu.'}})
 return {'fonte_conllu':str(CORBO_CONLLU.relative_to(ROOT)),'fontes_lexicais':[str(CORBO_CONLLU.relative_to(ROOT))],'segmentacao_inferida':False,'relacoes_lexicais':conllu_relations(CORBO_CONLLU),'morfemas_conllu':morphs,'analises_editoriais':editorial}
def etnobotanica_units():
 if not ETN.exists():return []
 out=[]
 for r in tsv(ETN):
  uid=(r.get('id') or '').strip();name=(r.get('name') or '').strip();desc=(r.get('description') or '').strip()
  if not uid or not name:continue
  out.append({'id':uid,'b':desc,'name':name,'p':'','collection':'Etnobotânica','group':'Etnobotânica','reviewed':True,'status':'reviewed','allow_empty_b':not bool(desc)})
 return out
def bible_units():
 out=[]
 for key,(title,src,review,prefix) in BIBLES.items():
  paras=[x.strip() for x in re.split(r'\n\s*\n',(ROOT/src).read_text(encoding='utf-8')) if x.strip()]
  rp=ROOT/review; edits={r['id']:r for r in tsv(rp)} if rp.exists() else {}
  for i,source in enumerate(paras,1):
   uid=f'BOR-CORBO-BIB-{prefix}-{i:04d}';e=edits.get(uid,{});rev=(e.get('reviewed') or '').strip();out.append({'id':uid,'b':rev or source,'source':source,'p':(e.get('portuguese') or '').strip(),'collection':title,'group':'Textos bíblicos','reviewed':bool(rev),'status':'reviewed' if rev else 'provisional','editor_key':key})
 return out
def bakarudoge_documents():
 if not BAK.exists():return []
 return [{k:(r.get(k) or '').strip() for k in ['id','text_number','title','metadata','documentary_content','reviewed','editorial_note']} for r in tsv(BAK)]
def bakaru_units():
 out=[]
 if not BM.exists():return out
 for path in sorted(BM.glob('*/*.tsv')):
  seen=set()
  for r in tsv(path):
   uid=(r.get('id') or '').strip();src=(r.get('source') or '').strip();rev=(r.get('reviewed') or '').strip()
   # The source importer currently emits some repeated verse IDs when a physical-line number is mistaken for a chapter marker.
   # Do not publish ambiguous later occurrences; retain the first documentary occurrence until the importer is regenerated from source.
   if uid in seen:continue
   seen.add(uid)
   # DOC rows are documentary/editorial notes, not linguistic corpus units.
   if not uid or '-DOC-' in uid:continue
   # Bakaru IDs can collide with legacy biblical IDs only if imported twice; keep BM namespace isolated.
   if not uid.startswith('BOR-CORBO-BM-'):
    uid='BOR-CORBO-BM-'+uid.removeprefix('BOR-CORBO-')
   out.append({'id':uid,'b':rev or src,'source':src,'p':'','collection':'Bakaru Maiwu','group':'Novo Testamento','book':(r.get('book') or '').strip(),'book_code':(r.get('book_code') or '').strip(),'chapter':(r.get('chapter') or '').strip(),'verse':(r.get('verse') or '').strip(),'reviewed':bool(rev),'status':'reviewed' if rev else 'provisional'})
 return out
def pkb_units():
 # Pao Kurirewu Bataru Kurirewu (Wycliffe Bible Translators, 2019), ortografia adaptada por FFG.
 # Licença própria (CC BY-NC-ND 4.0), diferente da CC BY 4.0 do CorBo: o campo license acompanha cada unidade.
 out=[]
 if not PKB.exists():return out
 order=['mateus','marcos','lucas','joao','atos','romanos','1-corintios','2-corintios','galatas','efesios','filipenses','colossenses','1-tessalonicenses','2-tessalonicenses','1-timoteo','2-timoteo','tito','filemon','hebreus','tiago','1-pedro','2-pedro','1-joao','2-joao','3-joao','judas','apocalipse']
 for path in sorted(PKB.glob('*/*.tsv'),key=lambda x:(order.index(x.parent.name) if x.parent.name in order else 99,x.parent.name)):
  for r in tsv(path):
   uid=(r.get('id') or '').strip();src=(r.get('source') or '').strip();rev=(r.get('reviewed') or '').strip()
   if not uid or not (rev or src):continue
   out.append({'id':uid,'b':rev or src,'source':src,'p':'','collection':'Pao Kurirewu Bataru Kurirewu','group':'Novo Testamento','book':(r.get('book') or '').strip(),'book_code':(r.get('book_code') or '').strip(),'chapter':(r.get('chapter') or '').strip(),'verse':(r.get('verse') or '').strip(),'reviewed':bool(rev),'status':'reviewed' if rev else 'provisional','editorial_note':(r.get('editorial_note') or '').strip(),'license':'CC BY-NC-ND 4.0'})
 return out
def write_nt_parallel(bm,pkb):
 # Dados compactos por livro para docs/novo-testamento-paralelo.html: [id, capítulo, versículo, texto]
 # (versículo vazio = título de seção). Evita carregar os dois arquivos completos (~10 MB) no navegador.
 d=OUT/'nt-parallel';d.mkdir(parents=True,exist_ok=True)
 books={}
 for key,units in (('bm',bm),('pkb',pkb)):
  for u in units:
   b=u.get('book_code');c=u.get('chapter')
   if not b or not c:continue
   books.setdefault(b,{'bm':[],'pkb':[]})[key].append([u['id'],c,u.get('verse',''),u['b']])
 for f in d.glob('*.json'):f.unlink()
 index={}
 for b,data in books.items():
  (d/f'{b}.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
  index[b]=sorted({int(r[1]) for k in data for r in data[k] if str(r[1]).isdigit()})
 (d/'index.json').write_text(json.dumps(index,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
def textos_escritos_units():
 # Textos escritos por falantes (ex.: Fernando Kudoro), uma unidade por frase; ver CorBo_vNext/texts/textos-escritos/README.md.
 man=TE/'manifest.tsv'
 if not man.exists():return []
 out=[]
 for d in tsv(man):
  p=TE/f"{d['doc_id'].strip()}.tsv"
  if not p.exists():continue
  for r in tsv(p):
   src=(r.get('source') or '').strip();rev=(r.get('reviewed') or '').strip()
   if not src:continue
   out.append({'id':r['id'].strip(),'b':rev or src,'source':src,'p':(r.get('portuguese') or '').strip(),'collection':'Textos escritos','group':'Textos escritos','doc_id':d['doc_id'].strip(),'title':(d.get('title') or '').strip(),'author':(d.get('author') or '').strip(),'genre':(d.get('genre') or '').strip(),'paragraph':int(r.get('paragraph') or 0),'sentence':int(r.get('sentence') or 0),'reviewed':bool(rev),'status':'reviewed' if rev else 'provisional','editorial_note':(r.get('editorial_note') or '').strip()})
 return out
def pemo_coqueiro_units():
 if not PC.exists() or not PC_COL.exists():return []
 editorial={r['id'].strip():r for r in tsv(PC)}
 decisions={r['id'].strip():r for r in tsv(PC_COL)}
 out=[]
 for uid,r in editorial.items():
  d=decisions.get(uid)
  if not d:raise SystemExit(f'Pemo-Coqueiro sem decisão de colação: {uid}')
  status=(d.get('status') or '').strip()
  if status=='confirmed':continue
  if status not in {'unique','parallel_formulaic'}:
   raise SystemExit(f'Pemo-Coqueiro não resolvido para publicação: {uid} ({status})')
  src=(r.get('source') or '').strip();rev=(r.get('reviewed') or '').strip()
  out.append({'id':uid,'b':rev or src,'source':src,'p':(r.get('portuguese') or '').strip(),'collection':'Pemo–Coqueiro','group':'Pemo–Coqueiro','section':(r.get('section') or '').strip(),'source_number':(r.get('source_number') or '').strip(),'editorial_note':(r.get('editorial_note') or '').strip(),'collation_status':status,'reviewed':bool(rev),'status':'reviewed' if rev else 'documentary'})
 return out

def archive_additions_units():
 if not ARC.exists() or not ARC_COL.exists():return []
 editorial={r['id'].strip():r for r in tsv(ARC)}
 decisions={r['id'].strip():r for r in tsv(ARC_COL)}
 out=[]
 for uid,r in editorial.items():
  d=decisions.get(uid)
  if not d:raise SystemExit(f'Archive-additions sem decisão de colação: {uid}')
  status=(d.get('status') or '').strip()
  if status=='confirmed':continue
  if status not in {'unique','parallel_formulaic'}:
   raise SystemExit(f'Archive-additions não resolvido para publicação: {uid} ({status})')
  src=(r.get('source') or '').strip();rev=(r.get('reviewed') or '').strip()
  out.append({'id':uid,'b':rev or src,'source':src,'p':(r.get('portuguese') or '').strip(),'collection':(r.get('document') or 'Archive additions').strip(),'group':'Archive additions','section':(r.get('section') or '').strip(),'source_file':(r.get('source_file') or '').strip(),'source_number':(r.get('source_number') or '').strip(),'editorial_note':(r.get('editorial_note') or '').strip(),'collation_status':status,'reviewed':bool(rev),'status':'reviewed' if rev else 'documentary'})
 return out

def archive_parallel_units():
 if not PAR.exists():return []
 out=[]
 for r in tsv(PAR):
  uid=(r.get('witness_id') or '').strip()
  status=(r.get('collation_status') or '').strip()
  if status in {'confirmed','component','unresolved'}:continue
  if status not in {'unique','parallel_formulaic'}:
   raise SystemExit(f'Archive-parallel não resolvido para publicação: {uid} ({status})')
  src=(r.get('source') or '').strip();rev=(r.get('reviewed') or '').strip()
  if not src:raise SystemExit(f'Archive-parallel sem texto-fonte: {uid}')
  out.append({'id':uid,'b':rev or src,'source':src,'p':(r.get('portuguese') or '').strip(),'collection':(r.get('document') or 'Archive parallel witnesses').strip(),'group':'Archive parallel witnesses','section':(r.get('section') or '').strip(),'source_file':(r.get('source_file') or '').strip(),'source_number':(r.get('source_number') or '').strip(),'editorial_note':(r.get('editorial_note') or '').strip(),'collation_status':status,'reviewed':False,'status':'documentary'})
 return out

def collation_data():
 out=[]
 if PC.exists() and PC_COL.exists():
  editorial={r['id'].strip():r for r in tsv(PC)}
  for d in tsv(PC_COL):
   uid=(d.get('id') or '').strip();r=editorial.get(uid,{})
   out.append({'id':uid,'family':'Pemo–Coqueiro','document':'Pemo–Coqueiro','source':(r.get('source') or '').strip(),'portuguese':(r.get('portuguese') or '').strip(),'reviewed':(r.get('reviewed') or '').strip(),'status':(d.get('status') or '').strip(),'corbo_match_id':(d.get('corbo_match_id') or '').strip(),'decision_note':(d.get('decision_note') or '').strip()})
 if PAR.exists():
  for r in tsv(PAR):
   out.append({'id':(r.get('witness_id') or '').strip(),'family':'Testemunhos paralelos de arquivo','document':(r.get('document') or '').strip(),'source':(r.get('source') or '').strip(),'portuguese':(r.get('portuguese') or '').strip(),'reviewed':(r.get('reviewed') or '').strip(),'status':(r.get('collation_status') or '').strip(),'corbo_match_id':(r.get('corbo_match_id') or '').strip(),'decision_note':(r.get('editorial_note') or '').strip()})
 return out

def primeiro_reis_units():
 path = ROOT / 'CorBo_vNext/texts/biblicos/1reis/1reis_unidades_documentais.json'
 data = json.loads(path.read_text(encoding='utf-8'))
 out = []
 for r in data['units']:
  texto = (r.get('text') or '').strip()
  if not texto:
   continue
  out.append({
   'id': r['id'], 'b': texto, 'p': '',
   'collection': '1 Reis', 'group': 'Antigo Testamento',
   'book': '1 Reis', 'reference': r.get('reference', ''),
   'reference_provisional': r.get('reference_provisional', False),
   'document_id': r.get('document_id', ''),
   'source': r.get('source_text_original', ''),
   'segmentation_status': r.get('segmentation_status', ''),
   'editorial_class': r.get('editorial_class', ''),
   'duplicate_text_count': r.get('duplicate_text_count', 1),
   'reviewed': False, 'status': 'provisional'
  })
 return out

def segundo_reis_units():
 path = ROOT / 'CorBo_vNext/texts/biblicos/2reis/2reis_unidades_documentais.json'
 data = json.loads(path.read_text(encoding='utf-8'))
 out = []
 for r in data['units']:
  texto = (r.get('text') or '').strip()
  if not texto:
   continue
  out.append({
   'id': r['id'], 'b': texto, 'p': '',
   'collection': '2 Reis', 'group': 'Antigo Testamento',
   'book': '2 Reis', 'reference': r.get('reference', ''),
   'reference_provisional': r.get('reference_provisional', False),
   'document_id': r.get('document_id', ''),
   'source': r.get('source_text_original', ''),
   'segmentation_status': r.get('segmentation_status', ''),
   'editorial_class': r.get('editorial_class', ''),
   'duplicate_text_count': r.get('duplicate_text_count', 1),
   'reviewed': False, 'status': 'provisional'
  })
 return out


def primeiro_samuel_units():
 path = ROOT / 'CorBo_vNext/texts/biblicos/1samuel/1samuel_unidades_documentais.json'
 data = json.loads(path.read_text(encoding='utf-8'))
 out = []
 for r in data['units']:
  texto = (r.get('text') or '').strip()
  if not texto: continue
  out.append({'id':r['id'],'b':texto,'p':'','collection':'1 Samuel',
   'group':'Antigo Testamento','book':'1 Samuel',
   'reference':r.get('reference') or '',
   'reference_provisional':r.get('reference_provisional',True),
   'document_id':r.get('document_id',''),
   'source':r.get('source_text_original',''),
   'segmentation_status':r.get('segmentation_status',''),
   'editorial_class':r.get('editorial_class',''),
   'duplicate_text_count':r.get('duplicate_text_count',1),
   'reviewed':False,'status':'provisional'})
 return out


def segundo_samuel_units():
 path = ROOT / 'CorBo_vNext/texts/biblicos/2samuel/2samuel_unidades_documentais.json'
 data = json.loads(path.read_text(encoding='utf-8'))
 out = []
 for r in data['units']:
  texto = (r.get('text') or '').strip()
  if not texto: continue
  out.append({'id':r['id'],'b':texto,'p':'','collection':'2 Samuel',
   'group':'Antigo Testamento','book':'2 Samuel',
   'reference':r.get('reference') or '',
   'reference_provisional':r.get('reference_provisional',True),
   'document_id':r.get('document_id',''),
   'source':r.get('source_text_original',''),
   'segmentation_status':r.get('segmentation_status',''),
   'editorial_class':r.get('editorial_class',''),
   'duplicate_text_count':r.get('duplicate_text_count',1),
   'reviewed':False,'status':'provisional'})
 return out


def josue_units():
 path = ROOT / 'CorBo_vNext/texts/biblicos/josue/josue_unidades_documentais.json'
 data = json.loads(path.read_text(encoding='utf-8'))
 out = []
 for r in data['units']:
  texto = (r.get('text') or '').strip()
  if not texto: continue
  out.append({'id':r['id'],'b':texto,'p':'','collection':'Josué',
   'group':'Antigo Testamento','book':'Josué',
   'reference':r.get('reference') or '',
   'reference_provisional':r.get('reference_provisional',True),
   'document_id':r.get('document_id',''),
   'source':r.get('source_text_original',''),
   'segmentation_status':r.get('segmentation_status',''),
   'editorial_class':r.get('editorial_class',''),
   'duplicate_text_count':r.get('duplicate_text_count',1),
   'reviewed':False,'status':'provisional'})
 return out


def juizes_units():
 path = ROOT / 'CorBo_vNext/texts/biblicos/juizes/juizes_unidades_documentais.json'
 data = json.loads(path.read_text(encoding='utf-8'))
 out = []
 for r in data['units']:
  texto = (r.get('text') or '').strip()
  if not texto: continue
  out.append({'id':r['id'],'b':texto,'p':'','collection':'Juízes',
   'group':'Antigo Testamento','book':'Juízes',
   'reference':r.get('reference') or '',
   'reference_provisional':r.get('reference_provisional',True),
   'document_id':r.get('document_id',''),
   'source':r.get('source_text_original',''),
   'segmentation_status':r.get('segmentation_status',''),
   'editorial_class':r.get('editorial_class',''),
   'duplicate_text_count':r.get('duplicate_text_count',1),
   'reviewed':False,'status':'provisional'})
 return out


def rute_units():
 path = ROOT / 'CorBo_vNext/texts/biblicos/rute/rute_unidades_documentais.json'
 data = json.loads(path.read_text(encoding='utf-8'))
 out = []
 for r in data['units']:
  texto = (r.get('text') or '').strip()
  if not texto: continue
  out.append({'id':r['id'],'b':texto,'p':'','collection':'Rute',
   'group':'Antigo Testamento','book':'Rute',
   'reference':r.get('reference') or '',
   'reference_provisional':r.get('reference_provisional',True),
   'document_id':r.get('document_id',''),
   'source':r.get('source_text_original',''),
   'segmentation_status':r.get('segmentation_status',''),
   'editorial_class':r.get('editorial_class',''),
   'duplicate_text_count':r.get('duplicate_text_count',1),
   'reviewed':False,'status':'provisional'})
 return out


def cronicas_units():
 path = ROOT / 'CorBo_vNext/texts/biblicos/cronicas/cronicas_unidades_documentais.json'
 data = json.loads(path.read_text(encoding='utf-8'))
 out = []
 for r in data['units']:
  texto = (r.get('text') or '').strip()
  if not texto: continue
  out.append({'id':r['id'],'b':texto,'p':'','collection':'1–2 Crônicas',
   'group':'Antigo Testamento','book':'1–2 Crônicas',
   'reference':r.get('reference') or '',
   'reference_provisional':r.get('reference_provisional',True),
   'document_id':r.get('document_id',''),
   'source':r.get('source_text_original',''),
   'segmentation_status':r.get('segmentation_status',''),
   'editorial_class':r.get('editorial_class',''),
   'duplicate_text_count':r.get('duplicate_text_count',1),
   'reviewed':False,'status':'provisional'})
 return out


def esdras_units():
 path = ROOT / 'CorBo_vNext/texts/biblicos/esdras/esdras_unidades_documentais.json'
 data = json.loads(path.read_text(encoding='utf-8'))
 out = []
 for r in data['units']:
  texto = (r.get('text') or '').strip()
  if not texto: continue
  out.append({'id':r['id'],'b':texto,'p':'','collection':'Esdras',
   'group':'Antigo Testamento','book':'Esdras',
   'reference':r.get('reference') or '',
   'reference_provisional':r.get('reference_provisional',True),
   'document_id':r.get('document_id',''),
   'source':r.get('source_text_original',''),
   'segmentation_status':r.get('segmentation_status',''),
   'editorial_class':r.get('editorial_class',''),
   'duplicate_text_count':r.get('duplicate_text_count',1),
   'reviewed':False,'status':'provisional'})
 return out


def judite_units():
 path = ROOT / 'CorBo_vNext/texts/biblicos/judite/judite_unidades_documentais.json'
 data = json.loads(path.read_text(encoding='utf-8'))
 out = []
 for r in data['units']:
  texto = (r.get('text') or '').strip()
  if not texto: continue
  out.append({'id':r['id'],'b':texto,'p':'','collection':'Judite',
   'group':'Antigo Testamento','book':'Judite',
   'reference':r.get('reference') or '',
   'reference_provisional':r.get('reference_provisional',True),
   'document_id':r.get('document_id',''),
   'source':r.get('source_text_original',''),
   'segmentation_status':r.get('segmentation_status',''),
   'editorial_class':r.get('editorial_class',''),
   'duplicate_text_count':r.get('duplicate_text_count',1),
   'reviewed':False,'status':'provisional'})
 return out


def ester_units():
 path = ROOT / 'CorBo_vNext/texts/biblicos/ester/ester_unidades_documentais.json'
 data = json.loads(path.read_text(encoding='utf-8'))
 out = []
 for r in data['units']:
  texto = (r.get('text') or '').strip()
  if not texto: continue
  out.append({'id':r['id'],'b':texto,'p':'','collection':'Ester',
   'group':'Antigo Testamento','book':'Ester',
   'reference':r.get('reference') or '',
   'reference_provisional':r.get('reference_provisional',True),
   'document_id':r.get('document_id',''),
   'source':r.get('source_text_original',''),
   'segmentation_status':r.get('segmentation_status',''),
   'editorial_class':r.get('editorial_class',''),
   'duplicate_text_count':r.get('duplicate_text_count',1),
   'reviewed':False,'status':'provisional'})
 return out

def enciclopedia_ii_units():
 """Enciclopédia Bororo II (Lendas): frase bororo na ortografia do CorBo + tradução numerada; forma impressa em `source`."""
 p=ENC2/'enciclopedia_ii_parallel.tsv'
 if not p.exists():return []
 rows=tsv(p);require(rows,['id','lenda','titulo','secao','numero','source','bororo','portuguese'],p)
 return [{'id':r['id'].strip(),'b':r['bororo'].strip(),'source':r['source'].strip(),'p':(r.get('portuguese') or '').strip(),'collection':'Enciclopédia Bororo II','group':'Documentary texts','lenda':int(r['lenda']),'title':r['titulo'].strip(),'section':r['secao'].strip(),'number':int(r['numero']),'page':r.get('pagina',''),'translation_page':r.get('pagina_traducao',''),'notes':[int(x) for x in (r.get('notas') or '').split(',') if x],'editorial_note':(r.get('editorial_note') or '').strip(),'reviewed':False,'status':'provisional'} for r in rows]
def enciclopedia_ii_texts():
 """Introdução, narrativa, variantes, notas, legendas e células interlineares, por lenda (docs/enciclopedia-bororo-ii.html)."""
 par=ENC2/'enciclopedia_ii_parallel.tsv'
 if not par.exists():return {'lendas':[]}
 lendas={}
 for r in tsv(par):
  ln=int(r['lenda']);lendas.setdefault(ln,{'lenda':ln,'title':r['titulo'],'bororo_title':r.get('texto_bororo_titulo',''),'translation_title':r.get('titulo_traducao',''),'editorial':[],'notes':[],'cells':{}})
 for r in tsv(ENC2/'enciclopedia_ii_editorial.tsv'):
  lendas[int(r['lenda'])]['editorial'].append({'type':r['tipo'],'label':r['rotulo'],'page':r['pagina'],'text':r['texto']})
 for r in tsv(ENC2/'enciclopedia_ii_notas.tsv'):
  lendas[int(r['lenda'])]['notes'].append({'n':int(r['nota']),'page':r['pagina'],'units':[x for x in r['unidades'].split(',') if x],'text':r['texto']})
 for r in tsv(ENC2/'enciclopedia_ii_interlinear.tsv'):
  ln=int(r['unit_id'].split('-')[3]);lendas[ln]['cells'].setdefault(r['unit_id'],[]).append([r['bororo_norm'],r['bororo'],r['glosa'],int(r['nota']) if r['nota'] else None,r.get('ligada')=='1'])
 return {'collection':'Enciclopédia Bororo II','source':'Albisetti, C. & Venturelli, A. J. Enciclopédia Bororo, vol. II: Lendas e antropônimos (1969)','lendas':[lendas[k] for k in sorted(lendas)]}

def enciclopedia_iii_units():
 """Enciclopédia Bororo III, parte I (Cantos): um verso por unidade, bororo na ortografia do CorBo + tradução da edição; forma da fonte em `source`."""
 p=ENC3/'enciclopedia_iii_parallel.tsv'
 if not p.exists():return []
 rows=tsv(p);require(rows,['id','canto','titulo','estrofe','verso','source','bororo','portuguese'],p)
 return [{'id':r['id'].strip(),'b':r['bororo'].strip(),'source':r['source'].strip(),'p':(r.get('portuguese') or '').strip(),'collection':'Enciclopédia Bororo III','group':'Documentary texts','canto':int(r['canto']),'title':r['titulo'].strip(),'stanza':r['estrofe'].strip(),'verse':int(r['verso']),'repeat':(r.get('repeticao') or '').strip(),'editorial_note':(r.get('editorial_note') or '').strip(),'reviewed':False,'status':'provisional'} for r in rows]
def enciclopedia_iii_texts():
 """Títulos, cobertura e metadados de cada canto (docs/enciclopedia-bororo-iii.html)."""
 p=ENC3/'enciclopedia_iii_cantos.tsv'
 if not p.exists():return {'cantos':[]}
 cs=[{'canto':int(r['canto']),'title':r['titulo'],'subtitle':r.get('subtitulo',''),'coverage':r.get('cobertura_fonte',''),'pages':r.get('paginas',''),'verses':int(r['versos']),'stanzas':int(r['estrofes']),'check':r.get('confere',''),'meta_label':r.get('metadados_rotulo',''),'meta':[x.strip() for x in (r.get('metadados') or '').split(' ¶ ') if x.strip()]} for r in tsv(p)]
 return {'collection':'Enciclopédia Bororo III','source':'Albisetti, César; Venturelli, Ângelo Jayme. Enciclopédia Bororo, vol. III, parte I. Campo Grande: Museu Regional Dom Bosco, 1976','cantos':sorted(cs,key=lambda c:c['canto'])}

def boe_ekeroia_units():
 """Boe Eke Roia, cantos clânicos (scripts/build_boe_ekeroia.py): uma estrofe por unidade (versos separados por " / ") com a
 interpretação em português; a paráfrase de Coqueiro em bororo corrente, quando há, é outra unidade (sufixo -P)."""
 p=BEK/'boe_ekeroia_parallel.tsv'
 if not p.exists():return []
 rows=tsv(p);require(rows,['id','cla','cd','genero','numero','faixa','bororo','portuguese','parafrase_bororo'],p)
 out=[]
 for r in rows:
  base={'collection':'Boe Eke Roia','group':'Documentary texts','clan':r['cla'],'cd':int(r['cd']),'genre':r['genero'],'title':r['cla']+' Eke Roia','number':r['numero'],'track':r['faixa'],'reviewed':False,'status':'provisional'}
  out.append({'id':r['id'],'b':r['bororo'],'p':r['portuguese'],'kind':'canto',**base})
  if r['parafrase_bororo'].strip():out.append({'id':r['id']+'-P','b':r['parafrase_bororo'],'p':r['portuguese'],'kind':'paráfrase',**base})
 return out
def boe_ekeroia_texts():
 """Estrofes com versos, notas e vocabulário (docs/boe-ekeroia.html)."""
 p=BEK/'boe_ekeroia_parallel.tsv'
 if not p.exists():return {'stanzas':[]}
 vs={};vo={}
 for r in tsv(BEK/'boe_ekeroia_versos.tsv'):vs.setdefault(r['estrofe'],[]).append([r['bororo'],r['source'],r['vocalizacao'],r['tipo']=='refrao'])
 for r in tsv(BEK/'boe_ekeroia_vocabulario.tsv'):vo.setdefault(r['id'],[]).append([r['bororo'],r['portuguese']])
 return {'collection':'Boe Eke Roia','stanzas':[{'id':r['id'],'clan':r['cla'],'cd':int(r['cd']),'genre':r['genero'],'series':r['titulo'],'number':r['numero'],'track':r['faixa'],'verses':vs.get(r['id'],[]),'p':r['portuguese'],'paraphrase':r['parafrase_bororo'],'note':r['nota'],'vocab':vo.get(r['id'],[])} for r in tsv(p)]}

def aroe_etawujedu_units():
 """Aroe Etawujedu, rituais descritos por Frederico Coqueiro (scripts/build_aroe_etawujedu.py): um parágrafo ou verso por
 unidade; títulos e notas em português ficam só no leitor."""
 p=AET/'aroe_etawujedu_parallel.tsv'
 if not p.exists():return []
 rows=tsv(p);require(rows,['id','ritual','titulo_ritual','tipo','source','bororo','portuguese','glosa'],p)
 return [{'id':r['id'],'b':r['bororo'],'source':r['source'],'p':r['portuguese'],'collection':'Aroe Etawujedu','group':'Documentary texts','ritual':int(r['ritual']),'title':r['titulo_ritual'],'speaker':'Frederico Coqueiro','kind':r['tipo'],'gloss':r['glosa'],'reviewed':False,'status':'provisional'} for r in rows if r['bororo'].strip()]
def aroe_etawujedu_texts():
 """Rituais completos, com títulos e notas (docs/aroe-etawujedu.html)."""
 p=AET/'aroe_etawujedu_parallel.tsv'
 if not p.exists():return {'rituals':[]}
 ls={}
 for r in tsv(p):ls.setdefault(r['ritual'],[]).append([r['id'],r['tipo'],r['bororo'],r['portuguese'],r['glosa'],r['source']])
 return {'collection':'Aroe Etawujedu','rituals':[{'n':int(r['ritual']),'half':r['metade'],'title':r['titulo'],'clan':r['cla'],'lines':ls.get(r['ritual'],[])} for r in tsv(AET/'aroe_etawujedu_rituais.tsv')]}

def cantos_ochoa(nome):
 """Cantos fúnebres e cantos festivos (scripts/build_cantos_ochoa.py): (unidades do índice, documentos do leitor). Uma estrofe
 por unidade, versos separados por " / "; as marcadas em `repetido_em` já estão noutra unidade e só aparecem no leitor."""
 col={'cantos-funebres':'Cantos fúnebres','cantos-festivos':'Cantos festivos'}[nome];d=ROOT/'CorBo_vNext/texts'/nome;f=nome.split('-')[1]
 p=d/f'{f}_parallel.tsv'
 if not p.exists():return [],{'works':[]}
 rows=tsv(p);require(rows,['id','obra','titulo_obra','tipo','numero','source','bororo','portuguese','glosa','repetido_em'],p)
 obras=tsv(d/f'{f}_obras.tsv');quem={r['obra']:r['informante'] for r in obras}
 units=[{'id':r['id'],'b':r['bororo'],'source':r['source'],'p':r['portuguese'],'collection':col,'group':'Documentary texts','work':int(r['obra']),'title':r['titulo_obra'],'speaker':quem[r['obra']],'number':r['numero'],'kind':r['tipo'],'gloss':r['glosa'],'reviewed':False,'status':'provisional'} for r in rows if r['bororo'].strip() and not r['repetido_em']]
 ls={}
 for r in rows:ls.setdefault(r['obra'],[]).append([r['id'],r['tipo'],r['bororo'],r['portuguese'],r['glosa'],r['source'],r['numero'],r['repetido_em']])
 return units,{'collection':col,'works':[{'n':int(r['obra']),'title':r['titulo'],'speaker':r['informante'],'place':r['lugar'],'date':r['data'],'lines':ls.get(r['obra'],[])} for r in obras]}

def oieigo_units():
 """Oieigo: um documento por linha do manifest.tsv. O texto é `reviewed`, ou `source` quando não há revisão; linhas só em português ficam no leitor."""
 d=ROOT/'CorBo_vNext/texts/oieigo';out=[]
 for m in tsv(d/'manifest.tsv'):
  rows=tsv(d/m['file']);require(rows,['id','source','portuguese','reviewed','portuguese_reviewed','editorial_note'],d/m['file'])
  for r in rows:
   r={k:v or '' for k,v in r.items() if k}
   b=(r['reviewed'] or r['source']).strip();p=(r['portuguese_reviewed'] or r['portuguese']).strip()
   if not b or (not r['reviewed'].strip() and b==p):continue
   out.append({'id':r['id'],'b':b,'source':r['source'],'p':p,'collection':'Oieigo','group':'Documentary texts','text':m['slug'],'title':m['title'],'kind':'interpretacao' if r['id'].endswith('-P') else 'texto','gloss':r['editorial_note'],'reviewed':False,'status':'provisional'})
 return out

def nonato_2008_units():
 """Nonato (2008), Apêndice 3: narrativas de Dário Brame e Zé Upe, uma unidade por frase (scripts/build_nonato_2008.py).
 `b` = texto normalizado (sem "_" nem hífens de Nonato), `source` = linha \\tx da dissertação, `p` = tradução de Nonato."""
 p=NON08/'nonato2008_parallel.tsv'
 if not p.exists():return []
 rows=tsv(p);require(rows,['id','texto','titulo','narrador','numero','ref','source','bororo','portuguese'],p)
 return [{'id':r['id'].strip(),'b':r['bororo'].strip(),'source':r['source'].strip(),'p':(r.get('portuguese') or '').strip(),'collection':'Nonato 2008','group':'Documentary texts','text':int(r['texto']),'title':r['titulo'].strip(),'speaker':r['narrador'].strip(),'number':int(r['numero']),'source_ref':r['ref'].strip(),'conllu_sent_id':(r.get('conllu_sent_id') or '').strip(),'editorial_note':(r.get('editorial_note') or '').strip(),'reviewed':False,'status':'provisional'} for r in rows]
def nonato_2008_texts():
 """Narrativas do Apêndice 3 com as linhas \\mb/\\gp/\\ps de Nonato por frase (docs/nonato-2008.html)."""
 p=NON08/'nonato2008_parallel.tsv'
 if not p.exists():return {'texts':[]}
 inter={}
 for r in tsv(NON08/'nonato2008_interlinear.tsv'):inter.setdefault(r['unit_id'],[]).append([r['tx'],r['mb'],r['gp'],r['ps']])
 texts={}
 for u in nonato_2008_units():
  t=texts.setdefault(u['text'],{'text':u['text'],'title':u['title'],'speaker':u['speaker'],'units':[]})
  t['units'].append({'id':u['id'],'n':u['number'],'ref':u['source_ref'],'b':u['b'],'source':u['source'],'p':u['p'],'note':u['editorial_note'],'conllu':u['conllu_sent_id'],'lines':inter.get(u['id'],[])})
 return {'collection':'Nonato 2008','source':'Nonato, Rafael Bezerra. Ainore Boe egore: um estudo descritivo da língua bororo e consequências para a teoria de caso e concordância. Dissertação (Mestrado em Linguística), IEL-UNICAMP, Campinas, 2008. Orientadora: Maria Filomena Spatti Sandalo. Apêndice 3, Narrativas analisadas.','texts':[texts[k] for k in sorted(texts)]}

def saberes_indigenas_units():
 """Saberes Indígenas na Escola, vol. 1 (Adugoenau org., EdUFMT 2019): cantos (um verso por unidade e metade), verbetes e
 parágrafos, com a versão em português do próprio livro quando há (scripts/build_saberes_indigenas.py)."""
 p=SIE/'saberes_indigenas_parallel.tsv'
 if not p.exists():return []
 rows=tsv(p);require(rows,['id','secao','texto','titulo_texto','tipo','numero','bororo','portuguese'],p)
 return [{'id':r['id'].strip(),'b':(r.get('reviewed') or r['bororo']).strip(),'source':r['bororo'].strip(),'p':(r.get('portuguese') or '').strip(),'collection':'Saberes Indígenas na Escola','group':'Documentary texts','section':r['secao'].strip(),'text':r['texto'].strip(),'title':r['titulo_texto'].strip(),'kind':r['tipo'].strip(),'number':r['numero'].strip(),'column':(r.get('coluna') or '').strip(),'entry':(r.get('titulo') or '').strip(),'author':(r.get('autor') or '').strip(),'page':(r.get('pagina') or '').strip(),'title_pt':(r.get('titulo_pt') or '').strip(),'page_pt':(r.get('pagina_pt') or '').strip(),'editorial_note':(r.get('editorial_note') or '').strip(),'reviewed':bool((r.get('reviewed') or '').strip()),'status':'reviewed' if (r.get('reviewed') or '').strip() else 'provisional'} for r in rows]
def saberes_indigenas_texts():
 """Textos, metadados, tradução de Juko Ro e notas editoriais, por seção (docs/saberes-indigenas.html)."""
 p=SIE/'saberes_indigenas_textos.tsv'
 if not p.exists():return {'texts':[]}
 units={}
 for u in saberes_indigenas_units():units.setdefault(u['text'],[]).append({k:u[k] for k in ('id','b','source','p','number','column','entry','author','page','title_pt','page_pt','editorial_note')})
 ed={}
 for r in tsv(SIE/'saberes_indigenas_editorial.tsv'):ed.setdefault(r['texto'] or r['secao'],[]).append({'type':r['tipo'],'page':r['pagina'],'text':r['texto_editorial']})
 ts=[{'text':r['texto'],'section':r['secao'],'title':r['titulo'],'kind':r['tipo'],'pages':r['paginas'],'columns':[x for x in r['colunas'].split(' | ') if x],'meta':[x for x in r['metadados'].split(' ¶ ') if x],'translation':[x for x in r['traducao'].split(' ¶ ') if x],'translation_pages':r['traducao_paginas'],'editorial':ed.get(r['texto'],[]),'units':units.get(r['texto'],[])} for r in tsv(p)]
 return {'collection':'Saberes Indígenas na Escola','source':'Adugoenau, Félix Rondon (org.). Boe Erudu Iware Jiboe, Iage, “Boe Erudu Iwadu Eda Bai” Kaedu Bapera: Ação Saberes Indígenas na Escola - ASIE, Ó Maragodae Keje Bapera Reo. Cuiabá: EdUFMT, 2019 (Coleção Saberes Indígenas na Escola, vol. 1).','section_notes':ed.get('Meruri Bororo',[]),'texts':ts}

def catecismo_1919_units():
 """Noções de Catecismo em lingua Boróro (Missão Salesiana, 1919): perguntas e respostas, mandamentos e orações, com
 o texto impresso (source, portuguese_source) e a revisão de FFG (bororo, portuguese) (scripts/build_catecismo_1919.py)."""
 p=CAT1919/'catecismo_1919_parallel.tsv'
 if not p.exists():return []
 rows=tsv(p);require(rows,['id','secao_num','secao','numero','tipo','source','bororo','portuguese_source','portuguese'],p)
 return [{'id':r['id'].strip(),'b':(r['bororo'] or r['source']).strip(),'source':r['source'].strip(),'p':(r['portuguese'] or r['portuguese_source']).strip(),'p_source':r['portuguese_source'].strip(),'collection':'Noções de Catecismo','group':'Documentary texts','section':r['secao'].strip(),'section_n':int(r['secao_num']),'number':r['numero'].strip(),'kind':r['tipo'].strip(),'page':r['pagina_bororo'].strip(),'page_pt':r['pagina_portugues'].strip(),'editorial_note':(r.get('nota') or '').strip(),'reviewed':False,'status':'provisional'} for r in rows]
def catecismo_1919_texts():
 """Seções, unidades e textos editoriais (portaria, prefácio, advertência) para docs/catecismo-1919.html."""
 secs={}
 for u in catecismo_1919_units():secs.setdefault(u['section_n'],{'n':u['section_n'],'title':u['section'],'units':[]})['units'].append({k:u[k] for k in ('id','kind','number','b','source','p','p_source','page','page_pt','editorial_note')})
 ed=[{'page':r['pagina'],'type':r['tipo'],'text':r['texto']} for r in tsv(CAT1919/'catecismo_1919_editorial.tsv')] if (CAT1919/'catecismo_1919_editorial.tsv').exists() else []
 return {'collection':'Noções de Catecismo','source':'Missão Salesiana. Noções de Catecismo em lingua Boróro. Colonia S. Coração; Cuyabá: Calhão & Filho, 1919.','editorial':ed,'sections':[secs[k] for k in sorted(secs)]}

def main():
 if not CORBO_CONLLU.is_file():
  raise SystemExit(f'CoNLL-U principal ausente: {CORBO_CONLLU}. Publique o arquivo antes de reconstruir os indices.')
 cr=tsv(COQ);coq=[{'id':r['id'].strip(),'b':r['bororo'].strip(),'p':r['portuguese'].strip(),'collection':'Coqueiro','group':'Documentary texts','reviewed':True,'status':'reviewed'} for r in cr]
 hm=[]
 if HM.exists():
  for r in tsv(HM):
   rev=(r.get('reviewed') or '').strip();hm.append({'id':r['id'].strip(),'b':rev or r['witness_a'].strip(),'p':(r.get('portuguese') or '').strip(),'collection':'História Mítica','group':'Documentary texts','reviewed':bool(rev),'status':'reviewed' if rev else 'provisional'})
 adu=[]
 if ADU.exists():
  for r in tsv(ADU):
   rev=(r.get('reviewed') or '').strip();src=(r.get('source') or '').strip();adu.append({'id':r['id'].strip(),'b':rev or src,'source':src,'p':(r.get('portuguese') or '').strip(),'collection':'Adugo Biri','group':'Documentary texts','reviewed':bool(rev),'status':'reviewed' if rev else 'provisional'})
 boe=[]
 if BOE.exists():
  for r in tsv(BOE):
   rev=(r.get('reviewed') or '').strip();src=(r.get('source') or '').strip();boe.append({'id':r['id'].strip(),'b':rev or src,'source':src,'p':(r.get('portuguese') or '').strip(),'collection':'Boe Ero','group':'Documentary texts','allow_empty_b':not bool(src),'section':(r.get('section') or '').strip(),'title':(r.get('title') or '').strip(),'speaker':(r.get('speaker') or '').strip(),'translator':(r.get('translator') or '').strip(),'source_number':(r.get('source_number') or '').strip(),'translation_number':(r.get('translation_number') or '').strip(),'editorial_note':(r.get('editorial_note') or '').strip(),'reviewed':bool(rev),'status':'reviewed' if rev else 'provisional'})
 biboral=[]
 if BIBOR.exists():
  for r in tsv(BIBOR):
   source=(r.get('source') or '').strip()
   reviewed=(r.get('reviewed') or '').strip()
   biboral.append({'id':r['id'].strip(),'b':reviewed or source,'source':source,'p':(r.get('portuguese_reviewed') or r.get('portuguese') or '').strip(),'collection':'Marigudu','group':'Documentary texts','title':'Marigudu','subtitle':'Criação segundo a Bíblia','reviewed':False,'status':'provisional','editorial_note':(r.get('editorial_note') or '').strip()})
 pmp=[]
 if PMP.exists():
  for r in tsv(PMP):
   pmp.append({'id':r['id'].strip(),'b':(r.get('bororo') or '').strip(),'source':(r.get('source') or '').strip(),'p':(r.get('portuguese') or '').strip(),'collection':'Paje Maria Pedrosa','group':'Documentary texts','title':'Paje Maria Pedrosa','subtitle':'A onça e o tamanduá','reviewed':False,'status':'provisional','editorial_note':(r.get('editorial_note') or '').strip()})
 enc2=enciclopedia_ii_units();enc3=enciclopedia_iii_units();bek=boe_ekeroia_units();aet=aroe_etawujedu_units();fun,funt=cantos_ochoa('cantos-funebres');fes,fest=cantos_ochoa('cantos-festivos');oie=oieigo_units();non08=nonato_2008_units();sie=saberes_indigenas_units();cat=catecismo_1919_units();bib=bible_units();bm=bakaru_units();pkb=pkb_units();te=textos_escritos_units();etn=etnobotanica_units();pc=pemo_coqueiro_units();arc=archive_additions_units();par=archive_parallel_units();allu=coq+hm+adu+boe+enc2+enc3+bek+aet+fun+fes+oie+non08+sie+cat+bib+biboral+pmp+bm+pkb+te+etn+pc+arc+par+primeiro_reis_units()+primeiro_samuel_units()+segundo_samuel_units()+judite_units()+ester_units()+esdras_units()+cronicas_units()+rute_units()+juizes_units()+josue_units()+segundo_reis_units();validate(allu);OUT.mkdir(parents=True,exist_ok=True)
 bakdocs=bakarudoge_documents();(OUT/'bakarudoge-documents.json').write_text(json.dumps(bakdocs,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 outputs={'coqueiro-units.json':coq,'historia-mitica-units.json':hm,'adugo-biri-units.json':adu,'boe-ero-units.json':boe,'enciclopedia-bororo-ii-units.json':enc2,'enciclopedia-bororo-iii-units.json':enc3,'boe-ekeroia-units.json':bek,'aroe-etawujedu-units.json':aet,'cantos-funebres-units.json':fun,'cantos-festivos-units.json':fes,'oieigo-units.json':oie,'nonato-2008-units.json':non08,'saberes-indigenas-units.json':sie,'catecismo-1919-units.json':cat,'biblia-units.json':bib,'marigudu-units.json':biboral,'paje-maria-pedrosa-units.json':pmp,'bakaru-maiwu-units.json':bm,'pao-kurirewu-bataru-units.json':pkb,'textos-escritos-units.json':te,'etnobotanica-units.json':etn,'pemo-coqueiro-units.json':pc,'archive-additions-units.json':arc,'archive-parallel-units.json':par,'corbo-units.json':allu}
 for name,data in outputs.items():(OUT/name).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 write_nt_parallel(bm,pkb)
 for n,d in (('funebres',funt),('festivos',fest)):(OUT/f'cantos-{n}-texts.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 (OUT/'aroe-etawujedu-texts.json').write_text(json.dumps(aroe_etawujedu_texts(),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 (OUT/'boe-ekeroia-texts.json').write_text(json.dumps(boe_ekeroia_texts(),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 (OUT/'enciclopedia-bororo-iii-texts.json').write_text(json.dumps(enciclopedia_iii_texts(),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 (OUT/'catecismo-1919-texts.json').write_text(json.dumps(catecismo_1919_texts(),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 (OUT/'saberes-indigenas-texts.json').write_text(json.dumps(saberes_indigenas_texts(),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 (OUT/'nonato-2008-texts.json').write_text(json.dumps(nonato_2008_texts(),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 (OUT/'enciclopedia-bororo-ii-texts.json').write_text(json.dumps(enciclopedia_ii_texts(),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 fs=forms(allu)
 by_collection=Counter(u.get('collection') or '(sem coleção)' for u in allu)
 by_group=Counter(u.get('group') or '(sem grupo)' for u in allu)
 by_status=Counter(u.get('status') or '(sem status)' for u in allu)
 by_collation=Counter(u.get('collation_status') for u in allu if u.get('collation_status'))
 stats={'units':len(allu),'tokens':sum(x['frequency'] for x in fs),'types':len(fs),'collections':sorted(by_collection),'units_by_collection':dict(sorted(by_collection.items())),'units_by_group':dict(sorted(by_group.items())),'units_by_status':dict(sorted(by_status.items())),'units_by_collation_status':dict(sorted(by_collation.items())),'reviewed_units':sum(bool(u.get('reviewed')) for u in allu),'provisional_units':sum(not bool(u.get('reviewed')) for u in allu),'top_forms':fs};(OUT/'corbo-stats.json').write_text(json.dumps(stats,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 cf=forms(coq);(OUT/'coqueiro-stats.json').write_text(json.dumps({'units':len(coq),'tokens':sum(x['frequency'] for x in cf),'types':len(cf),'collections':['Coqueiro'],'top_forms':cf},ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 md=morphology_data();payload=json.dumps(md,ensure_ascii=False,separators=(',',':'));(OUT/'morphology.json').write_text(payload,encoding='utf-8');(OUT/'ud-sentences.json').write_text(json.dumps(conllu_sentences(CORBO_CONLLU),ensure_ascii=False,separators=(',',':')),encoding='utf-8');(OUT/'dictionary-annotations.json').write_text(json.dumps(dictionary_annotation_data(),ensure_ascii=False,separators=(',',':')),encoding='utf-8');(OUT/'morpheme-tokens.json').write_text(json.dumps(morpheme_token_data(CORBO_CONLLU),ensure_ascii=False,separators=(',',':')),encoding='utf-8');(OUT/'collation.json').write_text(json.dumps(collation_data(),ensure_ascii=False,separators=(',',':')),encoding='utf-8');(OUT/'generator-attested-forms.json').write_text(json.dumps({'source':str(CORBO_CONLLU.relative_to(ROOT)),'inferred':False,'forms':generator_attested_forms(CORBO_CONLLU)},ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 (OUT/'pending-annotations.json').write_text(json.dumps(pending_annotations(CORBO_CONLLU),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 if not md['relacoes_lexicais']:raise SystemExit('Nenhuma relação foi extraída do CoNLL-U.')
 print(f'Geradas {len(allu)} unidades, incluindo {len(bib)} bíblicas e {len(biboral)} de Marigudu, {len(bm)} do Bakaru Maiwu, {len(pkb)} do Pao Kurirewu Bataru Kurirewu, {len(etn)} de Etnobotânica e {len(pc)} de Pemo–Coqueiro, {len(arc)} de Archive additions, {len(par)} de Archive parallel witnesses, e {len(md["relacoes_lexicais"])} formas CoNLL-U.')
if __name__=='__main__':main()

# Índice lexical compacto do painel lateral (docs/data/lexicon/), derivado dos arquivos acima.
import runpy as _runpy
_runpy.run_path(str(ROOT/'scripts/build_lexicon_panel.py'), run_name='__main__')
_runpy.run_path(str(ROOT/'scripts/build_interlinear.py'), run_name='__main__')
_runpy.run_path(str(ROOT/'scripts/build_statistics_summary.py'), run_name='__main__')
_runpy.run_path(str(ROOT/'scripts/build_downloads.py'), run_name='__main__')
_runpy.run_path(str(ROOT/'scripts/build_site_meta.py'), run_name='__main__')
