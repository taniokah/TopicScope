"""CPU-only tests of actual notebook algorithm cell; no model or network required."""
import json, unittest
from pathlib import Path
import numpy as np
nb=json.loads((Path(__file__).resolve().parents[1]/'TopicScope.ipynb').read_text())
core=next(''.join(c['source']) for c in nb['cells'] if ''.join(c['source']).startswith('#@title 2.'))
ns={}; exec(compile(core,'<notebook core>','exec'),ns)
class Backend:
    def __init__(self): self.prompts=[]
    def embed(self,texts): return np.array([[1.,0.] if 'alpha' in t else [0.,1.] for t in texts],dtype=np.float32)
    def generate(self,prompt):
        self.prompts.append(prompt); return 'intermediate '+str(len(self.prompts))
class DemoTests(unittest.TestCase):
    def test_legacy_line_format(self):
        self.assertEqual(ns['parse_documents']('one\n\ntwo\n'),['one','two'])
    def test_jsonl_and_separator(self):
        self.assertEqual(ns['parse_documents']('{"article":"one"}\n{"text":"two"}','JSONL (article or text)'),['one','two'])
        self.assertEqual(ns['parse_documents']('one\ncontinued\n-----\ntwo','Documents separated by -----'),['one\ncontinued','two'])
    def test_invalid_data(self):
        with self.assertRaises(ValueError): ns['parse_documents'](' ')
        with self.assertRaises(ValueError): ns['parse_documents']('{"article":3}','JSONL (article or text)')
    def test_batch_boundary(self):
        self.assertEqual([i for ids,_ in ns['fixed_batches'](['a'*12,'b'*12,'c'],25) for i in ids],[0,1,2])
        with self.assertRaises(ValueError): ns['fixed_batches'](['x'*30],25)
    def test_stable_ties(self):
        self.assertEqual(ns['rank_articles'](np.array([[1.,0.]]),np.array([[1.,0.],[1.,0.],[0.,1.]]),2),[[0,1]])
    def test_rag_difference_and_grounding(self):
        docs=['alpha evidence','beta evidence']; top=[{'alpha':1.0},{'beta':1.0}]; outs=[]
        for m in ('Topic-Based RAG','Topic-Driven RAG'):
            b=Backend(); text,details=ns['summarize'](docs,m,top,b,1,1000)
            self.assertEqual(len(b.prompts),3); self.assertEqual(details['retrieved_indices'],[[0],[1]])
            self.assertIn('alpha evidence',b.prompts[0]); self.assertNotIn('beta evidence',b.prompts[0]); self.assertIn('beta evidence',b.prompts[1]); self.assertNotIn('Topics:',b.prompts[0]); outs.append(b.prompts)
        self.assertEqual(outs[0][:-1],outs[1][:-1]); self.assertIn('Topics:',outs[0][-1]); self.assertNotIn('Topics:',outs[1][-1]); self.assertEqual(outs[0][-1].split('Articles:\n')[-1],outs[1][-1].split('Articles:\n')[-1])
    def test_topic_only_and_hierarchy(self):
        b=Backend(); ns['summarize'](['alpha evidence'],'Topic-Based',[{'alpha':1.}],b,1,1000)
        self.assertEqual(len(b.prompts),1); self.assertNotIn('alpha evidence',b.prompts[0]); self.assertIn('Topics:',b.prompts[0])
        b=Backend(); ns['summarize'](['alpha evidence','beta evidence'],'Hierarchical',None,b,1,1000)
        self.assertEqual(len(b.prompts),1); self.assertIn('alpha evidence',b.prompts[0]); self.assertIn('beta evidence',b.prompts[0])
if __name__=='__main__': unittest.main()
