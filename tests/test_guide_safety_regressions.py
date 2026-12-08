import unittest

import faith
from scripts import generate_guides as guides


class GuideSafetyRegressionTests(unittest.TestCase):
    """Known renderer defects, kept as expected failures until implementation fixes."""

    def setUp(self):
        self.data = faith.load()
        self.temple = self.data['temples'][0]

    @unittest.expectedFailure
    def test_rejected_contact_is_never_published(self):
        contact = self.temple['contact']
        contact.update({
            'status': 'rejected',
            'address': 'SYNTHETIC-PRIVATE-ADDRESS',
            'phone': 'SYNTHETIC-PRIVATE-PHONE',
            'website': 'https://example.org/contact?token=synthetic-secret',
        })
        self.assertEqual(faith.validate(self.data), [])
        for language in guides.FILES:
            text = guides.render_guide(self.data, self.temple, language)
            self.assertNotIn('SYNTHETIC-PRIVATE-ADDRESS', text)
            self.assertNotIn('SYNTHETIC-PRIVATE-PHONE', text)
            self.assertNotIn('synthetic-secret', text)

    @unittest.expectedFailure
    def test_verified_flow_does_not_promote_proposed_translation(self):
        flow = {
            'id': 'synthetic-verified-flow',
            'temple_id': self.temple['id'],
            'name': 'Synthetic route',
            'status': 'verified',
            'sources': ['https://example.org/source'],
            'evidence_ids': [],
            'reviewer': 'synthetic human reviewer',
            'steps': [{
                'order': 1, 'hall_id': None, 'enshrinement_ids': [],
                'incense_burner_ids': [], 'instruction': 'Original-language instruction',
                'translations': {'instruction': {'en': {
                    'text': 'SYNTHETIC-PROPOSED-INSTRUCTION', 'status': 'proposed',
                    'reviewer': None, 'method': 'synthetic regression fixture',
                }}},
            }],
        }
        self.data['worship_flows'].append(flow)
        self.assertEqual(faith.validate(self.data), [])
        text = guides.render_guide(self.data, self.temple, 'en')
        self.assertNotIn('SYNTHETIC-PROPOSED-INSTRUCTION', text)

    @unittest.expectedFailure
    def test_hall_provenance_is_visible_in_guide(self):
        hall = {
            'id': 'synthetic-hall', 'temple_id': self.temple['id'],
            'name': 'Synthetic hall', 'status': 'proposed', 'floor': 'SYNTHETIC-2F',
            'sources': ['https://example.org/hall-source'], 'reviewer': None,
        }
        self.data['halls'].append(hall)
        self.assertEqual(faith.validate(self.data), [])
        text = guides.render_guide(self.data, self.temple, 'en')
        self.assertIn('https://example.org/hall-source', text)
        self.assertIn('SYNTHETIC-2F', text)


if __name__ == '__main__':
    unittest.main()
