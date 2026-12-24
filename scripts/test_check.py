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
assert '多条追问' in flags([],'累吗？\n吃了吗？')
assert '分条过多' in flags([],'一\n二\n三\n四')
assert not flags([],'我吃了酸辣粉\n还加了醋')
assert not flags([],'一\n\n二\n三')
def closing(d):
    return check(dict(history=[],drafts=[d],closing=True))[0]['flags']
assert closing('吃啥呢') == ['收尾时可能仍在追问']
assert closing('还聊吗？')
assert not closing('好，晚安')
assert not flags([],'吃了吗？')
def review(src,draft):
    return check(dict(history=[],incoming=src,drafts=[draft]))[0]['flags']
assert '可能叠问' in flags([],'今天咋样 累不累')
assert not flags([],'今天咋样')
assert '连续三轮相同分条数' in flags(['甲\n乙','一\n二'],'真好\n羡慕')
assert not flags(['甲\n乙','一'],'真好\n羡慕')
assert review('刚到家躺下','那我不吵你了')==['核对是否过早收尾']
assert not review('累了，晚安','不打扰啦')
assert not review('困了，薄荷居然发芽了','春天来得有点晚')
assert '与对方原话重合较多' in review('我家薄荷终于发芽了','你家薄荷终于发芽了啊')
assert not review('没事','没事')
assert not flags(['一','二'],'好')
assert not review('累，不太想说话','那今晚不聊了')
assert '确认用户是否同意邀约' in review('一起去逛逛吗','行啊，要是在城里咱就一起去')
assert not review('一起去逛逛吗','几点开始？')
assert not review('我发你照片看看','好啊')
print('34 checks passed')
