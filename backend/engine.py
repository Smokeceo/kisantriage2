"""Deterministic, non-diagnostic prototype session engine.

All sessions are ephemeral. No diagnosis, advisory, photo storage or referral is provided.
"""
from dataclasses import dataclass, field
from datetime import date

CROPS = {'rice', 'wheat', 'chickpea', 'pigeon_pea', 'other'}
LANGUAGES = {'en', 'hi', 'te'}
STAGES = {'seedling', 'growing', 'flowering', 'grain_fruit', 'unknown'}
SPREAD = {'few', 'patches', 'most', 'unknown'}
ANSWERS = {'yes', 'no', 'unsure'}
QUESTIONS = ('spots', 'wilting', 'spreading')

@dataclass
class Session:
    language: str
    state: str = 'consent'
    crop: str | None = None
    stage: str | None = None
    onset: str | None = None
    spread: str | None = None
    observations: dict = field(default_factory=dict)

    def next_step(self):
        prompts = {
            'consent': ('consent', 'Agree to use this demonstration?'),
            'crop': ('choice', 'Which crop is affected?'),
            'crop_confirm': ('confirm', f'Confirm crop: {self.crop}'),
            'context': ('form', 'Record growth stage, onset and spread.'),
            'observations': ('form', 'Record general observations.'),
            'result': ('result', 'Assessment unavailable. Contact a local agricultural expert.'),
            'ended': ('ended', 'Session ended.'),
        }
        kind, text = prompts[self.state]
        result = {'state': self.state, 'type': kind, 'text': text,
                  'language_requested': self.language, 'content_language': 'en',
                  'demo_only': True}
        if self.state == 'crop': result['options'] = sorted(CROPS)
        if self.state == 'crop_confirm': result['crop'] = self.crop
        if self.state == 'result':
            result['assessment_status'] = 'unavailable'
            result['referral_sent'] = False
            result['summary'] = {'district': 'Rangareddy', 'state': 'Telangana',
                                 'crop': self.crop, 'stage': self.stage, 'onset': self.onset,
                                 'spread': self.spread, 'observations': self.observations}
        return result

    def answer(self, data):
        if not isinstance(data, dict): raise ValueError('Answer must be an object')
        if self.state == 'consent':
            value = data.get('agree')
            if not isinstance(value, bool): raise ValueError('agree must be boolean')
            self.state = 'crop' if value else 'ended'
        elif self.state == 'crop':
            crop = data.get('crop')
            if crop not in CROPS: raise ValueError('Invalid crop')
            self.crop, self.state = crop, 'crop_confirm'
        elif self.state == 'crop_confirm':
            value = data.get('confirm')
            if not isinstance(value, bool): raise ValueError('confirm must be boolean')
            if value: self.state = 'context'
            else: self.crop, self.state = None, 'crop'
        elif self.state == 'context':
            stage, spread, onset = data.get('stage', 'unknown'), data.get('spread', 'unknown'), data.get('onset')
            if stage not in STAGES or spread not in SPREAD: raise ValueError('Invalid stage or spread')
            if onset is not None:
                if not isinstance(onset, str): raise ValueError('Invalid onset date')
                try: parsed = date.fromisoformat(onset)
                except ValueError: raise ValueError('Invalid onset date') from None
                if parsed > date.today(): raise ValueError('Onset date cannot be in the future')
            self.stage, self.spread, self.onset, self.state = stage, spread, onset, 'observations'
        elif self.state == 'observations':
            values = data.get('observations', {})
            if not isinstance(values, dict) or any(k not in QUESTIONS or v not in ANSWERS for k,v in values.items()):
                raise ValueError('Invalid observation')
            self.observations, self.state = dict(values), 'result'
        else: raise ValueError('No answer accepted in this state')
        return self.next_step()

def create_session(language):
    if language not in LANGUAGES: raise ValueError('Unsupported language')
    return Session(language=language)
