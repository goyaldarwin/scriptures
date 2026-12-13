"""Checks text.txt (the Medhā Sūkta) against the Devanagari witnesses in source/witness/ (made by witnesses.py), with
the comparison shared by the Sūktas (tools/works/sukta_witness.py: what is not compared and what is read alike).
The only differences allowed are those recorded in reconciliation.md (EXPECTED below).
Usage: python3 tools/works/medha-suktam/source/check.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..')); import sukta_witness

# A pair ends on a whole following word where a sandhi joins it to the next (sukta_witness.letters).
BOTH = [('', 'ओं'),                                                       # the ॐ the recitation opens the mantras with
        ('जुष्टा जुषमाणा दुरुक्तान् बृहद्वदेम', 'जुष्टा नुदमाना दुरुक्तान् बृहद्वदेम'),        # sung नुदमाना (the transcript)
        ('द्रविणेन मेधे', 'द्रविणो न मेधे')]                              # sung द्रविणो न मेधे (the transcript)
EXPECTED = {   # witness file: [(witness, ours)]; each recorded in reconciliation.md
    'wikisource-mnu.txt': BOTH + [('पुष्करस्रजौ', 'पुष्करस्रजा'), ('दैवी मेधा', 'दैवीं मेधा'), ('स मां मेधा सुरभिर्', 'सा मां मेधा सुरभिर्'),
                                  ('जुषताम् मयि', 'जुषन्ताम् मयि')],
    'wikisource-ta.txt': BOTH + [('विचर््षणम्', 'विचर्षणम्'), ('अश्विनौ देवावाधत्तां', 'अश्विनावुभावाधत्तां'), ('अफ्सरासु', 'अप्सरासु'),
                                 ('दैवी मेधा मनुष्यजा सा मां मेधा सुरभिर्जुषताम् आ मां', 'दैवीं मेधा सरस्वती सा मां मेधा सुरभिर्जुषताꣳ स्वाहा आमां'),
                                 ('सुप्रतीका जुषताम्', 'सुप्रतीका जुषन्ताम्'),
                                 # the svaras of the words that differ above (the witness's word, ours)
                                 ('दैवी॑', 'दैवीं᳚'), ('म॑नुष्य॒जा', 'सर॑स्वती॒'), ('सु॒रभि॑र्जुषताम्', 'स्वाहा᳚')],
}

if __name__ == '__main__':
    sys.exit(1 if sukta_witness.compare(os.path.join(HERE, '..', 'text.txt'), os.path.join(HERE, 'witness'), EXPECTED) else 0)
