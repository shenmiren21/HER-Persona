"""Offline heuristic checks for one conversation, oldest first."""
import json,re,sys
from pathlib import Path

def clean(s):
    return re.sub(r'[\W_]+','',s.lower())

def check(data):
    hist=data['history']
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
