import copy
import csv
import io
import json
import unittest

from src.analyze import summarize
from src.output import csv_text


class OutputAnalysisTests(unittest.TestCase):
    def rows(self):
        records = []
        for phase, repeats in (('warmup',3), ('measured',7)):
            for i in range(repeats):
                records.append({'run_id': f'{phase}-{i}', 'config_id': 'case', 'correctness_verified': True,
                    'phase': phase, 'repeat': i, 'input_sha256': 'same', 'candidate_count': 100,
                    'mode':'early', 'target_hex':'digest', 'local_size':32, 'batch_size':16,
                    'commit_sha':'revision', 'expected_index':17, 'match_index':17, 'found':True,
                    'candidates_examined':32, 'family':'position', 'dataset':'test', 'target_position':'middle',
                    'timing': {'search_ms': 1000 if phase=='warmup' else i+1,
                    'kernel_ms': .01,'h2d_ms':.02,'d2h_ms':.03,'end_to_end_ms':i+2,
                    'end_to_end_includes_setup':False}})
        return records

    def test_csv_null_boolean_commas_newline_and_nested_values(self):
        row={'found':False,'match_index':None,'count':0,'name':'a,b\nc',
             'length_distribution':{'0':3},'environment':{'driver':'x,y'},'timing':{'search_ms':1.25}}
        result=list(csv.DictReader(io.StringIO(csv_text([row]))))[0]
        self.assertEqual(result['found'],'false')
        self.assertEqual(result['match_index'],'')
        self.assertEqual(result['count'],'0')
        self.assertEqual(result['name'],'a,b\nc')
        self.assertEqual(json.loads(result['length_distribution']),{'0':3})
        self.assertEqual(result['environment_driver'],'x,y')
        self.assertEqual(result['timing_search_ms'],'1.25')

    def test_summary_excludes_warmup_and_uses_actual_work(self):
        result=summarize(self.rows())[0]
        self.assertEqual(result['search_ms_median'],4)
        self.assertEqual(result['search_ms_min'],1)
        self.assertEqual(result['search_ms_max'],7)
        self.assertEqual(result['throughput_candidates_s'],8000)

    def test_missing_duplicate_and_unverified_runs_rejected(self):
        for mutation in ('missing','duplicate','unverified','wrongcount','scope','wrongindex'):
            rows=self.rows()
            if mutation=='missing': rows.pop()
            if mutation=='duplicate': rows[-1]['run_id']=rows[0]['run_id']
            if mutation=='unverified': rows[0]['correctness_verified']=False
            if mutation=='wrongcount':
                for row in rows: row['candidates_examined']=18
            if mutation=='scope': rows[0]['timing']['end_to_end_includes_setup']=True
            if mutation=='wrongindex': rows[0]['match_index']=18
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):
                summarize(rows)

    def test_speedup_does_not_compare_different_inputs(self):
        rows=self.rows()
        for row in rows:
            row['family']='local'
            row['mode']='full'
            row['candidates_examined']=100
        other=copy.deepcopy(rows)
        for row in other:
            row['config_id']='baseline'
            row['run_id']='baseline-'+row['run_id']
            row['local_size']=128
            row['input_sha256']='different'
        with self.assertRaisesRegex(ValueError,'different workloads'):
            summarize(rows+other)


if __name__=='__main__':
    unittest.main()
