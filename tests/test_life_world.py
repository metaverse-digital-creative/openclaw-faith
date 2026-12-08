import unittest
from scripts.life_world import render

class PrototypeTests(unittest.TestCase):
    def test_records_and_status(self):
        rows=[dict(id='a_b',name='測試廟宇',region='屏東',status='candidate'),dict(id='c_d',name='外地',region='北京',status='candidate'),dict(id='e_f',name='拒絕',region='屏東',status='rejected')]
        output=render(rows)
        self.assertIn('1 筆現有文化紀錄',output)
        self.assertIn('測試廟宇',output)
        self.assertIn('candidate',output)
        self.assertIn('../temples/a_b/index.html',output)
        self.assertNotIn('外地',output)
        self.assertNotIn('拒絕',output)
        self.assertEqual(output,render(list(reversed(rows))))
    def test_no_private_data_or_network_submission(self):
        output=render([dict(id='a_b',name='<script>',region='屏東',status='candidate',private_health='SECRET')])
        self.assertIn('&lt;script&gt;',output)
        for forbidden in ('SECRET','<script','<form','localStorage','fetch(','navigator.geolocation','drive.google.com'):
            self.assertNotIn(forbidden,output)
    def test_empty_and_controls(self):
        output=render([])
        self.assertIn('0 筆現有文化紀錄',output)
        for ident in ('private','public','rest','normal','active'):
            self.assertIn('id="'+ident+'"',output)
            self.assertIn('for="'+ident+'"',output)

if __name__=='__main__':
    unittest.main()
