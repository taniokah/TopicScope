"""Offline tests for sampling, provenance and generation accounting."""
import json, unittest, hashlib, ast
from pathlib import Path
import numpy as np
import pandas as pd
nb=json.loads((Path(__file__).resolve().parents[1]/'TopicScope.ipynb').read_text())
ns={}; exec(compile(''.join(nb['cells'][2]['source']),'<core>','exec'),ns)
# Execute the backend class, not the live GPU preflight.
module=ast.parse(''.join(nb['cells'][3]['source']))
cls=next(x for x in module.body if isinstance(x,ast.ClassDef) and x.name=='OllamaBackend')
exec(compile(ast.Module(body=[cls],type_ignores=[]),'<backend>','exec'),ns)
class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Synthetic fixture of the expected schema and row count, not real CNN data.
        cls.df=pd.DataFrame({'id':[f'id{i}' for i in range(11490)],'article':[f' article {i}\nline two ' for i in range(11490)],'highlights':['ignored']*11490})
    def test_selection_sizes(self):
        for n in (100,1000,5000,11490):
            ix=ns['sample_indices'](11490,n,100)
            self.assertEqual(len(ix),n); self.assertEqual(ix,sorted(set(ix)))
            self.assertEqual(ix,ns['sample_indices'](11490,n,100))
        self.assertNotEqual(ns['sample_indices'](11490,100,100),ns['sample_indices'](11490,100,101))
        self.assertEqual(ns['sample_indices'](11490,11490,101),list(range(11490)))
    def test_provenance_and_unmodified_text(self):
        docs,meta=ns['select_public_articles'](self.df,1000,100,'abc123')
        idx=meta['source_row_indices']; self.assertEqual(docs,self.df.iloc[idx].article.tolist())
        self.assertEqual(meta['article_ids'],self.df.iloc[idx].id.tolist()); self.assertEqual(meta['revision'],'abc123')
        self.assertEqual(meta['collection_sha256'],hashlib.sha256(json.dumps(docs,ensure_ascii=False,separators=(',',':')).encode()).hexdigest())
        self.assertEqual(meta['sampling_seed'],100); self.assertEqual(meta['field'],'article')
    def test_full_preserves_order(self):
        docs,meta=ns['select_public_articles'](self.df,11490,100,'abc123')
        self.assertEqual(docs,self.df.article.tolist()); self.assertIsNone(meta['sampling_seed'])
    def test_invalid_rows_fail(self):
        with self.assertRaises(ValueError): ns['select_public_articles'](self.df.iloc[:-1],100,100,'abc')
        df=self.df.copy(); df.loc[0,'article']=''
        with self.assertRaises(ValueError): ns['select_public_articles'](df,11490,100,'abc')
    def test_workload_and_speedup(self):
        self.assertEqual(ns['workload_documents']('Topic-Based',{},100), (0,0))
        self.assertEqual(ns['workload_documents']('Hierarchical',{},100),(100,100))
        self.assertEqual(ns['workload_documents']('Topic-Based RAG',{'retrieved_indices':[[1,2],[2,3]]},100),(3,4))
        self.assertEqual(ns['speedup_ratio'](100,10),10); self.assertIsNone(ns['speedup_ratio'](None,10))
    def test_retry_token_counters(self):
        class Tok:
            def encode(self,*args,**kw): return [1]*8
        replies=iter([{'done':True,'done_reason':'length','response':'partial','prompt_eval_count':10,'eval_count':20},{'done':True,'done_reason':'stop','response':'complete','prompt_eval_count':11,'eval_count':4}])
        ns.update(TOK=Tok(),GUARD=100,CTX=100,RESERVE=1,CAPS=[20,40],MODEL='mock',TEMPERATURE=.2,SEED=101,api=lambda *a,**kw:next(replies))
        b=ns['OllamaBackend'](); self.assertEqual(b.generate('example'),'complete'); self.assertEqual((b.calls,b.attempts),(1,2))
        self.assertEqual(b.token_metrics()['input_tokens'],21); self.assertEqual(b.token_metrics()['output_tokens'],24)
    def test_missing_token_counts(self):
        b=ns['OllamaBackend'](); b.record_tokens({'prompt_eval_count':11,'eval_count':3}); b.record_tokens({'prompt_eval_count':4})
        m=b.token_metrics(); self.assertEqual(m['input_tokens'],15); self.assertIsNone(m['output_tokens']); self.assertEqual(m['output_tokens_reported_partial'],3)
if __name__=='__main__': unittest.main()
