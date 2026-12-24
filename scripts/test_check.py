from check import check
def flags(h,d,w=None):
    return check(dict(history=h,drafts=[d],words=w or []))[0]['flags']
assert '句式重复' in flags(['哟今天怎么这么乖'],'嚯，今天怎么这么主动')
assert '语气词重复' in flags(['哟，早'],'哟，下班了')
assert '高频词 绝了' in flags(['绝了','太绝了'],'绝了',['绝了'])
assert '连续问句' in flags(['真的？','后来呢?'],'你呢？')
assert not flags(['明天几点','约在公司'],'三点见')
assert not flags(['哟早']+['嗯']*10,'哟晚安')
assert '高频词 其实' in flags([],'其实我其实没想好')
assert not flags(['好'],'好')
assert '连续邀请猜测' in flags(['你猜我吃了啥'],'猜猜今天谁来了')
assert '重复呼应开头' in flags(['上次你说的书'],'还记得那天吗')
assert '连续卖关子' in flags(['先不告诉你'],'告诉你个秘密')
assert not flags(['猜猜谁来了'],'晚安')
print('12 checks passed')
