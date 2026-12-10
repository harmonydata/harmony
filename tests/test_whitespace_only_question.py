'''
MIT License

Copyright (c) 2023 Ulster University (https://www.ulster.ac.uk).
Project: Harmony (https://harmonydata.ac.uk)
Maintainer: Thomas Wood (https://fastdatascience.com)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

'''

import sys
import unittest

import numpy as np

sys.path.append("../src")

from harmony.matching.matcher import match_instruments_with_function
from harmony.schemas.requests.text import Instrument, Question


def fake_vectorisation_function(texts):
    """A small deterministic vector per text, so that no model is needed."""
    vectors = []
    for text in texts:
        rng = np.random.default_rng(sum(ord(c) for c in text))
        vectors.append(rng.normal(size=16))
    return np.array(vectors)


def match(question_texts):
    instrument = Instrument(
        instrument_name="Test form",
        questions=[Question(question_no=str(i), question_text=t) for i, t in enumerate(question_texts)],
    )
    return match_instruments_with_function(
        instruments=[instrument],
        query=None,
        vectorisation_function=fake_vectorisation_function,
    )


class TestWhitespaceOnlyQuestion(unittest.TestCase):
    """
    A question holding only whitespace passes the schema's min_length=1. It must be refused like an empty
    question, with the same clear message, and not fail later while its vector is built.
    """

    def test_normal_questions_match(self):
        result = match(["I feel nervous", "I cannot stop worrying", "I sleep badly"])
        self.assertEqual((3, 3), np.asarray(result.similarity_with_polarity).shape)

    def test_spaces_only_question_is_refused(self):
        with self.assertRaisesRegex(ValueError, "empty question"):
            match(["I feel nervous", "   ", "I sleep badly"])

    def test_tab_and_newline_only_question_is_refused(self):
        with self.assertRaisesRegex(ValueError, "empty question"):
            match(["I feel nervous", "\t\n", "I sleep badly"])

    def test_question_with_surrounding_whitespace_still_matches(self):
        result = match([" I feel nervous ", "I cannot stop worrying"])
        self.assertEqual((2, 2), np.asarray(result.similarity_with_polarity).shape)


if __name__ == "__main__":
    unittest.main()
