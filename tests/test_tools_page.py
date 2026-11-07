import unittest
from editorial.tools_page import render_cards, replace_grid, sync, PAGE_URL

class ToolsPageTests(unittest.TestCase):
    def post(self, **kw):
        return dict(id='1', title='Guía <IA>', url='https://moneymeets-ai.blogspot.com/2026/11/guia.html', status='LIVE', labels=['Herramientas de IA'], published='2026-11-07T10:00:00Z', content='<img src="https://example.org/image.jpg"><p>'+'Texto de la guía. '*12+'</p>', **kw)

    def test_live_only_and_escape(self):
        draft=self.post();draft.update(id='2',status='DRAFT')
        other=self.post();other.update(id='3',labels=['IA'])
        cards,ids=render_cards([draft,other,self.post()])
        self.assertEqual(ids,['1']);self.assertIn('Guía &lt;IA&gt;',cards)

    def test_nested_grid_preserves_frame(self):
        source="HERO<div class='post-grid' id='mma-tools-feed'><article><div class='meta'>old</div></article></div>FOOTER"
        result=replace_grid(source,'NEW')
        self.assertEqual(result,"HERO<div class='post-grid' id='mma-tools-feed'>NEW</div>FOOTER")
        self.assertEqual(replace_grid(result,'NEW'),result)

    def test_missing_or_empty_refuses(self):
        with self.assertRaises(ValueError): replace_grid('unknown page','NEW')
        with self.assertRaises(ValueError): render_cards([])

    def test_newest_first(self):
        older=self.post();older.update(id='2',published='2026-11-01T10:00:00Z')
        self.assertEqual(render_cards([older,self.post()])[1],['1','2'])

    def test_sync_idempotent(self):
        post=self.post();cards,_=render_cards([post])
        class Fake:
            def posts(self): return [post]
            def request(self,method,path,**kw):
                self.assertion=method
                if method!='GET': raise AssertionError('Unexpected mutation')
                return {'url':PAGE_URL,'status':'LIVE','content':"<div id='mma-tools-feed'>"+cards+'</div>'}
        self.assertFalse(sync(Fake())['changed'])
