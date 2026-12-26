import unittest
from check import check
from personal import topics, voice

class Persona(unittest.TestCase):
    def setUp(self):
        self.record=dict(source='user',sent=True,approved=True,contact='a',
                         date='2026-12-24',expires='2026-12-26',state='open',
                         tag='球赛',text='中 那明天再试\n哈哈')
    def test_voice(self):
        row=self.record
        summary=voice([row,dict(row,contact='b'),dict(row,sent=False),
                       dict(row,source='simulation'),dict(row,revoked=True),
                       dict(row,approved=False)],'a')
        self.assertEqual((summary['turns'],summary['multi'],summary['markers']['中']),(1,1,1))
        self.assertNotIn(row['text'],str(summary))
    def test_not_dialect(self):
        self.assertEqual(voice([dict(self.record,text='中午好')],'a')['markers']['中'],0)
    def test_empty(self):
        self.assertIsNone(voice([],'a')['median_length'])
    def test_across_days(self):
        self.assertTrue(topics([self.record],'a','2026-12-25',['球赛']))
        self.assertFalse(topics([self.record],'a','2026-12-27',['球赛']))
    def test_scope(self):
        for change in [dict(contact='b'),dict(state='closed'),dict(revoked=True),
                       dict(declined=True),dict(tag='电影'),dict(source='simulation')]:
            self.assertFalse(topics([dict(self.record,**change)],'a','2026-12-25',['球赛']))
    def flags(self,old,d,new=''):
        return check(dict(history=old,drafts=[d],incoming=new))[0]['flags']
    def test_rephrase(self):
        self.assertIn('可能换词复述己方旧意',self.flags(
           ['老板下回估计得给你单独备一勺胡椒'],'以后你进门估计胡椒就先备好了'))
    def test_new_angle(self):
        self.assertNotIn('可能换词复述己方旧意',self.flags(
           ['老板下回估计得给你单独备一勺胡椒'],'菜单上该多出个专属辣度了'))
    def test_advice(self):
        self.assertTrue(self.flags([],'那你先穿着吧','两只鞋都不一样'))
        self.assertFalse(self.flags([],'那你先穿着吧','怎么办'))
    def test_marker(self):
        self.assertTrue(self.flags(['中 那行'],'中 我看看'))
        self.assertFalse(self.flags(['中 那行'],'中午吃什么'))
    def test_long(self):
        h=['中 那行']+['第%d轮'%i for i in range(100)]
        self.assertFalse(self.flags(h,'中 我看看'))

if __name__=='__main__':
    unittest.main()
