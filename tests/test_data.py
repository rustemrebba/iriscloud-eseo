import unittest
from app.main import FLOWERS, flowers, stats


class IrisTests(unittest.TestCase):
    def test_dataset(self):
        self.assertEqual(len(FLOWERS), 150)
        self.assertEqual({r['species'] for r in FLOWERS}, {'setosa','versicolor','virginica'})
        for species in ('setosa','versicolor','virginica'):
            self.assertEqual(stats(species)['count'],50)

    def test_filter(self):
        result=flowers('setosa',2,0)
        self.assertEqual(result['total'],50)
        self.assertEqual(result['returned'],2)
        self.assertTrue(all(x['species']=='setosa' for x in result['items']))

    def test_stats(self):
        self.assertEqual(stats('setosa')['averages_cm']['petal_length'],1.462)
        self.assertEqual(stats()['count'],150)

    def test_pagination(self):
        self.assertEqual(flowers('virginica',5,49)['returned'],1)
        self.assertEqual(flowers('virginica',5,50)['items'],[])
        self.assertNotEqual(flowers(None,1,0)['items'],flowers(None,1,1)['items'])


if __name__=='__main__':
    unittest.main()
