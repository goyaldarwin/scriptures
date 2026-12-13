"""Checks text.txt (the Samāna Sūkta) against the Devanagari witnesses in source/witness/ (made by witnesses.py), with
the comparison shared by the Sūktas (tools/works/sukta_witness.py: what is not compared and what is read alike).
The only differences allowed are those recorded in reconciliation.md (EXPECTED below).
Usage: python3 tools/works/samana-suktam/source/check.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..')); import sukta_witness

EXPECTED = {   # witness file: [(witness, ours)]; each recorded in reconciliation.md
    # the svarita the page marks ᳚ where an udātta follows it (the Ṛgveda's kampa), which the witness marks ॑ like any other
    'wikisource.txt': [('विश्वा॑न्य॒र्य', 'विश्वा᳚न्य॒र्य'), ('मनां॑सि', 'मनां᳚सि'), ('पूर्वे॑', 'पूर्वे᳚'), ('चि॒त्तमे॑षाम्', 'चि॒त्तमे᳚षाम्'),
                       ('म॑न्त्रये', 'म᳚न्त्रये'), ('ह॒विषा॑', 'ह॒विषा᳚'), ('आकू॑तिः', 'आकू᳚तिः'), ('यथा॑', 'यथा᳚')],
}

if __name__ == '__main__':
    sys.exit(1 if sukta_witness.compare(os.path.join(HERE, '..', 'text.txt'), os.path.join(HERE, 'witness'), EXPECTED) else 0)
