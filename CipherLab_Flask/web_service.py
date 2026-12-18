"""Flask adapter around CipherLab's original algorithms. Original algorithm files are not edited."""
from __future__ import annotations
import ast, json, random, string, types
from pathlib import Path
from dataclasses import asdict
from services import cipher_service as classic
from utils.validation import CipherError
from algorithms import aes_original as aes, rsa_original as rsa

ROOT = Path(__file__).resolve().parent
ALPHABET = string.ascii_uppercase


def _load_defs(path, required, include_assignments=False):
    source = Path(path).read_text(encoding='utf-8')
    tree = ast.parse(source, filename=str(path))
    keep=[]
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef)):
            keep.append(node)
        elif include_assignments and isinstance(node, (ast.Assign, ast.AnnAssign)):
            # Only top-level data/constants; never execute interactive menu blocks.
            keep.append(node)
    ns={'__name__':'cipherlab_loaded_original'}
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(path), 'exec'), ns)
    missing=[name for name in required if name not in ns]
    if missing: raise RuntimeError(f"Missing original functions in {path}: {missing}")
    return types.SimpleNamespace(**{k:v for k,v in ns.items() if not k.startswith('__')})

vigenere = _load_defs(ROOT/'algorithms'/'vigenere_original.py', ['encrypt','decrypt','find_key'])
jefferson = _load_defs(ROOT/'algorithms'/'jefferson_disk.ipynb', [], include_assignments=False) if False else None
# Notebook is JSON: execute its imports, data constants and function definitions, skipping its input() menu.
nb=json.loads((ROOT/'algorithms'/'jefferson_disk.ipynb').read_text(encoding='utf-8'))
nb_ns={'__name__':'cipherlab_jefferson_original'}
for cell in nb.get('cells',[]):
    if cell.get('cell_type')!='code': continue
    src=''.join(cell.get('source',[]))
    if not src.strip(): continue
    tree=ast.parse(src)
    keep=[]
    for node in tree.body:
        if isinstance(node,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.Assign,ast.AnnAssign)):
            keep.append(node)
    exec(compile(ast.Module(body=keep,type_ignores=[]), 'jefferson_disk.ipynb','exec'),nb_ns)
jefferson=types.SimpleNamespace(**{k:v for k,v in nb_ns.items() if not k.startswith('__')})

ALGORITHM_META = [
 {'id':'caesar','name':'Caesar Cipher','category':'Classical','difficulty':'Beginner','description':'Shift each letter by a fixed number of alphabet positions.','key':'Integer shift','visual':'alphabet'},
 {'id':'monoalphabetic','name':'Monoalphabetic Substitution','category':'Classical','difficulty':'Intermediate','description':'Replace each letter using a 26-letter substitution alphabet.','key':'26-letter permutation','visual':'mapping'},
 {'id':'playfair','name':'Playfair Cipher','category':'Classical','difficulty':'Intermediate','description':'Encrypt letter pairs using a keyword-generated 5×5 square.','key':'Keyword','visual':'digraph'},
 {'id':'rail_fence','name':'Rail Fence Cipher','category':'Classical','difficulty':'Beginner','description':'Rearrange characters along a zig-zag rail pattern.','key':'Number of rails','visual':'transposition'},
 {'id':'hill','name':'Hill Cipher','category':'Classical','difficulty':'Advanced','description':'Transform pairs of letters using matrix multiplication modulo 26.','key':'Invertible 2×2 matrix','visual':'matrix'},
 {'id':'otp','name':'One-Time Pad','category':'Classical','difficulty':'Advanced','description':'Combine each plaintext letter with a random, equal-length key pad.','key':'Random/equal-length pad','visual':'mapping'},
 {'id':'aes','name':'AES-256 GCM','category':'Modern','difficulty':'Advanced','description':'Authenticated encryption using AES-256-GCM and a password-derived key.','key':'Password','visual':'block'},
 {'id':'rsa','name':'RSA','category':'Modern','difficulty':'Advanced','description':'Public-key encryption using modular exponentiation. Educational small-prime implementation.','key':'Public/private key pair','visual':'block'},
 {'id':'vigenere','name':'Vigenère Cipher','category':'Classical','difficulty':'Intermediate','description':'Use a repeating keyword to apply changing Caesar shifts.','key':'Alphabetic keyword','visual':'mapping'},
 {'id':'jefferson','name':'Jefferson Disk / Wheel','category':'Classical','difficulty':'Advanced','description':'Use an ordered set of shuffled disks and a shared rotational offset.','key':'Disk order + offset','visual':'wheel'},
]


