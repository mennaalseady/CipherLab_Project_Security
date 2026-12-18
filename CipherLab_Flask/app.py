from flask import Flask, render_template, request, jsonify, session
from web_service import ALGORITHM_META, operate, recover
from utils.validation import CipherError
from quiz.question_generator import generate_question, DIFFICULTIES
from quiz.quiz_manager import compute_correct_answer
from quiz.scoring import ScoreTracker
import secrets

app=Flask(__name__)
app.secret_key=secrets.token_hex(32)
app.config['MAX_CONTENT_LENGTH']=2*1024*1024

@app.get('/')
def index(): return render_template('index.html')

@app.get('/api/algorithms')
def algorithms(): return jsonify(ALGORITHM_META)

@app.post('/api/operate')
def api_operate():
    data=request.get_json(silent=True) or {}
    try:
        result=operate(data.get('algorithm',''),data.get('mode','encrypt'),data.get('text',''),data.get('key',''))
        return jsonify({'ok':True,**result})
    except (CipherError,ValueError,TypeError) as e: return jsonify({'ok':False,'error':str(e)}),400
    except Exception as e: return jsonify({'ok':False,'error':f'Operation failed: {e}'}),400

@app.post('/api/recover')
def api_recover():
    data=request.get_json(silent=True) or {}
    try: return jsonify({'ok':True,**recover(data.get('algorithm',''),data.get('plaintext',''),data.get('ciphertext',''))})
    except Exception as e: return jsonify({'ok':False,'error':str(e)}),400

@app.post('/api/quiz/start')
def quiz_start():
    data=request.get_json(silent=True) or {}; level=data.get('difficulty','Easy')
    if level not in DIFFICULTIES: level='Easy'
    q=generate_question(level)
    session['quiz']={'difficulty':level,'total':5,'answered':0,'correct':0,'question':{'alg_id':q.alg_id,'plaintext':q.plaintext,'key':q.key,'key_display':q.key_display}}
    return quiz_question_payload()

def quiz_question_payload():
    q=session.get('quiz')
    if not q: return jsonify({'ok':False,'error':'Start a quiz first.'}),400
    return jsonify({'ok':True,'difficulty':q['difficulty'],'question_number':q['answered']+1,'total':q['total'],'algorithm':next(a['name'] for a in ALGORITHM_META if a['id']==q['question']['alg_id']),'plaintext':q['question']['plaintext'],'key':q['question']['key_display']})

@app.post('/api/quiz/next')
def quiz_next():
    qz=session.get('quiz')
    if not qz: return jsonify({'ok':False,'error':'Start a quiz first.'}),400
    if qz['answered']>=qz['total']:
        return jsonify({'ok':True,'finished':True,'correct':qz['correct'],'total':qz['total'],'percentage':round(qz['correct']*100/qz['total'])})
    q=generate_question(qz['difficulty']); qz['question']={'alg_id':q.alg_id,'plaintext':q.plaintext,'key':q.key,'key_display':q.key_display}; session['quiz']=qz
    return quiz_question_payload()

@app.post('/api/quiz/answer')
def quiz_answer():
    qz=session.get('quiz'); data=request.get_json(silent=True) or {}
    if not qz: return jsonify({'ok':False,'error':'Start a quiz first.'}),400
    if qz['answered']>=qz['total']: return jsonify({'ok':False,'error':'Quiz already finished. Start a new quiz.'}),400
    q=qz['question']; from types import SimpleNamespace
    question=SimpleNamespace(alg_id=q['alg_id'],plaintext=q['plaintext'],key=q['key'])
    expected=compute_correct_answer(question); answer=data.get('answer','')
    norm=lambda s: ''.join(str(s).upper().split())
    ok=norm(answer)==norm(expected); qz['answered']+=1; qz['correct']+=int(ok); session['quiz']=qz
    return jsonify({'ok':True,'correct':ok,'expected':expected,'answered':qz['answered'],'total':qz['total'],'score':qz['correct']})

if __name__=='__main__': app.run(debug=True)
