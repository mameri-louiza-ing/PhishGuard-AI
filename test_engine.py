import unittest
from engine import train, analyze
class EngineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.models=train()
    def test_url(self):
        a=analyze(self.models,'URL','https://documentation.example/accueil'); b=analyze(self.models,'URL','http://urgent-account-update.example/verify-password'); self.assertGreater(b[0],a[0]); self.assertTrue(b[2])
    def test_email(self):
        a=analyze(self.models,'Email','Bonjour, le cours aura lieu demain'); b=analyze(self.models,'Email','Urgent confirmez votre mot de passe'); self.assertGreater(b[0],a[0])
    def test_invalid(self):
        with self.assertRaises(ValueError): analyze(self.models,'URL','not a url')
if __name__=='__main__': unittest.main()
