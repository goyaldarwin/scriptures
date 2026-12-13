"""Checks text.txt (the Saṃnyāsa Sūkta) against the Devanagari witnesses in source/witness/ (made by witnesses.py), with
the comparison shared by the Sūktas (tools/works/sukta_witness.py: what is not compared and what is read alike).
The only differences allowed are those recorded in reconciliation.md (EXPECTED below).
Usage: python3 tools/works/sannyasa-suktam/source/check.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..')); import sukta_witness

# A pair ends on a whole following word where a sandhi joins it to the next (sukta_witness.letters).
EXPECTED = {   # witness file: [(witness, ours)]; each recorded in reconciliation.md
    'wikisource-ta.txt': [('यद्यतयो', 'तद्यतयो'), ('विपाप्मं', 'विपापं'), ('विशोकस्तस्मिन् यदन्तस्तदुपासितव्यम्', 'विशोकं तस्मिन् यदन्तस्तदुपासितव्यम्'), ('यद्वेदादौ', 'यो वेदादौ')],
    'wikisource-mnu.txt': [('यद्यतयो', 'तद्यतयो'), ('विनिश्चितार्थाः संन्यास', 'सुनिश्चितार्थाः संन्यास'), ('परामृताः परि', 'परामृतात् परि'),
                           ('वरवेश्मभूत यत्', 'परवेश्मभूतं यत्'), ('दह्रे गगनं', 'दह्रं गगनं')],
}

if __name__ == '__main__':
    sys.exit(1 if sukta_witness.compare(os.path.join(HERE, '..', 'text.txt'), os.path.join(HERE, 'witness'), EXPECTED) else 0)