def _clean_letters(s): return ''.join(ch.upper() for ch in str(s) if ch.isascii() and ch.isalpha())
def _int_key(value, label):
    try: return int(str(value).strip())
    except Exception: raise CipherError(f'{label} must be a whole number.')
def _steps_charwise(source, result, key='', algorithm=''):
    # One visual unit per actual independently transformed input character.
    out=[]; idx=0
    for i,ch in enumerate(source):
        if ch.isalpha() and ch.isascii():
            target=result[idx] if idx < len(result) else ch
            k=''
            if algorithm=='vigenere' and key: k=key[idx%len(key)].upper()
            elif algorithm=='otp' and key: k=key[idx%len(key)].upper()
            out.append({'index':i,'input':ch,'output':target,'key':k,'unit':'letter'})
            idx+=1
        else:
            out.append({'index':i,'input':ch,'output':ch,'key':'','unit':'unchanged'})
    return out

def operate(alg_id, mode, text, key):
    if mode not in ('encrypt','decrypt'): raise CipherError('Choose encrypt or decrypt.')
    if alg_id in classic.ALGORITHMS:
        result=(classic.encrypt if mode=='encrypt' else classic.decrypt)(alg_id,text,key)
        steps=[]
        if alg_id in ('playfair','hill'):
            clean=_clean_letters(text)
            if alg_id=='playfair':
                clean=clean.replace('J','I')
                if mode=='encrypt':
                    # Mirror the original's pair preparation (display only): split doubles and pad with X/Q.
                    prepared=''; i=0
                    while i<len(clean):
                        if i+1==len(clean) or clean[i]==clean[i+1]:
                            prepared+=clean[i]+('X' if clean[i]!='X' else 'Q'); i+=1
                        else:
                            prepared+=clean[i:i+2]; i+=2
                    clean=prepared
            unit=2
            if alg_id=='hill':
                import math
                unit=max(2,math.isqrt(len([v for v in str(key).replace(',',' ').split()]) or 4))
                if unit*unit!=len(str(key).replace(',',' ').split()): unit=2
            out=result.text
            clean=clean+'X'*(-len(clean)%unit) if alg_id=='hill' else clean
            for i in range(0,len(clean),unit):
                steps.append({'index':i//unit,'input':clean[i:i+unit],'output':out[i:i+unit],'key':str(key),'unit':'pair'})
        elif alg_id=='rail_fence':
            rails=_int_key(key,'Rails')
            text=''.join(text.split())
            pattern=[]; row=0; direction=1
            if rails>=len(text):
                steps=[{'index':i,'input':c,'output':c,'key':'Unchanged','unit':'transposition'} for i,c in enumerate(text)]
                return {'result':result.text,'key':result.key,'notes':result.notes,'steps':steps,'visual':classic.ALGORITHMS[alg_id].type}
            for _ in text:
                pattern.append(row)
                if row==0: direction=1
                elif row==rails-1: direction=-1
                row+=direction
            if mode=='encrypt':
                grouped=[i for r in range(rails) for i,x in enumerate(pattern) if x==r]
                for pos,src_i in enumerate(grouped): steps.append({'index':pos,'input':text[src_i],'output':result.text[pos],'key':f'Rail {pattern[src_i]+1}','unit':'transposition'})
            else:
                for i,ch in enumerate(text): steps.append({'index':i,'input':ch,'output':result.text[i] if i<len(result.text) else '', 'key':f'Rail {pattern[i]+1}','unit':'transposition'})
        else:
            steps=_steps_charwise(text,result.text,result.key,alg_id)
        return {'result':result.text,'key':result.key,'notes':result.notes,'steps':steps,'visual':classic.ALGORITHMS[alg_id].type}

    if alg_id=='vigenere':
        k=_clean_letters(key)
        if not k: raise CipherError('Enter an English-letter Vigenère key.')
        if not text: raise CipherError('Enter text first.')
        result=vigenere.encrypt(text,k) if mode=='encrypt' else vigenere.decrypt(text,k)
        return {'result':result,'key':k,'notes':['The key advances only when an English letter is processed; spaces and punctuation remain unchanged.'],'steps':_steps_charwise(text,result,k,'vigenere'),'visual':'Repeating key alignment'}

    if alg_id=='aes':
        if not key: raise CipherError('Enter a password.')
        if mode=='encrypt': result=aes.aes_encrypt(text,key)
        else: result=aes.aes_decrypt(text,key)
        if mode=='decrypt' and result.startswith('Decryption failed!'): raise CipherError(result)
        return {'result':result,'key':key,'notes':['AES-256-GCM processes the message as authenticated data, not as independent alphabet letters. Salt, nonce and authentication tag are included in the Base64 payload.'],'steps':[{'index':1,'input':'Plaintext bytes' if mode=='encrypt' else 'Base64 payload','output':'Authenticated ciphertext' if mode=='encrypt' else 'Verified plaintext bytes','key':'PBKDF2-HMAC-SHA256 → 256-bit key','unit':'block'}],'visual':'AES-GCM authenticated block operation'}

    if alg_id=='rsa':
        if mode=='encrypt':
            if not text: raise CipherError('Enter text first.')
            pub,priv,info=rsa.gen_keys()
            blocks=rsa.encrypt(text,pub)
            result=json.dumps({'ciphertext':blocks,'public_key':list(pub)},separators=(',',':'))
            return {'result':result,'key':json.dumps({'public_key':pub,'private_key':priv}), 'notes':[f'Generated educational key pair. p={info[0]}, q={info[1]}, n={pub[1]}. Save the private key to decrypt.','This supplied RSA implementation uses small primes and is for learning only.'],'steps':[{'index':i,'input':ch,'output':str(blocks[i]),'key':f'm={ord(ch)}; c=m^e mod n','unit':'rsa-block'} for i,ch in enumerate(text)],'visual':'RSA modular exponentiation'}
        try:
            payload=json.loads(text); blocks=payload['ciphertext']
            k=json.loads(key) if isinstance(key,str) else key
            priv=tuple(k.get('private_key',k))
            result=rsa.decrypt([int(x) for x in blocks],priv)
        except Exception as e: raise CipherError('For RSA decryption, paste the JSON ciphertext and the saved JSON key from encryption. '+str(e))
        return {'result':result,'key':key,'notes':['Each ciphertext integer is decrypted with m = c^d mod n.'],'steps':[{'index':i,'input':str(c),'output':result[i] if i<len(result) else '', 'key':'m = c^d mod n','unit':'rsa-block'} for i,c in enumerate(blocks)],'visual':'RSA modular exponentiation'}

    if alg_id=='jefferson':
        clean=_clean_letters(text)
        if not clean: raise CipherError('Enter English letters only.')
        if len(clean)>36: raise CipherError('Jefferson Disk supports up to 36 letters per message.')
        if mode=='encrypt':
            order,offset=jefferson.generate_key(len(clean))
            result=jefferson.encrypt(clean,order,offset)
            key=json.dumps({'order':order,'offset':offset})
            steps=[]
            for i,(p,c,d) in enumerate(zip(clean,result,order)):
                disk=jefferson.DISKS[d-1]
                steps.append({'index':i,'input':p,'output':c,'key':f'Disk {d}, offset {offset}','unit':'wheel'})
            return {'result':result,'key':key,'notes':['Save both the disk order and offset; both are required to decrypt.'],'steps':steps,'visual':'36-disk wheel mapping'}
        try:
            k=json.loads(key); order=k['order']; offset=int(k['offset'])
            if len(order)!=len(clean) or not 1<=offset<=25: raise ValueError('Key length or offset is invalid.')
            result=jefferson.decrypt(clean,order,offset)
        except Exception as e: raise CipherError('Jefferson key must be JSON containing disk order and offset from encryption. '+str(e))
        steps=[{'index':i,'input':c,'output':p,'key':f'Disk {order[i]}, offset {offset}','unit':'wheel'} for i,(c,p) in enumerate(zip(clean,result))]
        return {'result':result,'key':key,'notes':['Each ciphertext letter is located on its assigned disk and rotated backward by the shared offset.'],'steps':steps,'visual':'36-disk wheel mapping'}
    raise CipherError('Unknown algorithm.')


def recover(alg_id, plain, cipher):
    if alg_id in classic.ALGORITHMS:
        r=classic.recover_key(alg_id,plain,cipher)
        return {'status':r.status,'key':r.key_text,'message':r.message,'details':r.details}
    if alg_id=='vigenere':
        k=vigenere.find_key(plain,cipher)
        return {'status':'found' if k else 'failed','key':k,'message':'Key inferred from the supplied plaintext/ciphertext.' if k else 'Could not infer a key.' ,'details':[]}
    if alg_id=='jefferson': return {'status':'unsupported','message':'The disk order is required; the supplied function only recovers the offset when disk order is known.','details':['Provide the known disk order to the original find_key function.']}
    if alg_id in ('aes','rsa'): return {'status':'unsupported','message':'This algorithm does not support key recovery from a plaintext/ciphertext pair in this learning app.','details':[]}
    return {'status':'unsupported','message':'Key recovery is not available.','details':[]}
