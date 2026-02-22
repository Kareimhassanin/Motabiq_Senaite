# -*- coding: utf-8 -*-
"""Vocabularies for senaite.calibration."""
from zope.interface import implementer
from zope.schema.interfaces import IVocabularyFactory
from zope.schema.vocabulary import SimpleTerm
from zope.schema.vocabulary import SimpleVocabulary

from senaite.calibration.content.clientinstrument import INSTRUMENT_TYPES


@implementer(IVocabularyFactory)
class InstrumentTypeVocabulary(object):
    """Vocabulary for instrument types / measurands."""

    def __call__(self, context):
        terms = [
            SimpleTerm(value=v, token=v, title=title)
            for v, title in INSTRUMENT_TYPES
        ]
        return SimpleVocabulary(terms)
