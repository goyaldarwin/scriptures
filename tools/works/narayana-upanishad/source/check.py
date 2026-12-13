"""Checks text.txt (the Nārāyaṇa Upaniṣad) against the Devanagari witnesses in source/witness/ (made by witnesses.py), with
the comparison shared by the Sūktas (tools/works/sukta_witness.py: what is not compared and what is read alike).
The only differences allowed are those recorded in reconciliation.md (EXPECTED below).
Usage: python3 tools/works/narayana-upanishad/source/check.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..')); import sukta_witness

# A pair ends on a whole following word where a sandhi joins it to the next (sukta_witness.letters).
EXPECTED = {   # witness file: [(witness, ours)]; each recorded in reconciliation.md
    'sanskritdocuments.txt': [
        ('ॐ । अथ नित्यो', 'ओम् । अथ नित्यो'),
        ('द्यावापृथिव्यौ च नारायणः । नारायणः । दिशश्च', 'द्यावापृथिव्यौ च नारायणः । कालश्च नारायणः । दिशश्च'),   # the witness drops कालश्च
        ('ऊर्ध्वंश्च', 'ऊर्ध्वश्च'),                                                                          # the witness's slip
        ('नमो इति', 'नम इति'),
        ('मधुसूदनः । ब्रह्मण्यः पुण्डरीकाक्षो ब्रह्मण्यो विष्णुरच्यत इति । सर्वभूत', 'मधुसूदनोम् । सर्वभूत'),   # a line the page lacks (not sung)
        ('कारणरूपमकार परं ब्रह्म ॐ । एतद', 'कारणरूपमकार परब्रह्मोम् । एतद'),
        ('नाशयति । तत्सायंप्रातरधीयानोऽपापो भवति । माध्यन्दिन', 'नाशयति । माध्यन्दिन'),                     # a line the page lacks (not sung)
        ('पञ्चमहापातको', 'पञ्चपातको')],
}

if __name__ == '__main__':
    sys.exit(1 if sukta_witness.compare(os.path.join(HERE, '..', 'text.txt'), os.path.join(HERE, 'witness'), EXPECTED) else 0)
