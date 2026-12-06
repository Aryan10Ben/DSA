import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from scripts.dashboard import scan, generate, START, END

class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        (self.root/'README.md').write_text(f'# Test fixture\n{START}\n{END}\n')
    def fixture(self,name,files):
        folder=self.root/name;folder.mkdir()
        for filename,content in files.items(): (folder/filename).write_text(content)
        return folder
    def test_empty_and_idempotent(self):
        self.assertEqual(len(generate(self.root)),2)
        self.assertEqual(generate(self.root),[])
        self.assertEqual(generate(self.root,True),[])
        self.assertIn('0 archived problem folders',(self.root/'README.md').read_text())
    def test_leethub_multilanguage(self):
        self.fixture('0001-two-sum',{'0001-two-sum.py':'fixture','0001-two-sum.cpp':'fixture','README.md':'# Two Sum\n## Easy'})
        rows=scan(self.root);self.assertEqual(len(rows),1);self.assertEqual(rows[0]['platform'],'LeetCode');self.assertEqual(rows[0]['languages'],['C++','Python']);self.assertEqual(rows[0]['difficulty'],'Easy')
    def test_codesync_html_sql(self):
        self.fixture('175. Combine Two Tables',{'solution.sql':'fixture','README.md':'<h2><a href="https://leetcode.com/problems/combine-two-tables/">Combine Two Tables</a></h2><h3>Difficulty: Easy</h3><p><strong>Topic Tags:</strong><br><code>Database</code></p>'})
        row=scan(self.root)[0];self.assertEqual(row['topics'],['Database']);self.assertEqual(row['languages'],['SQL']);self.assertEqual(row['difficulty'],'Easy')
    def test_gfg_formats(self):
        self.fixture('DFS of Graph - GFG',{'dfs-of-graph.cpp':'fixture','README.md':'## Easy'})
        self.fixture('some-slug',{'solution.py':'fixture'})
        self.assertEqual([r['platform'] for r in scan(self.root)],['GFG','Unclassified'])
    def test_explicit_metadata(self):
        self.fixture('some-slug',{'solution.py':'fixture','metadata.json':'{"platform":"GFG","difficulty":"Medium","topics":["Graph"]}'})
        row=scan(self.root)[0];self.assertEqual((row['platform'],row['difficulty'],row['topics']),('GFG','Medium',['Graph']))
    def test_metadata_conflict(self):
        self.fixture('0001-two-sum',{'solution.py':'fixture','metadata.json':'{"platform":"GFG"}'})
        with self.assertRaises(ValueError): scan(self.root)
    def test_no_code_or_infrastructure(self):
        self.fixture('scripts',{'dashboard.py':'fixture'})
        self.fixture('empty',{'solution.py':'','README.md':'fixture'})
        self.fixture('docs',{'example.py':'fixture'})
        self.assertEqual(scan(self.root),[])
    def test_check_no_write(self):
        before=(self.root/'README.md').read_text();self.assertEqual(len(generate(self.root,True)),2);self.assertEqual((self.root/'README.md').read_text(),before)
    def test_path_encoding(self):
        self.fixture('DFS of Graph - GFG',{'solution.cpp':'fixture'});generate(self.root)
        self.assertIn('DFS%20of%20Graph%20-%20GFG',(self.root/'docs'/'INDEX.md').read_text())
    def test_codeforces(self):
        self.fixture('2261H. Example',{'solution.cpp':'fixture'});self.assertEqual(scan(self.root)[0]['platform'],'Codeforces')

if __name__=='__main__': unittest.main()
