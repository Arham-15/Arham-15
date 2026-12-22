import unittest
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import date,timedelta
import refresh as r

def repo(i):
    return dict(id=i,name=f'test-{i}',full_name=f'owner/test-{i}',node_id=str(i),
                description='A & B <test>',language='Python',private=False,archived=False,
                stargazers_count=0,forks_count=0,created_at=str(i),updated_at='2026-12-20')

class Profile(unittest.TestCase):
    def setUp(self):
        self.days={str(date(2025,1,1)+timedelta(days=i)):int(i in (1,2,3,362,363)) for i in range(365)}
        self.repos=[repo(i) for i in range(6)]

    def test_streak(self):
        self.assertEqual(r.streaks(self.days),(2,3))
        self.days.popitem()
        with self.assertRaises(ValueError):
            r.streaks(self.days)

    def test_selection(self):
        self.repos[4]['archived']=True
        self.repos[5]['private']=True
        items=list(r.select(self.repos,[self.repos[3]]*2))
        self.assertEqual([x['id'] for _,x in items],[3,2,1])

    def test_failure(self):
        with patch.object(r,'api',return_value={'errors':[{}]}):
            with self.assertRaises(ValueError):
                r.fetch()

    def test_render(self):
        c=dict(totalCommitContributions=1,totalPullRequestContributions=2,totalPullRequestReviewContributions=1,
               contributionCalendar=dict(totalContributions=5,weeks=[dict(contributionDays=[
                   dict(date=k,contributionCount=v) for k,v in self.days.items()])]))
        user=dict(followers=dict(totalCount=0),pinnedItems=dict(nodes=[]),contributionsCollection=c)
        with TemporaryDirectory() as tmp,patch.object(r,'ROOT',Path(tmp)),patch.object(
                r,'api',side_effect=[{'data':{'user':user}},self.repos]):
            (r.ROOT/'assets').mkdir()
            file=r.ROOT/'README.md'
            file.write_text('before'+r.START+r.END+'after')
            inputs=r.fetch()
            r.render(*inputs)
            first=file.read_bytes()
            r.render(*inputs)
            self.assertEqual(first,file.read_bytes())
            self.assertTrue(first.startswith(b'before') and first.endswith(b'after'))
            self.assertIn(b'A &amp; B &lt;test&gt;',first)
            file.write_text('manual')
            with self.assertRaises(ValueError):
                r.render(*inputs)
            self.assertEqual(file.read_text(),'manual')

