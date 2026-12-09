import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from engine import create_session

class EngineTests(unittest.TestCase):
    def test_full_journey_never_diagnoses(self):
        s = create_session('te')
        self.assertEqual(s.next_step()['content_language'], 'en')
        s.answer({'agree': True}); s.answer({'crop':'rice'})
        self.assertEqual(s.next_step()['state'], 'crop_confirm')
        s.answer({'confirm': True}); s.answer({'stage':'growing', 'spread':'patches'})
        result = s.answer({'observations': {'spots':'yes', 'wilting':'unsure'}})
        self.assertEqual(result['assessment_status'], 'unavailable')
        self.assertFalse(result['referral_sent'])
        self.assertNotIn('candidates', result)
    def test_consent_declined(self):
        s=create_session('en'); s.answer({'agree':False})
        with self.assertRaises(ValueError): s.answer({'crop':'rice'})
        self.assertEqual(s.state,'ended')
    def test_crop_readback_and_rejection(self):
        s=create_session('hi'); s.answer({'agree':True}); s.answer({'crop':'wheat'})
        s.answer({'confirm':False}); self.assertEqual(s.state,'crop'); self.assertIsNone(s.crop)
    def test_invalid_answers_do_not_advance(self):
        s=create_session('en')
        with self.assertRaises(ValueError): s.answer({'agree':'yes'})
        self.assertEqual(s.state,'consent')
        s.answer({'agree':True})
        with self.assertRaises(ValueError): s.answer({'crop':'fabricated'})
        self.assertEqual(s.state,'crop')
    def test_context_validation(self):
        s=create_session('en');s.answer({'agree':True});s.answer({'crop':'other'});s.answer({'confirm':True})
        with self.assertRaises(ValueError): s.answer({'onset':'not-a-date'})
        self.assertEqual(s.state,'context')
        with self.assertRaises(ValueError): s.answer({'onset':'9999-01-01'})
    def test_invalid_observation(self):
        s=create_session('en');s.answer({'agree':True});s.answer({'crop':'pigeon_pea'});s.answer({'confirm':True});s.answer({})
        with self.assertRaises(ValueError): s.answer({'observations':{'diagnosis':'blast'}})
        self.assertEqual(s.state,'observations')
    def test_unsupported_language(self):
        with self.assertRaises(ValueError): create_session('xx')

if __name__ == '__main__': unittest.main()
