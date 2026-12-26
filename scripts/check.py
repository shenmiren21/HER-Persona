"""Offline heuristic checks for one conversation, oldest first."""
import json,re,sys
from pathlib import Path

def clean(s):
    return re.sub(r'[\W_]+','',s.lower())

def current_history(data):
    hist=data['history']
    if 'session' not in data and 'history_sessions' not in data:
        return hist
    sid=data.get('session')
    ids=data.get('history_sessions')
    if not isinstance(sid,str) or not sid.strip() or not isinstance(ids,list) or len(ids)!=len(hist):
        raise ValueError('请同时传入 session 和等长的 history_sessions')
    start=len(ids)
    while start and ids[start-1]==sid:
        start-=1
    return hist[start:]

def behavior(text):
    if re.match('^(是啊|对啊|没错|确实|就是啊|可不是|那倒是|我也觉得|说得对)',text):
        return '附和'
    if re.match('^(赶紧|快去|早点|你应该|你得|记得|你先|别忘了)',text):
        return '叮嘱'
    return None

def normalize(text):
    # Conservative lexical clues, not a general semantic classifier.
    for pattern, token in [('下回|下次|以后|往后', '后'), ('准备好|准备|备好|备上|预备|备', '备'),
                           ('歇一歇|休息|歇着|歇会儿','歇'), ('回来|回家','回')]:
        text=re.sub(pattern, token, text)
    return text


def repeat_hint(s, old):
    if len(s)<7:
        return False
    u=normalize(s)
    a=set(zip(u,u[1:]))
    for t in old[-3:]:
        if t==s or len(t)<7:
            continue
        v=normalize(t)
        b=set(zip(v,v[1:]))
        # Preserve direction changes and avoid interpreting a negation as agreement.
        if bool(re.search('不|没|取消',u)) != bool(re.search('不|没|取消',v)):
            continue
        hits=len(a & b)
        if hits>=4 and hits/min(len(a),len(b))>=0.55:
            return True
        if len(a & b)>=2 and len(set(u)&set(v))>=6 and len(set(u)&set(v))/min(len(set(u)),len(set(v)))>=0.5:
            return True
    return False


def check(data):
    hist=current_history(data)
    drafts=data['drafts']
    words=data.get('words',[])
    for a in (hist,drafts,words):
        if not isinstance(a,list) or not all(isinstance(x,str) and x.strip() for x in a):
            raise ValueError('请用非空字符串组成列表')
    if not drafts:
        raise ValueError('至少提供一条草稿')
    closing=data.get('closing',False)
    if not isinstance(closing,bool):
        raise ValueError('closing 必须为布尔值')
    incoming=data.get('incoming','')
    if not isinstance(incoming,str):
        raise ValueError('incoming 必须为字符串')
    source=clean(incoming)
    def count_lines(msg):
        return sum(bool(line.strip()) for line in msg.splitlines())
    old=[clean(s) for s in hist[-10:]]
    pattern=r'^(?:哎哟|哎呦|哟|嚯|啧啧?|嘿嘿?|诶|哈哈+|好家伙)'
    def opener(s):
        m=re.match(pattern,s)
        return m[0] if m else ''
    def frame(s):
        s=re.sub(pattern,'',s)
        s=re.sub(r'^(你)?(今天|这次|现在|又|最近)?你?','',s)
        return next((p for p in ('怎么这么','是不是','该不会','怎么又','有没有','要不要') if s.startswith(p)),'')
    out=[]
    for i,d in enumerate(drafts,1):
        s=clean(d)
        flags=[]
        if repeat_hint(s,old):
            flags.append('可能换词复述己方旧意')
        if re.match(r'^中(?:$|[，。！,\s]|那|啊|吧)',d) and any(
                re.match(r'^中(?:$|[，。！,\s]|那|啊|吧)',m) for m in hist[-4:]):
            flags.append('方言确认词连续使用')
        if incoming and not closing and not re.search('怎么办|怎么做|帮我|建议|咋办|不想说|晚安',incoming):
            if re.search('那你就|那你先|别硬撑|别跟.{0,4}较劲|记得跟我说|困了就|你去躺',s):
                flags.append('核对是否需要安排或劝解')
        mode=behavior(s)
        if mode and len(old)>=2 and all(behavior(x)==mode for x in old[-2:]):
            flags.append('连续三轮'+mode)
        if len(s)>=4 and s in old:
            flags.append('整句重复')
        if len(s)>=3 and any(x.startswith(s[:3]) for x in old[-3:]):
            flags.append('开头三字重复')
        if opener(s) and any(opener(x)==opener(s) for x in old[-3:]):
            flags.append('语气词重复')
        if frame(s) and any(frame(x)==frame(s) for x in old[-4:]):
            flags.append('句式重复')
        for w in dict.fromkeys(['拿捏','确实','说真的','好家伙','怎么说呢','其实','真的']+words):
            k=clean(w)
            if k and k in s and (s.count(k)>1 or sum(k in x for x in old)>=2):
                flags.append('高频词 '+w)
        if len(hist)>=2 and all(x.rstrip().endswith(('?','？')) for x in hist[-2:]+[d]):
            flags.append('连续问句')
        for label,pat in [('连续卖关子',r'^(告诉你个秘密|先不告诉你|我发现了?个秘密)'),
                          ('连续邀请猜测',r'^(你猜|猜猜|猜一下)'),
                          ('重复呼应开头',r'^(还记得|记不记得|上次你说|你上次说)')]:
            if re.match(pat,s) and any(re.match(pat,x) for x in old[-2:]):
                flags.append(label)
        bubbles=[line.strip() for line in d.splitlines() if line.strip()]
        # A flag invites review, never a mandatory rewrite.
        if len(bubbles)>=2 and len(hist)>=2 and all(
                count_lines(m)==len(bubbles) for m in hist[-2:]):
            flags.append('连续三轮相同分条数')
        if source and len(s)>=6:
            hits=sum(s[j:j+3] in source for j in range(len(s)-2))
            if hits>=4 and hits/(len(s)-2)>=0.45:
                flags.append('与对方原话重合较多')
        if len(re.findall(r'咋样|怎么样|累不累|忙不忙|干嘛呢|在哪儿|吃了没|睡了没|有没有|是不是|要不要',d))>=2:
            flags.append('可能叠问')
        if not closing and re.search('累|躺|困|烦|心情不',incoming) and not re.search(
                '不聊|不太?想说|想静静|别打扰|晚安|要睡|先忙|想自己待',incoming) and re.search(
                '不吵你|不打扰|不聊了|先撤了|不用回我|少说话',d):
            flags.append('核对是否过早收尾')
        if re.search('一起|一块|咱俩|烧烤不|约不约',incoming) and re.search(
                r'^(好啊|行啊|可以啊|没问题)|咱就一起|我一定去',d.strip()):
            flags.append('确认用户是否同意邀约')
        if len(bubbles)>3:
            flags.append('分条过多')
        if sum(line.endswith(('?','？')) for line in bubbles)>1:
            flags.append('多条追问')
        if closing and re.search(r'[?？]|(?:吗|么|呢)[。！!~～]*$',d.strip()):
            flags.append('收尾时可能仍在追问')
        out.append(dict(index=i,flags=flags))
    return out

if __name__=='__main__':
    if len(sys.argv)!=2:
        sys.exit('python scripts/check.py sample.json')
    try:
        print(json.dumps(check(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))),ensure_ascii=False,indent=2))
    except (KeyError,TypeError,ValueError,OSError) as e:
        sys.exit(str(e))
