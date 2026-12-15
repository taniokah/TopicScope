"""Exercise notebook UI callbacks; use real ipywidgets if installed, otherwise a small test double."""
import json, unittest, sys, types, importlib.util
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

def widget_double():
    """Model option replacement and value observers without a frontend."""
    class Layout(types.SimpleNamespace):
        def __init__(self,**kw): super().__init__(**kw)
    class Widget:
        def __init__(self, children=(), **kw):
            self.children=children; self._observers=[]; self._value=None; self._options=[]; self._titles={}
            self.layout=kw.pop('layout',Layout()); self.disabled=False
            options=kw.pop('options',None)
            value=kw.pop('value',None)
            self.__dict__.update(kw)
            if options is not None: self.options=options
            if value is not None: self.value=value
        @property
        def value(self): return self._value
        @value.setter
        def value(self,v):
            old=self._value; self._value=v
            if old!=v:
                for fn in list(self._observers): fn({'old':old,'new':v,'name':'value','owner':self})
        @property
        def options(self): return self._options
        @options.setter
        def options(self,opts):
            self._options=list(opts)
            self.value=(opts[0][1] if isinstance(opts[0],tuple) else opts[0]) if opts else None
        def observe(self,fn,names='value'): self._observers.append(fn)
        def on_click(self,fn): self._click=fn
        def click(self):
            if not self.disabled: self._click(self)
        def set_title(self,index,title): self._titles[index]=title
        def __enter__(self): return self
        def __exit__(self,*args): pass
    module=types.ModuleType('ipywidgets'); module.Layout=Layout
    for name in ['ToggleButtons','Button','Box','VBox','HTML','Dropdown','FileUpload','BoundedIntText','Text','Image','IntProgress','Output','Accordion']:
        setattr(module,name,Widget)
    return module

class LanguageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        nb=json.loads((Path(__file__).resolve().parents[1]/'TopicScope.ipynb').read_text())
        cls.ns={ 'PROFILE':'light' }
        exec(compile(''.join(nb['cells'][2]['source']),'<core>','exec'),cls.ns)
        colab=types.ModuleType('google.colab')
        colab.output=types.SimpleNamespace(no_vertical_scroll=lambda:None)
        colab.files=types.SimpleNamespace(download=lambda path:None)
        modules={'google.colab':colab}
        if importlib.util.find_spec('ipywidgets') is None: modules['ipywidgets']=widget_double()
        with patch.dict(sys.modules,modules), patch('IPython.display.display'), redirect_stdout(StringIO()):
            exec(compile(''.join(nb['cells'][4]['source']),'<ui>','exec'),cls.ns)
    def test_summary_precedes_comparison_in_both_languages(self):
        x=self.ns
        children=x['app'].children
        for lang, titles in [('en', ('3. Summarization','4. Summary','5. Four-method comparison')), ('ja', ('3. 要約生成','4. 要約全文','5. 4手法の比較'))]:
            x['lang'].value=lang
            for panel, title in zip(children[5:8], titles):
                self.assertIn(title, panel.children[0].value)
            self.assertIs(children[6].children[-1],x['summary_body'])
            self.assertIs(children[7].children[1],x['comparison'])
            self.assertIs(children[7].children[-1],x['workload'])
        x['lang'].value='en'

    def test_english_default(self):
        x=self.ns
        self.assertEqual(x['lang'].value,'en')
        self.assertEqual(x['dataset'].value,1000)
        self.assertEqual(x['load_dataset'].description,'Load dataset')
        self.assertIn('No collection loaded',x['source_info'].value)
    def test_roundtrip_preserves_analysis_and_selection(self):
        x=self.ns
        x['dataset'].value=20; x['do_load_dataset'](None)
        x['fmt'].value='JSONL (article or text)'; x['method'].value='Topic-Driven RAG'
        x['state']['top']=[{'library':1.0}]; x['state']['matrix']=object()
        x['topic_image'].value=b'fake-png'; x['topic_image'].layout.display='block'
        x['state']['results']['Topic-Based']={'summary':'Unchanged <English> summary','online_seconds':1.,'topic_setup_seconds':2.,'index_setup_seconds':0.,'keyword_coverage':.5,'llm_calls':1,'words':3,'source_documents':0,'article_selections':0,'attempts':1,'input_tokens':2,'output_tokens':3}
        x['refresh_results']()
        state=x['state']; original_docs=state['docs']; original_top=state['top']; original_matrix=state['matrix']; original_results=state['results']; original_prov=state['provenance']
        x['report'](x['topic_label'],x['topic_bar'],x['topic_progress'],'LDA training',2,30,0)
        x['lang'].value='ja'
        self.assertEqual(x['load_dataset'].description,'データ取得')
        self.assertIn('内蔵人工サンプル',x['source_info'].value)
        self.assertIn('LDA学習',x['topic_label'].value)
        self.assertIn('キーワードカバレッジ',x['comparison'].value)
        self.assertIn('Unchanged &lt;English&gt; summary',x['summary_body'].value)
        self.assertEqual(x['summary_view']['method'],'Topic-Based')
        self.assertEqual(x['method'].value,'Topic-Driven RAG')
        self.assertEqual(x['fmt'].value,'JSONL (article or text)')
        self.assertEqual(x['dataset'].value,20)
        self.assertEqual(bytes(x['topic_image'].value),b'fake-png')
        self.assertIs(state['docs'],original_docs); self.assertIs(state['top'],original_top); self.assertIs(state['matrix'],original_matrix); self.assertIs(state['results'],original_results); self.assertIs(state['provenance'],original_prov)
        x['lang'].value='en'
        self.assertIn('LDA training',x['topic_label'].value)
        self.assertIn('Keyword coverage',x['comparison'].value)
        self.assertEqual(x['method'].value,'Topic-Driven RAG')
        self.assertEqual(x['summary_view']['method'],'Topic-Based')
        self.assertEqual(bytes(x['topic_image'].value),b'fake-png')

    def test_summary_buttons_select_distinct_results(self):
        x=self.ns
        x['lang'].value='en'
        x['dataset'].value=20; x['do_load_dataset'](None)
        x['state']['top']=[{'library':1.0}]
        x['topic_image'].value=b'unchanged-png'
        expected={m:f'Unique summary {i} <safe>' for i,m in enumerate(x['METHODS'])}
        for m,summary in expected.items():
            x['state']['results'][m]={'summary':summary,'online_seconds':1.,'topic_setup_seconds':2.,'index_setup_seconds':0.,'keyword_coverage':.5,'llm_calls':1,'words':4,'source_documents':0,'article_selections':0,'attempts':1,'input_tokens':2,'output_tokens':3}
        x['refresh_results'](preferred='Hierarchical')
        results=x['state']['results']; controls=dict(x['summary_buttons'])
        # Click through all methods in both languages and check exact escaped text.
        from html import escape
        for language in ('en','ja','en'):
            x['lang'].value=language
            for m in reversed(x['METHODS']):
                x['summary_buttons'][m].click()
                self.assertEqual(x['summary_view']['method'],m)
                self.assertIn(escape(expected[m]),x['summary_body'].value)
                for other in x['METHODS']:
                    if other!=m: self.assertNotIn(escape(expected[other]),x['summary_body'].value)
                self.assertEqual(x['summary_buttons'][m].button_style,'primary')
                self.assertIs(x['summary_buttons'][m],controls[m])
            self.assertIs(x['state']['results'],results)
            self.assertEqual(bytes(x['topic_image'].value),b'unchanged-png')
        # Refresh comparison table without changing selected method.
        x['refresh_results']()
        self.assertEqual(x['summary_view']['method'],x['METHODS'][0])
        self.assertIn(escape(expected[x['METHODS'][0]]),x['summary_body'].value)
        x['clear_results']()
        self.assertIsNone(x['summary_view']['method'])
        self.assertTrue(all(b.disabled for b in x['summary_buttons'].values()))
        self.assertNotIn('Unique summary',x['summary_body'].value)

if __name__=='__main__': unittest.main()
